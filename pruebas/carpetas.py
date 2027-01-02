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

def alta(m,i,puntos,privado=0,estado="OK",tipo="foto",luz=100,nitidez=100,copias=1,cerca=(),reparto=()):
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
    res={"estado":estado,"puntos":{str(k):v for k,v in puntos.items()},"cerca":list(cerca),"reparto":[list(x) for x in reparto],"meta":{}}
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
        # Lo sensible no se separa. Va con los papeles.
        assert temas.ruta_copia(11,en)==temas.ruta_copia(7,en)
        rutas=[temas.ruta_copia(k,en) for k in temas.TEMAS if k!=11]
        assert len({r.casefold() for r in rutas})==len(rutas)
        assert all(c==c.strip(" .") and c and len(c)<=40 and not set(c)&set('<>:"\\|?*') for r in rutas for c in r.split("/"))
        assert max(r.count("/") for r in rutas)==1
    print(len(temas.TEMAS),"temas y",len(claves),"carpetas. Rutas de copia únicas y válidas en los dos idiomas.")

def decidir(m):
    a=alta(m,1,{12:[.9,1],221:[.5,1],14:[.4,1]})
    b=alta(m,2,{12:[.5,1],221:[.45,1]})
    c=alta(m,3,{12:[.3,1]})
    d=alta(m,4,{4:[.95,1],11:[.95,3]},privado=1)
    # Ninguna foto se queda sin carpeta, por poco clara que sea.
    assert estados(m,a)==estados(m,b)==estados(m,c)=={12:1}
    # Cada foto en un solo sitio y nunca en uno aparte por ser sensible. La
    # protección se conserva en el grupo.
    assert estados(m,d)=={4:1} and m.escalar("SELECT privado FROM grupos WHERE gid=?",(d,))==1
    e=alta(m,6,{4:[.4,1],11:[.95,3]},privado=1)
    assert estados(m,e)=={4:1} and m.escalar("SELECT privado FROM grupos WHERE gid=?",(e,))==1
    assert estados(m,alta(m,57,{1:[.5,1],11:[.95,3]},privado=1))=={1:1}
    assert estados(m,alta(m,58,{11:[.95,3]},privado=1))=={281:1}
    # Si no se pudo analizar, no se inventa una carpeta.
    assert estados(m,alta(m,59,{},privado=1,estado="ANALISIS"))=={}
    # Si la persona dice que ahí no va, le toca la siguiente más probable.
    f=alta(m,60,{12:[.9,1]},cerca=[12,221,13])
    for k,queda in ((12,221),(221,13),(13,281),(281,1)):
        m.sql("INSERT INTO manual VALUES(?,?,'-1')",(f,k))
        m.etiquetar(f,m.resultado(f))
        assert {x for x,a in estados(m,f).items() if a==1}=={queda}
    # Un tema de referencia nunca se asigna solo.
    assert estados(m,alta(m,5,{2:[.9,1],3:[.9,1]}))=={281:1}
    azar=random.Random(20)
    for i in range(400):
        p={k:[round(azar.random(),3),1] for k in azar.sample(sorted(temas.TEMAS),6)}
        e=estados(m,alta(m,100+i,p,privado=int(11 in p)))
        assert 11 not in e and len(e)==1 and set(e.values())=={1} and all(k==281 and not any(j!=11 and temas.TEMAS[j][3]!="ref" for j in p) or p[k][0]==max(v[0] for j,v in p.items() if j!=11 and temas.TEMAS[j][3]!="ref") for k in e)
    print("400 combinaciones al azar. Un tema por foto, ni más ni menos, y siempre el de más evidencia.")

def aprender(m):
    """Un ejemplo corregido a mano cuenta según la escala del modelo."""
    import base64,numpy as np
    ejemplo=np.zeros(16,"f");ejemplo[0]=1
    antes=m.opciones
    m.referencias={(12,"1"):ejemplo[None]}
    try:
        for modelo,coseno,propone in (("preciso",.75,0),("preciso",.9,1)):
            m.opciones=dict(antes,modelo=modelo)
            g=alta(m,7,{})
            v=ejemplo*coseno;v[1]=(1-coseno**2)**.5
            m.etiquetar(g,dict(puntos={},vector=base64.b64encode(v.astype("<f2").tobytes()).decode()))
            assert (12 in estados(m,g))==bool(propone),(modelo,coseno)
            m.sql("DELETE FROM grupos WHERE gid=?",(g,));m.sql("DELETE FROM resultados WHERE gid=?",(g,))
        # De una foto en la que no se ve nada no se aprende.
        m.opciones,m.referencias=antes,{(291,"1"):ejemplo[None]}
        g=alta(m,7,{8:[.3,1]})
        m.etiquetar(g,dict(puntos={"8":[.3,1]},vector=base64.b64encode(ejemplo.astype("<f2").tobytes()).decode()))
        assert estados(m,g)=={8:1}
        m.sql("DELETE FROM grupos WHERE gid=?",(g,));m.sql("DELETE FROM resultados WHERE gid=?",(g,))
    finally:
        m.opciones,m.referencias=antes,{}
    print("Ejemplos corregidos a mano, con el umbral del modelo.")

def cuadricula(m):
    m.sql("DELETE FROM grupos");m.sql("DELETE FROM etiquetas");m.sql("UPDATE rutas SET activo=0")
    azar=random.Random(7)
    esperado,secretos,sobran={},set(),0
    for i in range(1000,1600):
        k=azar.choice([12,221,14,231,6,4,7,10])
        v=azar.choice([.9,.8,.5,.2])
        privado=int(k in (4,7) or azar.random()<.25)
        estado="OK" if azar.random()>.05 else "ANALISIS"
        copias=azar.choice([1,1,2])
        sobran+=copias-1
        g=alta(m,i,{k:[v,1]} if estado=="OK" else {},1 if estado!="OK" else privado,estado,luz=azar.choice([10,120]),copias=copias)
        if privado or estado!="OK":
            secretos.add(m.escalar("SELECT primero FROM grupos WHERE gid=?",(g,)))
        if estado=="OK":
            esperado.setdefault(k,[0,0])[0]+=1
            esperado[k][1]+=privado
    m.sql("UPDATE rutas SET tam=7 WHERE activo=1")
    m.guardar("listo",True)
    m.guardar("epoca",m.cargar("epoca",0)+1)
    r=m.rejilla()
    hojas={h["k"]:h for c in r["carpetas"] for h in c["hojas"]}
    assert {k:[h["n"],h["protegidas"]] for k,h in hojas.items()}==esperado
    assert r["repetidas"]==sobran and r["repetidas_bytes"]==7*sobran
    for c in r["carpetas"]:
        assert all(c[x]==sum(h[x] for h in c["hojas"]) for x in ("n","protegidas"))
        assert m.consulta(dict(carpeta_tema=c["c"]))["total"]==c["n"]
        for h in c["hojas"]:
            assert m.consulta(dict(k=h["k"],estado_tema="aceptadas"))["total"]==h["n"]
            assert m.consulta(dict(k=h["k"]))["total"]==h["n"]
    for x in (*r["carpetas"],*hojas.values()):
        assert x["portada"] and (not x["n"] or (x["portada"] in secretos)==(x["n"]==x["protegidas"]))
    assert sum(h["n"] for h in hojas.values())+r["fallidas"]==r["total"]==600
    assert m.consulta(dict(vista="No se pudo analizar"))["total"]==r["fallidas"]>0
    # Lo sensible solo trae ruta si se pide de forma expresa y nunca su vista sin pedirla.
    for revelar in (False,True):
        filas=m.consulta(dict(k=7),revelar)["filas"]
        assert filas and all(f["privado"] and ("ruta" in f)==revelar for f in filas)
    try:
        m.vista(dict(u=next(iter(secretos))))
    except Fallo as e:
        assert e.codigo=="PRIVADO"
    else:
        raise AssertionError("Vista sensible sin pedirla")
    print("Cuadrícula cotejada con las consultas. Las carpetas y lo que no se abrió suman el total. Portadas públicas primero.")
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
    for q in (dict(carpeta_tema="otra"),dict(carpeta_tema="animales",k=12),dict(k=12,estado_tema="candidatas"),
              dict(vista="Por revisar"),dict(vista="Sin clasificar")):
        try:
            m.consulta(q)
        except Fallo as e:
            assert e.codigo=="SELECCION"
        else:
            raise AssertionError("Carpeta sin validar")
    print("Mover, deshacer y descartar. Un documento marcado a mano queda protegido aunque después cambie de tema.")

def apartar(m):
    """Lo que la persona aparta no vuelve a mezclarse con su tema al ordenar."""
    g=m.sql("SELECT gid FROM grupos WHERE privado=0 AND estado='OK' AND gid IN (SELECT gid FROM etiquetas WHERE aceptada=1)").fetchone()[0]
    fila=m.sql("SELECT r.* FROM rutas r JOIN grupos g ON g.primero=r.u WHERE g.gid=?",(g,)).fetchone()
    sitio=lambda en=False,anio=False:m.sitio_final(fila,anio,en,False)[0]
    antes=sitio(),sitio(True)
    m.accion(dict(accion="marca",valor=1,grupos=[g]))
    assert (sitio(),sitio(True))==antes
    m.accion(dict(accion="marca",valor=-1,grupos=[g]))
    assert (sitio(),sitio(True))==("Apartadas","Set aside") and sitio(anio=True).startswith("Apartadas/")
    # Sin permiso para lo sensible, apartarlo no lo saca de su rama.
    m.sql("UPDATE grupos SET privado=1 WHERE gid=?",(g,))
    assert m.ubicacion(fila,False)["carpeta"].startswith("Privadas/") and "Apartadas" not in m.ubicacion(fila,False)["carpeta"]
    m.sql("UPDATE grupos SET privado=0 WHERE gid=?",(g,))
    m.accion(dict(accion="marca",valor=0,grupos=[g]))
    assert (sitio(),sitio(True))==antes
    print("Las apartadas van a su propia carpeta al ordenar, y al quitar la marca vuelven a su tema.")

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
        aprender(m)
        cuadricula(m)
        apartar(m)
        segunda_mirada(m)
        m.cerrar()
    else:
        migrar(clave)
        print("Catálogo de la 1.0",("con" if clave else "sin"),"contraseña. Decisiones, nombres y huellas conservados. Corte y versión posterior comprobados.")
    os.close(s)

def cotejo(m,vidas):
    """Lo claro sale ya. Lo dudoso solo si la segunda IA lo confirma, y siempre detrás."""
    import encargos
    import numpy as np
    m.cerrar_segunda()
    L=m.lote_prueba
    previos=m.parecido,m.leer_fichero,m.medios,m.memoria
    m.medios,m.memoria=True,False
    m.parecido=lambda frase:np.array({"algo":(.09,.07,.08,.06,.03,.05),"otra":(.01,.04,.01,.05,.01,.09)}.get(frase,[.01]*6),dtype="f4")
    m.leer_fichero=lambda:(L,None,None,None,[0]*6,[b""]*6)
    lista=lambda p:(m.atender_pedidos([p]),[g for g, in m.sql("SELECT gid FROM como ORDER BY orden")])[1]
    def seguir():
        while m.cotejo:
            m.paso_cotejo()
        return m.avance_cotejo
    try:
        fuerte,suave,amplio=(dict(frase="algo",**k) for k in (dict(cotejo=2),dict(cotejo=1),dict(amplio=True)))
        assert lista(fuerte)==[L[0]] and lista(suave)==[L[0],L[2]] and lista(dict(frase="algo"))==[L[0],L[2]]
        # Se corta a mitad y sigue con las que faltaban, de más a menos parecida.
        vidas[:]=[1,9]
        assert m.empezar_cotejo(dict(filtro=dict(pedidos=[fuerte])))=={"total":4,"hechos":0,"nuevas":0,"acabado":False}
        assert seguir()=={"total":4,"hechos":4,"nuevas":3,"acabado":True} and not vidas
        assert lista(fuerte)==[L[0],L[1],L[3],L[5]] and lista(suave)==lista(fuerte)
        # Lo que ella niega no vuelve como dudoso, y no se pregunta dos veces.
        assert L[2] not in lista(amplio) and m.empezar_cotejo(dict(filtro=dict(pedidos=[fuerte])))["total"]==0
        # Otra condición deja fuera las demás, también al mirar.
        m.cotejadas_de=None
        assert m.empezar_cotejo(dict(filtro=dict(pedidos=[dict(entre=L[:2]),fuerte])))["total"]==1
        m.parar_cotejo()
        assert m.empezar_cotejo(dict(filtro=dict(pedidos=[fuerte,dict(entre=L[:3])])))["total"]==2
        # «Las más recientes de…» van por fecha, y las que no tienen fecha al final.
        fechas,m.leer_fichero=["2020-05-01","","2024-01-02","2022-03-03","",""],lambda:(L,None,None,None,fechas,[b""]*6)
        m.atendidos=None
        ambas=dict(frase="algo",amplio=True)
        assert [lista(dict(ambas,fecha=x))[:2] for x in (1,-1)]==[[L[2],L[3]],[L[0],L[3]]] and lista(dict(ambas,fecha=1))[3:]!=[] and lista(ambas)[0]==L[0]
        assert lista(dict(fecha=-1))[:3]==[L[0],L[3],L[2]]
        m.leer_fichero=lambda:(L,None,None,None,[0]*6,[b""]*6)
        m.atendidos=None
        # Dejarla a medias no estropea lo siguiente. La respuesta atrasada se descarta.
        m.paso_cotejo()
        m.parar_cotejo()
        m.empezar_cotejo(dict(filtro=dict(pedidos=[fuerte])))
        assert seguir()["nuevas"]==3 and lista(fuerte)==[L[0],L[1],L[3],L[5]]
        # Solo mira lo que cabe en el resto del filtro: una carpeta, los vídeos, una persona…
        m.cotejadas_de=None
        bien,mal=m.predicado(dict(sin_calidad="Borrosa"),True),m.predicado(dict(calidad="Borrosa"),True)
        assert sum(m.sql("SELECT count(*)"+x[0],x[1]).fetchone()[0] for x in (bien,mal))==m.sql("SELECT count(*)"+(x:=m.predicado({},True))[0],x[1]).fetchone()[0]
        cuantas=lambda **f:m.empezar_cotejo(dict(filtro=dict(f,pedidos=[fuerte],vista="Biblioteca",pos=0,limite=1)))["total"]
        assert (cuantas(),cuantas(grupo=L[1]),cuantas(grupo=L[0]),cuantas(tipo="foto"),cuantas(tipo="video"))==(4,1,0,4,0)
        m.parar_cotejo()
        # Lo que no debe salir también lo comprueba ella cuando no está claro.
        m.cerrar_segunda()
        vidas[:]=[20]
        sin,previo=dict(sin="otra",cotejo=2),m.parecido
        assert lista(sin)==[L[0],L[2],L[4]]==lista(dict(sin,cotejo=1))==lista(dict(sin="otra"))
        assert m.empezar_cotejo(dict(filtro=dict(pedidos=[sin])))["total"]==2 and seguir()["nuevas"]==1
        assert lista(sin)==[L[0],L[2],L[4],L[1]] and lista(dict(sin="otra"))==[L[0],L[1],L[2],L[4]]
        # Si son demasiadas, mira las más dudosas y da por buenas las que apenas se parecen.
        m.cotejadas_de=None
        tope,encargos.COTEJA=encargos.COTEJA,2
        m.parecido=lambda frase:np.array((.01,.03,.02,.05,.01,.09),dtype="f4")
        assert lista(sin)==[L[0],L[4]] and m.empezar_cotejo(dict(filtro=dict(pedidos=[sin])))["total"]==2
        assert m.cotejadas_de=={"otra":{L[2]:False}} and seguir()["nuevas"]==1 and lista(sin)==[L[0],L[4],L[1],L[2]]
        encargos.COTEJA,m.parecido=tope,previo
        m.cotejadas_de=None
        ambas=dict(frase="algo",sin="otra",cotejo=2)
        assert lista(ambas)==[L[0]] and m.empezar_cotejo(dict(filtro=dict(pedidos=[ambas])))["total"]==3
        assert seguir()=={"total":3,"hechos":3,"nuevas":1,"acabado":True} and lista(ambas)==[L[0],L[1]]
        # La carpeta y las caras ya dicen que sale, aunque no se parezca.
        assert lista(dict(sin="perros"))==[g for g in L if estados(m,g).get(12)!=1]==[L[0],L[1],L[3],L[5]]
        m.sql("INSERT INTO rostros(id,gid,persona,region) VALUES('prueba',?,'','[]')",(L[4],))
        # Con dos personas valen las fotos donde salen las dos, o una cualquiera si se pide así.
        for i,(g,p) in enumerate(((L[0],"ana"),(L[2],"ana"),(L[2],"luis"),(L[4],"luis"))):
            m.sql("INSERT INTO rostros(id,gid,persona,region) VALUES(?,?,?,'[]')",("dos%d"%i,g,p))
        def quienes(**f):
            base,args,_=m.predicado(dict(f,vista="Biblioteca"),True)
            return {g for g, in m.sql("SELECT g.gid"+base,args)}
        salen=quienes(persona="ana"),quienes(persona="ana",junto=["luis"]),quienes(persona="ana",junto=["luis"],alguien=True)
        assert salen==({L[0],L[2]},{L[2]},{L[0],L[2],L[4]}),[sorted(map(L.index,x)) for x in salen]
        # Sin una persona, y sin nadie más que las que se nombran, tengan nombre o no. L[4] tiene otra cara sin nombre.
        salen=quienes(fuera=["ana"])&set(L),quienes(persona="ana",solos=True),quienes(persona="ana",junto=["luis"],solos=True),quienes(persona="luis",solos=True)
        assert salen==(set(L)-{L[0],L[2]},{L[0]},{L[2]},set()),[sorted(map(L.index,x)) for x in salen]
        # Lo que miden: forma, duración y peso.
        medidas=m.sql("SELECT gid,w,h,duracion FROM grupos").fetchall()
        for g,w,h,t in ((L[0],300,400,0),(L[1],400,300,0),(L[2],400,400,0),(L[3],1000,300,0),(L[4],1920,1080,400),(L[5],1080,1920,8)):
            m.sql("UPDATE grupos SET w=?,h=?,duracion=? WHERE gid=?",(w,h,t,g))
        mide=lambda **x:"".join(str(L.index(g)) for g in sorted(quienes(medidas=x)&set(L),key=L.index))
        assert (mide(forma="vertical"),mide(forma="horizontal"),mide(forma="cuadrada"),mide(forma="panoramica"))==("05","134","2","3")
        assert (mide(duracion=[300,0]),mide(duracion=[0,15]),mide(duracion=[5,500]),mide(peso=[1e12,0]),mide(peso=[0,1e12]))==("4","5","45","","012345")
        for mala in (dict(forma="otra"),dict(peso=[1]),dict(duracion=["1 OR 1",0]),dict(otra=1)):
            try:
                quienes(medidas=mala)
            except Exception:
                continue
            raise AssertionError(mala)
        for g,w,h,t in medidas:
            m.sql("UPDATE grupos SET w=?,h=?,duracion=? WHERE gid=?",(w,h,t,g))
        m.sql("DELETE FROM rostros WHERE id LIKE 'dos%'")
        assert lista(dict(sin="gente"))==L[:4]+L[5:]
        m.sql("DELETE FROM rostros WHERE id='prueba'")
        # Si no hay segunda IA, queda lo claro y nada se da por mirado.
        m.cerrar_segunda()
        m.cotejadas_de=None
        vidas[:]=[0]
        m.empezar_cotejo(dict(filtro=dict(pedidos=[fuerte])))
        assert seguir()["hechos"]==0 and lista(fuerte)==[L[0]]
    finally:
        m.parecido,m.leer_fichero,m.medios,m.memoria=previos
        m.cerrar_segunda()
    print("Cotejo de búsquedas. Lo confirmado entra detrás, lo negado no, y se puede cortar.")

def tira(m):
    """Un vídeo se mira entero, con momentos repartidos. Si alguno no se puede leer, con los demás."""
    pedidas,malos=[],set()
    def vista(q):
        pedidas.append(q)
        if q.get("t") in malos:
            raise OSError
        w,h=(40,30) if q["lado"]==512 else (80,60)
        return dict(w=w,h=h,_bin=bytes([int(q.get("t",99))+150])*(w*h*3))
    def entero(dato):
        paso=m.entero("u",dato)
        try:
            while True:
                next(paso)
        except StopIteration as e:
            return e.value
    antes,m.vista=m.vista,vista
    try:
        # Los refinamientos llegan desordenados.
        dato={"momentos":[[t,[]] for t in (0,10,20,30,40,5,25)]}
        v=entero(dato)
        assert [q["t"] for q in pedidas]==[0,10,25,40] and (v["w"],v["h"],v["varios"])==(80,60,True) and len(v["_bin"])==80*60*3
        # En orden de lectura, de izquierda a derecha y de arriba abajo.
        assert [v["_bin"][3*(80*y+x)] for y,x in ((0,0),(0,40),(30,0),(30,40))]==[150,160,175,190]
        malos.update((10,40))
        v=entero(dato)
        assert (v["w"],v["h"])==(80,30) and v["varios"] and [v["_bin"][3*x] for x in (0,40)]==[150,175]
        malos.update((0,))
        for d in (dato,{"momentos":[[3,[]]]},{}):
            pedidas.clear()
            v=entero(d)
            assert not v["varios"] and (v["w"],v["h"])==(80,60) and pedidas[-1]["lado"]==1024 and "t" not in pedidas[-1]
    finally:
        m.vista=antes

def juntar_miradas(asistente):
    """Cómo pregunta la más precisa y cómo se junta lo que reparte con lo que veía la primera."""
    hechas=[]
    clara,dudosa={"Aves":.99,"Animales":.01},{"Aves":.5,"Dibujos":.5}
    def contesta(reparte):
        def una(*q):
            hechas.append(q)
            return ("No",.9) if q[2].startswith("root ::=") else ("Un pájaro en una rama." if q[2][0]=="\n" else "",reparte)
        return una
    def s(*q,varios=False,reparte=clara):
        hechas.clear()
        return asistente.mirar(*q,varios,contesta(reparte))
    forma="root ::= x"
    assert s("ligera","entre","x",forma,[[14,.9]])==("No",.9,[]) and hechas==[("entre","x",forma)]
    assert s("fuerte","cotejar","x",forma,[])==("No",.9,[]) and hechas==[("cotejar","x",forma)]
    # Si entre las dos está claro, basta con una pregunta con todas las carpetas.
    tema,seguro,vistas=s("fuerte","entre","x",forma,[[14,.99]])
    assert (tema,len(hechas),vistas)==("Otras aves",1,[[[14,.99],[229,.01]]]) and seguro>asistente.FIRME and hechas[0][0]=="elegir"
    # Si no, describe la foto y vuelve a repartir. La tercera mirada enseña las carpetas al revés.
    tema,seguro,vistas=s("fuerte","elegir","","",[[241,.9]],reparte=dudosa)
    assert len(hechas)==len(vistas)==2 and seguro<asistente.FIRME and hechas[1][2][0]=="\n" and hechas[1][1].endswith(asistente.DESPACIO)
    assert len(s("fuerte","otra","","",[],reparte=dudosa)[2])==1 and [h[0] for h in hechas]==["otra"]
    lista,revés=(asistente.miradas("fuerte")[k] for k in ("elegir","otra"))
    assert revés[1].split("\n")==lista[1].split("\n")[::-1] and hechas[0][2]==revés[1]
    assert sorted(revés[0][1][0].split("\n"))==sorted(lista[0][1][0].split("\n"))
    # De un vídeo se avisa de que son varios momentos, en todas las preguntas y con los dos modelos.
    s("fuerte","entre","x","y",[[241,.9]],varios=True,reparte=dudosa)
    assert len(hechas)==2 and all(q[1].startswith("\n"+asistente.VARIOS) for q in hechas)
    assert s("ligera","entre","x",forma,[],varios=True) and hechas==[("entre",asistente.VARIOS+"x",forma)]
    # Al buscar basta con que salga en uno de ellos.
    assert all(s(x,"cotejar","x",forma,[],varios=True) and hechas==[("cotejar",asistente.ALGUNO+"x",forma)] for x in ("fuerte","ligera"))
    # Cuando coinciden no hay duda. Cuando no, cada una pesa y ninguna manda siempre.
    j=asistente.juntar
    for primera,vistas,queda in (([[1,.99]],[[[1,.99]]],1),([[234,.99],[211,.01]],[[[211,.6],[234,.4]]],234),([[234,.4],[211,.3]],[[[211,.98]]],211),
            # Un videojuego o un dibujo que solo ve la segunda y sin estar segura no basta.
            ([[241,.95]],[[[6,.7],[241,.3]]],241),([[281,.5],[271,.1]],[[[271,.6],[281,.4]]],281),([[6,.9]],[[[6,.95]]],6),
            # Con tres miradas cuentan las tres.
            ([[12,.5],[221,.5]],[[[12,.6],[221,.4]],[[221,.9],[12,.1]],[[221,.9],[12,.1]]],221)):
        assert j(primera,vistas)[0]==queda,(primera,vistas,j(primera,vistas))
    # Cuatro momentos de un vídeo juntos parecen un juego. Si solo lo ve la segunda, no lo es. Una partida grabada, sí.
    dudoso=([[253,.3],[6,.1]],[[[6,.7],[253,.02]]])
    assert j(*dudoso)[0]==6 and j(*dudoso,varios=True)[0]==253 and j([[6,.6],[241,.2]],[[[6,.97]]],varios=True)[0]==6
    # Lo que la persona ha negado no vuelve. Siempre queda un sitio, aunque no se sepa nada.
    assert j([[12,.9],[221,.05]],[[[12,.95],[221,.05]]],{12})[0]==221 and j([],[[]])[0] in asistente.ELEGIBLES.values()
    assert all(0<j([[a,.6]],[[[b,.7]]])[1]<=1 for a in (1,4,291) for b in (1,4,291))
    # «Hechas sin querer» solo cuando no se ve nada de verdad.
    assert j([[235,.9]],[[[235,.9],[291,.1]]])[0]==235 and j([[8,.3]],[[[291,.97]]])[0]==291
    # Lo que llega de otro proceso se comprueba.
    assert asistente.es_reparto([]) and asistente.es_reparto([[1,.5],[12,0]])
    assert not any(asistente.es_reparto(x) for x in (None,{},[[1,2.]],[[1,-.1]],[[999,.5]],[["1",.5]],[[1,.5],[1,.5]],[[1,.5],[1,.4]],[[1]],[[1,float("nan")]],[[True,.5]],[[1,.5]]*60))

# Lo que repartía la primera IA.
FACIL,DIFICIL=[[12,.9],[221,.1]],[[12,.5],[7,.4]]

def segunda_mirada(m):
    """La segunda red coloca todo lo suelto y corrige lo menos seguro. Se puede cortar y seguir."""
    import asistente,encargos,socket
    from base import enviar,recibir
    base=[g for g in m.por_repasar()]
    for g in base:
        r=m.resultado(g)
        r["repaso"]=0
        m.sql("UPDATE resultados SET dato=? WHERE gid=?",(m.cod(r),g))
    # La última se queda sin tema. La primera IA no veía nada claro.
    lote=[alta(m,900+i,{12:[.5 if i<5 else .2,1]},privado=i%2,cerca=[12,221,13]) for i in range(6)]
    # Lo que la primera daba por bueno se comprueba aparte, y solo con la IA más precisa.
    claras=[alta(m,911+i,{12:[v,1]},cerca=[12,221],reparto=r) for i,(v,r) in enumerate(((.9,DIFICIL),(.7,FACIL),(.95,DIFICIL)))]
    m.grafica,m.potencia=True,"auto"
    for g in m.por_comprobar():
        if g not in claras:
            # Las de otras pruebas quedan fuera de esta.
            m.sql("UPDATE etiquetas SET razon=9 WHERE gid=?",(g,))
    # Con la tarjeta las mira todas, y primero las menos seguras.
    assert m.por_comprobar()==[claras[1],claras[0],claras[2]]
    for m.grafica,m.potencia,n in ((True,"ligera",0),(False,"auto",0),(False,"maxima",2)):
        assert len(m.por_comprobar())==n
    m.grafica,m.potencia=False,"auto"
    d,otros=asistente.decidir,asistente.ELEGIBLES["Otros objetos"]
    # La ligera, en una duda, elige entre las tres. Lo claro no lo cambia.
    assert [d([12,221],.5,x) for x in (12,221,7,0)]==[12,221,12,12]
    assert [d([12,221],.7,x) for x in (221,7,12)]==[12,12,12]
    # Con la más precisa vale lo que sale de juntar las dos.
    assert [d([12,221],v,7,"fuerte") for v in (.2,.7,1.)]==[7]*3
    # Si la primera no veía nada, mira sin pistas. Nunca se queda sin sitio.
    for ia in ("ligera","fuerte"):
        assert [d([12,221],.2,221,ia),d([12,221],.2,7,ia),d([12,221],.2,0,ia),d([],0,0,ia)]==[221,7,otros,otros]
    juntar_miradas(asistente)
    # Cada carpeta tiene un nombre propio en la pregunta.
    assert sorted(asistente._TEMA_DE.values())==sorted(asistente.ELEGIBLES.values())
    # Un ejemplo que ha puesto la persona pesa más que la segunda.
    r=dict(m.resultado(claras[0]),repaso=221)
    m.etiquetar(claras[0],r)
    assert estados(m,claras[0])=={221:1}
    r["puntos"]={"12":[.9,5]}
    m.etiquetar(claras[0],r)
    assert estados(m,claras[0])=={12:1}
    m.etiquetar(claras[0],m.resultado(claras[0]))
    todas=lote+claras
    marca=["ligera"]
    respuestas=((12,.5),(221,.6),(0,.9),(221,.95),(12,.9),(13,.5))
    m.lote_prueba=lote
    assert m.por_repasar()==lote
    def vista(q):
        g=m.por_uid(q["u"])["gid"]
        assert q["revelar"] is True and q["lado"]==1024
        return {"w":1,"h":1,"_bin":bytes([todas.index(g),200,200])}
    # Cuántas fotos contesta cada proceso que se abre, uno tras otro.
    vidas=[3,0]
    def red(s,aguanta):
        try:
            for _ in range(aguanta):
                q=recibir(s)
                # Solo píxeles y temas. Ni rutas ni nombres.
                if q["clase"]=="cotejar":
                    assert set(q)<={"clase","frase","w","h","_bin"}
                    enviar(s,{"sale":q["_bin"][0]%{"algo":2,"otra":3}[q["frase"]]==(q["frase"]=="algo")})
                    continue
                i=q["_bin"][0]
                if i>=6:
                    assert set(q)<={"clase","temas","primera","w","h","_bin"}
                    if q["clase"]=="otra":
                        # Solo las que no quedaron claras.
                        assert i!=7
                        enviar(s,dict(tema=221,seguro=.5,ia=marca[0],vistas=[[[12 if i==6 else 7,.99]]]))
                        continue
                    assert q["clase"]=="entre" and q["temas"]==[12,221] and q["primera"]==(FACIL if i==7 else DIFICIL)
                    enviar(s,dict(tema=221,seguro=.8 if i==7 else .4,ia=marca[0],
                                  **({"vistas":[[[221,1.]]] if i==7 else [[[12,.5],[7,.5]]]*2} if marca[0]=="fuerte" else {})))
                    continue
                assert q["clase"]==("entre" if i<5 else "elegir") and q.get("temas")==([12,221,13] if i<5 else None)
                assert set(q)<={"clase","temas","primera","w","h","_bin"} and q["primera"]==[] and len(q["_bin"])==3
                enviar(s,dict(zip(("tema","seguro"),respuestas[i])))
        finally:
            os._exit(0)
    hijos=[]
    def abrir(*_):
        a,b=socket.socketpair()
        aguanta=vidas.pop(0)
        pid=os.fork()
        if not pid:
            a.close()
            red(b,aguanta)
        b.close()
        hijos.append(pid)
        return a
    previos=encargos.pedir,encargos.ipc,m.vista
    tira(m)
    encargos.pedir,encargos.ipc,m.vista=(lambda *a,**k:None),abrir,vista
    m.guardar("listo",True)
    try:
        # La red desaparece a mitad y tampoco vuelve al abrirla otra vez.
        # Lo ya mirado queda decidido y el resto sigue donde lo puso la primera.
        epoca=m.cargar("epoca",0)
        for _ in m.repasar():
            pass
        assert m.por_repasar()==lote[3:] and m.cargar("epoca")==epoca+1 and m.cargar("listo")
        assert [estados(m,g) for g in lote]==[{12:1},{221:1},{12:1},{12:1},{12:1},{12:1}]
        assert not vidas
        vidas[:]=[9]
        paso=m.repasar()
        while len(m.por_repasar())>2:
            next(paso)
        paso.close()
        assert m.por_repasar()==lote[4:]
        m.cerrar_segunda()
        # Si solo se había cerrado, se abre otra y sigue sin saltarse ninguna.
        vidas[:]=[1,9]
        for _ in m.repasar():
            pass
        assert not vidas
        assert not m.por_repasar() and [estados(m,g) for g in lote]==[{12:1},{221:1},{12:1},{221:1},{12:1},{13:1}]
        # La que se coloca por ser la más probable lo dice en sus detalles.
        assert [m.escalar("SELECT razon FROM etiquetas WHERE gid=?",(g,)) for g in lote]==[9,10,9,9,9,10]
        # Lo que dice la persona manda también sobre las dos redes juntas.
        m.sql("INSERT INTO manual VALUES(?,12,'-1')",(lote[0],))
        m.etiquetar(lote[0],m.resultado(lote[0]))
        assert estados(m,lote[0]).get(12)!=1
        m.sql("DELETE FROM manual WHERE gid=? AND k=12",(lote[0],))
        for _ in m.repasar():
            raise AssertionError("Ya no queda nada que mirar")
        # Las claras se comprueban con la IA más precisa. Si la tarjeta se queda con la ligera, no se tocan.
        m.cerrar_segunda()
        m.grafica=True
        vidas[:]=[9]
        for _ in m.repasar():
            pass
        assert [estados(m,g) for g in claras]==[{12:1}]*3 and len(m.por_comprobar())==3
        m.cerrar_segunda()
        marca[:]=["fuerte"]
        vidas[:]=[9]
        for _ in m.repasar():
            pass
        # Cada una queda donde dicen las dos juntas, con otra mirada a las difíciles, y ninguna se vuelve a preguntar.
        assert [estados(m,g) for g in claras]==[{12:1},{221:1},{7:1}] and not m.por_comprobar() and not m.por_rematar()
        assert all("vistas" not in m.resultado(g) for g in claras)
        m.cerrar_segunda()
        m.grafica=False
        vidas.clear()
        cotejo(m,vidas)
    finally:
        m.cerrar_segunda()
        encargos.pedir,encargos.ipc,m.vista=previos
        for h in hijos:
            os.waitpid(h,0)
    print("Segunda mirada. Coloca todo lo suelto, corrige solo si está segura, se corta y sigue, y la persona manda.")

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
