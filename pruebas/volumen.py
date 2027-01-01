#!/usr/bin/python3
"""H complementario. Registros sintéticos del catálogo, sin abrir ni generar medios."""
from pathlib import Path
import tempfile,sys,stat,os,base64,time,hashlib,resource,traceback
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["OPENBLAS_NUM_THREADS"]="1"
from base import B,DIR,desvincular,vigencia
from almacen import iniciar_privado
from motor import Motor
import numpy as np
import numpy.random,numpy.linalg

total=200_000
instante=time.monotonic
cero=instante()

def estado(*d):
    print(round(instante()-cero,3),"s",*d,"· máx RSS KiB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

def simular(m):
    # Estas etiquetas y estos descriptores NO son predicciones. Se introduce una
    # cantidad conocida para comprobar los índices de consulta y agrupación.
    rng=np.random.default_rng(108)
    caras=[]
    for _ in range(64):
        v=rng.normal(size=128)
        caras.append(base64.b64encode((v/np.linalg.norm(v)).astype("<f2").tobytes()).decode())
    m.opciones["caras"]=True
    m.motor={"caras":True}
    m.guardar("opciones",m.opciones)
    m.version="simulado"
    m.guardar("version",m.version)
    for i in range(total):
        video=i%10==0
        privado=i%5==0
        cara=i%40==1
        extension="mov" if video else "jpg"
        tipo="video" if video else "foto"
        ruta=f"Grupo {i//200}/entrada {i:06d}.{extension}"
        t=1720000000000000000+i
        m.registrar(ruta,[1,i+101,123456,t,t,stat.S_IFREG|0o600,1],"")
        u=m.id("ruta:"+ruta)
        g=m.id("registro"+str(i))
        m.sql("UPDATE rutas SET tipo=?,gid=? WHERE u=?",(tipo,g,u))
        m.sql("""INSERT INTO grupos(gid,primero,n,privado,estado,fecha,w,h,nitidez,luz)
              VALUES(?,?,1,?,'OK',?,1920,1080,110,?)""",(g,u,privado,"" if privado else "2021-08-03",i%256))
        d=dict(meta={},privado=privado,caras_verificadas=True,puntos={},estado="OK")
        if not privado:
            numero=i-1 if i%64==2 else i
            d["meta"]["dh"]=hashlib.sha256(str(numero).encode()).hexdigest()[:16]
            # El parecido exige además que coincida el contenido visual.
            if i%64 in (1,2):
                v=np.random.default_rng(numero).normal(size=128)
                d["vector"]=base64.b64encode((v/np.linalg.norm(v)).astype("<f2").tobytes()).decode()
        if cara:
            d["caras"]=[[caras[(i//40)%len(caras)],[.2,.3,.2,.3]]]
        m.sql("INSERT INTO resultados VALUES(?,?,?)",(g,m.version,m.cod(d)))
        for k,si in ((1,cara),(12,i%4==0),(5,i%3==0),(13,video),(11,privado)):
            if si:
                m.sql("INSERT INTO etiquetas VALUES(?,?,.85,1,1)",(g,k))
        if i%512==511:
            m.confirmar()
        if (i+1)%50000==0:
            estado("Grupos simulados",i+1)
    m.confirmar()
    m.propagar()
    t=instante()
    for j,_ in enumerate(m.indizar(),1):
        if j%40000==0:
            estado("Indexados",j)
    assert j==160000
    t2=instante()
    for _ in m.juntar_caras():
        pass
    estado("Caras reunidas en",round(instante()-t2,3),"s")
    m.guardar("listo",True)
    m.confirmar()
    estado("Índices completos en",round(instante()-t,3),"s, bytes del catálogo",os.stat(m.archivo).st_size)

def consultas(m):
    t=instante()
    b=m.totales()
    assert (b["rutas"],b["principales"],b["adicionales"],b["privadas"])==(total,total,0,40000)
    assert m.escalar("SELECT count(*) FROM rostros")==5000
    assert b["similares"]>=3700 and len(b["personas"])==64
    estado("Recuento en",round(instante()-t,3),"s. Rutas",b["rutas"],"privadas",b["privadas"],
           "parecidos",b["similares"],"personas simuladas",len(b["personas"]),"descriptores",5000)
    t=instante()
    assert m.totales()==b
    estado("Recuento de vuelta del visor en",round(instante()-t,5),"s")
    def consultar(caso,n,**kwargs):
        t=instante()
        r=m.consulta(kwargs)
        assert r["total"]==n,(caso,n,r["total"])
        for f in r["filas"]:
            if f["privado"]:
                assert not {"ruta","meta","etiquetas","caras","vector"}.intersection(f)
        assert len(r["filas"])==min(48,n-kwargs.get("pos",0))
        estado(caso,n,"resultados ·",round(instante()-t,4),"s")
        return r["filas"]
    pagina=consultar("Biblioteca",total)
    otra=consultar("Biblioteca, página siguiente",total,pos=48)
    ids=[d[0] for d in m.sql("SELECT primero FROM grupos ORDER BY privado,estado,rowid LIMIT 96")]
    assert ids==[f["u"] for f in pagina+otra] and len(set(ids))==96
    consultar("Final de biblioteca",total,pos=total-30)
    consultar("Filtro por carpeta",200,carpeta="Grupo 526")
    por_nombre=consultar("Nombre exacto",1,buscar="ENTRADA 142601.JPG")
    assert por_nombre[0]["ruta"]=="Grupo 713/entrada 142601.jpg"
    consultar("Filtro por fecha",160000,fecha="2021-08")
    # Cada foto lleva un solo tema, así que dos temas suman sus resultados.
    consultar("Consulta de dos etiquetas",sum(1 for i in range(total) if i%4==0 or i%3==0),buscar="perro junto al ordenador")
    consultar("Vídeos por categoría",20000,buscar="vídeos de loros")
    consultar("Solo marcadores",40000,vista="Revisión privada",pos=39700)
    consultar("Parecidos",b["similares"],vista="Similares y ráfagas")
    consultar("Galería de personas",5000,vista="Con personas")
    p,nombre,n=b["personas"][0]
    if not nombre:
        # La segunda vuelta reabre el catálogo y el nombre tiene que seguir ahí.
        nombre="Grupo de ensayo"
        m.gestionar_cara(dict(accion="nombrar",persona=p,nombre=nombre))
        assert m.accion(dict(accion="deshacer"))["cambios"]==n
        m.gestionar_cara(dict(accion="nombrar",persona=p,nombre=nombre))
        b=m.totales()
    assert next(x[1] for x in b["personas"] if x[0]==p)==nombre=="Grupo de ensayo"
    apariciones=consultar("Filtro de persona",n,persona=p)
    assert apariciones==consultar("Nombre de persona",n,buscar=nombre)
    assert all(not f["privado"] for f in apariciones)
    for f in apariciones:
        assert m.escalar("SELECT 1 FROM rostros WHERE persona=? AND gid=?",(p,f["gid"]))
    m.accion(dict(accion="marca",valor=1,todos=True,filtro={"persona":p}))
    try:
        assert m.totales()==b
        assert consultar("Marcadas por lote",n,vista="Conservadas")!=[]
        assert m.escalar("SELECT count(*) FROM grupos WHERE marca=1 AND gid NOT IN (SELECT gid FROM rostros WHERE persona=?)",(p,))==0
    finally:
        assert m.accion(dict(accion="deshacer"))["cambios"]==n
    assert m.consulta({"vista":"Conservadas"})["total"]==0

def ejecutar(base):
    assert os.getuid()==os.geteuid()!=0
    assert B.espacio()==0
    fd=os.open(base,DIR)
    desvincular([fd])
    sello=iniciar_privado(fd)
    vigencia()
    m=Motor("Cifrado solo de ensayo",["sintetico"])
    simular(m)
    consultas(m)
    m.cerrar()
    t=instante()
    m=Motor("Cifrado solo de ensayo",["sintetico"])
    estado("Reapertura con comprobación SQLite y clave",round(instante()-t,3),"s")
    consultas(m)
    m.cerrar()
    assert os.listdir("/")==["memoria.sqlite"]
    os.close(sello)
    estado("VOLUMEN_OK")

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or len(sys.argv)!=1:
        raise SystemExit("Exclusivo de un usuario de pruebas en espacio de nombres propio.")
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    libre=os.statvfs("/dev/shm")
    assert libre.f_bavail*libre.f_frsize>2<<30
    print("Escala simulada. Solo catálogo temporal, sin imágenes, sin inferencia y sin interfaz.",flush=True)
    with tempfile.TemporaryDirectory(prefix="pfsorter-registros-",dir="/dev/shm") as d:
        pid=os.fork()
        if not pid:
            try:
                ejecutar(d)
            except BaseException as e:
                traceback.print_exc()
                os._exit(50)
            os._exit(0)
        assert os.waitpid(pid,0)[1]==0
