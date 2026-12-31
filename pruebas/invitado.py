"""Verificador externo para un invitado desechable de QEMU. No se distribuye con PenguinFrameSorter."""
from pathlib import Path
import ctypes as C
import os,hashlib,struct,signal,time,stat,sys,select,re

if not (__debug__ and os.getuid()==1000 and os.getppid()==1 and os.uname().release in ("7.3.11-arch1-2","6.12.122+deb13-amd64")
        and Path("/ensayo/pfsorter-solo-vm").is_file() and os.environ.get("DISPLAY")==":560"
        and os.environ.get("XAUTHORITY")=="/tmp/autoridad" and Path("/proc/1/comm").read_text().strip()=="init"):
    raise SystemExit("Exclusivo de la máquina virtual de prueba")

plano=Path("/ensayo/flatpak-prueba").is_file()
assert plano or os.uname().release=="7.3.11-arch1-2"
app="/PenguinFrameSorter 1.0-dev/PenguinFrameSorter"
hogar=Path("/datos/home")
datos=hogar/"PenguinFrameSorter" if plano else Path("/datos")
origen=datos/"Originales" if plano else Path("/origen")
catalogos=datos/("Catalogos" if plano else "catalogo")
copias=datos/("Copias" if plano else "copias")

P=C.c_void_p
I=C.c_int
U=C.c_ulong
ref=C.byref
X=C.CDLL("libX11.so.6")
T=C.CDLL("libXtst.so.6")
lib=C.CDLL(None,use_errno=True)
X.XOpenDisplay.restype=P
X.XDefaultRootWindow.restype=U
X.XGetImage.restype=P
X.XGetPixel.restype=U
lib.gnu_get_libc_version.restype=C.c_char_p
class Ventana(C.Structure):
    _fields_=[("x",I),("y",I),("w",I),("h",I),("b",I),("depth",I),("visual",P),("root",U),
              ("clase",I),("bit",I),("win",I),("store",I),("planes",U),("pixel",U),
              ("under",I),("mapa",U),("montada",I),("estado",I),("resto",C.c_char*72)]
class Mensaje(C.Structure):
    _fields_=[("tipo",I),("serial",U),("enviado",I),("display",P),("id",U),("protocolo",U),
              ("formato",I),("datos",C.c_long*5),("resto",C.c_byte*128)]

def lanzar(args):
    p=os.fork()
    if not p:
        if args[0] in ("/usr/bin/flatpak","/usr/bin/strace"):
            entorno=dict(os.environ)
            for k in ("PYTHONHOME","LD_LIBRARY_PATH"):
                entorno.pop(k,None)
            os.execve(args[0],args,entorno)
        os.execv(args[0],args)
    return p

def activo(pid):
    r,w=os.waitpid(pid,os.WNOHANG)
    if r:
        raise RuntimeError("Proceso terminado al iniciar",w)

def mapa(raiz):
    sal={}
    def visitar(p):
        t=p.lstat()
        k=str(p.relative_to(raiz))
        sal[k]=(t.st_mode,t.st_uid,t.st_gid,t.st_ino,t.st_size,t.st_atime_ns,t.st_mtime_ns,t.st_ctime_ns,
                 tuple(sorted((n,os.getxattr(p,n)) for n in os.listxattr(p))))
        d=os.open(p,os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY)
        if p.is_dir():
            for n in os.listdir(d):
                visitar(p/n)
            os.close(d)
        else:
            assert p.is_file()
            with os.fdopen(d,"rb") as f:
                sal[k]+=hashlib.file_digest(f,"sha256").hexdigest(),
    visitar(raiz)
    return sal

def montar():
    assert not list(Path("/home/prueba").iterdir())
    assert not os.statvfs(copias).f_flag & os.ST_RDONLY and len(Path("/proc/net/dev").read_text().splitlines())==3
    if plano:
        assert not os.statvfs(origen).f_flag & os.ST_RDONLY
        print("Flatpak. Árbol externo ext4 de prueba, escritura permitida solo fuera del recinto en el invitado.")
    else:
        assert os.statvfs(origen).f_flag & os.ST_RDONLY
        assert Path("/etc/os-release").read_text().splitlines()[0]=='NAME="Arch Linux"'
        print("Arch Linux · glibc",lib.gnu_get_libc_version().decode(),"· usuario",os.getuid(),
              "· origen de solo lectura · catálogo y copias ext4")
    antes=mapa(origen)
    fd=lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
    assert fd>=0
    for p in ("Familia","Familia/Fondo","Familia/Fondo/A","Familia/Fondo/A/oculta.JPG","Privado","notas.txt"):
        assert lib.inotify_add_watch(fd,os.fsencode(origen/p),0xfff|0x02000000)>=0
    with open("/tmp/autoridad","xb") as f:
        f.write(b"\xff\xff")
        for a in (b"",b"560",b"MIT-MAGIC-COOKIE-1",os.urandom(16)):
            f.write(struct.pack("!H",len(a))+a)
    pid=lanzar(["/usr/bin/Xvfb",":560","-screen","0","1440x900x24","-dpi","96","-nolisten","tcp",
                   "-noreset","-auth","/tmp/autoridad","-extension","GLX"])
    ini=time.monotonic()
    while True:
        activo(pid)
        d=P(X.XOpenDisplay(b":560"))
        if d.value:
            break
        assert time.monotonic()-ini<100
        time.sleep(.5)
    print("Pantalla virtual X11 con credencial efímera")
    return d,pid,fd,antes

class Panel:
    def __init__(self,d,pid):
        self.d=d
        self.pid=pid
        self.root=U(X.XDefaultRootWindow(d))
        self.atomo=U(X.XInternAtom(d,b"_NET_WM_NAME",0))
    def estados(self):
        a,b=U(),U()
        nodos=C.POINTER(U)()
        n=C.c_uint()
        assert X.XQueryTree(self.d,self.root,ref(a),ref(b),ref(nodos),ref(n))
        r=[]
        try:
            for i in range(n.value-1,-1,-1):
                v=U(nodos[i])
                z=Ventana()
                if not X.XGetWindowAttributes(self.d,v,ref(z)) or z.estado!=2 or z.w<100:
                    continue
                tipo,lon,falta=U(),U(),U()
                fmt=I()
                cadena=P()
                X.XGetWindowProperty(self.d,v,self.atomo,0,160,0,U(0),ref(tipo),ref(fmt),ref(lon),ref(falta),ref(cadena))
                k=""
                if cadena.value:
                    k=C.string_at(cadena,min(lon.value,500)).decode("utf-8","replace")
                    X.XFree(cadena)
                if k:
                    r.append((k,v,z))
        finally:
            X.XFree(nodos)
        return r
    def ventana(self,k=None,limite=150):
        ini=time.monotonic()
        aviso=180
        while True:
            activo(self.pid)
            estados=self.estados()
            for s,v,z in estados:
                if ((s.startswith("Penguin Frame Sorter") and "Archivo local" in s and len(estados)==1) if not k else s==k):
                    self.z=z
                    self.vid=v
                    X.XSetInputFocus(self.d,v,2,0)
                    X.XSync(self.d,0)
                    print("Ventana",s,z.w,z.h,flush=True)
                    time.sleep(1)
                    return
            # With emulated CPUs the confirmation may still be closing on
            # the first refresh. Its title also appears on error dialogs.
            if plano and not k and time.monotonic()-ini>15 and any(
                    "Access blocked" in s or s=="Penguin Frame Sorter" for s,v,z in estados):
                print("Tamaños de vistas aún presentes",[(z.w,z.h) for s,v,z in estados])
                raise RuntimeError("Diálogo persistente en el paquete")
            if plano and not k and time.monotonic()-ini>aviso:
                print("Esperando ventana en CPU emulada",int(time.monotonic()-ini),"s")
                aviso+=180
            if time.monotonic()-ini>limite:
                print("Se esperó",k,"· vistas",[(s,z.w,z.h) for s,v,z in estados])
                raise TimeoutError("Ventana")
            time.sleep(.4)
    def clic(self,x,y):
        if x<0:x+=self.z.w
        if y<0:y+=self.z.h
        assert 0<=x<self.z.w and 0<=y<self.z.h
        assert T.XTestFakeMotionEvent(self.d,0,x+self.z.x,y+self.z.y,0)
        for k in (1,0):
            assert T.XTestFakeButtonEvent(self.d,1,k,30)
        X.XSync(self.d,0)
        time.sleep(.5)
    def tecla(self,c,acciones=(1,0)):
        k=X.XKeysymToKeycode(self.d,ord(c) if len(c)==1 else X.XStringToKeysym(c.encode()))
        assert k
        for a in acciones:
            assert T.XTestFakeKeyEvent(self.d,k,a,18)
        X.XSync(self.d,0)
    def editar(self,x,y,cadena):
        assert cadena in ("/origen","/datos/catalogo","/datos/copias")
        self.clic(x,y)
        self.tecla("Control_L",[1])
        self.tecla("a")
        self.tecla("Control_L",[0])
        for c in cadena:
            self.tecla(c)
        time.sleep(.6)
    def pixel(self,x,y):
        im=P(X.XGetImage(self.d,self.vid,x,y,1,1,U(0xffffffff),2))
        assert im.value
        p=X.XGetPixel(im,0,0)
        X.XDestroyImage(im)
        return (p>>16)&255,(p>>8)&255,p&255
    def esperar_accion(self):
        # La primera aparición en X no implica que Qt haya pintado o
        # habilitado el botón. Esperar al estado visual, sin tocar la app.
        inicio=time.monotonic()
        while time.monotonic()-inicio<150:
            activo(self.pid)
            r,g,b=self.pixel(self.z.w-35,self.z.h-42)
            if g>180 and r<160 and b>150:
                return
            time.sleep(.5)
        raise TimeoutError("Acción todavía inactiva")
    def elegir_origen(self):
        self.clic(779,371)
        self.ventana("Penguin Frame Sorter  ·  Elegir carpeta de origen")
        # Se espera a que el control de navegación sea visible, incluso
        # bajo emulación muy lenta. Reintento solo sobre la ruta sintética.
        inicio=time.monotonic()
        # Up is disabled until the first explicit listing. Watch Open instead.
        while self.pixel(self.z.w-40,70)!=(37,49,58):
            activo(self.pid)
            assert time.monotonic()-inicio<150
            time.sleep(.5)
        for _ in range(3):
            self.editar(212,76,"/origen")
            self.clic(-55,76)
            inicio=time.monotonic()
            while time.monotonic()-inicio<24:
                activo(self.pid)
                r,g,b=self.pixel(self.z.w-35,self.z.h-42)
                if g>180 and r<160 and b>150:
                    self.clic(-66,-41)
                    self.ventana()
                    return
                time.sleep(.5)
        raise TimeoutError("Carpeta sintética no disponible en el selector")
    def avance(self):
        # Observador externo. Solo colores de la barra y totales de recursos,
        # sin leer ni imprimir el contenido o los argumentos de otro proceso.
        n=self.z.w-336
        im=P(X.XGetImage(self.d,self.vid,292,280,n,90,U(0xffffffff),2))
        assert im.value
        try:
            limites=[]
            for y in range(0,90,4):
                pix=[X.XGetPixel(im,x,y)&0xffffff for x in range(0,n,20)]
                if sum(p in (0x78daba,0x0b141a) for p in pix)>len(pix)*.9:
                    limites.append(round(100*pix.count(0x78daba)/len(pix)))
            progreso=str(max(limites))+" %" if limites else "sin barra"
        finally:
            X.XDestroyImage(im)
        cpu=0
        rss=0
        activos=0
        ocupados=[]
        for archivo in Path("/proc").glob("[0-9]*/stat"):
            try:
                v=archivo.read_bytes().rsplit(b") ",1)[1].split()
                if int(v[21])>0:
                    activos+=1
                    rss+=int(v[21])
                    cpu+=int(v[11])+int(v[12])
                    segundos=(int(v[11])+int(v[12]))//os.sysconf("SC_CLK_TCK")
                    if segundos>=2:
                        ocupados.append((int(archivo.parent.name),v[0].decode(),segundos,int(v[21])//256))
            except (OSError,ValueError,IndexError):
                continue
        print("Barra aproximada",progreso,"· procesos con memoria",activos,
          "· suma RSS MiB",rss//256,"· CPU acumulada s",cpu//os.sysconf("SC_CLK_TCK"))
        print("Procesos con al menos dos segundos de CPU (pid, estado, CPU, RSS MiB)",sorted(ocupados))
    def salida(self):
        m=Mensaje()
        m.tipo=33
        m.display=self.d.value
        m.id=self.vid.value
        m.protocolo=X.XInternAtom(self.d,b"WM_PROTOCOLS",0)
        m.formato=32
        m.datos[0]=X.XInternAtom(self.d,b"WM_DELETE_WINDOW",0)
        assert X.XSendEvent(self.d,self.vid,0,0,ref(m))
        X.XFlush(self.d)
        # Observe exit separately from the copy and network checks. Preserve
        # both findings even if one of the checks fails. A failed exit is fatal.
        _,estado=os.waitpid(self.pid,0)
        return os.waitstatus_to_exitcode(estado)
    def actuar(self):
        # A software CPU under concurrent rebuilds can take over 20 minutes
        # to verify the runtime. Only the external startup observer waits.
        self.ventana(limite=3000 if plano else 900)
        inicio=time.monotonic()
        while self.pixel(self.z.w-211,27)!=(25,55,47):
            activo(self.pid)
            assert time.monotonic()-inicio<600
            time.sleep(1)
        if not plano:
            self.elegir_origen()
            self.editar(393,469,"/datos/catalogo")
        self.clic(250,-41)
        self.esperar_accion()
        self.clic(-80,-41)
        ini=time.monotonic()
        while not (catalogos/"Catalogo PenguinFrameSorter/memoria.sqlite").exists():
            activo(self.pid)
            if time.monotonic()-ini>90:
                raise TimeoutError("Creación del catálogo")
            time.sleep(.5)
        print("Origen y catálogo seleccionados")
        time.sleep(6)
        self.clic(375,295)
        self.tecla("Control_L",[1])
        self.clic(376,358)
        self.tecla("Control_L",[0])
        self.clic(330,-264)
        time.sleep(1)
        self.clic(-80,-41)
        self.ventana("Penguin Frame Sorter")
        print("Solicitud de análisis desde la interfaz, dos exclusiones")
        self.esperar_accion()
        self.clic(-61,-42)
        self.ventana()
        ini=time.monotonic()
        informe=30
        while True:
            activo(self.pid)
            r,g,b=self.pixel(self.z.w-25,24)
            if g>180 and r<160 and b>150:
                break
            dt=time.monotonic()-ini
            if dt>informe:
                print("Análisis en curso en CPU emulada",int(dt),"s")
                self.avance()
                informe+=60
                if len(self.estados())>1:
                    raise RuntimeError("Aviso durante el análisis")
            if dt>3600:
                raise TimeoutError("Tiempo del invitado")
            time.sleep(1)
        print("Análisis concluido")
        self.clic(-87,27)
        self.ventana("Penguin Frame Sorter  ·  Exportar copias")
        self.esperar_accion()
        if not plano:
            self.editar(157,152,"/datos/copias")
        self.clic(33,278)
        self.clic(-62,-42)
        self.ventana("Confirmación de copias",limite=160)
        assert not list(copias.iterdir())
        print("Simulación sin escritura en el destino")
        self.clic(31,-85)
        self.esperar_accion()
        self.clic(-71,-42)
        self.ventana("Penguin Frame Sorter",limite=250)
        self.esperar_accion()
        self.clic(-65,-42)
        self.ventana()
        return self.salida()

def comprobar(fd,antes):
    assert not select.select([fd],[],[],0)[0]
    os.close(fd)
    assert antes==mapa(origen)
    destino=[p for p in copias.rglob("*") if p.is_file()]
    assert len([p for p in destino if p.suffix==".jsonl"])==1
    salidas=[p for p in destino if p.suffix!=".jsonl"]
    assert len(salidas)==7 and sum("Repetidas" in p.parts for p in salidas)==3
    assert all("Privadas" in p.parts for p in salidas if p.suffix==".mov")
    print("Rutas en carpetas de fallo de análisis",sum("No se pudo analizar" in p.parts for p in salidas))
    if not plano and not Path("/PenguinFrameSorter 1.0-dev/modelos").exists():
        assert all("Privadas" in p.parts for p in salidas)
        assert sum("No se pudo analizar" in p.parts for p in salidas)==4
        print("Sin modelos. Los cuatro contenidos sin análisis se guardan bajo protección con sus tres copias adicionales.")
    incluidos=[origen/k for k in antes if (origen/k).is_file() and not k.startswith("Familia/") and not k.endswith(".txt")]
    def firma(p):
        z=mapa(p)["."]
        return p.name,z[-1],z[4],z[5],z[6]
    assert sorted(map(firma,incluidos))==sorted(map(firma,salidas))
    assert [p.name for p in catalogos.rglob("*") if p.is_file()]==["memoria.sqlite"]
    assert not list(Path("/home/prueba").iterdir()) and not list(Path("/dev/shm").iterdir())
    print("B · 7 medios, 4 principales, 3 adicionales. 7/7 nombres, tamaño, SHA-256, atime y mtime.")
    print("Origen intacto. Exclusiones y documento con cero eventos.")
    if plano:
        privados=hogar/".var/app/local.pfsorter.PenguinFrameSorter"
        elementos=list(privados.rglob("*"))
        assert not any(p.is_symlink() or not p.is_dir() for p in elementos)
        print("Flatpak · directorios de la plataforma",len(elementos),"· archivos en la carpeta privada al cerrar 0")
    else:
        print("HOME y memoria compartida vacíos.")

def comprobar_red(ruta):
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
    conexiones=0
    for s in tramo:
        if "socket(" in s:
            assert "AF_UNIX" in s
        if "connect(" in s:
            assert "AF_UNIX" in s and re.search(r'/tmp/\.X11-unix/X(?:99|560)"',s)
            conexiones+=1
    assert conexiones>0
    print("Conexiones solo al socket UNIX de la pantalla local",conexiones)
    print("RED_FLATPAK_OK")

d,x,fd,antes=montar()
temp=lambda:{str(p):p.lstat().st_mtime_ns for p in Path("/tmp").rglob("*")}
inicial=temp()
orden=[app]
observar=plano and Path("/ensayo/observar-red").is_file()
if plano:
    nombre="local.pfsorter.PenguinFrameSorter//1.0-dev"
    principal=["/usr/bin/flatpak","run","--user"]
    sonda=principal+["--no-a11y-bus","--no-session-bus","--no-documents-portal",
                    "--app-path=/datos/evaluacion","--command=testigo"]
    pre=lanzar(sonda+[nombre])
    assert os.waitpid(pre,0)[1]==0
    for extra in ("--share=network","--filesystem=~/PenguinFrameSorter/Originales:rw","--filesystem=~/Extra:ro",
                  "--persist=.personal","--talk-name=org.example.Prueba","--env=ESCENARIO=desechable"):
        pre=lanzar(sonda+[extra,nombre,"negativo"])
        assert os.waitpid(pre,0)[1]==0
    print("Flatpak. Red, escritura en el origen y acceso a otra carpeta rechazados.")
    print("Flatpak. Persistencia, política de bus de sesión y entorno adicionales rechazados.")
    # Real uninstrumented launch from the private installation. No --app-path,
    # no --command and no extra flags. Network unavailable to the entire guest.
    orden=principal+[nombre]
    if observar:
        registro=Path("/datos/run/traza-de-prueba")
        assert not registro.exists() and not registro.is_symlink()
        orden=["/usr/bin/strace","--kill-on-exit","-f","-qq","-s","0","-e","signal=none",
               "-e","trace=execve,execveat,socket,connect,bind,listen,accept,accept4,exit_group,exit,wait4,waitid,kill,tgkill","-o",str(registro)]+orden
p=Panel(d,lanzar(orden))
estado_salida=p.actuar()
print("Código de salida al cerrar",estado_salida,flush=True)
if estado_salida and observar:
    # Only numeric exit statuses of the disposable process tree. Never
    # include strace text, process arguments, paths or media contents.
    assert 0<registro.stat().st_size<1<<20
    codigos=re.findall(r"exit_group\((-?[0-9]{1,10})\)",registro.read_text("utf-8"))
    print("Códigos de procesos del ensayo",sorted((int(n),codigos.count(n)) for n in set(codigos)),flush=True)
    # Summarize the return codes reaped by the core only. Never copy syscall
    # arguments or records from the guest. Also include signal numbers.
    lineas=registro.read_text("utf-8").splitlines()
    principal,=[s.split()[0] for s in lineas if 'execve("nucleo/bin/pfsorter-core",' in s]
    assert principal.isdecimal()
    fallos=[]
    for linea in lineas:
        if not linea.startswith(principal+" "):
            continue
        if "WEXITSTATUS(s)" in linea:
            st,=re.findall(r"WEXITSTATUS\(s\) == (\d{1,5})",linea)
            fallos.append(int(st))
        elif "WTERMSIG(s)" in linea:
            sig,=re.findall(r"WTERMSIG\(s\) == (SIG[A-Z0-9]{2,9})",linea)
            fallos.append(-int(getattr(signal,sig)))
    print("Estados de hijos recogidos por el supervisor",fallos[-16:],flush=True)
    fatales=re.findall(r"killed by (SIG[A-Z0-9]{2,9})","\n".join(lineas))
    print("Señales fatales observadas",sorted(-int(getattr(signal,s)) for s in fatales)[-24:],flush=True)
comprobar(fd,antes)
if observar:
    comprobar_red(registro)
assert inicial==temp()
assert estado_salida==0,estado_salida
print("Sin restos en temporales. Cierre del ejecutable sin instrumentar.")
X.XCloseDisplay(d)
os.kill(x,signal.SIGTERM)
os.waitpid(x,0)
