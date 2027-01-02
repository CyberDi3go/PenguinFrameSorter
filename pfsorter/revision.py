"""Índices locales, consultas paginadas y correcciones sin modificar la colección."""
import base64
import collections
import itertools
import os
import re
import select
import unicodedata
from datetime import datetime
import numpy as np
from base import *
from caras import Caras,LADO_CARAS
from conceptos import muestra_tema,PERFILES
from inventario import interrumpir_canales
from temas import TEMAS,CARPETAS,HOJAS,PROTEGEN,PALABRAS,PALABRAS_CARPETA

# Donde va lo que no encaja en ningún otro tema.
SIN_NADA=281
# Por encima, la segunda IA ya no mejora a la primera y no se le pregunta.
MUY_SEGURA=.92
# Parecido entre vectores a partir del que un ejemplo corregido a mano cuenta.
# Con este valor, el 98,5 % de las parejas
# medidas con imágenes públicas compartía tema.
EJEMPLO={"preciso":.78}
MARGEN_EJEMPLO,PENDIENTE_EJEMPLO=.04,2.5
_PROTEGEN=",".join(map(str,PROTEGEN))

# Las listas que se pueden pedir. Cualquier otra se rechaza.
LISTAS=("Biblioteca","Repetidas","Similares y ráfagas","No se pudo analizar","Revisión privada",
        "Apartadas","Conservadas","Con personas","Todas las rutas")
# Lo que no se pudo abrir y nadie ha colocado a mano. Todo lo demás tiene su carpeta.
SIN_ABRIR="g.estado NOT IN ('OK','PENDIENTE') AND NOT EXISTS(SELECT 1 FROM etiquetas e WHERE e.gid=g.gid AND e.aceptada=1)"

# Formas que se pueden pedir. Lo casi cuadrado cuenta como cuadrado.
FORMAS={"vertical":"g.h>g.w*1.05","horizontal":"g.w>g.h*1.05","cuadrada":"g.w<=g.h*1.05 AND g.h<=g.w*1.05","panoramica":"(g.w>=g.h*2 OR g.h>=g.w*2)"}

def simple(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.casefold()) if not unicodedata.combining(c))

def vector(s):
    return np.frombuffer(base64.b64decode(s),dtype="<f2").astype("f")

def fragmentos(dh):
    return [str(i)+dh[i:i+4] for i in range(0,16,4)]

def _indice(palabras):
    return {p:k for k,lista in palabras.items() for p in lista.split()}

_TEMAS,_CARPETAS=_indice(PALABRAS),_indice(PALABRAS_CARPETA)

def texto_categorias(s,nombres):
    # Search in either language, whatever the current display language. None
    # of these aliases is derived from OCR, file contents or search history.
    consulta=re.sub(r"\bvideo[\s-]*(games?|juegos?)\b","videogames",simple(s))
    t=re.findall(r"[a-z0-9]+",consulta)
    fotos="foto fotos imagen imagenes photo photos picture pictures image images photograph photographs".split()
    videos="video videos grabacion grabaciones movie movies recording recordings footage".split()
    tipo="video" if set(t).intersection(videos) else "foto" if set(t).intersection(fotos) else ""
    ks=set()
    for palabra in t:
        if palabra in _TEMAS:
            ks.add(_TEMAS[palabra])
        if palabra in _CARPETAS:
            ks.update(HOJAS[_CARPETAS[palabra]])
    for k,n in nombres.items():
        if k not in TEMAS and simple(n) in simple(s):
            ks.add(k)
    return tipo,sorted(ks)

class Revision:
    def preparar_referencias(self):
        self.referencias={}
        self.umbrales={k:u for k,_,u in self.categorias()}
        # Ninguna reserva (k < -1000) alimenta el ajuste. Los grupos que sí
        # participaron se recuerdan incluso tras deshacer una corrección.
        self.sql("""INSERT OR IGNORE INTO utilizados SELECT DISTINCT m.gid
              FROM manual m JOIN grupos g ON g.gid=m.gid WHERE m.k>0 AND g.privado=0""")
        for k in self.umbrales:
            for valor in ("1","-1"):
                muestras=[]
                for fila in self.sql("""SELECT r.dato FROM manual m JOIN grupos g ON g.gid=m.gid
                       JOIN resultados r ON r.gid=m.gid WHERE g.privado=0 AND m.k=? AND m.v=? AND r.version=?
                       ORDER BY m.gid LIMIT 48""",(k,valor,self.version)):
                    d=self.leer(fila[0])
                    if d.get("vector") and not d.get("privado",True):
                        muestras.append(vector(d["vector"]))
                if muestras:
                    self.referencias[k,valor]=np.array(muestras,dtype="f")

    def etiquetar(self,g,res):
        """Un solo tema por contenido. Lo que una persona decide manda siempre.

        The best automatic topic always wins, however low its score, so nothing
        is left for the person to review. Low scores are what the second AI
        looks at. The sensitive-document signal never sends anything to a
        place of its own.
        """
        puntos={int(k):list(v) for k,v in res.get("puntos",{}).items()}
        if self.referencias and res.get("vector"):
            v=vector(res["vector"])
            minimo=EJEMPLO[self.opciones.get("modelo","preciso")]
            for (k,valor),ej in self.referencias.items():
                # Dos fotos en las que no se ve nada no enseñan nada sobre otra. Una del cielo de noche se les parece.
                if valor!="1" or k==11 or k in TEMAS and TEMAS[k][3] in ("ref","nada"):
                    continue
                cerca=float(np.max(ej@v))
                otros=self.referencias.get((k,"-1"))
                if otros is not None and float(np.max(otros@v))>cerca-MARGEN_EJEMPLO:
                    continue
                if cerca>minimo:
                    ev=min(.9,.35+(cerca-minimo)*PENDIENTE_EJEMPLO)
                    if ev>puntos.get(k,[0])[0]:
                        puntos[k]=[ev,5]
        manual={k:int(v) for k,v in self.sql("SELECT k,v FROM manual WHERE gid=? AND k>0",(g,))}
        etiquetas={k:(float(v),6,v) for k,v in manual.items() if k in self.umbrales}
        # Lo sensible nunca es un sitio aparte. La protección va en grupos.privado.
        puntos.pop(11,None)
        if not any(v==1 for v in manual.values()):
            libres=[(-v,k,m) for k,(v,m) in puntos.items() if k in self.umbrales and k not in manual
                    and not (k in TEMAS and TEMAS[k][3]=="ref")]
            if libres:
                valor,k,motivo=min(libres)
                etiquetas[k]=(-valor,motivo,1)
            elif "puntos" in res and res.get("estado","OK")=="OK":
                # No se ve nada, o la persona dijo que ahí no va. Le toca el siguiente más probable.
                k=next((k for k in (*res.get("cerca",[]),SIN_NADA,*sorted(self.umbrales))
                        if k in self.umbrales and k not in manual and not (k in TEMAS and TEMAS[k][3] in ("ref","priv"))),0)
                if k:
                    etiquetas[k]=(0.,1,1)
            # Lo que ha dicho la segunda IA. Un ejemplo de la persona pesa más.
            visto=res.get("repaso")
            if visto in self.umbrales and visto not in manual and not any(a==1 and m==5 for _,m,a in etiquetas.values()):
                etiquetas={k:v for k,v in etiquetas.items() if k in manual}
                etiquetas[visto]=(puntos.get(visto,[0])[0],10 if res.get("probable") else 9,1)
        self.sql("DELETE FROM etiquetas WHERE gid=?",(g,))
        for k,(valor,motivo,aceptada) in etiquetas.items():
            self.sql("INSERT INTO etiquetas VALUES(?,?,?,?,?)",(g,k,valor,motivo,aceptada))
        self.sql("UPDATE grupos SET maximo=? WHERE gid=?",
                 (max((v for v,_,ok in etiquetas.values() if ok==1),default=0),g))

    def rejilla(self):
        """Carpetas con sus fotos y una portada, y cuántos archivos no se abrieron.

        One pass over the labels, in distinct contents. The reply holds no
        path, name, date or text. A cover is only an identifier: asking for
        its preview still needs an explicit reveal when the content is
        sensitive. Public covers are preferred.
        """
        comprobar(self.cargar("listo",False),"REVISION")
        epoca=self.cargar("epoca")
        if self.rejilla_actual and self.rejilla_actual[0]==epoca:
            return self.rejilla_actual[1]
        hojas,carpetas={},{}
        def ficha(donde,clave):
            return donde.setdefault(clave,dict(n=0,protegidas=0,portada="",mejor=None,ultimo=None))
        def sumar(d,gid,privado,mejor,u):
            if d["ultimo"]!=gid:
                d["ultimo"]=gid
                d["n"]+=1
                d["protegidas"]+=privado
                if d["mejor"] is None or mejor<d["mejor"]:
                    d.update(mejor=mejor,portada=u)
        for gid,k,valor,privado,u,marca,luz,nitidez in self.sql("""
                SELECT e.gid,e.k,e.valor,g.privado,g.primero,g.marca,g.luz,g.nitidez
                FROM etiquetas e CROSS JOIN grupos g ON g.gid=e.gid
                WHERE e.aceptada=1 AND g.estado<>'PENDIENTE' ORDER BY e.gid,e.k"""):
            clara=48<=luz<=235 and nitidez>=26
            mejor=(marca<0,privado,not clara,-valor,u)
            sumar(ficha(hojas,k),gid,privado,mejor,u)
            if k in TEMAS:
                sumar(ficha(carpetas,TEMAS[k][0]),gid,privado,mejor,u)
        def fila(d):
            return {c:d[c] for c in ("n","protegidas","portada")}
        portada=self.escalar("""SELECT primero FROM grupos WHERE estado='OK' AND marca>=0
             ORDER BY privado,luz BETWEEN 48 AND 235 AND nitidez>=26 DESC,rowid LIMIT 1""",defecto="")
        r=dict(epoca=epoca,total=self.escalar("SELECT count(*) FROM grupos"),portada=portada,
               protegidas=self.escalar("SELECT count(*) FROM grupos WHERE privado=1 AND estado='OK'"),
               carpetas=[dict(fila(carpetas[c]),c=c,hojas=[dict(fila(hojas[k]),k=k)
                         for k,t in TEMAS.items() if t[0]==c and k in hojas]) for c,_,_ in CARPETAS if c in carpetas],
               propias=[dict(fila(hojas[k]),k=k) for k in sorted(hojas) if k not in TEMAS],
               fallidas=self.escalar("SELECT count(*) FROM grupos g WHERE "+SIN_ABRIR),
               repetidas=self.escalar("SELECT sum(n-1) FROM grupos"),
               repetidas_bytes=self.escalar("""SELECT sum(r.tam) FROM grupos g CROSS JOIN rutas r ON r.gid=g.gid
                    WHERE g.n>1 AND r.activo=1 AND r.u<>g.primero AND r.tipo IN ('foto','video')"""),
               parecidas=self.escalar("SELECT count(*) FROM grupos WHERE privado=0 AND similar<>''"))
        self.rejilla_actual=(epoca,r)
        return r

    def medicion(self):
        comprobar(self.cargar("listo",False),"REVISION")
        # Se excluye toda la componente de cada ejemplo usado para ajustar.
        # El coste es proporcional a las aristas conocidas, sin comparar parejas.
        self.sql("CREATE TEMP TABLE IF NOT EXISTS ajuste(gid TEXT PRIMARY KEY) WITHOUT ROWID")
        self.sql("DELETE FROM ajuste")
        if self.escalar("SELECT 1 FROM manual WHERE k < -1000 LIMIT 1"):
            self.sql("""WITH RECURSIVE lazos(a,b) AS (
                SELECT gid,similar FROM grupos WHERE similar<>''
                UNION SELECT similar,gid FROM grupos WHERE similar<>''
                UNION SELECT x.gid,y.gid FROM relaciones l CROSS JOIN rutas x ON l.a=x.u
                   CROSS JOIN rutas y ON l.b=y.u WHERE x.activo=1 AND y.activo=1
                UNION SELECT y.gid,x.gid FROM relaciones l CROSS JOIN rutas x ON l.a=x.u
                   CROSS JOIN rutas y ON l.b=y.u WHERE x.activo=1 AND y.activo=1
            ), entrenados(gid) AS (
                SELECT gid FROM grupos WHERE gid IN (SELECT gid FROM manual WHERE k>0 UNION SELECT gid FROM utilizados)
                UNION SELECT b FROM lazos JOIN entrenados e ON e.gid=lazos.a
            ) INSERT OR IGNORE INTO ajuste SELECT gid FROM entrenados WHERE gid IS NOT NULL""")
        categorias={}
        for k,_,umbral in self.categorias():
            categorias[k]=dict(k=k,vp=0,fp=0,fn=0,vn=0,pendientes=0,n=0,excluidos=0,umbral=umbral)
        for k,v,a,estado,usado in self.sql("""SELECT -1000-m.k,m.v,e.aceptada,g.estado,x.gid
              FROM manual m JOIN grupos g ON m.gid=g.gid
              LEFT JOIN etiquetas e ON e.gid=g.gid AND e.k=-1000-m.k
              LEFT JOIN ajuste x ON x.gid=g.gid WHERE m.k < -1000"""):
            r=categorias[k]
            if usado:
                r["excluidos"]+=1
                continue
            r["n"]+=1
            r["pendientes"]+=int(a==0 or estado!="OK")
            si=a==1 and estado=="OK"
            r[("vp" if v=="1" else "fp") if si else ("fn" if v=="1" else "vn")]+=1
        return {"filas":list(categorias.values())}

    def posible_rafaga(self,g,u,dh,meta):
        # La fecha solo da una vecindad de búsqueda. Hace falta parecido
        # visual y se conservan todas las entradas independientes.
        if not (meta.get("fecha") and meta.get("dispositivo") and meta.get("w") and meta.get("h")):
            return None
        try:
            dt=datetime.fromisoformat(meta["fecha"])
        except (ValueError,TypeError):
            return None
        carpeta=self.escalar("SELECT carpeta FROM rutas WHERE u=? AND activo=1 AND tipo='foto'",(u,),"")
        if not carpeta:
            return None
        sello=self.id(serializar([carpeta,meta["dispositivo"],meta["w"],meta["h"],str(dt.utcoffset())]))
        hora=((dt.toordinal()*86400+dt.hour*3600+dt.minute*60+dt.second)*1000000+dt.microsecond)
        anterior=None
        i=int(dh,16)
        for b,t,otro in self.sql("""SELECT dh,t,gid FROM rafaga WHERE sello=? AND t BETWEEN ? AND ?
                                  ORDER BY t,gid LIMIT 24""",(sello,hora-2000000,hora+2000000)):
            candidato=((int(b,16)^i).bit_count(),abs(t-hora),otro)
            if candidato[0]<=12 and (anterior is None or candidato<anterior):
                anterior=candidato
        self.sql("INSERT INTO rafaga VALUES(?,?,?,?)",(sello,hora,g,dh))
        return anterior[2] if anterior else None

    def enlazar_similares(self,g,otro,max_bits=6):
        # Validate against the first member as well. Neighbours alone can
        # form an arbitrarily long chain of increasingly different photos.
        referencia=self.escalar("SELECT similar FROM grupos WHERE gid=? AND privado=0",(otro,),None)
        if referencia is None:
            return False
        referencia=referencia or otro
        if not self.escalar("SELECT 1 FROM grupos WHERE gid=? AND privado=0",(referencia,)):
            return False
        a=self.resultado(g)
        b=self.resultado(referencia)
        if not a.get("vector") or not b.get("vector"):
            return False
        dh=a.get("meta",{}).get("dh")
        base=b.get("meta",{}).get("dh")
        if not (dh and base) or (int(dh,16)^int(base,16)).bit_count()>max_bits:
            return False
        # A low-detail or nearly uniform photograph can share its perceptual
        # hash with an unrelated scene. Require independent visual support.
        parecido=float(vector(a["vector"])@vector(b["vector"]))
        if not parecido>=(.78 if max_bits==12 else .86):
            return False
        self.sql("UPDATE grupos SET similar=? WHERE gid IN (?,?) AND privado=0",(referencia,g,otro))
        return True

    def semejantes(self,g,u,meta):
        dh=meta["dh"]
        cercano=self.posible_rafaga(g,u,dh,meta)
        if cercano and self.enlazar_similares(g,cercano,12):
            return
        partes=fragmentos(dh)
        i=int(dh,16)
        vistos=set()
        for k in partes:
            for otro,b in self.sql("SELECT gid,dh FROM indice WHERE b=? LIMIT 24",(k,)):
                if otro in vistos or (int(b,16)^i).bit_count()>6:
                    continue
                vistos.add(otro)
                if self.enlazar_similares(g,otro):
                    return
            # Keep work per item bounded even for a run of blank frames.
            if len(vistos)>=8:
                break
        for k in partes:
            self.sql("INSERT OR IGNORE INTO indice VALUES(?,?,?)",(k,g,dh))

    def indizar(self):
        self.fase("Similares y personas",self.escalar("SELECT count(*) FROM grupos WHERE privado=0"))
        # SQLite mantiene en memoria el índice temporal acotado por tiempo.
        # No se guardan en disco ni nuevas fechas ni datos de cámara.
        self.sql("""CREATE TEMP TABLE IF NOT EXISTS rafaga(sello TEXT,t INTEGER,gid TEXT,dh TEXT,
                     PRIMARY KEY(sello,t,gid)) WITHOUT ROWID""")
        self.sql("DELETE FROM rafaga")
        try:
            yield from self.indizar_publicas()
        finally:
            self.sql("DELETE FROM rafaga")

    def sin_papeles(self,g):
        """En un documento o un dato delicado no se miran caras."""
        return not self.escalar("SELECT 1 FROM etiquetas WHERE gid=? AND k IN ("+_PROTEGEN+") AND aceptada>=0",(g,))

    def mirar_caras(self):
        """Describir las caras de cada foto, varias a la vez. Cada una se guarda al terminar.

        What a photo is about never changes here. Having a face in it does not
        make it a portrait, and only the classifier decides the topic."""
        cola=[g for g, in self.sql("SELECT gid FROM grupos WHERE privado=0 AND estado='OK' ORDER BY rowid").fetchall()
              if "caras_verificadas" not in self.resultado(g) and self.sin_papeles(g)]
        self.fase("Buscando caras",len(cola))
        cola.reverse()
        maximo=min(PERFILES[self.opciones["perfil"]]["procesos"],self.opciones["procesos"])
        curso={}
        try:
            while cola or curso:
                while cola and len(curso)<maximo:
                    g=cola.pop()
                    r=self.por_uid(self.escalar("SELECT primero FROM grupos WHERE gid=?",(g,)))
                    fd=self.ruta_fd(r)
                    try:
                        curso[self.solicitar(fd,r,"rostros",LADO_CARAS)]=(g,fd)
                    except BaseException as e:
                        os.close(fd)
                        if codigo(e)!="OCUPADO" or not curso:
                            raise
                        # Sin memoria para otro. Se sigue con los que hay.
                        maximo=len(curso)
                        cola.append(g)
                for s in select.select(list(curso),[],[],.025)[0]:
                    g,fd=curso.pop(s)
                    with s,cerrar(fd):
                        try:
                            datos=recibir(s)
                            comprobar(not datos.get("error"),datos.get("error","ANALISIS"))
                            res=self.resultado(g)
                            res.update(caras=datos["caras"],caras_verificadas=True)
                            self.sql("UPDATE resultados SET dato=? WHERE gid=?",(self.cod(res),g))
                        except (Fallo,OSError) as e:
                            if codigo(e) in ("PROTECCION","CAMBIO"):
                                raise
                            self.avance["incidencias"]+=1
                    self.avance["hechos"]+=1
                    if self.avance["hechos"]%64==0:
                        self.confirmar()
                yield
        finally:
            for _,fd in curso.values():
                os.close(fd)
            interrumpir_canales(curso)
        self.confirmar()

    def juntar_caras(self):
        """Una persona por grupo de caras. Lo que alguien nombró o separó no se toca.

        Every face is compared again, so the result does not depend on the
        order in which photos arrived. The saved vectors are reused."""
        lista=self.sql("SELECT gid FROM grupos WHERE privado=0 AND estado='OK' ORDER BY rowid").fetchall()
        self.fase("Juntando las caras iguales",len(lista))
        dichas=dict(self.sql("SELECT id,persona FROM decisiones_cara"))
        filas,datos,fotos,fijas=[],[],[],{}
        for i,(g,) in enumerate(lista):
            veces=collections.Counter()
            for b,rect in self.resultado(g).get("caras",()) if self.sin_papeles(g) else ():
                # Dos recuadros con los mismos números siguen siendo dos caras.
                uid=self.id(g+"/cara/"+b+("/"+str(veces[b]) if veces[b] else ""))
                veces[b]+=1
                p=dichas.get(uid)
                filas.append([uid,g,p,self.cod(b),json.dumps(rect),int(p is not None)])
                if p!="":
                    if p:
                        fijas[len(datos)]=p
                    datos.append((len(filas)-1,vector(b)))
                    fotos.append(g)
            self.avance["hechos"]+=1
            if i%64==63:
                yield
        if datos:
            c=Caras(np.array([v for _,v in datos]),fotos,fijas)
            datos=[i for i,_ in datos]
            yield from c.juntar()
            for k,caras in enumerate(c.grupo):
                if caras:
                    p=c.fija[k] or min(filas[datos[i]][0] for i in caras)
                    for i in caras:
                        filas[datos[i]][2]=p
        self.sql("DELETE FROM rostros")
        for i in range(0,len(filas),2000):
            self.db.executemany("INSERT INTO rostros VALUES(?,?,?,?,?,?)",filas[i:i+2000])
            yield

    def agrupar(self):
        """Buscar las caras de una biblioteca ya clasificada, sin volver a analizarla."""
        self.cerrar_charla()
        previas=self.opciones
        self.opciones=dict(previas,caras=True)
        hecho=False
        try:
            yield from self.preparar_motor()
            comprobar(self.motor.get("caras"),"MODELO")
            yield from self.mirar_caras()
            yield from self.juntar_caras()
            self.guardar("opciones",self.opciones)
            hecho=True
        finally:
            if not hecho:
                # Lo ya mirado queda guardado y la próxima vez sigue desde ahí.
                self.opciones=previas
            self.resumen_actual=None
            self.guardar("epoca",self.cargar("epoca",0)+1)
            self.confirmar()

    def indizar_publicas(self):
        for g,u in self.sql("SELECT gid,primero FROM grupos WHERE privado=0 AND estado='OK' ORDER BY rowid"):
            res=self.resultado(g)
            if self.referencias:
                self.etiquetar(g,res)
            dh=res.get("meta",{}).get("dh")
            if dh:
                self.semejantes(g,u,res["meta"])
            self.avance["hechos"]+=1
            if self.avance["hechos"]%128==0:
                self.confirmar()
            yield

    def personas(self):
        """[clave, nombre, fotos]. Sin nombre mientras la persona no se lo ponga."""
        lista=[]
        if not self.cargar("listo",False) or not self.opciones.get("caras"):
            return lista
        if self.resumen_actual and self.resumen_actual[0]==self.cargar("epoca"):
            return self.resumen_actual[1]["personas"]
        for p,n,c in self.sql("""SELECT r.persona,p.nombre,count(DISTINCT r.gid) AS n FROM rostros r JOIN grupos g ON r.gid=g.gid
                LEFT JOIN personas p ON r.persona=p.persona WHERE g.privado=0 AND r.persona<>''
                GROUP BY r.persona ORDER BY p.nombre IS NOT NULL DESC,n DESC,r.persona LIMIT 500"""):
            lista.append([p,self.leer(n) if n else "",c])
        return lista

    def galeria_caras(self,q):
        """Las personas que más salen, con su cara más grande. Quien sale una vez va aparte."""
        comprobar(self.cargar("listo",False) and self.opciones.get("caras"),"SELECCION")
        sueltas=q.get("sueltas") is True
        if q.get("para") is not None:
            return self.quien_puede_ser(q["para"])
        nombradas=q.get("nombradas") is True
        solas="SELECT persona FROM rostros WHERE persona<>'' GROUP BY persona HAVING count(DISTINCT gid)=1"
        filas=[]
        for p,n,c,_,b,u in self.sql(f"""SELECT r.persona,nom.nombre,count(DISTINCT r.gid) AS veces,
            max(json_extract(r.region,'$[2]')*json_extract(r.region,'$[3]')),r.region,g.primero
            FROM rostros r JOIN grupos g ON r.gid=g.gid LEFT JOIN personas nom ON nom.persona=r.persona
            WHERE g.privado=0 AND g.estado='OK' AND r.persona<>'' GROUP BY r.persona
            HAVING {"nom.nombre IS NOT NULL" if nombradas else "veces=1 AND nom.nombre IS NULL" if sueltas else "veces>1 OR nom.nombre IS NOT NULL"}
            ORDER BY veces DESC,r.persona LIMIT 1000"""):
            filas.append(dict(p=p,nombre=self.leer(n) if n else "",n=c,u=u,caja=json.loads(b)))
        quedan=self.escalar(f"SELECT count(*) FROM ({solas}) WHERE persona NOT IN (SELECT persona FROM personas)")
        return dict(filas=filas,sueltas=quedan)

    def caras_de(self,p,grupos=None):
        """Caras de una persona o de unas fotos, sin repetir las lecturas del catálogo."""
        r=[]
        for g in (None,) if grupos is None else grupos:
            r+=self.sql("SELECT r.id,r.gid,r.persona,r.vec FROM rostros r JOIN grupos g ON g.gid=r.gid WHERE g.privado=0"+
                        (" AND r.persona=?" if p else "")+(" AND r.gid=?" if g is not None else "")+" LIMIT 1000",
                        ([p] if p else [])+([g] if g is not None else [])).fetchall()
        return r

    def rasgo(self,caras):
        """Cara media de unas cuantas, o None."""
        if not caras:
            return None
        v=np.mean([vector(self.leer(c)) for c in caras[:24]],axis=0)
        return v/max(1e-6,float(np.linalg.norm(v)))

    def quien_puede_ser(self,para):
        """Las personas con nombre, primero las que más se parecen a lo elegido."""
        comprobar(type(para) is dict and type(para.get("persona","")) is str and type(para.get("grupos",[])) is list and
                  len(para.get("grupos",[]))<=1000 and (para.get("persona") or para.get("grupos")),"SELECCION")
        filas=self.galeria_caras(dict(nombradas=True))["filas"]
        suyas=self.caras_de(para.get("persona",""),para["grupos"][:60] if para.get("grupos") else None)
        muestra=[vector(self.leer(v)) for *_,v in suyas[:60]]
        parecido={}
        if muestra:
            m=np.array(muestra)
            for f in filas:
                r=self.rasgo([v for *_,v in self.caras_de(f["p"])[:24]])
                parecido[f["p"]]=float((m@r).mean() if para.get("persona") else (m@r).max()) if r is not None else -1.
        filas=[f for f in filas if f["p"]!=para.get("persona")]
        filas.sort(key=lambda f:(-parecido.get(f["p"],-1.),-f["n"]))
        return dict(filas=filas,sueltas=0,caras=len(suyas))

    def asignar_cara(self,q):
        """Decir de quién son unas fotos sueltas. Con varias caras en una foto, se
        elige la que se parece a esa persona, y si no está claro no se toca."""
        grupos=q["grupos"]
        nombre=mostrar(q.get("nombre","")).strip()[:80]
        comprobar(type(grupos) is list and 1<=len(grupos)<=1000 and nombre,"SELECCION")
        origen=q.get("persona","")
        lote=1+self.escalar("SELECT max(lote) FROM historial")
        fotos={g:self.caras_de(origen,[g]) for g in dict.fromkeys(grupos)}
        if q.get("cara"):
            # La persona ha señalado cuál de las caras de la foto es.
            fotos={g:[c for c in caras if c[0]==q["cara"]] for g,caras in fotos.items()}
        destino=next((p for p,n in self.sql("SELECT persona,nombre FROM personas").fetchall()
                      if simple(self.leer(n))==simple(nombre)),"")
        ejemplos=[c[3] for c in self.caras_de(destino)] if destino else []
        ref=self.rasgo(ejemplos or [c[0][3] for c in fotos.values() if len(c)==1])
        elegidas,dudosas,vacias=[],0,0
        for caras in fotos.values():
            if not caras:
                vacias+=1
            elif len(caras)==1:
                elegidas.append(caras[0])
            else:
                s=sorted(((float(vector(self.leer(c[3]))@ref),c) for c in caras),key=lambda x:-x[0]) if ref is not None else []
                if s and s[0][0]>=.3 and s[0][0]-s[1][0]>=.1:
                    elegidas.append(s[0][1])
                else:
                    dudosas+=1
        if elegidas:
            if not destino:
                destino=os.urandom(16).hex()
                self.sql("INSERT INTO historial VALUES(?,?,?,?)",(lote,destino,-5,None))
                self.sql("INSERT INTO personas VALUES(?,?)",(destino,self.cod(nombre)))
            for i,*_ in elegidas:
                self.sql("INSERT INTO historial SELECT ?,id,-4,json_array(persona,manual) FROM rostros WHERE id=?",(lote,i))
                self.sql("UPDATE rostros SET persona=?,manual=1 WHERE id=?",(destino,i))
                self.sql("INSERT OR REPLACE INTO decisiones_cara SELECT id,gid,persona FROM rostros WHERE id=?",(i,))
            self.guardar("epoca",1+self.cargar("epoca",0))
            self.confirmar()
        caras=[]
        if dudosas==len(fotos)==1:
            u=self.escalar("SELECT primero FROM grupos WHERE gid=?",(grupos[0],))
            caras=[dict(id=i,u=u,caja=json.loads(self.escalar("SELECT region FROM rostros WHERE id=?",(i,)))) for i,*_ in fotos[grupos[0]]]
        return dict(personas=self.personas(),persona=destino,hechas=len(elegidas),dudosas=dudosas,vacias=vacias,caras=caras)

    def recordar_caras(self,p,seleccion,lote):
        filtro=" FROM rostros WHERE persona=? AND gid IN (SELECT gid FROM grupos WHERE privado=0)"
        args=[p]
        if seleccion is not None:
            comprobar(1<=len(seleccion)<=1000,"SELECCION")
            filtro+=" AND gid IN ("+",".join("?"*len(seleccion))+")"
            args+=seleccion
        self.sql("""INSERT INTO historial SELECT ?,id,-4,json_array(persona,manual)"""+filtro,[lote,*args])
        comprobar(self.escalar("SELECT changes()"),"SELECCION")

    def gestionar_cara(self,q):
        comprobar(self.cargar("listo",False) and self.opciones.get("caras"),"SELECCION")
        if q["accion"]=="asignar":
            return self.asignar_cara(q)
        p=q["persona"]
        comprobar(bool(p),"SELECCION")
        comprobar(self.escalar("""SELECT count(*) FROM rostros r JOIN grupos g ON g.gid=r.gid
                         WHERE r.persona=? AND g.privado=0""",(p,)),"SELECCION")
        op=q["accion"]
        lote=1+self.escalar("SELECT max(lote) FROM historial")
        if op=="nombrar":
            nombre=mostrar(q.get("nombre","")).strip()[:80]
            comprobar(nombre,"SELECCION")
            previo=self.escalar("SELECT nombre FROM personas WHERE persona=?",(p,),None)
            self.sql("INSERT INTO historial VALUES(?,?,?,?)",(lote,p,-5,previo))
            self.recordar_caras(p,None,lote)
            # El mismo nombre es la misma persona. Así se juntan dos grupos.
            otra=next((q for q,n in self.sql("SELECT persona,nombre FROM personas WHERE persona<>?",(p,)).fetchall()
                       if simple(self.leer(n))==simple(nombre) and self.escalar("SELECT 1 FROM rostros WHERE persona=?",(q,))),"")
            if otra:
                self.sql("DELETE FROM personas WHERE persona=?",(p,))
                self.sql("UPDATE rostros SET persona=?,manual=1 WHERE persona=?",(otra,p))
                p=otra
            else:
                self.sql("INSERT OR REPLACE INTO personas VALUES(?,?)",(p,self.cod(nombre)))
                self.sql("UPDATE rostros SET manual=1 WHERE persona=?",(p,))
        elif op=="unir":
            con=q["con"]
            comprobar(con and con!=p and self.escalar("SELECT 1 FROM rostros WHERE persona=?",(con,)),"SELECCION")
            self.recordar_caras(p,None,lote)
            self.sql("UPDATE rostros SET persona=?,manual=1 WHERE persona=? AND gid IN (SELECT gid FROM grupos WHERE privado=0)",(con,p))
        elif op=="error":
            self.recordar_caras(p,q["grupos"],lote)
            for g in q["grupos"]:
                self.sql("UPDATE rostros SET persona='',manual=1 WHERE gid=? AND persona=? AND gid IN (SELECT gid FROM grupos WHERE privado=0)",(g,p))
        elif op=="separar":
            # Las demás también se dan por vistas, para que no vuelvan a juntarse con estas.
            comprobar(1<=len(q["grupos"])<=1000,"SELECCION")
            self.recordar_caras(p,None,lote)
            fuera=[x for g in q["grupos"] for x in self.sql("SELECT id,gid,vec FROM rostros WHERE gid=? AND persona=?",(g,p))]
            comprobar(fuera,"SELECCION")
            self.sql("UPDATE rostros SET manual=1 WHERE persona=?",(p,))
            c=Caras(np.array([vector(self.leer(v)) for _,_,v in fuera]),[g for _,g,_ in fuera])
            for _ in c.juntar():
                pass
            for caras in filter(None,c.grupo):
                nuevo=os.urandom(16).hex()
                self.db.executemany("UPDATE rostros SET persona=? WHERE id=?",[(nuevo,fuera[i][0]) for i in caras])
        else:
            raise Fallo("SELECCION")
        self.sql("""INSERT OR REPLACE INTO decisiones_cara SELECT id,gid,persona FROM rostros
                 WHERE id IN (SELECT gid FROM historial WHERE lote=? AND k=-4)""",(lote,))
        self.guardar("epoca",1+self.cargar("epoca",0))
        self.confirmar()
        return {"personas":self.personas(),"persona":p}

    def valores(self,q):
        """Solo se muestran ejemplos públicos activos. Se descifra una
        ruta o una ficha por valor visible, sin volver a abrir los medios."""
        comprobar(self.cargar("listo",False),"REVISION")
        campo=q["campo"]
        columnas={"carpeta":"r.carpeta","dispositivo":"g.dispositivo","fecha":"substr(g.fecha,1,7)",
                  "anio":"substr(g.fecha,1,4)"}
        comprobar(campo in columnas,"SELECCION")
        clave=columnas[campo]
        pos=limite(q.get("pos",0),0,10000000)
        orden="valor DESC" if campo in ("fecha","anio") else "n DESC,valor"
        # Los nombres de las columnas y el orden proceden de constantes locales.
        res=self.sql(f"""SELECT {clave} AS valor,count(*) AS n,min(r.u) FROM grupos g JOIN rutas r ON r.gid=g.gid
                   WHERE g.privado=0 AND g.estado='OK' AND r.activo=1 AND r.tipo IN ('foto','video')
                   AND {clave}<>'' GROUP BY {clave} ORDER BY {orden} LIMIT 49 OFFSET ?""",(pos,)).fetchall()
        filas=[]
        for id_,n,u in res[:48]:
            if campo in ("fecha","anio"):
                nombre=id_
            else:
                r=self.por_uid(u)
                if campo=="dispositivo":
                    nombre=self.resultado(r["gid"]).get("meta",{}).get("dispositivo","")
                    comprobar(nombre and self.id(nombre)==id_,"CATALOGO")
                else:
                    ruta=self.leer(r["ruta"]).rpartition("/")[0]
                    comprobar(self.id(ruta)==id_,"CATALOGO")
                    nombre=ruta_visible(ruta) if ruta else "/"
            filas.append(dict(nombre=nombre,n=n,clave=id_ if campo=="carpeta" else ""))
        return dict(pos=pos,mas=len(res)>48,filas=filas)

    def predicado(self,f,pagina=False):
        vista=f.get("vista","Biblioteca")
        comprobar(vista in LISTAS,"SELECCION")
        principal=vista not in ("Repetidas","Todas las rutas")
        c=[]
        args=[]
        if self.cargar("muestra",False) and vista!="Todas las rutas":
            c+=["g.estado<>'PENDIENTE'"]
        if vista=="Repetidas":
            c+=["r.u<>g.primero"]
        if vista=="No se pudo analizar":
            c+=[SIN_ABRIR]
        if vista=="Revisión privada":
            c+=["g.privado=1"]
        if vista=="Similares y ráfagas":
            c+=["g.privado=0","g.similar<>''"]
        if vista=="Apartadas":
            c+=["g.marca=-1"]
        if vista=="Conservadas":
            c+=["g.marca=1"]
        if vista=="Con personas":
            # El + unario aparta el índice binario de privacidad del plan
            # de SQLite y mantiene la comprobación en cada grupo encontrado.
            c+=["+g.privado=0","g.gid IN (SELECT gid FROM rostros WHERE persona<>'')"]
        if f.get("reserva"):
            c+=["EXISTS(SELECT 1 FROM manual m WHERE m.gid=g.gid AND m.k < -1000)"]
        if f.get("similares"):
            c+=["g.similar=?"];args.append(f["similares"])
        if f.get("pedidos"):
            comprobar(self.cargar("listo",False),"REVISION")
            self.atender_pedidos(f["pedidos"])
            c+=["g.gid IN (SELECT gid FROM como)"]
        if f.get("grupo"):
            c+=["g.gid=?"];args.append(f["grupo"])
        if f.get("conjunto"):
            c+=["r.conjunto=?"];args.append(f["conjunto"])
        if f.get("unica"):
            c+=["r.u=?"];args.append(f["unica"])
        if f.get("persona"):
            # Construir una sola vez el conjunto de contenidos de esta persona.
            # Una subconsulta correlacionada puede releer todas sus apariciones
            # por cada foto de la biblioteca.
            # Con varias, tienen que salir todas o basta con una.
            otras=f.get("junto") or []
            comprobar(type(otras) is list and len(otras)<=3 and all(type(p) is str and 0<len(p)<=64 for p in otras),"SELECCION")
            quienes=[f["persona"],*otras]
            suyas="g.gid IN (SELECT gid FROM rostros WHERE persona=?)"
            c+=["+g.privado=0",*([" OR ".join([suyas]*len(quienes))] if f.get("alguien") is True else [suyas]*len(quienes))]
            args+=quienes
            if f.get("solos") is True:
                # Nadie más, ni con nombre ni sin él.
                c+=["NOT EXISTS(SELECT 1 FROM rostros x WHERE x.gid=g.gid AND COALESCE(x.persona,'') NOT IN ("+",".join("?"*len(quienes))+"))"]
                args+=quienes
        if f.get("fuera"):
            comprobar(type(f["fuera"]) is list and len(f["fuera"])<=4 and all(type(p) is str and 0<len(p)<=64 for p in f["fuera"]),"SELECCION")
            c+=["g.gid NOT IN (SELECT gid FROM rostros WHERE persona IN ("+",".join("?"*len(f["fuera"]))+"))"]
            args+=f["fuera"]
        if f.get("medidas"):
            m=f["medidas"]
            comprobar(type(m) is dict and set(m)<={"duracion","peso","forma"},"SELECCION")
            for k,campo in (("duracion","g.duracion"),("peso","r.tam")):
                if k in m:
                    comprobar(type(m[k]) is list and len(m[k])==2 and all(type(x) in (int,float) and 0<=x<=1e13 for x in m[k]),"SELECCION")
                    # Cero es sin tope. Lo que no es un vídeo no dura nada.
                    c+=[campo+">0",*([campo+">=?"] if m[k][0] else []),*([campo+"<=?"] if m[k][1] else [])]
                    args+=[x for x in m[k] if x]
            if "forma" in m:
                comprobar(m["forma"] in FORMAS,"SELECCION")
                c+=["g.w>0 AND g.h>0",FORMAS[m["forma"]]]
        if f.get("sin_calidad"):
            c+=[{"Oscuras":"g.luz>=48","Borrosa":"g.nitidez>=26"}[f["sin_calidad"]]]
        if f.get("calidad"):
            c+=[{"Oscuras":"g.luz<48","Borrosa":"g.nitidez<26",
                 "Resolución baja":"g.w*g.h BETWEEN 1 AND 640000",
                 "Baja calidad":"(g.nitidez<26 OR g.w*g.h BETWEEN 1 AND 640000)"}[f["calidad"]]]
        tema=f.get("k",0)
        estado_tema=f.get("estado_tema","")
        comprobar(type(tema) is int and tema>=0 and estado_tema in ("","aceptadas")
                  and (tema or not estado_tema),"SELECCION")
        if f.get("confianza") and not tema:
            c+=[{"Alta":"g.maximo>=.75","Media":"g.maximo>=.48 AND g.maximo<.75",
                 "Baja":"g.maximo<.48"}[f["confianza"]]]
        if f.get("fecha"):
            c+=["g.fecha LIKE ?"];args.append(f["fecha"][:10]+"%")
        if f.get("dispositivo"):
            c+=["g.dispositivo=?"];args.append(self.id(f["dispositivo"]))
        if f.get("carpeta_id"):
            c+=["r.carpeta=?"];args.append(f["carpeta_id"])
        elif f.get("carpeta"):
            c+=["r.carpeta=?"];args.append(self.id(f["carpeta"].strip("/")))
        palabras=f.get("buscar","").strip()[:200]
        tipo,ks=texto_categorias(palabras,{k:n for k,n,_ in self.categorias()})
        # El nombre completo de una persona gana a un tema que se llame igual.
        gente=[p for p,n,_ in self.personas() if simple(palabras)==simple(n)] if ks or tipo else []
        if gente:
            tipo,ks="",[]
        if f.get("tipo"):
            tipo=f["tipo"]
        if tipo:
            c+=["r.tipo=?"];args.append(tipo)
        if gente or palabras and not ks and not tipo:
            gente=gente or [p for p,n,_ in self.personas() if simple(palabras) in simple(n)]
            if gente:
                c+=["+g.privado=0","g.gid IN (SELECT gid FROM rostros WHERE persona IN ("+
                    ",".join("?"*len(gente))+"))"]
                args+=gente
            elif re.fullmatch("[0-9a-f]{32}",palabras):
                c+=["r.raiz=? OR g.gid=?"]
                args.extend((self.id("nombre:"+palabras.casefold()),palabras))
            else:
                c+=["r.raiz=?"]
                args.append(self.id("nombre:"+palabras.casefold()))
        if tema:
            # Keep all topic criteria on the same row.
            evidencia={"Alta":" AND valor>=.75","Media":" AND valor>=.48 AND valor<.75",
                       "Baja":" AND valor<.48","":""}
            nivel=f.get("confianza","")
            comprobar(nivel in evidencia,"SELECCION")
            c+=["g.gid IN (SELECT gid FROM etiquetas WHERE k=? AND aceptada=1"+evidencia[nivel]+")"]
            args.append(tema)
        carpeta_tema=f.get("carpeta_tema","")
        comprobar(carpeta_tema=="" or carpeta_tema in HOJAS and not tema,"SELECCION")
        if carpeta_tema:
            grupo=[k for k,t in TEMAS.items() if t[0]==carpeta_tema]
            c+=["g.gid IN (SELECT gid FROM etiquetas WHERE aceptada=1 AND k IN ("+",".join("?"*len(grupo))+"))"]
            args+=grupo
        if ks:
            # Cada contenido tiene un tema. Dos palabras amplían la búsqueda.
            c+=["g.gid IN (SELECT gid FROM etiquetas WHERE aceptada=1 AND k IN ("+",".join("?"*len(ks))+"))"]
            args+=ks
        # Los criterios son fragmentos constantes. Si todos se aplican al
        # contenido, paginar directamente sobre los grupos. Solo se recuperan
        # las rutas activas de la página visible. Las modificaciones por lotes
        # pasan siempre por la combinación completa y verificada.
        agrupada=pagina and principal and not any("r." in term for term in c)
        inicio=" FROM grupos g"
        if not agrupada:
            inicio+=" JOIN rutas r ON r.gid=g.gid"
            c+=["r.activo=1","r.tipo IN ('foto','video')"]
            if principal:
                c+=["r.u=g.primero"]
        if c:
            inicio+=" WHERE "+" AND ".join("("+x+")" for x in c)
        topes=[p["tope"] for p in f.get("pedidos") or [] if p.get("tope")]
        if topes:
            self.recortar_lista(min(topes),inicio,args)
        return inicio,args,agrupada

    def consulta(self,f,revelar=False):
        base,args,agrupada=self.predicado(f,True)
        limite=limite_entero(f.get("limite",48),1,480)
        pos=limite_entero(f.get("pos",0),0,10000000)
        vista=f.get("vista","Biblioteca")
        sencilla=not any(v for k,v in f.items() if k not in ("vista","limite","pos"))
        completa=sencilla and not self.cargar("muestra",False)
        if completa and vista in ("Biblioteca","Repetidas","Todas las rutas"):
            expr={"Biblioteca":"count(*)","Repetidas":"sum(n-1)","Todas las rutas":"sum(n)"}[vista]
            n=self.escalar("SELECT "+expr+" FROM grupos")
        else:
            n=self.escalar("SELECT count(*)"+base,args)
        orden={"Repetidas":"r.gid,r.u","Similares y ráfagas":"g.similar,g.gid","Todas las rutas":"r.gid,r.u",
               "No se pudo analizar":"g.rowid"}.get(vista,"g.fecha DESC,g.rowid")
        if f.get("pedidos"):
            orden="(SELECT orden FROM como WHERE como.gid=g.gid)"
        if vista in ("Repetidas","Todas las rutas") and not f.get("carpeta") and not f.get("conjunto"):
            base=base.replace("JOIN rutas r ON","JOIN rutas r INDEXED BY r_grupo ON")
        # Paginar primero los identificadores. Una ordenación de cientos de miles de
        # registros nunca necesita llevar consigo las rutas cifradas y los metadatos.
        campo="g.primero" if agrupada else "r.u"
        pagina="SELECT "+campo+",g.rowid"+base+" ORDER BY "+orden+" LIMIT ? OFFSET ?"
        q="""SELECT r.*,g.primero,g.privado,g.n,g.estado,g.marca,g.duda,g.similar,g.maximo,g.fecha,g.w,g.h,g.duracion
             FROM rutas r,grupos g WHERE r.u=? AND g.rowid=? AND r.activo=1
                 AND r.gid=g.gid AND r.tipo IN ('foto','video')"""
        filas=[]
        listo=self.cargar("listo",False)
        for claves in self.sql(pagina,(*args,limite,pos)):
            r=self.sql(q,tuple(claves)).fetchone()
            comprobar(r is not None,"REVISION")
            privado=bool(r["privado"]) or not listo
            d=dict(u=r["u"],gid=r["gid"],n=r["n"],marca=r["marca"],privado=privado,
                   principal=r["primero"]==r["u"],estado=r["estado"],compartido=json.loads(r["firma"])[6]>1)
            if not privado or revelar and listo:
                d.update(ruta=ruta_visible(self.leer(r["ruta"])),tipo=r["tipo"],formato=r["formato"],
                         conjunto=r["conjunto"],duda=r["duda"],tam=r["tam"],fecha=r["fecha"],
                         w=r["w"],h=r["h"],duracion=r["duracion"],similar=r["similar"],
                         etiquetas=self.tags(r["gid"]))
            filas.append(d)
        return dict(total=n,pos=pos,filas=filas)

    def tema_copias(self,g):
        # The preference is a category id only, never a path component.
        return int(self.escalar("SELECT v FROM manual WHERE gid=? AND k=-6",(g,),0))

    def tags(self,g):
        return [list(z) for z in self.sql("""SELECT k,valor,razon,aceptada FROM etiquetas
              WHERE gid=? AND aceptada>=0 ORDER BY aceptada DESC,
              k=coalesce((SELECT cast(v AS INTEGER) FROM manual WHERE gid=? AND k=-6),0) DESC,
              valor DESC,k""",(g,g))]

    def detalle(self,q):
        r=self.por_uid(q["u"])
        g=r["gid"]
        a=self.sql("SELECT * FROM grupos WHERE gid=?",(g,)).fetchone()
        comprobar(a and self.cargar("listo",False),"REVISION")
        comprobar(not a["privado"] or q.get("revelar") is True,"PRIVADO")
        res=self.resultado(g)
        rel=[list(z) for z in self.sql("""SELECT a,b,clase,segura FROM relaciones
             WHERE a=? OR b=? LIMIT 50""",(r["u"],r["u"]))]
        return dict(u=r["u"],gid=g,ruta=ruta_visible(self.leer(r["ruta"]),None),grupo=dict(a),
            tipo=r["tipo"],formato=r["formato"],tam=r["tam"],meta=res.get("meta",{}),
            etiquetas=self.tags(g),cerca=res.get("cerca",[]),tema=self.tema_copias(g),relaciones=rel,conjunto=r["conjunto"],momentos=res.get("momentos",[]),
            firma=json.loads(r["firma"]),ocr=res.get("ocr",False),
            personas=[p for p, in self.sql("SELECT DISTINCT persona FROM rostros WHERE gid=? AND persona<>'' LIMIT 20",(g,))],
            rutas=[[u,ruta_visible(self.leer(p))] for u,p in self.sql(
              "SELECT u,ruta FROM rutas WHERE activo=1 AND gid=? ORDER BY u LIMIT 100",(g,))])

    def componentes(self,q):
        comprobar(self.cargar("listo",False) and q.get("revelar") is True,"PRIVADO")
        r=self.por_uid(q["u"])
        comprobar(r["tipo"] in ("foto","video"),"SELECCION")
        p=limite(q.get("pos",0),0,10000000)
        n=self.escalar("SELECT n FROM grupos WHERE gid=?",(r["gid"],))
        datos=[]
        for u,ruta,c in self.sql("""SELECT u,ruta,conjunto FROM rutas WHERE activo=1 AND gid=?
               ORDER BY u LIMIT 40 OFFSET ?""",(r["gid"],p)):
            rel=[]
            for a,b,clase,segura in self.sql("""SELECT a,b,clase,segura FROM relaciones
                   WHERE a=? OR b=? LIMIT 25""",(u,u)):
                z=self.por_uid(b if a==u else a)
                rel.append([z["u"],ruta_visible(self.leer(z["ruta"])),z["tipo"],clase,segura])
            datos.append(dict(u=u,ruta=ruta_visible(self.leer(ruta)),conjunto=c,enlaces=rel))
        return {"rutas":datos,"total":n,"pos":p}

    def vista(self,q):
        r=self.por_uid(q["u"])
        comprobar(r["tipo"] in ("foto","video") and self.cargar("listo",False),"REVISION")
        privado=self.escalar("SELECT privado FROM grupos WHERE gid=?",(r["gid"],),1)
        comprobar(not privado or q.get("revelar") is True,"PRIVADO")
        # A specific sample is only available to an explicitly revealed
        # view. The ordinary gallery never receives private timestamps.
        tema=q.get("tema",0)
        comprobar(type(tema) is int and (tema==0 or tema in self.umbrales),"SELECCION")
        comprobar(not tema or q.get("revelar") is True and "t" not in q,"SELECCION")
        segundo=float(q.get("t",0))
        elegido=None
        if tema and r["tipo"]=="video":
            res=self.resultado(r["gid"])
            momentos=res.get("momentos",[])
            elegido=muestra_tema(momentos,tema,res.get("meta",{}).get("duracion",0))
            if elegido is not None:
                segundo=momentos[elegido][0]
        with cerrar(self.ruta_fd(r)) as fd:
            dato=self.leer_medio(fd,r,"vista",limite(q.get("lado",420),96,2304),segundo)
            estable(fd,json.loads(r["firma"]))
            dato.pop("meta",None)
            if elegido is not None:
                dato["muestra_tema"]=segundo
            return dato

    def categoria(self,q):
        k=int(q.get("k",0))
        n=mostrar(q["nombre"]).strip()[:78]
        comprobar(n and (not k or self.escalar("SELECT 1 FROM categorias WHERE k=?",(k,))),"SELECCION")
        if not k:
            k=1+max(14,self.escalar("SELECT max(k) FROM categorias WHERE k<=128"))
            comprobar(k<=128,"LIMITE")
        # La columna se conserva por los catálogos ya hechos. Nada la usa para dejar fotos fuera.
        u=max(.32,min(.96,float(q.get("umbral",.68))))
        self.sql("INSERT OR REPLACE INTO categorias VALUES(?,?,?)",(k,self.cod(n),u))
        self.umbrales[k]=u
        self.guardar("epoca",1+self.cargar("epoca",0))
        self.confirmar()
        return {"k":k,"categorias":self.categorias()}

    def cambio(self,g,k,v):
        if v is None:
            self.sql("DELETE FROM manual WHERE gid=? AND k=?",(g,k))
        else:
            self.sql("INSERT OR REPLACE INTO manual VALUES(?,?,?)",(g,k,v))
        if k==-1:
            self.sql("UPDATE grupos SET marca=? WHERE gid=?",(int(v or 0),g))
        elif k==-3:
            self.representar(g)
        elif k>0:
            res=self.resultado(g)
            self.etiquetar(g,res)

    def accion(self,q):
        comprobar(self.cargar("listo",False),"REVISION")
        privacidad=False
        if q["accion"]=="deshacer":
            lote=self.escalar("SELECT max(lote) FROM historial")
            if not lote:
                return {"cambios":0}
            n=0
            for g,k,v in self.sql("SELECT gid,k,antes FROM historial WHERE lote=?",(lote,)):
                if k==-5:
                    if v is None:
                        self.sql("DELETE FROM personas WHERE persona=?",(g,))
                    else:
                        self.sql("INSERT OR REPLACE INTO personas VALUES(?,?)",(g,v))
                elif k==-4:
                    p,manual=json.loads(v)
                    self.sql("UPDATE rostros SET persona=?,manual=? WHERE id=?",(p,manual,g))
                    if manual:
                        self.sql("UPDATE decisiones_cara SET persona=? WHERE id=?",(p,g))
                    else:
                        self.sql("DELETE FROM decisiones_cara WHERE id=?",(g,))
                    n+=1
                elif self.escalar("SELECT 1 FROM grupos WHERE gid=?",(g,)):
                    self.cambio(g,k,v)
                    privacidad|=k in (*PROTEGEN,-1011)
                    n+=1
            self.sql("DELETE FROM historial WHERE lote=?",(lote,))
        else:
            k={"marca":-1,"principal":-3}.get(q["accion"],0)
            if q["accion"] in ("evaluar","etiqueta","tema","mover"):
                if q["accion"]=="mover":
                    comprobar(q["valor"]==1,"SELECCION")
                if q["accion"]=="tema":
                    comprobar(not self.memoria and q["valor"]==1,"SELECCION")
                k=int(q.get("k",0))
                comprobar(k in self.umbrales,"SELECCION")
                if q["accion"]=="evaluar":
                    comprobar(q.get("independiente") is True,"SELECCION")
                    k=-1000-k
            comprobar(k!=0,"SELECCION")
            v=str(q["valor"])
            if k==-3:
                g=self.por_uid(v)["gid"]
                comprobar(q["grupos"]==[g],"SELECCION")
            else:
                comprobar(v in ("-1","1") or (v=="0" and k==-1),"SELECCION")
            lote=1+self.escalar("SELECT max(lote) FROM historial")
            if q.get("todos"):
                base,params,_=self.predicado(q["filtro"])
                self.sql("CREATE TEMP TABLE IF NOT EXISTS seleccion(gid TEXT PRIMARY KEY) WITHOUT ROWID")
                self.sql("DELETE FROM seleccion")
                self.sql("INSERT OR IGNORE INTO seleccion SELECT g.gid"+base,params)
                seleccion=(x[0] for x in self.sql("SELECT gid FROM seleccion"))
            else:
                seleccion=sorted(set(q["grupos"]))
            n=0
            for g in seleccion:
                comprobar(self.escalar("SELECT 1 FROM grupos WHERE gid=?",(g,)),"SELECCION")
                anterior=self.escalar("SELECT v FROM manual WHERE gid=? AND k=?",(g,k),None)
                cambio_tema=False
                if k>0 and (q["accion"]=="tema" or v=="-1"):
                    antes=self.tema_copias(g)
                    nueva=k if q["accion"]=="tema" else (0 if antes==k else antes)
                    if antes!=nueva:
                        self.sql("INSERT INTO historial VALUES(?,?,?,?)",(lote,g,-6,str(antes) if antes else None))
                        self.cambio(g,-6,str(nueva) if nueva else None)
                        cambio_tema=True
                if q["accion"]=="mover":
                    # Move means one folder. Drop the other topics confirmed by
                    # hand in the same undo step. What is private stays private.
                    for otro,previo in self.sql("SELECT k,v FROM manual WHERE gid=? AND k>0 AND k<>? AND v='1'",(g,k)).fetchall():
                        if otro!=11:
                            self.sql("INSERT INTO historial VALUES(?,?,?,?)",(lote,g,otro,previo))
                            self.cambio(g,otro,None)
                            cambio_tema=True
                if v!=anterior:
                    self.sql("INSERT INTO historial VALUES(?,?,?,?)",(lote,g,k,anterior))
                    self.cambio(g,k,v)
                    privacidad|=k in (*PROTEGEN,-1011)
                if v!=anterior or cambio_tema:
                    n+=1
        if privacidad:
            self.propagar()
        self.guardar("epoca",self.cargar("epoca",0)+1)
        self.confirmar()
        return {"cambios":n}

limite_entero=limite
