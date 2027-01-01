"""Prueba geométrica con vectores artificiales, sin imágenes ni identidades.

Check chaining, same-frame collisions, arrival order, names, joining by name,
separating and undoing. This is a numerical guard test, not a population
accuracy estimate.
"""
from pathlib import Path
import base64,json,math,os,random,sqlite3,sys
import numpy as np
raiz=Path(__file__).resolve().parents[1]
os.environ["PFSORTER_LIB"]=str(raiz/"build/barrera.so")
sys.path.insert(0,str(raiz/"pfsorter"))
from revision import Revision
from nombres import arreglar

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
        CREATE TABLE grupos(gid TEXT PRIMARY KEY, n INTEGER DEFAULT 1, privado INTEGER DEFAULT 0, similar TEXT DEFAULT '',
                            estado TEXT DEFAULT 'OK', primero TEXT DEFAULT 'u');
        CREATE TABLE personas(persona TEXT PRIMARY KEY,nombre TEXT);
        CREATE TABLE historial(lote INTEGER,gid TEXT,k INTEGER,antes TEXT);
        CREATE TABLE rostros(id TEXT PRIMARY KEY,gid TEXT,persona TEXT,vec TEXT,region TEXT,manual INTEGER);
        CREATE TABLE facial(b TEXT,id TEXT,PRIMARY KEY(b,id));
        CREATE TABLE decisiones_cara(id TEXT PRIMARY KEY,gid TEXT,persona TEXT);
        CREATE TABLE indice(b TEXT,gid TEXT,dh TEXT, PRIMARY KEY(b,gid));
        """)
        self.registros={}
        self.papeles=set()
        self.valores_guardados=dict(listo=True,epoca=0)
        self.opciones=dict(caras=True)
        self.avance=dict(hechos=0)
        self.resumen_actual=None
        self.fase=lambda *a:None
        self.confirmar=self.db.commit
        self.cargar=self.valores_guardados.get
        self.guardar=self.valores_guardados.__setitem__

    def sin_papeles(self,g):
        return g not in self.papeles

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
        return r[0] if r and r[0] is not None else defecto

    def foto(self,n,angulo,bits):
        self.sql("INSERT INTO grupos(gid) VALUES(?)",(n,))
        d={"vector":direccion(angulo),"meta":{"dh":"%016x"%bits}}
        self.registros[n]=d
        return d

    def resultado(self,n):
        return self.registros[n]

    def caras(self,**fotos):
        """Cada foto con los ángulos de sus caras. Dos caras a pocos grados son la misma persona."""
        for g,angulos in fotos.items():
            self.sql("INSERT OR IGNORE INTO grupos(gid) VALUES(?)",(g,))
            self.registros[g]=dict(caras=[[direccion(a),[.4,.3,.2,.1+a/1000]] for a in angulos])
        self.reunir()

    def reunir(self):
        for _ in self.juntar_caras():
            pass

    def grupos(self):
        """Las fotos de cada persona, sin sus claves."""
        r={}
        for g,p in self.sql("SELECT gid,persona FROM rostros WHERE persona<>'' ORDER BY gid"):
            r.setdefault(p,[]).append(g)
        return sorted(r.values())

    def de(self,g):
        return self.escalar("SELECT persona FROM rostros WHERE gid=?",(g,))

def run():
    x=Indice()
    # b está entre a y c, pero a y c no se parecen. No hace de puente.
    x.caras(a=[0],b=[35],c=[90])
    assert x.grupos()==[["a","b"],["c"]]
    # Dos caras de una misma foto nunca son la misma persona.
    x.caras(a=[0],b=[10],c=[90],d=[5,8])
    assert sorted(map(len,x.grupos()))==[1,1,3] and len({p for p, in x.sql("SELECT persona FROM rostros WHERE gid='d'")})==2
    x.db.close()
    # El resultado no depende del orden en que llegan las fotos.
    fotos={f"{p}{i}":[base+i*3] for p,base in (("u",0),("v",80),("w",160)) for i in range(7)}
    vistos=set()
    for semilla in range(6):
        x=Indice()
        orden=list(fotos)
        random.Random(semilla).shuffle(orden)
        x.caras(**{g:fotos[g] for g in orden})
        vistos.add(json.dumps(x.grupos()))
        x.db.close()
    assert len(vistos)==1 and [len(g) for g in json.loads(vistos.pop())]==[7,7,7]
    x=Indice()
    x.caras(a=[0],b=[10],c=[90],d=[95],e=[14])
    def decir(accion,p,**kw):
        return x.gestionar_cara(dict(accion=accion,persona=p,**kw))
    def deshacer():
        return x.accion(dict(accion="deshacer"))["cambios"]
    ana=x.de("a")
    assert decir("nombrar",ana,nombre="Ana")["persona"]==ana
    assert [p[1:] for p in x.personas()]==[["Ana",3],["",2]]
    # Una foto nueva se junta con quien ya tiene nombre, y el nombre no cambia de grupo.
    x.caras(f=[6])
    assert x.de("f")==ana and x.grupos()==[["a","b","e","f"],["c","d"]]
    # El mismo nombre, aunque cambien las tildes o las mayúsculas, junta dos grupos. Se puede deshacer.
    assert decir("nombrar",x.de("c"),nombre="ANÁ")["persona"]==ana and len(x.grupos())==1
    assert deshacer()==2 and x.grupos()==[["a","b","e","f"],["c","d"]]
    # Lo separado no vuelve a juntarse, ni al mirar todo otra vez.
    decir("separar",ana,grupos=["b","f"])
    assert x.de("b")==x.de("f")!=ana
    x.reunir()
    assert x.grupos()==[["a","e"],["b","f"],["c","d"]]
    x.caras(g=[2])
    assert x.de("g") in (ana,x.de("b"))
    # Lo que no es una cara deja de contar.
    decir("error",x.de("c"),grupos=["c"])
    x.reunir()
    assert x.de("c")=="" and ["d"] in x.grupos()
    # Las que salen una vez van aparte, salvo que tengan nombre.
    r=x.galeria_caras({})
    assert r["sueltas"]==1 and all(f["n"]>1 for f in r["filas"]) and [f["n"] for f in x.galeria_caras(dict(sueltas=True))["filas"]]==[1]
    decir("nombrar",x.de("d"),nombre="Luz")
    r=x.galeria_caras({})
    assert not r["sueltas"] and [f["nombre"] for f in r["filas"] if f["n"]==1]==["Luz"]
    # Unas fotos sueltas con el nombre de alguien, también con varias caras en una foto.
    x.caras(h=[40],i=[41,92],j=[47,52])
    antes=x.grupos()
    def asignar(grupos,nombre,**kw):
        r=decir("asignar",kw.pop("persona",""),grupos=grupos,nombre=nombre,**kw)
        return r["hechas"],r["dudosas"],r["vacias"],[c["id"] for c in r["caras"]]
    assert asignar(["h"],"Eva")==(1,0,0,[])
    eva=x.de("h")
    assert dict(x.sql("SELECT persona,nombre FROM personas"))[eva]=="Eva"
    # La cara de Eva es la que se le parece. En «j» hay dos iguales de parecidas y no se adivina.
    assert asignar(["i","noexiste"],"eva")==(1,0,1,[]) and x.sql("SELECT count(*) FROM rostros WHERE gid='i' AND persona=?",(eva,)).fetchone()[0]==1
    hechas,dudosas,_,caras=asignar(["j"],"Eva")
    assert (hechas,dudosas,len(caras))==(0,1,2)
    assert asignar(["j"],"Eva",cara=caras[1])[:2]==(1,0) and x.sql("SELECT persona FROM rostros WHERE id=?",(caras[1],)).fetchone()[0]==eva
    x.reunir()
    assert {g for g, in x.sql("SELECT gid FROM rostros WHERE persona=?",(eva,))}>={"h","i","j"}
    # Las más parecidas salen primero al preguntar quién es.
    assert [f["nombre"] for f in x.galeria_caras(dict(para=dict(grupos=["h"])))["filas"]][:1]==["Eva"]
    assert "Eva" not in [f["nombre"] for f in x.galeria_caras(dict(para=dict(persona=eva)))["filas"]]
    assert deshacer()==1 and deshacer()==1 and deshacer()==1 and eva not in dict(x.sql("SELECT persona,nombre FROM personas"))
    x.reunir()
    assert x.grupos()==antes
    # Un documento no aporta caras.
    x.papeles={"a"}
    x.reunir()
    assert not x.de("a")
    x.db.close()
    print("Rostros sintéticos · sin puentes, dos caras en una foto separadas y mismo resultado en cualquier orden.")
    print("Nombres, juntar por nombre, separar, descartar y deshacer comprobados. Lo decidido resiste otra pasada.")
    puestos=["María","Laura García","Alejandro","Ana","Ana 1"]
    for escrito,bueno in (("maria","María"),("Maira","María"),("Laura Garcái","Laura García"),("laura gracia","Laura García"),
                          ("Alejnadro","Alejandro"),("Ana 1","Ana 1")):
        assert arreglar(escrito,puestos)==(bueno,True),escrito
    # Un nombre de verdad no se cambia por otro sin preguntar.
    for escrito in ("Mario","Marta","Alejandra","Anna"):
        assert arreglar(escrito,puestos)[1] is False,escrito
    for escrito in ("Pedro","Laura","Ana 2",""):
        assert arreglar(escrito,puestos)==("",True),escrito
    print("Nombres mal escritos corregidos, y los que pueden ser de otra persona se preguntan.")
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
