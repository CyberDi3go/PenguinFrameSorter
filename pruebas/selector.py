#!/usr/bin/python3
"""No real folders. Exercise both languages and the Qt signals off screen.
Prueba con rutas ficticias. Cualquier consulta no pedida hace fallar el ensayo.
"""
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")

BASE="/Archivo/Originales"
HIJA=BASE+"/Álbum de muestra"
LIMITES=(BASE,"/Archivo/Catalogos","/Archivo/Copias")
INVALIDAS=("","/Archivo//Originales","//maquina/recurso","file:///coleccion","../otra","x",
           BASE+"/./mes",BASE+"/..",BASE+"/doble//",BASE+"/\n",BASE+"/\u202e",
           BASE+"/"+"o"*256,BASE+"/"+"ü"*128,BASE+"/"+"a/"*256,BASE+"/"+"x"*5000)

class Bus:
    def __init__(self):
        self.peticiones=[]
    def ahora(self,operacion,*,ruta,desde):
        self.peticiones.append((operacion,ruta,desde))
        if ruta==BASE:
            return dict(rutas=["Álbum de muestra"] if not desde else ["Época"],mas=not desde)
        if ruta==HIJA or ruta=="/":
            return dict(rutas=[],mas=False)
        raise Fallo("LOCAL")

def pegar():
    assert rutas_escritas("\n\n",BASE)==set()
    assert rutas_escritas("Uno\n"+BASE+"/Dos/\nAño/Niños\nUno\n\n.privado",BASE)=={
            "Uno","Dos","Año/Niños",".privado"}
    invalidas=("*","?","[abc]","A/./B","A/../B","/","//servidor","\\\\servidor","file:/tmp",
               "Documentos\\Archivo","~","~/dato","smb:carpeta","NFS:externa","A\x00z",
               BASE,BASE+"/",BASE+"-antiguo/datos","A//","Foo//dos","Final "," B","a/ b",
               "a\tb","uno/\u202e","x"*256,"a/"*256+"b","a/"+"ü"*128)
    for p in invalidas:
        try:
            rutas_escritas("Valida\n"+p+"\nOtra",BASE)
        except ValueError as e:
            assert e.args==(2,)
        else:
            raise AssertionError("Se aceptó una línea ambigua")
    for p in ("a"*65537,"\n".join(map(str,range(4097)))):
        try:
            rutas_escritas(p,BASE)
        except Fallo as e:
            assert e.codigo=="TOPE_EXCLUSIONES"
        else:
            raise AssertionError("Faltó un límite")
    print("Rutas literales ·",len(invalidas),"rechazos, dos límites y varias altas sin accesos")

def perfiles(idioma):
    """No opener or real paths. Cross every supported grant profile with swap."""
    elegir_idioma(idioma)
    for n in range(4):
        for swap in (False,True):
            padre=QWidget()
            padre.bus=Bus()
            padre.info_modelos=lambda:None
            padre.destino=LIMITES[2] if n==3 else ""
            padre.preferencias={}
            padre.bts={}
            padre.recordar=lambda **k:None
            padre.galeria=SimpleNamespace(res=dict(principales=1,adicionales=0,tipos={},privadas=0))
            rutas=tuple(r if i<n else "" for i,r in enumerate(LIMITES))
            padre.info=dict(propio=False,elegible=False,carpetas_fp=rutas,montadas_fp=list(map(bool,rutas)),swap=swap,
                modelos={"preciso.onnx":True,"preciso-texto.onnx":True,"preciso-fichas.q8":True,"preciso-palabras.model":True,"charla.gguf":True,"charla-ojos.gguf":True,"yunet.onnx":True,"sface.onnx":True},
                cpu=4,ram=4*2**30,ocr=True)
            p=Portada(padre)
            p.origen.setText(rutas[0])
            p.trabajo.setText(rutas[1])
            p.cargar(padre.info)
            b=EntradaIA(padre)
            b.cargar(padre.info)
            b.frase.setText("playa al atardecer" if idioma=="es" else "beach at sunset")
            assert not b.avanzar.isEnabled() and not p.avanzar.isEnabled()
            assert p.elegir_origen.text()==b.elegir.text()==("Elegir…" if idioma=="es" else "Choose…")
            assert p.ram.isChecked()==(n==1 and not swap)
            assert p.ram.isEnabled()!=swap
            if n==1 and swap:
                assert "Catalogos" in p.advertencia.text()
            for w in (p.origen,p.trabajo,b.origen):
                antes=w.text()
                QTest.keyClick(w,Qt.Key_Backspace)
                assert w.isReadOnly() and w.text()==antes
            p.solo.setChecked(True)
            b.solo.setChecked(True)
            assert b.avanzar.isEnabled()==(n>0 and not swap)
            assert p.avanzar.isEnabled()==(n>=2 or (n==1 and not swap))
            assert bool(p.falta.text())!=p.avanzar.isEnabled()
            if n>=2 and not swap:
                p.ram.click()
                assert p.ram.isChecked() and p.avanzar.isEnabled() and not p.trabajo.text()
                p.ram.click()
                assert p.trabajo.text()==rutas[1] and p.avanzar.isEnabled()
            c=Copias(padre)
            assert c.destino.isReadOnly() and c.ok.isEnabled()==(n==3)
            for w in (p.origen,b.origen,c.destino):
                w.setText(HIJA)
            assert not b.avanzar.isEnabled() and not p.avanzar.isEnabled() and not c.ok.isEnabled()
            if n==3:
                padre.info["montadas_fp"]=[False]*3
                p.origen.setText(BASE)
                b.origen.setText(BASE)
                assert not b.avanzar.isEnabled() and not p.avanzar.isEnabled()
                assert not Copias(padre).ok.isEnabled()
            assert not padre.bus.peticiones
    print(idioma,"· cuatro perfiles Flatpak con y sin intercambio. Sin aperturas. Origen, catálogo, búsqueda y copias.")

def comprobar(idioma):
    elegir_idioma(idioma)
    padre=QWidget()
    padre.info_modelos=lambda:None
    padre.bus=Bus()
    padre.info=dict(carpetas_fp=LIMITES,montadas_fp=[True]*3)
    padre.destino=LIMITES[2]
    padre.preferencias={}
    padre.bts={}
    padre.recordar=lambda **k:None
    padre.galeria=SimpleNamespace(res=dict(principales=1,adicionales=0,tipos={},privadas=0))
    d=Selector(padre,"Prueba",BASE,BASE)
    llamadas=padre.bus.peticiones
    assert not llamadas and not d.actual and not d.elegir.isEnabled()
    d.usar()
    d.subir()
    for ruta in (*INVALIDAS,"/",BASE+"2",LIMITES[1],LIMITES[2]):
        d.camino.setText(ruta)
        d.camino.returnPressed.emit()
        d.usar()
        assert not llamadas and not d.actual and d.result()==0 and d.lista.count()==0
    d.camino.setText(BASE+"/")
    assert not llamadas
    QTest.keyClick(d.camino,Qt.Key_Return)
    assert llamadas==[("carpetas",BASE,"")] and d.lista.count()==1 and d.elegir.isEnabled()
    assert not d.arriba.isEnabled() and not d.mas.isHidden() and d.result()==0
    d.mas.click()
    assert d.lista.count()==2 and d.mas.isHidden()
    assert llamadas[-1]==("carpetas",BASE,"Álbum de muestra")
    d.lista.itemDoubleClicked.emit(d.lista.item(0))
    assert d.actual==HIJA and d.lista.count()==0 and d.arriba.isEnabled()
    d.arriba.click()
    assert llamadas[-2:]==[("carpetas",HIJA,""),("carpetas",BASE,"")]
    d.camino.setText(BASE+"/cambio")
    assert not d.actual and not d.desde and d.lista.count()==0 and not d.elegir.isEnabled()
    d.abrir(True)
    d.usar()
    assert d.result()==0 and len(llamadas)==4
    d.abrir()
    assert not d.actual and not d.elegir.isEnabled() and len(llamadas)==5
    d.camino.setText(HIJA)
    d.abrir()
    d.elegir.click()
    assert d.result()==d.Accepted and d.actual==HIJA and len(llamadas)==6
    libre=Selector(padre,"Prueba","/")
    assert len(llamadas)==6
    libre.abrir()
    libre.usar()
    assert llamadas.pop()==("carpetas","/","") and libre.result()==0
    assert not libre.elegir.isEnabled() and not libre.arriba.isEnabled()
    padre.preferencias={}
    padre.bts={}
    padre.recordar=lambda **k:None
    p=Portada(padre)
    p.solo.setChecked(True)
    c=Copias(padre)
    for ruta in (*INVALIDAS,"/"):
        p.origen.setText(ruta)
        p.trabajo.setText(LIMITES[1])
        assert not p.avanzar.isEnabled()
        p.trabajo.setText(ruta)
        p.origen.setText(HIJA)
        assert not p.avanzar.isEnabled()
        c.destino.setText(ruta)
        c.simular()
        assert not c.ok.isEnabled() and not c.result()
    p.trabajo.setText(LIMITES[1])
    for fuera in (BASE+"/sub",BASE+"2",LIMITES[2],"/"):
        p.origen.setText(fuera)
        assert not p.avanzar.isEnabled()
    p.origen.setText(BASE)
    for fuera in (LIMITES[1]+"/sub",BASE,LIMITES[2],"/"):
        p.trabajo.setText(fuera)
        assert not p.avanzar.isEnabled()
    for fuera in (LIMITES[2]+"/sub",BASE,LIMITES[1],"/"):
        c.destino.setText(fuera)
        c.simular()
        assert c.destino.isReadOnly() and not c.ok.isEnabled() and not c.result()
    p.trabajo.setText(LIMITES[1])
    c.destino.setText(LIMITES[2])
    assert c.ok.isEnabled() and p.avanzar.isEnabled()
    assert len(llamadas)==6 and not p.origen.acceptDrops()
    print(idioma,"· consultas al abrir o editar 0 · selección, límites, paginación y cambios comprobados")

def arbol(idioma):
    import seleccion
    from estilo import aplicar_tema,QLineEdit
    from unittest.mock import patch
    elegir_idioma(idioma)
    aplicar_tema("claro" if idioma=="en" else "oscuro")
    peticiones=[]
    errores=[]
    ramas=["Original","Otra","Vigente"]
    def respuesta(op,**kw):
        peticiones.append((op,kw))
        if op=="carpetas":
            assert kw["ruta"]==BASE
            i=int(kw["desde"]) if kw["desde"] else 0
            return dict(rutas=[f"{n:04d}" for n in range(i+1,min(i+1000,2013)+1)],mas=i+1000<2013)
        assert op=="marcar"
        queda=kw["ramas"]
        if kw.get("resolver"):
            assert not kw["agregar"] and "Vigente" in queda
        p=[i for i,r in enumerate(queda) if r in ("Original","Otra")]
        return dict(ramas=queda,pendientes=p,cambio=True,ambito="" if p else "a"*64)
    info=dict(ocr=True,modelos={"preciso.onnx":True,"yunet.onnx":True,"sface.onnx":True},
              acelerador="NO_DISPONIBLE",disponible=4096<<20)
    padre=SimpleNamespace(nuevo=lambda:None,info=info,origen=BASE,buscar=False,peticion=respuesta,preferencias={},recordar=lambda **k:None,
                           entrada=SimpleNamespace(frase=QLineEdit()),invalidar=lambda:None,fallo=errores.append)
    a=seleccion.Alcance(padre)
    resultado=dict(exclusiones=ramas,pendientes=[0,1],cambio=True,ambito="",reanudar=False,
                   opciones=dict(perfil="Ahorro",ocr=True,caras=False,modelo="preciso"))
    with patch.object(seleccion,"mensaje") as aviso:
        a.cargar(resultado)
        assert aviso.call_count==1 and not peticiones and not a.arbol.isEnabled()
        assert not a.arrancar.isEnabled() and not a.anadir.isEnabled()
        a.confirmar()
        assert errores==["REVISAR_RAICES"] and not peticiones
        a.incluir.click()
        assert aviso.call_count==2 and not peticiones
        a.excluidas.item(0).setSelected(True)
        with patch.object(seleccion,"confirmar",return_value=False):
            a.incluir.click()
            assert a.raices==set(ramas) and not peticiones
        with patch.object(seleccion,"confirmar",return_value=True):
            a.incluir.click()
            assert len(peticiones)==1 and a.pendientes=={"Otra"} and not a.arrancar.isEnabled()
            a.excluidas.item(0).setSelected(True)
            a.incluir.click()
            assert len(peticiones)==3 and peticiones[-1]==("carpetas",dict(ruta=BASE,desde=""))
        assert a.arrancar.isEnabled() and a.arbol.isEnabled() and a.anadir.isEnabled() and not a.pendientes
        assert a.raices=={"Vigente"}
    a.resize(1050,760)
    a.show()
    app.processEvents()
    root=a.arbol.topLevelItem(0)
    for n in (1000,2000):
        assert root.childCount()==n+1
        boton=a.arbol.itemWidget(root.child(n),0)
        assert boton and not root.child(n).flags()&Qt.ItemIsSelectable
        a.filtro.setText("0005")
        assert root.child(0).isHidden() and not root.child(4).isHidden()
        assert peticiones[-1][1]["desde"]==("1000" if n==2000 else "")
        a.filtro.clear()
        boton.click()
        assert peticiones[-1]==("carpetas",dict(ruta=BASE,desde=str(n)))
    assert root.childCount()==2013 and not root.child(2012).isHidden()
    a.arbol.setCurrentItem(root.child(0))
    QTest.keyClick(a.arbol,Qt.Key_Space)
    assert a.raices=={"Vigente","0001"} and root.child(0).checkState(0)==Qt.Checked
    app.processEvents()
    assert not a.arbol.grab().isNull()
    assert len(peticiones)==6
    a.close()
    print(idioma,"· dos conflictos, cancelación, 2.013 carpetas en tres consultas explícitas y selección por teclado")

def resumen_falso():
    """Cuentas inventadas: dos temas de animales, uno de personas y dudas de loros."""
    ficha=lambda n,dudas=0,**k:dict(n=n,protegidas=0,dudas=dudas,portada="",**k)
    categorias=[(1,"Caras y retratos",.68),(12,"Perros",.68),(13,"Loros",.68)]
    return dict(rutas=20,principales=20,adicionales=0,privadas=0,muestra=False,categorias=categorias),dict(
        epoca=1,total=20,portada="",protegidas=0,propias=[],repetidas=0,repetidas_bytes=0,parecidas=0,
        revisar=dict(dudosas=10,sin_tema=0,fallidas=0),repasables=0,carpetas=[
            ficha(7,10,c="animales",hojas=[ficha(2,k=12),ficha(5,10,k=13)]),ficha(3,c="personas",hojas=[ficha(3,k=1)])])

def fotogramas(g,idioma):
    from visor import Visor,Comparar,Lienzo
    from conceptos import muestra_tema
    tiempos=[[0,[12]],[4,[1,11,13]],[3,[1,11,13]],[6,[13]],[-1,[13]]]
    assert muestra_tema(tiempos,13,6)==2 and muestra_tema(tiempos,12,6)==0
    assert muestra_tema(tiempos,5,6) is None and muestra_tema(tiempos,13,3) is None
    assert muestra_tema(tiempos,0,6) is None and muestra_tema([],13,6) is None
    owner=g.owner
    peticiones=[]
    def vista(op,recibir,**q):
        assert op=="vista" and q["revelar"] is True
        peticiones.append(q)
        recibir({"_bin":bytes(3*12*8),"w":12,"h":8,"muestra_tema":3.0})
    def detalle(op,**q):
        assert op=="detalle" and q["revelar"] is True
        return dict(ruta="ensayo",tam=34,formato="mp4",tipo="video",meta={"duracion":6.0},
                    momentos=tiempos[:3],etiquetas=[],relaciones=[],firma=[1],
                    grupo=dict(estado="OK",primero=q["u"],n=1),ocr=False)
    anterior=owner.peticion
    owner.bus=SimpleNamespace(pedir=vista)
    owner.peticion=detalle
    assert g.ultimo_filtro["k"]==13
    # Con «Ocultar lo sensible» activo nada se pide hasta pulsar Mostrar.
    owner.ocultar=True
    g.filas[0]["privado"]=True
    z=Visor(g,0)
    assert not peticiones and z.dato is None and not z.im.pix
    z.privada.click()
    assert z.pos==3 and z.momentos.currentIndex()==2 and z.timeline.value()==500
    assert g.nombres[13] in z.momentos.currentText() and peticiones[-1]["t"]==3
    assert z.im.pix and z.dato is not None
    z.cargar()
    assert not z.im.pix and z.dato is None and not z.momentos.count() and not z.reloj.text()
    z.reject()
    # Sin ocultar, el mismo vídeo se abre en su tema sin más pasos.
    owner.ocultar=False
    n=len(peticiones)
    z=Visor(g,0)
    assert z.im.pix and z.dato is not None and len(peticiones)>n
    z.reject()
    # A previous image or comparison must not reappear after access is lost.
    # Deliver the older successful reply last, in both languages.
    respuestas=[]
    errores=[]
    owner.fallo=errores.append
    owner.bus=SimpleNamespace(pedir=lambda op,recibir,**q:respuestas.append(recibir))
    bien={"_bin":bytes(3*12*8),"w":12,"h":8}
    revocada={"error":"EXCLUSION_CAMBIADA"}
    z=Visor(g,0)
    respuestas.pop()(bien)
    assert z.im.pix
    z.cuadro()
    pendiente=respuestas.pop()
    pendiente(revocada)
    pendiente(bien)
    assert not z.im.pix and z.dato is None and not z.activo
    c=Comparar(g,[0,1])
    assert len(respuestas)==2
    segunda=respuestas.pop()
    respuestas.pop()(revocada)
    segunda(bien)
    cuadros=c.findChildren(Lienzo)
    assert len(cuadros)==2 and not c.vigente and not any(w.pix for w in cuadros)
    assert errores==["EXCLUSION_CAMBIADA"]*2
    print(idioma,"· visor y comparación revocados. Respuestas antiguas sin efecto")
    owner.peticion=anterior
    print(idioma,"· visor. Salto a la primera muestra del tema y ocultación comprobados")


def navegar(idioma):
    """Carpetas, temas, dudosas y vuelta atrás con un catálogo inventado."""
    elegir_idioma(idioma)
    owner=QWidget()
    owner.bts={}
    owner.memoria=False
    owner.ocultar=False
    cabeceras=[]
    owner.encabezar=lambda *a:cabeceras.append(a)
    owner.burbuja=lambda s:None
    owner.hay_segunda=lambda:False
    owner.detras=False
    owner.preferencias={}
    olvidos=[]
    owner.charla=SimpleNamespace(olvidar=lambda:olvidos.append(1),seleccion=lambda:None)
    owner.stack=SimpleNamespace(setCurrentIndex=lambda i:None)
    llamadas=[]
    def peticion(op,**datos):
        assert op=="consulta" and datos["revelar"] is True
        f=datos["filtro"]
        llamadas.append(f)
        n=15 if f["buscar"] or f.get("pedidos") else {"":20,"candidatas":10,"aceptadas":5}[f["estado_tema"]]
        # Con una carpeta abierta, las dudosas llegan delante.
        dudas=10 if f.get("dudosas") else 0
        n+=dudas if f["k"] else 0
        return dict(total=n,filas=[dict(privado=False,gid=i,u=i,estado="OK",tipo="video",n=1,marca=0,ruta=f"{i}.mp4",
            etiquetas=[[13,.5,1,0]] if i<dudas else [[12 if i%2 and not f["k"] else 13,.9,1,1]]) for i in range(n)])
    owner.peticion=peticion
    g=Galeria(owner)
    resumen,datos=resumen_falso()
    g.actualizar_resumen(resumen,datos)
    g.mostrar()
    q=g.cuadricula
    fichas=lambda:[q.item(i).data(Qt.UserRole) for i in range(q.count())]
    print([f["nombre"] for f in fichas()],llamadas,flush=True)
    assert not llamadas and [f["nombre"] for f in fichas()]==(["All","Animals","People"] if idioma=="en" else ["Todas","Animales","Personas"])
    assert not cabeceras[-1][2]
    g.entrar(fichas()[1])
    assert llamadas[-1]["carpeta_tema"]=="animales" and g.total==20 and cabeceras[-1][2]
    # Los temas de la carpeta están arriba, en la misma pantalla.
    botones=[b for b in g.temas.widget().findChildren(QPushButton)]
    assert [b.isChecked() for b in botones]==[True,False,False]
    loros=next(b for b in botones if b.text().startswith(g.nombres[13]))
    loros.click()
    assert g.k==13 and g.estado=="aceptadas" and g.total==15 and g.filtro()==llamadas[-1] and llamadas[-1]["dudosas"] is True
    assert g.boton_banda.text()==("Show only the unsure ones" if idioma=="en" else "Ver solo las dudosas") and g.mensaje.text()
    # Una dudosa se confirma ahí mismo. Mezclada con una segura, no.
    g.lista.item(0).setSelected(True)
    assert g.propuesta()==13 and not g.confirmar.isHidden() and not g.mover.isHidden()
    g.resize(900,600)
    g.grab().save("build/dudosas-"+idioma+".png")
    g.lista.item(12).setSelected(True)
    assert g.propuesta()==0 and g.confirmar.isHidden() and not g.mover.isHidden()
    g.quitar_seleccion()
    g.boton_banda.click()
    assert g.estado=="candidatas" and g.total==10 and not g.pix
    g.lista.item(0).setSelected(True)
    assert not g.confirmar.isHidden() and not g.mover.isHidden() and g.boton_banda.text()==tr("El resto está bien")
    g.todos.click()
    assert g.todos.isChecked()
    g.buscar.setText("ejemplo")
    assert not g.todos.isChecked() and not g.todos.isEnabled()
    g.todos.setChecked(True)
    assert not g.accion("etiqueta",1,13) and not g.todos.isChecked()
    g.buscar.returnPressed.emit()
    # Una frase se busca por lo que se ve. Con pinta de archivo, por su nombre.
    f=g.ultimo_filtro
    assert g.todos.isEnabled() and not f["buscar"] and [p["frase"] for p in f["pedidos"]]==["ejemplo"] and f["k"]==0 and g.total==15
    g.buscar.setText("ejemplo.jpg")
    assert not g.todos.isEnabled()
    g.buscar.returnPressed.emit()
    f=g.ultimo_filtro
    assert g.todos.isEnabled() and f["buscar"]=="ejemplo.jpg" and not f.get("pedidos") and f["k"]==0 and g.total==15
    g.atras()
    assert g.estado=="candidatas" and not g.buscar.text() and g.total==10
    g.atras()
    assert g.k==13 and g.estado=="aceptadas"
    fotogramas(g,idioma)
    while g.camino:
        g.atras()
    assert g.lugar==("inicio",) and len(fichas())==3
    # Mover ofrece cada tema una vez con su carpeta delante.
    destinos=g.destinos()
    assert {k for k,_ in destinos}=={1,12,13} and len({n for _,n in destinos})==3
    g.descartar_perfil()
    # La conversación también se olvida al cambiar de colección.
    assert olvidos and not g.datos and not q.count() and not g.total and not g.todos.isEnabled() and not g.camino
    print(idioma,"· carpetas, temas, dudosas, búsqueda sin aplicar, atrás y cambio de perfil comprobados")

def recorrer(idioma):
    """Bajar por miles de fotos con la rueda: llegan solas, sin repetirse, y lo elegido sigue elegido."""
    elegir_idioma(idioma)
    owner=QWidget()
    owner.resize(900,600)
    owner.bts={}
    owner.ocultar=False
    owner.preferencias={}
    owner.encabezar=lambda *a:None
    owner.hay_segunda=lambda:False
    owner.detras=False
    owner.fallo=lambda c:None
    owner.charla=SimpleNamespace(olvidar=lambda:None,seleccion=lambda:None)
    total=[2500]
    vistas,consultas=[],[]
    def contestar(op,q):
        if op=="vista":
            vistas.append(q["u"])
            return {"_bin":bytes(3*12*8),"w":12,"h":8}
        f=q["filtro"]
        consultas.append((f["pos"],f["limite"]))
        assert op=="consulta" and 0<f["limite"]<=480
        return dict(total=total[0],filas=[dict(privado=False,gid=f"g{i}",u=f"u{i}",estado="OK",tipo="foto",n=1,marca=0,ruta=f"{i}.jpg",
                    etiquetas=[[13,.9,1,1]]) for i in range(f["pos"],min(total[0],f["pos"]+f["limite"]))])
    owner.peticion=lambda op,**q:contestar(op,q)
    owner.bus=SimpleNamespace(pedir=lambda op,fn,**q:QTimer.singleShot(0,lambda:fn(contestar(op,q))))
    g=Galeria(owner)
    g.resize(900,600)
    g.show()
    g.actualizar_resumen(*resumen_falso())
    g.ir_a(g.sitio())
    QTest.qWait(80)
    barra=g.lista.verticalScrollBar()
    assert g.total==2500 and len(g.filas)<700 and not g.siguiente.isVisible() and not g.counter.isVisible()
    assert vistas and "u0" in g.pix
    g.lista.item(1).setSelected(True)
    g.lista.item(3).setSelected(True)
    def rueda(giro):
        v=g.lista.viewport()
        QApplication.sendEvent(v,QWheelEvent(QPointF(200,200),QPointF(v.mapToGlobal(QPoint(200,200))),QPoint(),QPoint(0,giro),
                                             Qt.NoButton,Qt.NoModifier,Qt.NoScrollPhase,False))
    rueda(-120)
    QTest.qWait(30)
    medio=barra.value()
    QTest.qWait(700)
    assert 0<medio<barra.value()==g.lista.PASO
    rueda(120)
    QTest.qWait(700)
    assert barra.value()==0
    for _ in range(40):
        barra.setValue(barra.maximum())
        QTest.qWait(15)
        if len(g.filas)==2500:
            break
    assert [d["u"] for d in g.filas]==[f"u{i}" for i in range(2500)] and g.lista.count()==2500
    assert g.indices()==[1,3] and not g.todos.isChecked()
    QTest.qWait(50)
    barra.setValue(barra.maximum())
    QTest.qWait(250)
    # Las miniaturas lejanas se sueltan. Las que se ven están puestas.
    a,b=g.a_la_vista()
    assert b==2499 and all(f"u{i}" in g.pix for i in range(a,b+1)) and len(g.pix)<=max(240,4*(b-a+1)) and "u0" not in g.pix
    # «Elegir todo» vale para las que aún no han llegado. Elegir una a mano lo quita.
    g.elegir_todas()
    assert len(g.indices())==2500
    g.quitar_seleccion()
    # Una lista que cambia por detrás se relee sin perder lo elegido.
    g.ir_a(g.sitio())
    QTest.qWait(50)
    g.lista.item(5).setSelected(True)
    g.elegir_todas()
    assert g.todos.isChecked() and g.accion is not None
    g.lista.item(6).setSelected(True)
    assert not g.todos.isChecked()
    g.lista.item(6).setSelected(False)
    total[0]=2400
    n=len(g.filas)
    g.traer(True)
    assert g.total==2400 and len(g.filas)>=n and [g.filas[i]["u"] for i in g.indices()]==["u5"]
    # Varias peticiones seguidas al asistente o al buscador se sustituyen. Atrás vuelve a donde se estaba.
    g.camino=[]
    g.colocar(("inicio",))
    g.ir_a(g.sitio())
    for frase in ("gatos","perros","playa"):
        g.ir_a_resultado(g.sitio(frase=frase))
    assert len(g.camino)==2 and g.lugar[-1]=="playa"
    g.atras()
    assert g.lugar==g.sitio() and g.camino==[("inicio",)]
    g.ir_a_resultado(g.sitio(frase="gatos"))
    assert len(g.camino)==2
    g.atras()
    # Nada debajo de las fotos: la lista llega al final. Al elegir, los botones salen arriba.
    QTest.qWait(50)
    g.lista.item(0).setSelected(True)
    fondo=lambda w:w.mapTo(g,w.rect().bottomRight())
    assert g.barra.isVisible() and not g.herramientas.isVisible() and fondo(g.barra).y()<g.lista.mapTo(g,QPoint()).y()
    assert fondo(g.lista).y()>=g.height()-g.layout().contentsMargins().bottom()-2
    assert fondo(g.lista.verticalScrollBar()).x()>=g.width()-g.layout().contentsMargins().right()-4
    g.quitar_seleccion()
    assert not g.barra.isVisible() and g.herramientas.isVisible()
    # Con botones de página, como antes.
    owner.preferencias["paginas"]=True
    g.primera()
    assert len(g.filas)==96 and g.siguiente.isVisible() and g.counter.isVisible()
    barra.setValue(barra.maximum())
    QTest.qWait(60)
    assert len(g.filas)==96
    g.siguiente.click()
    assert g.pos==96 and g.filas[0]["u"]=="u96"
    g.descartar_perfil()
    assert not g.pix and not g.listas
    g.close()
    print(idioma,"· 2.500 fotos con la rueda en",len(consultas),"consultas, selección conservada y páginas opcionales")

def destino(idioma):
    """La ventana de cambiar de carpeta propone, busca, crea y elige con un clic."""
    elegir_idioma(idioma)
    owner=QWidget()
    owner.resize(900,700)
    owner.bts={}
    owner.ocultar=False
    owner.preferencias={}
    owner.encabezar=lambda *a:None
    owner.hay_segunda=lambda:False
    owner.detras=False
    owner.charla=SimpleNamespace(olvidar=lambda:None,seleccion=lambda:None)
    creadas=[]
    owner.peticion=lambda op,**q:creadas.append((op,q["nombre"])) or dict(k=900)
    g=Galeria(owner)
    g.actualizar_resumen(*resumen_falso())
    elegida=dict(u="a",gid="a",etiquetas=[[13,.5,1,0],[12,.2,1,0]])
    d=MoverA(g,[elegida],quitar=True)
    assert [f["destino"] for f in d.filas]==[13,12,1,NINGUNA] and d.nueva.isHidden()
    d.filtro.setText(g.nombres[1][:5].upper())
    assert [f["destino"] for f in d.visibles]==[1]
    d.carpetas.abrir(d.carpetas.item(0))
    assert d.k==1 and d.result()==1 and g.recientes==[1]
    d=MoverA(g,[dict(elegida,etiquetas=[])],quitar=False)
    assert [f["destino"] for f in d.filas]==[1,13,12]
    d.filtro.setText("Recetas")
    assert not d.visibles and not d.nueva.isHidden()
    d.filtro.returnPressed.emit()
    assert creadas==[("categoria","Recetas")] and d.k==900 and g.recientes==[900,1]
    d=MoverA(g,[],7)
    d.filtro.returnPressed.emit()
    assert d.k==0 and d.result()==0
    d.reject()
    print(idioma,"· cambiar de carpeta: propuestas, búsqueda, carpeta nueva y un clic")

def avisos(idioma):
    """Cada botón hace lo suyo. Entendido nunca deshace y Deshacer sí lo pide."""
    elegir_idioma(idioma)
    class Dueno(QWidget):
        vueltas=0
        def devolver_orden(self):
            self.vueltas+=1
    def pulsar(cual,r):
        def dentro():
            d=QApplication.activeModalWidget()
            d.reject() if cual is None else d.findChildren(QPushButton)[cual].click()
        QTimer.singleShot(0,dentro)
        w=Dueno()
        Ventana.tras_ordenar(w,r)
        return w.vueltas
    r=dict(hechos=19,errores={},volver=False)
    assert pulsar(0,r)==1 and pulsar(1,r)==0 and pulsar(None,r)==0
    assert pulsar(0,dict(r,volver=True))==0 and pulsar(0,dict(r,hechos=0,errores={"CAMBIO":2}))==0
    print(idioma,"· los botones del aviso final hacen lo que dicen")

def opciones(idioma):
    """Opciones: cada control avisa una vez, los modelos se abren dentro y Atrás vuelve. Nada se corta."""
    from ajustes import acerca,opciones_ui,Interruptor,Paso
    from conceptos import ARCHIVOS_MODELOS
    elegir_idioma(idioma)
    hechos=[]
    class Dueno(QWidget):
        pass
    v=Dueno()
    v.resize(1000,760)
    v.info=dict(carpetas_fp=["a","b"],grafica=True,progreso="/casa/.penguinFrameSorter/Catalogos",ventanas=True,swap=False,
                modelos={k:k!="sface.onnx" for k in ARCHIVOS_MODELOS})
    v.preferencias,v.ocultar,v.disponible,v.trabajando,v.detras,v.tarea_en_pausa,v.grafica={},False,False,False,False,False,("",0)
    v.recordar=lambda **k:(hechos.append(k),v.preferencias.update(k))
    v.estado_grafica=lambda:"Estado"
    v.rotular_calculo=v.repasar=lambda:None
    v.usar_grafica=lambda:v.preferencias.get("calculo","auto")=="auto"
    v.potencia=lambda:v.preferencias.get("potencia","auto")
    v.hay_segunda=v.usar_repaso=lambda:True
    v.ampliar=lambda n:hechos.append(n)
    v.abrir_progreso=lambda:hechos.append("carpeta")
    v.olvidar=lambda:hechos.append("olvidar")
    v.show()
    def entera(d):
        QTest.qWait(30)
        for q in d.pila.currentWidget().findChildren(QLabel):
            if q.text() and q.isVisible():
                zona=q.contentsRect()
                r=q.fontMetrics().boundingRect(QRect(0,0,zona.width(),1600),Qt.TextWordWrap if q.wordWrap() else 0,q.text())
                assert r.height()<=zona.height()+1 and r.width()<=zona.width()+1,(q.text(),r,zona)
        for q in d.pila.currentWidget().findChildren(QPushButton):
            if q.text() and q.isVisible():
                assert q.fontMetrics().horizontalAdvance(q.text())<q.width(),q.text()
    def con(d):
        d=QApplication.activeModalWidget()
        entera(d)
        por={b.property("qa"):b for b in d.findChildren(QPushButton) if b.property("qa")}
        por["paginas"].click()
        por["paginas"].click()
        por["calculo-cpu"].click()
        ocultar,repaso=d.findChildren(Interruptor)
        ocultar.click()
        repaso.click()
        por["potencia-maxima"].click()
        por["potencia-maxima"].click()
        assert hechos.pop()==dict(potencia="maxima") and v.potencia()=="maxima"
        next(b for b in d.findChildren(QPushButton) if b.text()==tr("Abrir carpeta")).click()
        assert hechos==[dict(paginas=True),dict(calculo="cpu"),dict(ocultar=True),dict(repaso=False),"carpeta"] and v.ocultar
        assert d.atras.isHidden()
        d.findChild(Paso).click()
        entera(d)
        assert d.atras.isVisible() and d.titulo.text()==tr("Modelos y formatos")
        dichos=[q.text() for q in d.pila.currentWidget().findChildren(QLabel)]
        assert dichos.count(tr("Comprobado"))==5 and dichos.count(tr("Inactivo"))==1
        QTest.keyClick(d,Qt.Key_Escape)
        assert d.isVisible() and d.atras.isHidden() and d.titulo.text()==tr("Opciones")
        por["olvidar"].click()
        assert not d.isVisible() and "olvidar" not in hechos
    QTimer.singleShot(50,lambda:con(None))
    opciones_ui(v)
    QTest.qWait(20)
    assert hechos.pop()=="olvidar"
    def sobre():
        d=QApplication.activeModalWidget()
        entera(d)
        d.findChild(Paso).click()
        entera(d)
        d.reject()
    QTimer.singleShot(50,sobre)
    acerca(v,"2.0")
    v.close()

with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
    os.environ.update(HOME=d,XDG_RUNTIME_DIR=d,XDG_CACHE_HOME=d,QT_QPA_PLATFORM="offscreen",
                      QT_ACCESSIBILITY="0",QT_LINUX_ACCESSIBILITY_ALWAYS_ON="0")
    from PyQt5.QtTest import QTest
    from estilo import QApplication,QLabel,QPushButton,QTimer,QWidget,Qt,Fallo,elegir_idioma
    from interfaz import Ventana
    from seleccion import Selector,Portada,rutas_escritas
    from dialogos import Copias
    from PyQt5.QtCore import QPoint,QPointF,QRect
    from PyQt5.QtGui import QWheelEvent
    from galeria import Galeria,MoverA,NINGUNA
    from idioma import tr
    from explorar import EntradaIA
    app=QApplication([])
    pegar()
    for idioma in ("es","en"):
        comprobar(idioma)
        perfiles(idioma)
        navegar(idioma)
        recorrer(idioma)
        destino(idioma)
        opciones(idioma)
        arbol(idioma)
        avisos(idioma)
    print("SELECTOR_OK")
