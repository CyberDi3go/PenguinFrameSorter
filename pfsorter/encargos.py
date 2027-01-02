"""Lo que se le pide al asistente, dentro del catálogo.

ES · Aquí se busca por lo que se ve, por lo que pone, por fecha o por persona, y
se habla con el proceso del asistente. Ninguna frase ni resultado se guarda. La
lista encontrada vive en una tabla temporal en memoria y se usa como un filtro
más, así que mover, apartar o deshacer siguen el camino de siempre.
EN · Searches by what is seen, by what is written, by date or by person, and the
link to the assistant process. No phrase or result is stored. Matches live in an
in-memory temporary table and act as one more filter, so moving, setting aside or
undoing follow the usual path.
"""
import base64
import os
import re
import select
import numpy as np
from base import codigo,comprobar,enviar,ipc,pedir,recibir,Fallo
import asistente
from revision import MUY_SEGURA
from temas import ACEPTA,DUDA
from clasificador import aclarar
from rumbo import Rumbo
from caras import LADO_CARAS
from formatos import detectar

DIM=1152
# Parecido entre una frase y un fotograma. Medido con 53 cosas y 11 904 fotos
# públicas. Por encima de SEGURA se muestra y se puede mover. Las de PROBABLE
# solo se enseñan, detrás, si la persona las pide.
SEGURA,PROBABLE=.075,.060
# Si la frase nombra un tema, su carpeta acierta más que el parecido. Entonces
# de las demás carpetas solo entra lo que se ve con claridad.
CON_CARPETA,DESDE_FUERA=.050,.085
# Con la segunda IA en la tarjeta se enseña al momento lo que pasa de CLARA. Lo que
# está entre CABE y CLARA lo mira ella, y solo sale si confirma que se ve. En el
# procesador mira pocas, así que lo que pasa de SEGURA sale sin esperar.
CLARA,CABE=.085,.045
# Lo que no debe salir suele ser lo de menos en la foto y se nota poco. Medido con 300
# fotos al azar. La segunda IA lo comprueba desde SIN_CABE. Sin ella, se corta en SIN_TOPE.
SIN_CABE,SIN_TOPE=.015,.040
# Fotos que se comprueban en cada búsqueda, con la tarjeta y con el procesador.
COTEJA,COTEJA_LENTO=400,40
# Entre dos fotos. Con 1 500 fotos públicas, desde COMO el tema coincide en el 96 %
# y desde IGUAL en el 99 %. Por debajo solo se enseñan si se pide ver más.
COMO,IGUAL,COMO_AMPLIO=.75,.81,.68
# Entre dos caras de la misma persona.
CARA=.45
ADJUNTA="adjunta"
MINIMO_TARJETA=24
GENTE={1,211}
# Fotos elegidas a mano: entre cuántas se busca y cuántas sirven de ejemplo a la vez.
VARIAS,MODELOS=2000,12
CAMPOS=("frase","sin","texto","desde","hasta","como","cara")

def comprobar_pedidos(pedidos):
    comprobar(type(pedidos) is list and 1<=len(pedidos)<=4,"SELECCION")
    for p in pedidos:
        comprobar(type(p) is dict and p.keys()<={*CAMPOS,"tope","fecha","amplio","temas","entero","exacto","entre","cotejo"},"SELECCION")
        entre=p.get("entre",[])
        comprobar(type(entre) is list and len(entre)<=VARIAS and all(type(g) is str and 0<len(g)<=200 for g in entre),"SELECCION")
        comprobar(type(p.get("temas",[])) is list and len(p.get("temas",[]))<=60 and
                  all(type(k) is int and k>0 for k in p.get("temas",[])),"SELECCION")
        for k in CAMPOS:
            v=p.get(k,"")
            if k in ("como","cara") and type(v) is list:
                comprobar(1<=len(v)<=MODELOS and all(type(g) is str and 0<len(g)<=200 for g in v),"SELECCION")
                continue
            comprobar(type(v) is str and len(v)<=200 and (not v or v.isprintable()),"SELECCION")
        for k in ("desde","hasta"):
            comprobar(not p.get(k) or re.fullmatch(r"\d{4}-\d\d-\d\d",p[k]),"SELECCION")
        tope=p.get("tope",0)
        comprobar(type(p.get("fecha",0)) is int and p.get("fecha",0) in (-1,0,1),"SELECCION")
        comprobar(type(tope) is int and 0<=tope<=9999 and type(p.get("amplio",False)) is bool and type(p.get("cotejo",0)) is int and 0<=p.get("cotejo",0)<=2 and
                  type(p.get("entero",False)) is bool and type(p.get("exacto",False)) is bool,"SELECCION")

def pixeles(v):
    return np.frombuffer(v["_bin"],np.uint8).reshape(v["h"],v["w"],3)

class Encargos:
    charla=None
    adjunta=None        # Foto de fuera que se ha enseñado al asistente.
    fichero=None        # Vectores, fechas y huellas de la biblioteca, en memoria.
    frases=None
    atendidos=None
    segunda=None        # Canal con la segunda IA. Se queda abierto mientras se usa.
    segunda_en=None     # Con qué tarjeta y modelos se abrió.
    potencia,propio="auto","ligera"
    mirando=False
    debe=0              # Respuestas de preguntas que ya no interesan.
    cotejo=None         # Búsqueda que la segunda IA está comprobando.
    avance_cotejo=None
    posibles=()
    cotejadas_de=None   # Lo que ha contestado, por frase. Solo en memoria.

    # Lo que se ve, lo que pone y cuándo ------------------------------------
    def anotar_busca(self,g,res):
        """Separar los datos de búsqueda del resultado antes de guardarlo."""
        b=res.pop("busca",None)
        if b is None:
            self.sql("DELETE FROM busca WHERE gid=?",(g,))
        else:
            self.sql("INSERT OR REPLACE INTO busca VALUES(?,?)",
                     (g,self.cod([b["v"],b["p"],res.get("meta",{}).get("fecha","")[:10]])))
        self.fichero=None

    def leer_fichero(self):
        marca=(self.version,self.cargar("epoca",0),self.escalar("SELECT count(*) FROM busca"))
        if self.fichero is None or self.fichero[0]!=marca:
            gids,trozos,duenos,fechas,textos=[],[],[],[],[]
            for g,dato in self.sql("SELECT b.gid,b.dato FROM busca b JOIN grupos g ON g.gid=b.gid WHERE g.estado='OK' ORDER BY g.rowid"):
                v,p,fecha=self.leer(dato)
                v=base64.b64decode(v)
                comprobar(len(v)%DIM==0,"CATALOGO")
                duenos+=[len(gids)]*(len(v)//DIM)
                gids.append(g)
                trozos.append(v)
                fechas.append(fecha)
                textos.append(base64.b64decode(p))
            m=np.frombuffer(b"".join(trozos),dtype="i1").reshape(-1,DIM)
            normas=np.ones(len(m),dtype="f")
            for i in range(0,len(m),4096):
                normas[i:i+4096]=np.maximum(np.linalg.norm(m[i:i+4096].astype("f"),axis=1),1e-6)
            self.fichero=(marca,gids,m,normas,np.array(duenos,dtype="i8"),fechas,textos)
        return self.fichero[1:]

    def codificar_frase(self,frase):
        """Vector de una frase. La última se recuerda en memoria."""
        if self.frases is None:
            self.frases={}
        if frase not in self.frases:
            if len(self.frases)>12:
                self.frases.clear()
            with ipc(pedir(self.medios,"consulta_visual",biblioteca=True)) as s:
                enviar(s,{"frase":frase})
                res=recibir(s)
            comprobar(not res.get("error"),res.get("error","MODELO"))
            v=np.frombuffer(res["_bin"],dtype="<f4")
            comprobar(len(v)==DIM and np.all(np.isfinite(v)),"MODELO")
            self.frases[frase]=v
        return self.frases[frase]

    def parecido(self,frase):
        """Mejor fotograma de cada contenido con una frase."""
        gids,m,normas,duenos,_,_=self.leer_fichero()
        v=self.codificar_frase(frase)
        r=np.full(len(gids),-1.,dtype="f")
        for i in range(0,len(m),8192):
            np.maximum.at(r,duenos[i:i+8192],(m[i:i+8192].astype("f")@v)/normas[i:i+8192])
        return r

    @staticmethod
    def pedido_cotejo(pedidos):
        """El último que pide comprobar. Los de antes ya se comprobaron en su momento."""
        return next((p for p in reversed(pedidos) if p.get("cotejo") and (p.get("frase") or p.get("sin")) and not p.get("amplio")),None)

    def dicho(self,frase,gids):
        """Lo que la segunda IA ya ha contestado: 1 sale, 0 no sale y -1 sin mirar."""
        dichas=self.cotejadas_de.get(frase,{})
        return np.fromiter((dichas.get(g,-1) for g in gids),dtype="i1",count=len(gids))

    def en_temas(self,temas,gids):
        de={g for g, in self.sql("SELECT gid FROM etiquetas WHERE aceptada=1 AND k IN ("+",".join("?"*len(temas))+")",tuple(temas))}
        return np.fromiter((g in de for g in gids),dtype=bool,count=len(gids))

    def sin_lo_dicho(self,frase,r,gids,mirar):
        """Cuáles no enseñan algo y cuáles hay que mirar para saberlo.

        Su carpeta, las caras y el parecido claro ya dicen que sale. Con «mirar», lo
        intermedio no vale hasta que la segunda IA diga que no está."""
        dice=self.dicho(frase,gids)
        temas,entero=asistente.concepto(frase)
        sale=r>=(CLARA if mirar else SIN_TOPE)
        sale=np.where(dice<0,sale,dice==1)
        if temas and entero:
            sale|=self.en_temas(temas,gids)
            if GENTE&set(temas):
                con_cara={g for g, in self.sql("SELECT DISTINCT gid FROM rostros")}
                sale|=np.fromiter((g in con_cara for g in gids),dtype=bool,count=len(gids))
        return ~sale,(r>=SIN_CABE)&~sale&(dice<0) if mirar else np.zeros(len(gids),dtype=bool)

    def atender_pedidos(self,pedidos):
        """Dejar en la tabla temporal lo que cumple todos los pedidos, en orden.
        Sin una frase, primero lo más reciente."""
        comprobar_pedidos(pedidos)
        if self.cotejadas_de is None:
            self.cotejadas_de={}
        marca=(pedidos,self.version,self.cargar("epoca",0),self.escalar("SELECT max(lote) FROM historial"),
               sum(map(len,self.cotejadas_de.values())))
        if self.atendidos==marca:
            return
        self.atendidos=None
        gids,_,_,_,fechas,textos=self.leer_fichero()
        vale=np.ones(len(gids),dtype=bool)
        orden=None
        detras=np.zeros(len(gids),dtype=bool)
        # Las que aún hay que mirar, por lo que se busca y por lo que no debe salir.
        posibles=detras
        revisar=detras
        ultima=self.pedido_cotejo(pedidos)
        medidas={}
        def medir_frase(frase):
            if frase not in medidas:
                medidas[frase]=self.parecido(frase)
            return medidas[frase]
        for p in pedidos:
            if p.get("entre"):
                entre=set(p["entre"])
                vale&=np.fromiter((g in entre for g in gids),dtype=bool,count=len(gids))
            if p.get("desde") or p.get("hasta"):
                a,b=p.get("desde") or "0001",p.get("hasta") or "9999"
                vale&=np.fromiter((bool(f) and a<=f<=b for f in fechas),dtype=bool,count=len(fechas))
            if p.get("texto"):
                buscadas=asistente.huellas(asistente.esenciales(p["texto"]),self.clave_palabras())
                comprobar(buscadas,"FRASE")
                vale&=np.fromiter((buscadas<=set(np.frombuffer(t,dtype="<u4").tolist()) for t in textos),
                                  dtype=bool,count=len(textos))
            minimo=PROBABLE if p.get("amplio") else SEGURA
            if p.get("sin"):
                r=medir_frase(p["sin"])
                libres,por_mirar=self.sin_lo_dicho(p["sin"],r,gids,p is ultima and p["cotejo"]==2)
                vale&=libres
                if p is ultima:
                    revisar=por_mirar
                    # Las que ella ha mirado salen detrás de las que estaban claras.
                    detras=(r>=SIN_CABE)&(self.dicho(p["sin"],gids)==0)
            como=COMO_AMPLIO if p.get("amplio") else IGUAL if p.get("exacto") else COMO
            for campo,medir,corte in (("como",self.parecidas,como),("cara",self.caras_como,CARA)):
                if p.get(campo):
                    r=medir(p[campo])
                    vale&=r>=corte
                    orden=r
            if p.get("frase"):
                r=medir_frase(p["frase"])
                cotejo=0 if p.get("amplio") else p.get("cotejo",0)
                bastan=r>=(CLARA if cotejo==2 else DESDE_FUERA if p.get("temas") and not p.get("amplio") else minimo)
                if p.get("temas"):
                    dentro=self.en_temas(p["temas"],gids)
                    if p.get("entero") or cotejo<2:
                        bastan|=(r>=(-1. if p.get("entero") else CON_CARPETA))&dentro
                # Lo que la segunda IA ya ha mirado manda sobre el parecido.
                dice=self.dicho(p["frase"],gids)
                if not p.get("entero"):
                    bastan&=(dice!=0)|(r>=CLARA)
                    tras=(dice==1)&~bastan
                    detras=detras|tras if p is ultima else tras
                    bastan|=tras
                if p is ultima:
                    posibles=(r>=CABE)&~bastan&(dice<0)
                vale&=bastan|posibles if p is ultima else bastan
                orden=r
        faltan=(posibles|revisar)&vale
        vale&=~faltan
        sentido=next((p["fecha"] for p in reversed(pedidos) if p.get("fecha")),0)
        if orden is None or sentido:
            # Sin una frase, primero lo más reciente. Lo que no tiene fecha va siempre al final.
            turno=np.empty(len(gids),dtype="i8")
            turno[np.array(sorted(range(len(gids)),key=lambda i:fechas[i] or ("9999" if sentido<0 else ""),reverse=sentido>=0),dtype="i8")]=np.arange(len(gids))
        else:
            turno=-orden
        en_orden=lambda cuales:(lambda x:x[np.argsort(turno[x],kind="stable")])(np.flatnonzero(cuales))
        # De cada una, lo que queda por preguntar, la respuesta que la deja pasar y cuánto se parece.
        que=[(ultima[k],bien,cuales,medir_frase(ultima[k])) for k,bien,cuales in (("frase",True,posibles),("sin",False,revisar))
             if faltan.any() and ultima.get(k)]
        self.posibles=[(gids[i],[(f,bien,float(r[i])) for f,bien,cuales,r in que if cuales[i]]) for i in en_orden(faltan)]
        # Las confirmadas van detrás, para que la lista crezca sin moverse.
        elegidos=np.concatenate([en_orden(vale&~detras),en_orden(vale&detras)])
        self.lista_temporal([gids[i] for i in elegidos])
        self.atendidos=marca

    def recortar_lista(self,tope,inicio,args):
        """Dejar solo los primeros que además cumplen el resto del filtro."""
        gids=[g for g, in self.sql("SELECT DISTINCT g.gid"+inicio+
              " ORDER BY (SELECT orden FROM como WHERE como.gid=g.gid) LIMIT ?",(*args,tope)).fetchall()]
        self.atendidos=None
        self.lista_temporal(gids)

    def lista_temporal(self,gids):
        self.sql("CREATE TEMP TABLE IF NOT EXISTS como(gid TEXT PRIMARY KEY,orden INT) WITHOUT ROWID")
        self.sql("DELETE FROM como")
        self.db.executemany("INSERT INTO como VALUES(?,?)",[(x,i) for i,x in enumerate(gids)])

    def clave_palabras(self):
        """Clave propia de este catálogo para las huellas de palabras."""
        return bytes.fromhex(self.id("palabras"))

    # Como esta foto y la misma persona ---------------------------------------
    def parecidas(self,g):
        """Parecido de cada contenido con uno o varios. Cuenta el mejor par de fotogramas."""
        gids,m,normas,duenos,_,_=self.leer_fichero()
        if type(g) is list:
            return np.max([self.parecidas(x) for x in g],axis=0)
        if g==ADJUNTA:
            a=self.rasgos_adjunta()[0].T
        else:
            comprobar(g in gids,"SIN_PARECIDO")
            propios=np.flatnonzero(duenos==gids.index(g))
            a=(m[propios].astype("f")/normas[propios,None]).T
        r=np.full(len(gids),-1.,dtype="f")
        for i in range(0,len(m),8192):
            np.maximum.at(r,duenos[i:i+8192],((m[i:i+8192].astype("f")@a).max(axis=1))/normas[i:i+8192])
        return r

    def caras_como(self,g):
        """Parecido de cada contenido con las caras de uno. De varias fotos cuenta quien sale en todas."""
        cara=lambda d:np.frombuffer(base64.b64decode(self.leer(d)),dtype="<f2").astype("f")
        varias=g if type(g) is list else [g]
        conjuntos=[np.array(self.rasgos_adjunta()[1] if x==ADJUNTA else
                            [cara(v) for v, in self.sql("SELECT vec FROM rostros WHERE gid=?",(x,))]) for x in varias]
        comprobar(all(len(c) for c in conjuntos),"SIN_CARA")
        a=conjuntos[0]
        if len(conjuntos)>1:
            # La cara de la primera que tiene otra igual en cada una de las demás.
            peor=np.min([(a@c.T).max(axis=1) for c in conjuntos[1:]],axis=0)
            mejor=int(peor.argmax())
            comprobar(peor[mejor]>=CARA,"SIN_COMUN")
            a=np.array([a[mejor],*(c[int((c@a[mejor]).argmax())] for c in conjuntos[1:])])
        mejor={x:2. for x in varias}
        for otro,v in self.sql("SELECT gid,vec FROM rostros"):
            mejor[otro]=max(mejor.get(otro,-1.),float(np.max(a@cara(v))))
        return np.array([mejor.get(x,-1.) for x in self.leer_fichero()[0]],dtype="f")

    # Una foto de fuera de la biblioteca ----------------------------------------
    def adjuntar(self,q):
        """Guardar abierta la foto elegida. Solo vive en memoria hasta soltarla."""
        fd=q["_fd"]
        comprobar(self.cargar("listo",False) and type(q.get("extension")) is str,"SELECCION")
        tipo,formato,problema=detectar(fd,"x."+q["extension"])
        comprobar(tipo=="foto" and not problema,"ADJUNTA")
        self.soltar()
        r=dict(tipo=tipo,formato=formato)
        v=self.leer_medio(fd,r,"vista",256)
        self.adjunta=dict(fd=os.dup(fd),r=r,rasgos=None)
        return dict(w=v["w"],h=v["h"],_bin=v["_bin"])

    def soltar(self):
        if self.adjunta is not None:
            os.close(self.adjunta["fd"])
            self.adjunta=None
        self.atendidos=None
        return {}

    def rasgos_adjunta(self):
        """Vectores de la foto y de sus caras, con las mismas redes que la biblioteca."""
        comprobar(self.adjunta is not None,"ADJUNTA")
        a=self.adjunta
        if a["rasgos"] is None:
            m=pedir(self.medios,"cargar",caras=True,modelo=self.opciones["modelo"],grafica=self.grafica)
            comprobar(m.get("clip"),"MODELO")
            with self.solicitar(a["fd"],a["r"],suelta=True) as canal:
                z=recibir(canal)
            comprobar(not z.get("error"),z.get("error","ANALISIS"))
            v=np.frombuffer(base64.b64decode(z["busca"]["v"]),dtype="i1").reshape(-1,DIM).astype("f")
            comprobar(len(v),"ADJUNTA")
            caras=[]
            if m.get("caras"):
                caras=[np.frombuffer(base64.b64decode(c),dtype="<f2").astype("f")
                       for c,_ in self.leer_medio(a["fd"],a["r"],"rostros",LADO_CARAS)["caras"]]
            a["rasgos"]=(v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6),caras)
        return a["rasgos"]

    # Hablar con el asistente ------------------------------------------------
    def asistir(self,q):
        """Empezar un turno. La respuesta se recoge con «charla_estado»."""
        clase=q.get("clase")
        comprobar(clase in ("preparar","orden","hablar","mirar") and self.cargar("listo",False),"SELECCION")
        carpetas=q.get("carpetas")
        comprobar(type(carpetas) is list and len(carpetas)<=200 and
                  all(type(x) is str and 0<len(x)<=80 for x in carpetas),"SELECCION")
        comprobar(type(q.get("hoy")) is str and re.fullmatch(r"\d{4}-\d\d-\d\d",q["hoy"]),"SELECCION")
        frase=q.get("frase","")
        comprobar(type(frase) is str and len(frase)<=asistente.TOPE and (clase=="preparar" or frase.strip()),"FRASE")
        comprobar(type(q.get("ingles",False)) is bool,"SELECCION")
        cuantas=[q.get(k,0) for k in ("pantalla","elegidas")]
        comprobar(all(type(n) is int and 0<=n<=10**7 for n in cuantas),"SELECCION")
        if self.charla is not None and self.charla["espera"]:
            comprobar(clase!="preparar" and self.charla["clase"]=="preparar","PENDIENTE")
        if self.charla is not None and not self.charla["espera"]:
            # Tras un rato sin uso el proceso se retira solo. Se abre otro sin molestar.
            self.estado_charla()
        gente=[n for _,n,_ in self.personas() if n][:200]
        m=dict(clase=clase,carpetas=carpetas,gente=gente,hoy=q["hoy"],frase=frase,ingles=q.get("ingles",False),
               antes=self.antes_charla(q.get("antes",[])),caso=asistente.situacion(*cuantas))
        foto=b""
        if clase=="mirar":
            comprobar(type(q.get("u")) is str,"SELECCION")
            if q["u"]==ADJUNTA:
                comprobar(self.adjunta is not None,"ADJUNTA")
                v=self.leer_medio(self.adjunta["fd"],self.adjunta["r"],"vista",768)
            else:
                v=self.vista(dict(u=q["u"],revelar=True,lado=768))
            m.update(w=v["w"],h=v["h"])
            foto=bytes(v["_bin"])
        propio=q.get("propio","ligera")
        if self.charla is not None and self.charla["propio"]!=propio and not self.charla["espera"]:
            self.cerrar_charla()
        if self.charla is None:
            self.charla=dict(canal=ipc(pedir(self.medios,"charla",propio=propio)),espera=[],clase="",propio=propio)
        try:
            enviar(self.charla["canal"],m,bloque=foto)
        except OSError:
            self.cerrar_charla()
            raise
        self.charla["espera"].append((clase,frase,gente,carpetas,*cuantas))
        self.charla.update(clase=clase,hoy=q["hoy"])
        return {}

    def por_repasar(self):
        """Lo que la primera IA colocó sin estar segura y la segunda no ha mirado todavía."""
        return [g for g,in self.sql("""SELECT g.gid FROM grupos g CROSS JOIN etiquetas e ON e.gid=g.gid CROSS JOIN rutas r ON r.u=g.primero
            WHERE g.estado='OK' AND r.tipo IN ('foto','video') AND e.aceptada=1 AND e.razon=1 AND e.valor<? ORDER BY g.rowid""",(ACEPTA,)).fetchall()
                if "repaso" not in self.resultado(g)]

    def con_la_precisa(self):
        """Si se cuenta con la IA más precisa. En el procesador solo cuando la persona la ha pedido."""
        return self.potencia!="ligera" and (self.grafica or self.potencia=="maxima")

    def por_comprobar(self):
        """Lo que la primera IA veía claro. Solo la más precisa acierta más que ella en estas.

        Con la tarjeta las mira todas, de menos a más seguras. En el procesador tardaría
        días, así que deja las que la primera tenía muy claras."""
        if not self.con_la_precisa():
            return []
        return [g for g,in self.sql("""SELECT g.gid FROM grupos g CROSS JOIN etiquetas e ON e.gid=g.gid CROSS JOIN rutas r ON r.u=g.primero
            WHERE g.estado='OK' AND r.tipo IN ('foto','video') AND e.aceptada=1 AND e.razon=1 AND e.valor>=? AND e.valor<?
            AND e.k IN (%s) ORDER BY e.valor,g.rowid"""%",".join(map(str,asistente.ELEGIBLES.values())),(ACEPTA,2 if self.grafica else MUY_SEGURA)).fetchall()]

    def por_rematar(self):
        """Las difíciles. La más precisa ya las ha mirado y les falta otra mirada."""
        if not self.con_la_precisa():
            return []
        return [g for g,in self.sql("""SELECT g.gid FROM grupos g CROSS JOIN etiquetas e ON e.gid=g.gid
            WHERE g.estado='OK' AND e.aceptada=1 AND e.razon=10 ORDER BY g.rowid""").fetchall() if "vistas" in self.resultado(g)]

    def negados(self,g):
        """Las carpetas en las que la persona ha dicho que no va."""
        return {k for k,in self.sql("SELECT k FROM manual WHERE gid=? AND v='-1'",(g,))}

    def probables(self,g,dato):
        """Los temas que la primera IA ve más probables y la seguridad del primero."""
        negados=self.negados(g)
        cerca=[k for k in dato.get("cerca",[]) if k in asistente.ELEGIBLES.values() and k not in negados]
        valor=dato["puntos"].get(str(cerca[0]),[0])[0] if cerca else 0
        return cerca,valor

    def primera(self,dato):
        """Lo que la primera IA reparte entre las carpetas que se pueden elegir."""
        return [x for x in dato.get("reparto",[]) if x[0] in asistente.ELEGIBLES.values()]

    def entero(self,u,dato):
        """Un vídeo se mira entero: hasta cuatro momentos repartidos, juntos en una imagen."""
        t=sorted({max(0.,float(t)) for t,_ in dato.get("momentos",[])})
        t=sorted({t[round(i*(len(t)-1)/3)] for i in range(4)}) if t else []
        cuadros=[]
        for s in t if len(t)>1 else ():
            try:
                v=self.vista(dict(u=u,revelar=True,lado=512,t=s))
            except (Fallo,OSError) as e:
                if codigo(e)=="PROTECCION":
                    raise
                continue
            cuadros.append(aclarar(pixeles(v)))
            # Entre uno y otro se atiende a la ventana.
            yield
        if len(cuadros)<2:
            return dict(self.vista(dict(u=u,revelar=True,lado=1024)),varios=False)
        h,w=(max(c.shape[i] for c in cuadros) for i in (0,1))
        hoja=np.zeros(((len(cuadros)+1)//2*h,2*w,3),np.uint8)
        for i,c in enumerate(cuadros):
            y,x=i//2*h+(h-c.shape[0])//2,i%2*w+(w-c.shape[1])//2
            hoja[y:y+c.shape[0],x:x+c.shape[1]]=c
        return dict(w=2*w,h=len(hoja),_bin=hoja.tobytes(),varios=True)

    def guardar_ritmos(self):
        """Lo que tarda este equipo, para calcular mejor el tiempo la próxima vez."""
        self.guardar("ritmos",{k:round(self.rumbo.ritmos[k],5) for k in self.rumbo.medidos})

    def calcular_con(self,q):
        """Lo que ha elegido la persona: tarjeta o procesador, y qué modelo."""
        self.grafica=q.get("grafica") is True
        self.potencia,self.propio=q.get("potencia","auto"),q.get("propio","ligera")
        if self.segunda_en not in (None,self.segunda_con()):
            self.cerrar_segunda()

    def segunda_con(self,tarjeta=True):
        return self.grafica and tarjeta,self.potencia,self.propio

    def mirar_con_segunda(self,v,tarjeta=True,centro=False,**q):
        """Una pregunta sobre una foto. El repaso y una búsqueda pueden turnarse.

        Con «centro» solo enseña las tres cuartas partes centrales de cada lado."""
        a=aclarar(pixeles(v))
        h,w=a.shape[:2]
        if centro and min(h,w)>=64:
            a=a[h//8:h//8+h*3//4,w//8:w//8+w*3//4]
        while self.mirando:
            yield
        self.mirando=True
        try:
            for intento in range(2):
                try:
                    nueva=self.segunda is None
                    if nueva:
                        self.segunda_en=self.segunda_con(tarjeta)
                        self.segunda=ipc(pedir(self.medios,"repaso",**dict(zip(("grafica","potencia","propio"),self.segunda_en))))
                        self.debe=0
                    enviar(self.segunda,dict(q,w=a.shape[1],h=a.shape[0]),bloque=a.tobytes())
                    self.debe+=1
                    while True:
                        while not select.select([self.segunda],[],[],.04)[0]:
                            yield
                        res=recibir(self.segunda)
                        self.debe-=1
                        if not self.debe:
                            comprobar(not res.get("error"),res.get("error","CHARLA"))
                            return res
                except (Fallo,OSError) as e:
                    self.cerrar_segunda()
                    if codigo(e)=="PROTECCION":
                        raise
                    if nueva:
                        # Recién abierta y ya no contesta. No hay memoria o falta el modelo.
                        return None
                    # Tras una pausa larga el proceso se ha cerrado solo. Se abre otro.
            return None
        finally:
            self.mirando=False

    def cerrar_segunda(self):
        if self.segunda is not None:
            self.segunda.close()
            self.segunda=self.segunda_en=None
        return {}

    def empezar_cotejo(self,q):
        """La segunda IA mira lo que una búsqueda no tiene claro. No cambia nada guardado."""
        self.parar_cotejo()
        filtro=q.get("filtro")
        comprobar(type(filtro) is dict and self.cargar("listo",False) and self.medios and not self.memoria,"REVISION")
        pedidos=filtro.get("pedidos")
        self.atendidos=None
        self.atender_pedidos(pedidos)
        lista=self.posibles if self.pedido_cotejo(pedidos) else []
        if lista and any(v for k,v in filtro.items() if k not in ("pedidos","pos","limite") and v!="Biblioteca"):
            # Solo lo que cumple lo demás que se ha pedido: la carpeta, la persona, los vídeos…
            inicio,args,_=self.predicado({k:v for k,v in filtro.items() if k!="pedidos"})
            caben={g for g, in self.sql("SELECT DISTINCT g.gid"+inicio,args)}
            lista=[x for x in lista if x[0] in caben]
        if len(lista)>COTEJA:
            # No da tiempo a todas. Se miran las más dudosas. Del resto pasa lo que casi seguro no enseña lo que sobra.
            turno=sorted(range(len(lista)),key=lambda i:-max(r for *_,r in lista[i][1]))
            for g,preguntas in (lista[i] for i in turno[COTEJA:]):
                if all(not bien and r<SIN_TOPE for _,bien,r in preguntas):
                    for frase,*_ in preguntas:
                        self.cotejadas_de.setdefault(frase,{})[g]=False
            lista=[lista[i] for i in sorted(turno[:COTEJA])]
        if self.trabajo is None:
            self.calcular_con(q)
        self.avance_cotejo=dict(total=len(lista),hechos=0,nuevas=0,acabado=not lista)
        if lista:
            self.cotejo=self.cotejar(lista)
        return dict(self.avance_cotejo)

    def cotejar(self,lista):
        a=self.avance_cotejo
        if len(self.cotejadas_de)>12:
            self.cotejadas_de.clear()
        for g,preguntas in lista:
            try:
                u,tipo=self.sql("SELECT r.u,r.tipo FROM grupos g CROSS JOIN rutas r ON r.u=g.primero WHERE g.gid=?",(g,)).fetchone()
                v=(yield from self.entero(u,self.resultado(g))) if tipo=="video" else self.vista(dict(u=u,revelar=True,lado=1024))
            except (Fallo,OSError) as e:
                if codigo(e)=="PROTECCION":
                    raise
                a["hechos"]+=1
                continue
            for frase,bien,_ in preguntas:
                res=yield from self.mirar_con_segunda(v,clase="cotejar",frase=frase,**({"varios":True} if v.get("varios") else {}))
                if res is None:
                    return
                sale=res.get("sale") is True
                self.cotejadas_de.setdefault(frase,{})[g]=sale
                if sale!=bien:
                    break
            else:
                a["nuevas"]+=1
            a["hechos"]+=1
            if res.get("grafica") in ("procesador","preparando") and a["hechos"]>=COTEJA_LENTO:
                break
            yield

    def paso_cotejo(self):
        try:
            next(self.cotejo)
        except StopIteration:
            self.cotejo=None
            self.avance_cotejo["acabado"]=True
        except Exception as e:
            detalle_prueba(e)
            self.cotejo=None
            self.avance_cotejo["acabado"]=True

    def parar_cotejo(self):
        if self.cotejo is not None:
            self.cotejo.close()
            self.cotejo=None
        if self.avance_cotejo:
            self.avance_cotejo["acabado"]=True
        return {}

    def repasar(self):
        """La segunda IA mira las fotos y asistente.juntar y asistente.decidir ponen la regla.

        Nothing a person decided changes. Each answer is saved, so this can stop
        at any time and go on another day. The accurate model looks once at every
        photo, and then again only at the ones still unclear."""
        lista=self.por_repasar()
        sueltas=len(lista)
        lista+=self.por_comprobar()
        if not lista and not self.por_rematar():
            return
        self.operacion="repaso"
        self.rumbo=Rumbo("repaso",self.cargar("ritmos",{}),otra=self.con_la_precisa())
        if self.grafica:
            self.motor.update(grafica="preparando",codigo=0)
        try:
            # Con pocas dudas no compensa preparar la tarjeta, salvo para usar la IA más precisa.
            tarjeta=self.potencia!="ligera" or len(lista)>=MINIMO_TARJETA
            self.fase("La segunda IA repasa las fotos",len(lista))
            for i,g in enumerate(lista):
                if not (yield from self.mirar_otra(g,tarjeta,i>=sueltas)):
                    return
                self.avance["hechos"]+=1
                if i%8==7:
                    self.confirmar()
            lista=self.por_rematar()
            self.fase("La segunda IA mira otra vez las más difíciles",len(lista))
            for i,g in enumerate(lista):
                if not (yield from self.rematar(g)):
                    return
                self.avance["hechos"]+=1
                if i%8==7:
                    self.confirmar()
        finally:
            self.guardar_ritmos()
            self.resumen_actual=None
            self.guardar("epoca",self.cargar("epoca",0)+1)
            self.confirmar()

    def para_mirar(self,g):
        """Lo que se sabe de un archivo y su imagen, o nada si ya lo ha colocado una persona."""
        if self.escalar("SELECT 1 FROM manual WHERE gid=? AND k>0 AND v='1'",(g,)):
            return None,None
        dato=self.resultado(g)
        u,tipo=self.sql("SELECT r.u,r.tipo FROM grupos g CROSS JOIN rutas r ON r.u=g.primero WHERE g.gid=?",(g,)).fetchone()
        try:
            return dato,(yield from self.entero(u,dato)) if tipo=="video" else self.vista(dict(u=u,revelar=True,lado=1024))
        except (Fallo,OSError) as e:
            if codigo(e)=="PROTECCION":
                raise
            return dato,None

    def contestada(self,res):
        """El tema que da la segunda IA y lo que reparte, comprobado. Solo reparte la más precisa."""
        tema,seguro,vistas=res.get("tema"),res.get("seguro"),res.get("vistas",[])
        self.motor.update(grafica=res.get("grafica",""),codigo=res.get("codigo",0),ia=res.get("ia",""))
        comprobar(type(tema) is int and (tema==0 or tema in self.umbrales) and type(seguro) is float and 0<=seguro<=1 and
                  type(vistas) is list and len(vistas)<=2 and all(asistente.es_reparto(v) for v in vistas),"CHARLA")
        return tema,vistas

    def asignar(self,g,dato,tema):
        """Guarda el sitio que le toca tras mirarla."""
        dato["repaso"]=tema
        self.sql("UPDATE resultados SET dato=? WHERE gid=?",(self.cod(dato),g))
        self.etiquetar(g,dato)
        self.resumen_actual=None

    def mirar_otra(self,g,tarjeta,clara):
        """Una foto en la primera vuelta. Falso si no se puede seguir."""
        dato,v=yield from self.para_mirar(g)
        if v is None:
            yield
            return True
        probables,valor=self.probables(g,dato)
        if clara and not probables:
            # No hay otra carpeta posible.
            return True
        primera=self.primera(dato)
        res=yield from self.mirar_con_segunda(v,tarjeta,primera=primera,
            **(dict(clase="entre",temas=probables) if valor>=DUDA and probables else dict(clase="elegir")),
            **({"varios":True} if v.get("varios") else {}))
        if res is None:
            # Sin memoria o sin respuesta. Lo que falta se queda donde lo puso la primera.
            return False
        tema,vistas=self.contestada(res)
        seguro=res["seguro"]
        # Mientras contestaba pudo llegar un ejemplo nuevo o una corrección.
        dato=self.resultado(g)
        if clara and not vistas:
            # La tarjeta no ha podido con la más precisa. La otra no mejora estas.
            return False
        if vistas:
            tema,seguro=asistente.juntar(primera,vistas,self.negados(g),v.get("varios") is True)
            if seguro<asistente.FIRME:
                # Se queda en la más probable hasta la segunda vuelta.
                dato["vistas"]=vistas
        tema=asistente.decidir(probables,valor,tema,"fuerte" if vistas else "ligera",dato.get("pantalla") is True)
        if "vistas" in dato or not vistas and valor<ACEPTA and tema!=(probables or [0])[0] and seguro<.8:
            dato["probable"]=True
        self.asignar(g,dato,tema)
        yield
        return True

    def rematar(self,g):
        """Otra mirada a una difícil: solo el centro y con las carpetas en otro orden. Entre todas se decide."""
        dato,v=yield from self.para_mirar(g)
        if v is None:
            yield
            return True
        res=yield from self.mirar_con_segunda(v,centro=True,clase="otra",**({"varios":True} if v.get("varios") else {}))
        if res is None:
            return False
        _,nuevas=self.contestada(res)
        if not nuevas:
            return False
        dato=self.resultado(g)
        probables,valor=self.probables(g,dato)
        vistas=dato.pop("vistas",None)
        if vistas:
            tema,seguro=asistente.juntar(self.primera(dato),[vistas[0],vistas[-1],*nuevas],self.negados(g),v.get("varios") is True)
            if seguro>=.8:
                dato.pop("probable",None)
            self.asignar(g,dato,asistente.decidir(probables,valor,tema,"fuerte",dato.get("pantalla") is True))
        yield
        return True

    def antes_charla(self,antes):
        """Solo la petición anterior y su orden, con los campos conocidos."""
        comprobar(type(antes) is list and len(antes)<=1,"SELECCION")
        r=[]
        for frase,orden in antes:
            comprobar(type(frase) is str and len(frase)<=asistente.TOPE and type(orden) is dict and
                      orden.get("orden") in asistente.ORDENES,"SELECCION")
            r.append([frase,{k:v for k,v in orden.items() if k in asistente.VACIA and v}])
        return r

    def estado_charla(self):
        c=self.charla
        if c is None:
            return {"cerrada":True}
        if not c["espera"]:
            # Al cabo de un rato sin uso, el proceso se retira solo.
            if select.select([c["canal"]],[],[],0)[0]:
                self.cerrar_charla()
                return {"cerrada":True}
            return {"lista":True}
        if not select.select([c["canal"]],[],[],0)[0]:
            return {"espera":c["espera"][0][0]}
        try:
            res=recibir(c["canal"])
            comprobar(not res.get("error"),res.get("error","CHARLA"))
        except BaseException:
            self.cerrar_charla()
            raise
        clase,frase,gente,carpetas,pantalla,elegidas=c["espera"].pop(0)
        if clase=="orden":
            return {"orden":asistente.asentar(frase,res.get("orden"),carpetas,gente,elegidas,pantalla,c["hoy"])}
        if clase=="preparar":
            return {"lista":True}
        comprobar(type(res.get("texto")) is str,"CHARLA")
        return {"texto":res["texto"][:2000]}

    def cerrar_charla(self):
        if self.charla is not None:
            self.charla["canal"].close()
            self.charla=None
        return {}
