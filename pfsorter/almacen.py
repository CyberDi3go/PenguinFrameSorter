"""Catálogo transaccional en un directorio dedicado. Se abre solo tras limitar el acceso a su carpeta."""
import ctypes as C
import contextlib
import os
import stat
import fcntl
import json
import hashlib
import sqlite3
import time
import secrets
from base import *
from temas import TEMAS,ANTERIORES,VERSION_TEMAS

SAL=16
sodio=C.CDLL("libsodium.so.23")
P=C.c_void_p
N=C.c_ulonglong
sodio.crypto_pwhash.argtypes=[P,N,P,N,P,N,C.c_size_t,C.c_int]
sodio.crypto_secretbox_easy.argtypes=[P,P,N,P,P]
sodio.crypto_secretbox_open_easy.argtypes=[P,P,N,P,P]
sodio.sodium_memzero.argtypes=[P,C.c_size_t]
sodio.sodium_mlock.argtypes=[P,C.c_size_t]
sodio.sodium_munlock.argtypes=[P,C.c_size_t]

class Cofre:
    """Cifra los campos privados con SecretBox y deriva la clave con Argon2id."""
    def __init__(self,clave,sal):
        comprobar(sodio.sodium_init()>=0 and len(sal)==SAL)
        self.k=None
        self.sal=sal
        if clave:
            comprobar(8<=len(clave)<=512,"CLAVE")
            b=clave.encode("utf-8")
            self.k=C.create_string_buffer(32)
            sodio.sodium_mlock(self.k,32)
            comprobar(sodio.crypto_pwhash(self.k,32,b,len(b),sal,3,64<<20,2)==0,"CLAVE")

    def __del__(self):
        if getattr(self,"k",None) is not None:
            sodio.sodium_memzero(self.k,32)
            sodio.sodium_munlock(self.k,32)

    def codificar(self,d):
        b=serializar(d)
        if self.k is None:
            return b
        n=secrets.token_bytes(24)
        c=C.create_string_buffer(len(b)+16)
        comprobar(sodio.crypto_secretbox_easy(c,b,len(b),n,self.k)==0)
        return n+c.raw

    def leer(self,b):
        if self.k is None:
            return json.loads(b)
        comprobar(isinstance(b,bytes) and len(b)>40,"CLAVE")
        p=C.create_string_buffer(len(b)-40)
        comprobar(sodio.crypto_secretbox_open_easy(p,b[24:],len(b)-24,b[:24],self.k)==0,"CLAVE")
        try:
            return json.loads(p.raw)
        finally:
            sodio.sodium_memzero(p,len(p))

    def id(self,s):
        # Los ID exportados son distintos incluso entre catálogos sin clave.
        clave=self.k.raw if self.k is not None else self.sal
        return hashlib.blake2b(os.fsencode(s),digest_size=16,key=clave).hexdigest()

ESQUEMA="""
CREATE TABLE IF NOT EXISTS config(k TEXT PRIMARY KEY, v BLOB NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS rutas(
 u TEXT PRIMARY KEY, ruta BLOB NOT NULL, carpeta TEXT, nombre TEXT, base TEXT, raiz TEXT,
 firma TEXT, fisico TEXT, tam INTEGER, tipo TEXT, formato TEXT, problema TEXT, sha BLOB, gid TEXT,
 conjunto TEXT DEFAULT '', relacion TEXT DEFAULT '', activo INT NOT NULL,
 extra BLOB, vinculo TEXT DEFAULT '', toma TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS r_grupo ON rutas(activo,gid,u,tipo);
CREATE INDEX IF NOT EXISTS r_tipo ON rutas(activo,tipo,tam);
CREATE INDEX IF NOT EXISTS r_nombre ON rutas(activo,nombre);
CREATE INDEX IF NOT EXISTS r_base ON rutas(activo,base);
CREATE INDEX IF NOT EXISTS r_set ON rutas(activo,conjunto);
CREATE INDEX IF NOT EXISTS r_live ON rutas(activo,vinculo);
CREATE TABLE IF NOT EXISTS resultados(gid TEXT PRIMARY KEY, version TEXT, dato BLOB) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS grupos(
 gid TEXT PRIMARY KEY, primero TEXT, n INT, privado INT DEFAULT 1, estado TEXT DEFAULT 'PENDIENTE',
 maximo REAL DEFAULT 0, fecha TEXT DEFAULT '', dispositivo TEXT DEFAULT '', w INT DEFAULT 0,h INT DEFAULT 0,
 duracion REAL DEFAULT 0,luz REAL DEFAULT 100,nitidez REAL DEFAULT 1000, similar TEXT DEFAULT '',
 marca INT DEFAULT 0, duda INT DEFAULT 0, vista INT DEFAULT 0);
CREATE INDEX IF NOT EXISTS g_prim ON grupos(primero);
CREATE INDEX IF NOT EXISTS g_simi ON grupos(similar);
CREATE INDEX IF NOT EXISTS g_priv ON grupos(privado,estado);
CREATE TABLE IF NOT EXISTS relaciones(a TEXT,b TEXT,clase TEXT,segura INT,PRIMARY KEY(a,b,clase)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS por_b ON relaciones(b);
CREATE TABLE IF NOT EXISTS categorias(k INTEGER PRIMARY KEY, nombre BLOB, umbral REAL);
CREATE TABLE IF NOT EXISTS etiquetas(gid TEXT,k INT,valor REAL,razon INT,aceptada INT,
 PRIMARY KEY(gid,k)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS e_buscar ON etiquetas(k,aceptada,gid);
CREATE TABLE IF NOT EXISTS manual(gid TEXT,k INT,v TEXT,PRIMARY KEY(gid,k)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS m_buscar ON manual(k,v);
CREATE TABLE IF NOT EXISTS historial(lote INTEGER,gid TEXT,k INT,antes TEXT,PRIMARY KEY(lote,gid,k)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS indice(b TEXT,gid TEXT,dh TEXT, PRIMARY KEY(b,gid)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS personas(persona TEXT PRIMARY KEY,nombre BLOB) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS rostros(id TEXT PRIMARY KEY,gid TEXT,persona TEXT,vec BLOB,region TEXT,manual INT DEFAULT 0) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS cara_grupo ON rostros(gid);
CREATE INDEX IF NOT EXISTS cara_persona ON rostros(persona);
CREATE TABLE IF NOT EXISTS facial(b TEXT,id TEXT,PRIMARY KEY(b,id)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS planes(id TEXT PRIMARY KEY,identidad BLOB,perfil TEXT,privados INT,
 fecha INT,sello BLOB,estado TEXT, instante INT);
CREATE TABLE IF NOT EXISTS salidas(plan TEXT,u TEXT,destino BLOB,indice TEXT,estado TEXT,token TEXT,
 resultado BLOB,error TEXT DEFAULT '',PRIMARY KEY(plan,u)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS salida_indice ON salidas(plan,indice);
CREATE TABLE IF NOT EXISTS incompletas(plan TEXT,u TEXT,datos BLOB);
CREATE INDEX IF NOT EXISTS anteriores ON incompletas(plan,u);
CREATE TABLE IF NOT EXISTS utilizados(gid TEXT PRIMARY KEY) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS decisiones_cara(
                     id TEXT PRIMARY KEY,gid TEXT,persona TEXT) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS dc_grupo ON decisiones_cara(gid);
CREATE INDEX IF NOT EXISTS r_carpeta ON rutas(carpeta,activo);
CREATE INDEX IF NOT EXISTS r_exacto ON rutas(raiz,activo);
"""
# Lo que no tienen los catálogos anteriores. Los datos para buscar con palabras.
# El diario de «Ordenar esta carpeta» permite devolver cada archivo a su sitio.
ESQUEMA_BUSCA="""CREATE TABLE IF NOT EXISTS busca(gid TEXT PRIMARY KEY, dato BLOB NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS orden(n INTEGER PRIMARY KEY,lote INT,de BLOB,a BLOB,estado TEXT);
"""
ESQUEMA_PREVIO,ESQUEMA=ESQUEMA,ESQUEMA+ESQUEMA_BUSCA

def restringir(db):
    """Solo las funciones utilizadas por el catálogo. También al reabrir una base."""
    for k,valor in ((sqlite3.SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION,False),
            (sqlite3.SQLITE_DBCONFIG_DEFENSIVE,True),
            (sqlite3.SQLITE_DBCONFIG_TRUSTED_SCHEMA,False),
            (sqlite3.SQLITE_DBCONFIG_ENABLE_TRIGGER,False),
            (sqlite3.SQLITE_DBCONFIG_ENABLE_VIEW,False),
            (sqlite3.SQLITE_DBCONFIG_DQS_DML,False),
            (sqlite3.SQLITE_DBCONFIG_DQS_DDL,False)):
        db.setconfig(k,valor)
        comprobar(db.getconfig(k)==valor)
    db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,32<<20)
    db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,1<<20)
    db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED,0)
    comprobar(db.getlimit(sqlite3.SQLITE_LIMIT_ATTACHED)==0)

def comprobar_esquema(db):
    """Contrastar antes de aplicar cambios. Devuelve si falta la tabla de búsqueda.

    The only accepted difference is a catalogue written before that table
    existed. Anything else is refused without changing the file.
    """
    def estructura(d):
        return [tuple(r) for r in d.execute(
            """SELECT type,substr(name,1,128),substr(tbl_name,1,128),substr(sql,1,4096)
               FROM main.sqlite_schema ORDER BY type,name LIMIT 128""")]
    actual=estructura(db)
    for esquema in (ESQUEMA,ESQUEMA_PREVIO):
        with contextlib.closing(sqlite3.connect(":memory:")) as patron:
            restringir(patron)
            patron.executescript(esquema)
            esperado=estructura(patron)
            if 0<len(esperado)<128 and actual==esperado:
                return esquema is ESQUEMA_PREVIO
    raise Fallo("CATALOGO")

def seguro(t,carpeta=False):
    comprobar(t.st_uid==os.getuid() and t.st_mode&0o077==0 and
              (stat.S_ISDIR(t.st_mode) if carpeta else stat.S_ISREG(t.st_mode) and t.st_nlink==1),"CATALOGO")

def iniciar_privado(raiz):
    if recinto.FLATPAK:
        recinto.datos(raiz,recinto.CATALOGO)
        with cerrar(os.open(".",DIR|NA)) as raiz_privada:
            recinto.espacio_propio(recinto.CATALOGO,raiz_privada)
            recinto.vaciar_resto(raiz_privada)
    else:
        encerrar(raiz)
    carpeta="Catalogo PenguinFrameSorter"
    try:
        os.mkdir(carpeta,0o700)
    except FileExistsError:
        pass
    d=os.open(carpeta,DIR)
    seguro(os.fstat(d),True)
    if recinto.FLATPAK:
        recinto.datos(d,recinto.CATALOGO)
    else:
        encerrar(d)
    proteger(lectura=False)
    comprobar(not B.sin_atributos())
    candado=os.open(".",DIR)
    fcntl.flock(candado,fcntl.LOCK_EX|fcntl.LOCK_NB)
    return candado

def misma_carpeta(a,b):
    """El núcleo puede renumerar un disco al reiniciar o volver a montarlo.

    Se exige la misma ruta, inodo, sistema de archivos, subvolumen y fecha de
    creación en nanosegundos. Solo cambian st_dev y el nombre del dispositivo.
    Las firmas de los archivos incluyen st_dev. Su contenido se vuelve a leer.
    """
    try:
        (ra,(_,ia,fa,_,sa,_,na)),(rb,(_,ib,fb,_,sb,_,nb))=a,b
    except (TypeError,ValueError):
        return False
    if fa==fb=="portal":
        # El portal calcula el inodo con el número del disco y no informa de la
        # fecha de creación. La ruta es la real del equipo. Los archivos con
        # otra firma se vuelven a leer.
        return ra==rb
    return type(na) is int and na>0 and [ra,ia,fa,sa,na]==[rb,ib,fb,sb,nb]

class Almacen:
    def abrir_archivo(self):
        self.archivo="memoria.sqlite"
        permitido={self.archivo,self.archivo+"-journal"}
        presentes=os.listdir(".")
        if recinto.FLATPAK and "memoria.sqlite" not in presentes:
            # Una copia que no acabó, de un catálogo anterior que ya no está.
            for k in set(presentes)&set(recinto.RESTOS):
                os.unlink(k)
                presentes.remove(k)
        for k in presentes:
            comprobar(k in permitido,"CATALOGO")
            seguro(os.stat(k,follow_symlinks=False))
        nuevo=not presentes
        if nuevo:
            os.close(os.open(self.archivo,os.O_CREAT|os.O_EXCL|os.O_RDWR|os.O_NOFOLLOW,0o600))
        else:
            comprobar(self.archivo in presentes,"CATALOGO")
        with cerrar(os.open(self.archivo,SOLO)) as d:
            seguro(os.fstat(d))
            if not nuevo:
                # Incluso una colisión con un archivo vacío se deja intacta.
                comprobar(os.fstat(d).st_size>=100 and os.pread(d,16,0)==b"SQLite format 3\x00" and
                          os.pread(d,4,68)==b"LCR1","CATALOGO")
        self.db=sqlite3.connect("file:memoria.sqlite?mode=rw",uri=True,timeout=0,isolation_level=None)
        return nuevo

    def __init__(self,clave,origen,memoria=False):
        self.origen=origen
        self.memoria=memoria
        if memoria:
            comprobar(not clave,"SOLO_RAM")
            self.db=sqlite3.connect(":memory:",isolation_level=None)
            self.db.execute("PRAGMA page_size=4096")
            comprobar(self.db.execute("PRAGMA max_page_count=32768").fetchone()[0]==32768)
            nuevo=True
        else:
            nuevo=self.abrir_archivo()
        restringir(self.db)
        antiguo=not nuevo and comprobar_esquema(self.db)
        self.db.row_factory=sqlite3.Row
        self.sql=self.db.execute
        self.db.executescript("""PRAGMA trusted_schema=OFF; PRAGMA temp_store=MEMORY;
         PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL; PRAGMA foreign_keys=ON;
         PRAGMA secure_delete=ON; PRAGMA cache_size=-32768; PRAGMA mmap_size=0;
         PRAGMA cell_size_check=ON; PRAGMA busy_timeout=1000;""")
        if memoria:
            comprobar(self.escalar("PRAGMA journal_mode")=="memory" and
                   self.escalar("PRAGMA temp_store")==2 and self.escalar("PRAGMA page_size")==4096 and
                   all(not x[2] for x in self.sql("PRAGMA database_list")))
        if nuevo:
            sal=secrets.token_bytes(SAL)
            self.cofre=Cofre(clave,sal)
            self.db.executescript("BEGIN IMMEDIATE; PRAGMA application_id=0x4c435231;"+ESQUEMA)
            self.sql("INSERT INTO config VALUES('sal',?)",(sal,))
            self.sql("INSERT INTO config VALUES('cerradura',?)",(bytes([bool(clave)]),))
            self.guardar("test","PFSORTER-1")
            self.guardar("origen",origen)
            self.guardar("exclusiones",{})
            self.guardar("epoca",0)
            self.guardar("temas",VERSION_TEMAS)
            for k,t in TEMAS.items():
                self.sql("INSERT INTO categorias VALUES(?,?,?)",(k,self.cofre.codificar(t[1]),.68))
            self.db.commit()
        else:
            comprobar(self.sql("PRAGMA quick_check(1)").fetchone()[0]=="ok","CATALOGO")
            comprobar(self.sql("SELECT v FROM config WHERE k='cerradura'").fetchone()[0]==bytes([bool(clave)]),"CLAVE")
            self.cofre=Cofre(clave,self.sql("SELECT v FROM config WHERE k='sal'").fetchone()[0])
            comprobar(self.cargar("test")=="PFSORTER-1","CLAVE")
            previo=self.cargar("origen")
            if previo!=origen:
                comprobar(misma_carpeta(previo,origen),"CATALOGO")
                self.guardar("origen",origen)
            if antiguo:
                for orden in ESQUEMA_BUSCA.splitlines():
                    self.sql(orden)
            self.renovar_temas()
        self.cod=self.cofre.codificar
        self.leer=self.cofre.leer
        self.id=self.cofre.id
        self.en_transaccion()
        self.version=self.cargar("version","")

    def renovar_temas(self):
        """Añade los temas nuevos a un catálogo anterior, en una transacción.

        Decisions, thresholds and names chosen by a person stay untouched. A
        catalog written by a later version is refused without changing it.
        """
        previa=self.cargar("temas",1)
        comprobar(type(previa) is int and 1<=previa<=VERSION_TEMAS,"CATALOGO")
        if previa==VERSION_TEMAS:
            return
        self.en_transaccion()
        try:
            for k,t in TEMAS.items():
                self.sql("INSERT OR IGNORE INTO categorias VALUES(?,?,?)",(k,self.cofre.codificar(t[1]),.68))
            for k,antiguo in ANTERIORES.items():
                nombre=self.sql("SELECT nombre FROM categorias WHERE k=?",(k,)).fetchone()
                if nombre and self.cofre.leer(nombre[0])==antiguo:
                    self.sql("UPDATE categorias SET nombre=? WHERE k=?",(self.cofre.codificar(TEMAS[k][1]),k))
            self.guardar("temas",VERSION_TEMAS)
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def escalar(self,consulta,datos=(),defecto=0):
        r=self.sql(consulta,datos).fetchone()
        return r[0] if r and r[0] is not None else defecto

    def en_transaccion(self):
        if not self.db.in_transaction:
            self.sql("BEGIN IMMEDIATE")

    def confirmar(self):
        self.db.commit()
        self.en_transaccion()

    def guardar(self,k,v):
        self.sql("INSERT OR REPLACE INTO config VALUES(?,?)",(k,self.cofre.codificar(v)))

    def cargar(self,k,defecto=None):
        d=self.sql("SELECT v FROM config WHERE k=?",(k,)).fetchone()
        return self.cofre.leer(d[0]) if d else defecto

    def cerrar(self):
        self.descartar_simulaciones()
        self.db.commit()
        self.db.close()

    def descartar_simulaciones(self):
        """Las simulaciones que nunca crearon copias no conservan destinos ni rutas."""
        self.sql("DELETE FROM salidas WHERE plan IN (SELECT id FROM planes WHERE estado='SIMULADO')")
        self.sql("DELETE FROM planes WHERE estado='SIMULADO'")

    def categorias(self):
        return [[k,self.leer(n),um] for k,n,um in self.sql("SELECT * FROM categorias ORDER BY k")]

    def resultado(self,gid):
        r=self.sql("SELECT dato FROM resultados WHERE gid=? AND version=?",(gid,self.version)).fetchone()
        return self.leer(r[0]) if r else {}

    def activas(self):
        return dict(self.sql("SELECT tipo,count(*) FROM rutas WHERE activo=1 GROUP BY tipo"))

    def incidir(self,u,razon):
        self.sql("UPDATE rutas SET problema=? WHERE u=?",(razon,u))

    def invalidar(self):
        self.recuento_fijo=self.resumen_actual=None
        self.guardar("listo",False)
        self.guardar("epoca",self.cargar("epoca",0)+1)
        self.sql("UPDATE rutas SET activo=0 WHERE activo=1")
        for t in ("grupos","relaciones","etiquetas","indice","facial","rostros"):
            self.sql(f"DELETE FROM {t}")
        self.confirmar()
