#!/usr/bin/python3
"""Regresiones sin medios reales. Run inside the isolated test environment only."""
from contextlib import contextmanager,closing
import os
from pathlib import Path
import socket
import sqlite3
import sys
import tempfile

base=Path(__file__).resolve().parents[1]
if (not __debug__ or os.getuid()==0 or Path.cwd()!=base or os.getpid()!=1
        or len(Path("/proc/net/dev").read_text().splitlines())!=3):
    raise SystemExit("Se requiere el laboratorio local aislado")
sys.path[:0]=["plataformas/flatpak","pfsorter"]
os.environ["PFSORTER_LIB"]=str(base/"build/barrera.so")
os.environ["PFSORTER_NATIVE"]=str(base/"build")
import recinto
from base import DIR,Fallo,cerrar,enviar,recibir,serializar
from inventario import Inventario
from planes import Planes
from rutas import acceso,recorrer


def rechazar(accion,esperado):
    try:
        accion()
    except Fallo as error:
        assert error.codigo==esperado,(error.codigo,esperado)
    else:
        raise AssertionError(esperado)


class Sonda(Inventario):
    def __init__(self,s):
        self.medios=s
        self.opciones=dict(ocr=False,caras=False,gpu=False)
        self.fases=[]
        self.listado=False

    def fase(self,nombre):
        self.fases.append(nombre)

    def guardar(self,*args):
        pass

    def invalidar(self):
        pass

    def confirmar(self):
        pass

    def listar(self):
        self.listado=True
        yield


def modelos():
    nombres=("clip.f16","bpe.gz","spa.traineddata","eng.traineddata","sface.onnx","yunet.onnx")
    completos=dict.fromkeys(nombres,True)
    recinto.verificar_modelos(completos)
    for k in nombres:
        for valor in (False,1,None):
            rechazar(lambda:recinto.verificar_modelos({**completos,k:valor}),"MODELO")
        rechazar(lambda:recinto.verificar_modelos({x:True for x in nombres if x!=k}),"MODELO")
    rechazar(lambda:recinto.verificar_modelos(dict(completos,otro=True)),"MODELO")
    print("BLOQUEO_MODELOS_OK · un inventario íntegro permitido y 25 inventarios inválidos rechazados.")


def vision():
    for k in ("clip","ocr","caras","correcto"):
        with contexto() as (a,b):
            s=Sonda(a)
            if k in ("ocr","caras"):
                s.opciones[k]=True
            enviar(b,dict(clip=k!="clip",ocr=False,caras=False))
            tarea=s.ejecutar_analisis(dict(exclusiones={},perfil_id="v"))
            if k!="correcto":
                rechazar(lambda:next(tarea),"MODELO")
            else:
                next(tarea)
                tarea.close()
            assert s.fases==["Comprobando motores locales"] and s.listado==(k=="correcto")
            assert recibir(b)==dict(op="cargar",caras=k=="caras",gpu=False)
    print("MOTORES_PREVIOS_OK · CLIP, OCR y caras fallan antes de enumerar. Control positivo válido.")


@contextmanager
def contexto():
    a,b=socket.socketpair()
    with a,b:
        yield a,b


def espacios(t):
    for modo,nombre in ((recinto.CATALOGO,"Catalogo PenguinFrameSorter"),
                        (recinto.COPIAS,"PenguinFrameSorter-"+"a"*24)):
        raiz=t/str(modo)
        raiz.mkdir(mode=0o700)
        with cerrar(os.open(raiz,DIR)) as fd:
            def comprobar():
                recinto.espacio_propio(modo,fd)
            comprobar()
            (raiz/nombre).mkdir(mode=0o700)
            comprobar()
            for caso in ("archivo","enlace","carpeta"):
                p=raiz/caso
                if caso=="archivo":
                    p.write_bytes(b"synthetic")
                elif caso=="enlace":
                    p.symlink_to(nombre)
                else:
                    p.mkdir(mode=0o700)
                rechazar(comprobar,"ESPACIO_PROPIO")
                if caso=="archivo":
                    assert p.read_bytes()==b"synthetic"
                if caso=="carpeta":
                    p.rmdir()
                else:
                    p.unlink()
            (raiz/nombre).chmod(0o750)
            rechazar(comprobar,"ESPACIO_PROPIO")
    print("ESPACIOS_PRIVADOS_OK · ambos destinos, reanudación, archivos ajenos, enlaces y permisos.")


def vinculos(t):
    d=t/"datos"
    d.mkdir()
    x=t/"externo"
    x.write_bytes(b"synthetic")
    (d/"a.jpg").hardlink_to(x)
    (d/"b.jpg").symlink_to(x)
    (d/"c.jpg").write_bytes(b"ok")
    with cerrar(os.open(d,DIR)) as fd:
        assert {k:e for k,_,e in recorrer(fd,set())}=={"a.jpg":"VINCULO","b.jpg":"ENLACE","c.jpg":""}
        rechazar(lambda:acceso(fd,"a.jpg"),"VINCULO")
        rechazar(lambda:acceso(fd,"b.jpg"),"ENLACE")
        with cerrar(acceso(fd,"c.jpg")) as f:
            assert os.read(f,3)==b"ok"
    print("VINCULOS_OK · dos alias denegados y un archivo normal leído.")


def censo():
    firma=[3,4,50,100,100,0o100600,1]
    normal=["a",firma,""]
    class Censo(Planes):
        excluidas={"oculta"}
        def fase(self,n,t):
            assert t==1
            self.avance={"hechos":0}
        def escalar(self,q):
            return self.sql(q).fetchone()[0]
        def id(self,k):
            return k
    for datos,err in (([normal],None),([],"CAMBIO"),([normal,normal],"CAMBIO"),
                      ([normal,["b",firma,""]],"CAMBIO"),([["a",firma[:-1]+[2],""]],"CAMBIO"),
                      ([["oculta/entrada",firma,""]],"EXCLUIDA")):
        with closing(sqlite3.connect(":memory:")) as db, contexto() as (a,b):
            s=Censo()
            s.lector=a
            s.sql=db.execute
            s.sql("CREATE TABLE rutas(u,activo,firma,problema)")
            s.sql("INSERT INTO rutas VALUES('ruta:a',1,?,'')",(serializar(firma).decode(),))
            enviar(b,{})
            enviar(b,dict(final=True,datos=datos))
            def comprobar():
                list(s.revisar_vigencia())
            if err:
                rechazar(comprobar,err)
            else:
                comprobar()
            assert recibir(b)=={"op":"inicio"} and recibir(b)=={"op":"lote"}
    print("CENSO_FINAL_OK · alta, baja, cambio, repetición y exclusión detectados.")


if __name__=="__main__":
    os.umask(0o077)
    assert recinto.FLATPAK
    modelos()
    vision()
    censo()
    with tempfile.TemporaryDirectory(dir=base/"build") as trabajo:
        espacios(Path(trabajo))
        vinculos(Path(trabajo))
    print("PROTECCIONES_OK")
