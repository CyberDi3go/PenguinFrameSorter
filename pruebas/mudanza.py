"""El proceso que ordena la carpeta solo sabe cambiar un archivo de sitio.

Synthetic files in a private folder. Checks what it refuses and that, once
sealed, the kernel itself denies deleting, writing and replacing.
"""
import ctypes,errno,os,sys,tempfile
from pathlib import Path
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
from base import B,Fallo,RUTA,codigo,huella,proteger
from mover import Mudanza

def denegado(f,*a,**kw):
    try:
        f(*a,**kw)
    except OSError as e:
        assert e.errno in (errno.EPERM,errno.EACCES),(f,e)
        return
    raise AssertionError("Falta una barrera "+repr(f))

def rechazo(esperado,m,de,a,h):
    try:
        m.mover(dict(op="mover",de=de,a=a,huella=h))
    except (Fallo,OSError) as e:
        assert codigo(e) in esperado.split(),(de,a,codigo(e))
        return
    raise AssertionError("Faltó rechazo "+de+" → "+a)

def hijo(raiz):
    os.chdir(raiz)
    d=os.open(".",RUTA|os.O_DIRECTORY)
    assert B.espacio()==0
    vetada=os.stat("Familia")
    proteger(lectura=False)
    assert not B.solo_mover()
    m=Mudanza(d,{"Familia":[vetada.st_dev,vetada.st_ino]})
    h=lambda p:huella(os.stat(p,follow_symlinks=False))
    antes=os.stat("uno.png")
    r=m.mover(dict(op="mover",de="uno.png",a="Animales/Perros/uno.png",huella=h("uno.png")))
    despues=os.stat("Animales/Perros/uno.png")
    assert r["huella"]==huella(despues) and despues.st_ino==antes.st_ino and despues.st_mtime_ns==antes.st_mtime_ns
    # Nunca pisa otro archivo, ni sale de la carpeta, ni entra en lo excluido.
    rechazo("COLISION",m,"dos.png","Animales/Perros/uno.png",h("dos.png"))
    rechazo("CAMBIO",m,"dos.png","Animales/dos.png",h("tres.png"))
    for malo in ("../dos.png","/tmp/dos.png","Animales/../dos.png","Animales//dos.png","./dos.png",""):
        rechazo("ENLACE EXCLUIDA SELECCION PERMISO CAMBIO LIMITE PROTECCION INTERNO",m,"dos.png",malo,h("dos.png"))
    rechazo("EXCLUIDA",m,"dos.png","Familia/dos.png",h("dos.png"))
    rechazo("EXCLUIDA",m,"Familia/secreta.png","secreta.png",h("Familia/secreta.png"))
    # Ni sigue un enlace, ni mueve otra cosa que un archivo normal.
    rechazo("ENLACE CAMBIO",m,"dos.png","atajo/dos.png",h("dos.png"))
    rechazo("ENLACE CAMBIO",m,"enlace.png","Animales/enlace.png",h("enlace.png"))
    rechazo("ENLACE CAMBIO",m,"Animales","Otra/Animales",h("Animales"))
    # Aunque quisiera, el núcleo no le deja borrar, escribir ni sustituir.
    for f,a in ((os.unlink,("dos.png",)),(os.rename,("dos.png","tres.png")),(os.replace,("dos.png","tres.png")),
                (os.rmdir,("Vacía",)),(os.truncate,("dos.png",0)),(os.link,("dos.png","otro.png")),
                (os.symlink,("dos.png","otro.png")),(os.chmod,("dos.png",0o600)),(os.utime,("dos.png",(1,1)))):
        denegado(f,*a)
    denegado(os.unlink,"dos.png",dir_fd=d)
    denegado(os.rename,"dos.png","tres.png",src_dir_fd=d,dst_dir_fd=d)
    for modo in (os.O_WRONLY,os.O_RDWR,os.O_RDONLY|os.O_TRUNC,os.O_CREAT|os.O_EXCL|os.O_WRONLY):
        denegado(os.open,"dos.png" if not modo&os.O_CREAT else "nuevo.png",modo)
    libc=ctypes.CDLL(None,use_errno=True)
    for banderas in (0,2,4):
        assert libc.syscall(316,d,b"dos.png",d,b"tres.png",banderas)==-1 and ctypes.get_errno()==errno.EPERM
    assert Path("dos.png").read_bytes()==b"dos" and Path("tres.png").read_bytes()==b"tres"

def run():
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent/"campo") as t:
        r=Path(t)
        for d in ("Familia","Vacía","fuera"):
            (r/d).mkdir()
        for n in ("uno","dos","tres"):
            (r/(n+".png")).write_bytes(n.encode())
        (r/"Familia/secreta.png").write_bytes(b"x")
        (r/"atajo").symlink_to("fuera")
        (r/"enlace.png").symlink_to("dos.png")
        total=sum(p.is_file() for p in r.rglob("*"))
        pid=os.fork()
        if not pid:
            try:
                hijo(t)
            except BaseException:
                import traceback
                traceback.print_exc()
                os._exit(1)
            os._exit(0)
        assert os.waitpid(pid,0)[1]==0
        assert sum(p.is_file() for p in r.rglob("*"))==total and not list((r/"fuera").iterdir())
    print("MUDANZA_OK")

if __name__=="__main__":
    run()
