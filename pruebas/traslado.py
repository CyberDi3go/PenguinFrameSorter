"""El catálogo de la 1.0.1 llega entero a la carpeta nueva, con las reglas reales.

Synthetic catalog and private folders only. The supervisor and the role that
copies run under the same Landlock rules as in the package. Nothing is relaxed.
"""
import contextlib,os,shutil,subprocess,sys,tempfile
from pathlib import Path
if not __debug__ or os.getuid()==0:
    raise SystemExit("Trabaja en un laboratorio sin privilegios")
BASE=Path.cwd()
T=Path(tempfile.mkdtemp(prefix="pfsorter-traslado-"))
(T/"nucleo").mkdir()
subprocess.run(["gcc","-std=gnu17","-O2","-fPIC","-shared","seguridad/barrera.c","plataformas/flatpak/reglas.c",
                "-o",str(T/"barrera.so")],check=True)
os.environ.update(PFSORTER_LIB=str(T/"barrera.so"),PFSORTER_BASE=str(T),PFSORTER_USUARIO=str(T/"casa"))
# La variante Flatpak de recinto.py ocupa el lugar de la portable.
sys.path[:0]=[str(BASE/"plataformas/flatpak"),str(BASE/"pfsorter")]
import almacen,recinto
from base import B,Fallo,codigo,enviar,hijo,recibir,terminar
assert recinto.FLATPAK and "plataformas" in recinto.__file__
ORIGEN=["/run/media/x/D/Fotos",[1,2,"portal","","/","",0]]
LIBRO,DB,DIARIO="Catalogo PenguinFrameSorter","memoria.sqlite","memoria.sqlite-journal"
K="0123456789abcdef01234567"

def escenario(nombre):
    d=T/nombre
    antes,nuevo=d/"data/Catalogos"/K/LIBRO,d/"progreso/Catalogos"/K
    for p in (antes,nuevo):
        p.mkdir(parents=True,mode=0o700)
    with contextlib.chdir(antes):
        m=almacen.Almacen("",ORIGEN)
        m.sql("INSERT INTO categorias VALUES(127,?,.6)",(m.cod("Mi carpeta"),))
        m.cerrar()
    recinto.PRIVADA,recinto.DATOS,recinto.PROPIO=str(d/"data"),str(d/"progreso"),str(d/"progreso/Catalogos")
    recinto._ANTERIOR=recinto._DATOS=(1,())
    recinto.CARPETAS=("",str(nuevo),"")
    return antes,nuevo

def supervisor(s):
    """Hereda al que copia sus propias reglas, como en la aplicación."""
    try:
        recinto.matriz(())
        antes=recinto.heredado()
        assert antes
        sub,pid=hijo(recinto.mudanza,antes,recinto.CARPETAS[1])
        r=recibir(sub)
        terminar(sub,pid)
        enviar(s,r)
    except BaseException as e:
        enviar(s,{"error":codigo(e)})

def trasladar():
    s,pid=hijo(supervisor)
    r=recibir(s)
    terminar(s,pid)
    return r

def abrir(s):
    try:
        fd=os.open(recinto.CARPETAS[1],os.O_PATH|os.O_DIRECTORY)
        almacen.iniciar_privado(fd)
        m=almacen.Almacen("",ORIGEN)
        nombres={k:n for k,n,_ in m.categorias()}
        m.cerrar()
        enviar(s,{"propia":nombres.get(127,"")})
    except BaseException as e:
        enviar(s,{"error":codigo(e)})

def abierto():
    s,pid=hijo(abrir)
    r=recibir(s)
    terminar(s,pid)
    return r

try:
    # Lo normal: llega entero, el antiguo no cambia y se abre con sus datos.
    antes,nuevo=escenario("normal")
    original=(antes/DB).read_bytes()
    assert trasladar()=={"hecho":True}
    assert (nuevo/LIBRO/DB).read_bytes()==original==(antes/DB).read_bytes()
    assert os.listdir(nuevo)==[LIBRO] and os.listdir(nuevo/LIBRO)==[DB]
    assert recinto.heredado()=="" and abierto()=={"propia":"Mi carpeta"}
    # Lo que dejó la primera 2.0 al fallar, y una copia cortada de esta.
    antes,nuevo=escenario("restos")
    (nuevo/".traslado").mkdir(mode=0o700)
    (nuevo/".traslado"/DB).write_bytes(b"a medias")
    (nuevo/LIBRO).mkdir(mode=0o700)
    for n in (*recinto.RESTOS,DIARIO):
        (nuevo/LIBRO/n).write_bytes(b"a medias")
        (nuevo/LIBRO/n).chmod(0o600)
    assert trasladar()=={"hecho":True}
    assert os.listdir(nuevo/LIBRO)==[DB] and abierto()=={"propia":"Mi carpeta"}
    assert os.listdir(nuevo/".traslado")==[]
    # Con un cambio sin terminar, el diario llega con su catálogo.
    antes,nuevo=escenario("diario")
    (antes/DIARIO).write_bytes(b"\0"*512)
    (antes/DIARIO).chmod(0o600)
    assert trasladar()=={"hecho":True}
    assert set(os.listdir(nuevo/LIBRO))=={DB,DIARIO} and abierto()=={"propia":"Mi carpeta"}
    # Algo ajeno no se copia ni se borra, y se dice.
    antes,nuevo=escenario("ajeno")
    (nuevo/LIBRO).mkdir(mode=0o700)
    (nuevo/LIBRO/"otra cosa").write_bytes(b"x")
    assert trasladar()=={"error":"CATALOGO"} and (nuevo/LIBRO/"otra cosa").read_bytes()==b"x"
    assert recinto.heredado()
    # Si el antiguo desaparece a mitad, se empieza uno nuevo sin tropezar.
    antes,nuevo=escenario("cortado")
    (nuevo/LIBRO).mkdir(mode=0o700)
    (nuevo/LIBRO/recinto.RESTOS[0]).write_bytes(b"a medias")
    shutil.rmtree(antes.parent)
    assert recinto.heredado()=="" and abierto()=={"propia":""}
    assert os.listdir(nuevo/LIBRO)==[DB]
    # El papel que copia sigue sin poder quitar ni cambiar de nombre una carpeta.
    def barrera(s):
        d=T/"barrera";(d/"una").mkdir(parents=True,mode=0o700)
        recinto.limitar([(str(d),recinto.CATALOGO)])
        for f,a in ((os.rmdir,(d/"una",)),(os.rename,(d/"una",d/"dos"))):
            try:
                f(*a)
            except PermissionError:
                continue
            enviar(s,{"mal":True})
            return
        enviar(s,{"mal":False})
    s,pid=hijo(barrera)
    assert recibir(s)=={"mal":False}
    terminar(s,pid)
    # Borrar lo guardado: solo los archivos de catálogos cerrados. Lo ajeno y lo que está en uso se quedan.
    def borrador(s,contar):
        try:
            recinto.matriz(())
            sub,pid=hijo(recinto.olvidar,contar)
            r=recibir(sub)
            terminar(sub,pid)
            enviar(s,r)
        except BaseException as e:
            enviar(s,{"error":codigo(e)})
    def olvidar(contar):
        s,pid=hijo(borrador,contar)
        r=recibir(s)
        terminar(s,pid)
        return r
    d=T/"olvidar";c=d/"progreso/Catalogos"
    (d/"progreso").mkdir(parents=True,mode=0o700)
    recinto.DATOS,recinto.PROPIO,recinto._ANTERIOR=str(d/"progreso"),str(c),None
    a=os.open(d/"progreso",os.O_PATH)
    recinto._DATOS=(B.montaje(a),())
    os.close(a)
    nada=dict(carpetas=0,bytes=0,fuera=0)
    assert olvidar(True)==nada
    (d/"progreso/ajustes.json").write_bytes(b"{}")
    (d/"fuera").mkdir()
    (d/"fuera/memoria.sqlite").write_bytes(b"ajeno")
    sitios={k:c/(k*24)/LIBRO for k in "abcd"}
    for k,p in sitios.items():
        p.mkdir(parents=True,mode=0o700)
        (p/DB).write_bytes(k.encode()*4096)
    (sitios["a"]/DIARIO).write_bytes(b"x")
    (sitios["b"]/"carta.txt").write_bytes(b"de la persona")
    (sitios["d"]/DB).unlink()
    (sitios["d"]/DB).symlink_to(d/"fuera/memoria.sqlite")
    (c/("e"*24)).symlink_to(d/"fuera")
    (c/"Otra cosa").mkdir()
    (c/"Otra cosa/memoria.sqlite").write_bytes(b"otra")
    en_uso=os.open(sitios["c"],os.O_RDONLY)
    import fcntl
    fcntl.flock(en_uso,fcntl.LOCK_EX)
    def todo():
        return {str(p.relative_to(d)) for p in d.rglob("*") if not p.is_dir()}
    antes=todo()
    assert olvidar(True)==dict(carpetas=1,bytes=4097,fuera=4) and todo()==antes
    assert olvidar(False)==dict(carpetas=1,bytes=4097,fuera=4)
    assert antes-todo()=={str((sitios["a"]/n).relative_to(d)) for n in (DB,DIARIO)} and not todo()-antes
    os.close(en_uso)
    assert olvidar(False)==dict(carpetas=1,bytes=4096,fuera=3) and olvidar(True)==dict(nada,fuera=3)
    print("Catálogo anterior entero, restos recogidos, diario incluido y nada ajeno tocado. TRASLADO_OK")
finally:
    shutil.rmtree(T,ignore_errors=True)
