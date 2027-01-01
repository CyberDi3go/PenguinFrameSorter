"""Oráculo fuera de la aplicación. Solo admite árboles recién construidos para estos ensayos."""
from pathlib import Path
import tempfile,sys,stat,os,ctypes as C,select,subprocess,hashlib,time,signal,contextlib
from caso_b import foto,preparar

def metadatos(p):
    t=p.lstat()
    attrs=tuple(sorted((k,os.getxattr(p,k,follow_symlinks=False)) for k in os.listxattr(p,follow_symlinks=False)))
    return t.st_mode,t.st_uid,t.st_gid,t.st_ino,t.st_dev,t.st_nlink,t.st_size,t.st_atime_ns,t.st_mtime_ns,t.st_ctime_ns,attrs

def mapa(base):
    r={}
    def visitar(p):
        t=p.lstat()
        k=str(p.relative_to(base))
        info=metadatos(p)
        if stat.S_ISDIR(t.st_mode):
            r[k]=info
            d=os.open(p,os.O_DIRECTORY|os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY)
            try:
                for n in os.listdir(d):
                    visitar(p/n)
            finally:
                os.close(d)
        elif stat.S_ISREG(t.st_mode) and t.st_mode&0o400:
            with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME),"rb") as f:
                r[k]=info+(hashlib.file_digest(f,"sha256").digest(),)
        else:
            r[k]=info
    visitar(base)
    return r

@contextlib.contextmanager
def no_acceso(directorios):
    lib=C.CDLL(None,use_errno=True)
    fd=lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
    assert fd>=0
    try:
        # Acceso, modificaciones, aperturas, creaciones, borrados o movimientos.
        for p in directorios:
            assert p.exists()
            assert lib.inotify_add_watch(fd,os.fsencode(p),0x00000fff|0x02000000)>=0
        yield
        if select.select([fd],[],[],0)[0]:
            # Diagnose the first event by watch index and kernel mask only.
            # Do not log paths or names. A close event also fails the test.
            import struct
            indice,mascara=struct.unpack_from("iI",os.read(fd,65536))
            raise AssertionError(f"Actividad en zona vigilada {indice}, máscara 0x{mascara:08x}")
    finally:
        os.close(fd)

class Laboratorio:
    def __init__(self,lanzador):
        self.orden=[str(lanzador)] if isinstance(lanzador,(Path,str)) else list(lanzador)
        self.directorio=tempfile.TemporaryDirectory(prefix="pfsorter-qa-",dir="/dev/shm")
        self.base=Path(self.directorio.name)
        self.nombre=self.base.name.removeprefix("pfsorter-qa-")
        self.fotos=self.base/"origen"
        self.trabajo=self.base/"catalogo"
        self.salida=self.base/"copias"
        for k in (self.fotos,self.trabajo,self.salida):
            k.mkdir(mode=0o700)
    def __enter__(self):
        return self
    def __exit__(self,*_):
        self.directorio.cleanup()
    def lanzar(self,op,env=None):
        e={"PFSORTER_QA":op+("_preciso" if "--preciso" in sys.argv else "")+"__"+self.nombre}
        e.update(env or {})
        return subprocess.Popen(self.orden,env=e,stderr=subprocess.PIPE,stdout=subprocess.PIPE,start_new_session=True)
    def terminar(self,p,limite=180):
        try:
            stdout,stderr=p.communicate(timeout=limite)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            raise
        if p.returncode!=0 or b"ENSAYO_OK" not in stderr or stdout:
            if b"sin_salida" not in stderr:
                print("Detalles del laboratorio",p.returncode,stderr[-700:].decode(errors="replace"),flush=True)
            raise AssertionError("El ensayo no llegó al control final")
        return stderr
    def hacer(self,op,**kw):
        salida=self.terminar(self.lanzar(op),**kw)
        print(op,"OK",flush=True)
        return salida
    def interrumpir(self,op,adicional=None):
        p=self.lanzar(op)
        lector=p.stderr
        # La red grande tarda más en analizar las primeras fotos en una CPU modesta.
        tope=300 if "--preciso" in sys.argv else 70
        try:
            t=time.monotonic()
            while select.select([lector],[],[],tope)[0]:
                s=lector.readline()
                if not s:
                    raise RuntimeError("Sin pausa de verificación")
                if b"LISTO_PARA_INTERRUMPIR" in s:
                    break
                assert time.monotonic()-t<tope
            else:
                raise TimeoutError("Sin respuesta")
            if adicional:
                adicional()
        finally:
            p.kill()
            p.wait(timeout=10)
        assert p.returncode==-signal.SIGKILL
        print(op,"SIGKILL del supervisor",flush=True)
def alcance(lanzador):
    with Laboratorio(lanzador) as l:
        o=l.fotos
        excluidos=["Lote","Extensa/Separada","Oficina/Archivo"]
        vigilar=[]
        for rama in excluidos:
            p=o/rama
            for nombre in ["","Una","Dos","Tres","Cuatro","Cinco","Seis"]:
                p=p/nombre
                p.mkdir(parents=True,exist_ok=True)
                vigilar.append(p)
            archivo=p/"invisible.JPG"
            archivo.write_bytes(foto("JPEG"))
            vigilar.append(archivo)
        for k in ("Representante","Lote adicional"):
            (o/k).mkdir()
            (o/k/"mismo.jpg").write_bytes(foto("JPEG"))
        (o/"dibujo.png").write_bytes(foto("PNG"))
        (o/"variante.JPG").write_bytes(foto("JPEG",True))
        (o/"documento.txt").write_bytes(b"omitido")
        vigilar.append(o/"documento.txt")
        for i in range(1200):
            (o/("trabajo%04d.pdf"%i)).write_bytes(b"omitido")
        os.setxattr(o/"dibujo.png","user.prueba",b"dato")
        for p in vigilar:
            os.utime(p,ns=(1000000000100000000,1460000000000000000))
        inicial=mapa(o)
        print("Entradas de origen con atributos y xattr",len(inicial),flush=True)
        for op in ("c_cancelar","c_matar","c_iniciar","c_error_clave","c_reanudar","c_excluir","c_ultima"):
            if op=="c_excluir":
                vigilar.extend((o/"Representante",o/"Representante/mismo.jpg"))
            with no_acceso(vigilar):
                if op=="c_matar":
                    l.interrumpir(op,lambda:l.hacer("c_bloqueo"))
                else:
                    # Wall time for the test observer, independent of production deadlines.
                    l.hacer(op,limite=480)
            assert inicial==mapa(o)
        # Cambio hecho por el verificador con la aplicación cerrada.
        (o/"Lote").rename(o/"Renombrada")
        (o/"Lote").mkdir()
        (o/"Extensa/Separada").rename(o/"Extensa/Reubicada")
        movidas=[o/"Renombrada"/p.relative_to(o/"Lote") for p in vigilar[:8]]
        movidas+=[o/"Extensa/Reubicada"/p.relative_to(o/"Extensa/Separada") for p in vigilar[8:16]]
        despues=mapa(o)
        with no_acceso(vigilar[16:]+[o/"Lote"]+movidas):
            assert b"PERFIL_CAMBIADO_OK" in l.hacer("c_cambio")
        assert mapa(o)==despues
        print("PERFIL_CAMBIADO_OK · Dos raíces pendientes, revisión por separado y cero accesos vigilados.")
        assert len(list(l.trabajo.rglob("*.sqlite")))==1
        assert not list(l.trabajo.rglob("*-journal"))
        assert len([p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"])==3
        print("A/C · 7 cotejos íntegros, 0 sucesos en raíces y descendientes vigilados, 3 exportaciones de medios",flush=True)

if __name__=="__main__":
    alcance(sys.argv[1])
