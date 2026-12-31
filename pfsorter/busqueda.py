"""Búsqueda visual directa. El perfil se limita al lector del origen autorizado.

One memory-only session. The text child receives the search phrase directly
from the session. A decoder sees one source fd and no query. This class
writes no catalogue. Every result is private, even before related files are seen.
"""
import array
import json
import os
import select
import time
import numpy as np
from base import (Fallo,cerrar,codigo,comprobar,enviar,estable,ipc,pedir,recibir,
                  ruta_visible,serializar,vigencia)
from conceptos import PERFILES,MAX_PROCESOS,ERRORES_SEGUIDOS
from formatos import AUX,DOCUMENTOS,detectar,extension
from frases import interpretar
from inventario import MEDIOS,interrumpir_canales
from rutas import excluida

PAGINA=12
FICHAS=128<<20
MAX_RUTAS=300000
DIM=512
PASO=DIM*2
TIPOS=("","foto","video")
# A review aid on a relative similarity scale. Never a probability or a
# decision about the original. Broader results are always available.
CERCA=.125

def puntuar(datos,consulta):
    """Relative cosine score for each sampled frame. Retain the best moment."""
    a=np.frombuffer(datos,dtype="<f2").reshape(-1,DIM).astype("f")
    valores=a@consulta
    i=int(valores.argmax())
    return float(valores[i]),i

def puntuar_lote(lote,consulta):
    """Batch equal frame counts without changing each path's sample order."""
    grupos={}
    for i,datos in enumerate(lote):
        grupos.setdefault(len(datos)//PASO,[]).append(i)
    pesos=np.empty(len(lote),dtype="f")
    tiempos=np.zeros(len(lote),dtype="u1")
    for n,ids in grupos.items():
        raw=b"".join(lote[i] for i in ids)
        a=np.frombuffer(raw,dtype="<f2").reshape(len(ids),n,DIM).astype("f")
        valores=a@consulta
        indices=valores.argmax(axis=1)
        pesos[ids]=valores[np.arange(len(ids)),indices]
        tiempos[ids]=indices
    return pesos,tiempos

def comprobar_muestras(res):
    t=res.get("tiempos")
    v=res.get("_bin")
    comprobar(type(t) is list and 1<=len(t)<=18 and all(
        type(z) in (int,float) and 0<=z<=8640000 for z in t),"ANALISIS")
    comprobar(type(v) in (bytes,bytearray) and len(v)==len(t)*PASO,"ANALISIS")
    a=np.frombuffer(v,dtype="<f2").reshape(-1,DIM).astype("f")
    comprobar(np.all(np.abs((a*a).sum(axis=1)-1)<.025),"ANALISIS")
    return t,bytes(v)

class Buscador:
    def __init__(self,motor,frase,indice=256):
        comprobar(type(indice) is int and indice in (256,512,768),"SELECCION")
        self.tope_vectores=indice<<20
        comprobar(motor.memoria and motor.opciones["caras"] is False and
                  motor.opciones["ocr"] is False,"SOLO_RAM")
        self.m=motor
        self.fichas=[]
        self.pesos=array.array("f")
        self.instante=bytearray()
        self.tipos=bytearray()
        self.vectores=[]
        self.tam_vectores=0
        self.tam_fichas=0
        self.parciales=0
        self.omitidas=0
        self.consultas=0
        self.consulta=None
        self.pendiente=None
        self.en_curso=False
        self.fin=False
        self.cambiar(frase)

    def admite_cambio(self):
        # Reserve space for every decoder that may still be completing
        # when a new phrase arrives. A partial ranking is never published.
        return self.vectores is not None and (not self.m.trabajo or
                  self.tam_vectores<=self.tope_vectores-MAX_PROCESOS*(18*PASO+64))

    def cambiar(self,frase):
        comprobar(not self.en_curso and self.pendiente is None,"PENDIENTE")
        comprobar(self.admite_cambio(),"BUSQUEDA_LLENA")
        # Validate before invalidating an existing page. Neither the prompt
        # nor its embedding is part of the options, status or a SQL record.
        _,self.tipo=interpretar(frase)
        self.pendiente=frase
        self.pagina_actual=frozenset()
        self.pase=None
        self.orden=None

    def estado(self):
        return dict(preparando=self.en_curso or self.pendiente is not None,
              disponibles=len(self.fichas),parciales=self.parciales,omitidas=self.omitidas,
              repetir=self.admite_cambio(),bytes=self.tam_fichas+self.tam_vectores,
              tipo=self.tipo,final=self.fin,limite=self.tope_vectores,consultas=self.consultas)

    def ordenar(self,consulta):
        # Images usually have one sample. Batch that common case but cap
        # the scratch memory and yield often enough for cancellation.
        for ini in range(0,len(self.vectores),256):
            lote=self.vectores[ini:ini+256]
            pesos,tiempos=puntuar_lote(lote,consulta)
            self.pesos[ini:ini+len(lote)]=array.array("f",pesos.tobytes())
            self.instante[ini:ini+len(lote)]=tiempos.tobytes()
            yield

    def codificar(self):
        self.en_curso=True
        self.m.avance["fase"]="Interpretando la búsqueda"
        with ipc(pedir(self.m.medios,"consulta_visual")) as s:
            enviar(s,{"frase":self.pendiente})
            self.pendiente=None
            while not select.select([s],[],[],.03)[0]:
                yield
            res=recibir(s)
        comprobar(not res.get("error"),res.get("error","MODELO"))
        comprobar(res.get("tipo")==self.tipo and len(res.get("_bin",b""))==4*DIM,"MODELO")
        consulta=np.frombuffer(res["_bin"],dtype="<f4")
        comprobar(.15<=float(consulta@consulta)<=2.57 and np.all(np.isfinite(consulta)),"MODELO")
        self.consulta=consulta
        # Re-rank in finite batches. The reader is idle during this operation.
        self.m.avance["fase"]="Ordenando por parecido"
        yield from self.ordenar(consulta)
        self.consultas+=1
        self.en_curso=False
        self.m.avance["fase"]="Buscando por tema"

    def anotar(self,p,h,tipo,fmt,res):
        tiempos,v=comprobar_muestras(res)
        parcial=res.get("parcial") is True
        ficha=serializar([p,h,tipo,fmt,tiempos,parcial])
        suma=self.tam_fichas+len(ficha)+128
        comprobar(suma<=FICHAS and len(self.fichas)<MAX_RUTAS,"BUSQUEDA_LLENA")
        valor,i=puntuar(v,self.consulta)
        self.tam_fichas=suma
        self.fichas.append(ficha)
        self.tipos.append(int(tipo=="video"))
        self.pesos.append(valor)
        self.instante.append(i)
        self.parciales+=int(parcial)
        self.m.avance["fotogramas"]+=len(tiempos)
        self.m.avance["n_"+tipo]+=1
        self.orden=None
        if self.vectores is not None:
            suma=self.tam_vectores+len(v)+64
            if suma>self.tope_vectores:
                # The current query still covers the full walk. Never return
                # a partial re-ranking or spill a visual index onto disk.
                self.vectores=None
                self.tam_vectores=0
            else:
                self.vectores.append(v)
                self.tam_vectores=suma

    def candidatos(self):
        pedir(self.m.lector,"inicio")
        while True:
            lote=pedir(self.m.lector,"lote")
            yield from lote["datos"]
            if lote["final"]:
                return

    def abrir(self,p,h):
        vigencia()
        comprobar(not excluida(p,self.m.excluidas),"EXCLUIDA")
        return pedir(self.m.lector,"abrir",ruta=p,huella=h)["_fd"]

    def iniciar(self,curso,p,h,err):
        a=self.m.avance
        a["rutas"]+=1
        comprobar(not excluida(p,self.m.excluidas),"EXCLUIDA")
        x=extension(p)
        if err or x in DOCUMENTOS or x in AUX:
            a["incidencias"]+=int(bool(err))
            self.omitidas+=int(not err)
            return
        fd=self.abrir(p,h)
        try:
            tipo,fmt,_=detectar(fd,p)
            estable(fd,h)
            if tipo not in MEDIOS:
                a["incidencias"]+=int(tipo=="error")
                self.omitidas+=int(tipo!="error")
                return True
            s=self.m.solicitar(fd,{"tipo":tipo,"formato":fmt},"buscar")
            curso[s]=(fd,p,h,tipo,fmt)
            fd=None
            return True
        finally:
            if fd is not None:
                os.close(fd)

    def recoger(self,s,datos):
        fd,p,h,tipo,fmt=datos
        with s,cerrar(fd):
            try:
                res=recibir(s)
                comprobar(not res.get("error"),res.get("error","ANALISIS"))
                if res.get("acelerado") is False and self.m.motor.get("acelerador")=="VULKAN":
                    self.m.motor.update(acelerador="CPU_RESPALDO",vram=0)
                self.anotar(p,h,tipo,fmt,res)
            except (Fallo,OSError) as e:
                if codigo(e) in ("PROTECCION","CAMBIO","EXCLUIDA","BUSQUEDA_LLENA","RAM_NO_SEGURA","MODELO"):
                    raise
                self.m.avance["incidencias"]+=1
            estable(fd,h)
        self.m.avance["hechos"]+=1

    def ejecutar(self):
        if not self.fin:
            yield from self.m.preparar_motor()
            comprobar(self.m.motor.get("clip"),"MODELO")
        perfil=PERFILES[self.m.opciones["perfil"]]
        limite=min(perfil["procesos"],self.m.opciones["procesos"])
        curso={}
        registros=self.candidatos()
        repetir=None
        fallidos=0
        try:
            while not self.fin or curso or self.pendiente is not None:
                if self.pendiente is not None and not curso:
                    yield from self.codificar()
                if not self.fin and self.pendiente is None and len(curso)<limite:
                    fila,repetir=repetir or next(registros,None),None
                    if fila is None:
                        self.fin=True
                    else:
                        try:
                            # Un documento omitido no demuestra que el disco lea.
                            if self.iniciar(curso,*fila):
                                fallidos=0
                        except (Fallo,OSError) as e:
                            k=codigo(e)
                            if k=="OCUPADO" and curso:
                                # No memory for another job. Finish the current
                                # ones and continue with fewer.
                                limite=max(1,len(curso))
                                repetir=fila
                                self.m.avance["rutas"]-=1
                                continue
                            fallidos+=k=="DISCO"
                            if k not in ("PERMISO","DISCO") or fallidos>=ERRORES_SEGUIDOS:
                                raise
                            self.m.avance["incidencias"]+=1
                    yield
                    continue
                if curso:
                    for s in select.select(list(curso),[],[],.025)[0]:
                        self.recoger(s,curso.pop(s))
                        if perfil["pausa"]:
                            time.sleep(perfil["pausa"])
                yield
        finally:
            registros.close()
            for fd,*_ in curso.values():
                os.close(fd)
            interrumpir_canales(curso)

    def pagina(self,q):
        comprobar(not self.en_curso and self.pendiente is None and self.consulta is not None,"PENDIENTE")
        tipo=q.get("tipo",self.tipo)
        ampliar=q.get("ampliar",False)
        comprobar(type(ampliar) is bool,"SELECCION")
        inicio=q.get("pos",0)
        comprobar(tipo in TIPOS and type(inicio) is int and 0<=inicio<=MAX_RUTAS and
                  inicio%PAGINA==0,"SELECCION")
        if self.orden is None or self.orden[0]!=tipo:
            pesos=np.frombuffer(self.pesos,dtype="f")
            indices=(-pesos).argsort(kind="stable")
            if tipo:
                clase=np.frombuffer(self.tipos,dtype="u1")
                indices=indices[clase[indices]==int(tipo=="video")]
            cercanos=int((pesos[indices]>=CERCA).sum())
            self.orden=tipo,indices,cercanos
        indices=self.orden[1]
        disponibles=len(indices)
        if not ampliar:
            indices=indices[:self.orden[2]]
        filas=[{"i":int(i),"tipo":MEDIOS[self.tipos[i]]} for i in indices[inicio:inicio+PAGINA]]
        # A page is a snapshot. Later results cannot change the contents
        # exposed by an earlier confirmation, even when the ranks move.
        self.pagina_actual=frozenset(f["i"] for f in filas)
        self.pase=os.urandom(16).hex()
        return dict(total=len(indices),pos=inicio,filas=filas,pase=self.pase,
                    disponibles=disponibles,cercanos=self.orden[2])

    def vista(self,q):
        comprobar(q.get("revelar") is True,"PRIVADO")
        i=q.get("i")
        comprobar(self.pase and q.get("pase")==self.pase and type(i) is int and
                  i in self.pagina_actual,"NUEVA_BUSQUEDA")
        # A caller cannot provide a path or a timestamp, even with a valid
        # page token. Only select one of this result's analysed moments.
        comprobar(q.keys()<={"op","revelar","pase","i","lado","muestra"},"SELECCION")
        lado=q.get("lado",384)
        comprobar(type(lado) is int and 96<=lado<=2048,"SELECCION")
        p,h,tipo,fmt,tiempos,parcial=json.loads(self.fichas[i])
        # Sampling revisits cuts after the regular pass. Animation decoders
        # can also return the same presentation time twice. Keep the ranking
        # untouched but navigate chronologically and show each moment once.
        marcas=sorted(set(tiempos))
        mejor=marcas.index(tiempos[self.instante[i]])
        muestra=q.get("muestra",mejor)
        if "muestra" in q:
            comprobar(lado>512 and len(marcas)>1 and type(muestra) is int and
                      0<=muestra<len(marcas),"SELECCION")
        instante=marcas[muestra]
        with cerrar(self.abrir(p,h)) as fd:
            dato=self.m.leer_medio(fd,{"tipo":tipo,"formato":fmt},"vista",lado,instante)
            estable(fd,h)
        res=dict(w=dato["w"],h=dato["h"],_bin=dato["_bin"],tipo=tipo,parcial=parcial,
                 t=instante if tipo=="video" or len(tiempos)>1 else None,ruta="")
        if lado>512:
            res.update(ruta=ruta_visible(p,None),muestra=muestra,mejor=mejor,muestras=len(marcas))
        return res
