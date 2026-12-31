#!/usr/bin/python3
"""Synthetic privacy and publication checks. Do not pass real paths or media."""
from pathlib import Path
import os
import sys
import stat
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

base=Path(__file__).resolve().parents[1]
if (not __debug__ or os.getuid()==0 or Path.cwd()!=base or os.getpid()!=1
        or len(Path("/proc/net/dev").read_text().splitlines())!=3):
    raise SystemExit("Se requiere el laboratorio local aislado")
sys.path[:0]=["plataformas/flatpak","pfsorter"]
os.environ["PFSORTER_LIB"]=str(base/"build/barrera.so")
os.environ["PFSORTER_NATIVE"]=str(base/"build")
from base import DIR,Fallo,cerrar
import control
import recinto
import guardar_txt as salida
from estadisticas import proyectar,texto,FILAS,proporcion

def rechazar(fn,*args):
    try:
        fn(*args)
    except (Fallo,OSError):
        return
    raise AssertionError("Unexpected acceptance")

def muestras():
    # Identical approved fields. Change every synthetic sensitive value.
    def caso(s):
        p=dict(segundos=673,rss_catalogo=109432,incidencias=3,fase="Finalizado",ruta=s,frase=s,
               n_foto=71,n_video=22,bytes=8391381,ocr=s,ubicacion=s,hash=s)
        r=dict(tipos={"foto":71,"video":22,s:30},rutas=93,principales=86,adicionales=7,
               pendientes=3,incidencias=3,muestra=False,archivo=s,etiquetas=s)
        return SimpleNamespace(estado=lambda:dict(progreso=p),trabajo=None,memoria=True,
               recuento_fijo=r,motor={"rss":209419,"dispositivo":s},operacion="analisis",
               cargar=lambda k,d:True if k=="listo" else dict(p,parciales=7,reusados=2),
               escalar=lambda _q:1,medicion=lambda:dict(filas=[dict(vp=18,fp=2,fn=6,n=26,k=s)]),
               buscador=SimpleNamespace(estado=lambda:dict(consultas=2,parciales=7,omitidas=3,frase=s)),
               informe=dict(carpeta=s,medios=58,pendientes=3))
    secreto="SYNTHETIC_847\n/synthetic/private/file.png\n"+("ab"*32)
    a=caso(secreto)
    b=caso("not the same")
    for op in ("analisis","simulacion","exportacion","busqueda"):
        a.operacion=b.operacion=op
        a.memoria=b.memoria=op=="busqueda"
        v=proyectar(a)
        assert v==proyectar(b) and all(type(i) is int for i in v)
        for idioma in (True,False):
            t=texto(v,idioma)
            assert t==texto(proyectar(b),idioma) and len(t.encode())<4096
            assert not any(k in t for k in ("847","/synthetic","ab"*8,".png","673","109432","209419","8391381","93","86"))
            if op!="busqueda":
                assert "90–100 %" in t and "70–80 %" in t
            else:
                assert ("Completed queries" if idioma else "Consultas completadas")+" · 1–4" in t
                assert "%" not in t
    a.operacion="analisis"
    a.escalar=lambda q:None
    assert "insufficient data" in texto(proyectar(a),True)
    a.trabajo=True
    rechazar(proyectar,a)
    assert proporcion(19,19)==-1 and proporcion(20,20)==9 and proporcion(0,20)==0
    for i in range(len(v)):
        for externo in (True,3.0,None,secreto,{},[],10**100,-2):
            otro=v.copy()
            otro[i]=externo
            rechazar(texto,otro,True)
    for intento in (v[:-1],v+[0],{0:v},secreto,tuple(v)):
        rechazar(texto,intento,False)
    rechazar(texto,v,1)
    for n,(_,_,limites) in enumerate(FILAS):
        otro=v.copy()
        otro[n+6]=len(limites)+1
        rechazar(texto,otro,False)
    print("TXT · Proyección ES/EN, cuatro operaciones, privacidad, umbrales y esquema cerrado.")
    return v

def ficheros(v):
    with tempfile.TemporaryDirectory() as carpeta:
        raiz=Path(carpeta)
        c=raiz/salida.CARPETA
        c.mkdir(mode=0o700)
        ajeno=raiz/"otro"
        ajeno.write_bytes(b"fixture")
        with cerrar(os.open(raiz,DIR)) as fd:
            rechazar(recinto.espacio_propio,recinto.CATALOGO,fd)
        def guardar(ingles=False):
            with cerrar(os.open(c,DIR)) as d:
                return salida.guardar(d,v,ingles)
        for n in range(1,4):
            assert guardar(n==3)==n
            p=c/salida.nombre(n)
            assert p.read_bytes()==texto(v,n==3).encode("utf-8")
            assert stat.S_IMODE(p.stat().st_mode)==0o600 and p.stat().st_nlink==1
        assert len(list(c.iterdir()))==3
        conflicto=c/salida.nombre(4)
        conflicto.symlink_to(ajeno)
        rechazar(guardar)
        assert conflicto.is_symlink() and ajeno.read_bytes()==b"fixture"
        conflicto.unlink()
        os.link(ajeno,conflicto)
        rechazar(guardar)
        assert ajeno.read_bytes()==b"fixture"
        conflicto.unlink()
        c.chmod(0o750)
        rechazar(guardar)
        c.chmod(0o700)
        # Collision after checking the directory, immediately before publication.
        publicar=salida.publicar
        def colision(d,t,n):
            with conflicto.open("xb") as f:
                f.write(b"sentinel")
            publicar(d,t,n)
        with patch.object(salida,"publicar",colision):
            rechazar(guardar)
        assert conflicto.read_bytes()==b"sentinel" and len(list(c.glob(".incompleto-*")))==1
        assert (c/salida.nombre(1)).read_bytes()==texto(v,False).encode()
        with tempfile.TemporaryDirectory() as privado:
            real=Path(privado)
            (real/"Catalogo PenguinFrameSorter").mkdir(mode=0o700)
            otro=real/salida.CARPETA
            otro.mkdir(mode=0o700)
            with cerrar(os.open(real,DIR)) as fd:
                recinto.espacio_propio(recinto.CATALOGO,fd)
            otro.rmdir()
            otro.symlink_to(c)
            with cerrar(os.open(real,DIR)) as fd:
                rechazar(recinto.espacio_propio,recinto.CATALOGO,fd)
    print("TXT · Tres archivos exactos 0600, enlaces, permisos y colisión tardía sin reemplazo.")

def frontera(v):
    ctx=SimpleNamespace(previa=None,validar=lambda forzar: None,cliente=object())
    def solicitar(q):
        return control.Control.cifras(ctx,q)
    guardar={"op":"guardar_cifras"}
    rechazar(solicitar,guardar)
    with patch.object(control,"pedir",return_value={"indices":v}):
        for extra in ({"texto":"x"},{"archivo":"x"},{"ingles":1},{"origen":"/"}):
            rechazar(solicitar,dict({"op":"cifras","ingles":False},**extra))
        assert solicitar({"op":"cifras","ingles":True})=={"texto":texto(v,True)}
        rechazar(solicitar,dict(guardar,destino="/"))
        assert ctx.previa is None
        solicitar({"op":"cifras","ingles":False})
        rechazar(solicitar,guardar)
        assert ctx.previa is None
    print("TXT · Sin autorización, datos libres o reintento sin vista previa, cero escrituras.")

os.umask(0o077)
datos=muestras()
ficheros(datos)
frontera(datos)
print("RESUMEN_LOCAL_OK")
