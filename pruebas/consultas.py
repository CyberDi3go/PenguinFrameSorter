"""Comparación de paginación e invalidación con el inventario de referencia en SQL."""
from pathlib import Path
import tempfile,sys,stat,os,traceback
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["OPENBLAS_NUM_THREADS"]="1"
from base import B,DIR,desvincular,vigencia,Fallo
from almacen import iniciar_privado
from motor import Motor

def probar(carpeta):
    assert B.espacio()==0
    fd=os.open(carpeta,DIR)
    desvincular([fd])
    sello=iniciar_privado(fd)
    vigencia()
    m=Motor("Prueba de navegación",["origen_de_ensayo"])
    m.opciones["caras"]=True
    m.version="simulado"
    # 250 grupos con 1, 2 o 3 entradas. No se fabrican fotografías.
    for i in range(250):
        g=m.id("prueba-"+str(i))
        n=i%3+1
        pri=None
        video=i%5==1
        for j in range(n):
            ruta=f"Grupo {i%8}/recuerdo {i}-{j}."+("MOV" if video else "PNG")
            m.registrar(ruta,[123,i*3+j,305+i,10,10,stat.S_IFREG|0o600,n],"")
            u=m.id("ruta:"+ruta)
            pri=u if j==n-1 else pri
            m.sql("UPDATE rutas SET tipo=?,formato=?,gid=? WHERE u=?",
                ("video" if video else "foto","mov" if video else "png",g,u))
        privado=i%7==0 or video
        estado="PENDIENTE" if i%16==3 else "ANALISIS" if i%13==3 else "OK"
        privado|=estado!="OK"
        m.sql("""INSERT INTO grupos(gid,primero,n,privado,estado,similar,duda,luz,nitidez,fecha,dispositivo,w,h,marca,maximo)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(g,pri,n,int(privado),estado,"" if privado or i%3 else m.id(str(i%6)),
            i%9==2,i%85,i%100,"" if privado else "201"+str(i%10)+"-07-14",
            m.id("Prueba "+str(i%4)),200+i*6,700,i%3-1,(i%10)/10))
        m.sql("INSERT INTO resultados VALUES(?,?,?)",
              (g,m.version,m.cod({"estado":estado,"puntos":{},"meta":{"dispositivo":"Prueba "+str(i%4)}})))
        if i%2==0:
            m.sql("INSERT INTO etiquetas VALUES(?,12,.8,1,1)",(g,))
        if i%3==0:
            m.sql("INSERT INTO etiquetas VALUES(?,5,.4,1,0)",(g,))
        if i%4==0 and not privado:
            m.sql("INSERT INTO rostros VALUES(?,?,?,x'01','[]',0)",(m.id("cara"+str(i)),g,"persona"))
        if i%12==3:
            m.sql("INSERT INTO manual VALUES(?,-1011,'-1')",(g,))
    m.guardar("listo",True)
    m.confirmar()
    for es,en in (("perro junto al ordenador","dog next to the computer"),
                 ("vídeos de loros","videos of parrots"),
                 ("Fotos de personas","People pictures"),
                 ("vídeo juegos","video games"),("animales","animals"),
                 ("apuntes","notes"),("fotos de viajes","travel photos"),
                 ("documentos sensibles","sensitive documents"),("capturas","screenshots")):
        def resultado(frase):
            return m.predicado({"vista":"Biblioteca","buscar":frase})
        assert resultado(es)==resultado(en)
    print("Nueve pares de consultas en español e inglés generan el mismo filtro.")
    # Each even item has a strong dog match. Every third item has a weak
    # device match, including some with a strong dog. Check exact sets.
    for k,n,aceptada in ((12,2,True),(5,3,False)):
        esperados={m.id("prueba-"+str(i)) for i in range(250) if i%n==0}
        actual="aceptadas" if aceptada else "candidatas"
        opuesto="candidatas" if aceptada else "aceptadas"
        for extra in (dict(estado_tema=actual),dict(confianza="Alta" if aceptada else "Baja"),
                      dict(estado_tema=actual,confianza="Alta" if aceptada else "Baja")):
            filas=[]
            for pos in (0,80):
                pagina=m.consulta(dict(k=k,pos=pos,limite=80,**extra))
                assert pagina["total"]==len(esperados)
                filas.extend(r["gid"] for r in pagina["filas"])
            assert set(filas)==esperados and len(filas)==len(esperados)
        assert m.consulta(dict(k=k,estado_tema=opuesto))["total"]==0
        assert m.consulta(dict(k=k,confianza="Candidata"))["total"]==(0 if aceptada else len(esperados))
        assert m.consulta(dict(k=k,confianza="Media"))["total"]==0
    for filtro in (dict(estado_tema="candidatas"),dict(k=12,estado_tema="otro"),
                   dict(k=-2),dict(k=True),dict(k=5,confianza="invalida")):
        try:
            m.consulta(filtro)
        except Fallo as e:
            assert e.codigo=="SELECCION"
        else:
            raise AssertionError("El filtro amplió la selección")
    print("Dos temas simultáneos. Estado y evidencia del tema correctos y cinco combinaciones inválidas rechazadas.")
    vistas=("Biblioteca","Repetidas","Todas las rutas","Con personas","Similares y ráfagas",
            "Revisión privada","Por revisar","Sin clasificar","No se pudo analizar","Apartadas","Conservadas")
    filtros=[{},{"buscar":"perro junto al ordenador"},{"k":12},{"k":5,"tipo":"video"},
             {"calidad":"Oscuras"},{"calidad":"Borrosa","k":5},{"calidad":"Resolución baja"},
             {"persona":"persona"},{"fecha":"2014"},{"confianza":"Candidata"},{"reserva":1},
             {"confianza":"Alta"},{"confianza":"Media"},{"confianza":"Baja"},
             {"k":5,"estado_tema":"candidatas"},{"k":12,"estado_tema":"aceptadas"},
             {"k":5,"estado_tema":"candidatas","confianza":"Baja","buscar":"perro"},
             {"carpeta":"Grupo 3"},{"dispositivo":"Prueba 2"},{"grupo":m.id("prueba-3")},
             {"buscar":"RECUERDO 3-0.PNG"},{"buscar":"RECUERDO 5-2.PNG"}]
    cnt=0
    for muestra in (False,True):
        m.guardar("muestra",muestra)
        for v in vistas:
            orden={"Repetidas":"r.gid,r.u","Similares y ráfagas":"g.similar,g.gid","Todas las rutas":"r.gid,r.u",
                  "No se pudo analizar":"g.rowid"}.get(v,"g.fecha DESC,g.rowid")
            for f in filtros:
                consulta=dict(f,vista=v)
                clausula,args,reducida=m.predicado(consulta)
                assert not reducida
                ref=[u for u, in m.sql("SELECT r.u"+clausula+" ORDER BY "+orden,args)]
                for pos in (0,15,200):
                    r=m.consulta(dict(consulta,limite=15,pos=pos))
                    assert r["total"]==len(ref) and [d["u"] for d in r["filas"]]==ref[pos:pos+15],(muestra,v,f,pos)
                    assert not any(d["privado"] and ("ruta" in d or "etiquetas" in d) for d in r["filas"])
                    cnt+=1
    print(cnt,"páginas cotejadas con la consulta completa. Cero discrepancias de orden, recuento o selección.")
    m.guardar("muestra",False)
    for campo,esperados in (("carpeta",8),("fecha",8),("dispositivo",4)):
        datos=m.valores(dict(campo=campo))
        lista=datos["filas"]
        assert not datos["mas"] and len(lista)==esperados,(campo,len(lista))
        assert sum(d["n"] for d in lista)==m.escalar("""SELECT count(*) FROM rutas r JOIN grupos g
                                               ON r.gid=g.gid WHERE r.activo=1 AND g.privado=0 AND g.estado='OK'""")
        for d in lista:
            condicion={campo:d["nombre"],"vista":"Todas las rutas"}
            a=m.consulta(condicion)
            assert sum(not r["privado"] for r in a["filas"])<=d["n"]
            if campo=="carpeta":
                assert d["clave"]==m.id(d["nombre"])
                b=m.consulta(dict(vista="Todas las rutas",carpeta_id=d["clave"]))
                assert a==b
    print("Listas de carpetas, meses y cámaras cotejadas. Solo se contaron rutas activas y públicas.")
    previo=m.totales()
    assert previo["por_categoria"]=={5:84,12:125} and previo["candidatas"]=={5:84}
    assert previo["rutas"]==499 and previo["principales"]==250 and previo==m.totales()
    m.guardar("posicion",91)
    assert m.totales()["pos"]==91
    m.categoria(dict(k=5,nombre="Ilustración de prueba",umbral=.32))
    assert m.totales()["etiquetas"]>previo["etiquetas"]
    assert m.totales()["personas"][0][2]>1
    p=next(iter(m.consulta({"persona":"persona"})["filas"]))
    m.accion(dict(accion="etiqueta",valor=1,k=11,grupos=[p["gid"]]))
    ahora=m.totales()
    assert ahora["privadas"]==previo["privadas"]+1
    assert ahora["personas"][0][2]+1==previo["personas"][0][2]
    m.invalidar()
    try:
        m.valores({"campo":"carpeta"})
    except Exception as e:
        assert getattr(e,"codigo","")=="REVISION"
    else:
        raise AssertionError("El perfil inválido ofreció valores")
    fin=m.totales()
    assert fin["rutas"]==fin["principales"]==fin["privadas"]==0 and not fin["personas"]
    assert not m.consulta({})["filas"] and not m.consulta({"vista":"Todas las rutas"})["filas"]
    m.cerrar()
    os.close(sello)
    print("Cifrado, cambio de posición, umbral, protección sobrevenida e invalidación de perfil comprobados.")

if __name__=="__main__":
    assert __debug__ and os.getuid()!=0 and len(Path("/proc/net/dev").read_text().splitlines())==3
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        pid=os.fork()
        if not pid:
            try:
                probar(d)
            except Exception:
                traceback.print_exc()
                os._exit(45)
            sys.stdout.flush()
            os._exit(0)
        assert os.waitpid(pid,0)[1]==0
