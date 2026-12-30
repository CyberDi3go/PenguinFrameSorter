"""Prueba geométrica con vectores artificiales, sin imágenes ni identidades.

Check ambiguity, same-frame collisions, chaining and manual decisions even
when every synthetic vector happens to hit the very same index bucket.
This is a numerical guard test, not a population accuracy estimate.
"""
from pathlib import Path
import base64,math,os,sqlite3,sys
import numpy as np
raiz=Path(__file__).resolve().parents[1]
os.environ["PFSORTER_LIB"]=str(raiz/"build/barrera.so")
sys.path.insert(0,str(raiz/"pfsorter"))
from revision import Revision

def direccion(angulo):
    v=np.full(128,0.00001,dtype="f")
    r=math.radians(angulo)
    v[-2:]=[math.cos(r),math.sin(r)]
    return base64.b64encode(v.astype("<f2").tobytes()).decode("ascii")

class Indice(Revision):
    def __init__(self):
        self.db=sqlite3.connect(":memory:")
        self.sql=self.db.execute
        self.db.executescript("""
        CREATE TABLE grupos(gid TEXT PRIMARY KEY, privado INTEGER DEFAULT 0, similar TEXT DEFAULT '');
        CREATE TABLE rostros(id TEXT PRIMARY KEY,gid TEXT,persona TEXT,vec TEXT,region TEXT,manual INTEGER);
        CREATE TABLE facial(b TEXT,id TEXT,PRIMARY KEY(b,id));
        CREATE TABLE decisiones_cara(id TEXT PRIMARY KEY,gid TEXT,persona TEXT);
        CREATE TABLE indice(b TEXT,gid TEXT,dh TEXT, PRIMARY KEY(b,gid));
        """)
        self.registros={}

    @staticmethod
    def id(s):
        return s

    @staticmethod
    def cod(s):
        return s

    @staticmethod
    def leer(s):
        return s

    def escalar(self,consulta,datos=(),defecto=0):
        r=self.sql(consulta,datos).fetchone()
        return r[0] if r else defecto

    def foto(self,n,angulo,bits):
        self.sql("INSERT INTO grupos(gid) VALUES(?)",(n,))
        d={"vector":direccion(angulo),"meta":{"dh":"%016x"%bits}}
        self.registros[n]=d
        return d

    def resultado(self,n):
        return self.registros[n]

    def incluir(self,n,angulo,persona=None):
        self.sql("INSERT OR IGNORE INTO grupos(gid) VALUES(?)",(n,))
        b=direccion(angulo)
        uid=self.id(n+"/cara/"+b)
        if persona is not None:
            self.sql("INSERT INTO decisiones_cara VALUES(?,?,?)",(uid,n,persona))
        self.asignar_rostro(n,b,[0,0,20,20])
        return self.escalar("SELECT persona FROM rostros WHERE id=?",(uid,))

def run():
    x=Indice()
    a=x.incluir("a",0)
    assert x.incluir("b",43)==a
    c=x.incluir("c",83)
    assert a!=c  # b bridges a and c but must not expand the automatic group
    d=x.incluir("d",42)
    assert d not in (a,c)
    assert x.incluir("e",89)==c
    assert x.incluir("e",82)!=c
    assert x.incluir("f",87,persona=a)==a
    assert x.incluir("g",85,persona="")==""
    x.db.close()
    y=Indice()
    p=y.incluir("a",13)
    y.sql("UPDATE grupos SET privado=1 WHERE gid='a'")
    assert y.incluir("b",14)!=p
    y.db.close()
    print("Rostros sintéticos · coincidencia directa, cadena rechazada, empate ambiguo y dos caras en la misma foto.")
    print("Decisión manual respetada, descarte respetado y referencia privada omitida.")
    z=Indice()
    for n,angulo,dh in (("x",0,0),("y",87,0),("z",5,15)):
        d=z.foto(n,angulo,dh)
        z.semejantes(n,n,d["meta"])
    assert sorted(z.sql("SELECT gid,similar FROM grupos"))==[("x","x"),("y",""),("z","x")]
    z.foto("w",6,2**14-1)
    assert not z.enlazar_similares("w","z",12)
    assert not z.escalar("SELECT similar FROM grupos WHERE gid='w'")
    z.db.close()
    print("Similares · huellas iguales con temas distantes separadas, cercanía doble admitida, deriva rechazada.")
    print("AGRUPACIONES_OK")

if __name__=="__main__":
    run()
