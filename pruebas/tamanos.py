#!/usr/bin/python3
"""Tamaño de la interfaz real en pantallas sintéticas de varias densidades.
Drives the real Qt window over X11 with a synthetic IPC peer and no media.
"""
from pathlib import Path
import contextlib,ctypes as C,os,signal,struct,subprocess,sys,tempfile

raiz=Path.cwd()
if not (__debug__ and os.getuid()==os.geteuid()!=0 and os.getpid()==1 and
        raiz==Path(__file__).resolve().parents[1] and
        len(Path("/proc/net/dev").read_text().splitlines())==3):
    raise SystemExit("Requiere el laboratorio aislado")
root=Path(sys.argv[1]).resolve().parent
core=root/"nucleo"
capturas=raiz/"build/tamanos"
os.environ["PFSORTER_BASE"]=str(root)
sys.path.insert(0,str(core/"app"))
from base import B,canal,atender,terminar

# Ancho, alto, escala que el escritorio comunica por X11 (Xft.dpi) y tamaño real
# esperado. La ventana siempre lo llama 100 %. Incluye escalas personalizadas.
CASOS=((3840,2160,None,150),(3840,2160,192,200),(3840,2160,168,175),(3840,2160,480,300),
       (3840,2160,160,167),(2560,1440,128,133),(1920,1080,106,110),
       (2560,1440,None,100),(2560,1440,144,150),(2160,3840,None,150),(1920,1080,120,125),
       (1440,900,None,100),(1440,900,192,129),(1024,700,192,100),
       # El último valor llega por XSETTINGS y cambia con la ventana abierta.
       (3840,2160,None,200,192),(3840,2160,None,150,96),(2560,1440,None,125,120))

@contextlib.contextmanager
def pantalla(ancho,alto,dpi):
    with tempfile.TemporaryDirectory(prefix="pfsorter-x11-",dir="/dev/shm") as d:
        r,w=os.pipe()
        p=subprocess.Popen(["/usr/bin/Xvfb","-displayfd",str(w),"-screen","0",f"{ancho}x{alto}x24","-nolisten","tcp","-noreset"],
            pass_fds=[w],env={"PATH":"/usr/bin:/bin","HOME":d},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        os.close(w)
        try:
            env={"PATH":"/usr/bin:/bin","HOME":d,"DISPLAY":":"+os.read(r,16).decode().strip(),"LC_ALL":"C.UTF-8"}
            if dpi:
                subprocess.run(["xrdb","-nocpp","-merge"],input=f"Xft.dpi: {dpi}\n".encode(),env=env,check=True)
            yield env
        finally:
            os.close(r)
            p.terminate()
            p.wait(timeout=8)

class Raton:
    """Pulsaciones del propio servidor X, en píxeles reales de la pantalla."""
    def __init__(self):
        self.x=C.CDLL("libX11.so.6")
        self.t=C.CDLL("libXtst.so.6")
        self.x.XOpenDisplay.restype=C.c_void_p
        self.d=C.c_void_p(self.x.XOpenDisplay(None))
        assert self.d
    def escritorio(self,dpi):
        """Publicar Xft/DPI por XSETTINGS, igual que GNOME, sin otro proceso."""
        x=self.x
        x.XInternAtom.restype=x.XDefaultRootWindow.restype=x.XCreateSimpleWindow.restype=C.c_ulong
        atomo=lambda s:C.c_ulong(x.XInternAtom(self.d,s,0))
        if not hasattr(self,"gestor"):
            self.gestor=C.c_ulong(x.XCreateSimpleWindow(self.d,C.c_ulong(x.XDefaultRootWindow(self.d)),0,0,1,1,0,C.c_ulong(0),C.c_ulong(0)))
            self.serie=0
        self.serie+=1
        nombre=b"Xft/DPI"
        b=(struct.pack("<B3xII",0,self.serie,1)+struct.pack("<BxH",0,len(nombre))+nombre+b"\0"+struct.pack("<Ii",self.serie,dpi*1024))
        a=atomo(b"_XSETTINGS_SETTINGS")
        x.XChangeProperty(self.d,self.gestor,a,a,8,0,b,len(b))
        x.XSetSelectionOwner(self.d,atomo(b"_XSETTINGS_S0"),self.gestor,C.c_ulong(0))
        x.XSync(self.d,0)
    def nativa(self,w):
        raiz,x,y,ancho,alto,borde,fondo=C.c_ulong(),C.c_int(),C.c_int(),C.c_uint(),C.c_uint(),C.c_uint(),C.c_uint()
        assert self.x.XGetGeometry(self.d,C.c_ulong(int(w.winId())),*map(C.byref,(raiz,x,y,ancho,alto,borde,fondo)))
        return ancho.value,alto.value
    def pulsar(self,x,y):
        self.t.XTestFakeMotionEvent(self.d,-1,x,y,0)
        self.t.XTestFakeButtonEvent(self.d,1,1,0)
        self.t.XTestFakeButtonEvent(self.d,1,0,40)
        self.x.XSync(self.d,0)

def tanto(n):
    """En español el signo va separado de la cifra, y en inglés va junto."""
    import estilo
    return f"{n}%" if estilo.en_ingles() else f"{n} %"

def recorrer(w,app,raton,salidas,ancho,alto,esperado,gnome):
    from PyQt5.QtCore import Qt,QBuffer,QIODevice
    from PyQt5.QtTest import QTest
    from PyQt5.QtWidgets import QDialog
    import estilo
    def reposo():
        QTest.qWait(170)
    def foto(nombre):
        b=QBuffer()
        b.open(QIODevice.WriteOnly)
        assert app.primaryScreen().grabWindow(0).save(b,"PNG")
        os.write(salidas[nombre],bytes(b.data()))
    def pulsar(b):
        d=w.devicePixelRatioF()
        c=b.mapToGlobal(b.rect().center())
        raton.pulsar(round(c.x()*d),round(c.y()*d))
        reposo()
    def menu(b):
        # Los controles de tamaño y tema están en el menú de la ventana.
        if not w.menu_flotante.isVisible():
            pulsar(w.bmenu)
        assert w.menu_flotante.isVisible()
        pulsar(b)
        if w.menu_flotante.isVisible():
            QTest.keyClick(w,Qt.Key_Escape)
        reposo()
    def revisar(k):
        reposo()
        pct=round(esperado*k/100)
        assert estilo.tamano(w.screen())==pct and w.isVisible() and abs(w.devicePixelRatioF()-pct/100)<.006,(pct,estilo.tamano(w.screen()),w.devicePixelRatioF())
        real=raton.nativa(w)
        assert all(abs(a-b*pct/100)<=3 for a,b in zip(real,(w.width(),w.height()))),(pct,real,w.size())
        assert real[0]<=ancho and real[1]<=alto and w.width()>=984 and w.height()>=665
        # La letra ocupa los píxeles esperados y la ventana entera se ha pintado.
        f=w.grab()
        assert abs(f.width()-w.width()*pct/100)<=3 and w.tam.text()==tanto(k),(k,w.tam.text())
        assert w.fontMetrics().height()==alturas.setdefault("letra",w.fontMetrics().height())
        assert w.marca.pixmap().width()==round(32*pct/100)
        visibles=[v for v in app.topLevelWindows() if v.isVisible()]
        assert len(visibles)==1,visibles
        assert w.portada.origen.text()=="/Fotos de ejemplo" and w.stack.currentIndex()==0
    alturas={}
    w.portada.origen.setText("/Fotos de ejemplo")
    revisar(100)
    foto("inicio")
    actual=lambda: estilo.aumento(w.screen())
    posibles=estilo.aumentos(w.screen())
    assert posibles==[k for k in estilo.AUMENTOS if k==100 or 80*100<=esperado*k and
                      984*esperado*k<=10000*(ancho+1) and 695*esperado*k<=10000*(alto+1)],posibles
    # Botones reales, en toda la escala y de vuelta.
    while actual()<posibles[-1]:
        i=posibles.index(actual())
        menu(w.mayor)
        revisar(posibles[i+1])
    assert not w.mayor.isEnabled()
    foto("maximo")
    for t in (estilo.CLARO,estilo.NEGRO,estilo.OSCURO):
        menu(w.temas[t])
        assert estilo.tema()==t and estilo.tema_claro()==(t==estilo.CLARO)
    while actual()>posibles[0]:
        i=posibles.index(actual())
        menu(w.menor)
        revisar(posibles[i-1])
    assert not w.menor.isEnabled()
    # Atajos, lista desplegable ya abierta antes del cambio y diálogos.
    QTest.keyClick(w,Qt.Key_0,Qt.ControlModifier)
    revisar(100)
    siguiente=next((k for k in posibles if k>100),0)
    if siguiente:
        w.activateWindow()
        combo=w.alcance.perfil
        w.stack.setCurrentIndex(1)
        reposo()
        medidas=[]
        for vuelta in range(2):
            combo.showPopup()
            reposo()
            lista=combo.view().window()
            assert lista.isVisible()
            medidas.append((lista.width(),lista.height()))
            combo.hidePopup()
            reposo()
            if not vuelta:
                QTest.keyClick(w,Qt.Key_Plus,Qt.ControlModifier)
                reposo()
                assert actual()==siguiente
        assert abs(medidas[0][0]-medidas[1][0])<=3 and abs(medidas[0][1]-medidas[1][1])<=3,medidas
        w.stack.setCurrentIndex(0)
        QTest.keyClick(w,Qt.Key_0,Qt.ControlModifier)
        revisar(100)
        w.showMaximized()
        reposo()
        w.ampliar(1)
        reposo()
        assert w.isMaximized() and actual()==siguiente
        w.showNormal()
        w.ampliar(0)
        reposo()
        d=QDialog(w)
        d.open()
        reposo()
        w.ampliar(1)
        assert actual()==100
        d.reject()
    # Rebuilding the idle screen in another language keeps the size.
    w.ampliar(1)
    antes=actual()
    w.cambiar_idioma()
    reposo()
    assert actual()==antes and w.tam.text()==tanto(antes) and w.portada.origen.text()=="/Fotos de ejemplo"
    if gnome:
        # Si el escritorio cambia su escala en marcha, la ventana se adapta sola
        # y sigue llamando 100 % a su tamaño. Lo elegido por la persona se mantiene.
        nuevo=144 if gnome==96 else 96
        for elegido in (100,110):
            w.ampliar(0 if elegido==100 else 1)
            reposo()
            assert actual()==elegido and w.tam.text()==tanto(elegido)
            for dpi in (nuevo,gnome):
                raton.escritorio(dpi)
                QTest.qWait(1500)
                # Sin escala comunicada, una pantalla de 4K parte del 150 %.
                base=round(100*dpi/96) if dpi!=96 else 150 if min(ancho,alto)>=1900 else 100
                real=estilo.tamano(w.screen())
                assert abs(real-base*elegido/100)<=1 and w.tam.text()==tanto(elegido),(dpi,elegido,real,w.tam.text())
        w.ampliar(0)
        reposo()
    # Un monitor que se apaga desaparece y Qt se inventa una pantalla. Mientras
    # tanto no se toca nada, y al volver cada ventana recupera su tamaño y su sitio.
    import interfaz
    from PyQt5.QtCore import QPoint
    antes=(w.pos(),w.size(),estilo.tamano(w.screen()))
    # Varios diálogos llaman «pos» al número de su página.
    paginas=estilo.QDialog(w)
    paginas.pos=0
    paginas.show()
    QTest.qWait(2600)
    assert {q[0] for q in w.lugares[w.sitio]}=={w,paginas}
    assert w.sitio in w.lugares and not w.volviendo
    de_verdad=interfaz.sin_pantalla
    interfaz.sin_pantalla=lambda p:True
    QTest.qWait(1200)
    w.resize(w.minimumSize())
    w.move(antes[0]+QPoint(5,3))
    QTest.qWait(1500)
    assert w.volviendo and not w.reajuste.isActive() and w.size()!=antes[1]
    interfaz.sin_pantalla=de_verdad
    QTest.qWait(2200)
    assert (w.pos(),w.size(),estilo.tamano(w.screen()))==antes and not w.volviendo,(antes,w.pos(),w.size())
    paginas.close()
    # La muestra se ajusta a los píxeles reales y al 100 % no se reescala.
    from visor import Lienzo
    im=Lienzo()
    im.resize(700,500)
    im.show()
    reposo()
    im.mostrar(dict(w=600,h=400,_bin=bytes(600*400*3)))
    im.cambiar(100)
    assert (im.img.pixmap().width(),im.img.pixmap().height())==(600,400)
    im.cambiar(0)
    p=im.img.pixmap()
    d,v=im.devicePixelRatioF(),im.viewport()
    assert abs(p.width()-(v.width()-6)*d)<=4 or abs(p.height()-(v.height()-6)*d)<=4,(p.size(),v.size(),d)
    assert abs(im.img.width()*d-p.width())<=2
    im.close()
    im.deleteLater()

def interfaz(env,sock,caso):
    os.environ.clear()
    os.environ.update(env)
    os.environ.update(QT_NO_GLIB="1",QT_IM_MODULE="compose",QT_QPA_PLATFORM="xcb",
        QT_QPA_PLATFORM_PLUGIN_PATH=str(core/"plugins/platforms"),QT_PLUGIN_PATH=str(core/"plugins"),
        QT_ACCESSIBILITY="0",QT_XCB_NO_MITSHM="1",QT_XCB_GL_INTEGRATION="none",QT_STYLE_OVERRIDE="Fusion",
        HOME="/inexistente",TZ="UTC",XDG_RUNTIME_DIR="/inexistente",DBUS_SESSION_BUS_ADDRESS="disabled:",
        FONTCONFIG_FILE=str(core/"etc/fonts/aviso.conf"),PFSORTER_BASE=str(root),PFSORTER_QA="tamanos_")
    sys.path.insert(0,str(core/"lib/python3.13/site-packages"))
    signal.alarm(170)
    # The interface seals itself against connections, new programs and writes.
    # Open the lab observer and the two result files beforehand.
    raton=Raton()
    if caso[3]:
        raton.escritorio(caso[3])
    salidas={k:os.open(capturas/f"{caso[0]}x{caso[1]}-{caso[2]}-{caso[3] or 'x'}-{k}.png",os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
             for k in ("inicio","maximo")}
    assert not B.solo_lectura() and not B.cerrar_privilegios()
    import traceback
    import interfaz as modulo
    from interfaz import Ventana,QTimer,QApplication
    iniciar=Ventana.inicial
    def preparado(w,a):
        Ventana.inicial=iniciar
        iniciar(w,a)
        def ensayo():
            try:
                recorrer(w,QApplication.instance(),raton,salidas,*caso)
            except BaseException:
                traceback.print_exc()
                os._exit(72)
            w.close()
        QTimer.singleShot(0,ensayo)
    Ventana.inicial=preparado
    modulo.mostrar_interfaz(sock,None)

def probar(ancho,alto,dpi,esperado,gnome=None):
    with pantalla(ancho,alto,dpi) as env:
        a,b=canal()
        pid=os.fork()
        if not pid:
            a.close()
            try:
                interfaz(env,b,(ancho,alto,esperado,gnome))
            except BaseException as e:
                print(type(e).__name__,e,flush=True)
                os._exit(71)
            os._exit(0)
        b.close()
        def responder(q):
            if q["op"]=="inicio":
                return dict(swap=False,gpu=[],ram=4096<<20,cpu=2,ocr=False,
                    modelos={"preciso.onnx":True,"preciso-texto.onnx":True,"preciso-fichas.q8":True,"preciso-palabras.model":True,"charla.gguf":True,"charla-ojos.gguf":True,**{k:True for k in ("fuerte-00001-of-00004.gguf","fuerte-00002-of-00004.gguf","fuerte-00003-of-00004.gguf","fuerte-00004-of-00004.gguf","fuerte-ojos.gguf")},"yunet.onnx":False,"sface.onnx":False},inicio="/",menu="")
            assert q=={"op":"fin"}
            return {}
        try:
            atender(a,responder)
        finally:
            estado=terminar(a,pid)
        assert estado==0,(ancho,alto,dpi,estado)
    print(f"{ancho}x{alto}",*(("XSETTINGS",gnome) if gnome else ("Xft.dpi",dpi or "ausente")),"· 100 % =",esperado,flush=True)

capturas.mkdir(parents=True,exist_ok=True)
# Cuatro pantallas independientes a la vez. Ninguna comparte datos con otra.
hijos=[]
for i in range(4):
    pid=os.fork()
    if not pid:
        try:
            for caso in CASOS[i::4]:
                probar(*caso)
        except BaseException as e:
            print(type(e).__name__,e,flush=True)
            os._exit(1)
        os._exit(0)
    hijos.append(pid)
assert not any([os.waitpid(pid,0)[1] for pid in hijos])
print("TAMANOS_OK · botones, atajos, listas, diálogos, idioma y muestras con la densidad real.")
