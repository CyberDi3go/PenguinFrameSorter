"""Este módulo no se incluye en el paquete entregado."""
import os
import sys
def contar(r):
    os.write(3,(str(r)+"\n").encode())
def iniciar():
    if os.environ["PFSORTER_QA"].startswith("swap_"):
        import control,io
        cabecera="Filename Type Size Used Priority\n"
        def simular(linea,soporte="none",vigiladas=None):
            def datos(ruta,*args,**kw):
                if ruta=="/proc/swaps":
                    return io.StringIO(cabecera+linea)
                if ruta=="/sys/block/zram0/backing_dev":
                    if soporte is None:
                        raise PermissionError()
                    return io.StringIO(soporte+"\n")
                return open(ruta,*args,**kw)
            control.open=datos
            return control.intercambio(vigiladas)
        zram="/dev/zram0 partition 200 1 -2\n"
        assert not simular("") and not simular(zram)
        assert simular(zram,"/dev/x") and simular(zram,None)
        assert simular("/mnt/dev/zram0 partition 200 1 -2\n") and simular(zram+"/swap file 45 4 -3\n")
        assert simular("?\n") and simular("/dev/zram0 file 200 1 -2\n")
        vigiladas=set()
        assert simular(zram*2,vigiladas=vigiladas) and not vigiladas
        assert simular(zram+"/swap file 45 4 -3\n",vigiladas=vigiladas) and not vigiladas
        assert simular(zram.replace("zram0","zram0/../../otros"),vigiladas=vigiladas) and not vigiladas
        assert not simular(zram,vigiladas=vigiladas) and vigiladas=={"/sys/block/zram0/backing_dev"}
        if os.environ["PFSORTER_QA"].startswith("swap_cambio__"):
            simular("")
            llamada=control.Control.iniciar
            def cambiar(self,q):
                simular("/swap file 100 0 -2\n")
                return llamada(self,q)
            control.Control.iniciar=cambiar
        else:
            simular(zram,"/dev/x")
    if os.environ["PFSORTER_QA"].startswith("politica__"):
        import rutas
        anterior_na=rutas.directorio_na
        def simular_permiso(fd):
            if not os.statvfs("/").f_flag & os.ST_RDONLY:
                raise rutas.Fallo("PERMISO")
            return anterior_na(fd)
        rutas.directorio_na=simular_permiso
    if os.environ["PFSORTER_QA"].startswith("vulkan"):
        import gpu
        gpu.detectar=lambda:[["Ensayo",0,0,0]]
        if os.environ["PFSORTER_QA"].startswith("vulkan_error"):
            def error(*args):
                raise MemoryError()
            gpu.Vulkan.producto=error
        if os.environ["PFSORTER_QA"].startswith("vulkan_perdida"):
            anterior=gpu.Vulkan.inferir
            def mal(self,img):
                if getattr(self,"confirmado",0)>=2:
                    raise MemoryError()
                self.confirmado=getattr(self,"confirmado",0)+1
                return anterior(self,img)
            gpu.Vulkan.inferir=mal
    if os.environ["PFSORTER_QA"].startswith("video__"):
        import medios,privacidad,vision,decodificar
        def trazar(m,nombre):
            fn=getattr(m,nombre)
            def ejecutar(*args,**kw):
                contar("inicio "+nombre)
                r=fn(*args,**kw)
                contar("fin "+nombre)
                return r
            setattr(m,nombre,ejecutar)
        for mod,n in ((privacidad,"codigo_barras"),(medios,"revisar"),(vision.Clip,"imagen"),(decodificar,"video")):
            trazar(mod,n)
    if os.environ["PFSORTER_QA"].startswith("texto_erroneo_"):
        import medios
        medios.contextual=lambda *a:{8:[.98,1]}
    if os.environ["PFSORTER_QA"]!="medios":
        return False
    import base as a
    import medios
    contar("importaciones")
    d=os.open("nucleo/app/anclas.f32",os.O_RDONLY)
    a.comprobar(a.B.espacio()==0)
    modelos=os.open("modelos",a.RUTA|os.O_DIRECTORY)
    sock,pid=a.hijo(medios.servidor,modelos,False,conservar=[modelos])
    contar(a.recibir(sock))
    contar(a.pedir(sock,"cargar",caras=True))
    contar(a.pedir(sock,"fin"))
    a.terminar(sock,pid)
    os.close(d)
    return True

def gui(s):
    from base import pedir,comprobar
    import time
    import re
    import json
    from formatos import extension
    id=os.environ["PFSORTER_QA"]
    assert re.fullmatch(r"[a-z0-9_-]+",id)
    if "__" in id:
        from cliente_qa import Cliente
        Cliente(s).ejecutar()
        return
    d="/dev/shm/pfsorter-qa-"+id
    def req(op,**kw):
        return pedir(s,op,**kw)
    def esperar():
        inicio=time.monotonic()
        anterior=""
        while True:
            a=req("estado")
            b=a["progreso"]
            if b["fase"]!=anterior:
                contar("FASE "+b["fase"]+" "+str(b["total"]))
                anterior=b["fase"]
            if not a["trabajando"]:
                comprobar(not b["error_fase"],b["error_fase"])
                return a
            assert time.monotonic()-inicio<1800
            time.sleep(.035)
    estado=req("inicio")
    assert estado["modelos"]["clip.f16"]
    p=req("abrir",origen=d+"/origen",trabajo=d+"/catalogo",clave="Clave de prueba 19")
    contar("Catalogo listo")
    e=req("marcar",ramas=["Familia","Privado"])
    assert "Familia" not in req("carpetas",ruta=d+"/origen")["rutas"]
    opciones=dict(ocr=True,caras=True,perfil="Ahorro",procesos=1)
    req("iniciar",ramas=e["ramas"],confirmado=True,revisado=True,modo="todo",opciones=opciones)
    a=esperar()
    if id.startswith("escala"):
        t=req("resumen")
        contar(["escala",t["rutas"],t["principales"],t["adicionales"],a["progreso"]["segundos"],a["progreso"]["tam_catalogo"]])
        assert t["rutas"]==200000 and t["principales"]==8 and t["adicionales"]==199992
        ini=time.monotonic()
        v=req("consulta",filtro=dict(vista="Repetidas",pos=150000,limite=96))
        assert len(v["filas"])==96 and v["total"]==199992
        contar(["paginacion",round(time.monotonic()-ini,4)])
        ini=time.monotonic()
        v=req("consulta",filtro=dict(vista="Todas las rutas",buscar="fotos",pos=180000,limite=96))
        assert len(v["filas"])==96 and v["total"]==200000
        contar(["busqueda",round(time.monotonic()-ini,4)])
        req("fin")
        contar("ESCALA_OK")
        return
    t=req("resumen")
    contar({k:t[k] for k in ("rutas","principales","adicionales","totales","incidencias","privadas","pendientes")})
    assert (t["rutas"],t["principales"],t["adicionales"])==(7,4,3)
    vista=req("consulta",filtro={})
    assert vista["total"]==4
    assert req("consulta",filtro={"vista":"Repetidas"})["total"]==3
    for r in vista["filas"]:
        m=req("detalle",u=r["u"],revelar=True)
        contar([m["tipo"],m["formato"],m["grupo"]["estado"],m["ocr"],m["grupo"]["privado"]])
        img=req("vista",u=r["u"],revelar=True,lado=128)
        assert len(img["_bin"])==img["w"]*img["h"]*3
    req("simular",destino=d+"/copias",privados=True,fecha=True)
    b=esperar()
    sim=b["simulacion"]
    contar({k:v for k,v in sim["cuentas"].items() if k!="libres"})
    req("exportar",id=sim["id"],confirmar=True,confirmar_privado=d+"/copias/PenguinFrameSorter-"+sim["id"]+"/Privadas")
    final=esperar()
    contar({k:v for k,v in final["informe"].items()
            if k not in ("id","carpeta","manifiesto","segundos")})
    assert final["informe"]["medios"]==7 and final["informe"]["estado"]=="COMPLETO"
    informe=req("informe",revelar=True)
    assert informe["total"]==len(informe["filas"])==7
    cambios={}
    for z in informe["filas"]:
        m=req("atributos",revelar=True,u=z["u"])
        assert z["estado"]=="VERIFICADA" and m["integridad"]=="IDENTICA"
        assert all(m["origen"][k]==m["copia"][k] for k in ("atime","mtime","xattr"))
        for k in m["diferencias"]:
            cambios[k]=cambios.get(k,0)+1
    contar(["diferencias",cambios])
    req("fin")
    contar("INTEGRACION_OK")
