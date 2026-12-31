#!/usr/bin/python3
"""Exercise the real Qt window with a synthetic IPC peer, without any media.
Solo en red, procesos, montajes y pantalla desechables. No inicia una colección.
"""
from pathlib import Path
import hashlib,os,signal,sys,time

raiz=Path.cwd()
if not (__debug__ and os.getuid()==os.geteuid()!=0 and os.getpid()==1 and
        raiz==Path(__file__).resolve().parents[1] and
        Path("/proc/self/uid_map").read_text().split()==[str(os.getuid()),str(os.getuid()),"1"] and
        len(Path("/proc/net/dev").read_text().splitlines())==3):
    raise SystemExit("Requiere el laboratorio aislado")
sys.path.insert(0,str(raiz/"pruebas"))
from arch_grafico import tmp,pantalla
tmp("/tmp","80M")
tmp("/dev/shm","100M")
root=raiz/"build/flatpak/individual/carga/app/files/bin"
core=root/"nucleo"
assert core.resolve()==core and not (core/"app/inspector.py").exists()


def cotejar(p,archivo):
    for fila in archivo.read_text().splitlines():
        h,n=fila.split("  ",1)
        f=p/n
        assert f.is_relative_to(p) and f.resolve()==f and f.is_file()
        with f.open("rb") as datos:
            assert hashlib.file_digest(datos,"sha256").hexdigest()==h


cotejar(root,raiz/"terceros/publicacion-flatpak.sha256")
cotejar(core,root/"componentes.sha256")
os.environ["PFSORTER_BASE"]=str(root)
sys.path.insert(0,str(core/"app"))
from base import B,canal,atender,terminar,Fallo


def interfaz(env,sock,i,reg):
    os.environ.clear()
    os.environ.update(env)
    os.environ.update(QT_NO_GLIB="1",QT_IM_MODULE="compose",QT_QPA_PLATFORM="xcb",
        QT_QPA_PLATFORM_PLUGIN_PATH=str(core/"plugins/platforms"),QT_PLUGIN_PATH=str(core/"plugins"),
        QT_ACCESSIBILITY="0",QT_XCB_NO_MITSHM="1",QT_XCB_GL_INTEGRATION="none",QT_STYLE_OVERRIDE="Fusion",
        QT_LOGGING_RULES="*.debug=false;*.info=false;*.warning=false",HOME="/inexistente",TZ="UTC",
        DBUS_SESSION_BUS_ADDRESS="disabled:",FONTCONFIG_FILE=str(core/"etc/fonts/aviso.conf"),
        PFSORTER_BASE=str(root))
    sys.path.insert(0,str(core/"lib/python3.13/site-packages"))
    assert not B.espacio() and not B.solo_lectura() and not B.cerrar_privilegios()
    signal.alarm(60)
    from interfaz import mostrar_interfaz,Ventana,QTimer,QApplication
    # Replace the first callback once. An idle language switch calls it
    # again. Keep no reference to QApplication after its event loop ends.
    iniciar=Ventana.inicial
    fin=Ventana.closeEvent
    def preparado(w,a):
        Ventana.inicial=iniciar
        iniciar(w,a)
        if i>=4:
            w.cambiar_idioma()
            w.cambiar_tema()
        if i%4==0:
            w.bus.pedir("retardar",lambda a:os.write(reg,b"X"))
        QTimer.singleShot(0,QApplication.quit if i%4==1 else w.close)
    def cerrar(w,e):
        os.write(reg,b"B")
        fin(w,e)
        os.write(reg,b"C")
    Ventana.inicial=preparado
    Ventana.closeEvent=cerrar
    try:
        mostrar_interfaz(sock,None)
        assert i%4!=2
        os.write(reg,b"D")
    except Fallo as error:
        assert i%4==2 and error.codigo=="INTERNO"
        os.write(reg,b"E")


def ensayo(env,i):
    a,b=canal()
    r,w=os.pipe2(os.O_CLOEXEC)
    pid=os.fork()
    if not pid:
        a.close()
        os.close(r)
        # Discard Qt warnings even in the lab. Only fixed markers cross
        # the pipe, and all nonzero exits fail the test.
        with open("/dev/null","wb") as silencio:
            os.dup2(silencio.fileno(),2)
        try:
            interfaz(env,b,i,w)
        except BaseException:
            os._exit(71)
        os._exit(0)
    b.close()
    os.close(w)
    pasos=[]
    def responder(q):
        pasos.append(q["op"])
        if q["op"]=="inicio":
            return dict(swap=False,gpu=[],ram=4096<<20,cpu=2,ocr=False,
                modelos={"clip.f16":True,"bpe.gz":True,"yunet.onnx":False,"sface.onnx":False},inicio="/",menu="")
        if q=={"op":"retardar"}:
            # Release the pending operation only once closeEvent begins.
            assert os.read(r,1)==b"B"
            return {}
        if q=={"op":"fin"}:
            return {"error":"CERRADO"} if i%4==2 else {}
        raise AssertionError
    try:
        atender(a,responder)
    finally:
        estado=terminar(a,pid)
    marcas=os.read(r,16)
    os.close(r)
    assert estado==0,(i,estado)
    assert pasos==(["inicio","retardar","fin"] if i%4==0 else ["inicio","fin"])
    assert marcas==(b"CD",b"D",b"BCE",b"BCD")[i%4],(i,marcas)


with pantalla() as env:
    for i in range(8):
        ensayo(env,i)
print("Ocho cierres Qt en pantalla aislada sin medios. Dos por escenario.")
print("Cierre ordinario, petición pendiente, salida del bucle y error final detectado.")
print("Un único fin por sesión. Sin devolución tardía de la petición pendiente.")
print("CIERRE_QT_OK")
