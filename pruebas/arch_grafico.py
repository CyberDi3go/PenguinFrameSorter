#!/usr/bin/python3
"""Entorno Arch efímero. Entrar con unshare -cmfinp --mount-proc --keep-caps.
Solo se conserva evidencia de la sesión ficticia, nunca del escritorio del usuario."""
import os,sys,ctypes as C,shutil,time,subprocess,re,contextlib
from pathlib import Path
from pantalla import pantalla

base=Path.cwd()
assert base.name=="PenguinFrameSorter" and (base/"pruebas").is_dir()
distro=next((k for k in ("debian","ubuntu") if "--"+k in sys.argv),"arch")
raiz=base/("build/"+distro+"/labfs")
app=raiz/"Aplicación de prueba"
so=base/"build/arch/root.x86_64"
lib=C.CDLL(None,use_errno=True)
def exigir(x):
    if x: raise OSError(C.get_errno(),os.strerror(C.get_errno()))
def tmp(p,tam):
    exigir(lib.mount(b"tmpfs",os.fsencode(p),b"tmpfs",6,("size="+tam+",mode=1777").encode()))
def bind(de,a):
    exigir(lib.mount(os.fsencode(de),os.fsencode(a),None,4096,None))
def entrar():
    # Todas estas operaciones ocurren en el espacio de nombres desechable del hijo.
    denegar="--denegar" in sys.argv
    if denegar:
        from aislamiento import sin_espacio
    os.unshare(os.CLONE_NEWNS)
    exigir(lib.mount(os.fsencode(raiz),os.fsencode(raiz),None,4096|16384,None))
    for p in ("proc","tmp","dev/null","dev/zero","dev/urandom","dev/random","dev/shm"):
        bind("/"+p,raiz/p)
    os.chdir(raiz)
    exigir(lib.syscall(155,b".",b"antes"))
    os.chdir("/")
    exigir(lib.umount2(b"/antes",2))
    assert os.geteuid()!=0
    p="/PenguinFrameSorter 1.0-dev/PenguinFrameSorter" if "--paquete" in sys.argv else "/Aplicación de prueba/PenguinFrameSorter"
    entorno={"DISPLAY":os.environ["DISPLAY"],"XAUTHORITY":os.environ["XAUTHORITY"],"HOME":"/home/prueba"}
    if os.environ.get("WAYLAND_DISPLAY")=="wayland-pfsorter":
        entorno.update(WAYLAND_DISPLAY="wayland-pfsorter",XDG_RUNTIME_DIR=os.environ["HOME"],XDG_SESSION_TYPE="wayland")
    if denegar:
        sin_espacio()
    os.execve(p,[p],entorno)
def cerrar(env,vid):
    x=C.CDLL("libX11.so.6")
    x.XOpenDisplay.restype=C.c_void_p
    old=dict(os.environ)
    os.environ.update(env)
    d=C.c_void_p(x.XOpenDisplay(None))
    class Mensaje(C.Structure):
        _fields_=[("tipo",C.c_int),("serial",C.c_ulong),("enviado",C.c_int),("display",C.c_void_p),("id",C.c_ulong),
                  ("protocolo",C.c_ulong),("formato",C.c_int),("datos",C.c_long*5),("resto",C.c_byte*128)]
    m=Mensaje()
    m.tipo=33
    m.display=d
    m.id=vid
    m.protocolo=x.XInternAtom(d,b"WM_PROTOCOLS",0)
    m.formato=32
    m.datos[0]=x.XInternAtom(d,b"WM_DELETE_WINDOW",0)
    x.XSendEvent(d,vid,0,0,C.byref(m))
    x.XFlush(d)
    x.XCloseDisplay(d)
    os.environ.clear()
    os.environ.update(old)

def test(carpeta,completo,wayland=False,denegar=False,menu=False,memoria=False,paquete=False,buscar=False):
    assert not buscar or paquete
    assert sum((denegar,menu,memoria,paquete))<=1
    completo=completo or denegar or menu or memoria or paquete
    # Se exige la separación previa aun para el programa de verificación.
    u=os.getuid()
    assert __debug__ and u!=0 and Path("/proc/self/uid_map").read_text().split()==[str(u),str(u),"1"]
    assert os.getpid()==1 and len(Path("/proc/net/dev").read_text().splitlines())==3
    assert "CapEff:\t000001ffffffffff" in open("/proc/self/status").read()
    assert raiz.resolve()==raiz and not os.path.ismount(raiz)
    assert distro=="arch" or not paquete
    raiz.mkdir(exist_ok=True)
    assert (carpeta/"PenguinFrameSorter").is_file() and not (carpeta/"nucleo/app/inspector.py").exists()
    if wayland:
        from wayland import pantalla_wayland as servidor
    else:
        servidor=pantalla
    tmp(raiz,"2G")
    if paquete:
        from archivo_arch import preparar_paquetes
        muestra=preparar_paquetes(base,so,raiz,carpeta)
    vigilante=contextlib.nullcontext()
    if completo:
        from recorrido import navegar,comprobar,menu_usuario,aceptar_salida
        from ensayo import no_acceso,mapa
        from caso_b import preparar
        fuente=raiz/"datos/origen"
        fuente.mkdir(parents=True)
        tmp(fuente,"60M")
        if paquete:
            shutil.copytree(muestra,raiz/"datos",dirs_exist_ok=True)
        else:
            preparar(raiz/"datos")
        exigir(lib.mount(b"tmpfs",os.fsencode(fuente),b"tmpfs",32|1|6,None))
        assert os.statvfs(fuente).f_flag & os.ST_RDONLY
        antes=mapa(fuente)
        vigilante=no_acceso([fuente/x for x in ("Familia","Familia/Fondo","Familia/Fondo/A","Familia/Fondo/A/oculta.JPG","Privado")])
        if denegar:
            vigilante=no_acceso([fuente,*fuente.rglob("*")])
        elif memoria or buscar:
            datos=raiz/"datos"
            vigilante=no_acceso([fuente/x for x in ("Familia","Familia/Fondo","Familia/Fondo/A",
                      "Familia/Fondo/A/oculta.JPG","Privado")]+[datos/"catalogo",datos/"copias"])
            estado_datos=mapa(datos)
        elif menu:
            datos=raiz/"datos"
            (datos/"catalogo/memoria.sqlite").write_bytes(os.urandom(96))
            (datos/"copias/verificada.jpeg").write_bytes(os.urandom(192))
            vigilante=no_acceso([datos,*datos.rglob("*")])
            estado_datos=mapa(datos)
    tmp("/tmp","80M")
    tmp("/dev/shm","100M")
    for p in ("proc","dev","dev/shm","tmp","usr","antes","home/prueba/.local/share/applications"):
        (raiz/p).mkdir(parents=True,exist_ok=True)
    for p in ("null","zero","urandom","random"):
        (raiz/"dev"/p).touch()
    if distro=="arch":
        for ruta in ("usr/lib","etc"):
            shutil.copytree(so/ruta,raiz/ruta,symlinks=True,ignore=shutil.ignore_patterns("ca-certificates","pki","ssl","systemd","*.a"))
        for rel in ("lib64","lib"):
            (raiz/rel).symlink_to("usr/lib")
        meta=(so/"usr/lib/os-release").read_text().splitlines()[0]
    else:
        from glibc import poblar
        meta=poblar(distro,raiz)
    if not paquete:
        shutil.copytree(carpeta,app)
    def hogar():
        return {(p.relative_to(raiz/"home"),p.lstat().st_ino,
                 None if menu and p==raiz/"home/prueba/.local/share/applications" else p.lstat().st_mtime_ns)
                 for p in (raiz/"home").rglob("*")}
    previo=hogar()
    with vigilante,servidor() as env:
        estado_tmp=lambda:{(p.relative_to("/tmp"),p.lstat().st_ino,p.lstat().st_mtime_ns) for p in Path("/tmp").rglob("*")}
        antes_tmp=estado_tmp()
        print("Archivos de la pantalla en el tmpfs de pruebas antes del arranque",sum(p.is_file() for p in Path("/tmp").rglob("*")),flush=True)
        print(meta,flush=True)
        salida=base/("build/xwayland-red.txt" if wayland else "build/x11-red.txt")
        if denegar:
            salida=base/"build/bloqueo-red.txt"
        p=subprocess.Popen(["strace","--kill-on-exit","-qq","-f","-s","0","-e","trace=socket,connect,bind,listen,accept,accept4","-o",str(salida),
              "unshare","-cmn","--keep-caps","--propagation","private","/usr/bin/python3","-B",__file__,"hijo",
              *(["--denegar"] if denegar else []),*(["--paquete"] if paquete else []),"--"+distro],env=env)
        try:
            vid=None
            for i in range(1100):
                if p.poll() is not None:
                    print("Salida anticipada del lanzador",p.returncode,flush=True)
                    break
                t=subprocess.check_output(["xwininfo","-root","-tree"],env=env).decode()
                m=re.search(r'(0x[0-9a-f]+) "Penguin Frame Sorter[^"]*Archivo local"',t)
                if denegar:
                    assert not m
                    m=re.search(r'(0x[0-9a-f]+) "Penguin Frame Sorter"[^\n]*?\s([4-6][0-9]{2})x([0-9]{2,3})[+-]',t)
                    if i%100==99 and "Penguin Frame Sorter" in t:
                        print("Geometrías de ventanas de bloqueo",re.findall(r'"Penguin Frame Sorter"[^\n]*?\s([0-9]+x[0-9]+)[+-]',t),flush=True)
                if i==140: print("Se sigue esperando la ventana",flush=True)
                if m:
                    vid=int(m[1],16)
                    break
                time.sleep(.1)
            assert vid,"No se detectó la ventana"
            # La ventana se pinta antes de validar los modelos. El distintivo
            # superior se ensancha al finalizar. Esperar esa transición visual.
            from PIL import Image
            nombre="build/arch-xwayland.png" if wayland else "build/arch-x11.png"
            if denegar:
                nombre="build/arch-bloqueo.png"
            limite=time.monotonic()+80
            while time.monotonic()<limite:
                time.sleep(.8)
                # A window title can be registered before the server maps it.
                # Wait until it is visible before requesting the first capture.
                inf=subprocess.run(["xwininfo","-id",hex(vid)],env=env,capture_output=True,timeout=5)
                if (inf.returncode or b"Map State: IsViewable" not in inf.stdout) and p.poll() is None:
                    continue
                captura=subprocess.run(["import","-window",hex(vid),str(base/nombre)],env=env,
                                       stderr=subprocess.PIPE,timeout=15)
                if captura.returncode!=0 and p.poll() is None:
                    print("Reintento de captura del laboratorio antes de comprobar el rótulo.",flush=True)
                    continue
                captura.check_returncode()
                with Image.open(base/nombre) as im:
                    if denegar:
                        assert im.width<640 and im.height>=120
                        # Detecta un diálogo pintado sin glifos por un fallo
                        # de fuentes en la rama sin espacios privados.
                        rgb=im.convert("RGB")
                        tinta=lambda cuadro:sum(min(px)>118 for px in rgb.crop(cuadro).getdata())
                        corte=round(rgb.height*.38)
                        titulo=tinta((20,10,rgb.width-20,corte))
                        cuerpo=tinta((20,corte,rgb.width-20,rgb.height-73))
                        if titulo<100 or cuerpo<450:
                            continue
                        print("Rótulo y texto visibles. Píxeles claros",titulo,cuerpo,flush=True)
                        break
                    if im.convert("RGB").getpixel((im.width-211,27))==(25,55,47):
                        break
            else:
                raise TimeoutError("Pantalla inicial sin terminar las comprobaciones")
            print("Ventana X11 nativa abierta",flush=True)
            if denegar:
                print("Se denegó unshare al programa. Solo se abrió el diálogo de bloqueo.",flush=True)
            elif menu:
                menu_usuario(env,vid,raiz,base/"build")
            elif buscar:
                from recorrido import buscar_en_arch
                buscar_en_arch(env,vid,base/"build")
            elif completo:
                navegar(env,vid,raiz,base/"build",memoria)
            cerrar(env,vid)
            if memoria or buscar:
                aceptar_salida(env,vid,base/"build")
            estado_salida=p.wait(timeout=20)
            print("Código de salida al cerrar",estado_salida,flush=True)
            assert estado_salida==0,estado_salida
            print("Cierre limpio",flush=True)
            traza=salida.read_text()
            for s in ("AF_INET","AF_INET6","AF_PACKET","AF_NETLINK","bind(","listen(","accept(","accept4("):
                print(s,traza.count(s))
                assert s not in traza,s
            for s in traza.splitlines():
                if "socket(" in s:
                    assert "AF_UNIX" in s
                if "connect(" in s:
                    assert "AF_UNIX" in s and '/tmp/.X11-unix/X'+env["DISPLAY"][1:]+'"' in s
            assert traza.count("connect(")>0
            print("Todas las conexiones son al socket UNIX del servidor gráfico local",traza.count("connect("))
            n=sum(x.is_file() for x in (raiz/"home/prueba").rglob("*"))
            print("Archivos en HOME al terminar",n)
            assert n==0 and previo==hogar()
            assert estado_tmp()==antes_tmp,estado_tmp()^antes_tmp
        finally:
            if p.poll() is None:
                p.kill()
                p.wait(timeout=10)
    if completo:
        assert not list(Path("/dev/shm").iterdir())
        assert not [x for x in Path("/tmp").rglob("*") if x.is_file()]
        assert antes==mapa(fuente)
        if denegar:
            for sub in ("catalogo","copias"):
                assert not list((raiz/"datos"/sub).iterdir())
            print("Cero eventos en todo el origen. El catálogo y el destino siguen vacíos.")
        elif menu:
            assert estado_datos==mapa(datos)
            print("Sin accesos ni cambios en catálogo, originales y copias sintéticos durante el ensayo del menú.")
        elif memoria or buscar:
            assert estado_datos==mapa(datos)
            print("Solo en memoria. Sin accesos a catálogo ni copias. Árbol idéntico al inicial.")
            if buscar:
                print("BUSQUEDA_ARCH_OK")
        else:
            assert not [x for x in (raiz/"datos/catalogo").rglob("*") if x.is_file() and x.name!="memoria.sqlite"]
            comprobar(raiz/"datos")
        print("Origen montado de solo lectura intacto. Exclusiones sin aperturas, lecturas ni cambios.")
        print("Restos en HOME, temporales de la aplicación y memoria compartida del laboratorio · 0")
if __name__=="__main__":
    if sys.argv[1]=="hijo":
        entrar()
    else:
        test(Path(sys.argv[1]),"--recorrido" in sys.argv,"--wayland" in sys.argv,
             "--denegar" in sys.argv,"--menu" in sys.argv,"--memoria" in sys.argv,"--paquete" in sys.argv,"--buscar" in sys.argv)
