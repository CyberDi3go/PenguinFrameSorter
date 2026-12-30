"""Prueba mínima independiente de espacios, seccomp y lector. Solo /dev/shm temporal."""
import tempfile, os, sys, socket, ctypes, errno
from pathlib import Path
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
from base import *
import inspector
from rutas import *

def prueba(base):
    e=B.espacio()
    print("Espacio",e,C.get_errno(),flush=True)
    assert e==0
    tabla=montajes()
    fd=anclar(base+"/origen",tabla)
    assert B.solo_lectura()==B.sin_conexiones()==0
    for intento in (lambda:socket.socket(socket.AF_INET),lambda:socket.socket(socket.AF_INET6),
                    lambda:socket.socket(socket.AF_UNIX),lambda:os.open("x",os.O_RDWR|os.O_CREAT,dir_fd=fd)):
        try:
            intento()
            raise AssertionError("barrera")
        except OSError as ex:
            assert ex.errno==errno.EPERM
    s,pid=hijo(lector,fd,os.path.abspath("pruebas/campo"),["Fuera"],conservar=[fd])
    r=recibir(s)
    print("Lector",r,flush=True)
    assert r.get("ro")
    pedir(s,"inicio")
    a=pedir(s,"lote")["datos"]
    assert len(a)==1 and a[0][0]=="Dentro/uno"
    d=pedir(s,"abrir",ruta=a[0][0],huella=a[0][1])["_fd"]
    assert os.read(d,20)==b"prueba"
    try:
        os.write(d,b"no")
        assert False
    except OSError:
        pass
    try:
        pedir(s,"abrir",ruta="Fuera/dos",huella=[])
        assert False
    except Fallo as e:
        assert e.codigo=="EXCLUIDA"
    terminar(s,pid)
    print("OK",flush=True)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        r=Path(d)/"origen"
        (r/"Dentro").mkdir(parents=True)
        (r/"Fuera").mkdir()
        (r/"Dentro/uno").write_bytes(b"prueba")
        (r/"Fuera/dos").write_bytes(b"prueba2")
        antes=[os.stat(x).st_atime_ns for x in [r,r/"Dentro",r/"Dentro/uno",r/"Fuera"]]
        n=os.fork()
        if n==0:
            try:
                prueba(d)
                os._exit(0)
            except Exception:
                import traceback
                traceback.print_exc()
                os._exit(2)
        assert os.waitpid(n,0)[1]==0
        assert antes==[os.stat(x).st_atime_ns for x in [r,r/"Dentro",r/"Dentro/uno",r/"Fuera"]]
