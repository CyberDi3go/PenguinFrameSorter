#!/usr/bin/python3
"""Flatpak on the builder CPU. Only an isolated synthetic desktop is accepted."""
from pathlib import Path
import ctypes as C
import errno
import os
import re
import subprocess
import sys
import time

# Flatpak mounts its own /tmp inside the application. A synthetic home below
# /tmp would sit under that extra mount, which the app correctly refuses.
# Use a disposable tmpfs at /home, as on an ordinary computer.
HOGAR="/home/ensayo"


def entorno():
    if not __debug__ or os.uname().machine!="x86_64" or os.getpid()!=1 or os.getuid()==0:
        raise SystemExit("Ejecutar solo en el recinto desechable de pruebas")
    u=str(os.getuid())
    assert os.getuid()==os.geteuid() and Path("/proc/self/uid_map").read_text().split()==[u,u,"1"]
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    assert all(os.path.ismount(p) for p in ("/dev/shm","/tmp","/home","/carga","/proc"))
    assert os.statvfs("/carga").f_flag&os.ST_RDONLY
    assert Path.cwd()==Path("/tmp/PenguinFrameSorter") and os.environ["HOME"]==HOGAR
    assert not list(Path(HOGAR).iterdir()) and os.environ["XDG_RUNTIME_DIR"]=="/run/build"
    assert os.environ["FLATPAK_USER_DIR"]=="/tmp/data/flatpak"
    assert os.environ["FLATPAK_SYSTEM_DIR"]=="/tmp/system"
    assert not {"DISPLAY","XAUTHORITY","DBUS_SESSION_BUS_ADDRESS"}&os.environ.keys()
    lib=C.CDLL(None,use_errno=True)
    # x86_64 · landlock_create_ruleset(NULL,0,LANDLOCK_CREATE_RULESET_VERSION).
    abi=lib.syscall(444,None,0,1)
    if abi<0:
        assert C.get_errno() in (errno.ENOSYS,errno.EOPNOTSUPP,errno.EPERM)
    print("Landlock ABI",abi if abi>=0 else "no disponible")
    return abi>=5


def esperar(env,proceso,admitir):
    desde=time.monotonic()
    while time.monotonic()-desde<220:
        if proceso.poll() is not None:
            raise RuntimeError("Terminó el proceso",proceso.returncode)
        tree=subprocess.check_output(["xwininfo","-root","-tree"],env=env,timeout=10).decode()
        normal=re.search(r'(0x[0-9a-f]+) "Penguin Frame Sorter[^"]*Archivo local"',tree)
        error=re.search(r'(0x[0-9a-f]+) "Penguin Frame Sorter"[^\n]*?\s([4-6][0-9]{2})x([0-9]{2,3})[+-]',tree)
        if normal or error:
            assert bool(normal)==admitir and not (error and normal)
            return int((normal or error)[1],16)
        time.sleep(.6)
    raise TimeoutError("Pantalla de inicio")


def comprobar_mensaje(q):
    # Tesseract only sees the bilingual block message on the synthetic screen.
    # Never log its output and never run OCR when a collection is available.
    fin=time.monotonic()+80
    while time.monotonic()<fin:
        time.sleep(.7)
        imagen=q.grabar("bloqueo")
        c=subprocess.run(["tesseract",imagen,"stdout","-l","eng","--psm","6"],
                         stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30,check=True)
        s=" ".join(c.stdout.decode().lower().split())
        if s.count("landlock")>=2 and "acceso bloqueado" in s and "access blocked" in s:
            print("Aviso de bloqueo en español e inglés confirmado antes de abrir una colección.")
            return
    raise AssertionError("El aviso de bloqueo no se pudo comprobar")


def pantalla_activa(q):
    from PIL import Image
    fin=time.monotonic()+120
    while time.monotonic()<fin:
        with Image.open(q.grabar("carga")) as im:
            if im.convert("RGB").getpixel((q.w-211,27))==(25,55,47):
                return
        time.sleep(1)
    raise TimeoutError("Comprobación de inicio")


def verificar(solo_gestor=False,consulta=False):
    aceptar=entorno()
    sys.path.insert(0,str(Path.cwd()/"pruebas"))
    # Pre-launch a private session bus with no service activation directories.
    # Otherwise dbus-launch would become a descendant of the traced Flatpak
    # process and outlive the app. No host session sockets enter this test.
    conf=Path("/tmp/bus.conf").read_text()
    assert conf.count("<type>system</type>")==1 and "<servicedir" not in conf
    with Path("/tmp/sesion.conf").open("x") as f:
        f.write(conf.replace("<type>system</type>","<type>session</type>"))
    with Path("/tmp/sesion").open("xb") as f:
        subprocess.run(["dbus-daemon","--config-file=/tmp/sesion.conf","--fork",
                        "--nopidfile","--print-address=1"],stdout=f,check=True)
    bus=Path("/tmp/sesion").read_text().strip()
    assert bus.startswith(("unix:path=/run/build/","unix:abstract=/run/build/")) and ";" not in bus
    os.environ["DBUS_SESSION_BUS_ADDRESS"]=bus
    from pantalla import pantalla
    from arch_grafico import cerrar
    from recorrido import Pantalla,navegar,comprobar,buscar_en_arch,aceptar_salida
    from ensayo import mapa,no_acceso
    from caso_b import preparar
    assert not (consulta and solo_gestor)
    os.umask(0o077)
    laboratorio=Path("build")
    laboratorio.mkdir()
    datos=Path.home()/"PenguinFrameSorter"
    datos.mkdir()
    # Build the fixture on the same filesystem as its final location.
    preparar(datos)
    origen=datos/"Originales"
    for a,b in (("origen","Originales"),("catalogo","Catalogos"),("copias","Copias")):
        (datos/a).rename(datos/b)
    antes=mapa(origen)
    assert sum(1 for t in antes.values() if len(t)==12)==9
    vigilancia=[origen/p for p in ("Lote","Lote/Fondo","Lote/Fondo/A",
                  "Lote/Fondo/A/oculta.JPG","Reserva","notas.txt")]
    if consulta:
        vigilancia+=[datos/"Catalogos",datos/"Copias"]
    if not aceptar or solo_gestor:
        vigilancia=[origen/k for k in antes]+[datos/"Catalogos",datos/"Copias"]
    # Preserve OSTree's hard links and modes on the private tmpfs.
    subprocess.run(["cp","-a","--no-preserve=ownership","/carga","/tmp/data/flatpak"],check=True)
    import shutil
    flatpak=shutil.which("flatpak")
    assert flatpak in ("/usr/bin/flatpak","/usr/local/bin/flatpak")
    idapp="local.pfsorter.PenguinFrameSorter//1.0"
    permisos=subprocess.check_output([flatpak,"info","--user","--show-permissions",idapp],text=True)
    print(permisos,end="")
    assert permisos.strip()=="[Context]\nsockets=x11;"
    concedidas=["--filesystem=~/PenguinFrameSorter/Originales:ro",
                "--filesystem=~/PenguinFrameSorter/Catalogos","--filesystem=~/PenguinFrameSorter/Copias"]
    if consulta:
        # Search needs the read-only source alone.
        concedidas=concedidas[:1]
    assert mapa(origen)==antes
    with pantalla() as env,no_acceso(vigilancia):
        valores=dict(os.environ)
        valores.update({k:env[k] for k in ("DISPLAY","XAUTHORITY")})
        from huella_gestor import huella_gestor
        subprocess.run([flatpak,"run","--user","--command=/usr/bin/true",idapp],
                       env=valores,stdin=subprocess.DEVNULL,check=True)
        sin_programa=huella_gestor(Path.home())
        print("Flatpak · caché de bibliotecas presente antes de ejecutar la aplicación.")
        if solo_gestor:
            # Control the observer itself. No app entry point is called.
            print("GESTOR_SOLO · Plataforma sin aplicación ni archivos de la muestra.")
            assert ".personal" not in sin_programa
            for n,extra in enumerate(([],["--persist=.personal"])):
                subprocess.run([flatpak,"run","--user",*extra,"--command=/usr/bin/true",idapp],
                               env=valores,stdin=subprocess.DEVNULL,check=True)
                otro=huella_gestor(Path.home())
                nuevos=otro.keys()-sin_programa.keys()
                cambios=sum(otro.get(k)!=v for k,v in sin_programa.items())
                print("Ensayo del gestor",n,"nuevos",len(nuevos),"cambios",cambios,
                      "sólo permiso ficticio",nuevos=={".personal"},flush=True)
                assert not cambios and (not nuevos if not n else nuevos=={".personal"})
                if n:
                    assert otro[".personal"][0]=="D"
                    print("Directorio sintético vacío · modo",oct(otro[".personal"][1]),flush=True)
                    assert not list((Path.home()/".var/app/local.pfsorter.PenguinFrameSorter/.personal").iterdir())
            return
        registro=laboratorio/"control"
        orden=["/usr/bin/strace","--kill-on-exit","-f","-qq","-s","0","-e","signal=none",
               "-e","trace=execve,execveat,socket,connect,bind,listen,accept,accept4","-o",str(registro),
               flatpak,"run","--user",*concedidas,idapp]
        p=subprocess.Popen(orden,env=valores,stdin=subprocess.DEVNULL)
        vid=esperar(env,p,aceptar)
        q=Pantalla(env,vid,laboratorio)
        try:
            if aceptar:
                pantalla_activa(q)
            else:
                comprobar_mensaje(q)
        finally:
            q.cierre()
        if aceptar and consulta:
            buscar_en_arch(env,vid,laboratorio,plano=True)
        elif aceptar:
            navegar(env,vid,datos,laboratorio,plano=True)
        cerrar(env,vid)
        if aceptar and consulta:
            aceptar_salida(env,vid,laboratorio)
        assert p.wait(timeout=45)==0
    assert sin_programa==huella_gestor(Path.home())
    print("Flatpak · caché de bibliotecas y enlace del gestor sin cambios · archivos añadidos por la aplicación 0")
    despues=mapa(origen)
    assert antes.keys()==despues.keys()
    assert antes==despues,sorted({i for k in antes for i,(a,b) in enumerate(zip(antes[k],despues[k],strict=True)) if a!=b})
    if aceptar and not consulta:
        comprobar(datos,plano=True)
    else:
        for destino in ("Copias","Catalogos"):
            assert not list((datos/destino).iterdir())
        print("Las nueve entradas de prueba siguen intactas. Sin eventos de acceso en origen, catálogo y destino.")
        print("Catálogo y destino sin archivos.")
    comprobar_red(registro,env["DISPLAY"])
    print("BLOQUEO_FLATPAK_OK" if not aceptar else "BUSQUEDA_FLATPAK_OK" if consulta else "FLATPAK_NATIVO_OK")


def comprobar_red(ruta,display):
    # The disposable guest also runs the external Flatpak package manager.
    # Include the launcher's exec and every tracee thereafter. The probes
    # above use separate launches outside this trace. No argument contents,
    # reads, writes or message buffers are requested from strace.
    assert 0<ruta.stat().st_size<1<<20
    todo=ruta.read_text("utf-8").splitlines()
    i,=[j for j,s in enumerate(todo) if 'execve("/app/bin/PenguinFrameSorter",' in s]
    tramo=todo[i:]
    assert any('execve("nucleo/bin/pfsorter-core",' in s for s in tramo)
    print("Observación externa desde la ejecución del lanzador hasta el fin de todos los procesos.")
    for operacion in ("AF_INET","AF_INET6","AF_NETLINK","AF_PACKET","bind(","listen(","accept(","accept4("):
        n=sum(operacion in s for s in tramo)
        print(operacion,n)
        assert not n
    conexiones=portal=0
    for s in tramo:
        if "socket(" in s:
            assert "AF_UNIX" in s
        if "connect(" in s and 'sun_path="/run/flatpak/bus"' in s:
            # Folder window of the desktop, through the filtered session bus.
            portal+=1
        elif "connect(" in s:
            assert "AF_UNIX" in s and ('/tmp/.X11-unix/X99"' in s or '/tmp/.X11-unix/X'+display[1:]+'"' in s)
            conexiones+=1
    assert conexiones>0 and portal<=1
    print("Conexiones solo al socket UNIX de la pantalla local",conexiones,"y al selector de carpetas del escritorio",portal)
    print("RED_FLATPAK_OK")


def ejecutar_banco():
    """Only trusted, local tools and a marked disposable deployment enter the test."""
    raiz=Path(__file__).resolve().parents[1]
    if not __debug__ or raiz!=Path.cwd() or os.getuid()!=os.geteuid() or os.getuid()==0:
        raise SystemExit(1)
    args=sys.argv[1:]
    solo_gestor=args[-1:]==["--solo-gestor"]
    if solo_gestor:
        args=args[:-1]
    consulta=args[-1:]==["--buscar"]
    if consulta:
        assert not solo_gestor
        args=args[:-1]
    if args not in ([],["--prefijo-local"]):
        raise SystemExit(1)
    sys.path[:0]=[str(raiz/d) for d in ("pruebas","util")]
    from despliegue import cotejar,lugar
    from paquetes import INICIO
    datos=lugar()
    cotejar(datos)
    # The host must provide Flatpak. Do not mount normal homes, desktop services,
    # personal bus addresses, /sys, physical devices or a display from outside.
    local=args==["--prefijo-local"]
    assert Path("/usr/local/bin/flatpak" if local else "/usr/bin/flatpak").is_file()
    base=Path("/tmp/PenguinFrameSorter")
    orden=["/usr/bin/bwrap","--unshare-all","--unshare-user","--as-pid-1","--die-with-parent",
           "--new-session","--ro-bind","/usr","/usr","--symlink","usr/lib","/lib",
           "--symlink","usr/lib64","/lib64","--symlink","usr/bin","/bin",
           "--proc","/proc","--dev","/dev","--tmpfs","/dev/shm","--tmpfs","/tmp","--tmpfs","/home",
           "--tmpfs","/run","--tmpfs","/etc","--dir","/sys","--dir","/var",
           "--symlink","../tmp","/var/tmp","--clearenv","--ro-bind",datos,"/carga"]
    # Recreate only the trusted ImageMagick link and the distribution policy.
    programa=Path("/usr/bin/import").resolve(strict=True)
    assert programa.is_relative_to("/usr/bin")
    # Debian goes through alternatives. Arch links straight to magick.
    if Path("/usr/bin/import").is_symlink() and os.readlink("/usr/bin/import")!="magick":
        assert os.readlink("/usr/bin/import")=="/etc/alternatives/import"
        orden+=["--symlink",programa,"/etc/alternatives/import"]
    for nombre in ("ImageMagick-6","ImageMagick-7"):
        reglas=Path("/etc")/nombre
        if reglas.is_dir():
            assert reglas.resolve()==reglas
            orden+=["--ro-bind",reglas,reglas]
    for nombre in ("flatpak_nativo.py","arch_grafico.py","recorrido.py","pantalla.py","ensayo.py",
                   "caso_b.py","huella_gestor.py","xorg-laboratorio.conf"):
        f=raiz/"pruebas"/nombre
        assert f.is_file() and f.resolve()==f
        orden+=["--ro-bind",f,base/"pruebas"/nombre]
    variables={"HOME":HOGAR,"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8",
               "LD_LIBRARY_PATH":"/usr/lib/x86_64-linux-gnu/blas:/usr/lib/x86_64-linux-gnu/lapack",
               "XDG_DATA_HOME":"/tmp/data","XDG_RUNTIME_DIR":"/run/build","XDG_CONFIG_HOME":"/tmp/config",
               "XDG_CACHE_HOME":"/tmp/cache","FLATPAK_USER_DIR":"/tmp/data/flatpak",
               "FLATPAK_SYSTEM_DIR":"/tmp/system","GIO_USE_VFS":"local",
               "OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","OMP_THREAD_LIMIT":"1"}
    # Optional only on a trusted build machine with preverified tools under
    # /usr/local. Never add anything to the installed application's paths.
    if local:
        variables["PATH"]="/usr/local/bin:"+variables["PATH"]
        variables["LD_LIBRARY_PATH"]="/usr/local/lib/x86_64-linux-gnu:"+variables["LD_LIBRARY_PATH"]
    for k,v in variables.items():
        orden+=["--setenv",k,v]
    assert INICIO.count("::/tmp/home:")==1
    inicio=INICIO.replace("::/tmp/home:","::"+HOGAR+":")+"""
mkdir -m 700 "$HOME"
import -version >/dev/null
tesseract --version >/dev/null
exec /usr/bin/unshare --user --map-current-user /usr/bin/python3 -I -B -u pruebas/flatpak_nativo.py --prueba
"""
    if solo_gestor:
        inicio=inicio.removesuffix("\n")+" --solo-gestor\n"
    if consulta:
        inicio=inicio.removesuffix("\n")+" --buscar\n"
    orden+=["--chdir",base,"--","/bin/bash","--noprofile","--norc","-c",inicio]
    subprocess.run(orden,check=True,env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","HOME":"/inexistente"},
                   stdin=subprocess.DEVNULL,timeout=1400)


if __name__=="__main__":
    if sys.argv[1:] in (["--prueba"],["--prueba","--solo-gestor"],["--prueba","--buscar"]):
        solo=sys.argv[-1]=="--solo-gestor"
        verificar(solo,sys.argv[-1]=="--buscar")
        if solo:
            print("GESTOR_SOLO_OK")
    else:
        ejecutar_banco()
