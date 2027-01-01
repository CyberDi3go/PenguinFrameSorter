"""D y J. Requiere un espacio de red NUEVO, sin interfaces reales y sin rutas externas."""
from ensayo import *
from pistas import video
import shutil,re,collections,struct,errno

def recinto():
    u=str(os.getuid())
    assert u!="0" and Path("/proc/self/uid_map").read_text().split()==[u,u,"1"]
    def ip(*a):
        return subprocess.check_output(["/usr/sbin/ip",*a],text=True)
    inicial=ip("-o","link")
    assert len(inicial.splitlines())==1 and " lo:" in inicial and "LOOPBACK" in inicial
    ip("link","add","pfsorter-a","type","veth","peer","name","pfsorter-b")
    for nombre in ("lo","pfsorter-a","pfsorter-b"):
        ip("link","set",nombre,"up")
    for n,r in enumerate(("pfsorter-a","pfsorter-b"),1):
        ip("addr","add","192.0.2."+str(n)+"/24","dev",r)
    assert not ip("route","show","default").strip()
    print("Espacio temporal con bucle local, par veth de laboratorio y sin ruta exterior",flush=True)

def sin_espacio():
    # Filtro del verificador, más restrictivo que el de PenguinFrameSorter. Deniega unshare.
    class F(C.Structure):
        _fields_=[("code",C.c_ushort),("jt",C.c_ubyte),("jf",C.c_ubyte),("k",C.c_uint32)]
    class Prog(C.Structure):
        _fields_=[("len",C.c_ushort),("f",C.POINTER(F))]
    f=(F*4)(F(32,0,0,0),F(21,0,1,272),F(6,0,0,0x50000|errno.EPERM),F(6,0,0,0x7fff0000))
    lib=C.CDLL(None,use_errno=True)
    assert lib.prctl(38,1,0,0,0)==0 and lib.syscall(317,1,0,C.byref(Prog(4,f)))==0

def datos(l):
    (l.fotos/"sonda.txt").write_bytes(b"solo control")
    (l.fotos/"escena.jpeg").write_bytes(foto("JPEG"))
    (l.fotos/"pelicula.mov").write_bytes(video())
    (l.fotos/"malformado.png").write_bytes(b"\x89PNG\r\n\x1a\nabc")
    (l.fotos/"no_soportado.zzz").write_bytes(b"no se reconoce")
    h=l.base/"usuario"
    (h/".local/share/applications").mkdir(parents=True,mode=0o700)
    return {"HOME":str(h)}

def real(lanzador):
    with Laboratorio(lanzador) as l:
        env=datos(l)
        antes=mapa(l.fotos)
        traza=l.base/"solo-red"
        l.orden=["/usr/bin/strace","-qq","-f","-s","0","-e","trace=socket,socketpair,connect,bind,listen,accept,accept4","-o",str(traza),lanzador]
        out=l.terminar(l.lanzar("observacion",env),350)
        assert b"SONDA" not in out
        t=traza.read_text()
        assert "socketpair(AF_UNIX" in t
        for k in ("AF_INET","AF_INET6","AF_PACKET","AF_NETLINK","connect(","bind(","listen(","accept(","accept4("):
            print(k,t.count(k),flush=True)
            assert k not in t
        assert not re.search(r"\bsocket\(",t)
        print("Pares UNIX anónimos",t.count("socketpair(AF_UNIX"),flush=True)
        assert antes==mapa(l.fotos)
        assert not any(p.is_file() for p in (l.base/"usuario").rglob("*"))
        assert not list(l.trabajo.rglob("*-journal"))
        print("Selector, carga, OCR, consulta, vídeo, error, copias, informe, menú opcional y cierre sin red.",flush=True)

def sondas(lanzador):
    with Laboratorio(lanzador) as l:
        env=datos(l)
        antes=mapa(l.fotos)
        out=l.terminar(l.lanzar("politica",env),320)
        roles=collections.Counter(re.findall(r"^SONDA ([a-z-]+) OK$",out.decode(),re.M))
        print("Sondas por rol",sorted(roles.items()),flush=True)
        assert set(roles)==set("menu asignador selector interfaz-ipc catalogo catalogo-fd navegacion lector modelos validacion clasificador decodificador ocr exportador exportador-fd".split())
        assert antes==mapa(l.fotos)
        assert not any(p.is_file() for p in (l.base/"usuario").rglob("*"))
        print("Cada sonda denegó 7 familias/tipos, pares DGRAM y SEQPACKET, bind, listen, connect y escritura al original.",flush=True)
        print("Todos los roles rechazaron también una orden ioctl ajena al programa y cuatro números de llamada fuera de la versión admitida.",flush=True)

def quitar(lanzador):
    with Laboratorio(lanzador) as l:
        env=datos(l)
        env.update(PFSORTER_QA="observacion__"+l.nombre)
        with no_acceso([l.fotos,l.fotos/"escena.jpeg",l.fotos/"pelicula.mov"]):
            r=subprocess.run(l.orden,env=env,capture_output=True,preexec_fn=sin_espacio,timeout=45)
        assert b"ENSAYO_OK" not in r.stderr and r.returncode!=0 and not list(l.trabajo.iterdir())
        assert b"Fallo" in r.stderr and b"gui." in r.stderr, r.stderr[:200]
        print("Espacios de nombres denegados deliberadamente. Acceso bloqueado y 0 eventos de lectura.",flush=True)

def intercambio(lanzador):
    with Laboratorio(lanzador) as l:
        p=l.fotos/"foto.jpeg"
        p.write_bytes(foto("JPEG"))
        with no_acceso([p]):
            l.hacer("swap_cambio")
        l.hacer("swap_dispositivo")
        print("Intercambio simulado. 12 comprobaciones, bloqueo al cambiar antes de la primera foto y OCR desactivado con zram respaldada por disco.",flush=True)

def modelos(lanzador):
    p=Path(lanzador).resolve().parent
    with tempfile.TemporaryDirectory(prefix="sin-modelos-",dir="build") as d:
        raiz=Path(d)/"Aplicación sin modelos"
        shutil.copytree(p,raiz,ignore=shutil.ignore_patterns("modelos"))
        (raiz/"nucleo/modelos").mkdir()
        ejecutable=raiz/"PenguinFrameSorter"
        with Laboratorio(ejecutable) as l:
            datos(l)
            (l.base/"malos").mkdir()
            (l.base/"malos/preciso.onnx").write_bytes(b"modelo alterado")
            (l.base/"malos/sface.onnx").symlink_to(l.fotos/"escena.jpeg")
            l.hacer("sinmodelos",limite=180)
        with Laboratorio(ejecutable) as l:
            (l.fotos/"foto.jpeg").write_bytes(foto("JPEG"))
            shutil.copytree(p/"modelos",l.base/"verificados")
            l.hacer("importar",limite=180)
        archivo=raiz/"nucleo/app/conceptos.py"
        def rechazo():
            r=subprocess.run([ejecutable],env={},capture_output=True,timeout=45)
            assert r.returncode==105 and not r.stderr and not r.stdout
        sobrepuesto=archivo.with_suffix(".pyc")
        sobrepuesto.write_bytes(b"ensayo de integridad")
        rechazo()
        sobrepuesto.unlink()
        anterior=archivo.stat().st_mode & 0o777
        archivo.chmod(0o666)
        rechazo()
        archivo.chmod(anterior)
        original=raiz/"original"
        archivo.rename(original)
        archivo.symlink_to(original)
        rechazo()
        archivo.unlink()
        original.rename(archivo)
        os.link(archivo,original)
        rechazo()
        original.unlink()
        archivo.write_bytes(b"ensayo de integridad")
        rechazo()
        print("Núcleo con bytecode extra, permisos inseguros, enlaces simbólico o físico y código alterado. 5 rechazos con salida 105 antes de Python.",flush=True)
if __name__=="__main__":
    recinto()
    os.umask(0o077)
    for operacion in (sys.argv[2:] or ("quitar","real","sondas","modelos","intercambio")):
        {"quitar":quitar,"real":real,"sondas":sondas,"modelos":modelos,"intercambio":intercambio}[operacion](sys.argv[1])
