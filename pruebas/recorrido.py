"""Maneja la aplicación instalada como lo haría una persona, en una pantalla X desechable.

Real X11 clicks and keys on the shipped program, which carries no test hooks.
Buttons are found by reading the synthetic screen with the system Tesseract.
"""
import ctypes as C
import io,os,re,subprocess,time
from pathlib import Path
from PIL import Image,ImageOps
from caso_b import datos

PRINCIPAL="Penguin Frame Sorter"

class Pantalla:
    def __init__(self,env,vid,lugar):
        u=str(os.getuid())
        if (u=="0" or os.getpid()!=1 or Path("/proc/self/uid_map").read_text().split()!=[u,u,"1"] or
            not re.fullmatch(r"/dev/shm/pfsorter-x11-[a-zA-Z0-9_]+/\.Xauthority",env["XAUTHORITY"]) or
            not re.fullmatch(r":[3-6]\d\d",env["DISPLAY"]) or not os.path.ismount("/dev/shm")
            or not os.path.ismount("/tmp") or not Path(env["XAUTHORITY"]).is_file()):
            raise RuntimeError("Utiliza únicamente el recinto desechable de pruebas")
        self.env,self.vid,self.lugar,self.n=env,vid,lugar,0
        self.x=C.CDLL("libX11.so.6")
        self.t=C.CDLL("libXtst.so.6")
        self.x.XOpenDisplay.restype=C.c_void_p
        previo=dict(os.environ)
        os.environ.update(env)
        try:
            self.d=C.c_void_p(self.x.XOpenDisplay(env["DISPLAY"].encode()))
        finally:
            os.environ.clear()
            os.environ.update(previo)
        if not self.d.value:
            raise RuntimeError("Pantalla ficticia no disponible")
        self.ventana()
    def ventana(self,nombre=None,timeout=40):
        """Espera la ventana principal o un diálogo con ese título, ya quieto."""
        fin=time.monotonic()+timeout
        estable=None
        while time.monotonic()<fin:
            visible=None
            arbol=subprocess.check_output(["xwininfo","-root","-tree"],env=self.env).decode()
            dialogos=[]
            for v,tit,w,h,x,y in re.findall(r'(0x[0-9a-f]+) "([^"]+)"[^\n]*?\s(\d+)x(\d+)[+-]\d+[+-]\d+\s+([+-]\d+)([+-]\d+)',arbol):
                if int(w)<=200 or int(h)<=100:
                    continue
                r=subprocess.run(["xwininfo","-id",v],env=self.env,stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL,timeout=5)
                if r.returncode or b"Map State: IsViewable" not in r.stdout:
                    continue
                if int(v,16)!=self.vid:
                    dialogos.append(tit)
                if (int(v,16)==self.vid) if nombre is None else (int(v,16)!=self.vid and tit==nombre):
                    visible=(int(v,16),int(x),int(y),int(w),int(h))
            # La ventana principal no atiende mientras haya un diálogo encima.
            if visible and visible==estable and (nombre or not dialogos):
                self.v,self.a,self.b,self.w,self.h=visible
                self.x.XSetInputFocus(self.d,C.c_ulong(self.v),2,0)
                self.x.XSync(self.d,0)
                return
            estable=visible
            time.sleep(.2)
        self.grabar("error",raiz=True)
        raise AssertionError("Falta la ventana "+str(nombre)+" · a la vista "+str(dialogos))
    def grabar(self,s,raiz=False):
        p=self.lugar/("pantalla-"+s+".png")
        subprocess.run(["import","-window","root" if raiz else hex(self.v),str(p)],env=self.env,check=True)
        return p
    def leer(self,modo="inverso"):
        """Palabras de la ventana con su recuadro. Solo se ven rótulos y datos de ensayo."""
        with Image.open(self.grabar("vista")) as f:
            im=f.convert("L")
        im=im.resize((im.width*2,im.height*2),Image.LANCZOS)
        buf=io.BytesIO()
        # La última pasada aísla el texto claro de los botones de color.
        dict(inverso=ImageOps.invert,directo=lambda f:f,claro=lambda f:f.point([255]*190+[0]*66))[modo](im).save(buf,format="PNG")
        s=subprocess.run(["tesseract","stdin","stdout","-l","eng","--psm","11","tsv"],input=buf.getvalue(),
                         capture_output=True,timeout=60,check=True,env=dict(os.environ,OMP_THREAD_LIMIT="1")).stdout
        filas=[q.split("\t") for q in s.decode().splitlines()[1:]]
        return [(q[11].strip(),tuple(q[1:5]),*(int(k)//2 for k in q[6:10])) for q in filas if len(q)==12 and q[11].strip()]
    def buscar(self,texto):
        """Centro de las palabras seguidas de un rótulo, o None."""
        claves=[self.llano(k) for k in texto.split()]
        for modo in ("inverso","directo","claro"):
            p=[q for q in self.leer(modo) if self.llano(q[0])]
            for i in range(len(p)-len(claves)+1):
                tramo=p[i:i+len(claves)]
                if [self.llano(q[0]) for q in tramo]==claves and len({q[1][:3] for q in tramo})==1:
                    x0,y0=min(q[2] for q in tramo),min(q[3] for q in tramo)
                    x1,y1=max(q[2]+q[4] for q in tramo),max(q[3]+q[5] for q in tramo)
                    return (x0+x1)//2,(y0+y1)//2
        return None
    @staticmethod
    def llano(s):
        return re.sub(r"[^a-z0-9]","",s.lower().translate(str.maketrans("áéíóúñ","aeioun")))
    def esperar(self,*textos,timeout=60):
        """El primero de los rótulos que aparezca, con su posición."""
        fin=time.monotonic()+timeout
        while time.monotonic()<fin:
            for t in textos:
                q=self.buscar(t)
                if q:
                    return t,q
            time.sleep(.5)
        self.grabar("error",raiz=True)
        raise AssertionError("No aparece "+" ni ".join(textos))
    def clic(self,x,y,tecla=None):
        assert 0<=x<self.w and 0<=y<self.h
        if tecla:
            self.tecla(tecla,[1])
        assert self.t.XTestFakeMotionEvent(self.d,0,x+self.a,y+self.b,0)
        for k in (1,0):
            assert self.t.XTestFakeButtonEvent(self.d,1,k,5)
        if tecla:
            self.tecla(tecla,[0])
        self.x.XSync(self.d,0)
        time.sleep(.3)
    def pulsar(self,texto,timeout=60,tecla=None):
        self.clic(*self.esperar(texto,timeout=timeout)[1],tecla)
    def tecla(self,c,accion=(1,0)):
        k=self.x.XKeysymToKeycode(self.d,self.x.XStringToKeysym(c.encode()))
        assert k
        for a in accion:
            assert self.t.XTestFakeKeyEvent(self.d,k,a,3)
        self.x.XSync(self.d,0)
    def escribir(self,s):
        assert re.fullmatch("[a-z]+",s)
        for c in s:
            self.tecla(c)
    def marcador(self):
        # Solo en el servidor sintético. Se guarda el dueño de las selecciones,
        # nunca su contenido, para ver si la aplicación las toma.
        for f in ("XDefaultRootWindow","XCreateSimpleWindow","XGetSelectionOwner","XInternAtom"):
            getattr(self.x,f).restype=C.c_ulong
        self.testigo=self.x.XCreateSimpleWindow(self.d,C.c_ulong(self.x.XDefaultRootWindow(self.d)),0,0,1,1,0,0,0)
        self.atomos=[self.x.XInternAtom(self.d,k,0) for k in (b"PRIMARY",b"CLIPBOARD")]
        for a in self.atomos:
            self.x.XSetSelectionOwner(self.d,C.c_ulong(a),C.c_ulong(self.testigo),0)
        self.portapapeles()
    def portapapeles(self):
        self.x.XSync(self.d,0)
        assert all(self.x.XGetSelectionOwner(self.d,C.c_ulong(a))==self.testigo for a in self.atomos)
    def cerrar(self):
        """Lo mismo que el botón de cerrar de la ventana."""
        class Mensaje(C.Structure):
            _fields_=[("tipo",C.c_int),("serial",C.c_ulong),("enviado",C.c_int),("display",C.c_void_p),("id",C.c_ulong),
                      ("protocolo",C.c_ulong),("formato",C.c_int),("datos",C.c_long*5),("resto",C.c_byte*128)]
        self.x.XInternAtom.restype=C.c_ulong
        m=Mensaje(tipo=33,display=self.d,id=self.vid,formato=32)
        m.protocolo=self.x.XInternAtom(self.d,b"WM_PROTOCOLS",0)
        m.datos[0]=self.x.XInternAtom(self.d,b"WM_DELETE_WINDOW",0)
        self.x.XSendEvent(self.d,C.c_ulong(self.vid),0,0,C.byref(m))
        self.x.XFlush(self.d)
    def soltar(self):
        self.x.XCloseDisplay(self.d)


def ordenar(p):
    """Del inicio a la cuadrícula de carpetas, con dos ramas excluidas."""
    p.marcador()
    p.pulsar("Tengo otra copia")
    p.pulsar("Continuar")
    p.esperar("Marca las que quieras")
    p.pulsar("Lote")
    p.pulsar("Reserva",tecla="Control_L")
    p.pulsar("Excluir")
    p.esperar("Carpetas fuera 2")
    p.pulsar("Empezar")
    p.esperar("Por revisar",timeout=300)
    p.esperar("Ordenar",timeout=300)
    print("Análisis terminado desde la interfaz, con dos carpetas excluidas.",flush=True)
    p.portapapeles()


def copiar(p,destino):
    p.pulsar("Ordenar")
    # Con la carpeta concedida en solo lectura, lo único posible es crear copias.
    p.ventana("Ordenar en carpetas")
    p.pulsar("Siguiente")
    p.ventana("Crear copias")
    p.pulsar("Siguiente")
    p.ventana("Revisar las copias",timeout=90)
    assert not list(destino.iterdir()),"La revisión previa no debe escribir"
    p.pulsar("Entiendo que el contenido")
    # El título también dice copias. El botón es el que está abajo a la derecha.
    p.clic(p.w-90,p.h-44)
    p.ventana(PRINCIPAL,timeout=150)
    p.grabar("resultado")
    p.pulsar("Entendido")
    p.ventana()
    p.portapapeles()
    print("Copias creadas después de una revisión sin escritura.",flush=True)


def reabrir(p):
    """Otra sesión. Tiene que ofrecer lo que ya estaba hecho."""
    p.pulsar("Tengo otra copia")
    p.pulsar("Continuar")
    # Recuerda lo que se dejó fuera y que ya hay progreso. Solo queda continuar.
    p.esperar("Tu progreso")
    p.esperar("Carpetas fuera 2")
    # El texto también dice Continuar. El botón es el que está abajo a la derecha.
    p.clic(p.w-96,p.h-40)
    p.esperar("Por revisar",timeout=90)
    p.grabar("reabierta")
    print("La segunda sesión encuentra el progreso guardado.",flush=True)


def comprobar(origen,copias,progreso):
    salidas=[p for p in copias.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
    assert len(salidas)==7 and sum("Repetidas apartadas" in p.parts for p in salidas)==3
    assert not any("No se pudo analizar" in p.parts or "Sin analizar" in p.parts for p in salidas)
    assert len(list(copias.rglob("*.jsonl")))==1
    # Flatpak crea la carpeta de fuera. Todo lo que guarda la aplicación es privado.
    assert list(progreso.rglob("memoria.sqlite")) and not progreso.stat().st_mode&0o022
    assert all(not p.stat().st_mode&0o077 for p in progreso.rglob("*"))
    def huellas(archivos):
        return sorted((p.name,datos(p)[-1],datos(p)[3]) for p in archivos)
    incluidos=[p for p in origen.rglob("*") if p.is_file() and p.suffix!=".txt" and "Lote" not in p.parts]
    assert huellas(incluidos)==huellas(salidas)
    print("7 de 7 copias con su nombre, SHA-256 y fecha. 4 en su tema y 3 repetidas apartadas.")
