#!/usr/bin/python3
"""Escala del orden visual con descriptores numéricos fabricados.
Synthetic descriptors only. No decoding time or neural inference is measured.
"""
import json,os,resource,sys,time
from pathlib import Path
from types import SimpleNamespace
import numpy as np

if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
from base import Fallo
from busqueda import Buscador,comprobar_muestras,puntuar,PASO,DIM
from frases import interpretar,pareja
from conceptos import indice_mb
import busqueda

def rechazar(codigo,fn,*args):
    try:
        fn(*args)
    except Fallo as e:
        assert e.codigo==codigo
        return
    raise AssertionError("Faltó un rechazo")

def crear(tamano=384):
    m=SimpleNamespace(memoria=True,opciones={"ocr":False,"caras":False},trabajo=None,
                        avance={"fotogramas":0,"n_foto":0,"n_video":0})
    b=Buscador(m,"test",tamano)
    b.pendiente=None
    b.consulta=np.eye(1,DIM,dtype=np.float32)[0]
    return b

def muestra(v):
    return {"tiempos":[0.0],"_bin":v.astype("<f2").tobytes()}

def negativos():
    for s in (""," ","fotos", "fotos y vídeos", "   a", "x\nb", "\t", "z"*121,
              "p "*39,"😐","b\u202ea", "a\x00b",[],False,{"foto":1}):
        rechazar("FRASE",interpretar,s)
    assert interpretar("Vídeos de una puesta DE SOL")==("sunset","video")
    assert interpretar("FOTOS y vídeos de paisajes")==("landscape","")
    assert interpretar("video game screenshot")==("video game screenshot","")
    assert interpretar("perrito al lado del ordenador")==("dog next to computer","")
    assert interpretar("PájaRoS en un árbol")==("birds in tree","")
    assert interpretar("Fotos de una bicicleta roja")==("bicycle red","foto")
    assert interpretar("playa al atardecer")==("beach at sunset","")
    # Una idea suelta vale igual en los dos idiomas. Con detalles se lee lo escrito.
    assert pareja("fotos de perros")==pareja("photos of dogs")==("perros","dogs",True)
    assert pareja("un pájaro")==pareja("a bird")==("pájaro","bird",True) and pareja("vídeos del avión")==("avión","plane",True)
    assert pareja("cotorras")==("loro","parrot",False) and pareja("puesta de sol")[1]=="sunset"
    for s in ("perros en la playa","coches rojos","cascos","rojo","un telescopio"):
        assert pareja(s) is None,s
    assert interpretar("vidEos of dogs")==("dogs","video")
    for v in (np.zeros(DIM),np.full(DIM,np.nan),np.ones(DIM),np.full(DIM,np.inf)):
        rechazar("ANALISIS",comprobar_muestras,muestra(v))
    for datos in ({"tiempos":[], "_bin":b""},{"tiempos":[True],"_bin":bytes(PASO)},
                  {"tiempos":[-1],"_bin":bytes(PASO)},{"tiempos":[2],"_bin":b"a"},
                  {"tiempos":[0]*19,"_bin":bytes(PASO*19)},{"tiempos":[0],"_bin":"c"*PASO}):
        rechazar("ANALISIS",comprobar_muestras,datos)
    b=crear()
    for memoria,ocr,caras in ((False,False,False),(True,True,False),(True,False,True)):
        m=SimpleNamespace(memoria=memoria,opciones={"ocr":ocr,"caras":caras})
        rechazar("SOLO_RAM",Buscador,m,"cielo")
    # Two frames with opposite similarity must produce independent positions.
    x=muestra(b.consulta)
    c=x["_bin"]
    par=muestra(-b.consulta)["_bin"]+c
    assert puntuar(par,b.consulta)==(1.,1) and puntuar(par,-b.consulta)==(1.,0)
    # Force both memory limits independently at low cost.
    for mb in (-1,0,385,1024,True,None,"768",768.0):
        rechazar("SELECCION",crear,mb)
    for gb,esperado in ((7,(384,384,384)),(8,(384,768,768)),(11,(384,768,768)),(12,(384,768,1536))):
        assert tuple(indice_mb(gb<<30,p) for p in ("Ahorro","Equilibrado","Máxima precisión"))==esperado
    assert indice_mb(None,"Máxima precisión")==indice_mb((8<<30)-1,"Equilibrado")==384
    anterior=busqueda.FICHAS
    try:
        b.tope_vectores=PASO+64
        b.anotar("a",[],"foto","jpeg",x)
        assert b.vectores is not None
        b.anotar("b",[],"foto","jpeg",x)
        assert b.vectores is None and not b.estado()["repetir"]
        assert b.pagina({})["total"]==2
        rechazar("BUSQUEDA_LLENA",b.cambiar,"tree")
        busqueda.FICHAS=b.tam_fichas
        rechazar("BUSQUEDA_LLENA",b.anotar,"c",[],"foto","jpeg",x)
        assert len(b.fichas)==2
    finally:
        busqueda.FICHAS=anterior
    print("Búsqueda RAM · filtros ES/EN, longitudes, datos no finitos, privacidad y dos límites comprobados.")

def paridad():
    # Test every possible frame count, ties and the short final batch against
    # the single-path scorer. Repeat with the same and a new text direction.
    rng=np.random.default_rng(8149)
    b=crear(768)
    for i in range(593):
        n=1+i%18
        m=rng.normal(size=(n,DIM)).astype("f")
        m/=np.linalg.norm(m,axis=1,keepdims=True)
        if i%7==0:
            m[:]=m[0]
        b.anotar("r"+str(i),[],("foto" if n==1 else "video"),"jpeg" if n==1 else "mp4",
                 {"tiempos":list(range(n)),"_bin":m.astype("<f2").tobytes()})
    for turno in range(3):
        q=b.consulta if not turno else rng.normal(size=DIM).astype("f")
        q=q/np.linalg.norm(q)
        individual=[puntuar(v,q) for v in b.vectores]
        assert len(list(b.ordenar(q)))==3
        assert list(b.instante)==[i for _,i in individual]
        d=np.asarray(b.pesos)-np.array([p for p,_ in individual],dtype="f")
        assert np.isfinite(d).all() and np.abs(d).max()<2e-6
        if not turno:
            assert not np.count_nonzero(d)
    print("Búsqueda por lotes · 593 fichas con 1 a 18 muestras, 3 consultas y 1.779 instantes coincidentes.")

def escala(n,mixta=False):
    b=crear(768 if mixta else 384)
    t=time.monotonic()
    v=np.zeros(DIM,dtype="f")
    for i in range(n):
        v[0]=i%1024/1024
        v[1]=np.sqrt(1.-v[0]*v[0])
        tipo,fmt=("foto","jpeg") if i%10 else ("video","mp4")
        archivo=muestra(v)
        if mixta and tipo=="video":
            c=v.copy()
            c[0]=-c[0]
            archivo={"tiempos":list(range(7)),"_bin":c.astype("<f2").tobytes()*6+archivo["_bin"]}
        b.anotar("carpeta/"+str(i),[3,1000000000+i,348530,1453425671027356248,1453425671027356248,33152,1],
                 tipo,fmt,archivo)
    fin=time.monotonic()
    assert b.estado()["repetir"] and len(b.vectores)==n
    if mixta:
        assert b.estado()["limite"]==768<<20 and b.tam_vectores>384<<20 and b.instante[10]==6
        assert b.m.avance["fotogramas"]==n*16//10
    assert 0<b.pagina({})["total"]<n
    rechazar("SELECCION",b.pagina,{"ampliar":1})
    p=b.pagina({"pos":0,"ampliar":True})
    assert p["total"]==n and p["filas"][0]["i"]==1023
    assert not ({"ruta","puntos","vector","gid","t","frase"}&set(p["filas"][0]))
    assert len(json.dumps(p))<1800
    q=b.pagina({"pos":0,"tipo":"video","ampliar":True})
    assert q["total"]==n//10 and all(f["tipo"]=="video" for f in q["filas"])
    u=b.pagina({"pos":((n-1)//12)*12,"ampliar":True})
    assert u["total"]==n
    entrada=np.frombuffer(b.pesos,dtype="f")
    assert entrada[u["filas"][-1]["i"]]==entrada.min()
    consultas=time.monotonic()
    # Reuse the in-memory descriptors with a second orthogonal query.
    consultar=np.eye(1,DIM,1,dtype="f")[0]
    for _ in b.ordenar(consultar):
        pass
    b.orden=None
    p=b.pagina({})
    assert p["filas"][0]["i"]==0 and set(b.m.avance)=={"fotogramas","n_foto","n_video"}
    assert not any(b.instante)
    print("Descriptores simulados",b.m.avance["fotogramas"],"· fotos",b.m.avance["n_foto"],"vídeos",b.m.avance["n_video"])
    print("Carga sintética %.3f s · cuatro páginas %.3f s · segunda consulta numérica %.3f s"%(
        fin-t,consultas-fin,time.monotonic()-consultas))
    print("Presupuesto aplicado",b.estado()["bytes"],"bytes · RSS máximo",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"KiB")
    if mixta:
        print("BUSQUEDA_MIXTA_OK · 160000 fichas, 7 muestras por vídeo y presupuesto de 768 MiB.")
    else:
        print("BUSQUEDA_RAM_OK · Sin imágenes, lectura, decodificación ni tiempos de inferencia.")

if __name__=="__main__":
    negativos()
    paridad()
    # Con 1152 valores por muestra caben 170.000 en 384 MiB y 340.000 en 768.
    escala(120000)
    escala(160000,True)
