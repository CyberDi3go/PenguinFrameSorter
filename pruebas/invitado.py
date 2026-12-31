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
datos=hogar/"Muestra local" if plano else Path("/datos")
origen=datos/"Álbum de ensayo" if plano else Path("/origen")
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
    for p in ("Lote","Lote/Fondo","Lote/Fondo/A","Lote/Fondo/A/oculta.JPG","Reserva","notas.txt"):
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
    def estados(self,esperada=None):
        # Only the disposable Xvfb guest. A Qt dialog can disappear between
        # XQueryTree and XGetWindowAttributes (BadWindow, request 3). Read
        # the list and focus the selected window as one X11 transaction.
        # Release immediately, before any wait or simulated input. Keep the
        # default Xlib error handler so every unexpected failure is fatal.
        X.XGrabServer(self.d)
        try:
            vistas=self._consultar()
            if esperada is not None:
                for s,v,z in vistas:
                    if esperada(s,len(vistas)):
                        X.XSetInputFocus(self.d,v,2,0)
                        break
            return vistas
        finally:
            X.XUngrabServer(self.d)
            X.XSync(self.d,0)

    def _consultar(self):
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
            def elegida(titulo,cantidad):
                if k:
                    return titulo==k
                return titulo.startswith("Penguin Frame Sorter") and "Archivo local" in titulo and cantidad==1
            estados=self.estados(elegida)
            for s,v,z in estados:
                if elegida(s,len(estados)):
                    self.z=z
                    self.vid=v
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
        assert cadena in ("/origen","/datos/catalogo","/datos/copias","playa","edificio")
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
    def salida(self,confirmar=False):
        m=Mensaje()
        m.tipo=33
        m.display=self.d.value
        m.id=self.vid.value
        m.protocolo=X.XInternAtom(self.d,b"WM_PROTOCOLS",0)
        m.formato=32
        m.datos[0]=X.XInternAtom(self.d,b"WM_DELETE_WINDOW",0)
        assert X.XSendEvent(self.d,self.vid,0,0,ref(m))
        X.XFlush(self.d)
        if confirmar:
            self.ventana("Penguin Frame Sorter")
            self.esperar_accion()
            self.clic(-60,-40)
        # Observe exit separately from the copy and network checks. Preserve
        # both findings even if one of the checks fails. A failed exit is fatal.
        limite=time.monotonic()+300
        while time.monotonic()<limite:
            terminado,estado=os.waitpid(self.pid,os.WNOHANG)
            if terminado:
                return os.waitstatus_to_exitcode(estado)
            time.sleep(.5)
        raise TimeoutError("La ventana no completó el cierre en el invitado")
    def iniciar(self):
        # A software CPU under concurrent rebuilds can take over 20 minutes
        # to verify the runtime. Only the external startup observer waits.
        self.ventana(limite=3000 if plano else 900)
        inicio=time.monotonic()
        while self.pixel(self.z.w-211,27)!=(25,55,47):
            activo(self.pid)
            assert time.monotonic()-inicio<600
            time.sleep(1)
    def hasta(self,motivo,condicion,segundos=150):
        ini=time.monotonic()
        aviso=180
        while True:
            activo(self.pid)
            if condicion():
                return
            t=time.monotonic()-ini
            if t>segundos:
                raise TimeoutError(motivo)
            if t>aviso:
                print("Esperando la búsqueda en CPU emulada",int(t),"s",flush=True)
                aviso+=180
            time.sleep(1)
    def finalizada(self):
        # The pause button is disabled both during preparation and after
        # completion. Check it together with the spans of the final Spanish
        # status line (five images, two videos) on this fixed test display.
        # Only the synthetic status label is sampled. Do not retain pixels.
        if self.pixel(926,91)!=(27,34,40):
            return False
        im=P(X.XGetImage(self.d,self.vid,241,185,280,19,U(0xffffffff),2))
        assert im.value
        grupos=[]
        try:
            for x in range(280):
                if any(((X.XGetPixel(im,x,y)>>8)&255)>150 for y in range(19)):
                    if not grupos or grupos[-1][1]+4<x:
                        grupos.append([x,x])
                    grupos[-1][1]=x
        finally:
            X.XDestroyImage(im)
        esperado=((1,68),(82,83),(99,104),(110,142),(157,158),(174,179),(185,227))
        return len(grupos)==len(esperado) and all(abs(x-a)<=2 and abs(y-b)<=2
            for (x,y),(a,b) in zip(grupos,esperado))
    def buscar(self):
        assert plano
        self.iniciar()
        assert (self.z.w,self.z.h)==(1340,855)
        self.clic(115,139)
        self.editar(364,343,"playa")
        self.clic(250,-41)
        self.esperar_accion()
        self.clic(-80,-41)
        self.esperar_accion()
        self.clic(375,295)
        self.tecla("Control_L",[1])
        self.clic(376,358)
        self.tecla("Control_L",[0])
        def dos(x,rgb):
            return [self.pixel(x,y)==rgb for y in (296,328,360)]==[True,False,True]
        self.hasta("Selección de dos carpetas",lambda:dos(800,(35,80,70)))
        self.clic(330,548)
        self.hasta("Dos exclusiones",lambda:dos(309,(118,223,188)))
        self.clic(-80,-41)
        self.ventana("Penguin Frame Sorter")
        self.esperar_accion()
        self.clic(-61,-42)
        self.ventana()
        print("Búsqueda en origen de solo lectura con dos exclusiones",flush=True)
        self.hasta("Fin del análisis visual",self.finalizada,3600)
        self.clic(1030,195)
        def tarjetas():
            return sum(self.pixel(x,y)==(37,49,58) for x in (259,532,804,1078) for y in (263,530))
        self.hasta("Primera página protegida",lambda:tarjetas()==7)
        print("Primer tema · siete tarjetas ocultas",flush=True)
        self.editar(343,148,"edificio")
        self.hasta("Cambio de tema",lambda:tarjetas()==0 and self.pixel(1261,138)==(121,223,189))
        self.tecla("Return")
        def segunda():
            if len(self.estados())!=1:
                raise RuntimeError("Aviso al cambiar de tema")
            return tarjetas()==7 and self.finalizada()
        try:
            self.hasta("Segunda página protegida",segunda,600)
        except (RuntimeError,TimeoutError):
            print("Segundo tema · tarjetas protegidas",tarjetas(),"fin",self.finalizada(),
                  "vistas",[(z.w,z.h) for s,v,z in self.estados()],flush=True)
            raise
        print("Segundo tema · siete tarjetas ocultas",flush=True)
        return self.salida(confirmar=True)
    def guardar_resumen(self):
        # The preview must not write. The explicit save must produce exactly
        # one report, without media paths, notebook fields or free text.
        salida=catalogos/"Informes PenguinFrameSorter"
        assert not salida.exists()
        self.tecla("Control_L",[1])
        self.tecla("i")
        self.tecla("Control_L",[0])
        self.ventana("Resumen local")
        assert not salida.exists()
        self.esperar_accion()
        self.clic(-71,-38)
        self.ventana("Penguin Frame Sorter")
        self.esperar_accion()
        self.clic(-65,-42)
        self.ventana()
        archivo=salida/"PenguinFrameSorter-001.txt"
        assert list(salida.iterdir())==[archivo]
        assert stat.S_IMODE(salida.stat().st_mode)==0o700 and not salida.is_symlink()
        t=archivo.lstat()
        assert stat.S_ISREG(t.st_mode) and stat.S_IMODE(t.st_mode)==0o600 and t.st_nlink==1 and 0<t.st_size<4096
        s=archivo.read_text("utf-8")
        assert s.startswith("Penguin Frame Sorter 1.0.1  /  Resumen local\n")
        assert "Catálogo · Análisis · Finalizada" in s and "Medios encontrados · 5–9" in s
        assert "Fotos encontradas · 5–9" in s and "Vídeos encontrados · 1–4" in s
        assert all(m not in s for m in (str(origen),str(catalogos),str(copias),"Álbum de ensayo","memoria.sqlite","/datos/"))
        assert not re.search(r"[0-9a-f]{24}|\.[a-zA-Z]{2,5}\b",s)
        print("RESUMEN_INSTALADO_OK · Vista previa, guardado privado y contenido acotado.",flush=True)
        return archivo.read_bytes()
    def actuar(self):
        self.iniciar()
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
        if plano:
            self.guardado=self.guardar_resumen()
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
    assert len(salidas)==7 and sum("Repetidas apartadas" in p.parts for p in salidas)==3
    assert all("Privadas" in p.parts for p in salidas if p.suffix==".mov")
    print("Rutas en carpetas de fallo de análisis",sum("No se pudo analizar" in p.parts for p in salidas))
    if not plano and not Path("/PenguinFrameSorter 1.0-dev/modelos").exists():
        assert all("Privadas" in p.parts for p in salidas)
        assert sum("No se pudo analizar" in p.parts for p in salidas)==4
        print("Sin modelos. Los cuatro contenidos sin análisis se guardan bajo protección con sus tres copias adicionales.")
    incluidos=[origen/k for k in antes if (origen/k).is_file() and not k.startswith("Lote/") and not k.endswith(".txt")]
    def firma(p):
        z=mapa(p)["."]
        return p.name,z[-1],z[4],z[5],z[6]
    assert sorted(map(firma,incluidos))==sorted(map(firma,salidas))
    archivos={"Catalogo PenguinFrameSorter/memoria.sqlite"}
    if plano:
        archivos.add("Informes PenguinFrameSorter/PenguinFrameSorter-001.txt")
    assert {str(p.relative_to(catalogos)) for p in catalogos.rglob("*") if p.is_file()}==archivos
    assert not list(Path("/home/prueba").iterdir()) and not list(Path("/dev/shm").iterdir())
    print("B · 7 medios, 4 principales, 3 adicionales. 7/7 nombres, tamaño, SHA-256, atime y mtime.")
    print("Origen intacto. Exclusiones y documento con cero eventos.")
    if plano:
        al_cerrar=huella_gestor(hogar)
        assert al_cerrar==sin_programa
        print("Flatpak · directorios de la plataforma",sum(v[0]=="D" for v in al_cerrar.values()),
              "· caché de bibliotecas y enlace del gestor sin cambios · archivos añadidos por la aplicación 0")
    else:
        print("HOME y memoria compartida vacíos.")

def vigilar_lectura(antes):
    visto=lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
    assert visto>=0
    medios=set()
    for nombre_relativo,datos in antes.items():
        if stat.S_ISREG(datos[0]) and not nombre_relativo.startswith("Lote/") and nombre_relativo!="notas.txt":
            n=lib.inotify_add_watch(visto,os.fsencode(origen/nombre_relativo),0xfff|0x02000000)
            assert n>0
            medios.add(n)
    assert len(medios)==7
    for p in (catalogos,copias):
        n=lib.inotify_add_watch(visto,os.fsencode(p),0xfff|0x02000000)
        assert n>0 and n not in medios
    return visto,medios

def verificar_busqueda(fd,antes,visto,medios):
    assert not select.select([fd],[],[],0)[0]
    os.close(fd)
    leidos=set()
    abiertos=set()
    while select.select([visto],[],[],0)[0]:
        datos=os.read(visto,65536)
        pos=0
        while pos<len(datos):
            n,mascara,_,largo=struct.unpack_from("=iIII",datos,pos)
            assert n in medios and not mascara&~0x31 and largo==0
            if mascara&1:
                leidos.add(n)
            if mascara&32:
                abiertos.add(n)
            pos+=16+largo
        assert pos==len(datos)
    os.close(visto)
    assert abiertos==leidos==medios
    assert antes==mapa(origen)
    assert not list(catalogos.iterdir()) and not list(copias.iterdir())
    assert not list(Path("/home/prueba").iterdir()) and not list(Path("/dev/shm").iterdir())
    assert huella_gestor(hogar)==sin_programa
    print("Siete medios abiertos y leídos · cero eventos en exclusiones, documento, catálogo y destino.")
    print("Origen intacto. Memoria compartida vacía y archivos de la plataforma sin cambios.")
    print("CONSULTA_FLATPAK_OK")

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
    conexiones=portal=0
    for s in tramo:
        if "socket(" in s:
            assert "AF_UNIX" in s
        if "connect(" in s and 'sun_path="/run/flatpak/bus"' in s:
            # Folder window of the desktop, through the filtered session bus.
            portal+=1
        elif "connect(" in s:
            assert "AF_UNIX" in s and re.search(r'/tmp/\.X11-unix/X(?:99|560)"',s)
            conexiones+=1
    assert conexiones>0 and portal<=1
    print("Conexiones solo al socket UNIX de la pantalla local",conexiones,"y al selector de carpetas del escritorio",portal)
    print("RED_FLATPAK_OK")

def perfil_intacto():
    """Never allow QA controls or the program to change the normal baseline."""
    actual=huella_gestor(hogar)
    temporal=temp()
    if actual!=sin_programa or temporal!=inicial:
        for etiqueta,base,final in (("gestor",sin_programa,actual),("temporales",inicial,temporal)):
            print("Diferencias en",etiqueta,"· nuevos",len(final.keys()-base.keys()),
                  "· ausentes",len(base.keys()-final.keys()),
                  "· alterados",sum(base[k]!=final[k] for k in base.keys()&final.keys()),flush=True)
    assert actual==sin_programa and temporal==inicial

def persistencia_sintetica(principal,sonda,nombre,antes):
    """Flatpak itself materializes --persist before any executable runs.
    Isolate this negative control AFTER every normal-profile assertion.
    El permiso ficticio se prueba al final, sin modificar la referencia.
    """
    perfil_intacto()
    flag="--persist=.personal"
    assert ".personal" not in sin_programa
    destinos=(mapa(catalogos),mapa(copias))
    alerta=lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
    assert alerta>=0
    try:
        n=0
        for ruta,t in antes.items():
            if stat.S_ISREG(t[0]) or ruta in ("Lote","Lote/Fondo","Lote/Fondo/A","Reserva"):
                assert lib.inotify_add_watch(alerta,os.fsencode(origen/ruta),0xfff|0x02000000)>=0
                n+=1
        assert n==13
        pre=lanzar(principal+[flag,"--command=/usr/bin/true",nombre])
        assert os.waitpid(pre,0)[1]==0
        gestor=huella_gestor(hogar)
        tipo,modo=gestor[".personal"]
        assert tipo=="D" and stat.S_ISDIR(modo) and stat.S_IMODE(modo) in (0o700,0o750,0o755)
        assert gestor=={**sin_programa,".personal":(tipo,modo)} and temp()==inicial
        print("Gestor con permiso ficticio y sin aplicación · un directorio vacío añadido.",flush=True)
        pre=lanzar(sonda+[flag,nombre,"negativo"])
        assert os.waitpid(pre,0)[1]==0
        assert huella_gestor(hogar)==gestor and temp()==inicial
        assert not select.select([alerta],[],[],0)[0]
    finally:
        os.close(alerta)
    assert mapa(origen)==antes and destinos==(mapa(catalogos),mapa(copias))
    print("Flatpak. Persistencia, política de bus de sesión y entorno adicionales rechazados.")
    print("GESTOR_PERSISTENCIA_OK")

def inicios_sin_analisis(d,principal,permisos,nombre,antes):
    """Cold entry, read-only and catalog grants. No analysis, no selected library."""
    assert plano and len(permisos)==3
    for cantidad in range(3):
        alerta=lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
        assert alerta>=0
        try:
            n=0
            for nombre_relativo,datos in antes.items():
                if stat.S_ISREG(datos[0]):
                    assert lib.inotify_add_watch(alerta,os.fsencode(origen/nombre_relativo),0xfff|0x02000000)>=0
                    n+=1
            assert n==9
            p=Panel(d,lanzar(principal+permisos[:cantidad]+[nombre]))
            p.iniciar()
            # Checking the disposable-material box alone cannot open a library.
            p.clic(250,-41)
            if cantidad:
                p.esperar_accion()
            else:
                time.sleep(2)
                r,g,b=p.pixel(p.z.w-35,p.z.h-42)
                assert not (g>180 and r<160 and b>150)
            assert p.salida()==0
            assert not select.select([alerta],[],[],0)[0]
            assert not list(catalogos.iterdir()) and not list(copias.iterdir())
            perfil_intacto()
            print("Inicio y cierre sin análisis con",cantidad,
                  "rutas · cero eventos sobre nueve archivos · catálogo y destino vacíos.",flush=True)
        finally:
            os.close(alerta)
    print("INICIOS_FLATPAK_OK")

d,x,fd,antes=montar()
temp=lambda:{str(p):p.lstat().st_mtime_ns for p in Path("/tmp").rglob("*")}
inicial=temp()
orden=[app]
observar=plano and Path("/ensayo/observar-red").is_file()
consulta=plano and Path("/ensayo/consulta-lectura").is_file()
assert not consulta or observar
if plano:
    sys.path.insert(0,"/ensayo")
    from huella_gestor import huella_gestor
    nombre="local.pfsorter.PenguinFrameSorter//1.0"
    principal=["/usr/bin/flatpak","run","--user"]
    # Independent runtime baseline. This invokes only the verified platform's
    # /usr/bin/true before the application or any evaluation sidecar starts.
    pre=lanzar(principal+["--command=/usr/bin/true",nombre])
    assert os.waitpid(pre,0)[1]==0
    sin_programa=huella_gestor(hogar)
    print("Flatpak · caché de bibliotecas presente antes de ejecutar la aplicación.")
    sonda=principal+["--no-a11y-bus","--no-session-bus","--no-documents-portal",
                    "--app-path=/datos/evaluacion","--command=testigo"]
    permisos=["--filesystem=~/Muestra local/Álbum de ensayo:ro",
              "--filesystem=/datos/home/Muestra local/Catalogos","--filesystem=~/Muestra local/Copias"]
    for i,modo in enumerate(("vacio","lectura","catalogo")):
        pre=lanzar(sonda+permisos[:i]+[nombre,modo])
        assert os.waitpid(pre,0)[1]==0
    sonda+=permisos
    pre=lanzar(sonda+[nombre])
    assert os.waitpid(pre,0)[1]==0
    for extra in ("--share=network","--filesystem=~/Muestra local/Álbum de ensayo:rw","--filesystem=~/Extra:ro",
                  "--talk-name=org.example.Prueba","--env=ESCENARIO=desechable"):
        pre=lanzar(sonda+[extra,nombre,"negativo"])
        assert os.waitpid(pre,0)[1]==0
    print("Flatpak. Red, escritura en el origen y acceso a otra carpeta rechazados.")
    perfil_intacto()
    if Path("/ensayo/inicios-sin-analisis").is_file():
        inicios_sin_analisis(d,principal,permisos,nombre,antes)
    # No --command or --app-path. Network unavailable to the entire guest.
    orden=principal+(permisos[:1] if consulta else permisos)+[nombre]
    if consulta:
        visto,medios=vigilar_lectura(antes)
    if observar:
        registro=Path("/datos/run/traza-de-prueba")
        assert not registro.exists() and not registro.is_symlink()
        orden=["/usr/bin/strace","--kill-on-exit","-f","-qq","-s","0","-e","signal=none",
               "-e","trace=execve,execveat,socket,connect,bind,listen,accept,accept4,exit_group,exit,wait4,waitid,kill,tgkill","-o",str(registro)]+orden
p=Panel(d,lanzar(orden))
estado_salida=p.buscar() if consulta else p.actuar()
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
if consulta:
    verificar_busqueda(fd,antes,visto,medios)
else:
    comprobar(fd,antes)
if observar:
    comprobar_red(registro)
assert inicial==temp()
assert estado_salida==0,estado_salida
print("Sin restos en temporales. Cierre del ejecutable sin instrumentar.")
if plano:
    persistencia_sintetica(principal,sonda,nombre,antes)
X.XCloseDisplay(d)
os.kill(x,signal.SIGTERM)
os.waitpid(x,0)
