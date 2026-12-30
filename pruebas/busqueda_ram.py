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
from busqueda import Buscador,comprobar_muestras,puntuar,PASO
from frases import interpretar
import busqueda

def rechazar(codigo,fn,*args):
    try:
        fn(*args)
    except Fallo as e:
        assert e.codigo==codigo
        return
    raise AssertionError("Faltó un rechazo")

def crear():
    m=SimpleNamespace(memoria=True,opciones={"ocr":False,"caras":False},trabajo=None,
                        avance={"fotogramas":0,"n_foto":0,"n_video":0})
    b=Buscador(m,"test")
    b.pendiente=None
    b.consulta=np.eye(1,512,dtype=np.float32)[0]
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
    assert interpretar("vidEos of dogs")==("dogs","video")
    for v in (np.zeros(512),np.full(512,np.nan),np.ones(512),np.full(512,np.inf)):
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
    anterior=busqueda.VECTORES,busqueda.FICHAS
    try:
        busqueda.VECTORES=PASO+64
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
        busqueda.VECTORES,busqueda.FICHAS=anterior
    print("Búsqueda RAM · filtros ES/EN, longitudes, datos no finitos, privacidad y dos límites comprobados.")

def escala(n):
    b=crear()
    t=time.monotonic()
    v=np.zeros(512,dtype="f")
    for i in range(n):
        v[0]=i%1024/1024
        v[1]=np.sqrt(1.-v[0]*v[0])
        tipo,fmt=("foto","jpeg") if i%10 else ("video","mp4")
        b.anotar("carpeta/"+str(i),[3,1000000000+i,348530,1453425671027356248,1453425671027356248,33152,1],
                 tipo,fmt,muestra(v))
    fin=time.monotonic()
    assert b.estado()["repetir"] and len(b.vectores)==n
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
    consultar=np.eye(1,512,1,dtype="f")[0]
    for _ in b.ordenar(consultar):
        pass
    b.orden=None
    p=b.pagina({})
    assert p["filas"][0]["i"]==0 and set(b.m.avance)=={"fotogramas","n_foto","n_video"}
    print("Descriptores simulados",n,"· fotos",b.m.avance["n_foto"],"vídeos",b.m.avance["n_video"])
    print("Carga sintética %.3f s · cuatro páginas %.3f s · segunda consulta numérica %.3f s"%(
        fin-t,consultas-fin,time.monotonic()-consultas))
    print("Presupuesto aplicado",b.estado()["bytes"],"bytes · RSS máximo",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"KiB")
    print("BUSQUEDA_RAM_OK · Sin imágenes, lectura, decodificación ni tiempos de inferencia.")

if __name__=="__main__":
    negativos()
    escala(200000)
