"""Simulación íntegra, reanudación, informe privado y manifiesto sin nombres."""
import hashlib
import secrets
import collections
import select
import unicodedata
from base import *
from conceptos import ramas_copias
from temas import TEMAS,CARPETAS,ruta_copia
from rutas import excluida

def comparable(ruta):
    return unicodedata.normalize("NFC",ruta).casefold()

def campos(meta):
    return {k:meta[k] for k in ("w","h","duracion","codec","fecha","dispositivo","orientacion",
         "icc","gps","exif","iptc","xmp","vinculo","movimiento","video_integrado","hdr","cuadros",
         "secuencia","tiempo_estimado","perfil_salida","bits") if k in meta}

class Planes:
    def ubicacion(self,r,fecha,temas_privados=False,en=False,juntas=False):
        padre=r
        aux=r["tipo"]=="aux"
        if aux:
            relacionado=self.sql("""SELECT x.* FROM rutas x JOIN relaciones l ON x.u=l.a
              WHERE x.activo=1 AND l.b=? AND l.segura=1 LIMIT 1""",(r["u"],)).fetchone()
            if relacionado:
                padre=relacionado
        g=padre["gid"]
        ficha=self.sql("SELECT * FROM grupos WHERE gid=?",(g,)).fetchone()
        privada=ficha is None or bool(ficha["privado"])
        etiquetas=self.tags(g) if ficha else []
        aceptadas=[k for k,_,_,ok in etiquetas if ok==1]
        oculta,normal,repetida=ramas_copias(en)
        # Con un permiso único, lo sensible va en su propio tema. Sin él sigue
        # en una rama aparte, que no se copia si la persona no la incluye.
        apartada=privada and not temas_privados
        prefijo=oculta+"/" if apartada else ""
        adicional=ficha is not None and padre["u"]!=ficha["primero"]
        if adicional:
            base=prefijo+repetida+"/"+g
            rama=prefijo+repetida+("/‹group›" if en else "/‹grupo›")
        else:
            # Todos los componentes principales de un conjunto tienen el mismo
            # destino, aunque un MOV y su foto sugieran fechas o temas diferentes.
            cabeza=ficha
            categorias=aceptadas
            if r["conjunto"] and ficha is not None:
                cabeza=self.sql("""SELECT g.* FROM rutas x JOIN grupos g ON g.primero=x.u
                  WHERE x.activo=1 AND x.conjunto=? ORDER BY x.tipo='foto' DESC,
                  x.formato='raw' DESC,x.u LIMIT 1""",(r["conjunto"],)).fetchone()
                comprobar(cabeza and bool(cabeza["privado"])==privada,"PRIVADO")
                categorias=[k for k,_,_,ok in self.tags(cabeza["gid"]) if ok==1]
            if cabeza is None:
                cat="Sidecars to review" if en else "Auxiliares por revisar"
            elif cabeza["estado"] not in ("OK","PENDIENTE"):
                cat="Analysis failed" if en else "No se pudo analizar"
            elif cabeza["estado"]=="PENDIENTE":
                cat="Not analyzed" if en else "Sin analizar"
            elif apartada:
                cat="Private review" if en else "Revisión privada"
            elif cabeza["marca"]<0:
                # Lo que la persona aparta no vuelve a mezclarse con su tema.
                cat="Set aside" if en else "Apartadas"
            elif categorias:
                k=next((k for k in categorias if k!=11),categorias[0])
                # A privacy flag controls the branch. In the opt-in topic
                # layout, prefer a more specific accepted label if available.
                if privada and k==11 and len(categorias)>1 and self.tema_copias(cabeza["gid"])!=11:
                    k=categorias[1]
                cat=ruta_copia(k,en,juntas,"" if k in TEMAS else
                               self.leer(self.escalar("SELECT nombre FROM categorias WHERE k=?",(k,))))
            else:
                cat="Unclassified" if en else "Sin clasificar"
            base=prefijo+normal+"/"+cat
            rama=base
            if fecha and cabeza is not None:
                dia=self.resultado(cabeza["gid"]).get("meta",{}).get("fecha","")
                if len(dia)>=10 and dia[:4].isdecimal() and dia[5:7].isdecimal():
                    base+="/"+dia[:4]+"/"+dia[5:7]
                else:
                    base+="/Unknown date" if en else "/Fecha desconocida"
        if r["conjunto"]:
            base+=("/Set-" if en else "/Conjunto-")+r["conjunto"]
        nombre=self.leer(r["ruta"]).rsplit("/",1)[-1]
        return dict(carpeta=base,rama=rama,nombre=nombre,privada=privada,aux=aux,
                    adicional=bool(adicional),etiquetas=aceptadas)

    def planificar(self,q):
        comprobar(self.cargar("listo",False) and not self.cargar("muestra",False),"REVISION")
        comprobar(self.destino is not None,"SIN_PLAN")
        info=pedir(self.destino,"estado")
        comprobar(info["disco"]==q["destino"]["sello"],"CAMBIO")
        ident=secrets.token_hex(12)
        admitir=q["privados"] is True
        temas=q.get("temas_privados",False)
        comprobar(type(temas) is bool and (not temas or admitir),"PRIVADO")
        en=q.get("carpetas_en",False)
        comprobar(type(en) is bool,"SELECCION")
        juntas=q.get("juntas",False)
        comprobar(type(juntas) is bool,"SELECCION")
        anio=bool(q["fecha"])
        self.descartar_simulaciones()
        self.sql("CREATE TEMP TABLE IF NOT EXISTS directorios(u TEXT PRIMARY KEY, d TEXT) WITHOUT ROWID")
        self.sql("DELETE FROM directorios")
        self.sql("INSERT INTO planes VALUES(?,?,?,?,?,?,?,?)",(ident,self.cod(q["destino"]),"",int(admitir),int(anio),None,"SIMULADO",int(time.time())))
        firma=hashlib.sha256(serializar([self.cargar("perfil"),q["destino"],admitir,anio]))
        # Bind the full folder vocabulary to the plan, even if an updated
        # default category currently has no files. Never resume an older
        # consent after a change to any of the built-in output names.
        firma.update(serializar(["layout-v6",CARPETAS,sorted(TEMAS.items())]))
        # A previous consent must never carry over from another privacy
        # setting, even with no labeled private media in that particular plan.
        if temas:
            firma.update(b"temas-privados-v1")
        if en:
            firma.update(b"folders-en-v1")
        if juntas:
            firma.update(b"juntas-v1")
        tree=collections.Counter()
        contador=collections.Counter(asignacion=0,bytes=0,sin_autorizar=0,aux=0,privadas=0,
                                     incompatibles=0,colisiones=0,adicionales=0,principales=0)
        fila=self.sql("""SELECT count(*) FROM rutas WHERE activo=1 AND tipo IN ('foto','video','aux')""").fetchone()
        self.fase("Simulación de copias",fila[0])
        b=info["bloque"]
        for r in self.sql("""SELECT * FROM rutas WHERE activo=1 AND tipo IN ('foto','video','aux')
                              ORDER BY u"""):
            d=self.ubicacion(r,anio,temas,en,juntas)
            base,nombre,rama=d["carpeta"],d.pop("nombre"),d.pop("rama")
            objetivo=base+"/"+nombre
            clave=self.id(comparable(objetivo))
            if self.escalar("SELECT 1 FROM salidas WHERE plan=? AND indice=?",(ident,clave)):
                objetivo=base+("/Path-" if en else "/Ruta-")+r["u"]+"/"+nombre
                clave=self.id(comparable(objetivo))
                contador["colisiones"]+=1
            d["ruta"]=objetivo
            # La fila del inventario se reutiliza por ruta. Conservamos la
            # identidad del contenido de esta exportación por separado.
            d["contenido"]=r["gid"]
            d["huella"]=self.id(r["firma"])
            estado="PENDIENTE"
            if d["privada"]:
                contador["privadas"]+=1
                if not admitir:
                    contador["sin_autorizar"]+=1
                    estado="RESERVADA"
            if estado!="RESERVADA":
                if any(len(os.fsencode(c))>info["nombre_max"] for c in objetivo.split("/")):
                    contador["incompatibles"]+=1
                contador["bytes"]+=r["tam"]
                contador["asignacion"]+=((r["tam"]+b-1)//b+1)*b
                contador["aux" if d["aux"] else "adicionales" if d["adicional"] else "principales"]+=1
                tree[rama]+=1
            if r["conjunto"]:
                self.sql("INSERT INTO directorios VALUES(?,?)",(r["u"],self.id(objetivo.rpartition("/")[0])))
            self.sql("INSERT INTO salidas(plan,u,destino,indice,estado) VALUES(?,?,?,?,?)",
                     (ident,r["u"],self.cod(d),clave,estado))
            firma.update(serializar([r["u"],r["gid"],r["firma"],d]))
            self.avance["hechos"]+=1
            if self.avance["hechos"]%160==0:
                yield
        contador["pendientes"]=self.escalar("""SELECT count(*) FROM rutas WHERE activo=1 AND
              (tipo='error' OR problema IN ('NO_MEDIO','INTEGRIDAD','AUX_DUDA'))""")
        contador["logicas"]=self.escalar("SELECT count(*) FROM relaciones WHERE segura=0")
        contador["separadas"]=self.escalar("""SELECT count(*) FROM relaciones l
          JOIN directorios a ON l.a=a.u JOIN directorios b ON l.b=b.u WHERE l.segura=1 AND a.d<>b.d""")
        self.sql("DROP TABLE directorios")
        contador["conjuntos"]=self.escalar("SELECT count(DISTINCT conjunto) FROM rutas WHERE activo=1 AND conjunto<>''")
        contador["etiquetas"]=self.escalar("SELECT count(*) FROM etiquetas WHERE aceptada=1")
        contador["libres"]=info["libres"]
        contador["margen"]=max(16<<20,contador["asignacion"]//20)
        contador["necesarios"]=contador["asignacion"]+contador["margen"]
        hu=firma.hexdigest()
        self.sql("UPDATE planes SET perfil=? WHERE id=?",(hu,ident))
        reanudar=self.escalar("""SELECT id FROM planes WHERE perfil=? AND sello IS NOT NULL AND
                estado IN ('EN_CURSO','INTERRUMPIDO') ORDER BY instante DESC LIMIT 1""",(hu,),None)
        if reanudar:
            existente=self.escalar("""SELECT sum(r.tam) FROM salidas s JOIN rutas r ON r.u=s.u WHERE s.plan=? AND
                     s.estado='VERIFICADA'""",(reanudar,))
            contador["ya_verificados"]=self.escalar("SELECT count(*) FROM salidas WHERE plan=? AND estado='VERIFICADA'",(reanudar,))
            contador["necesarios"]-=existente
        self.simulacion=dict(id=ident,arbol=dict(tree),cuentas=dict(contador),privados=admitir,temas_privados=temas,
                    anio=anio,carpetas_en=en,reanudar=reanudar,epoca=self.cargar("epoca"),destino=q["destino"]["ruta"],
                    fs=q["destino"]["fs"],huella=hu)
        self.confirmar()

    def verificar_interno(self,fd,r):
        if r["tipo"]=="aux":
            return "AUXILIAR"
        ref=self.resultado(r["gid"]).get("meta")
        if not ref:
            return "NO_INTERPRETABLE"
        try:
            meta=self.leer_medio(fd,r)["meta"]
        except (Fallo,OSError) as exc:
            if codigo(exc)=="PROTECCION":
                raise
            return "NO_INTERPRETABLE"
        comprobar(campos(ref)==campos(meta),"INTEGRIDAD")
        return "COINCIDEN"

    def prevision(self,q):
        s=self.simulacion
        comprobar(s and q["id"]==s["id"] and s["epoca"]==self.cargar("epoca"),"SIN_PLAN")
        pos=limite(q.get("pos",0),0,10000000)
        filas=[]
        for u,dato,tam in self.sql("""SELECT s.u,s.destino,r.tam FROM salidas s JOIN rutas r ON r.u=s.u
                  WHERE s.plan=? AND s.estado='PENDIENTE' ORDER BY s.u LIMIT 120 OFFSET ?""",(s["id"],pos)):
            d=self.leer(dato)
            # El árbol de simulación no contiene nombres ni miniaturas.
            filas.append([d["ruta"].rsplit("/",1)[0],u,tam,
                         "Auxiliar" if d["aux"] else "Adicional" if d["adicional"] else "Principal"])
        return dict(pos=pos,filas=filas,total=sum(s["arbol"].values()))

    def una(self,plan,fila):
        u=fila["u"]
        r=self.por_uid(u)
        destino=self.leer(fila["destino"])
        token=json.loads(fila["token"]) if fila["token"] else None
        with cerrar(self.ruta_fd(r)) as src:
            prep=pedir(self.destino,"preparar",rel=destino["ruta"],token=token,
                       verificado=fila["estado"]=="VERIFICADA")
            if token and not prep["revisar"] and token["temp"]:
                self.sql("INSERT INTO incompletas VALUES(?,?,?)",(plan,u,self.cod(token)))
            token=prep["token"]
            self.sql("UPDATE salidas SET token=?,estado='EN_CURSO',error='' WHERE plan=? AND u=?",
                     (json.dumps(token),plan,u))
            self.confirmar()
            enviar(self.destino,dict(op="copiar",firma=json.loads(r["firma"]),token=token,sha=self.leer(r["sha"])),src)
            while True:
                q=recibir(self.destino)
                if "avance" not in q:
                    break
                self.avance["en_copia"]=q["avance"]
                try:
                    yield
                except GeneratorExit:
                    enviar(self.destino,{"seguir":False})
                    recibir(self.destino)
                    raise
                enviar(self.destino,{"seguir":True})
            comprobar(not q.get("error"),q.get("error","DISCO"))
            with cerrar(q.pop("_fd")) as copia:
                q["internos"]=self.verificar_interno(copia,r)
                estable(copia,q["firma"])
                estable(src,json.loads(r["firma"]))
                # Verifica también el vínculo al nombre de origen después de publicar.
                with cerrar(self.ruta_fd(r)) as final:
                    estable(final,json.loads(r["firma"]))
            self.sql("""UPDATE salidas SET resultado=?,estado='VERIFICADA',error='' WHERE plan=? AND u=?""",
                (self.cod(q),plan,u))
            self.confirmar()
            self.avance["bytes"]+=q["bytes"]
            self.avance["en_copia"]=0
            return q

    def cotejar_inventario(self):
        """Detect late additions, including sidecars, and removals.

        Only the existing confined reader can enumerate, under the same
        exclusions. No new content or text is read. Independent of order and
        without retaining clear names or metadata from the whole collection.
        """
        comprobar(self.lector is not None and self.cargar("listo",False),"REVISION")
        yield from self.revisar_vigencia()

    def revisar_vigencia(self):
        # Also used just before the analysis becomes available. Never set
        # 'listo' temporarily just to reuse the export precondition.
        comprobar(self.lector is not None,"REVISION")
        total=self.escalar("SELECT count(*) FROM rutas WHERE activo=1")
        self.fase("Comprobando el inventario de origen",total)
        self.sql("CREATE TEMP TABLE IF NOT EXISTS vigentes(u TEXT PRIMARY KEY) WITHOUT ROWID")
        self.sql("DELETE FROM vigentes")
        pedir(self.lector,"inicio")
        while True:
            entrega=pedir(self.lector,"lote")
            for p,h,err in entrega["datos"]:
                comprobar(not excluida(p,self.excluidas),"EXCLUIDA")
                u=self.id("ruta:"+p)
                fila=self.sql("SELECT firma,problema FROM rutas WHERE u=? AND activo=1",(u,)).fetchone()
                comprobar(fila is not None and fila[0]==serializar(h).decode() and
                          (not err or err==fila[1]),"CAMBIO")
                marca=self.sql("INSERT OR IGNORE INTO vigentes VALUES(?)",(u,))
                comprobar(marca.rowcount==1,"CAMBIO")
                self.avance["hechos"]+=1
            if entrega["final"]:
                break
            yield
        comprobar(self.avance["hechos"]==total,"CAMBIO")
        self.sql("DROP TABLE vigentes")

    def comprobar_lote(self,plan,total):
        """Una incidencia posterior a la copia invalida el cierre del lote."""
        self.fase("Comprobación final de las rutas",total)
        for s in self.sql("""SELECT u,destino,token,resultado FROM salidas
                        WHERE plan=? AND estado='VERIFICADA' ORDER BY u""",(plan,)):
            u=s["u"]
            r=self.por_uid(u)
            dato=self.leer(s["resultado"])
            try:
                with cerrar(self.ruta_fd(r)) as src:
                    estable(src,json.loads(r["firma"]))
                v=pedir(self.destino,"verificar_salida",rel=self.leer(s["destino"])["ruta"],
                        id=json.loads(s["token"])["id"],firma=dato["firma"])
                if v["atime"]!=dato["copia"]["atime"]:
                    dato["copia"]["atime"]=v["atime"]
                    dato["diferencias"]=sorted(set(dato["diferencias"]+["ATIME"]))
                    self.sql("UPDATE salidas SET resultado=? WHERE plan=? AND u=?",(self.cod(dato),plan,u))
            except (Fallo,OSError) as exc:
                self.sql("UPDATE salidas SET estado='INCIDENCIA',error=? WHERE plan=? AND u=?",
                         (codigo(exc),plan,u))
                raise
            self.avance["hechos"]+=1
            if self.avance["hechos"]%16==0:
                yield
        self.confirmar()

    def manifiesto(self,plan):
        pedir(self.destino,"informe_inicio")
        lote=[]
        avisos=0
        for r in self.sql("""SELECT s.*,r.gid,r.conjunto,r.tipo FROM salidas s JOIN rutas r ON r.u=s.u
                       WHERE s.plan=? AND s.estado='VERIFICADA' ORDER BY s.u""",(plan,)):
            resultado=self.leer(r["resultado"]) if r["resultado"] else {}
            avisos+=bool(resultado.get("diferencias"))
            destino=self.leer(r["destino"])
            relaciones=[[z[0],z[1],z[2]] for z in self.sql("""SELECT CASE WHEN a=? THEN b ELSE a END,clase,segura
                             FROM relaciones WHERE a=? OR b=?""",(r["u"],)*3)]
            lote.append(dict(ruta=r["u"],salida=r["indice"],contenido=r["gid"],conjunto=r["conjunto"],
                categorias=destino["etiquetas"],rol=2 if r["tipo"]=="aux" else int(destino["adicional"]),
                estado=r["estado"],verificacion=resultado.get("integridad","PENDIENTE"),
                atributos=resultado.get("diferencias",[]),auxiliares=int(r["tipo"]=="aux"),
                relaciones=relaciones,error=r["error"]))
            if len(lote)>=128:
                pedir(self.destino,"informe_lote",filas=lote)
                lote=[]
                yield
        if lote:
            pedir(self.destino,"informe_lote",filas=lote)
        return pedir(self.destino,"informe_fin")["manifiesto"],avisos

    def exportar(self,q):
        s=self.simulacion
        comprobar(s and q["id"]==s["id"] and s["epoca"]==self.cargar("epoca") and
                  q.get("confirmar") is True,"SIN_PLAN")
        plan=s["reanudar"] if q.get("reanudar") else s["id"]
        comprobar(plan and s["arbol"],"SIN_PLAN")
        # The consent names the exact folder that will hold sensitive copies.
        rama="" if s["temas_privados"] else "/"+ramas_copias(s["carpetas_en"])[0]
        comprobar(not s["privados"] or q.get("confirmar_privado")==s["destino"]+"/PenguinFrameSorter-"+plan+rama,"PRIVADO")
        cuentas=s["cuentas"]
        espacio=pedir(self.destino,"estado")["libres"]
        requerido=cuentas["necesarios"] if q.get("reanudar") else cuentas["asignacion"]+cuentas["margen"]
        comprobar(espacio>=requerido,"ESPACIO")
        comprobar(not cuentas.get("incompatibles"),"LIMITE")
        p=self.sql("SELECT * FROM planes WHERE id=?",(plan,)).fetchone()
        comprobar(p["perfil"]==s["huella"] and p["estado"] not in ("COMPLETO","INCOMPLETO"),"SIN_PLAN")
        yield from self.cotejar_inventario()
        autorizadas=cuentas["principales"]+cuentas["adicionales"]+cuentas["aux"]
        asignadas=self.escalar("SELECT count(*) FROM salidas WHERE plan=? AND estado<>'RESERVADA'",(plan,))
        comprobar(autorizadas==asignadas and autorizadas>0,"INTEGRIDAD")
        sello=self.leer(p["sello"]) if p["sello"] else None
        r=pedir(self.destino,"iniciar",id=plan,continuar=sello,carpetas_en=s["carpetas_en"],privados=s["privados"])
        self.sql("UPDATE planes SET sello=?,estado='EN_CURSO' WHERE id=?",(self.cod(r["sello"]),plan))
        self.guardar("ultimo",plan)
        self.confirmar()
        self.fase("Copias y verificación",autorizadas)
        internos=aux=0
        self.avance["plan"]=plan
        t=self.reloj()
        try:
            for fila in self.sql("SELECT * FROM salidas WHERE plan=? AND estado<>'RESERVADA' ORDER BY u",(plan,)):
                try:
                    dato=yield from self.una(plan,fila)
                except (Fallo,OSError) as e:
                    self.sql("UPDATE salidas SET estado='INCIDENCIA',error=? WHERE plan=? AND u=?",
                             (codigo(e),plan,fila["u"]))
                    if codigo(e)=="DISCO":
                        # El próximo análisis vuelve a leer este archivo entero y,
                        # si sigue ilegible, lo separa como incidencia. El plan
                        # actual conserva su SHA-256 y se puede reanudar.
                        self.guardar("releer",sorted({*self.cargar("releer",[]),fila["u"]})[:1000])
                    raise
                internos+=dato["internos"]=="NO_INTERPRETABLE"
                aux+=dato["internos"]=="AUXILIAR"
                self.avance["hechos"]+=1
                yield
            yield from self.comprobar_lote(plan,autorizadas)
            yield from self.cotejar_inventario()
            nombre,avisos=yield from self.manifiesto(plan)
            pendientes=cuentas["pendientes"]+cuentas.get("sin_autorizar",0)
            verificados=self.escalar("SELECT count(*) FROM salidas WHERE plan=? AND estado='VERIFICADA'",(plan,))
            comprobar(verificados==autorizadas and aux==cuentas["aux"],"INTEGRIDAD")
            estado="INCOMPLETO" if pendientes else "COMPLETO"
            self.sql("UPDATE planes SET estado=? WHERE id=?",(estado,plan))
            self.informe=dict(id=plan,carpeta="PenguinFrameSorter-"+plan,estado=estado,pendientes=pendientes,aux=aux,
                verificados=verificados,medios=verificados-aux,limitaciones=avisos,internos=internos,
                provisionales=self.escalar("SELECT count(*) FROM incompletas WHERE plan=?",(plan,)),
                manifiesto=nombre,segundos=self.reloj()-t)
            self.guardar("informe",self.informe)
            self.avance["verificacion"]=self.reloj()-t
            self.simulacion=None
        except BaseException:
            self.sql("UPDATE planes SET estado='INTERRUMPIDO' WHERE id=?",(plan,))
            raise
        finally:
            self.confirmar()

    def atributos(self,q):
        comprobar(q.get("revelar") is True,"PRIVADO")
        comprobar(self.cargar("listo",False),"REVISION")
        r=self.por_uid(q["u"])
        z=self.sql("SELECT resultado,destino,estado FROM salidas WHERE plan=? AND u=?",
                   (self.cargar("ultimo",""),q["u"])).fetchone()
        comprobar(z and z[0] and z["estado"]=="VERIFICADA","SIN_PLAN")
        comprobado=self.leer(z["destino"])
        comprobar(comprobado.get("contenido")==r["gid"] and
                  comprobado.get("huella")==self.id(r["firma"]),"REVISION")
        d=self.leer(z[0])
        return {k:d[k] for k in ("origen","copia","diferencias","internos","integridad","bytes")}

    def mapa(self,q):
        plan=self.cargar("ultimo","")
        if not plan or not self.cargar("listo",False):
            return {"total":0,"filas":[]}
        p=self.sql("SELECT * FROM planes WHERE id=?",(plan,)).fetchone()
        # Ninguna ruta pasada se reabre. Una exclusión nueva filtra también los informes.
        filtro=" FROM salidas s JOIN rutas r ON s.u=r.u WHERE s.plan=? AND r.activo=1"
        args=[plan]
        ancho=1024
        if q.get("u"):
            filtro+=" AND s.u=?"
            args.append(q["u"])
            ancho=None
        total=self.escalar("SELECT count(*)"+filtro,args)
        if q.get("revelar") is not True:
            return {"total":total,"filas":[]}
        destino=self.leer(p["identidad"])["ruta"]
        filas=[]
        for z in self.sql("SELECT s.*,r.ruta,r.gid,r.firma"+filtro+" ORDER BY s.u LIMIT 100 OFFSET ?",(*args,max(0,int(q.get("pos",0))))):
            d=self.leer(z["destino"])
            vigente=d.get("contenido")==z["gid"] and d.get("huella")==self.id(z["firma"])
            dato=self.leer(z["resultado"]) if vigente and z["estado"]=="VERIFICADA" and z["resultado"] else {}
            ruta=destino+"/PenguinFrameSorter-"+plan+"/"+d["ruta"]
            provisional=json.loads(z["token"]).get("temp","") if z["token"] and z["estado"]!="VERIFICADA" else ""
            anteriores=[self.leer(t[0]).get("temp","") for t in self.sql(
                 "SELECT datos FROM incompletas WHERE plan=? AND u=? LIMIT 100",(plan,z["u"]))]
            provisional="\n".join(x for x in [provisional,*anteriores] if x)
            filas.append(dict(u=z["u"],origen=ruta_visible(self.leer(z["ruta"]),ancho),
                destino=ruta_visible(ruta,ancho) if z["estado"]!="RESERVADA" else "",
                estado=z["estado"] if vigente else "CAMBIO",etiquetas=d["etiquetas"],gid=d.get("contenido",""),
                error=z["error"] if vigente else "CAMBIO",
                provisional=provisional,internos=dato.get("internos",""),diferencias=dato.get("diferencias",[])))
        return {"filas":filas,"total":total,"estado_historico":p["estado"]}
