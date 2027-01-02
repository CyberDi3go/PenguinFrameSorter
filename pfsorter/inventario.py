"""Fases reanudables. Las consultas y las colas se acotan independientemente del total."""
import hashlib
import itertools
import json
import os
import select
import sqlite3
import time
from base import *
from formatos import extension,detectar,IMAGENES,VIDEOS,RAW,AUX,DOCUMENTOS
from conceptos import VERSION,PERFILES,ERRORES_SEGUIDOS,SIN_TARJETA
from rutas import excluida
from temas import PROTEGEN

_PROTEGEN=",".join(map(str,PROTEGEN))

MEDIOS=("foto","video")

def diversificar(candidatos,limite):
    """Cobertura decreciente por dimensión. No se comparan todos los pares."""
    pesos=(7,5,5,4,3,2)
    vistos=[{} for _ in pesos]
    def utilidad(item):
        return sum(p/(1+d.get(c,0)) for p,d,c in zip(pesos,vistos,item[1]) if c)
    escogidos=[]
    disponibles=list(candidatos)
    while disponibles and len(escogidos)<limite:
        i=max(range(len(disponibles)),key=lambda j:utilidad(disponibles[j]))
        fila,claves=disponibles.pop(i)
        escogidos.append(fila)
        for clave,d in zip(claves,vistos):
            if clave:
                d[clave]=d.get(clave,0)+1
    return escogidos,dict(zip(("dispositivos","epocas","aspectos","formatos","tipos","carpetas"),
                               (len(d) for d in vistos)))

def interrumpir_canales(canales):
    # Notificar a todos antes de esperar el cierre de cada lector.
    for s in canales:
        try:
            s.shutdown(socket.SHUT_WR)
        except OSError:
            pass
    for s in canales:
        with s:
            try:
                while s.recv(65536):
                    pass
            except (ConnectionResetError,BrokenPipeError):
                pass

class Ilegible(Exception):
    """El ejemplar ya incorporado no se puede leer. El archivo actual sí."""

def activo(p):
    return p["tipo"] in MEDIOS

def nombre_ordenado(p):
    a=p.rsplit("/",1)[-1]
    carpeta=p.rpartition("/")[0]
    ext=extension(p)
    base=a.rsplit(".",1)[0] if ext else a
    sufijo=".supplemental-metadata"
    if ext=="json" and base.lower().endswith(sufijo):
        base=base[:-len(sufijo)]
    return a,carpeta,base,ext

class Inventario:
    # Si la persona deja usar la tarjeta gráfica. Nunca cambia un resultado.
    grafica=False
    releer=frozenset()

    def ruta_fd(self,r):
        vigencia()
        comprobar(r["activo"] and self.lector is not None,"REVISION")
        p=self.leer(r["ruta"])
        comprobar(not excluida(p,self.excluidas),"EXCLUIDA")
        return pedir(self.lector,"abrir",ruta=p,huella=json.loads(r["firma"]))["_fd"]

    def por_uid(self,u):
        r=self.sql("SELECT * FROM rutas WHERE u=? AND activo=1",(u,)).fetchone()
        comprobar(r is not None,"EXCLUIDA")
        return r

    def registrar(self,p,h,problema):
        u=self.id("ruta:"+p)
        ficha=serializar(h).decode()
        nombre,d,base,x=nombre_ordenado(p)
        if problema:
            tipo="error"
        elif x in DOCUMENTOS:
            tipo="omitido"
            problema="DOCUMENTO"
        elif x in AUX:
            tipo="posible"
        else:
            tipo="candidato"
        self.sql("""INSERT INTO rutas(u,ruta,carpeta,nombre,base,raiz,firma,fisico,tam,tipo,formato,problema,activo)
         VALUES(?,?,?,?,?,?,?,?,?,?,?,?,1) ON CONFLICT(u) DO UPDATE SET
         activo=1,raiz=excluded.raiz,firma=excluded.firma,fisico=excluded.fisico,tam=excluded.tam,tipo=excluded.tipo,
         problema=excluded.problema,formato=excluded.formato,gid=NULL,conjunto='',relacion='',vinculo='',toma='',
         sha=CASE WHEN """+self.igual_firma+""" THEN rutas.sha END,
         extra=CASE WHEN """+self.igual_firma+""" THEN rutas.extra END""",
         (u,self.cod(p),self.id(d),self.id(d+"/"+nombre),self.id(d+"/"+base),
          self.id("nombre:"+nombre.casefold()),ficha,str(h[0])+":"+str(h[1]) if h else "",
          # Una extensión arbitraria puede contener bytes no UTF-8 o datos
          # privados. Solo los sufijos fijos de auxiliares pasan a SQLite.
          h[2] if h else 0,tipo,x if x in AUX else "",problema))

    @property
    def igual_firma(self):
        """El portal renumera los archivos si el disco cambia de número al reiniciar.

        With the same path, size, mode, links and both times in nanoseconds it is
        the same file. The kernel sets the change time and no program can choose it."""
        if recinto.FLATPAK and self.origen[1][2]=="portal":
            return "json_remove(rutas.firma,'$[0]','$[0]')=json_remove(excluded.firma,'$[0]','$[0]')"
        return "rutas.firma=excluded.firma"

    def listar(self):
        self.fase("Inventario")
        pedir(self.lector,"inicio")
        while True:
            entrega=pedir(self.lector,"lote")
            for p,h,err in entrega["datos"]:
                comprobar(not self.memoria or self.avance["rutas"]<5000,"TOPE_RAM")
                comprobar(not excluida(p,self.excluidas),"EXCLUIDA")
                self.registrar(p,h,err)
                self.avance["hechos"]+=1
                self.avance["rutas"]+=1
                self.avance["incidencias"]+=bool(err)
            self.confirmar()
            yield
            if entrega["final"]:
                break

    def bloques_hash(self,d,h):
        sha=hashlib.sha256()
        for pos in range(0,h[2],BLOQUE):
            n=min(BLOQUE,h[2]-pos)
            b=os.pread(d,n,pos)
            comprobar(len(b)==n,"CAMBIO")
            sha.update(b)
            self.avance["bytes"]+=n
            yield
        estable(d,h)
        return sha.hexdigest()

    def iguales(self,d,h,r):
        try:
            otro=self.ruta_fd(r)
        except (Fallo,OSError) as e:
            if codigo(e)=="DISCO":
                raise Ilegible from None
            raise
        with cerrar(otro):
            hp=json.loads(r["firma"])
            comprobar(hp[2]==h[2],"CAMBIO")
            for pos in range(0,h[2],BLOQUE):
                n=min(BLOQUE,h[2]-pos)
                b1=os.pread(d,n,pos)
                try:
                    b2=os.pread(otro,n,pos)
                except OSError as e:
                    if e.errno==errno.EIO:
                        raise Ilegible from None
                    raise
                comprobar(n==len(b1)==len(b2),"CAMBIO")
                self.avance["bytes"]+=n*2
                if b1!=b2:
                    return False
                yield
            estable(otro,hp)
            estable(d,h)
            return True

    def retirar(self,g,u):
        """Separar un ejemplar que ya no se lee. Otra copia igual lo sustituye."""
        self.sql("UPDATE rutas SET tipo='error',problema='DISCO',gid=NULL,sha=NULL WHERE u=?",(u,))
        otra=self.escalar("SELECT u FROM rutas WHERE activo=1 AND gid=? ORDER BY rowid LIMIT 1",(g,),None)
        if otra is None:
            self.sql("DELETE FROM grupos WHERE gid=?",(g,))
        else:
            self.sql("UPDATE grupos SET primero=?,n=n-1 WHERE gid=?",(otra,g))
        self.avance["incidencias"]+=1

    def incorporar(self,r,aux=False):
        ruta=self.leer(r["ruta"])
        h=json.loads(r["firma"])
        with cerrar(self.ruta_fd(r)) as fd:
            if aux:
                tipo,fmt,problema="aux",extension(ruta),r["problema"]
            else:
                tipo,fmt,problema=detectar(fd,ruta)
                if tipo not in MEDIOS:
                    self.sql("UPDATE rutas SET tipo=?,formato=?,problema=? WHERE u=?",(tipo,fmt,problema,r["u"]))
                    return True
            estable(fd,h)
            if r["sha"] and r["u"] not in self.releer:
                sha=self.leer(r["sha"])
            else:
                self.cotejadas.pop(r["u"],None)
                sha=yield from self.bloques_hash(fd,h)
            g=self.id(("aux:"+r["u"]) if aux else str(h[2])+"/"+sha)
            if not aux:
                while rep:=self.sql("""SELECT a.* FROM grupos g JOIN rutas a ON a.u=g.primero
                          WHERE g.gid=? AND a.tam=? AND a.activo=1""",(g,h[2])).fetchone():
                    # Ya se compararon byte a byte y ninguna de las dos ha cambiado desde entonces.
                    if self.cotejadas.get(r["u"])==self.cotejadas.get(rep["u"])==g:
                        break
                    try:
                        iguales=yield from self.iguales(fd,h,rep)
                    except Ilegible:
                        self.retirar(g,rep["u"])
                        continue
                    if not iguales:
                        g=self.id(g+"/"+r["u"])
                        problema="INTEGRIDAD"
                    break
                self.sql("""INSERT INTO grupos(gid,primero,n) VALUES(?,?,1)
                            ON CONFLICT(gid) DO UPDATE SET n=n+1""",(g,r["u"]))
            estable(fd,h)
            self.sql("""UPDATE rutas SET tipo=?,formato=?,sha=?,gid=?,problema=? WHERE u=?""",
                (tipo,fmt,self.cod(sha),g,problema,r["u"]))
        return True

    def relacion(self,a,b,clase,segura):
        if a["u"]==b["u"]:
            return
        self.sql("INSERT OR REPLACE INTO relaciones VALUES(?,?,?,?)",(a["u"],b["u"],clase,int(segura)))
        if not segura:
            self.sql("UPDATE grupos SET duda=1 WHERE gid IN (?,?)",(a["gid"],b["gid"]))
            return
        anterior=a["conjunto"]
        siguiente=b["conjunto"]
        ident=anterior or siguiente or self.id("conjunto:"+a["u"])
        if anterior and siguiente and anterior!=siguiente:
            self.sql("UPDATE rutas SET conjunto=? WHERE activo=1 AND conjunto=?",(ident,siguiente))
        self.sql("UPDATE rutas SET conjunto=?,relacion=? WHERE u IN (?,?)",(ident,clase,a["u"],b["u"]))

    def auxiliares(self,r):
        # Un JSON solo es candidato si la parte anterior al sufijo es el nombre
        # exacto (con extensión) de un medio de la misma carpeta.
        x=r["formato"]
        candidatos=self.sql("""SELECT * FROM rutas WHERE activo=1 AND nombre=? AND
              tipo IN ('foto','video') LIMIT 3""",(r["base"],)).fetchall()
        directo=bool(candidatos)
        if x!="json" and not candidatos:
            candidatos=self.sql("""SELECT * FROM rutas WHERE activo=1 AND base=? AND
              tipo IN ('foto','video') LIMIT 3""",(r["base"],)).fetchall()
        if x=="json" and not directo:
            cercano=self.escalar("""SELECT 1 FROM rutas WHERE activo=1 AND base=?
                              AND tipo IN ('foto','video') LIMIT 1""",(r["base"],))
            self.sql("UPDATE rutas SET tipo='omitido',problema=? WHERE u=?",
                     ("AUX_DUDA" if cercano else "DOCUMENTO",r["u"]))
            return
        if x=="aae":
            candidatos=[v for v in candidatos if v["tipo"]=="foto"]
        if x=="xmp" and len(candidatos)>1:
            raw=[a for a in candidatos if a["formato"]=="raw"]
            if len(raw)==1:
                candidatos=raw
        seguro=len(candidatos)==1
        if not seguro:
            self.incidir(r["u"],"AUX_DUDA")
            r=self.por_uid(r["u"])
        yield from self.incorporar(r,True)
        for a in candidatos:
            self.relacion(a,self.por_uid(r["u"]),x.upper(),seguro)
        return True

    def identificar(self,aux=False):
        tipo="posible" if aux else "candidato"
        cant=self.escalar("SELECT count(*) FROM rutas WHERE activo=1 AND tipo=?",(tipo,))
        self.fase("Auxiliares" if aux else "Firmas, SHA-256 y bytes",cant)
        # Recorre por rowid en lotes para no invalidar un cursor al cambiar el tipo.
        desde=0
        fallidos=0
        while True:
            lote=self.sql("""SELECT rowid AS pos,* FROM rutas NOT INDEXED
                        WHERE rowid>? AND activo=1 AND tipo=? ORDER BY rowid LIMIT 128""",(desde,tipo)).fetchall()
            if not lote:
                break
            for r in lote:
                desde=r["pos"]
                try:
                    if aux:
                        leido=yield from self.auxiliares(r)
                    else:
                        leido=yield from self.incorporar(r)
                    if leido:
                        fallidos=0
                except (OSError,Fallo) as e:
                    # Un sector ilegible no debe impedir revisar el resto. Varios
                    # fallos seguidos indican un disco ausente o averiado.
                    fallidos+=codigo(e)=="DISCO"
                    if (codigo(e) in ("PROTECCION","CERRADO","EXCLUIDA","CAMBIO","PERFIL","MONTAJE","ENLACE")
                            or codigo(e)=="DISCO" and isinstance(e,OSError) and e.errno!=errno.EIO
                            or fallidos>=ERRORES_SEGUIDOS):
                        raise
                    # Tras un error de disco no se confía en una suma anterior.
                    self.sql("""UPDATE rutas SET tipo='error',problema=?1,
                        sha=CASE WHEN ?1<>'DISCO' THEN sha END WHERE u=?2""",(codigo(e),r["u"]))
                    self.avance["incidencias"]+=1
                self.avance["hechos"]+=1
                yield
            self.confirmar()

    def solicitar(self,fd,r,accion="analizar",lado=None,t=0,suelta=False):
        c=PERFILES[self.opciones["perfil"]]
        d=pedir(self.medios,"medio",fd=fd,accion=accion,t=t,lado=lado or c["lado"],
              tipo=r["tipo"],formato=r["formato"],mb=c["mb"],muestras=c["muestras"],
              refinar=c["refinar"],ocr=self.opciones["ocr"] and not suelta,caras=False,
              clave=self.clave_palabras().hex() if accion=="analizar" and not self.memoria and not suelta else "")
        # Solo informa. Los resultados no dependen de quién calcule.
        self.motor.update(grafica=d.get("grafica",""),codigo=d.get("codigo",0))
        return ipc(d)

    def leer_medio(self,fd,r,accion="meta",lado=None,t=0):
        with self.solicitar(fd,r,accion,lado,t) as canal:
            z=recibir(canal)
            comprobar(not z.get("error"),z.get("error","ANALISIS"))
            return z

    def aplicar_resultado(self,gid,res):
        self.avance["parciales"]+=int(res.get("parcial") is True)
        m=res.get("meta",{})
        estado=res.get("estado","ANALISIS")
        privada=int(res.get("privado",True))
        fecha=m.get("fecha","")
        dispositivo=m.get("dispositivo","")
        dia=fecha[:10] if not privada else ""
        self.sql("""UPDATE grupos SET privado=?,estado=?,fecha=?,dispositivo=?,w=?,h=?,
            duracion=?,luz=?,nitidez=?,marca=coalesce((SELECT cast(v AS INTEGER) FROM manual WHERE gid=? AND k=-1),0)
            WHERE gid=?""",
            (privada,estado,dia,self.id(dispositivo) if dispositivo else "",m.get("w",0),m.get("h",0),
             m.get("duracion",0),m.get("luz",100),m.get("nitidez",1000),gid,gid))
        ids=m.get("vinculo")
        toma=fecha+"|"+dispositivo if fecha and dispositivo else None
        self.sql("UPDATE rutas SET vinculo=?,toma=? WHERE activo=1 AND gid=?",
                 (self.id(ids) if ids else "",self.id(toma) if toma else "",gid))
        self.etiquetar(gid,res)

    def elegir_muestra(self,cantidad,limite):
        # La primera pasada cubre carpetas, formatos y épocas del sistema de
        # archivos. La segunda solo puntúa hasta 192 candidatos permitidos.
        n=min(cantidad,limite*2)
        self.fase("Diversidad de la muestra",n)
        candidatos=[]
        filas=self.sql("""SELECT r.*,g.rowid AS fila FROM grupos g JOIN rutas r ON r.u=g.primero
            ORDER BY row_number() OVER(PARTITION BY carpeta,formato,
               CAST(json_extract(firma,'$[3]')/31557600000000000 AS INT) ORDER BY u),u LIMIT ?""",(n,)).fetchall()
        if n<=limite:
            return filas
        ini=self.reloj()
        for r in filas:
            senales={}
            with cerrar(self.ruta_fd(r)) as fd:
                canal=self.solicitar(fd,r,"estrato",192)
                try:
                    while not select.select([canal],[],[],.035)[0]:
                        yield
                    try:
                        senales=recibir(canal)
                    except (Fallo,OSError) as e:
                        if codigo(e)!="CERRADO":
                            raise
                    error=senales.get("error")
                    if error and error not in ("ANALISIS","LIMITE","INTERNO"):
                        raise Fallo(error)
                    estable(fd,json.loads(r["firma"]))
                finally:
                    interrumpir_canales((canal,))
            # Sin EXIF se conserva solo la diversidad de la primera pasada.
            # Los descriptores de escena no salen de esta selección en memoria.
            claves=(senales.get("camara"),senales.get("anio"),tuple(senales.get("escena",())),
                    r["formato"],r["tipo"],r["carpeta"])
            candidatos.append((r,claves))
            self.avance["hechos"]+=1
            yield
        seleccion,cuentas=diversificar(candidatos,limite)
        self.diversidad=dict(cuentas,candidatos=n,segundos=self.reloj()-ini)
        return seleccion

    def preparar_motor(self):
        self.fase("Comprobando motores locales")
        enviar(self.medios,dict(op="cargar",caras=self.opciones["caras"],modelo=self.opciones["modelo"],
                                grafica=self.grafica))
        # La primera inferencia usa un patrón sintético. Se puede consultar el
        # progreso mientras se prepara. No dejar una respuesta para otro perfil.
        try:
            while not select.select([self.medios],[],[],.035)[0]:
                yield
        finally:
            self.motor=recibir(self.medios)
        comprobar("error" not in self.motor,self.motor.get("error","PROTECCION"))
        if recinto.FLATPAK:
            # The worker must complete its bounded synthetic inference. An
            # unavailable engine must not silently demote an entire collection.
            for k in ("clip","ocr","caras"):
                if k=="clip" or self.opciones[k]:
                    comprobar(self.motor.get(k) is True,"MODELO")

    def version_actual(self):
        return VERSION+"/"+self.id(serializar([self.opciones["modelo"],self.opciones["perfil"],self.opciones["ocr"],
            self.motor["clip"],self.motor["ocr"]]))

    def por_turnos(self):
        """Fotos y vídeos repartidos por igual, y solo fotos en el último tramo.

        Un vídeo tarda mucho más que una foto. Si varios coinciden al final, el
        análisis acaba con casi todos los procesos y la tarjeta parados."""
        orden=[n for n, in self.sql("""SELECT fila FROM (SELECT g.rowid AS fila,
               (row_number() OVER(PARTITION BY r.tipo='video' ORDER BY g.rowid)-.5)
               /count(*) OVER(PARTITION BY r.tipo='video')*CASE WHEN r.tipo='video' THEN .9 ELSE 1 END AS turno
               FROM grupos g JOIN rutas r ON r.u=g.primero) ORDER BY turno,fila""")]
        for n in orden:
            r=self.sql("SELECT r.*,g.rowid AS fila FROM grupos g JOIN rutas r ON r.u=g.primero WHERE g.rowid=?",(n,)).fetchone()
            if r:
                yield r

    def analizar(self,muestra):
        cant=self.escalar("SELECT count(*) FROM grupos")
        muestra=min(cant,96) if muestra else 0
        if not recinto.FLATPAK:
            yield from self.preparar_motor()
        # La detección se invalida si cambian los modelos utilizables, la
        # privacidad o el muestreo. El número de procesos no altera el modelo.
        # Las caras se miran aparte y no cambian nada de esto.
        self.version=self.version_actual()
        self.guardar("version",self.version)
        self.diversidad={}
        # Los ejemplos se aplican tras resolver la privacidad de todas las
        # asociaciones del perfil actual. No se hereda una lista de otro perfil.
        self.referencias={}
        maximo=min(PERFILES[self.opciones["perfil"]]["procesos"],self.opciones["procesos"])
        curso={}
        repetir=None
        fallidos=0
        inicio=0
        if muestra:
            seleccion=yield from self.elegir_muestra(cant,muestra)
            cursor=iter(seleccion)
        else:
            cursor=self.por_turnos()
        self.rumbo.conocidas=self.escalar("SELECT count(*) FROM grupos g JOIN resultados r ON r.gid=g.gid WHERE r.version=?",(self.version,))
        self.fase("Muestra visual" if muestra else "Clasificando por temas",muestra or cant)
        inicio_visual=self.reloj()
        agotado=False
        try:
            while not agotado or curso:
                while len(curso)<maximo and not agotado:
                    r,repetir=repetir or next(cursor,None),None
                    if not r:
                        agotado=True
                        break
                    g=r["gid"]
                    prev=self.resultado(g)
                    if prev and prev.get("estado")=="OK" and not prev.get("recalcular"):
                        self.aplicar_resultado(g,prev)
                        self.avance["reusados"]+=1
                        self.avance["hechos"]+=1
                        yield
                        continue
                    fd=None
                    try:
                        fd=self.ruta_fd(r)
                        s=self.solicitar(fd,r)
                    except BaseException as e:
                        if fd is not None:
                            os.close(fd)
                        if codigo(e)=="OCUPADO" and curso:
                            # Sin memoria para otro trabajo. Terminar los que
                            # ya están en curso y seguir con menos procesos.
                            maximo=len(curso)
                            repetir=r
                            break
                        fallidos+=codigo(e)=="DISCO"
                        if codigo(e)!="DISCO" or fallidos>=ERRORES_SEGUIDOS:
                            raise
                        # Queda pendiente y protegido, igual que un medio dañado.
                        fallo={"estado":"ANALISIS","privado":True,"puntos":{}}
                        self.sql("INSERT OR REPLACE INTO resultados VALUES(?,?,?)",(g,self.version,self.cod(fallo)))
                        self.aplicar_resultado(g,fallo)
                        self.avance["incidencias"]+=1
                        self.avance["hechos"]+=1
                        yield
                        continue
                    fallidos=0
                    curso[s]=(r,fd,self.reloj())
                if not curso:
                    break
                listos=select.select(list(curso),[],[],.025)[0]
                for s in listos:
                    r,fd,ini=curso.pop(s)
                    g=r["gid"]
                    with s,cerrar(fd):
                        try:
                            resultado=recibir(s)
                            if resultado.get("error"):
                                raise Fallo(resultado["error"])
                            comprobar("estado" in resultado,"ANALISIS")
                        except (Fallo,OSError) as e:
                            if codigo(e) in ("PROTECCION","CAMBIO"):
                                raise
                            resultado={"estado":"ANALISIS","privado":True,"puntos":{}}
                            self.avance["incidencias"]+=1
                        estable(fd,json.loads(r["firma"]))
                    self.avance["video" if r["tipo"]=="video" else "ia"]+=self.reloj()-ini
                    self.avance["n_"+r["tipo"]]+=1
                    self.avance["fotogramas"]+=len(resultado.get("momentos",[]))
                    self.anotar_busca(g,resultado)
                    self.sql("INSERT OR REPLACE INTO resultados VALUES(?,?,?)",(g,self.version,self.cod(resultado)))
                    self.aplicar_resultado(g,resultado)
                    self.avance["hechos"]+=1
                    self.avance["rss"]=max(self.avance["rss"],resultado.get("rss",0))
                    demora=PERFILES[self.opciones["perfil"]]["pausa"]
                    if demora:
                        time.sleep(demora)
                if self.avance["hechos"]>=inicio+32:
                    self.confirmar()
                    inicio=self.avance["hechos"]
                yield
        finally:
            # Cerrar el sentido de envío notifica la cancelación a todos los
            # trabajos ya delegados. Esperar al cierre de sus lectores antes
            # de confirmar la parada o permitir cambiar de perfil.
            for _,fd,_ in curso.values():
                os.close(fd)
            interrumpir_canales(curso)
        self.tiempo_visual=self.reloj()-inicio_visual
        self.confirmar()

    def rendimiento(self,muestra):
        a=self.avance
        resto=dict(self.sql("""SELECT r.tipo,count(*) FROM grupos g JOIN rutas r ON r.u=g.primero
            WHERE g.estado='PENDIENTE' GROUP BY r.tipo"""))
        t={k:a[k] for k in ("lectura","bytes","ia","video","n_foto","n_video","fotogramas","reusados","parciales","rss")}
        t.update(segundos=self.reloj()-self.inicio,visual=self.tiempo_visual,muestra=muestra,
                 procesos=self.opciones["procesos"],
                 motor="GPU" if self.motor.get("grafica","") not in SIN_TARJETA else "CPU",modelo=self.opciones["modelo"],
                 perfil=self.opciones["perfil"],resto=resto,estimacion={},diversidad=self.diversidad)
        # Se mide la concurrencia efectiva en vez de dividir por hilos teóricos.
        # Es carga visual estimada. Una relectura y verificación se miden aparte.
        if muestra and self.motor["clip"]:
            factor=self.tiempo_visual/max(.001,a["ia"]+a["video"])
            for tipo,clave in (("foto","ia"),("video","video")):
                num=a["n_"+tipo]
                if num>=5 and resto.get(tipo) and a[clave]>0:
                    t["estimacion"][tipo]=round(factor*a[clave]*resto[tipo]/num,2)
        self.guardar("rendimiento",t)

    def asociaciones(self):
        self.fase("Relacionando archivos que van juntos",self.escalar("SELECT count(*) FROM rutas WHERE activo=1 AND tipo='foto'"))
        # No se asocia una foto a un vídeo por parecido del nombre.
        for r in self.sql("""SELECT * FROM rutas WHERE activo=1 AND tipo='foto' AND gid IS NOT NULL"""):
            candidatos=[]
            if r["vinculo"]:
                candidatos=self.sql("""SELECT * FROM rutas WHERE activo=1 AND vinculo=?
                        AND tipo='video' ORDER BY carpeta<>? LIMIT 3""",(r["vinculo"],r["carpeta"])).fetchall()
                cercanas=[v for v in candidatos if r["carpeta"]==v["carpeta"]]
                if cercanas:
                    candidatos=cercanas
                for c in candidatos:
                    self.relacion(self.por_uid(r["u"]),c,"LIVE",len(candidatos)==1)
            if not candidatos or r["formato"]=="raw":
                vecinas=self.sql("""SELECT * FROM rutas WHERE activo=1 AND base=? AND u<>?
                    AND tipo IN ('foto','video') LIMIT 12""",(r["base"],r["u"])).fetchall()
                for b in vecinas:
                    if b["tipo"]=="video":
                        self.relacion(self.por_uid(r["u"]),b,"LIVE",False)
                    elif r["formato"]=="raw" and b["formato"]=="jpeg":
                        self.relacion(self.por_uid(r["u"]),b,"RAW_JPEG",bool(r["toma"] and r["toma"]==b["toma"]))
            self.avance["hechos"]+=1
            yield
        for g,n in self.sql("SELECT gid,n FROM grupos WHERE n>1"):
            self.representar(g)
            yield
        self.propagar()
        self.confirmar()

    def representar(self,g):
        manual=self.escalar("SELECT v FROM manual WHERE gid=? AND k=-3",(g,),"")
        u=self.escalar("""SELECT u FROM rutas WHERE gid=? AND activo=1
           ORDER BY u=? DESC,conjunto<>'' DESC,u LIMIT 1""",(g,manual),None)
        comprobar(u is not None,"EXCLUIDA")
        self.sql("UPDATE grupos SET primero=? WHERE gid=?",(u,g))

    def propagar(self):
        # Cierre transitivo, sin mezclar una relación débil con una identidad exacta.
        # CROSS JOIN fija el orden en SQLite. Empezar por las relaciones reales
        # evita un producto cartesiano de las rutas en bibliotecas grandes.
        self.sql("CREATE TEMP TABLE IF NOT EXISTS proteger(gid TEXT PRIMARY KEY) WITHOUT ROWID")
        self.sql("DELETE FROM proteger")
        self.sql("""WITH RECURSIVE lazos(a,b) AS (
          SELECT x.gid,y.gid FROM relaciones l CROSS JOIN rutas x ON l.a=x.u CROSS JOIN rutas y ON l.b=y.u
            WHERE x.activo=1 AND y.activo=1
          UNION SELECT y.gid,x.gid FROM relaciones l CROSS JOIN rutas x ON l.a=x.u CROSS JOIN rutas y ON l.b=y.u
            WHERE x.activo=1 AND y.activo=1
          ), protegidos(gid) AS (SELECT gid FROM grupos WHERE privado=1 OR estado<>'OK'
              OR gid IN (SELECT gid FROM manual WHERE k IN ("""+_PROTEGEN+""",-1011) AND v='1')
              UNION SELECT b FROM lazos JOIN protegidos p ON p.gid=lazos.a)
          INSERT INTO proteger SELECT gid FROM grupos WHERE privado=0 AND gid IN (SELECT gid FROM protegidos)""")
        for g, in self.sql("SELECT gid FROM proteger"):
            res=self.resultado(g)
            if res:
                res.pop("caras",None)
                res.pop("vector",None)
                res.get("meta",{}).pop("dh",None)
                res["recalcular"]=True
                self.sql("UPDATE resultados SET dato=? WHERE gid=?",(self.cod(res),g))
        self.sql("UPDATE grupos SET privado=1,fecha='',similar='' WHERE gid IN (SELECT gid FROM proteger)")
        if self.escalar("SELECT 1 FROM proteger LIMIT 1"):
            # Evitar que una protección manual deje un conjunto de una foto
            # o que se emplee un identificador protegido para navegar.
            self.sql("""WITH afectados AS MATERIALIZED (
                SELECT similar AS s,count(*) AS n,min(gid) AS nuevo FROM grupos
                WHERE similar<>'' AND privado=0 GROUP BY similar
                HAVING count(*)<2 OR similar IN (SELECT gid FROM proteger))
                UPDATE grupos SET similar=(SELECT CASE WHEN n<2 THEN '' ELSE nuevo END
                FROM afectados WHERE s=grupos.similar) WHERE similar IN (SELECT s FROM afectados)""")
        self.sql("DELETE FROM indice WHERE gid IN (SELECT gid FROM proteger)")
        self.sql("DELETE FROM rostros WHERE gid IN (SELECT gid FROM grupos WHERE privado=1)")
        self.referencias={}

    def retomar(self,q):
        """Abrir lo que ya está analizado, sin volver a mirar las fotos.

        Si la IA, las carpetas o el disco no son los de entonces, se analiza como siempre."""
        yield from self.preparar_motor()
        igual=(self.cargar("listo",False) and self.cargar("perfil")==q["perfil_id"] and
               self.version_actual()==self.version and self.siguen_ahi())
        if not igual:
            self.operacion="analisis"
            self.rumbo.operacion="analisis"
            yield from self.ejecutar_analisis(dict(q,modo="reanudar"))
            return
        self.guardar("opciones",self.opciones)
        self.preparar_referencias()
        self.confirmar()
        # Si la segunda IA se quedó a medias, sigue por donde iba.
        if q.get("repaso") is True and not self.cargar("muestra",False) and not self.memoria:
            yield from self.repasar()

    def siguen_ahi(self):
        """Unas cuantas fotos repartidas. Basta con que alguna siga como estaba."""
        pasos=self.escalar("SELECT max(rowid) FROM grupos")
        for i in range(16):
            r=self.sql("""SELECT r.* FROM grupos g JOIN rutas r ON r.u=g.primero
                          WHERE g.rowid>=? AND r.activo=1 ORDER BY g.rowid LIMIT 1""",(1+pasos*i//16,)).fetchone()
            try:
                if r:
                    os.close(self.ruta_fd(r))
                    return True
            except (OSError,Fallo) as e:
                if codigo(e) in ("PROTECCION","CERRADO","EXCLUIDA"):
                    raise
        return not pasos

    def ejecutar_analisis(self,q):
        self.guardar("opciones",self.opciones)
        self.invalidar()
        self.guardar("exclusiones",q["exclusiones"])
        self.guardar("perfil",q["perfil_id"])
        self.guardar("pendiente","analisis")
        self.confirmar()
        if recinto.FLATPAK:
            yield from self.preparar_motor()
        # Un grupo se escribe después de comparar sus bytes y deja de valer si el archivo cambia.
        # Se recuerda antes del inventario, que vuelve a apuntar todos los archivos.
        self.cotejadas=dict(self.sql("""SELECT u,gid FROM rutas WHERE sha IS NOT NULL
            AND gid IN (SELECT gid FROM rutas WHERE gid IS NOT NULL GROUP BY gid HAVING count(*)>1)""").fetchall())
        yield from self.listar()
        self.releer=frozenset(self.cargar("releer",[]))
        yield from self.identificar()
        yield from self.identificar(True)
        self.guardar("releer",[])
        self.avance["lectura"]=self.reloj()-self.inicio
        yield from self.analizar(q["modo"]=="muestra")
        yield from self.asociaciones()
        self.preparar_referencias()
        if self.opciones["caras"] and self.motor.get("caras"):
            yield from self.mirar_caras()
            yield from self.juntar_caras()
        yield from self.indizar()
        if recinto.FLATPAK:
            yield from self.revisar_vigencia()
        self.rendimiento(q["modo"]=="muestra")
        self.guardar_ritmos()
        self.guardar("listo",True)
        self.guardar("muestra",q["modo"]=="muestra")
        self.guardar("pendiente","")
        self.confirmar()
        # Desde aquí todo está guardado y se puede ver. Repasar las dudas es un añadido.
        if q.get("repaso") is True and q["modo"]!="muestra" and not self.memoria:
            yield from self.repasar()
