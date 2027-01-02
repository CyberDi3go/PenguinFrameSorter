#!/usr/bin/python3
"""Matriz de temas y decisiones del clasificador. No son mediciones de precisión."""
from pathlib import Path
import os,sys

if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
import numpy as np
from base import Fallo
from clases import GRUPOS
from conceptos import REDES
from temas import TEMAS,CARPETAS
import clasificador as c

def rechazar(fn,codigo):
    try:
        fn()
    except Fallo as e:
        assert e.codigo==codigo,e.codigo
        return
    raise AssertionError("Faltó rechazo")

def tabla():
    """Todo tema normal tiene frases y toda carpeta tiene al menos un tema.

    El de las fotos en las que no se distingue nada no las tiene. Solo lo pone la segunda IA."""
    assert set(c.CLAVES)=={k for k,t in TEMAS.items() if t[3] not in ("ref","priv","nada")}
    assert [k for k,t in TEMAS.items() if t[3]=="nada"]==[291]
    assert all(frases and all(type(s) is str and 3<len(s)<200 for s in frases) for _,frases in GRUPOS)
    assert c.SENSIBLE and c.AJENOS and len(c._PAPELES)>=3
    assert c._CARPETA.shape==(len(CARPETAS),len(c.CLAVES))
    assert (c._CARPETA.sum(0)==1).all() and {q for (q,_,_),n in zip(CARPETAS,c._CARPETA.sum(1)) if not n}=={"sinquerer"}

def matriz(nombre):
    dim=REDES[nombre]["dim"]
    datos=(Path("pfsorter")/("temas-"+nombre+".f16")).read_bytes()
    m=c.Clasificador(datos,dim)
    a=np.frombuffer(datos,dtype="<f2").reshape(-1,dim+1).copy()
    nan,bajo,alto=a.copy(),a.copy(),a.copy()
    nan[3,5]=np.nan
    bajo[len(GRUPOS),-1]=.1
    alto[len(GRUPOS),-1]=1.
    for mala in (b"",datos[:-2],datos+b"\0\0",datos[:-2*(dim+1)],nan.tobytes(),bajo.tobytes(),alto.tobytes()):
        rechazar(lambda:c.Clasificador(mala,dim),"MODELO")
    rechazar(lambda:m.reparto(np.zeros(dim-1,dtype="f")),"ANALISIS")
    rechazar(lambda:m.reparto(np.full(dim,np.nan,dtype="f")),"ANALISIS")
    assert abs(float(m.patron@m.patron)-1)<2e-3
    # El fondo es la media de muchas fotos sin estirar, así que se queda corta.
    assert .8<float(m.fondo@m.fondo)**.5<.95
    # Cada vector da partes entre 0 y 1, un solo tema y su carpeta al frente.
    g=np.random.default_rng(7)
    vistos=set()
    for i in range(600):
        v=m.w[i%len(GRUPOS)]+g.normal(0,.02*(i//len(GRUPOS)),dim)
        v=(v/np.linalg.norm(v)).astype("f")
        p,s=m.reparto(v)
        assert p.shape==(len(c.CLAVES),) and (p>=0).all() and p.sum()<=1.0001 and 0<=s<=1
        k,x=m.decidir(p)
        sumas={q:sum(float(p[j]) for j,t in enumerate(c.CLAVES) if TEMAS[t][0]==q) for q,_,_ in CARPETAS}
        mejor=max(sumas.values())
        assert abs(sumas[TEMAS[k][0]]-mejor)<1e-5 and 0<=x<=.98
        if abs(mejor-m.umbral)>1e-3:
            assert (x>=c.ACEPTA-.0006)==(mejor>=m.umbral),(x,mejor,m.umbral)
        assert abs(c.parte(p,k)-float(p[c.CLAVES.index(k)]))<1e-7
        vistos.add(TEMAS[k][0])
    assert vistos=={q for q,_,_ in CARPETAS if q!="sinquerer"}
    # Más confianza en una carpeta nunca baja el valor que ve la interfaz.
    p=np.zeros(len(c.CLAVES),dtype="f")
    valores=[]
    for x in np.linspace(0,1,101):
        p[0]=x
        valores.append(m.decidir(p)[1])
    assert valores==sorted(valores) and valores[0]==0 and valores[-1]==.98
    # Lo hecho a oscuras se aclara. De noche, con una luz o una sola estrella, se queda como está.
    escena=np.random.default_rng(3).integers(0,256,(96,128,3),dtype="u1")
    escena[:48]=230
    oscura=(escena*.2).astype("u1")
    clara=c.aclarar(oscura)
    assert clara.dtype==np.uint8 and clara[:48].min()>200 and abs(clara.astype("f")-escena).mean()<20
    assert c.aclarar(escena) is escena
    cielo=oscura.copy()
    cielo[3,5]=255
    assert c.aclarar(cielo) is cielo
    for forma in ((1,1,3),(96,1,3),(7,300,3),(0,4,3)):
        assert c.aclarar(np.zeros(forma,dtype="u1")).shape==forma
    assert not c.aclarar(np.zeros((40,40,3),dtype="u1")).any()
    # Una captura mide lo que una pantalla y no lleva cámara. El indicio solo desempata.
    pantalla=dict(w=1080,h=2400)
    assert c.indicio(pantalla,True)>c.indicio(pantalla,False)>1==c.indicio(dict(w=1081,h=2400),True)
    assert c.indicio(dict(w=4000,h=3000,dispositivo="Cámara",exif=True),False)<1
    # Las de un reloj son pequeñas y también pueden ser un icono. Apoyan menos.
    for w,h in ((396,484),(454,454)):
        assert 1==c.indicio(dict(w=w,h=h),False)==c.indicio(dict(w=w,h=h,exif=True),True)<c.indicio(dict(w=w,h=h),True)<c.indicio(pantalla,False)
    assert c.indicio(dict(w=2400,h=1080,dispositivo="Móvil",exif=True),False)==1==c.indicio(dict(w=1920,h=1080,exif=True),False)
    captura,papel,calle=(next(i for i,k in enumerate(c.CLAVES) if TEMAS[k][1]==n) for n in ("Capturas","Papeles","Calles y edificios"))
    p=np.zeros(len(c.CLAVES),dtype="f")
    p[papel],p[captura]=.55,.4
    assert m.decidir(p)[0]==c.CLAVES[papel] and m.decidir(m.apoyar(p,8.))[0]==c.CLAVES[captura]
    assert m.apoyar(p,1.) is p and abs(float(m.apoyar(p,8.).sum())-3.75/3.8)<1e-5
    p[:]=0
    p[calle]=.995
    assert m.decidir(m.apoyar(p,24.))==m.decidir(p)
    print("MATRIZ_OK ·",nombre,"· 7 tablas inválidas y 2 vectores rechazados, 600 repartos coherentes")

if __name__=="__main__":
    tabla()
    for nombre in REDES:
        matriz(nombre)
