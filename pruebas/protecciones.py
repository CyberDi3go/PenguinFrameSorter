#!/usr/bin/python3
"""Regresiones sin medios reales. Run inside the isolated test environment only."""
import ast
import collections
from contextlib import contextmanager,closing
import os
from pathlib import Path
import socket
import sqlite3
import sys
import tempfile
import types

base=Path(__file__).resolve().parents[1]
if (not __debug__ or os.getuid()==0 or Path.cwd()!=base or os.getpid()!=1
        or len(Path("/proc/net/dev").read_text().splitlines())!=3):
    raise SystemExit("Se requiere el laboratorio local aislado")
sys.path[:0]=["plataformas/flatpak","pfsorter"]
os.environ["PFSORTER_LIB"]=str(base/"build/barrera.so")
os.environ["PFSORTER_NATIVE"]=str(base/"build")
import recinto
from almacen import misma_carpeta
from base import DIR,Fallo,canal,cerrar,enviar,huella,recibir,serializar
from conceptos import ARCHIVOS_MODELOS,ERRORES_SEGUIDOS,MAX_PROCESOS,PERFILES,REDES,tope_procesos
from inventario import Inventario
from rumbo import Rumbo
from planes import Planes
from rutas import acceso,recorrer


def rechazar(accion,esperado):
    try:
        accion()
    except Fallo as error:
        assert error.codigo==esperado,(error.codigo,esperado)
    else:
        raise AssertionError(esperado)


class Sonda(Inventario):
    def __init__(self,s):
        self.medios=s
        self.opciones=dict(ocr=False,caras=False,modelo="preciso")
        self.fases=[]
        self.listado=False

    def fase(self,nombre):
        self.fases.append(nombre)

    def guardar(self,*args):
        pass

    def invalidar(self):
        pass

    def confirmar(self):
        pass

    def sql(self,q):
        # Lo ya comparado se recuerda antes de listar. Esta sonda no tiene catálogo.
        assert not self.listado and q.startswith("SELECT u,gid FROM rutas")
        return sqlite3.connect(":memory:").execute("SELECT 1 WHERE 0")

    def listar(self):
        self.listado=True
        yield


def modelos():
    nombres=ARCHIVOS_MODELOS
    # Los mismos que comprueba el programa. Si falta uno en la lista, el Flatpak no analiza nada.
    fuente=ast.parse((base/"pfsorter/vision.py").read_text("utf-8"))
    huellas,=[ast.literal_eval(n.value) for n in fuente.body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="MODELOS"]
    assert sorted(nombres)==sorted(huellas),"La lista de modelos del paquete no es la del programa"
    completos=dict.fromkeys(nombres,True)
    recinto.verificar_modelos(completos)
    for k in nombres:
        for valor in (False,1,None):
            rechazar(lambda:recinto.verificar_modelos({**completos,k:valor}),"MODELO")
        rechazar(lambda:recinto.verificar_modelos({x:True for x in nombres if x!=k}),"MODELO")
    rechazar(lambda:recinto.verificar_modelos(dict(completos,otro=True)),"MODELO")
    print("BLOQUEO_MODELOS_OK · un inventario íntegro permitido y",4*len(nombres)+1,"inventarios inválidos rechazados.")


def vision():
    for k in ("clip","ocr","caras","correcto"):
        with contexto() as (a,b):
            s=Sonda(a)
            if k in ("ocr","caras"):
                s.opciones[k]=True
            s.grafica=k=="correcto"
            enviar(b,dict(clip=k!="clip",ocr=False,caras=False))
            tarea=s.ejecutar_analisis(dict(exclusiones={},perfil_id="v"))
            if k!="correcto":
                rechazar(lambda:next(tarea),"MODELO")
            else:
                next(tarea)
                tarea.close()
            assert s.fases==["Comprobando motores locales"] and s.listado==(k=="correcto")
            assert recibir(b)==dict(op="cargar",caras=k=="caras",modelo="preciso",grafica=k=="correcto")
    print("MOTORES_PREVIOS_OK · CLIP, OCR y caras fallan antes de enumerar. Control positivo válido.")


@contextmanager
def contexto():
    a,b=socket.socketpair()
    with a,b:
        yield a,b


def espacios(t):
    for modo,nombre in ((recinto.CATALOGO,"Catalogo PenguinFrameSorter"),
                        (recinto.COPIAS,"PenguinFrameSorter-"+"a"*24)):
        raiz=t/str(modo)
        raiz.mkdir(mode=0o700)
        with cerrar(os.open(raiz,DIR)) as fd:
            def comprobar():
                recinto.espacio_propio(modo,fd)
            comprobar()
            (raiz/nombre).mkdir(mode=0o700)
            comprobar()
            for caso in ("archivo","enlace","carpeta"):
                p=raiz/caso
                if caso=="archivo":
                    p.write_bytes(b"synthetic")
                elif caso=="enlace":
                    p.symlink_to(nombre)
                else:
                    p.mkdir(mode=0o700)
                rechazar(comprobar,"ESPACIO_PROPIO")
                if caso=="archivo":
                    assert p.read_bytes()==b"synthetic"
                if caso=="carpeta":
                    p.rmdir()
                else:
                    p.unlink()
            (raiz/nombre).chmod(0o750)
            rechazar(comprobar,"ESPACIO_PROPIO")
    print("ESPACIOS_PRIVADOS_OK · ambos destinos, reanudación, archivos ajenos, enlaces y permisos.")


def vinculos(t):
    d=t/"datos"
    d.mkdir()
    x=t/"externo"
    x.write_bytes(b"synthetic")
    (d/"a.jpg").hardlink_to(x)
    (d/"b.jpg").symlink_to(x)
    (d/"c.jpg").write_bytes(b"ok")
    with cerrar(os.open(d,DIR)) as fd:
        assert {k:e for k,_,e in recorrer(fd,set())}=={"a.jpg":"VINCULO","b.jpg":"ENLACE","c.jpg":""}
        rechazar(lambda:acceso(fd,"a.jpg"),"VINCULO")
        rechazar(lambda:acceso(fd,"b.jpg"),"ENLACE")
        with cerrar(acceso(fd,"c.jpg")) as f:
            assert os.read(f,3)==b"ok"
    print("VINCULOS_OK · dos alias denegados y un archivo normal leído.")


def censo():
    firma=[3,4,50,100,100,0o100600,1]
    normal=["a",firma,""]
    class Censo(Planes):
        excluidas={"oculta"}
        def fase(self,n,t):
            assert t==1
            self.avance={"hechos":0}
        def escalar(self,q):
            return self.sql(q).fetchone()[0]
        def id(self,k):
            return k
    for datos,err in (([normal],None),([],"CAMBIO"),([normal,normal],"CAMBIO"),
                      ([normal,["b",firma,""]],"CAMBIO"),([["a",firma[:-1]+[2],""]],"CAMBIO"),
                      ([["oculta/entrada",firma,""]],"EXCLUIDA")):
        with closing(sqlite3.connect(":memory:")) as db, contexto() as (a,b):
            s=Censo()
            s.lector=a
            s.sql=db.execute
            s.sql("CREATE TABLE rutas(u,activo,firma,problema)")
            s.sql("INSERT INTO rutas VALUES('ruta:a',1,?,'')",(serializar(firma).decode(),))
            enviar(b,{})
            enviar(b,dict(final=True,datos=datos))
            def comprobar():
                list(s.revisar_vigencia())
            if err:
                rechazar(comprobar,err)
            else:
                comprobar()
            assert recibir(b)=={"op":"inicio"} and recibir(b)=={"op":"lote"}
    print("CENSO_FINAL_OK · alta, baja, cambio, repetición y exclusión detectados.")


def procesos():
    gib=1<<30
    assert tope_procesos(1,64*gib,"Equilibrado")==tope_procesos(2,64*gib,"Equilibrado")==1
    assert tope_procesos(16,64*gib,"Equilibrado")==15 and tope_procesos(64,256*gib,"Máxima precisión")==MAX_PROCESOS
    assert tope_procesos(16,0,"Equilibrado")==1 and tope_procesos(16,64*gib,"Ahorro")==1
    for libre in range(0,40*gib,gib//2):
        for perfil,p in PERFILES.items():
            for modelo,r in REDES.items():
                n=tope_procesos(32,libre,perfil,modelo)
                assert 1<=n<=p["procesos"] and (n==1 or n*p["mb"]+3000+r["mb"]<=libre>>20)
    print("PROCESOS_OK · un hilo libre, 3000 MiB y los pesos de cada red reservados y Ahorro con un proceso.")


def reinicio():
    a=["/m/Fotos",[41,900,"btrfs","0:41","/@home/Fotos","/dev/nvme0n1p2",1700000000123456789]]
    def cambia(i,v):
        b=[a[0],a[1].copy()]
        b[1][i]=v
        return b
    assert misma_carpeta(a,a) and misma_carpeta(a,cambia(0,57)) and misma_carpeta(a,cambia(3,"0:57"))
    assert misma_carpeta(a,cambia(5,"/dev/nvme1n1p2"))
    for i,v in ((1,901),(2,"ext4"),(4,"/@otro/Fotos"),(6,a[1][6]+1)):
        assert not misma_carpeta(a,cambia(i,v))
    assert not misma_carpeta(a,["/m/Otras",a[1]]) and not misma_carpeta(a,None)
    for nacimiento in (0,-1,None):
        assert not misma_carpeta(cambia(6,nacimiento),cambia(6,nacimiento))
    print("REINICIO_OK · disco renumerado admitido. Otra carpeta o fecha de creación rechazada.")


def ilegibles():
    """Un error de lectura separa un archivo. Varios seguidos detienen el trabajo."""
    class Lote(Inventario):
        def __init__(self,db,fallos):
            db.row_factory=sqlite3.Row
            self.sql=db.execute
            self.avance=dict(incidencias=0,hechos=0)
            self.fallos=fallos
        def escalar(self,q,d=()):
            return self.sql(q,d).fetchone()[0]
        def fase(self,*_):
            pass
        def confirmar(self):
            pass
        def incorporar(self,r):
            if r["u"] in self.fallos:
                raise self.fallos[r["u"]]
            self.sql("UPDATE rutas SET tipo='foto' WHERE u=?",(r["u"],))
            yield
            return True
    disco=OSError(5,"synthetic")
    n=40
    for fallos,error in (({3:disco,9:disco,39:disco},None),
                         ({i:disco for i in range(ERRORES_SEGUIDOS-1)},None),
                         ({i:disco for i in range(5,5+ERRORES_SEGUIDOS)},"DISCO"),
                         ({4:Fallo("CAMBIO")},"CAMBIO"),({4:Fallo("PROTECCION")},"PROTECCION")):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE rutas(u INTEGER,activo,tipo,problema,sha)")
            db.executemany("INSERT INTO rutas VALUES(?,1,'candidato','','')",((i,) for i in range(n)))
            s=Lote(db,fallos)
            def recorrido():
                for _ in s.identificar():
                    pass
            if error:
                try:
                    recorrido()
                except (Fallo,OSError) as e:
                    assert (e.codigo if isinstance(e,Fallo) else "DISCO")==error
                else:
                    raise AssertionError(error)
            else:
                recorrido()
                assert {r[0] for r in db.execute("SELECT u FROM rutas WHERE tipo='error' AND problema='DISCO'")}==set(fallos)
                assert s.avance==dict(incidencias=len(fallos),hechos=n) and s.escalar("SELECT count(*) FROM rutas WHERE tipo='foto'")==n-len(fallos)
    print("ILEGIBLES_OK · incidencias sueltas, disco averiado, cambio y protección.")


def ejemplares(t):
    """Si el primer ejemplar deja de leerse, una copia idéntica ocupa su lugar."""
    d=t/"iguales"
    d.mkdir()
    png=b"\x89PNG\r\n\x1a\n"+bytes(4096)
    for k in "abcd":
        (d/k).write_bytes(png+(b"distinto" if k=="d" else b"repetido"))
    class Copias(Inventario):
        def __init__(self,db,malos):
            db.row_factory=sqlite3.Row
            self.sql=db.execute
            self.avance=collections.Counter()
            self.malos=malos
            self.cotejadas={}
        def escalar(self,q,p=(),defecto=0):
            r=self.sql(q,p).fetchone()
            return r[0] if r and r[0] is not None else defecto
        def fase(self,*_):
            pass
        confirmar=fase
        def id(self,k):
            return k
        cod=leer=id
        def ruta_fd(self,r):
            if r["u"] in self.malos:
                raise Fallo("DISCO")
            return os.open(d/r["u"],DIR&~os.O_DIRECTORY)
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE rutas(u,ruta,activo,tipo,formato,problema,sha,gid,tam,firma)")
        db.execute("CREATE TABLE grupos(gid PRIMARY KEY,primero,n)")
        for k in "abcd":
            h=huella(os.stat(d/k))
            db.execute("INSERT INTO rutas VALUES(?,?,1,'candidato','','',NULL,NULL,?,?)",(k,k+".png",h[2],serializar(h).decode()))
        malos=set()
        s=Copias(db,malos)
        for r in db.execute("SELECT * FROM rutas ORDER BY u").fetchall():
            if r["u"]=="c":
                malos.add("a")
            assert [*s.incorporar(r)] is not None
        filas={r["u"]:(r["tipo"],r["problema"],r["gid"] is None,r["sha"] is None) for r in db.execute("SELECT * FROM rutas")}
        assert filas["a"]==("error","DISCO",True,True) and all(filas[k]==("foto","",False,False) for k in "bcd")
        assert sorted((r["primero"],r["n"]) for r in db.execute("SELECT * FROM grupos"))==[("b",2),("d",1)]
        assert s.avance["incidencias"]==1
    print("EJEMPLARES_OK · la copia sana se conserva y el archivo ilegible queda como incidencia.")


def escasez():
    """Sin memoria para otro trabajo se usan menos procesos. Ningún medio se pierde."""
    class Analisis(Inventario):
        def __init__(self,db,tope):
            db.row_factory=sqlite3.Row
            self.sql=db.execute
            self.opciones=dict(perfil="Equilibrado",procesos=8,ocr=False,caras=False,modelo="preciso")
            self.motor=dict(clip=True,ocr=False,caras=False)
            self.avance=collections.Counter()
            self.tope,self.vivos,self.maximo,self.vistos=tope,0,0,[]
            self.rumbo=Rumbo("analisis",{})
        def escalar(self,q,d=()):
            return self.sql(q,d).fetchone()[0]
        def id(self,k):
            return "x"
        def reloj(self):
            return 0
        def fase(self,*_):
            pass
        guardar=confirmar=anotar_busca=fase
        def resultado(self,g):
            return {}
        def cod(self,x):
            return "x"
        def ruta_fd(self,r):
            return os.open("/dev/null",os.O_RDONLY)
        def solicitar(self,fd,r):
            if self.vivos>=self.tope:
                raise Fallo("OCUPADO")
            self.vivos+=1
            self.maximo=max(self.maximo,self.vivos)
            a,b=canal()
            with b:
                enviar(b,dict(estado="OK",g=r["gid"]))
            return a
        def aplicar_resultado(self,g,res):
            assert res["g"]==g
            self.vivos-=1
            self.vistos.append(g)
    with cerrar(os.open("/dev/null",os.O_RDONLY)) as fd:
        firma=serializar(huella(os.fstat(fd))).decode()
    for tope in (8,3,1,0):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE rutas(u,gid,tipo,firma)")
            db.execute("CREATE TABLE grupos(gid,primero)")
            db.execute("CREATE TABLE resultados(gid,version,dato)")
            db.executemany("INSERT INTO rutas VALUES(?,?,'foto',?)",((i,i,firma) for i in range(50)))
            db.executemany("INSERT INTO grupos VALUES(?,?)",((i,i) for i in range(50)))
            s=Analisis(db,tope)
            def recorrido():
                for _ in s.analizar(False):
                    pass
            if tope:
                recorrido()
                assert sorted(s.vistos)==list(range(50)) and s.maximo==tope and not s.vivos
            else:
                rechazar(recorrido,"OCUPADO")
    print("ESCASEZ_OK · 50 medios con 8, 3 y 1 procesos. Sin memoria para ninguno se detiene.")


def reglas_vivas():
    """The kernel renews files in /proc under memory pressure. Their rules must survive."""
    import base as comun
    real=comun.B
    vistas=[]
    comun.B=types.SimpleNamespace(pf_restringir=lambda n,fds,modos:vistas.append(list(fds)) or 0)
    try:
        recinto.selector()
        assert recinto.SUJETOS==vistas[0] and len(vistas[0])==2
        for fd,p in zip(recinto.SUJETOS,("/proc/self/mountinfo","/proc/swaps")):
            t,u=os.fstat(fd),os.stat(p)
            assert (t.st_dev,t.st_ino)==(u.st_dev,u.st_ino)
            try:
                os.read(fd,1)
            except OSError:
                pass
            else:
                raise AssertionError("Solo sostiene la regla, no lee")
        # Las carpetas no lo necesitan y no quedan abiertas.
        recinto.limitar([("/proc",recinto.LECTURA)])
        try:
            os.fstat(vistas[1][0])
        except OSError:
            pass
        else:
            raise AssertionError("Descriptor abierto de más")
    finally:
        comun.B=real
        while recinto.SUJETOS:
            os.close(recinto.SUJETOS.pop())
    print("REGLAS_VIVAS_OK · dos archivos de /proc conservados sin permiso de lectura.")


if __name__=="__main__":
    os.umask(0o077)
    assert recinto.FLATPAK
    modelos()
    vision()
    censo()
    procesos()
    reinicio()
    ilegibles()
    escasez()
    reglas_vivas()
    with tempfile.TemporaryDirectory(dir=base/"build") as trabajo:
        espacios(Path(trabajo))
        vinculos(Path(trabajo))
        ejemplares(Path(trabajo))
    print("PROTECCIONES_OK")
