"""Carpetas por tema, mover, privacidad de portadas y catálogos de la 1.0.

Invented rows only. The earlier catalog is written with the exact names and
numbers of 1.0, with and without a password, and reopened by this version.
"""
from pathlib import Path
import os,random,stat,sys,tempfile,traceback
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["OPENBLAS_NUM_THREADS"]="1"
from base import DIR,desvincular,vigencia,Fallo
import almacen,temas
from almacen import iniciar_privado
from motor import Motor

def firma(i,n=1):
    return [1,1000+i,100+i,17*10**17,17*10**17,stat.S_IFREG|0o600,n]

def alta(m,i,puntos,privado=0,estado="OK",tipo="foto",luz=100,nitidez=100,copias=1):
    g=m.id("g"+str(i))
    for j in range(copias):
        ruta=f"Lote/{i}-{j}.jpg"
        m.registrar(ruta,firma(i*10+j),"")
        u=m.id("ruta:"+ruta)
        m.sql("UPDATE rutas SET tipo=?,formato='jpg',gid=?,sha=? WHERE u=?",(tipo,g,m.cod("ab"*32),u))
        if not j:
            primero=u
    m.sql("INSERT INTO grupos(gid,primero,n,privado,estado,luz,nitidez) VALUES(?,?,?,?,?,?,?)",
          (g,primero,copias,privado,estado,luz,nitidez))
    res={"estado":estado,"puntos":{str(k):v for k,v in puntos.items()},"meta":{}}
    m.sql("INSERT INTO resultados VALUES(?,?,?)",(g,m.version,m.cod(res)))
    m.etiquetar(g,res)
    return g

def estados(m,g):
    return {k:a for k,a in m.sql("SELECT k,aceptada FROM etiquetas WHERE gid=?",(g,))}

def tabla():
    claves=[c[0] for c in temas.CARPETAS]
    assert len(set(claves))==len(claves) and set(temas.PALABRAS_CARPETA)<=set(claves)
    assert all(1<=k<=14 or 201<=k<=399 for k in temas.TEMAS) and set(range(1,15))<=set(temas.TEMAS)
    assert set(temas.ANTERIORES)==set(range(1,15)) and set(temas.PROTEGEN)<=set(temas.TEMAS)
    todas=[p for d in (temas.PALABRAS,temas.PALABRAS_CARPETA) for x in d.values() for p in x.split()]
    assert len(set(todas))==len(todas),sorted(p for p in set(todas) if todas.count(p)>1)
    for en in (False,True):
        rutas=[temas.ruta_copia(k,en) for k in temas.TEMAS]
        assert len({r.casefold() for r in rutas})==len(rutas)
        assert all(c==c.strip(" .") and c and len(c)<=40 and not set(c)&set('<>:"\\|?*') for r in rutas for c in r.split("/"))
        assert max(r.count("/") for r in rutas)==1
    print(len(temas.TEMAS),"temas y",len(claves),"carpetas. Rutas de copia únicas y válidas en los dos idiomas.")

def decidir(m):
    a=alta(m,1,{12:[.9,1],221:[.5,1],14:[.4,1]})
    b=alta(m,2,{12:[.5,1],221:[.45,1]})
    c=alta(m,3,{12:[.3,1]})
    d=alta(m,4,{4:[.95,1],11:[.95,3]},privado=1)
    assert estados(m,a)=={12:1} and estados(m,b)=={12:0} and estados(m,c)=={} and estados(m,d)=={4:1,11:1}
    # Un tema de referencia nunca se asigna solo.
    assert estados(m,alta(m,5,{2:[.9,1],3:[.9,1]}))=={}
    azar=random.Random(20)
    for i in range(400):
        p={k:[round(azar.random(),3),1] for k in azar.sample(sorted(temas.TEMAS),6)}
        e=estados(m,alta(m,100+i,p,privado=int(11 in p)))
        e.pop(11,None)
        assert len(e)<=1 and all(p[k][0]==max(v[0] for j,v in p.items() if j!=11 and temas.TEMAS[j][3]!="ref") for k in e)
    print("400 combinaciones al azar. Como mucho un tema por foto y siempre el de más evidencia.")

def cuadricula(m):
    m.sql("DELETE FROM grupos");m.sql("DELETE FROM etiquetas");m.sql("UPDATE rutas SET activo=0")
    azar=random.Random(7)
    esperado={}
    secretos=set()
    for i in range(1000,1600):
        k=azar.choice([12,221,14,231,6,4,7,10])
        v=azar.choice([.9,.8,.5,.2])
        privado=int(k in (4,7) or azar.random()<.25)
        estado="OK" if azar.random()>.05 else "ANALISIS"
        g=alta(m,i,{k:[v,1]},1 if estado!="OK" else privado,estado,luz=azar.choice([10,120]),copias=azar.choice([1,1,2]))
        if privado or estado!="OK":
            secretos.add(m.escalar("SELECT primero FROM grupos WHERE gid=?",(g,)))
        if v>=.68 and estado=="OK":
            esperado.setdefault(k,[0,0])[privado]+=1
    m.guardar("listo",True)
    m.guardar("epoca",m.cargar("epoca",0)+1)
    r=m.rejilla()
    hojas={h["k"]:h for c in r["carpetas"] for h in c["hojas"]}
    assert {k:[h["n"],h["protegidas"]] for k,h in hojas.items()}==esperado
    for c in r["carpetas"]:
        assert c["n"]==sum(h["n"] for h in c["hojas"]) and c["protegidas"]==sum(h["protegidas"] for h in c["hojas"])
        assert m.consulta(dict(carpeta_tema=c["c"],publicas=True))["total"]==c["n"]
        for h in c["hojas"]:
            f=m.consulta(dict(k=h["k"],estado_tema="aceptadas",publicas=True))
            assert f["total"]==h["n"] and not any(x["privado"] for x in f["filas"])
    portadas={x["portada"] for x in (*r["carpetas"],*hojas.values(),*r["propias"],r) if x["portada"]}
    assert portadas and not portadas&secretos
    assert any(not c["portada"] and c["protegidas"] for c in r["carpetas"])
    con_tema=sum(h["n"] for h in hojas.values())
    assert con_tema+sum(r["revisar"].values())==r["total"]==600
    for clave,vista in (("privadas","Revisión privada"),("dudosas","Por revisar"),("sin_tema","Sin clasificar"),("fallidas","No se pudo analizar")):
        assert m.consulta(dict(vista=vista))["total"]==r["revisar"][clave]>0
    print("Cuadrícula cotejada con las consultas. Ninguna portada privada. Con tema más las cuatro listas suman el total.")
    # Mover deja un solo tema y se deshace entero.
    g=m.sql("SELECT gid FROM etiquetas WHERE k=12 AND aceptada=1 AND gid IN (SELECT gid FROM grupos WHERE privado=0)").fetchone()[0]
    manual=lambda: sorted(tuple(x) for x in m.sql("SELECT k,v FROM manual WHERE gid=?",(g,)))
    m.accion(dict(accion="etiqueta",k=231,valor=1,grupos=[g]))
    antes=manual()
    m.accion(dict(accion="mover",k=10,valor=1,grupos=[g]))
    assert manual()==[(10,"1")] and estados(m,g)=={10:1}
    assert m.rejilla()["epoca"]==m.cargar("epoca")
    m.accion(dict(accion="deshacer"))
    assert manual()==antes and estados(m,g)=={231:1}
    m.accion(dict(accion="etiqueta",k=231,valor=-1,grupos=[g]))
    assert estados(m,g)=={231:-1,12:1}
    for k in temas.PROTEGEN:
        x=m.sql("SELECT gid FROM grupos WHERE privado=0").fetchone()[0]
        m.accion(dict(accion="mover",k=k,valor=1,grupos=[x]))
        assert m.escalar("SELECT privado FROM grupos WHERE gid=?",(x,))==1
        m.accion(dict(accion="mover",k=8,valor=1,grupos=[x]))
        assert m.escalar("SELECT privado FROM grupos WHERE gid=?",(x,))==1
    for q in (dict(carpeta_tema="otra"),dict(carpeta_tema="animales",k=12)):
        try:
            m.consulta(q)
        except Fallo as e:
            assert e.codigo=="SELECCION"
        else:
            raise AssertionError("Carpeta sin validar")
    print("Mover, deshacer y descartar. Un documento marcado a mano queda protegido aunque después cambie de tema.")

def migrar(clave):
    m=Motor(clave,["sintetico"])
    # Volver a escribir las categorías tal y como las creaba la 1.0.
    m.sql("DELETE FROM categorias");m.sql("DELETE FROM config WHERE k='temas'")
    for k,n in temas.ANTERIORES.items():
        m.sql("INSERT INTO categorias VALUES(?,?,.68)",(k,m.cod(n)))
    m.version="ANTERIOR/x";m.guardar("version",m.version)
    g=alta(m,1,{8:[.9,1]})
    m.guardar("listo",True)
    m.umbrales={k:u for k,_,u in m.categorias()}
    for i in range(3):
        m.categoria(dict(nombre="Propia "+str(i),umbral=.7))
    m.categoria(dict(k=8,nombre="Mis viajes",umbral=.5))
    m.sql("INSERT INTO categorias VALUES(127,?,.6)",(m.cod("Penúltima"),))
    m.accion(dict(accion="etiqueta",k=17,valor=1,grupos=[g]))
    m.accion(dict(accion="marca",valor=1,grupos=[g]))
    m.accion(dict(accion="tema",k=8,valor=1,grupos=[g]))
    manual=[tuple(x) for x in m.sql("SELECT * FROM manual ORDER BY gid,k")]
    m.cerrar()
    # Un corte a mitad del cambio deja el catálogo anterior intacto.
    previo=dict(almacen.ANTERIORES)
    almacen.ANTERIORES[14]=object
    leer,cuenta=almacen.Cofre.leer,[0]
    def corte(self,d):
        cuenta[0]+=1
        if cuenta[0]==9:
            raise OSError("corte")
        return leer(self,d)
    almacen.Cofre.leer=corte
    try:
        Motor(clave,["sintetico"])
    except OSError:
        pass
    else:
        raise AssertionError("El corte no se produjo")
    finally:
        almacen.Cofre.leer=leer
        almacen.ANTERIORES.clear();almacen.ANTERIORES.update(previo)
    for vuelta in range(2):
        m=Motor(clave,["sintetico"])
        n={k:(s,u) for k,s,u in m.categorias()}
        assert set(n)==set(temas.TEMAS)|{15,16,17,127}
        assert n[8]==("Mis viajes",.5) and n[12]==("Perros",.68) and n[17]==("Propia 2",.7) and n[221][0]=="Gatos"
        assert manual==[tuple(x) for x in m.sql("SELECT * FROM manual ORDER BY gid,k")]
        assert m.leer(m.sql("SELECT sha FROM rutas LIMIT 1").fetchone()[0])=="ab"*32
        m.umbrales={k:u for k,_,u in m.categorias()}
        if vuelta:
            assert m.categoria(dict(nombre="Última",umbral=.7)) and 128 in {k for k,_,_ in m.categorias()}
            try:
                m.categoria(dict(nombre="De más",umbral=.7))
            except Fallo as e:
                assert e.codigo=="LIMITE"
            else:
                raise AssertionError("Tema propio fuera de su rango")
            m.guardar("temas",temas.VERSION_TEMAS+1)
        m.cerrar()
    try:
        Motor(clave,["sintetico"])
    except Fallo as e:
        assert e.codigo=="CATALOGO"
    else:
        raise AssertionError("Se abrió un catálogo de una versión posterior")

def caso(base,clave):
    fd=os.open(base,DIR)
    desvincular([fd])
    s=iniciar_privado(fd)
    vigencia()
    if clave is None:
        tabla()
        m=Motor("",["sintetico"])
        m.umbrales={k:u for k,_,u in m.categorias()}
        m.referencias={}
        decidir(m)
        cuadricula(m)
        m.cerrar()
    else:
        migrar(clave)
        print("Catálogo de la 1.0",("con" if clave else "sin"),"contraseña. Decisiones, nombres y huellas conservados. Corte y versión posterior comprobados.")
    os.close(s)

if __name__=="__main__":
    assert __debug__ and os.getuid()!=0 and len(Path("/proc/net/dev").read_text().splitlines())==3
    for clave in (None,"","clave de ensayo"):
        with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
            pid=os.fork()
            if not pid:
                try:
                    caso(d,clave)
                except BaseException:
                    traceback.print_exc()
                    os._exit(45)
                sys.stdout.flush()
                os._exit(0)
            assert os.waitpid(pid,0)[1]==0
    print("CARPETAS_OK")
