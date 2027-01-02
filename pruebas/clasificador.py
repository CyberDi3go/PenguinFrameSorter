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
    """Todo tema normal tiene frases y toda carpeta tiene al menos un tema."""
    assert set(c.CLAVES)=={k for k,t in TEMAS.items() if t[3] not in ("ref","priv")}
    assert all(frases and all(type(s) is str and 3<len(s)<200 for s in frases) for _,frases in GRUPOS)
    assert c.SENSIBLE and c.AJENOS and len(c._PAPELES)>=3
    assert c._CARPETA.shape==(len(CARPETAS),len(c.CLAVES))
    assert (c._CARPETA.sum(0)==1).all() and (c._CARPETA.sum(1)>=1).all()

def matriz(nombre):
    dim=REDES[nombre]["dim"]
    datos=(Path("pfsorter")/("temas-"+nombre+".f16")).read_bytes()
    vecinos=(Path("pfsorter")/("temas-"+nombre+".i8")).read_bytes()
    m=c.Clasificador(datos,dim,vecinos)
    a=np.frombuffer(datos,dtype="<f2").reshape(-1,dim+1).copy()
    nan,bajo,alto=a.copy(),a.copy(),a.copy()
    nan[3,5]=np.nan
    bajo[len(GRUPOS),-1]=.1
    alto[len(GRUPOS),-1]=1.
    for mala in (b"",datos[:-2],datos+b"\0\0",datos[:-2*(dim+1)],nan.tobytes(),bajo.tobytes(),alto.tobytes()):
        rechazar(lambda:c.Clasificador(mala,dim,vecinos),"MODELO")
    # Los ejemplos se comprueban igual. Ni filas a medias, ni números raros, ni temas que no existen.
    cabeza,fila=2*dim*(c.LADO+1),c.LADO+8
    nulo=vecinos[:cabeza]+bytes(c.LADO)+vecinos[cabeza+c.LADO:]
    ajeno=vecinos[:cabeza+c.LADO]+b"\xff"*8+vecinos[cabeza+fila:]
    raro=np.array([np.nan],dtype="<f2").tobytes()+vecinos[2:]
    for malos in (b"",vecinos[:-1],vecinos[:cabeza],vecinos[:cabeza+fila*(c.VECINOS-1)],nulo,ajeno,raro):
        rechazar(lambda:c.Clasificador(datos,dim,malos),"MODELO")
    # Un ejemplo se reconoce a sí mismo, y cada reparto suma como mucho uno.
    E=m.ejemplos
    assert len(E.v)>5000 and (E.t.sum(1)<=1.0001).all()
    for i in range(0,len(E.v),len(E.v)//40):
        v=E.media+E.v[i]@E.base
        p=E.reparto(v)
        assert p.shape==(len(c.CLAVES),) and (p>=0).all() and p.sum()<=1.0001 and (not E.t[i].any() or p@E.t[i]>0)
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
    assert vistos=={q for q,_,_ in CARPETAS}
    # Más confianza en una carpeta nunca baja el valor que ve la interfaz.
    p=np.zeros(len(c.CLAVES),dtype="f")
    valores=[]
    for x in np.linspace(0,1,101):
        p[0]=x
        valores.append(m.decidir(p)[1])
    assert valores==sorted(valores) and valores[0]==0 and valores[-1]==.98
    # Una captura mide lo que una pantalla y no lleva cámara. El indicio solo desempata.
    pantalla=dict(w=1080,h=2400)
    assert c.indicio(pantalla,True)>c.indicio(pantalla,False)>1==c.indicio(dict(w=1081,h=2400),True)
    assert c.indicio(dict(w=4000,h=3000,dispositivo="Cámara",exif=True),False)<1
    assert c.indicio(dict(w=2400,h=1080,dispositivo="Móvil",exif=True),False)==1==c.indicio(dict(w=1920,h=1080,exif=True),False)
    captura,papel,calle=(next(i for i,k in enumerate(c.CLAVES) if TEMAS[k][1]==n) for n in ("Capturas","Papeles","Calles y edificios"))
    p=np.zeros(len(c.CLAVES),dtype="f")
    p[papel],p[captura]=.55,.4
    assert m.decidir(p)[0]==c.CLAVES[papel] and m.decidir(m.apoyar(p,8.))[0]==c.CLAVES[captura]
    assert m.apoyar(p,1.) is p and abs(float(m.apoyar(p,8.).sum())-3.75/3.8)<1e-5
    p[:]=0
    p[calle]=.995
    assert m.decidir(m.apoyar(p,24.))==m.decidir(p)
    print("MATRIZ_OK ·",nombre,"· 14 tablas inválidas y 2 vectores rechazados, 600 repartos coherentes")

if __name__=="__main__":
    tabla()
    for nombre in REDES:
        matriz(nombre)
