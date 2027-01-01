#!/usr/bin/python3
"""Reparto de la tarjeta gráfica con motores sintéticos. Sin tarjeta y sin fotos.

El motor de mentira habla el mismo protocolo y falla de todas las formas que
importan. En ninguna puede cambiar un resultado ni detenerse el análisis.
"""
import os
from pathlib import Path
import select
import socket
import sys
import time

base=Path(__file__).resolve().parents[1]
if (not __debug__ or os.getuid()==0 or Path.cwd()!=base or os.getpid()!=1
        or len(Path("/proc/net/dev").read_text().splitlines())!=3):
    raise SystemExit("Se requiere el laboratorio local aislado")
sys.path[:0]=["plataformas/flatpak","pfsorter"]
os.environ["PFSORTER_LIB"]=str(base/"build/barrera.so")
os.environ["PFSORTER_NATIVE"]=str(base/"build")
from PIL import Image
import grafica as G
from base import Fallo,_exacto
from clasificador import dibujo_prueba
from types import SimpleNamespace
from vision import np,norma
from conceptos import REDES

G.PLAZOS[:]=[5,1.5,3]
# El mismo tamaño que la red que se entrega.
DIM,=(q["dim"] for q in REDES.values())
PESOS=np.random.default_rng(1).normal(size=(3*28*28,DIM)).astype("f")


class Red:
    """Una red pequeña y exacta que cuenta lo que se calcula en el procesador."""
    dim=DIM
    red={"lado":224,"mb":64}
    def __init__(self):
        self.propias=0
    def reducir(self,img):
        return np.asarray(img.convert("RGB").resize((224,224),Image.Resampling.BICUBIC))
    def cuadrado(self,p):
        self.propias+=1
        return calculo(np.asarray(p))
    def imagen(self,img):
        return self.cuadrado(self.reducir(img))


def calculo(p):
    x=p.reshape(224,224,3)[::8,::8].astype("f").ravel()/127.5-1
    return norma((x@PESOS)[None])[0]


TEMAS=SimpleNamespace(patron=calculo(Red().reducir(Image.fromarray(dibujo_prueba()))))


def motor(modo="bien",desde=0,lote=8,segundos=0.,dedicada=1):
    """Proceso aparte, como el de verdad. Devuelve su canal y su número."""
    a,b=socket.socketpair()
    pid=os.fork()
    if pid:
        b.close()
        return a,pid
    a.close()
    try:
        clave,serie,modelo,_=G.CABECERA.unpack(_exacto(b,16))
        assert (clave,serie)==(G.CLAVE,0) and modelo in (0,1)
        if type(modo) is int:
            b.sendall(G.CABECERA.pack(G.CLAVE,0xffffffff,modo,0))
            os._exit(0)
        if modo=="mudo":
            time.sleep(60)
        b.sendall(G.CABECERA.pack(G.CLAVE,0,lote,DIM)+G.SALUDO.pack(b"TARJETA DE PRUEBA\x1b[31m",1,segundos,dedicada))
        hechas=0
        while True:
            clave,serie,n,cero=G.CABECERA.unpack(_exacto(b,16))
            assert clave==G.CLAVE and 1<=n<=lote and not cero
            datos=np.frombuffer(_exacto(b,n*224*224*3),"u1").reshape(n,-1)
            y=np.stack([calculo(d) for d in datos])*7
            hechas+=n
            if hechas>desde:
                if modo=="distinto":
                    y=np.roll(y,1,1)
                elif modo=="casi":
                    y=y+np.random.default_rng(2).normal(size=y.shape)*.05*7
                elif modo=="cruzado" and n>1:
                    y=y[::-1]
                elif modo=="nan":
                    y[0,0]=np.nan
                elif modo=="cero":
                    y*=0
                elif modo=="muere":
                    os._exit(1)
                elif modo=="lento":
                    time.sleep(60)
                elif modo=="basura":
                    b.sendall(os.urandom(4096))
                    continue
                elif modo=="corto":
                    b.sendall(G.CABECERA.pack(G.CLAVE,serie,n,0)+b"\0"*100)
                    os._exit(0)
                elif modo=="serie":
                    serie+=1
            b.sendall(G.CABECERA.pack(G.CLAVE,serie,n,0)+y.astype("<f4").tobytes())
    except (EOFError,OSError,Fallo):
        pass
    finally:
        os._exit(0)


def imagen(i):
    return Image.fromarray(np.random.default_rng(1000+i).integers(0,256,(30,40,3),dtype="u1"))


def esperar(r):
    fin=time.monotonic()+30
    while r.estado.get("grafica")=="preparando":
        assert time.monotonic()<fin
        select.select([r.canal],[],[],5)
        s=r.conectar()
        if s is not None:
            s.close()


def montar(*modos):
    vivos=[motor(**m) if type(m) is dict else motor(m) for m in modos]
    red=Red()
    r=G.Reparto([s for s,_ in vivos])
    r.empezar(red,TEMAS)
    esperar(r)
    return r,red,[p for _,p in vivos]


def desmontar(r,pids):
    r.cerrar()
    for s in r.motores:
        s.close()
    if r.pid:
        os.waitpid(r.pid,0)
    for p in pids:
        os.kill(p,9)
        os.waitpid(p,0)


def medios(r,red,total,procesos=1):
    """Cada proceso clasifica lo suyo. Devuelve cuántas se calcularon aquí."""
    tubos=[]
    for k in range(procesos):
        s=r.conectar()
        a,b=os.pipe()
        pid=os.fork()
        if not pid:
            os.close(a)
            bien=1
            try:
                red.propias=0
                ayuda=G.Ayuda(red,s) if s is not None else red
                for i in range(k,total,procesos):
                    v=ayuda.imagen(imagen(i))
                    assert float(v@calculo(red.reducir(imagen(i))))>.99999,i
                os.write(b,str(red.propias).encode())
                bien=0
            finally:
                os._exit(bien)
        os.close(b)
        if s is not None:
            s.close()
        tubos.append((a,pid))
    suma=0
    for a,pid in tubos:
        suma+=int(os.read(a,20) or 1e9)
        os.close(a)
        assert os.waitpid(pid,0)[1]==0
    return suma


def normal():
    r,red,p=montar("bien","bien")
    assert r.estado=={"grafica":"TARJETA DE PRUEBA31m"} and len(r.motores)==1
    # Las 20 primeras y una de cada 50 se calculan también en el procesador.
    assert medios(r,red,120)==22
    assert medios(r,red,160,4)==3
    assert r.conectar() is not None and r.listo
    desmontar(r,p)
    for lote in (1,3):
        r,red,p=montar(dict(lote=lote),"bien")
        assert medios(r,red,60,5)<60
        desmontar(r,p)
    print("TARJETA_OK · mismos resultados con lotes de 1, 3 y 8 y hasta cinco procesos.")


def rechazos():
    """Un motor que no vale nunca llega a usarse."""
    for modo in ("distinto","casi","cruzado","nan","cero","muere","lento","basura","corto","serie","mudo"):
        r,red,p=montar(modo)
        assert r.estado["grafica"]=="procesador" and r.conectar() is None and medios(r,red,3)==3,modo
        desmontar(r,p)
    for numero in (26,55):
        r,red,p=montar(numero,numero)
        assert r.estado=={"grafica":"procesador","codigo":numero} and not r.motores
        desmontar(r,p)
    # El segundo intento sin matrices especiales sirve cuando falla el primero.
    for modo in ("distinto","muere",55):
        r,red,p=montar(modo,"bien")
        assert r.estado["grafica"].startswith("TARJETA") and medios(r,red,30)==20,modo
        desmontar(r,p)
    # Una integrada que tarda más que el procesador no se usa. Una rápida, sí.
    for dedicada,segundos,sirve in ((0,60.,False),(0,0.,True),(1,60.,True),(0,float("nan"),False)):
        r,red,p=montar(dict(segundos=segundos,dedicada=dedicada),"bien")
        assert r.estado["grafica"].startswith("TARJETA") if sirve else r.estado=={"grafica":"procesador","codigo":G.LENTA},(dedicada,segundos)
        if not sirve:
            assert not r.motores and medios(r,red,3)==3
            r.empezar(red,TEMAS)
            assert r.estado["codigo"]==G.LENTA
        desmontar(r,p)
    r=G.Reparto([])
    r.empezar(Red(),TEMAS)
    assert r.estado=={"grafica":"procesador","codigo":0} and r.conectar() is None
    print("RECHAZOS_OK · ningún motor defectuoso pasa la comprobación inicial.")


def averias():
    """Uno que falla a mitad. La imagen se repite aquí y el resto también."""
    for modo in ("distinto","nan","muere","lento","basura","corto","serie"):
        # 9 imágenes de la comprobación inicial y 6 buenas antes del fallo.
        r,red,p=montar(dict(modo=modo,desde=15),"bien")
        assert r.estado["grafica"].startswith("TARJETA"),modo
        assert medios(r,red,40)>=34,modo
        for _ in range(50):
            s=r.conectar()
            if s is None:
                break
            s.close()
            time.sleep(.02)
        assert r.estado=={"grafica":"procesador","codigo":0} and r.canal is None,(modo,r.estado)
        # Un análisis nuevo puede probar con el motor que queda.
        assert len(r.motores)==1
        r.empezar(red,TEMAS)
        esperar(r)
        assert medios(r,red,30)==20
        desmontar(r,p)
    print("AVERIAS_OK · siete averías a mitad y ningún resultado distinto.")


def abuso():
    """Un proceso de lectura que envía basura solo pierde su conexión."""
    r,red,p=montar("bien")
    for datos in (b"\x07"*50,b"\x01"+b"x"*100,b"\x02"*300,b""):
        s=r.conectar()
        s.sendall(datos)
        s.close()
    assert medios(r,red,40,2)==20 and r.estado["grafica"].startswith("TARJETA")
    desmontar(r,p)
    print("ABUSO_OK")


if __name__=="__main__":
    normal()
    rechazos()
    averias()
    abuso()
    print("GRAFICA_OK")
