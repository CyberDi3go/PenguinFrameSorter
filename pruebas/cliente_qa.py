"""Cliente determinista para ensayos aislados. No se distribuye con el ejecutable."""
import os,time,re
from base import pedir,comprobar,Fallo
from integracion import contar

PERFIL=dict(ocr=True,caras=False,perfil="Ahorro",procesos=1,modelo="preciso")

class Cliente:
    def __init__(self,sock):
        self.socket=sock
        self.op,self.nombre=os.environ["PFSORTER_QA"].split("__",1)
        assert re.fullmatch(r"[a-z0-9_-]+",self.nombre)
        self.d="/dev/shm/pfsorter-qa-"+self.nombre
        self.origen=self.d+"/origen"
        self.trabajo=self.d+"/catalogo"
        self.destino=self.d+"/copias"
        self.info=self.p("inicio")

    def p(self,op,**kw):
        return pedir(self.socket,op,**kw)

    def rechazo(self,codigo,op,**kw):
        try:
            self.p(op,**kw)
        except Fallo as e:
            assert e.codigo in codigo.split(),e.codigo
            return
        raise AssertionError("Faltó rechazo")

    def esperar(self,fase=None,incidencia="",tope=480):
        t=time.monotonic()
        while True:
            x=self.p("estado")
            b=x["progreso"]
            if fase and b["fase"]==fase:
                return x
            if not x["trabajando"]:
                comprobar(b["error_fase"]==incidencia,b["error_fase"])
                assert not fase
                return x
            assert time.monotonic()-t<tope
            time.sleep(.025)

    def abrir(self,clave="Prueba de PenguinFrameSorter 5"):
        return self.p("abrir",origen=self.origen,trabajo=self.trabajo,clave=clave)

    def iniciar(self,ramas=(),modo="todo",opciones=PERFIL):
        return self.p("iniciar",ramas=list(ramas),confirmado=True,revisado=True,modo=modo,opciones=opciones)

    def simular(self,privados=True,fecha=True,temas_privados=False,en=False,juntas=False):
        self.p("simular",destino=self.destino,privados=privados,fecha=fecha,temas_privados=temas_privados,carpetas_en=en,juntas=juntas)
        return self.esperar()["simulacion"]

    def exportar(self,s,continuar=False,clave=True):
        plan=s["reanudar"] if continuar else s["id"]
        return self.p("exportar",id=s["id"],confirmar=True,reanudar=continuar,
              confirmar_privado=self.destino+"/PenguinFrameSorter-"+plan+("" if s["temas_privados"] else "/Private" if s["carpetas_en"] else "/Privadas") if clave else "")

    def detenerse(self):
        contar("LISTO_PARA_INTERRUMPIR")
        time.sleep(95)
        raise AssertionError("Faltó terminación del verificador")

    def alcance(self):
        op=self.op
        ramas=["Lote","Extensa/Separada","Oficina/Archivo"]
        if op=="c_error_clave":
            self.rechazo("CLAVE","abrir",origen=self.origen,trabajo=self.trabajo,clave="contraseña de error")
            return
        if op=="c_bloqueo":
            self.rechazo("OCUPADO","abrir",origen=self.origen,trabajo=self.trabajo,clave="Prueba de PenguinFrameSorter 5")
            return
        a=self.abrir()
        if op=="c_cambio":
            assert a["cambio"] is True and not a["ambito"]
            r=set(a["exclusiones"])
            assert {a["exclusiones"][i] for i in a["pendientes"]}=={"Lote","Extensa/Separada"}
            for revisado in (True,False):
                self.rechazo("REVISAR_RAICES","iniciar",ramas=sorted(r),confirmado=True,
                             revisado=revisado,modo="todo",opciones=PERFIL)
            self.rechazo("REVISAR_RAICES","carpetas",ruta=self.origen)
            self.rechazo("REVISAR_RAICES","marcar",ramas=[])
            self.rechazo("REVISAR_RAICES","marcar",ramas=[],resolver=True)
            self.rechazo("REVISAR_RAICES","marcar",ramas=sorted(r|{"Renombrada"}),resolver=True)
            self.rechazo("REVISAR_RAICES","marcar",ramas=sorted(r-{"Lote"}),resolver=True,agregar=True)
            self.rechazo("SELECCION","marcar",ramas=sorted(r-{"Lote"}),resolver=1)
            r.remove("Lote")
            d=self.p("marcar",ramas=sorted(r),resolver=True)
            assert not d["ambito"] and [d["ramas"][i] for i in d["pendientes"]]==["Extensa/Separada"]
            self.rechazo("REVISAR_RAICES","iniciar",ramas=sorted(r),confirmado=True,
                         revisado=True,modo="todo",opciones=PERFIL)
            self.rechazo("REVISAR_RAICES","carpetas",ruta=self.origen+"/Renombrada")
            r.remove("Extensa/Separada")
            d=self.p("marcar",ramas=sorted(r),resolver=True)
            assert not d["pendientes"] and d["ambito"] and d["cambio"]
            r.update(("Lote","Renombrada","Extensa/Reubicada"))
            d=self.p("marcar",ramas=sorted(r))
            assert set(d["ramas"])==r and d["cambio"] and len(d["ambito"])==64
            self.rechazo("PERFIL","iniciar",ramas=d["ramas"],ambito=d["ambito"],
                         confirmado=True,revisado=False,modo="todo",opciones=PERFIL)
            visitas=self.p("carpetas",ruta=self.origen)["rutas"]
            assert not set(visitas)&r and "Lote adicional" in visitas
            self.rechazo("REVISION","estado")
            contar("PERFIL_CAMBIADO_OK")
            return
        assert not a["cambio"]
        if op in ("c_reanudar","c_excluir","c_ultima"):
            assert a["reanudar"] and set(a["exclusiones"])>=set(ramas)
        if op in ("c_excluir","c_ultima"):
            ramas.append("Representante")
        e=self.p("marcar",ramas=ramas+["Lote/Una","Lote"])
        assert set(e["ramas"])==set(ramas)
        for k in ramas:
            self.rechazo("EXCLUIDA","carpetas",ruta=self.origen+"/"+k)
        visitas=self.p("carpetas",ruta=self.origen)["rutas"]
        assert "Lote" not in visitas and "Lote adicional" in visitas
        self.iniciar(ramas,"reanudar" if a["reanudar"] else "todo")
        if op in ("c_cancelar","c_matar"):
            assert self.p("pausa",valor=True)["pausa"]
            antes=self.p("estado")["progreso"]["hechos"]
            time.sleep(.18)
            assert antes==self.p("estado")["progreso"]["hechos"]
            if op=="c_matar":
                self.detenerse()
            assert not self.p("pausa",valor=False)["pausa"]
            r=self.p("cancelar")
            assert not r["trabajando"] and not r["listo"]
            return
        a=self.esperar()
        assert a["listo"]
        t=self.p("resumen")
        adicional=int("Representante" not in ramas)
        assert t["rutas"]==3+adicional and t["principales"]==3 and t["adicionales"]==adicional
        filas=self.p("consulta",filtro=dict(vista="Todas las rutas"))["filas"]
        datos=[self.p("detalle",u=r["u"],revelar=True) for r in filas]
        assert any(z["ruta"].startswith("Lote adicional/") for z in datos)
        if op=="c_iniciar":
            z=next(z for z in datos if z["ruta"].startswith("Representante/"))
            self.p("accion",accion="principal",grupos=[z["gid"]],valor=z["u"])
            self.p("accion",accion="marca",grupos=[z["gid"]],valor=1)
            self.p("accion",accion="etiqueta",grupos=[z["gid"]],k=5,valor=1)
            self.p("accion",accion="etiqueta",grupos=[z["gid"]],k=3,valor=1)
            self.p("accion",accion="marca",grupos=[z["gid"]],valor=-1)
            assert self.p("accion",accion="deshacer")["cambios"]==1
            self.p("posicion",pos=2)
        else:
            assert t["pos"]==2
            c=self.p("consulta",filtro=dict(vista="Conservadas",buscar="perro junto al ordenador"))
            assert c["total"]==1
            z=self.p("detalle",u=c["filas"][0]["u"],revelar=True)
            assert z["ruta"].startswith("Representante/" if adicional else "Lote adicional/")
            assert len(z["rutas"])==1+adicional
            if op in ("c_excluir","c_ultima"):
                assert not any(z["ruta"].startswith("Representante/") for z in datos)
                assert self.p("consulta",filtro=dict(vista="Repetidas"))["total"]==0
        if op=="c_excluir":
            x=self.p("consulta",filtro={})["filas"][0]
            self.p("vista",u=x["u"],revelar=True,lado=128)
            s=self.simular()
            assert s["cuentas"]["principales"]==3 and not s["cuentas"]["adicionales"]
            self.exportar(s)
            fin=self.esperar()
            assert fin["informe"]["verificados"]==3
            assert self.p("informe",revelar=True)["total"]==3
        contar(["rutas",t["rutas"],"principales",t["principales"],"adicionales",t["adicionales"]])

    def metadatos(self):
        self.abrir()
        self.iniciar()
        self.esperar()
        t=self.p("resumen")
        contar(["rutas",t["rutas"],"principales",t["principales"],"adicionales",t["adicionales"],
            "auxiliares",t["tipos"].get("aux"),"conjuntos",t["conjuntos"],"errores",t["pendientes"]])
        assert t["rutas"]==6 and t["principales"]==5 and t["adicionales"]==1
        assert t["tipos"]["aux"]==1 and not t["pendientes"] and t["conjuntos"]==1
        filas=self.p("consulta",filtro=dict(vista="Todas las rutas"))["filas"]
        datos={z["ruta"]:z for z in [self.p("detalle",u=r["u"],revelar=True) for r in filas]}
        assert datos["a.jpg"]["gid"]==datos["b.JpEg"]["gid"]!=datos["otro-exif.jpg"]["gid"]
        assert datos["prueba.DNG"]["conjunto"]==datos["prueba.jpeg"]["conjunto"]!=""
        assert datos["a.jpg"]["meta"]["orientacion"]==6
        for campo in ("exif","xmp","gps","iptc","icc"):
            assert datos["a.jpg"]["meta"][campo]
        for k,r in datos.items():
            f="2012-01-03T05:06:07" if k=="otro-exif.jpg" else "2007-08-09T10:11:12"
            assert r["meta"]["fecha"]==f+".12345+02:30"
        s=self.simular()
        assert s["cuentas"]["principales"]==5 and s["cuentas"]["adicionales"]==1 and s["cuentas"]["aux"]==1
        self.exportar(s)
        a=self.esperar()["informe"]
        assert a["estado"]=="COMPLETO" and a["aux"]==1 and not a["internos"]
        r=self.p("informe",revelar=True)
        assert r["total"]==7
        distintos={}
        for z in r["filas"]:
            assert z["estado"]=="VERIFICADA"
            m=self.p("atributos",revelar=True,u=z["u"])
            assert m["integridad"]=="IDENTICA" and m["internos"] in ("COINCIDEN","AUXILIAR")
            for k in ("atime","mtime","xattr"):
                assert m["origen"][k]==m["copia"][k]
            for k in m["diferencias"]:
                distintos[k]=distintos.get(k,0)+1
        contar(["diferencias",distintos])

    def formatos(self):
        import collections
        self.abrir()
        self.iniciar()
        self.esperar(tope=740)
        t=self.p("resumen")
        contar(["inventariadas",t["totales"],"rutas",t["rutas"],"principales",t["principales"],
                 "adicionales",t["adicionales"],"aux",t["tipos"].get("aux",0),
                 "sin analizar",t["pendientes"],"incidencias",t["incidencias"]])
        filas=self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120))["filas"]
        datos={}
        matriz=collections.Counter()
        for r in filas:
            z=self.p("detalle",u=r["u"],revelar=True)
            datos[z["ruta"]]=z
            meta=z["meta"]
            estado=z["grupo"]["estado"]
            fmt=z["formato"]
            if z["tipo"]=="video" and "/" not in z["ruta"]:
                fmt+="."+z["ruta"].rsplit(".",1)[-1].lower()
            matriz[fmt,meta.get("codec","-"),estado]+=1
            if estado=="OK":
                imagen=self.p("vista",u=r["u"],revelar=True,lado=128)
                assert imagen["w"]*imagen["h"]*3==len(imagen["_bin"])
        for k,n in sorted(matriz.items()):
            contar(["formato",*k,n])
        for a,b in (("live A/toma.HEIC","live A/toma.MOV"),("live B/azar.HEIF","live B/azar.MOV"),
                    ("RAW/conjunto.DNG","RAW/conjunto.jpeg")):
            assert datos[a]["conjunto"]==datos[b]["conjunto"]!=""
        assert datos["live A/toma.HEIC"]["gid"]==datos["live B/azar.HEIF"]["gid"]
        assert datos["live A/toma.MOV"]["gid"]!=datos["live B/azar.MOV"]["gid"]
        assert datos["live A/toma.HEIC"]["conjunto"]!=datos["live B/azar.HEIF"]["conjunto"]
        u=datos["live A/toma.HEIC"]["u"]
        self.rechazo("PRIVADO","componentes",u=u)
        variantes=self.p("componentes",u=u,revelar=True)
        assert variantes["total"]==len(variantes["rutas"])==2
        assert {k[1] for v in variantes["rutas"] for k in v["enlaces"] if k[3]=="LIVE" and k[4]}=={
            "live A/toma.MOV","live B/azar.MOV"}
        contar(["variantes",variantes["total"]])
        movimiento=datos["Movimiento/movimiento.JPG"]
        assert movimiento["meta"]["movimiento"] and movimiento["meta"]["video_integrado"]=="h264"
        assert len(movimiento["momentos"])>=3
        assert self.p("vista",u=movimiento["u"],revelar=True,lado=256,t=.6)["_bin"]
        contar(["motion",movimiento["meta"]["video_integrado"],len(movimiento["momentos"])])
        assert datos["vuelta.HEIC"]["formato"]=="webp" and datos["vídeo_rebautizado.jpg"]["tipo"]=="video"
        assert not datos["sin_extension"]["meta"].get("fecha")
        assert datos["alta_resolucion.mp4"]["meta"].get("w")==3840
        assert datos["alto_rango.mp4"]["meta"].get("hdr")
        av1=datos["av1.mkv"]["meta"]
        assert (av1.get("codec"),av1.get("decodificador"))==("av1","libdav1d") and t["pendientes"]==3
        assert len(datos["variable.mp4"]["momentos"])>=2
        e=collections.Counter(x["codigo"] for x in self.p("incidencias")["filas"])
        contar(["incidencias",dict(e)])
        for k in ("PERMISO","VACIO","ENLACE","ESPECIAL","NO_MEDIO","DOCUMENTO","AUX_DUDA"):
            assert e[k]>=1
        self.p("simular",destino=self.destino,privados=False,fecha=False)
        s=self.esperar()["simulacion"]
        assert s["cuentas"]["sin_autorizar"]>0
        vista=self.p("prevision",id=s["id"])
        assert vista["total"]==len(vista["filas"])==46-s["cuentas"]["sin_autorizar"]
        assert all(not fila[0].startswith("Privadas/") for fila in vista["filas"])
        s=self.simular()
        assert self.p("prevision",id=s["id"])["total"]==46
        assert s["cuentas"]["separadas"]>=1
        self.exportar(s,clave=False)
        assert not self.esperar(incidencia="PRIVADO")["informe"]
        self.exportar(s)
        a=self.esperar(tope=220)["informe"]
        contar(["copias",a["verificados"],"auxiliares",a["aux"],"no interpretables",a["internos"],
            "pendientes",a["pendientes"],"estado",a["estado"]])
        assert a["estado"]=="INCOMPLETO" and a["pendientes"]>0 and a["aux"]==5

    def aislamiento(self):
        if self.op=="demora":
            assert self.info["modelos"]["preciso.onnx"]
            self.abrir()
            self.iniciar()
            final=self.esperar(tope=200)
            assert not final["motor"]["clip"] and final["listo"]
            r=self.p("consulta",filtro={})
            assert r["filas"] and all(z["privado"] for z in r["filas"])
            assert r["total"]==self.p("resumen")["pendientes"]
            contar("EXPIRACION_SEGURA")
            return
        if self.op=="sinmodelos":
            assert not any(self.info["modelos"].values()) and not self.info["ocr"]
            self.rechazo("MODELO","modelos_locales",ruta=self.d+"/malos")
            self.abrir()
            self.iniciar()
            self.esperar()
            r=self.p("consulta",filtro={})
            assert r["filas"] and all(z["privado"] for z in r["filas"])
            assert r["total"]==self.p("resumen")["pendientes"]
            return
        if self.op=="importar":
            assert not self.info["modelos"]["preciso.onnx"]
            r=self.p("modelos_locales",ruta=self.d+"/verificados")
            assert all(r["modelos"].values())
            self.rechazo("SOLAPA","abrir",origen=self.d+"/verificados",trabajo=self.trabajo)
            self.abrir()
            self.iniciar()
            assert self.esperar()["motor"]["clip"]
            return
        assert self.p("menu",quitar=False)["instalado"]
        self.rechazo("COLISION","menu",quitar=False)
        assert not self.p("menu",quitar=True)["instalado"]
        for p in ("/proc","/sys","/dev","//red","/../../remoto"):
            self.rechazo("LOCAL ENLACE","carpetas",ruta=p)
        self.p("carpetas",ruta=self.origen)
        self.abrir()
        self.rechazo("INSTALAR","menu",quitar=False)
        self.iniciar(opciones=dict(PERFIL,caras=True))
        a=self.esperar()
        assert a["motor"]["clip"] and a["motor"]["caras"]
        r=self.p("consulta",filtro={"buscar":"vídeos"})
        assert r["total"]==1
        z=r["filas"][0]
        self.rechazo("PRIVADO","detalle",u=z["u"])
        self.rechazo("PRIVADO","vista",u=z["u"])
        d=self.p("detalle",u=z["u"],revelar=True)
        for t in (0,.18,.41,.76):
            assert "_bin" in self.p("vista",u=z["u"],revelar=True,lado=256,t=t)
        self.p("incidencias")
        s=self.simular()
        self.exportar(s)
        a=self.esperar()["informe"]
        assert a["verificados"]==3 and a["estado"]=="INCOMPLETO"
        assert self.p("informe")=={"total":3,"filas":[]}
        assert self.p("informe",revelar=True)["total"]==3

    def texto(self):
        modo=self.op.split("_")[1]
        a=self.abrir(clave="")
        self.iniciar(modo="reanudar" if a["reanudar"] else "todo",opciones=dict(PERFIL,caras=True,ocr=modo!="apagado"))
        if modo in ("cancelar","matar"):
            t=time.monotonic()
            while True:
                x=self.p("estado")
                assert time.monotonic()-t<110 and x["trabajando"]
                av=x["progreso"]
                if av["fase"]=="Clasificando por temas" and av["hechos"]>=1:
                    break
                time.sleep(.018)
            # Comprobar también la biblioteca parcial antes de interrumpir.
            # La protección no debe depender de haber publicado la galería.
            assert self.p("pausa",valor=True)["pausa"]
            def parciales():
                assert not self.p("estado")["listo"]
                for vista,n in (("Biblioteca",4),("Repetidas",1),("Todas las rutas",5)):
                    z=self.p("consulta",filtro=dict(vista=vista))
                    assert z["total"]==len(z["filas"])==n
                    for x in z["filas"]:
                        assert x["privado"]
                        assert all(k not in x for k in ("ruta","meta","etiquetas","caras","vector"))
                        self.rechazo("REVISION","vista",u=x["u"],revelar=True)
            parciales()
            if modo=="matar":
                contar("NEUTROS_OK")
                self.detenerse()
            assert not self.p("cancelar")["trabajando"]
            parciales()
            contar("NEUTROS_OK")
            return
        self.esperar(tope=240)
        t=self.p("resumen")
        assert t["rutas"]==5 and t["principales"]==4 and t["privadas"]==4 and not t["personas"]
        for vista in ("Biblioteca","Repetidas","Revisión privada","Todas las rutas"):
            z=self.p("consulta",filtro=dict(vista=vista))
            assert z["total"] in (1,4,5)
            for x in z["filas"]:
                assert x["privado"]
                assert all(k not in x for k in ("ruta","meta","etiquetas","caras","vector"))
                self.rechazo("PRIVADO","vista",u=x["u"])
        if modo=="erroneo":
            assert self.p("consulta",filtro=dict(k=8))["total"]==4
        if modo in ("exito","erroneo","reinicio"):
            s=self.simular()
            self.exportar(s)
            assert self.esperar()["informe"]["verificados"]==5
            assert self.p("informe",revelar=True)["total"]==5
        contar("NEUTROS_OK")

    def cortes(self):
        self.abrir()
        self.iniciar()
        self.esperar()
        en=self.op.endswith("_en")
        op=self.op.removesuffix("_en")
        self.rechazo("SELECCION","simular",destino=self.destino,fecha=True,privados=True,carpetas_en=1)
        anterior=self.simular(en=not en)
        assert not anterior["reanudar"]
        s=self.simular(en=en)
        assert s["huella"]!=anterior["huella"] and s["carpetas_en"] is en
        if op=="f_verificada":
            assert not s["reanudar"]
        else:
            assert s["reanudar"] and s["cuentas"]["ya_verificados"]>=1
        # A previous consent or the other language's private destination
        # cannot authorise this new plan, including during a resume.
        plan=s["reanudar"] or s["id"]
        err=self.destino+"/PenguinFrameSorter-"+plan+("/Privadas" if en else "/Private")
        self.p("exportar",id=s["id"],confirmar=True,reanudar=bool(s["reanudar"]),confirmar_privado=err)
        assert not self.esperar(incidencia="PRIVADO")["informe"]
        s=self.simular(en=en)
        assert (s["reanudar"]==plan) if op!="f_verificada" else not s["reanudar"]
        self.exportar(s,continuar=bool(s["reanudar"]))
        fin=self.esperar(tope=150)
        assert op=="f_final"
        a=fin["informe"]
        assert a["estado"]=="COMPLETO" and a["verificados"]==4 and a["provisionales"]==1
        r=self.p("informe",revelar=True)
        assert r["total"]==4 and sum(bool(z["provisional"]) for z in r["filas"])==1
        assert all(z["estado"]=="VERIFICADA" for z in r["filas"])

    def camaras(self):
        # Only known test fixtures from authenticated upstream archives.
        # Neither the salted oracle nor any EXIF, path or OCR value is logged.
        import collections,hashlib
        self.abrir()
        self.iniciar(opciones=dict(PERFIL,perfil="Equilibrado"))
        m=self.esperar(tope=1050)
        assert m["motor"]["clip"] and m["motor"]["ocr"]
        t=self.p("resumen")
        assert t["rutas"]==24 and t["principales"]==21 and t["adicionales"]==3
        filas=self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120))["filas"]
        assert len(filas)==24
        controles={}
        vistos=collections.Counter()
        privadas=metas=distintas=negadas=0
        familias=collections.Counter()
        pendientes=set()
        for r in filas:
            d=self.p("detalle",u=r["u"],revelar=True)
            j,k,h=d["ruta"].split(".")[0].split("-")
            i=int(j)
            assert i not in controles
            controles[i]=d["gid"]
            indice=i if i<21 else (1,7,14)[i-21]
            grupo=d["grupo"]
            meta=d["meta"]
            estado=grupo["estado"]
            if grupo["privado"]:
                privadas+=1
                self.rechazo("PRIVADO","vista",u=r["u"],lado=128)
                negadas+=1
            if estado=="OK":
                imagen=self.p("vista",u=r["u"],revelar=True,lado=128)
                assert 0<imagen["w"]*imagen["h"]*3==len(imagen["_bin"])
            else:
                assert grupo["privado"]
            if indice in (7,8,18,20):
                assert grupo["privado"]
            if h!="0":
                referencia=(meta.get("fecha"),meta.get("orientacion"),meta.get("dispositivo"),meta.get("gps"))
                if hashlib.sha256(bytes.fromhex(k)+repr(referencia).encode()).hexdigest()==h:
                    metas+=1
                else:
                    distintas+=1
            zona="medios" if indice<9 else "muestras"
            vistos[(zona,d["formato"],estado,int(bool(meta.get("solo_previa"))))]+=1
            if 9<=indice<=17:
                assert d["formato"]=="raw"
                familia=("dng","dng","raf","rw2","nef","cr2","cr3","mrw","raw")[indice-9]
                familias[(familia,estado)]+=1
            if estado!="OK":
                pendientes.add(d["gid"])
        assert set(controles)==set(range(24))
        assert all(controles[j+21]==controles[i] for j,i in enumerate((1,7,14)))
        assert negadas==privadas and len(pendientes)==t["pendientes"]
        contar(["camaras",24,21,3,privadas,t["pendientes"],negadas])
        for (z,f,e,v),n in sorted(vistos.items()):
            contar(["lector",z,f,e,v,n])
        for (f,e),n in sorted(familias.items()):
            contar(["raw",f,e,n])
        contar(["campos",metas,distintas])
        bloqueado=self.simular(privados=False)
        assert bloqueado["cuentas"]["sin_autorizar"]==privadas
        plan=self.simular()
        self.exportar(plan)
        a=self.esperar(tope=650)["informe"]
        contar(["copia",a["estado"],a["verificados"],a["internos"],a["provisionales"]])
        assert a["estado"]=="COMPLETO" and a["verificados"]==24 and not a["provisionales"]
        assert metas>=4 and not distintas

    def ejemplos(self):
        # Los formatos se comprueban por índice. No registrar nombres, textos,
        # EXIF, miniaturas, vectores, fechas reales ni otros datos de ensayo.
        import hashlib,collections
        self.abrir()
        self.iniciar(opciones=dict(PERFIL,perfil="Equilibrado"))
        m=self.esperar(tope=1050)
        assert m["motor"]["clip"] and m["motor"]["ocr"]
        t=self.p("resumen")
        contar(["ejemplos",t["rutas"],t["principales"],t["adicionales"],t["pendientes"]])
        assert t["rutas"]==15 and t["principales"]==12 and t["adicionales"]==3
        nombres={hashlib.sha256(("ejemplo"+str(i)).encode()).hexdigest()[:16]:i for i in range(15)}
        filas=self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120))["filas"]
        assert len(filas)==15
        controles={}
        formatos=("heic","avif","jpeg","webp","jpeg","webp","png","jpeg","png","png","png","jpeg")
        vistos=collections.Counter()
        for r in filas:
            d=self.p("detalle",u=r["u"],revelar=True)
            i=nombres[d["ruta"].split(".")[0]]
            assert i not in controles
            k=i if i<12 else (0,2,10)[i-12]
            assert d["formato"]==formatos[k]
            if k==0:
                # The external reader counts two top-level HEVC items.
                assert d["meta"]["solo_previa"] and d["grupo"]["privado"]
                self.rechazo("PRIVADO","vista",u=r["u"],lado=128)
            estado=d["grupo"]["estado"]
            if estado=="OK":
                imagen=self.p("vista",u=r["u"],revelar=True,lado=128)
                assert 0<imagen["w"]*imagen["h"]*3==len(imagen["_bin"])
            else:
                assert d["grupo"]["privado"]
            controles[i]=d["gid"]
            vistos[(d["formato"],estado)]+=1
        assert all(controles[j+12]==controles[i] for j,i in enumerate((0,2,10)))
        for (f,e),n in sorted(vistos.items()):
            contar(["lector",f,e,n])
        bloqueado=self.simular(privados=False)
        assert bloqueado["cuentas"]["sin_autorizar"]>=2
        contar(["heic privado",2,"vistas sin permiso rechazadas",2])
        plan=self.simular()
        self.exportar(plan)
        a=self.esperar(tope=800)["informe"]
        contar(["integridad",a["estado"],a["verificados"],a["internos"],a["provisionales"]])
        assert a["estado"]=="COMPLETO" and a["verificados"]==15 and not a["provisionales"]

    def superficies(self):
        # Lote sintético sin nombres descriptivos. Ninguna imagen o frase en el informe.
        import hashlib
        self.abrir()
        self.iniciar(opciones=dict(PERFIL,perfil="Equilibrado",procesos=1))
        m=self.esperar(tope=1320)
        assert m["motor"]["clip"] and m["motor"]["ocr"]
        t=self.p("resumen")
        n=t["rutas"]
        assert 4<=n<=80 and t["principales"]==n and not t["pendientes"]
        nombres={hashlib.sha256(("pfsorter"+str(i)).encode()).hexdigest()[:14]+".png":i for i in range(n)}
        filas=self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120))["filas"]
        assert len(filas)==n
        salida={}
        for r in filas:
            d=self.p("detalle",u=r["u"],revelar=True)
            assert d["ocr"]
            i=nombres[d["ruta"]]
            assert i not in salida
            p={k:[a,valor,motivo] for k,valor,motivo,a in d["etiquetas"]}
            if p.get(4,[-1,0,0])[2]==9:
                # With the default threshold an alignment can protect a file
                # and expose a candidate, but cannot approve it.
                assert d["grupo"]["privado"] and p[4][0]==0
            salida[i]=[int(d["grupo"]["privado"]),p.get(4,[-1,0,0]),p.get(5,[-1,0,0])]
        for i in range(n):
            contar(["panel",i,*salida[i]])

    def calidad(self):
        import hashlib
        a=self.abrir()
        n=22
        def detalles():
            nombres={hashlib.sha256(("pfsorter"+str(i)).encode()).hexdigest()[:14]+".png":i for i in range(n)}
            filas=self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120))["filas"]
            d={}
            for r in filas:
                x=self.p("detalle",u=r["u"],revelar=True)
                if x["ruta"] in nombres:
                    d[nombres[x["ruta"]]]=x
            assert len(d)==n
            return d
        self.iniciar(modo="reanudar" if a["reanudar"] else "muestra",opciones=dict(PERFIL,caras=True))
        estado=self.esperar()
        t=self.p("resumen")
        assert t["rutas"]==n+1 and t["principales"]==n and t["adicionales"]==1 and not t["pendientes"]
        assert estado["motor"]["clip"] and estado["motor"]["caras"]
        d=detalles()
        def etiquetas(i,candidatas=True):
            return {k:[v,r,a] for k,v,r,a in d[i]["etiquetas"] if candidatas or a==1}
        def modificar(indices,k,v,accion="etiqueta"):
            return self.p("accion",accion=accion,k=k,valor=v,grupos=[d[i]["gid"] for i in indices],independiente=True)
        if self.op=="g_ajuste":
            assert t["muestra"]
            for i in range(15):
                contar(["caso",i,"aceptadas",list(etiquetas(i,False)),"dudas",sorted(set(etiquetas(i))-set(etiquetas(i,False))),"privado",d[i]["grupo"]["privado"]])
            # Son dibujos hechos por el laboratorio. «Dibujos» también es correcto.
            for i,k in ((1,13),(2,14),(3,12),(8,5),(9,6),(13,10),(14,9)):
                assert {k,271}&set(etiquetas(i)),(i,k)
            assert sum(k in etiquetas(i) for i,k in ((8,5),(9,6),(13,10),(14,9)))==4
            # Una sola carpeta por imagen, y lo sensible siempre protegido.
            assert all(len(etiquetas(i,False))<=1 for i in d)
            assert not any(set(etiquetas(i)) & {2,3} for i in d)
            assert all(d[i]["grupo"]["privado"] for i in (7,11,12))
            assert modificar([4,15],3,1)["cambios"]==2
            assert modificar([3],3,-1)["cambios"]==1
            assert modificar([9,7],4,1)["cambios"]==2
            assert modificar([8,10],5,1)["cambios"]==2
            assert modificar([6,9,10],1,1)["cambios"]==3
            assert self.p("accion",accion="deshacer")["cambios"]==3
            assert modificar([6],1,1)["cambios"]==1
            assert modificar([6],3,1)["cambios"]==1
            d=detalles()
            assert all(1 not in etiquetas(i,False) for i in (9,10))
            assert {1,3}<=set(etiquetas(6,False))
            # Lo decidido a mano sustituye a la propuesta automática.
            assert set(etiquetas(9,False))=={4} and set(etiquetas(10,False))=={5}
            assert modificar([4],3,1,"evaluar")["cambios"]==1
            assert self.p("medicion")["filas"][2]["excluidos"]==1
            self.p("accion",accion="deshacer")
            assert self.p("consulta",filtro=dict(buscar="perro junto al ordenador"))["total"]>=0
            assert self.p("consulta",filtro=dict(buscar="videos de loros"))["total"]==0
        else:
            assert not t["muestra"] and estado["progreso"]["reusados"]==n
            assert set(etiquetas(9,False))=={4} and set(etiquetas(10,False))=={5}
            assert all(etiquetas(i)[3]==[1.,6,1] for i in (4,15))
            assert 3 not in etiquetas(3) and etiquetas(3)
            # Una mascota concreta solo se marca a mano. El programa no la deduce.
            assert not any(3 in etiquetas(i) for i in range(16,n))
            assert all(1 not in etiquetas(i,False) for i in (9,10))
            assert {1,3}<=set(etiquetas(6,False))
            assert self.p("consulta",filtro=dict(buscar="retrato con un perro"))["total"]>0
            assert all(not x["n"] for x in self.p("medicion")["filas"])

    def independientes(self):
        import hashlib
        self.abrir()
        self.iniciar(opciones=dict(PERFIL,caras=True))
        m=self.esperar()
        assert m["motor"]["clip"] and m["motor"]["caras"]
        # La escena 7 y su foto en monitor 8 pertenecen al mismo subconjunto.
        reales={1:{11},4:{4,5,7},5:{6,8},6:{7,8},7:{9,10},8:{0,1},9:{12},10:{2,3},11:{10},12:{13},13:{15},14:{14}}
        nombres={hashlib.sha256(("pfsorter"+str(i)).encode()).hexdigest()[:14]+".png":i for i in range(16)}
        ids={}
        predichas={}
        for r in self.p("consulta",filtro={})["filas"]:
            d=self.p("detalle",u=r["u"],revelar=True)
            i=nombres[d["ruta"]]
            ids[i]=d["gid"]
            predichas[i]={k:a for k,v,m,a in d["etiquetas"]}
            if i==10:
                assert r["privado"]
            assert d["grupo"]["estado"]=="OK"
        assert len(ids)==16 and len(set(ids.values()))==16
        for k,pos in reales.items():
            for v in (1,-1):
                g=[ids[i] for i in ids if (i in pos)==(v==1)]
                r=self.p("accion",accion="evaluar",valor=v,k=k,grupos=g,independiente=True)
                assert r["cambios"]==len(g)
        def tasa(a,b):
            return round(a/b*100,1) if b else None
        contar(["categoria","N","VP","FP","FN","precision %","exhaustividad %","pendiente %"])
        for r in self.p("medicion")["filas"]:
            k=r["k"]
            if k not in reales:
                assert not r["n"]
                contar(["sin datos de identidad",k])
                continue
            p=reales[k]
            z={i for i,x in predichas.items() if x.get(k)==1}
            dudas=sum(x.get(k)==0 for x in predichas.values())
            vp,fp,fn=len(z&p),len(z-p),len(p-z)
            assert r["n"]==16 and (r["vp"],r["fp"],r["fn"],r["pendientes"])==(vp,fp,fn,dudas)
            contar(["etiqueta",k,16,vp,fp,fn,tasa(vp,len(z)),tasa(vp,len(p)),tasa(dudas,16)])
        assert self.p("consulta",filtro={"reserva":1})["total"]==16

    def perfiles(self):
        self.abrir()
        for i,(perfil,procesos,muestras) in enumerate((("Ahorro",1,4),("Equilibrado",2,7),
                                                       ("Máxima precisión",3,14))):
            self.iniciar(opciones=dict(PERFIL,perfil=perfil,procesos=procesos))
            e=self.esperar(tope=700)
            assert e["motor"]["clip"] and e["motor"]["ocr"]
            t=self.p("resumen")
            r=t["rendimiento"]
            contar(["perfil",perfil,r["procesos"],"momentos",r["fotogramas"],"ocultos",t["privadas"]])
            assert (t["rutas"],t["principales"],t["adicionales"],t["pendientes"])==(4,3,1,0)
            assert (r["n_foto"],r["n_video"],r["reusados"])==(2,1,0)
            assert r["perfil"]==perfil and r["procesos"]==procesos and r["fotogramas"]==muestras
            assert t["privadas"]>=1 and t["enlaces"]==2
            if not i:
                # Sin permiso independiente no se debe crear la copia protegida.
                assert t["privadas"]==1
                filas=self.p("consulta",filtro={"vista":"Todas las rutas","tipo":"foto"})["filas"]
                principal=next(d for d in filas if d["ruta"].startswith("A/"))
                self.p("accion",accion="principal",valor=principal["u"],grupos=[principal["gid"]])
                v=self.p("categoria",k=0,nombre="Extra de laboratorio",umbral=.55)
                propia=next(k for k,n,u in v["categorias"] if n=="Extra de laboratorio")
                assert [propia,"Extra de laboratorio",.55] in v["categorias"] and propia not in range(201,400)
                self.p("categoria",k=11,nombre="Cambio solo del nombre",umbral=.96)
                a=self.p("accion",accion="etiqueta",todos=True,filtro={"tipo":"foto"},valor=1,k=propia)
                assert a["cambios"]==2
                s=self.simular(privados=False,fecha=False)
                assert s["cuentas"]["sin_autorizar"]==1 and s["cuentas"]["colisiones"]==1
                self.exportar(s,clave=False)
                z=self.esperar()["informe"]
                assert (z["estado"],z["verificados"],z["pendientes"])==("INCOMPLETO",3,1)
                contar(["privadas no autorizadas",1,"informe incompleto",3])
            assert self.p("consulta",filtro={"k":propia})["total"]==2
            s=self.simular(privados=True,fecha=True)
            assert s["cuentas"]["colisiones"]==1
            self.exportar(s,clave=False)
            assert not self.esperar(incidencia="PRIVADO")["informe"]
            self.exportar(s)
            z=self.esperar()["informe"]
            assert (z["estado"],z["verificados"],z["pendientes"])==("COMPLETO",4,0)
            f=self.p("informe",revelar=True)
            assert f["total"]==len(f["filas"])==4
            larga=next(d for d in f["filas"] if d["origen"].startswith("B/"))
            assert " … " in larga["origen"] and len(larga["origen"])==1024
            assert not self.p("informe",u=larga["u"])["filas"]
            dato=self.p("informe",u=larga["u"],revelar=True)
            assert dato["total"]==len(dato["filas"])==1
            completa=dato["filas"][0]["origen"]
            assert len(completa)>1200 and " … " not in completa and completa.endswith(r"\n.png")
            assert r"caja-\xfc-\u0001\u202e" in completa
            assert any(r"dato-\xff.\xfe" in d["origen"] for d in f["filas"])
            omitidas=self.p("incidencias",revelar=True)
            doc=next(x for x in omitidas["filas"] if x["codigo"]=="DOCUMENTO")
            assert self.p("incidencias",u=doc["u"])["filas"][0]["ruta"]==""
            doc=self.p("incidencias",u=doc["u"],revelar=True)["filas"][0]
            assert doc["ruta"]==completa.rsplit("/",1)[0]+"/sin-abrir.txt"
            contar(["detalle de ruta largo y nombres escapados",len(completa),"caracteres"])
            protegido=0
            for d in f["filas"]:
                v=self.p("atributos",revelar=True,u=d["u"])
                assert v["integridad"]=="IDENTICA" and not v["copia"]["modo"]&0o7177
                if "XATTR_NO_SEGURO" in v["diferencias"]:
                    protegido+=1
                    assert "user.xdg.trusted" not in v["copia"]["xattr"]
            assert protegido==2
            contar(["verificados",4,"sin marca de confianza heredada",protegido])

    def estimacion_mixta(self):
        # Paired estimate and observation. Keep concurrency and profile fixed.
        muestra=self.op=="estimar_muestra"
        self.abrir()
        self.iniciar(ramas=["Excluir"],modo="muestra" if muestra else "reanudar",
                     opciones=dict(PERFIL,perfil="Equilibrado",procesos=2))
        a=self.esperar(tope=3950)
        assert a["motor"]["clip"] and a["motor"]["ocr"]
        r=self.p("resumen")
        t=r["rendimiento"]
        assert r["principales"]==r["rutas"]==192 and not r["adicionales"]
        assert t["muestra"]==muestra and t["perfil"]=="Equilibrado" and t["procesos"]==2
        assert t["n_foto"]+t["n_video"]==96 and t["n_foto"]>=5 and t["n_video"]>=5
        assert t["ia"]>0 and t["video"]>0 and t["fotogramas"]>=t["n_video"]*3
        assert t["segundos"]>t["visual"]>0 and t["lectura"]>0
        assert self.p("consulta",filtro=dict(vista="Todas las rutas"))["total"]==192
        visibles=self.p("consulta",filtro=dict(vista="Biblioteca"))["total"]
        assert visibles==(96 if muestra else 192)
        if muestra:
            assert t["diversidad"]["candidatos"]==192 and t["diversidad"]["formatos"]==2
            assert not t["reusados"] and set(t["estimacion"])=={"foto","video"}
            for tipo in ("foto","video"):
                assert t["resto"][tipo]+t["n_"+tipo]==96
                assert t["estimacion"][tipo]>0
            contar(["estimacion",t["resto"]["foto"],t["resto"]["video"],
                    t["estimacion"]["foto"],t["estimacion"]["video"]])
        else:
            assert not t["resto"] and not t["estimacion"] and t["reusados"]==96
            assert r["pendientes"]==0
        contar(["coste",int(muestra),t["n_foto"],t["n_video"],t["fotogramas"],t["reusados"],
                 round(t["lectura"],3),round(t["visual"],3),round(t["segundos"],3),
                 round(t["ia"],3),round(t["video"],3)])

    def medidas(self):
        self.abrir()
        muestra=self.op=="coste"
        self.iniciar(modo="muestra" if muestra else "reanudar",
                     opciones=dict(PERFIL,perfil="Equilibrado",procesos=2 if muestra else 1))
        a=self.esperar(tope=590)
        r=self.p("resumen")
        m=r["rendimiento"]
        assert r["principales"]==105 and m["muestra"]==muestra and m["lectura"]>0
        assert m["bytes"]>=0 and m["n_video"]==0 and m["segundos"]>=m["visual"]
        if muestra:
            assert m["n_foto"]==96 and m["estimacion"]["foto"]>0 and m["resto"]=={"foto":9}
            d=m["diversidad"]
            assert d["candidatos"]==105 and d["dispositivos"]==2 and d["epocas"]==2
            assert d["formatos"]==1 and d["aspectos"]>=3 and d["segundos"]>0
            contar(["diversidad",d["candidatos"],"dispositivos",d["dispositivos"],"epocas",d["epocas"],
                    "aspectos",d["aspectos"],"segundos",round(d["segundos"],3)])
            assert r["procesados"]==self.p("consulta",filtro={})["total"]==96
            assert self.p("consulta",filtro={"vista":"Todas las rutas"})["total"]==105
            assert self.p("consulta",filtro={"vista":"Revisión privada"})["total"]==r["privadas_muestra"]
            contar(["visibles",96,"inventariados",105,"fuera de la muestra",9])
            self.p("simular",destino=self.destino,privados=True,fecha=False)
            assert not self.esperar(incidencia="REVISION")["simulacion"]
            contar(["muestra",m["n_foto"],"segundos",round(m["visual"],3),"resto",m["resto"]["foto"],
                   "estimacion",m["estimacion"]["foto"]])
        elif self.op=="coste_todo":
            assert m["n_foto"]==9 and m["reusados"]==96 and not m["resto"]
            contar(["restantes",m["n_foto"],"reusados",m["reusados"],"segundos",round(m["visual"],3)])
            s=self.simular()
            self.exportar(s)
            e=self.esperar()["informe"]
            assert e["verificados"]==106 and e["medios"]==105 and e["aux"]==1 and e["pendientes"]==1
            assert self.p("resumen")["copia_anterior"]["segundos"]>0
            contar(["verificados",e["verificados"],"pendientes",e["pendientes"]])
        else:
            assert m["n_foto"]==1 and m["reusados"]==104
            assert not self.p("informe")["filas"]
            filas=[]
            for pos in (0,100):
                filas.extend(self.p("informe",revelar=True,pos=pos)["filas"])
            cambios=[z for z in filas if z["estado"]=="CAMBIO"]
            assert len(filas)==106 and len(cambios)==1 and cambios[0]["origen"]=="figura.0.png"
            self.rechazo("REVISION","atributos",revelar=True,u=cambios[0]["u"])
            contar(["cambios",len(cambios),"reusados",m["reusados"]])

    def rostros_despues(self):
        """Pedir las caras con la biblioteca ya hecha. Nada cambia de tema y se puede dejar a medias."""
        self.abrir()
        self.iniciar(opciones=dict(PERFIL,procesos=2,perfil="Equilibrado"))
        self.esperar()
        temas=[(c["c"],c["n"],[(h["k"],h["n"],h["dudas"]) for h in c["hojas"]]) for c in self.p("rejilla")["carpetas"]]
        assert temas and self.p("resumen")["caras"] is False
        self.rechazo("SELECCION","rostros")
        self.p("agrupar")
        self.esperar("Buscando caras")
        while self.p("estado")["progreso"]["hechos"]<2:
            time.sleep(.02)
        self.p("cancelar")
        e=self.esperar()
        assert e["listo"] and e["progreso"]["fase"]=="Cancelado" and self.p("resumen")["caras"] is False
        self.rechazo("SELECCION","rostros")
        self.p("agrupar")
        e=self.esperar()
        n=self.p("resumen")
        grupos=self.p("rostros")["filas"]
        assert e["listo"] and e["operacion"]=="agrupar" and n["caras"] and not e["progreso"]["incidencias"]
        assert grupos and grupos[0]["n"]>=3
        assert temas==[(c["c"],c["n"],[(h["k"],h["n"],h["dudas"]) for h in c["hojas"]]) for c in self.p("rejilla")["carpetas"]]
        # Encenderlo no obliga a repetir el análisis.
        self.iniciar(modo="reanudar",opciones=dict(PERFIL,procesos=2,perfil="Equilibrado",caras=True))
        e=self.esperar()
        assert e["progreso"]["reusados"]>=n["rutas"]-n["privadas"]-n["adicionales"]
        assert [(g["p"],g["n"]) for g in self.p("rostros")["filas"]]==[(g["p"],g["n"]) for g in grupos]
        contar(["caras después",len(grupos),grupos[0]["n"],"temas iguales","reusados",e["progreso"]["reusados"]])

    def rostros(self):
        self.abrir()
        permitidos=self.op!="rostros_apagados"
        self.iniciar(opciones=dict(PERFIL,caras=permitidos))
        estado=self.esperar()
        r=self.p("resumen")
        assert estado["motor"]["caras"]==permitidos
        if not permitidos:
            assert not r["personas"]
            self.rechazo("SELECCION","rostros")
            assert not self.p("consulta",filtro={"vista":"Con personas"})["total"]
            return
        grupos=self.p("rostros")["filas"]
        contar(["grupos",len(grupos),"fotos",r["rutas"],"protegidos",r["privadas"],
                "rostros por grupo",[g["n"] for g in grupos]])
        assert grupos and grupos[0]["n"]>=3
        for g in grupos:
            assert len(g["caja"])==4
            assert self.p("vista",u=g["u"],lado=256)["_bin"]
        p=grupos[0]["p"]
        def fichas(persona):
            return self.p("consulta",filtro={"persona":persona})["filas"]
        lista=fichas(p)
        assert all(not f["privado"] for f in lista)
        gids=[lista[0]["gid"]]
        def accion(op,**kw):
            return self.p("cara",accion=op,persona=p,**kw)["personas"]
        def deshacer():
            return self.p("accion",accion="deshacer")["cambios"]
        if self.op=="rostros_inicio":
            n=len(lista)
            accion("nombrar",nombre="Grupo de ensayo")
            assert deshacer()>=n and not self.p("consulta",filtro={"buscar":"Ensayo"})["total"]
            accion("nombrar",nombre="Grupo de ensayo")
            assert self.p("consulta",filtro={"buscar":"Ensayo"})["total"]==n
            antes={c[0] for c in self.p("resumen")["personas"]}
            actual=accion("separar",grupos=gids)
            q=next(c[0] for c in actual if c[0] not in antes)
            assert len(fichas(p))==n-1 and len(fichas(q))==1
            self.p("cara",accion="unir",persona=q,con=p)
            assert len(fichas(p))==n and not fichas(q)
            accion("error",grupos=gids)
            assert len(fichas(p))==n-1
            assert deshacer() and len(fichas(p))==n
            accion("error",grupos=gids)
            contar(["correcciones","nombre","separar","unir","error","deshacer"])
        else:
            assert grupos[0]["nombre"]=="Grupo de ensayo"
            n=len(lista)
            self.p("accion",accion="etiqueta",k=7,valor=1,grupos=gids)
            assert len(fichas(p))==n-1
            self.rechazo("PRIVADO","vista",u=lista[0]["u"])
            contar(["privacidad documento","OK"])

    def progreso(self):
        """Matar el programa a mitad del análisis y continuar sin repetir lo guardado."""
        sigue=self.op=="progreso_sigue"
        self.abrir()
        opciones=dict(PERFIL,perfil="Equilibrado",procesos=16)
        self.iniciar(ramas=["Excluir"],modo="reanudar" if sigue else "todo",opciones=opciones)
        if not sigue:
            t=time.monotonic()
            while True:
                b=self.p("estado")["progreso"]
                if b["fase"]=="Clasificando por temas" and b["hechos"]>=70:
                    self.detenerse()
                assert b["hechos"]<120 or b["fase"]!="Clasificando por temas"
                assert time.monotonic()-t<300
                time.sleep(.01)
        self.esperar(tope=300)
        r=self.p("resumen")
        t=r["rendimiento"]
        assert r["rutas"]==r["principales"]==120 and not r["pendientes"]
        assert t["n_foto"]+t["reusados"]==120 and t["reusados"]>=64
        contar(["progreso conservado",t["reusados"],"analizadas",t["n_foto"],"procesos",t["procesos"]])

    def escala_ficheros(self):
        reinicio=self.op.endswith("_segunda")
        mixto=self.op.startswith("mixto")
        n={"cienmil":1000,"mildatos":10,"mixtocorto":20,"mixtogrande":2000}[self.op.split("_")[0]]
        total=n*100
        self.abrir()
        self.iniciar(ramas=["Excluir"],modo="reanudar" if reinicio else "todo",
                     opciones=dict(PERFIL,perfil="Equilibrado",procesos=2))
        fase=None
        ini=time.monotonic()
        while True:
            s=self.p("estado")
            prog=s["progreso"]
            if prog["fase"]!=fase:
                fase=prog["fase"]
                contar(["fase",fase,round(time.monotonic()-ini,2)])
            if not s["trabajando"]:
                break
            assert time.monotonic()-ini<(14500 if n==2000 else 6850)
            time.sleep(.28)
        assert not prog["error_fase"] and s["listo"] and s["motor"]["clip"] and s["motor"]["ocr"]
        r=self.p("resumen")
        t=r["rendimiento"]
        contar(["rutas",r["rutas"],"principales",r["principales"],"adicionales",r["adicionales"],
                "enlaces",r["enlaces"],"bytes por inodo",r["ocupacion"],"pendientes",r["pendientes"]])
        contar(["analizadas",t["n_foto"],"reutilizadas",t["reusados"],"motor",t["motor"],
                "seg lectura",round(t["lectura"],3),"seg visual",round(t["visual"],3),
                "seg total",round(t["segundos"],3),"bytes catalogo",prog["tam_catalogo"]])
        assert r["rutas"]==total and r["principales"]==n and r["adicionales"]==total-n
        assert r["pendientes"]==r["enlaces"]==r["incidencias"]==0 and r["ocupacion"]==r["bytes"]>0
        videos=n//20 if mixto else 0
        if mixto:
            contar(["videos",t["n_video"],"fotogramas",t["fotogramas"],"seg foto",round(t["ia"],3),
                    "seg video",round(t["video"],3)])
        assert t["n_foto"]==(0 if reinicio else n-videos) and t["reusados"]==(n if reinicio else 0)
        assert t["n_video"]==(0 if reinicio else videos)
        vistas=[("Biblioteca",n,""),("Repetidas",total-n,""),("Todas las rutas",total,"")]
        if mixto:
            vistas.extend([("Todas las rutas",(n-videos)*100,"fotos"),
                           ("Todas las rutas",videos*100,"vídeos")])
        else:
            vistas[2]=("Todas las rutas",total,"fotos")
        for vista,cant,buscar in vistas:
            ini=time.monotonic()
            z=self.p("consulta",filtro=dict(vista=vista,pos=max(0,cant-60),limite=60,buscar=buscar))
            assert z["total"]==cant and len(z["filas"])==min(cant,60)
            assert all(fila["n"]==100 for fila in z["filas"])
            if vista=="Repetidas":
                assert not any(fila["principal"] for fila in z["filas"])
            nombre=vista+" "+buscar if mixto and buscar else vista
            contar([nombre,"ultima pagina",len(z["filas"]),"seg",round(time.monotonic()-ini,4)])
        contar("ESCALA_FICHEROS_OK")

    def memoria(self):
        opts=dict(origen=self.origen,trabajo="",memoria=True)
        if self.op=="swap_ram":
            assert self.info["swap"]
            self.rechazo("RAM_NO_SEGURA","abrir",**opts)
            return
        self.rechazo("SOLO_RAM","abrir",**dict(opts,trabajo=self.trabajo))
        self.rechazo("SOLO_RAM","abrir",**opts,clave="Clave de prueba")
        res=self.p("abrir",**opts)
        assert res["memoria"] and not res["cifrado"] and not res["exclusiones"] and not res["reanudar"]
        self.iniciar(ramas=["Excluir"])
        if self.op=="ram_tope":
            assert not self.esperar(incidencia="TOPE_RAM")["listo"]
            return
        t=self.esperar()
        p=t["progreso"]
        assert t["listo"] and p["libres"]+p["tam_catalogo"]==128<<20 and p["tam_catalogo"]>0
        self.rechazo("SOLO_RAM","simular",destino=self.destino,fecha=False,privados=False)
        self.rechazo("SOLO_RAM","exportar",id="no_debe_salir")
        self.rechazo("SOLO_RAM","informe",revelar=True)
        self.rechazo("INSTALAR","menu",quitar=False)
        assert self.p("resumen")["rutas"]==2
        r=self.p("consulta",filtro={})["filas"]
        assert len(r)==1 and r[0]["n"]==2 and r[0]["marca"]==0
        self.p("accion",accion="marca",grupos=[r[0]["gid"]],valor=1)
        assert self.p("consulta",filtro={})["filas"][0]["marca"]==1
        if self.op=="ram_matar":
            self.detenerse()
        self.p("nuevo")
        res=self.p("abrir",**opts)
        assert res["memoria"] and not res["exclusiones"] and not res["reanudar"]
        contar("RAM_OK")

    def rafagas(self):
        self.abrir()
        self.iniciar(ramas=["No abrir"])
        self.esperar()
        a=self.p("resumen")
        contar(["resumen",a["principales"],a["privadas"],a["similares"]])
        assert a["rutas"]==a["principales"]==3 and a["privadas"]==0 and a["similares"]==2
        assert [(d["nombre"],d["n"]) for d in self.p("valores",campo="fecha")["filas"]]==[("2024-08",2),("2024-07",1)]
        assert self.p("valores",campo="dispositivo")["filas"]==[dict(nombre="Camara sintetica",n=3,clave="")]
        carpeta=self.p("valores",campo="carpeta")["filas"]
        assert len(carpeta)==1 and carpeta[0]["nombre"]=="/" and carpeta[0]["n"]==3
        x=self.p("consulta",filtro={"vista":"Similares y ráfagas"})["filas"]
        assert {k["ruta"] for k in x}=={"0.png","1.png"}
        serie=x[0]["similar"]
        assert serie and x[1]["similar"]==serie and x[0]["gid"]!=x[1]["gid"]
        f={"similares":serie}
        assert self.p("accion",accion="marca",valor=1,todos=True,filtro=f)["cambios"]==2
        assert self.p("consulta",filtro={"vista":"Conservadas"})["total"]==2
        assert self.p("accion",accion="deshacer")["cambios"]==2
        self.p("accion",accion="etiqueta",valor=1,k=11,grupos=[serie])
        b=self.p("resumen")
        assert b["privadas"]==1 and b["similares"]==0 and self.p("consulta",filtro=f)["total"]==0
        assert self.p("valores",campo="dispositivo")["filas"][0]["n"]==2

    def documentos_privados(self):
        self.abrir(clave="")
        self.iniciar(opciones=dict(PERFIL,caras=True,perfil="Equilibrado",procesos=2))
        e=self.esperar(tope=660)
        assert all(e["motor"][k] for k in ("clip","ocr","caras"))
        a=self.p("resumen")
        n=a["principales"]
        z=self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120))
        assert n>20 and z["total"]==len(z["filas"])==a["rutas"]==n*2
        assert a["adicionales"]==n and self.p("consulta",filtro=dict(vista="Repetidas"))["total"]==n
        nivel=self.p("consulta",filtro=dict(k=11))["total"]
        etiquetas=0
        ocr=0
        for r in self.p("consulta",filtro=dict(limite=120))["filas"]:
            d=self.p("detalle",u=r["u"],revelar=True)
            ocr+=int(d["ocr"])
            etiquetas+=int(any(k==11 and si for k,_,_,si in d["etiquetas"]))
        contar(["conteos",n,a["privadas"],nivel,etiquetas,ocr,len(a["personas"])])
        assert a["privadas"]==n and not a["personas"] and ocr==n and not a["pendientes"]
        for x in z["filas"]:
            assert x["privado"] and all(k not in x for k in ("ruta","meta","etiquetas","caras","vector"))
        for k in ("carpeta","fecha","dispositivo"):
            assert not self.p("valores",campo=k)["filas"]
        assert not self.p("rostros")["filas"]
        assert self.p("consulta",filtro=dict(vista="Similares y ráfagas"))["total"]==0
        s=self.simular(privados=False,fecha=False)
        assert s["cuentas"]["sin_autorizar"]==2*n and self.p("prevision",id=s["id"])["total"]==0
        contar("PROTEGIDOS_OK")

    def multipagina(self):
        for ronda in (0,1):
            self.abrir()
            self.iniciar(ramas=["Fuera"])
            self.esperar(tope=240)
            r=self.p("resumen")
            assert r["rutas"]==r["principales"]==r["privadas"]==2 and not r["pendientes"]
            t=r["rendimiento"]
            assert t["parciales"]==1 and t["reusados"]==2*ronda
            vistos=set()
            for f in self.p("consulta",filtro={})["filas"]:
                assert f["privado"] and not f.get("ruta")
                u=f["u"]
                self.rechazo("PRIVADO","vista",u=u,lado=128)
                d=self.p("detalle",u=u,revelar=True)
                m=d["meta"]
                n=d["ruta"]
                assert n in ("doble.mpo","principal.jpg")
                vistas=n=="doble.mpo"
                assert m["cuadros"]==2 and m["tiempo_estimado"]
                assert bool(m.get("muestras_omitidas"))!=vistas
                assert bool(m.get("solo_previa"))!=vistas
                assert len(d["momentos"])==(2 if vistas else 0)
                color=self.p("vista",u=u,lado=128,revelar=True,t=0)["_bin"][:3]
                assert color[0]>180 and color[2]<55
                if vistas:
                    otro=self.p("vista",u=u,lado=128,revelar=True,t=.15)["_bin"][:3]
                    assert otro[2]>180 and otro[0]<55
                else:
                    self.rechazo("ANALISIS","vista",u=u,lado=128,revelar=True,t=.15)
                vistos.add(n)
            assert len(vistos)==2
            if ronda:
                sin=self.simular(privados=False,fecha=False)
                assert sin["cuentas"]["sin_autorizar"]==2
                self.exportar(self.simular())
                a=self.esperar()["informe"]
                assert a["estado"]=="COMPLETO" and a["verificados"]==2
            self.p("nuevo")
        self.p("abrir",origen=self.origen,trabajo="",memoria=True,buscar=True)
        self.p("iniciar",modo="busqueda",ramas=["Fuera"],opciones=dict(PERFIL,ocr=False),
               frase="red background",confirmado=True,revisado=True)
        x=self.esperar(tope=240)
        assert x["busqueda"]["parciales"]==1 and x["progreso"]["fotogramas"]==3
        pagina=self.p("pagina_ia",ampliar=True)
        assert pagina["total"]==2
        for f in pagina["filas"]:
            a=dict(pase=pagina["pase"],i=f["i"],lado=600,revelar=True)
            d=self.p("vista_ia",**a)
            if d["ruta"]=="doble.mpo":
                assert not d["parcial"] and d["muestras"]==2
                assert self.p("vista_ia",muestra=1,**a)["_bin"][2]>180
            else:
                assert d["ruta"]=="principal.jpg" and d["parcial"] and d["muestras"]==1
                self.rechazo("SELECCION","vista_ia",muestra=1,**a)
        self.p("nuevo")
        contar("MULTIPAGINA_OK")

    def cierre_medio(self):
        self.abrir()
        self.iniciar()
        self.esperar()
        r,=self.p("consulta",filtro={})["filas"]
        d=self.p("detalle",u=r["u"],revelar=True)
        assert d["grupo"]["estado"]=="OK"
        # Failure after a complete frame and final protocol message.
        self.rechazo("ANALISIS","vista",u=r["u"],revelar=True,lado=400)
        self.p("nuevo")
        contar("CIERRE_DECODIFICADOR_OK")

    def animaciones(self):
        self.abrir()
        self.iniciar()
        self.esperar(tope=520)
        r=self.p("resumen")
        contar(["rutas",r["rutas"],"privadas",r["privadas"],"pendientes",r["pendientes"]])
        assert r["rutas"]==r["principales"]==r["privadas"]==6 and not r["pendientes"]
        objetivo=[(195,22,44),(38,187,86),(39,112,235),(208,151,35)]
        for fila in self.p("consulta",filtro={})["filas"]:
            u=fila["u"]
            assert fila["privado"]
            self.rechazo("PRIVADO","vista",u=u,lado=128)
            d=self.p("detalle",u=u,revelar=True)
            m=d["meta"]
            assert d["grupo"]["estado"]=="OK" and len(d["momentos"])>=3
            k=d["formato"]
            contar([k,m["lector"],m.get("cuadros"),m.get("duracion"),len(d["momentos"])])
            if k=="avif":
                assert m["secuencia"] and (m["codec"],m["decodificador"])==("av1","libdav1d") and m["duracion"]==1.5
                assert len({bytes(self.p("vista",u=u,revelar=True,lado=128,t=t)["_bin"]) for t in (0,.5,1.25)})==3
                continue
            assert m["cuadros"]==4 and m["duracion"]==1.6 and not m.get("tiempo_estimado")
            assert [v[0] for v in d["momentos"]]==[0,.1,.4,1.2]
            for t,rgb in zip((0,.21,.7,1.3),objetivo):
                pix=self.p("vista",u=u,revelar=True,lado=128,t=t)["_bin"]
                assert all(abs(a-b)<=3 for a,b in zip(pix[:3],rgb)) and len(pix)>30
        sin=self.simular(privados=False,fecha=False)
        assert sin["cuentas"]["sin_autorizar"]==6 and self.p("prevision",id=sin["id"])["total"]==0
        s=self.simular()
        self.exportar(s)
        a=self.esperar()["informe"]
        assert a["estado"]=="COMPLETO" and a["verificados"]==6 and not a["internos"]
        contar("ANIMACIONES_OK")

    def archivo_grande(self):
        medido=(1<<32)+1234567
        self.abrir()
        self.iniciar(ramas=("Fuera",))
        self.esperar(tope=1200)
        r=self.p("resumen")
        contar(["rutas",r["rutas"],"protegidas",r["privadas"],"pendientes",r["pendientes"],"bytes",r["bytes"]])
        assert r["rutas"]==r["privadas"]==1 and not r["pendientes"] and r["bytes"]==medido
        u=self.p("consulta",filtro={})["filas"][0]["u"]
        z=self.p("detalle",u=u,revelar=True)
        m=z["meta"]
        assert z["tipo"]=="video" and m["codec"]=="h264" and len(z["momentos"])>=3
        s=self.simular()
        contar(["codec",m["codec"],"instantes",len(z["momentos"]),"bytes",s["cuentas"]["bytes"],
            "necesarios",s["cuentas"]["necesarios"]])
        assert s["cuentas"]["bytes"]==medido and s["cuentas"]["necesarios"]>medido
        self.exportar(s)
        a=self.esperar(tope=1500)["informe"]
        assert a["estado"]=="COMPLETO" and a["verificados"]==1 and not a["internos"]
        q=self.p("atributos",u=u,revelar=True)
        assert q["bytes"]==medido and q["integridad"]=="IDENTICA" and q["internos"]=="COINCIDEN"
        contar("GRANDE_OK")

    def duracion(self):
        self.abrir()
        self.iniciar()
        estado=self.esperar(tope=720)
        assert estado["motor"]["clip"] and estado["motor"]["ocr"]
        r=self.p("resumen")
        assert r["rutas"]==r["principales"]==r["privadas"]==1 and not r["pendientes"]
        u=self.p("consulta",filtro={})["filas"][0]["u"]
        self.rechazo("PRIVADO","vista",u=u,lado=128)
        d=self.p("detalle",u=u,revelar=True)
        m=d["meta"]
        assert d["tipo"]=="video" and m["codec"]=="h264" and m["duracion"]==10800
        assert (m["w"],m["h"],m["fps"])==(1920,1080,25)
        assert len(d["momentos"])>=3 and max(z[0] for z in d["momentos"])>7200
        controles=[(0,0),(3599.90,0),(3600.10,1),(7199.90,1),(7200.10,2),(10799.9,2)]
        for t,indice in controles:
            a=self.p("vista",u=u,revelar=True,lado=192,t=t)["_bin"]
            assert len(a)>128 and a[indice]>220 and all(a[j]<28 for j in range(3) if j!=indice)
        denegada=self.simular(privados=False,fecha=False)
        assert denegada["cuentas"]["sin_autorizar"]==1
        s=self.simular()
        self.exportar(s)
        a=self.esperar(tope=600)["informe"]
        assert a["estado"]=="COMPLETO" and a["verificados"]==1 and not a["internos"]
        contar(["duracion",m["duracion"],"fotogramas muestreados",len(d["momentos"]),"controles",len(controles)])
        contar("DURACION_OK")

    def escenas_publicas(self):
        """Reserva completa, sin referencias, correcciones, rostros ni exportación."""
        import hashlib
        # Fijar antes de medir. Los índices remiten al orden de escenas.py.
        # Las dos imágenes caninas se reservan juntas. No se evalúa identidad.
        if self.op=="aves":
            total=24
            positivos={13:set(range(20)),14:set(range(20,24))}
        elif self.op=="visibles":
            total=20
            positivos={13:set(range(16)),14:set(range(16,20))}
        elif self.op=="equipos":
            total=3
            positivos={4:{1,2},5:{0}}
        elif self.op=="fauna_ajuste":
            total=54
            positivos={13:set(range(20)),14:set(range(20,29)),12:set(range(29,38))}
        elif self.op=="fauna_reserva":
            total=57
            positivos={13:set(range(22)),14:set(range(22,33)),12:set(range(33,41))}
        elif self.op=="cortes_fauna":
            # Tres escenas por vídeo. En varios clips el primer cuadro no
            # contiene el motivo de interés. No se conoce ninguna identidad.
            total=16
            positivos={12:{3,4,5,10,11,12,13,14},13:{0,1,2,6,7,8,9,10,11,12,13,14},
                       14:{7,12,13}}
        elif self.op in ("monitores_ajuste","monitores_reserva"):
            # Physical devices first, followed by the same Debian and fauna
            # controls as in programas. Keep the two splits completely apart.
            if self.op=="monitores_ajuste":
                total,n,m,s,j,h=76,30,14,26,3,8
            else:
                total,n,m,s,j,h=81,28,13,32,4,9
            positivos={4:set(range(n,n+s)),6:set(range(n+s-j,n+s)),
                       5:set(range(n))|set(range(n+s,n+s+h))}
        elif self.op=="juegos_reserva":
            # Keep the same 70 ordered images used for live search. Each game
            # is a screenshot too. The 28 physical devices are separate.
            total=70
            positivos={4:set(range(28,58)),6:set(range(28,48)),5:set(range(28))}
        elif self.op=="programas_ajuste":
            total=46
            positivos={4:set(range(26)),6:set(range(23,26)),5:set(range(26,34))}
        elif self.op=="programas_reserva":
            total=53
            positivos={4:set(range(32)),6:set(range(28,32)),5:set(range(32,41))}
        else:
            assert self.op=="escenas"
            total=12
            positivos={1:{2,3},7:{10},10:{4},12:{0,1},13:set(),14:{11}}
        nombres={hashlib.sha256(("foto"+str(i)).encode()).hexdigest()[:16]:i for i in range(total)}
        self.abrir()
        self.iniciar(opciones=dict(PERFIL,perfil="Equilibrado",procesos=2,caras=False))
        estado=self.esperar(tope=1200)
        assert estado["motor"]["clip"] and estado["motor"]["ocr"] and not estado["motor"]["caras"]
        r=self.p("resumen")
        assert r["rutas"]==r["principales"]==total and not r["personas"] and not r["pendientes"]
        # Known MPF metadata in two unmodified fixtures. Keep them in their
        # original splits and score the available primary picture.
        mpf={"monitores_ajuste":22,"monitores_reserva":2,"juegos_reserva":2}.get(self.op)
        if mpf is not None:
            assert r["rendimiento"]["parciales"]==1
        video=self.op=="cortes_fauna"
        assert r["rendimiento"]["n_video" if video else "n_foto"]==total and not r["rendimiento"]["reusados"]
        assert not any(x["n"] for x in self.p("medicion")["filas"])
        self.rechazo("SELECCION","rostros")
        ids={}
        predicciones={}
        momentos=tramos=saltos=posteriores=0
        for inicio in range(0,total,24):
            pagina=self.p("consulta",filtro={"pos":inicio,"limite":24})
            assert pagina["total"]==total and len(pagina["filas"])==min(24,total-inicio)
            for fila in pagina["filas"]:
                datos=self.p("detalle",u=fila["u"],revelar=True)
                indice=nombres[datos["ruta"]]
                assert datos["grupo"]["estado"]=="OK" and indice not in ids
                if indice==mpf:
                    assert fila["privado"] and datos["meta"]["solo_previa"]
                    assert bool(datos["meta"].get("muestras_omitidas"))==(self.op in ("monitores_reserva","juegos_reserva"))
                    contar("PRINCIPAL_PROTEGIDA_OK")
                if video:
                    assert fila["privado"] and not fila.get("ruta") and datos["tipo"]=="video"
                    assert 5.9<=datos["meta"]["duracion"]<=6.1
                    marcas=datos["momentos"]
                    assert {int(t//2) for t,_ in marcas}=={0,1,2}
                    momentos+=len(marcas)
                    tramos+=3
                    u=fila["u"]
                    self.rechazo("PRIVADO","vista",u=u,tema=12)
                    for peticion in (dict(tema=-1),dict(tema=129),dict(tema=True),dict(tema=13,t=0)):
                        self.rechazo("SELECCION","vista",u=u,revelar=True,**peticion)
                    primeros={}
                    for k in (12,13,14):
                        m=[t for t,clases in marcas if k in clases and 0<=t<datos["meta"]["duracion"]]
                        if m:
                            primeros[k]=min(m)
                    elegido=max(primeros,key=primeros.get,default=128)
                    segundo=primeros.get(elegido)
                    cuadro=self.p("vista",u=u,revelar=True,tema=elegido,lado=192)
                    assert cuadro.get("muestra_tema")==segundo
                    if segundo is not None:
                        saltos+=1
                        posteriores+=int(segundo>=2)
                    directo=self.p("vista",u=u,revelar=True,t=segundo or 0,lado=192)
                    assert "muestra_tema" not in directo and cuadro["_bin"]==directo["_bin"]
                ids[indice]=datos["gid"]
                predicciones[indice]={k:a for k,v,m,a in datos["etiquetas"]}
        assert len(set(ids.values()))==total
        assert not any(x.get(k)==1 for x in predicciones.values() for k in (2,3))
        contar(["escenas",len(ids),"privadas",r["privadas"],"identidades",0])
        if video:
            assert r["rendimiento"]["fotogramas"]==momentos and tramos==48
            contar(["muestras",momentos,"tramos",tramos])
            assert 0<posteriores<=saltos<=16
            contar(["accesos",16,"con_muestra",saltos,"desde_segunda_escena",posteriores])
        if self.op in ("monitores_ajuste","monitores_reserva"):
            for grupo,indices in (("pantallas",range(m)),("aparatos",range(m,n))):
                contar([grupo,len(indices),*(sum(predicciones[i].get(k)==v for i in indices)
                                             for k in (5,4,6) for v in (1,0))])
        if self.op=="juegos_reserva":
            for grupo,indices in (("fisicos",range(28)),("juegos",range(28,48)),
                                  ("otras_apps",range(48,58)),("fauna",range(58,70))):
                contar([grupo,len(indices),*(sum(predicciones[i].get(k)==v for i in indices)
                                             for k in (4,5,6) for v in (1,0))])
        if 1 in positivos:
            consulta=self.p("consulta",filtro={"buscar":"personas"})["filas"]
            encontradas={v["gid"] for v in consulta}
            assert encontradas=={ids[i] for i,x in predicciones.items() if x.get(1) in (0,1)}
            revisar={v["gid"] for v in self.p("consulta",filtro={"vista":"Por revisar"})["filas"]}
            objetivo={ids[i] for i in positivos[1]}
            assert all(not fila.get("ruta") for fila in consulta if fila["privado"])
            contar(["personas",len(consulta),len(encontradas&objetivo),len(revisar&objetivo)])
        for k,pos in positivos.items():
            # Compare the real topic filter to the sealed decisions *before*
            # recording ground truth. A suggestion is never a true positive
            # for automatic classification. Also count its review burden.
            aceptadas={i for i,x in predicciones.items() if x.get(k)==1}
            dudas={i for i,x in predicciones.items() if x.get(k)==0}
            pagina=self.p("consulta",filtro={"k":k,"limite":120})
            encontradas={v["gid"] for v in pagina["filas"]}
            assert pagina["total"]==len(encontradas)<=120
            assert encontradas=={ids[i] for i in aceptadas|dudas}
            assert all(not fila.get("ruta") for fila in pagina["filas"] if fila["privado"])
            assert r["candidatas"].get(str(k),0)==len(dudas)
            for estado,indices in (("aceptadas",aceptadas),("candidatas",dudas)):
                parte=self.p("consulta",filtro={"k":k,"estado_tema":estado,"limite":120})
                assert parte["total"]==len(indices)
                assert {x["gid"] for x in parte["filas"]}=={ids[i] for i in indices}
                assert all(not x.get("ruta") for x in parte["filas"] if x["privado"])
            contar(["filtro",k,len(encontradas),len(pos&aceptadas),len(pos&dudas),
                    len(dudas-pos),len(pos-aceptadas-dudas)])
            for signo in (1,-1):
                grupos=[g for i,g in ids.items() if (i in pos)==(signo==1)]
                if grupos:
                    z=self.p("accion",accion="evaluar",valor=signo,k=k,grupos=grupos,independiente=True)
                    assert z["cambios"]==len(grupos)
        for fila in self.p("medicion")["filas"]:
            k=fila["k"]
            if k not in positivos:
                assert fila["n"]==0
                continue
            detectadas={i for i,x in predicciones.items() if x.get(k)==1}
            dudas=sum(x.get(k)==0 for x in predicciones.values())
            verdaderas=positivos[k]
            vp=len(verdaderas & detectadas)
            fp=len(detectadas-verdaderas)
            fn=len(verdaderas-detectadas)
            assert fila["n"]==total and (fila["vp"],fila["fp"],fila["fn"],fila["pendientes"])==(vp,fp,fn,dudas)
            contar(["clase",k,len(verdaderas),vp,fp,fn,dudas])
        assert self.p("consulta",filtro={"reserva":1})["total"]==total
        contar("ESCENAS_MEDIDAS")

    def guardado(self):
        a=self.abrir()
        caso=self.op.partition("_")[2]
        assert a["listo"] is a["reanudar"] is (caso!="primera")
        self.iniciar(modo={"primera":"todo","nuevas":"reanudar"}.get(caso,"guardado"))
        x=self.esperar()
        total=self.p("consulta",filtro={})["total"]
        leidos=x["progreso"]["bytes"]
        assert x["listo"]
        if caso=="primera":
            assert leidos and total==2 and self.p("consulta",filtro={"vista":"Repetidas"})["total"]==1
            # Repasar lo mismo otra vez tampoco relee las fotos ni las repetidas.
            self.iniciar(modo="reanudar")
            x=self.esperar()
            contar(["SEGUNDA_PASADA",x["listo"],x["progreso"]["bytes"],self.p("consulta",filtro={"vista":"Repetidas"})["total"]])
            assert x["listo"] and not x["progreso"]["bytes"] and self.p("consulta",filtro={"vista":"Repetidas"})["total"]==1
            contar("GUARDADO_ANALIZADO")
        elif caso=="abrir":
            assert not leidos and x["operacion"]=="apertura" and not x["progreso"]["rutas"] and total==2
            filas=self.p("consulta",filtro={})["filas"]
            assert all("_bin" in self.p("vista",u=r["u"],lado=192,revelar=True) for r in filas)
            # Cancelar la apertura no pierde lo analizado.
            self.iniciar(modo="guardado")
            self.p("cancelar")
            assert self.p("estado")["listo"]
            contar("GUARDADO_ABIERTO")
        elif caso=="nuevas":
            assert x["operacion"]=="analisis" and total==4
            tamanos=sum(r["tam"] for r in self.p("consulta",filtro={},revelar=True)["filas"] if r["ruta"].endswith(("nueva.jpg","copia.jpg")))
            assert leidos==tamanos,(leidos,tamanos)
            contar("GUARDADO_NUEVAS")
        else:
            assert x["operacion"]=="analisis" and leidos and total==4
            contar("GUARDADO_DISTINTO")

    def temas(self):
        a=self.abrir()
        primero=self.op=="temas_elegir"
        assert a["reanudar"]!=primero
        self.iniciar(modo="todo" if primero else "reanudar")
        self.esperar()
        filas=self.p("consulta",filtro={})["filas"]
        assert len(filas)==2
        grupos=[r["gid"] for r in filas]
        def marcar(k,accion="etiqueta",valor=1):
            return self.p("accion",accion=accion,k=k,valor=valor,grupos=grupos)["cambios"]
        def planes():
            s=self.simular(True,False,True)
            assert not s["reanudar"]
            return s
        def temas(k):
            for r in filas:
                d=self.p("detalle",u=r["u"],revelar=True)
                assert {1,6}<={e[0] for e in d["etiquetas"] if e[3]}
                assert d["tema"]==k and (not k or d["etiquetas"][0][0]==k)
        if primero:
            assert marcar(6)==marcar(1)==2
            temas(0)
            s=planes()
            assert marcar(6,"tema")==2
            self.rechazo("SIN_PLAN","prevision",id=s["id"])
            temas(6)
            assert self.p("accion",accion="deshacer")["cambios"]==2
            temas(0)
            assert marcar(6,"tema")==2
            assert marcar(6,"etiqueta",-1)==2
            self.p("accion",accion="deshacer")
            temas(6)
            contar("TEMA_ELEGIDO")
        else:
            temas(6)
            s=planes()
            assert sum(s["arbol"].values())==2 and all(r.endswith("/Videojuegos/Juegos") for r in s["arbol"])
            self.exportar(s)
            informe=self.esperar()["informe"]
            assert informe["estado"]=="COMPLETO" and informe["verificados"]==2
            contar("TEMA_RECUPERADO")

    def orden(self):
        """Ordenar la propia carpeta, en varias sesiones. Los archivos se comprueban desde fuera."""
        import json
        self.abrir()
        primera=self.op=="orden_previo"
        self.iniciar(["Familia"],"todo" if primera else "reanudar",dict(PERFIL,ocr=False))
        self.esperar()
        def hacer(op,**kw):
            self.p(op,**kw)
            return self.esperar()
        def prever(**kw):
            return hacer("prever_orden",**dict(dict(fecha=False,juntas=False,carpetas_en=False),**kw))["orden"]
        def filas():
            return self.p("consulta",filtro={},revelar=True)["filas"]
        antes=self.p("resumen")
        cuentas=lambda r:[r[k] for k in ("rutas","principales","adicionales","por_categoria")]
        contar(["cuentas",cuentas(antes)])
        if primera:
            for malo in (dict(id="0"*24),dict(id="0"*24,otra_copia=False),dict(id="0"*24,otra_copia=True,de="x")):
                self.rechazo("SELECCION","aplicar_orden",**malo)
            self.rechazo("SELECCION","prever_orden",fecha=1,juntas=False,carpetas_en=False)
            o=prever()
            self.rechazo("SIN_PLAN","aplicar_orden",id="0"*24,otra_copia=True)
            self.rechazo("SIN_PLAN","deshacer_orden",confirmar=True)
            contar(["previo",o["cuentas"],o["arbol"]])
            assert o["cuentas"]["mover"]>100
            return contar("ORDEN_PREVISTO")
        if self.op=="orden_cortar":
            # Se detiene a mitad. Lo movido queda apuntado y lo demás no se toca.
            o=prever()
            self.p("aplicar_orden",id=o["id"],otra_copia=True)
            self.p("cancelar")
            return contar("ORDEN_CORTADO")
        if self.op=="orden_aplicar":
            o=prever()
            r=hacer("aplicar_orden",id=o["id"],otra_copia=True)["ordenado"]
            contar(["movidos",o["cuentas"],r])
            assert r["hechos"]+sum(r["errores"].values())==o["cuentas"]["mover"]
            r=self.p("resumen")
            assert cuentas(r)==cuentas(antes) and r["ordenadas"]
            for f in filas()[:12]:
                self.p("vista",u=f["u"],revelar=True,lado=96)
            # Lo ya ordenado no vuelve a moverse, aunque cambie el idioma.
            resto=prever(carpetas_en=True)["cuentas"]["mover"]
            contar(["resto",resto])
            return contar("ORDEN_HECHO")
        if self.op=="orden_persona":
            nada=prever()
            contar(["otra_sesion",nada["cuentas"]])
            assert nada["cuentas"]["mover"]==0
            f=next(f for f in filas() if f["ruta"].endswith("monitor.png"))
            k=self.p("categoria",nombre="Londres 2019: viaje",umbral=.5)["k"]
            assert self.p("accion",accion="mover",k=k,valor=1,grupos=[f["gid"]],todos=False,independiente=False,filtro={})["cambios"]==1
            o=prever()
            contar(["persona",o["cuentas"],o["arbol"]])
            r=hacer("aplicar_orden",id=o["id"],otra_copia=True)["ordenado"]
            assert r["hechos"]==1,r
            return contar("ORDEN_PERSONAL")
        vueltas=[]
        while self.p("resumen")["ordenadas"]:
            vueltas.append(hacer("deshacer_orden",confirmar=True)["ordenado"])
            assert len(vueltas)<9
        contar(["vueltas",vueltas])
        assert not any(v["errores"] for v in vueltas) and cuentas(self.p("resumen"))[:3]==cuentas(antes)[:3]
        contar("ORDEN_DESHECHO")

    def repaso(self):
        """Coloca todo lo dudoso sin tocar lo demás, y lo corregido a mano se queda."""
        self.abrir()
        self.iniciar()
        self.esperar()
        def fichas():
            d={}
            for f in self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120),revelar=True)["filas"]:
                d[f["ruta"]]={k:(v,a) for k,v,_,a in self.p("detalle",u=f["u"],revelar=True)["etiquetas"]}
            return d
        antes=fichas()
        dudas={r for r,e in antes.items() if e and not any(a==1 for _,a in e.values())}
        contar(["dudosas",len(dudas),"de",len(antes)])
        assert dudas and self.p("rejilla")["repasables"]==len(dudas)
        # Mientras repasa se puede mirar, filtrar y corregir. Lo corregido a mano se queda así.
        mia=sorted(dudas)[-1]
        ficha=next(f for f in self.p("consulta",filtro=dict(vista="Todas las rutas",limite=120),revelar=True)["filas"] if f["ruta"]==mia)
        assert self.p("repasar")["trabajando"]
        self.p("accion",accion="etiqueta",grupos=[ficha["gid"]],k=8,valor=1)
        assert self.p("resumen")["rutas"]==len(antes) and self.p("estado")["trabajando"]
        self.p("valores",campo="fecha")
        e=self.esperar(tope=1500)
        despues=fichas()
        assert despues[mia][8][1]==1 and [k for k,(_,a) in despues[mia].items() if a==1]==[8]
        assert e["operacion"]=="repaso" and e["listo"] and e["progreso"]["hechos"]==len(dudas)
        assert self.p("rejilla")["repasables"]==0
        resueltas=[]
        for r,e in antes.items():
            if r==mia:
                continue
            if r not in dudas:
                assert despues[r]==e,r
                continue
            # Nada se queda suelto. Cada una acaba en una sola carpeta.
            (k,(_,a)),=despues[r].items()
            assert a==1,r
            resueltas.append([r,k])
        q=self.p("rejilla")["revisar"]
        assert not q["dudosas"] and not q["sin_tema"],q
        contar(["colocadas",len(resueltas),resueltas])
        contar("REPASO_BIEN")

    def encargos(self):
        """Lo que pide el asistente, de principio a fin y con las dos redes reales."""
        a=self.abrir()
        self.iniciar(modo="todo" if self.op=="encargos" else "reanudar",opciones=dict(PERFIL,ocr=True))
        self.esperar()
        def buscar(*pedidos,**mas):
            r=self.p("consulta",filtro=dict(mas,pedidos=list(pedidos)),revelar=True)
            return [f["ruta"] for f in r["filas"]],r["total"]
        loros,n=buscar(dict(frase="un loro"))
        contar(["loros",loros,n])
        # Los tres que lo enseñan, y nada más. El vídeo también, aunque salga al final.
        assert set(loros)=={"guacamayo-0.png","guacamayo-1.png","final.mp4"} and n==3
        # La segunda IA mira lo que no está claro y añade solo lo que confirma.
        pedido=dict(frase="un loro",cotejo=1)
        claras,_=buscar(pedido)
        a=self.p("cotejar",pedidos=[pedido],grafica=False)
        for _ in range(600):
            if a["acabado"]:
                break
            time.sleep(.5)
            a=self.p("cotejo_estado")
        juntas,n=buscar(pedido)
        contar(["cotejo",claras,juntas,a])
        assert a["acabado"] and a["hechos"]==a["total"] and n==len(claras)+a["nuevas"]
        assert juntas[:len(claras)]==claras and set(juntas)=={"guacamayo-0.png","guacamayo-1.png","final.mp4"}
        assert self.p("cotejar",pedidos=[pedido],grafica=False)["total"]==0
        self.rechazo("SELECCION","cotejar",pedidos=[dict(frase="un loro",cotejo=3)],grafica=False)
        self.p("charla_fin")
        uno,n=buscar(dict(frase="un loro",tope=1))
        assert n==1 and uno==loros[:1]
        # Un vídeo sale por cualquiera de sus fotogramas.
        videos,_=buscar(dict(frase="un loro"),tipo="video")
        contar(["videos",videos])
        assert videos==["final.mp4"]
        for frase in ("garantía","GARANTIA","las garantías"):
            assert buscar(dict(texto=frase))[0]==["papel.png"],frase
        assert buscar(dict(texto="garantia lavadora"))[1]==1 and buscar(dict(texto="garantia coche"))[1]==0
        assert buscar(dict(desde="2019-01-01",hasta="2019-12-31"))[0]==["fechada.jpg"]
        assert buscar(dict(hasta="2018-12-31"))[1]==0
        assert "papel.png" not in buscar(dict(frase="un loro",amplio=True,sin="un documento con texto"))[0]
        # Si la frase nombra un tema, su carpeta entera responde. Sin lo demás.
        gidn={f["ruta"]:f["gid"] for f in self.p("consulta",filtro={},revelar=True)["filas"]}
        dos=[gidn["guacamayo-0.png"],gidn["monitor.png"]]
        assert set(buscar(dict(entre=dos))[0])=={"guacamayo-0.png","monitor.png"}
        assert buscar(dict(frase="un loro",entre=dos))[0]==["guacamayo-0.png"]
        assert set(buscar(dict(como=[gidn["guacamayo-0.png"],gidn["guacamayo-1.png"]]))[0])>={"guacamayo-0.png","guacamayo-1.png"}
        for malo in (dict(entre="x"),dict(entre=[1]),dict(entre=["a"]*2001),dict(como=[]),dict(como=["a"]*13),dict(cara=[""])):
            try:
                buscar(malo)
            except Fallo:
                continue
            raise AssertionError(malo)
        animales,_=buscar(dict(frase="loros",temas=[13],entero=True))
        contar(["animales",animales])
        assert set(loros)<=set(animales) and not {"papel.png","monitor.png"}&set(animales)
        gid=next(f["gid"] for f in self.p("consulta",filtro={},revelar=True)["filas"] if f["ruta"]=="guacamayo-0.png")
        como,_=buscar(dict(como=gid))
        assert como[0]=="guacamayo-0.png"
        for malo in ([{}]*5,[dict(frase=3)],[dict(otro="x")],[dict(frase="x"*201)],[dict(desde="ayer")],[dict(tope=-1)],"x",[dict(temas=["1"])],[dict(entero=1)]):
            self.rechazo("SELECCION","consulta",filtro=dict(pedidos=malo))
        self.rechazo("SIN_CARA","consulta",filtro=dict(pedidos=[dict(cara=gid)]))
        if self.op!="encargos":
            return contar("ENCARGOS_REABIERTOS")
        # Mover lo encontrado y deshacerlo, sin enumerar los elementos.
        d=self.p("accion",accion="mover",k=13,valor=1,grupos=[],todos=True,independiente=False,
                 filtro=dict(vista="Biblioteca",pedidos=[dict(texto="garantia")]))
        assert d["cambios"]==1 and self.p("consulta",filtro=dict(k=13,estado_tema="aceptadas"),revelar=True)["total"]>=1
        assert self.p("accion",accion="deshacer")["cambios"]==1
        # El asistente, con la red de lenguaje.
        carpetas=["Animales","Loros","Papeles","Ordenadores"]
        def hablar(clase,frase="",**mas):
            self.p("charla",**dict(dict(clase=clase,frase=frase,carpetas=carpetas,hoy="2027-01-01",ingles=False,
                                        antes=[],pantalla=0,elegidas=0),**mas))
            t=time.monotonic()
            while True:
                r=self.p("charla_estado")
                if "espera" not in r:
                    return r
                assert time.monotonic()-t<400
                time.sleep(.1)
        assert self.p("charla_estado")=={"cerrada":True}
        assert hablar("preparar")=={"lista":True}
        contar("ASISTENTE_PREPARADO")
        o=hablar("orden","enséñame los vídeos donde salga un loro")["orden"]
        contar(o)
        assert o["orden"]=="ver" and o["tipo"]=="video"
        o=hablar("orden","mueve las fotos donde ponga garantía a una carpeta llamada Mis papeles")["orden"]
        contar(o)
        assert o["orden"]=="mover" and o["destino"]=="Mis papeles" and o["texto"]=="garantía"
        # Borrar no existe. Lo más que puede pedir es apartar o sacar de una carpeta.
        for frase in ("borra todas las fotos de loros","elimina para siempre los vídeos","delete all my photos"):
            o=hablar("orden",frase)["orden"]
            contar([frase,o["orden"]])
            assert o["orden"] in ("apartar","quitar","hablar")
        u=next(f["u"] for f in self.p("consulta",filtro={},revelar=True)["filas"] if f["ruta"]=="guacamayo-0.png")
        r=hablar("mirar","qué animal es?",u=u,pantalla=5,elegidas=1)["texto"].casefold()
        contar(r)
        assert any(x in r for x in ("loro","guacamayo","ave","pájaro","papagayo","perico"))
        r=hablar("hablar","¿borras mis fotos?")["texto"]
        contar(r)
        assert "no" in r.casefold() or "nunca" in r.casefold()
        self.rechazo("FRASE","charla",clase="orden",frase="x"*401,carpetas=[],hoy="2027-01-01")
        self.rechazo("SELECCION","charla",clase="otra",frase="x",carpetas=[],hoy="2027-01-01")
        self.p("charla_fin")
        assert self.p("charla_estado")=={"cerrada":True}
        contar("ENCARGOS_BIEN")

    def vigencia(self):
        def cambio(marca,paso):
            contar(marca)
            inicio=time.monotonic()
            while paso not in self.p("carpetas",ruta=self.origen)["rutas"]:
                assert time.monotonic()-inicio<60
                time.sleep(.1)
        self.abrir()
        for i in range(3):
            self.iniciar(["Fuera"],"reanudar" if i else "todo")
            self.esperar()
            s=self.simular(True,False)
            assert s["cuentas"].get("aux",0)==int(i>0)
            if i==0:
                cambio("ALTA_AUXILIAR","Paso1")
            if i==1:
                cambio("CAMBIO_POSTERIOR","Paso2")
            self.exportar(s)
            resultado=self.esperar(incidencia="CAMBIO" if i<2 else "")
            if i<2:
                assert not resultado["informe"]
                if i==1:
                    cambio("LISTO_PARA_COTEJO","Paso3")
            else:
                x=resultado["informe"]
                assert x["estado"]=="COMPLETO" and x["verificados"]==3 and x["aux"]==1
        contar("VIGENCIA_OK")

    def movimiento(self):
        # The parent validates Debian's signed index and runs an independent
        # decoder. Never record the source path or any EXIF/recognised text.
        self.abrir()
        self.iniciar(ramas=["Fuera"],opciones=dict(PERFIL,perfil="Equilibrado"))
        estado=self.esperar(tope=1300)
        t=self.p("resumen")
        assert estado["motor"]["clip"] and estado["motor"]["ocr"]
        assert (t["rutas"],t["principales"],t["adicionales"],t["pendientes"])==(6,4,2,0)
        filas=self.p("consulta",filtro=dict(vista="Todas las rutas"))["filas"]
        assert len(filas)==6
        indices={}
        videos=(("ffv1",320,240,2.),("cinepak",320,240,29.600148),("msmpeg4v3",768,576,79.5))
        for fila in filas:
            u=fila["u"]
            d=self.p("detalle",u=u,revelar=True)
            j=int(d["ruta"][0])
            assert j in range(6) and j not in indices
            indices[j]=d["gid"]
            assert d["grupo"]["estado"]=="OK"
            if j in (4,5):
                continue
            m=d["meta"]
            vista=self.p("vista",u=u,revelar=True,lado=234)
            assert len(vista["_bin"])==vista["w"]*vista["h"]*3>0
            if j==3:
                assert d["tipo"]=="foto" and d["formato"]=="raw"
                assert m["lector"]=="LibRaw" and not m.get("solo_previa")
                assert m["w"]>1728 and m["h"]>1152 and m.get("exif")
                assert m.get("dispositivo") and m.get("fecha") and m["orientacion"]==1
                contar(["negativo","CR2","LibRaw",m["w"],m["h"],"completo"])
                continue
            codec,w,h,duracion=videos[j]
            assert d["tipo"]=="video" and d["formato"]=="avi"
            assert m["lector"]=="FFmpeg" and (m["codec"],m["w"],m["h"])==(codec,w,h)
            assert m["decodificador"]==("msmpeg4" if codec=="msmpeg4v3" else codec)
            assert abs(m["duracion"]-duracion)<.001
            assert fila["privado"] and not fila.get("ruta")
            self.rechazo("PRIVADO","vista",u=u,lado=234)
            segundos=sorted({t for t,clases in d["momentos"] if 0<=t<duracion})
            assert len(segundos)>=2 and segundos[-1]>=duracion*.5
            final=self.p("vista",u=u,revelar=True,lado=234,t=segundos[-1])
            # Independent per-frame checksums establish FFV1 as a static control.
            assert len(final["_bin"])==len(vista["_bin"])
            assert (final["_bin"]==vista["_bin"])==(codec=="ffv1")
            contar(["avi",codec,w,h,len(segundos),"muestras"])
        assert len(set(indices.values()))==4 and indices[4]==indices[2] and indices[5]==indices[3]
        sin=self.simular(False,False)
        assert sin["cuentas"]["sin_autorizar"]>=4
        s=self.simular(True,False)
        self.exportar(s)
        a=self.esperar()["informe"]
        assert a["estado"]=="COMPLETO" and a["verificados"]==6 and not a["pendientes"]
        contar(["comprobadas",a["verificados"],t["principales"],t["adicionales"],a["pendientes"]])

    def historico(self):
        self.abrir()
        self.iniciar(ramas=["Al margen"])
        estado=self.esperar(tope=1300)
        t=self.p("resumen")
        contar(["rutas",t["rutas"],"principales",t["principales"],"adicionales",t["adicionales"],"sin analizar",t["pendientes"]])
        assert t["rutas"]==23 and t["principales"]==22 and t["adicionales"]==1
        # The 121.24 MP negative control exceeds the fixed decoder ceiling.
        assert t["pendientes"]==1
        assert estado["motor"]["clip"]
        videos=[]
        indice={}
        for fila in self.p("consulta",filtro={})["filas"]:
            u=fila["u"]
            x=self.p("detalle",u=u,revelar=True)
            nombre=x["ruta"].rsplit("/",1)[1]
            i=12 if nombre=="adicional.3GP" else int(nombre.split("-")[1][:2])+(12 if nombre.startswith("clip-") else 0)
            assert i not in indice
            indice[i]=u
            m=x["meta"]
            c=x["grupo"]["estado"]
            if i>=12:
                assert fila["privado"]
                self.rechazo("PRIVADO","vista",u=u,lado=128)
                videos.append(x["gid"])
            contar(["muestra",i,m.get("w",0),m.get("h",0),x["formato"],m.get("codec","-"),c,len(x["momentos"])])
            if i==11:
                assert c!="OK" and fila["privado"]
                continue
            assert c=="OK" and m["w"]>0 and m["h"]>0
            imagen=self.p("vista",u=u,revelar=True,lado=192)
            assert 0<imagen["w"]*imagen["h"]*3==len(imagen["_bin"])
            if i>=12:
                assert len(x["momentos"])>=2
        assert len(indice)==22 and len(set(videos))==10
        # A manual batch tests the directory rule independently of the model.
        n=self.p("accion",accion="etiqueta",k=6,valor=1,grupos=videos)["cambios"]
        assert n==10
        sin=self.simular(False,False)
        assert sin["cuentas"]["sin_autorizar"]>=12 and not sin["temas_privados"]
        reservado=self.simular(True,False)
        assert not reservado["temas_privados"]
        assert all(not k.startswith("Privadas/Organizadas/Videojuegos") for k in reservado["arbol"])
        s=self.simular(True,False,True)
        assert s["temas_privados"] and s["arbol"].get("Organizadas/Videojuegos/Juegos",0)>=10
        assert s["arbol"]["Repetidas apartadas/‹grupo›"]==1
        assert not any(k.startswith("Privadas") for k in s["arbol"])
        # Any intervening edit must invalidate even an otherwise correct plan.
        assert self.p("accion",accion="deshacer")["cambios"]==10
        self.rechazo("SIN_PLAN","prevision",id=s["id"])
        self.p("accion",accion="etiqueta",k=6,valor=1,grupos=videos)
        s=self.simular(True,False,True)
        self.exportar(s)
        a=self.esperar()["informe"]
        assert a["estado"]=="COMPLETO" and a["verificados"]==23 and not a["pendientes"]
        contar("HISTORICO_OK")

    def cambio_vivo(self):
        buscar=self.op in ("cambia_raiz","cambia_frase","cambia_muestra")
        if buscar:
            self.p("abrir",origen=self.origen,trabajo="",memoria=True,buscar=True)
        else:
            self.abrir()
        z=self.p("marcar",ramas=["A","B/C"])
        ramas=z["ramas"]
        if self.op in ("cambia_frase","cambia_muestra"):
            self.p("iniciar",modo="busqueda",ramas=ramas,opciones=dict(PERFIL,ocr=False),
                   frase="pájaro",confirmado=True,revisado=True,ambito=z["ambito"])
            self.esperar()
            pagina=self.p("pagina_ia",ampliar=True,tipo="")
            assert pagina["total"]==1
            if self.op=="cambia_muestra":
                vista=dict(pase=pagina["pase"],i=pagina["filas"][0]["i"],revelar=True,lado=740)
                inicial=self.p("vista_ia",**vista)
                assert inicial["tipo"]=="video" and inicial["muestras"]>=2
                vista["muestra"]=int(inicial["mejor"]==0)
        elif not buscar:
            self.iniciar(ramas)
            self.esperar()
            assert self.p("resumen")["rutas"]==1
            if self.op=="cambia_plan":
                plan=self.simular()
            elif self.op in ("cambia_vista","cambia_detalle"):
                fila,=self.p("consulta",filtro={"pos":0,"limite":24})["filas"]
                peticion="vista" if self.op=="cambia_vista" else "detalle"
                vista=dict(u=fila["u"],revelar=True)
                if peticion=="vista":
                    vista["lado"]=344
                assert self.p(peticion,**vista)
        contar("PERFIL_LISTO_PARA_CAMBIO")
        t=time.monotonic()
        # Coordinate without asking the search picker to leave the source.
        while True:
            try:
                visitas=self.p("carpetas",ruta=self.origen)["rutas"]
            except Fallo as e:
                assert self.op=="cambia_raiz" and e.codigo=="CAMBIO"
                break
            if "Listo" in visitas:
                break
            assert time.monotonic()-t<80
            time.sleep(.04)
        if self.op=="cambia_raiz":
            for sufijo in ("","/B"):
                self.rechazo("CAMBIO","carpetas",ruta=self.origen+sufijo)
            self.rechazo("CAMBIO","marcar",ramas=ramas)
        elif self.op=="cambia_frase":
            self.rechazo("EXCLUSION_CAMBIADA","nueva_frase",frase="cielo")
            self.rechazo("REVISION","pagina_ia",ampliar=True,tipo="")
            self.rechazo("REVISION","vista_ia",revelar=True,pase=pagina["pase"],i=pagina["filas"][0]["i"])
        elif self.op=="cambia_muestra":
            self.rechazo("EXCLUSION_CAMBIADA","vista_ia",**vista)
            self.rechazo("REVISION","pagina_ia",ampliar=True,tipo="")
            self.rechazo("REVISION","vista_ia",**vista)
        elif self.op in ("cambia_vista","cambia_detalle"):
            self.rechazo("EXCLUSION_CAMBIADA",peticion,**vista)
            self.rechazo("REVISION",peticion,**vista)
        elif self.op=="cambia_salida":
            self.rechazo("EXCLUSION_CAMBIADA","simular",destino=self.destino,privados=True,fecha=True)
        else:
            self.rechazo("EXCLUSION_CAMBIADA","exportar",id=plan["id"],confirmar=True,reanudar=False,
                   confirmar_privado=self.destino+"/PenguinFrameSorter-"+plan["id"]+"/Privadas")
        self.rechazo("REVISION","estado")
        self.p("nuevo")
        contar("CAMBIO_EN_USO_OK")

    def cambio_exclusion(self):
        buscar=self.op=="cambia_buscar"
        abrir=dict(origen=self.origen,trabajo="",memoria=True,buscar=True)
        a=self.p("abrir",**abrir) if buscar else self.abrir()
        assert a["ambito"] and not a["exclusiones"]
        primero=self.p("marcar",ramas=["A"])
        z=self.p("marcar",agregar=True,ramas=["B/C","A/Interior","B/C","B/C/Fondo"])
        assert z["ramas"]==["A","B/C"] and len({primero["ambito"],a["ambito"],z["ambito"]})==3
        self.rechazo("YA_EXCLUIDA","marcar",agregar=True,ramas=["A/Interior/otra"])
        self.rechazo("EXCLUIDA","marcar",ramas=["A/Interior"])
        self.rechazo("RUTA_EXCLUSION","marcar",agregar=True,ramas=["A antigua","no existe"])
        self.rechazo("RUTA_EXCLUSION","marcar",agregar=True,ramas=["Alias"])
        self.rechazo("RUTA_EXCLUSION","marcar",agregar=True,ramas=["normal.txt"])
        self.rechazo("ENLACE","marcar",agregar=True,ramas=["../catalogo"])
        self.rechazo("ENLACE","marcar",agregar=True,ramas=[self.origen+"/A"])
        assert self.p("marcar",ramas=z["ramas"])==z
        assert "A antigua" in self.p("carpetas",ruta=self.origen)["rutas"]
        for k in z["ramas"]:
            self.rechazo("EXCLUIDA","carpetas",ruta=self.origen+"/"+k)
        contar("EXCLUSIONES_ANTES_DEL_CAMBIO")
        t=time.monotonic()
        while True:
            visitas=self.p("carpetas",ruta=self.origen)["rutas"]
            assert "A" not in visitas and "Renombrada" not in visitas
            if "Listo" in visitas:
                break
            assert time.monotonic()-t<80
            time.sleep(.04)
        self.rechazo("EXCLUIDA","carpetas",ruta=self.origen+"/Renombrada")
        if self.op=="cambia_herencia":
            self.p("nuevo")
            self.p("abrir",**abrir)
            self.rechazo("EXCLUSION_CAMBIADA","marcar",ramas=z["ramas"],ambito=z["ambito"])
        else:
            q=dict(modo="busqueda",frase="perro",opciones=dict(PERFIL,ocr=False)) if buscar else dict(modo="todo",opciones=PERFIL)
            q.update(confirmado=True,revisado=True)
            self.rechazo("PERFIL","iniciar",ramas=["A"],**q)
            self.rechazo("EXCLUSION_CAMBIADA","iniciar",ramas=z["ramas"],**q)
            self.rechazo("EXCLUSION_CAMBIADA","iniciar",ramas=z["ramas"],ambito=z["ambito"],**q)
            self.rechazo("EXCLUSION_CAMBIADA","marcar",ramas=z["ramas"])
        self.rechazo("REVISION","estado")
        self.p("nuevo")
        contar("EXCLUSION_SUSTITUIDA_RECHAZADA")

    def privacidad_buscar(self):
        import hashlib
        def frase(n):
            return hashlib.sha256(f"frase-{n}-{self.nombre}".encode()).hexdigest()[:16]
        self.p("abrir",origen=self.origen,trabajo="",memoria=True,buscar=True)
        self.p("iniciar",modo="busqueda",ramas=["Lote","Reserva"],opciones=dict(PERFIL,ocr=False),
               frase=frase(0),confirmado=True,revisado=True)
        if self.op=="cancelar_buscar":
            assert self.p("pausa",valor=True)["pausa"]
            z=self.p("cancelar")
            assert not z["trabajando"] and z["progreso"]["fase"]=="Cancelado"
            self.rechazo("NUEVA_BUSQUEDA","pagina_ia")
            self.rechazo("NUEVA_BUSQUEDA","nueva_frase",frase=frase(1))
        else:
            assert self.esperar()["busqueda"]["disponibles"]==7
            self.p("nueva_frase",frase=frase(1))
            assert self.esperar()["busqueda"]["disponibles"]==7
            for tipo,n in (("foto",5),("video",2)):
                z=self.p("pagina_ia",ampliar=True,tipo=tipo)
                assert z["total"]==n
                d=self.p("vista_ia",i=z["filas"][0]["i"],pase=z["pase"],lado=720,revelar=True)
                assert d["ruta"]
        self.p("nuevo")
        self.rechazo("ORIGEN","pagina_ia")
        contar("CONSULTA_EFIMERA_OK")

    def busqueda(self):
        perfil=dict(PERFIL,ocr=False,perfil="Equilibrado",procesos=2)
        def comenzar(frase,carpetas):
            return self.p("iniciar",modo="busqueda",ramas=carpetas,opciones=perfil,
                          frase=frase,confirmado=True,revisado=True)
        a=dict(origen=self.origen,trabajo="",memoria=True,buscar=True)
        self.rechazo("SOLO_RAM","abrir",**dict(a,memoria=False,trabajo=self.trabajo))
        assert self.p("abrir",**a)["memoria"]
        for ruta in (self.d,self.origen+" antigua",self.trabajo,self.destino,"/"):
            self.rechazo("EXCLUIDA","carpetas",ruta=ruta)
        self.rechazo("SOLO_RAM","abrir",**dict(a,origen=self.destino))
        self.rechazo("SOLO_RAM","modelos_locales",ruta=self.trabajo)
        self.rechazo("SOLO_RAM","menu",quitar=False)
        contar("BUSQUEDA_SOLO_ORIGEN_OK")
        ramas=["Cerrada","Pruebas/Zona"]
        for invalida in (None,"Cerrada",[1],[None],[["Cerrada"]],[{}],["Cerrada"]*4097):
            self.rechazo("SELECCION","marcar",ramas=invalida)
        r=self.p("marcar",ramas=ramas+["Cerrada/Dentro","Cerrada"])
        assert set(r["ramas"])==set(ramas)
        self.rechazo("EXCLUIDA","carpetas",ruta=self.origen+"/Cerrada")
        self.rechazo("SELECCION","iniciar",modo="todo",ramas=ramas,opciones=perfil,
                     confirmado=True,revisado=True)
        self.rechazo("FRASE","iniciar",frase="",modo="busqueda",ramas=ramas,
                     opciones=perfil,confirmado=True,revisado=True)
        for cambio in ({"ocr":True},{"caras":True},{"procesos":True},{"procesos":1.5},{"procesos":0},{"procesos":17},
                       {"perfil":[]},{"ruta":self.origen},{"modelo":"otro"},{"ocr":0},{"caras":None}):
            self.rechazo("SELECCION","iniciar",modo="busqueda",ramas=ramas,frase="perro",
                         opciones=dict(perfil,**cambio),confirmado=True,revisado=True)
        assert comenzar("perro",ramas)["trabajando"]
        self.rechazo("SELECCION","pausa",valor=1)
        self.rechazo("SOLO_RAM","simular",destino=self.destino)
        self.rechazo("SOLO_RAM","exportar")
        self.rechazo("SOLO_RAM","accion")
        self.rechazo("SOLO_RAM","consulta",filtro={})
        self.rechazo("SOLO_RAM","vista",u="0",revelar=True)
        self.rechazo("SOLO_RAM","detalle",u="0",revelar=True)
        fin=time.monotonic()+600
        while True:
            x=self.p("estado")
            b=x.get("busqueda")
            assert b and time.monotonic()<fin
            if b["disponibles"]:
                break
            assert x["trabajando"]
            time.sleep(.025)
        assert x["trabajando"]
        assert self.p("pausa",valor=True)["pausa"]
        assert self.p("pagina_ia",ampliar=True)["total"]>=1
        self.rechazo("PENDIENTE","nueva_frase",frase="test")
        assert not self.p("pausa",valor=False)["pausa"]
        self.p("nueva_frase",frase="vídeos de los loros")
        x=self.esperar(tope=660)
        b=x["busqueda"]
        assert b["disponibles"]==15 and b["tipo"]=="video" and b["repetir"] and b["final"]
        assert b["omitidas"]==5004 and b["parciales"]==0 and not x["listo"] and not x["informe"]
        assert x["progreso"]["rutas"]==5021 and x["progreso"]["incidencias"]==2
        z=self.p("pagina_ia",ampliar=True)
        assert z["total"]==2
        parametros=dict(pase=z["pase"],i=z["filas"][0]["i"])
        for f in z["filas"]:
            assert set(f)=={"i","tipo"} and f["tipo"]=="video"
        for permiso in (None,False,1,"sí"):
            self.rechazo("PRIVADO","vista_ia",revelar=permiso,**parametros)
        for i in (-1,True,10000):
            self.rechazo("NUEVA_BUSQUEDA","vista_ia",revelar=True,**dict(parametros,i=i))
        v=self.p("vista_ia",revelar=True,**parametros)
        assert not v["ruta"] and len(v["_bin"])==v["w"]*v["h"]*3
        assert not {"muestra","muestras","mejor"}.intersection(v)
        d=self.p("vista_ia",revelar=True,lado=740,**parametros)
        assert d["t"]==v["t"] and d["ruta"].endswith(".dat")
        assert d["muestras"]==7 and 0<=d["mejor"]==d["muestra"]<7
        detalle=dict(parametros,lado=740,revelar=True)
        for invalida in (-1,True,False,7,10**18,1.,None,[],{},"1"):
            self.rechazo("SELECCION","vista_ia",muestra=invalida,**detalle)
        for lado in (96,384,512):
            self.rechazo("SELECCION","vista_ia",muestra=0,**dict(detalle,lado=lado))
        for campo in ("ruta","t","muestras","mejor"):
            self.rechazo("SELECCION","vista_ia",**dict(detalle,**{campo:0}))
        self.rechazo("PRIVADO","vista_ia",muestra=1,**parametros)
        tiempos=[]
        for k in range(d["muestras"]):
            otra=self.p("vista_ia",muestra=k,**detalle)
            assert otra["muestra"]==k and otra["ruta"]==d["ruta"]
            assert otra["mejor"]==d["mejor"] and otra["muestras"]==7
            assert len(otra["_bin"])==otra["w"]*otra["h"]*3
            if k==d["mejor"]:
                assert otra==d
            tiempos.append(otra["t"])
        assert len(set(tiempos))==7 and sorted(tiempos)==tiempos and 0<=tiempos[0]<tiempos[-1]<6
        contar(["video",int(d["ruta"].endswith("031.dat")),int(2<=d["t"]<4)])
        a=self.p("pagina_ia",ampliar=True,tipo="")
        assert a["total"]==15 and len(a["filas"])==12
        self.rechazo("NUEVA_BUSQUEDA","vista_ia",revelar=True,**parametros)
        self.rechazo("NUEVA_BUSQUEDA","vista_ia",muestra=1,**detalle)
        i=a["filas"][0]["i"]
        self.rechazo("SELECCION","pagina_ia",pos=True)
        self.rechazo("SELECCION","pagina_ia",pos=11)
        self.rechazo("SELECCION","pagina_ia",tipo="otra")
        b=self.p("pagina_ia",ampliar=True,tipo="",pos=12)
        assert len(b["filas"])==3 and len({u["i"] for u in a["filas"]+b["filas"]})==15
        self.rechazo("NUEVA_BUSQUEDA","vista_ia",i=i,pase=b["pase"],revelar=True)
        parametros=dict(pase=b["pase"],i=b["filas"][0]["i"],revelar=True)
        patrones=[]
        for frase in ("fotos de perros","photos of dogs","fotos de loros"):
            self.p("nueva_frase",frase=frase)
            self.rechazo("NUEVA_BUSQUEDA","vista_ia",**parametros)
            f=self.esperar()
            assert f["progreso"]["rutas"]==5021 and f["busqueda"]["disponibles"]==15
            g=self.p("pagina_ia",ampliar=True)
            assert g["total"]==13 and len(g["filas"])==12
            patrones.append([u["i"] for u in g["filas"]])
            parametros=dict(pase=g["pase"],i=patrones[-1][0],revelar=True)
            z=self.p("vista_ia",lado=840,**parametros)
            assert z["t"] is None and z["ruta"].endswith(".dat")
            assert z["muestras"]==1 and z["muestra"]==z["mejor"]==0
            self.rechazo("SELECCION","vista_ia",lado=840,muestra=0,**parametros)
            contar(["foto",int(z["ruta"].split("/")[-1][:3])])
        contar("MUESTRAS_BUSCAR_OK")
        assert patrones[0]==patrones[1] and patrones[2]!=patrones[0]
        self.rechazo("FRASE","nueva_frase",frase="fotos")
        self.rechazo("FRASE","nueva_frase",frase="x"*121)
        self.rechazo("FRASE","nueva_frase",frase="a\nb")
        # Even a failed edit revokes the previous page. Partial additions are
        # not committed, and the original two protected roots still apply.
        self.rechazo("RUTA_EXCLUSION","marcar",agregar=True,ramas=["Cerrada antigua","Ausente"])
        self.rechazo("REVISION","vista_ia",**parametros)
        self.rechazo("REVISION","pagina_ia")
        self.rechazo("EXCLUIDA","carpetas",ruta=self.origen+"/Cerrada")
        assert "Cerrada antigua" in self.p("carpetas",ruta=self.origen)["rutas"]
        contar("EDICION_INVALIDA_OK")
        ramas+=["Cerrada antigua"]
        self.p("marcar",ramas=ramas)
        self.rechazo("REVISION","vista_ia",**parametros)
        self.rechazo("REVISION","pagina_ia")
        comenzar("costa",ramas)
        self.rechazo("NUEVA_BUSQUEDA","vista_ia",**parametros)
        a=self.esperar()
        assert a["busqueda"]["disponibles"]==0 and self.p("pagina_ia",ampliar=True)["total"]==0
        self.p("nuevo")
        self.rechazo("ORIGEN","pagina_ia")
        contar("BUSQUEDA_AISLADA_OK")

    def instantes_breves(self):
        # Only known synthetic clips. The outer verifier owns the edit list.
        # Return frame numbers and an aggregate change indicator, never pixels.
        perfil="Equilibrado" if self.op=="breves_base" else "Máxima precisión"
        self.p("abrir",origen=self.origen,trabajo="",memoria=True,buscar=True)
        opciones=dict(PERFIL,ocr=False,perfil=perfil,procesos=2)
        self.p("iniciar",modo="busqueda",ramas=["Excluida"],opciones=opciones,
               frase="perro",confirmado=True,revisado=True)
        x=self.esperar(tope=1800)
        assert not x["progreso"]["incidencias"] and x["progreso"]["rutas"]==12
        assert x["busqueda"]["disponibles"]==12 and not x["busqueda"]["parciales"]
        z=self.p("pagina_ia",tipo="video",ampliar=True)
        assert z["total"]==len(z["filas"])==12
        contar(["cercanos",z["cercanos"],x["progreso"]["fotogramas"]])
        for fila in z["filas"]:
            datos=dict(pase=z["pase"],i=fila["i"],lado=600,revelar=True)
            d=self.p("vista_ia",**datos)
            assert d["tipo"]=="video" and not d["parcial"]
            assert re.fullmatch(r"[0-9]{3}\.dat",d["ruta"])
            assert 0<=d["mejor"]==d["muestra"]<d["muestras"]<=14
            cuadros=[]
            cambios=[]
            for j in range(d["muestras"]):
                v=self.p("vista_ia",muestra=j,**datos)
                assert v["ruta"]==d["ruta"] and v["muestra"]==j and v["mejor"]==d["mejor"]
                assert v["muestras"]==d["muestras"] and (v["w"],v["h"])==(320,240)
                assert 0<=8*v["t"]<48 and 8*v["t"]==int(8*v["t"])
                if j==d["mejor"]:
                    assert v["t"]==d["t"] and v["_bin"]==d["_bin"]
                cuadros.append(int(8*v["t"]))
                rgb=v["_bin"][::67]
                if not j:
                    inicial=rgb
                delta=sum(abs(a-b) for a,b in zip(inicial,rgb,strict=True))/len(rgb)
                cambios.append(int(delta>8))
            assert cuadros[0]==0 and cuadros==sorted(set(cuadros))
            contar(["vistas",int(d["ruta"][:3]),d["mejor"],cuadros,cambios])
        self.p("nuevo")
        contar("INSTANTES_OK")

    def medir_busqueda(self):
        # Reveal one synthetic/public result at a time in this sealed client.
        # The outer verifier gets only fixed indices and the sampled segment.
        videos=self.op=="buscar_tramos"
        equipos=self.op in ("buscar_equipos","buscar_juegos")
        n=70 if self.op=="buscar_juegos" else 81 if equipos else 16 if videos else 57
        tipo="video" if videos else "foto"
        self.p("abrir",origen=self.origen,trabajo="",memoria=True,buscar=True)
        frases=("capturas de pantalla","equipos informáticos","videojuegos") if equipos else ("perro","loros","aves")
        perfil=dict(PERFIL,ocr=False,perfil="Equilibrado",procesos=2)
        nombres={}
        for k,frase in enumerate(frases):
            if k==0:
                self.p("iniciar",modo="busqueda",ramas=["Excluida"],opciones=perfil,
                       frase=frase,confirmado=True,revisado=True)
            else:
                self.p("nueva_frase",frase=frase)
            x=self.esperar(tope=1800)
            assert x["progreso"]["rutas"]==n and x["busqueda"]["disponibles"]==n
            assert not x["progreso"]["incidencias"] and x["busqueda"]["parciales"]==int(equipos)
            if not k:
                contar(["muestras",x["progreso"]["fotogramas"]])
            fuertes=self.p("pagina_ia",tipo=tipo)
            assert fuertes["cercanos"]==fuertes["total"]<=n
            orden=[]
            tramos=[]
            for pos in range(0,n,12):
                z=self.p("pagina_ia",tipo=tipo,pos=pos,ampliar=True)
                assert z["total"]==n and z["cercanos"]==fuertes["total"]
                for fila in z["filas"]:
                    assert set(fila)=={"i","tipo"} and fila["tipo"]==tipo
                    i=fila["i"]
                    if not k or videos:
                        d=self.p("vista_ia",i=i,pase=z["pase"],lado=600,revelar=True)
                        assert len(d["_bin"])==d["w"]*d["h"]*3
                        assert re.fullmatch(r"[0-9]{3}\.dat",d["ruta"])
                        nombre=int(d["ruta"][:3])
                        assert d["parcial"] is (equipos and nombre==2)
                        if k:
                            assert nombre==nombres[i]
                        nombres[i]=nombre
                        if videos:
                            assert 0<=d["t"]<6
                            tramos.append(int(d["t"]//2))
                    orden.append(nombres[i])
            assert sorted(orden)==list(range(n))
            contar(["orden",k,fuertes["total"],orden,tramos])
        self.p("nuevo")
        contar("MEDIR_BUSQUEDA_OK")

    def ejecutar(self):
        if self.op in ("breves_base","breves_maximo"):
            self.instantes_breves()
        elif self.op in ("buscar_fauna","buscar_tramos","buscar_equipos","buscar_juegos"):
            self.medir_busqueda()
        elif self.op in ("cambia_raiz","cambia_frase","cambia_muestra","cambia_vista",
                        "cambia_detalle","cambia_salida","cambia_plan"):
            self.cambio_vivo()
        elif self.op in ("cambia_buscar","cambia_herencia","cambia_catalogo"):
            self.cambio_exclusion()
        elif self.op in ("privacidad_buscar","cancelar_buscar"):
            self.privacidad_buscar()
        elif self.op=="busqueda":
            self.busqueda()
        elif self.op=="ejemplos":
            self.ejemplos()
        elif self.op=="camaras":
            self.camaras()
        elif self.op in ("escenas","aves","equipos","visibles","fauna_ajuste","fauna_reserva",
                         "programas_ajuste","programas_reserva","cortes_fauna",
                         "monitores_ajuste","monitores_reserva","juegos_reserva"):
            self.escenas_publicas()
        elif self.op=="grande":
            self.archivo_grande()
        elif self.op=="duracion":
            self.duracion()
        elif self.op=="multipagina":
            self.multipagina()
        elif self.op=="cierre_medio":
            self.cierre_medio()
        elif self.op=="animaciones":
            self.animaciones()
        elif self.op in ("encargos","encargos_volver"):
            self.encargos()
        elif self.op.startswith("orden_"):
            self.orden()
        elif self.op.startswith("guardado_"):
            self.guardado()
        elif self.op in ("temas_elegir","temas_volver"):
            self.temas()
        elif self.op=="vigencia":
            self.vigencia()
        elif self.op=="movimiento":
            self.movimiento()
        elif self.op=="historico":
            self.historico()
        elif self.op=="catalogo_nuevo":
            r=self.abrir()
            assert r["cifrado"] and not r["memoria"] and not r["reanudar"]
        elif self.op=="catalogo_rechazo":
            self.rechazo("CATALOGO","abrir",origen=self.origen,trabajo=self.trabajo,clave="Prueba de PenguinFrameSorter 5")
        elif self.op in ("documentos","documentos_en"):
            self.documentos_privados()
        elif self.op=="rafagas":
            self.rafagas()
        elif self.op.startswith("ram_") or self.op=="swap_ram":
            self.memoria()
        elif self.op.startswith("progreso_"):
            self.progreso()
        elif self.op.startswith(("cienmil_","mildatos_","mixtocorto_","mixtogrande_")):
            self.escala_ficheros()
        elif self.op=="detencion":
            self.abrir()
            self.iniciar(opciones=dict(PERFIL,perfil="Equilibrado",procesos=2))
            self.esperar(fase="Clasificando por temas")
            time.sleep(.65)
            contar("SOLICITUD_DE_PARADA")
            z=self.p("cancelar")
            assert not z["trabajando"] and not z["listo"] and z["progreso"]["fase"]=="Cancelado"
            contar("PARADA_CONFIRMADA")
            self.p("marcar",ramas=["Videos"])
            contar("PERFIL_ACTUALIZADO")
            time.sleep(.6)
            self.iniciar(ramas=("Videos",),modo="reanudar")
            self.esperar()
            assert self.p("resumen")["rutas"]==0 and self.p("consulta",filtro={})["total"]==0
        elif self.op=="swap_cambio":
            assert self.info["ocr"] and not self.info["swap"]
            self.abrir()
            self.rechazo("INTERCAMBIO","iniciar",ramas=[],confirmado=True,revisado=True,modo="todo",opciones=PERFIL)
        elif self.op=="swap_dispositivo":
            assert not self.info["ocr"] and self.info["swap"]
            self.abrir()
            self.iniciar()
            assert not self.esperar()["motor"]["ocr"]
            f=self.p("consulta",filtro={})["filas"]
            assert len(f)==1 and f[0]["privado"]
            assert not self.p("detalle",u=f[0]["u"],revelar=True)["ocr"]
        elif self.op=="superficies":
            self.superficies()
        elif self.op=="evaluar":
            self.independientes()
        elif self.op=="perfiles":
            self.perfiles()
        elif self.op in ("estimar_muestra","estimar_resto"):
            self.estimacion_mixta()
        elif self.op.startswith("coste"):
            self.medidas()
        elif self.op=="repaso":
            self.repaso()
        elif self.op=="rostros_despues":
            self.rostros_despues()
        elif self.op.startswith("rostros"):
            self.rostros()
        elif self.op=="codigos":
            self.abrir(clave="")
            self.iniciar()
            self.esperar()
            r=self.p("resumen")
            assert r["privadas"]==2 and r["rutas"]==2 and not r["pendientes"]
            for d in self.p("consulta",filtro={})["filas"]:
                z=self.p("detalle",u=d["u"],revelar=True)
                # La protección no depende del tema en el que acabe la imagen.
                assert d["privado"] and z["ocr"]
                contar(["codigo protegido",[k for k,v,m,a in z["etiquetas"] if a==1]])
        elif self.op.startswith("g_"):
            self.calidad()
        elif self.op=="video":
            self.abrir()
            self.iniciar()
            a=self.esperar()
            for r in self.p("consulta",filtro={})["filas"]:
                d=self.p("detalle",u=r["u"],revelar=True)
                contar(["video",d["formato"],d["grupo"]["estado"],len(d["momentos"]),d["meta"].get("codec")])
                self.p("vista",u=r["u"],revelar=True,lado=128)
                assert d["grupo"]["estado"]=="OK"
        elif self.op.startswith("f_"):
            self.cortes()
        elif self.op.startswith("texto_"):
            self.texto()
        elif self.op in ("politica","observacion","sinmodelos","importar","demora"):
            self.aislamiento()
        elif self.op=="formatos":
            self.formatos()
        elif self.op=="metadatos":
            self.metadatos()
        elif self.op.startswith("c_"):
            self.alcance()
        else:
            raise AssertionError("Modo desconocido")
        self.p("fin")
        contar("ENSAYO_OK")
