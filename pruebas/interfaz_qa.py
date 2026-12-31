"""Conductor exclusivo de la variante de pruebas. Envía capturas sintéticas a su proceso padre."""
import os,sys,base64,time
from PyQt5.QtCore import QBuffer,QByteArray,QIODevice,QTimer,Qt
from PyQt5.QtWidgets import QApplication,QPushButton,QDialog
from PyQt5.QtTest import QTest
from integracion import contar
from idioma import tr,en_ingles,nombre_categoria
from paleta import tema_claro

def presentacion(w):
    """Ejercita los controles de sesión. Ninguna traducción se usa como clave."""
    assert not tema_claro() and not en_ingles()
    if "bilingual_" not in os.environ["PFSORTER_QA"]:
        return
    hasta(lambda:bool(w.info),90)
    w.resize(1340,855)
    QTest.qWait(190)
    w.portada.origen.setText("/Photos/Archivo local")
    w.portada.trabajo.setText("/PenguinFrameSorter Library")
    w.portada.asegurar.setChecked(True)
    w.portada.clave.setText("12345678")
    QTimer.singleShot(90,confirmar)
    w.idioma.click()
    assert not en_ingles()
    w.portada.clave.clear()
    w.portada.asegurar.setChecked(False)
    QTest.mouseClick(w.tema,Qt.LeftButton)
    QTest.qWait(220)
    assert tema_claro()
    captura(w,"claro-es")
    for i in range(3):
        QTest.mouseClick(w.idioma,Qt.LeftButton)
        QTest.qWait(200)
        assert en_ingles()==(i%2==0) and tema_claro()
        assert w.portada.origen.text()=="/Photos/Archivo local"
        assert w.portada.trabajo.text()=="/PenguinFrameSorter Library"
        assert not w.portada.solo.isChecked() and not w.portada.avanzar.isEnabled()
        assert w.portada.clave.text()==""
    assert w.idioma.text()=="Español" and w.ayuda.text()=="Guide"
    assert w.expo.text()=="Export copies" and w.portada.avanzar.text().startswith("Review folders")
    assert w.priv.text().endswith("Network blocked")
    assert w.alcance.perfil.itemText(0)=="Low resource use" and w.alcance.perfil.itemData(0)=="Ahorro"
    assert nombre_categoria(2,"Aves de referencia")=="Reference birds"
    assert nombre_categoria(45,"Aves de referencia")=="Aves de referencia"
    assert nombre_categoria(1,"Abrir")=="Abrir"
    w.portada.origen.clear()
    w.portada.trabajo.clear()
    w.tema.click()
    assert not tema_claro()
    QTest.qWait(210)
    captura(w,"oscuro-en")
    w.tema.click()
    assert tema_claro()
    QTest.qWait(210)
    captura(w,"claro-en")
    contar("IDIOMA_TEMA_OK · sin cambios de rutas, umbrales, identidad ni consentimiento")

def captura(w,n):
    b=QByteArray()
    buf=QBuffer(b)
    buf.open(QIODevice.WriteOnly)
    assert w.grab().save(buf,"PNG")
    enviar=b"PNG "+n.encode()+b" "+base64.b64encode(bytes(b))+b"\n"
    while enviar:
        enviar=enviar[os.write(3,enviar):]
def confirmar():
    m=QApplication.activeModalWidget()
    if m:
        botones=m.findChildren(QPushButton)
        if botones:
            QTest.mouseClick(botones[-1],Qt.LeftButton)
            return
    QTimer.singleShot(40,confirmar)
def paso(w):
    contar("VENTANA")
    presentacion(w)
    t=time.monotonic()
    while not w.info:
        assert time.monotonic()-t<60
        QTest.qWait(120)
    w.resize(1340,855)
    QTest.qWait(200)
    captura(w,"portada")
    w.resize(1024,710)
    QTest.qWait(160)
    captura(w,"compacta")
    w.resize(1420,860)
    base="/dev/shm/pfsorter-qa-"+os.environ["PFSORTER_QA"]
    w.portada.origen.setText(base+"/origen")
    w.portada.trabajo.setText(base+"/catalogo")
    w.portada.solo.setChecked(True)
    w.portada.avanzar.click()
    assert w.stack.currentIndex()==1
    QTest.qWait(180)
    a=w.alcance
    assert not w.idioma.isEnabled()
    root=a.arbol.topLevelItem(0)
    for i in range(root.childCount()):
        item=root.child(i)
        if item.data(0,Qt.UserRole) in ("Lote","Reserva"):
            item.setSelected(True)
    a.lote(True)
    assert set(a.raices)=={"Lote","Reserva"}
    a.perfil.setCurrentIndex(0)
    captura(w,"seleccion")
    QTimer.singleShot(100,confirmar)
    a.arrancar.click()
    assert w.trabajando
    QTest.qWait(240)
    captura(w,"proceso")
    while w.trabajando:
        QTest.qWait(180)
        assert time.monotonic()-t<190
    QTest.qWait(900)
    assert w.stack.currentIndex()==2 and w.galeria.total==4
    captura(w,"galeria")
    w.ir("Repetidas")
    QTest.qWait(210)
    assert w.galeria.total==3
    captura(w,"repetidas")
    # Cambiar el tamaño con la colección abierta conserva la vista y los datos.
    # La pantalla virtual es menor que la ventana. Fijar aquí el factor.
    from estilo import tamano,cambiar_tamano
    cambiar_tamano(w,125)
    QTest.qWait(400)
    assert tamano(w.screen())==125 and w.isVisible() and w.stack.currentIndex()==2 and w.galeria.total==3
    captura(w,"repetidas-125")
    cambiar_tamano(w,100)
    w.resize(1420,860)
    QTest.qWait(300)
    assert tamano(w.screen())==100 and w.galeria.total==3
    g=w.galeria
    if en_ingles():
        assert g.titulo.text()=="Duplicates" and len(g.nombres)==14
        assert g.nombres[1]=="People and portraits"
        w.tema.click()
        assert not tema_claro() and g.total==3
        w.tema.click()
        assert tema_claro() and g.total==3
    g.lista.item(0).setSelected(True)
    assert g.serie.isVisible() and g.serie.isEnabled()
    cantidad=g.filas[0]["n"]
    g.serie.click()
    assert g.vista_actual=="Todas las rutas" and g.total==cantidad and sum(e["principal"] for e in g.filas)==1
    contar("GRUPO_COMPLETO_OK")
    from galeria import Filtros,Valores
    f=Filtros(g)
    if en_ingles():
        assert f.campos["confianza"].itemData(1)=="Alta" and f.campos["confianza"].itemText(1)=="High"
        assert f.campos["calidad"].itemData(2)=="Borrosa" and f.campos["calidad"].itemText(2)=="Blurry"
        contar("FILTRO_BILINGUE_OK")
    f.show()
    QTest.qWait(120)
    captura(f,"filtros")
    def verificar():
        v=QApplication.activeModalWidget()
        if not isinstance(v,Valores):
            QTimer.singleShot(60,verificar)
            return
        if g.res["privadas"]==g.res["principales"]:
            assert not v.elegir.isEnabled() and not v.filas and not v.lista.count()
            contar("LISTA_PRIVADA_VACIA_OK")
            v.reject()
        else:
            assert v.elegir.isEnabled() and v.filas
            v.elegir.click()
    QTimer.singleShot(250,verificar)
    f.elegir("carpeta")
    assert bool(f.carpeta_id)==(g.res["privadas"]<g.res["principales"])
    f.aplicar()
    g.primera()
    assert g.filtros["grupo"]
    g.limpiar()
    assert g.total==7
    contar("LISTA_FILTROS_OK")
    g.buscar.setText("prueba de cambio")
    w.ir("Selección")
    a.aplicar(a.raices|{"Lote adicional"})
    assert not w.disponible and not g.buscar.text() and not g.nombres and not g.res and not g.filtros
    assert g.total==0 and not g.filas and not g.pix and not g.pendientes and not g.ultimo_filtro
    assert not w.expo.isVisible() and not w.reportes.isVisible()
    QTest.qWait(170)
    assert not g.pix
    herencia(w)
    a=w.alcance
    assert not w.trabajo and not w.origen and not w.portada.trabajo.text() and not w.portada.origen.text()
    assert not a.arbol.topLevelItemCount() and not a.raices and w.stack.currentIndex()==0
    contar("CAMBIO_PERFIL_OK")
    if en_ingles():
        assert w.idioma.isEnabled()
        w.idioma.click()
        QTest.qWait(150)
        assert not en_ingles() and w.ayuda.text()=="Guía"
    w.close()
    contar("GUI_OK")
def prueba(w,app):
    nombre=os.environ["PFSORTER_QA"]
    f=escala if nombre.startswith("gui_escala") else muestra if nombre.startswith("gui_demo_") else memoria if nombre.startswith("gui_ram_") else paso
    if nombre.startswith("gui_etiquetas_"):
        f=lotes
    if nombre.startswith("gui_busqueda_"):
        f=busqueda
    QTimer.singleShot(150,lambda:f(w))

def herencia(w):
    origen=w.origen
    anteriores=w.alcance.raices.copy()
    assert anteriores and not w.buscar
    anterior=w.stack.currentIndex()
    def volver():
        d=QApplication.activeModalWidget()
        assert d and d.windowTitle()=="Penguin Frame Sorter" and len(d.findChildren(QPushButton))==2
        QTest.keyClick(d,Qt.Key_Escape)
    QTimer.singleShot(100,volver)
    w.bts["Buscar con IA"].click()
    assert w.origen==origen and w.stack.currentIndex()==anterior and w.alcance.raices==anteriores
    QTimer.singleShot(110,confirmar)
    w.bts["Buscar con IA"].click()
    assert w.stack.currentIndex()==4 and not w.origen and not w.galeria.filas and not w.disponible
    w.entrada.frase.setText("perro")
    w.entrada.solo.setChecked(True)
    for i in range(2):
        assert w.idioma.isEnabled()
        w.idioma.click()
        QTest.qWait(120)
        e=w.entrada
        assert e.heredar[:2]==(origen,sorted(anteriores)) and e.origen.text()==origen
        assert len(e.heredar[2])==64 and not e.heredar[3]
        assert e.origen.isReadOnly() and not e.elegir.isEnabled()
        assert e.frase.text()=="perro" and e.avanzar.isEnabled()
    # Even a programmatic mismatch must not silently drop inherited exclusions.
    e.origen.setText(origen+"/Lote")
    assert not e.avanzar.isEnabled()
    e.origen.setText(origen)
    e.avanzar.click()
    assert w.origen==origen and w.buscar and w.memoria and w.alcance.raices==anteriores
    assert w.alcance.frase.text()=="perro" and not e.frase.text()
    assert w.nuevo() and not w.origen and not w.buscar
    w.bts["Selección"].click()
    assert not w.entrada.heredar and not w.entrada.origen.isReadOnly()
    contar("HERENCIA_OK · cancelación, cambio de idioma y exclusiones heredadas")

def busqueda(w):
    presentacion(w)
    hasta(lambda:bool(w.info),60)
    w.resize(1340,855)
    w.bts["Buscar con IA"].click()
    assert w.stack.currentIndex()==4 and w.bts["Buscar con IA"].isChecked()
    e=w.entrada
    e.frase.setText("mountains at sunset" if en_ingles() else "montañas al atardecer")
    assert not e.avanzar.isEnabled()
    QTest.qWait(170)
    captura(w,"buscar-inicio")
    e.origen.setText("/dev/shm/pfsorter-qa-"+os.environ["PFSORTER_QA"]+"/origen")
    e.solo.click()
    assert e.avanzar.isEnabled()
    e.avanzar.click()
    assert w.buscar and w.memoria and w.stack.currentIndex()==1 and not e.frase.text()
    a=w.alcance
    assert a.frase.text() and not a.modo.isVisible() and not a.ocr.isVisible() and not a.caras.isVisible()
    root=a.arbol.topLevelItem(0)
    for i in range(root.childCount()):
        item=root.child(i)
        if item.data(0,Qt.UserRole) in ("Lote","Reserva"):
            item.setSelected(True)
    a.lote(True)
    assert a.raices=={"Lote","Reserva"}
    # Rebuild the same scope by mixing relative and absolute input.
    assert a.aplicar(set()) and not a.raices
    def escribir():
        from seleccion import AgregarRutas
        d=QApplication.activeModalWidget()
        assert isinstance(d,AgregarRutas) and not d.sumar.isEnabled()
        d.texto.setPlainText("Lote\n../catalogo")
        assert not d.sumar.isEnabled()
        # Only names from caso_b.preparar. A parent covers its descendants.
        rutas="Lote\n"+w.origen+"/Reserva\nLote/Fondo\nLote"
        d.texto.setPlainText(rutas)
        assert d.sumar.isEnabled()
        d.texto.setPlainText("Lote\nReserva\nLote/Fondo")
        captura(d,"buscar-por-ruta")
        d.texto.setPlainText(rutas)
        d.sumar.click()
    QTimer.singleShot(170,escribir)
    a.anadir.click()
    assert a.raices=={"Lote","Reserva"} and a.excluidas.count()==2 and len(a.ambito)==64
    contar("RUTAS_ESCRITAS_OK")
    a.perfil.setCurrentIndex(0)
    captura(w,"buscar-exclusiones")
    QTimer.singleShot(100,confirmar)
    a.arrancar.click()
    b=w.visual
    assert w.trabajando and w.stack.currentWidget() is b
    hasta(lambda:not w.trabajando,210)
    assert not b.ampliar.isChecked() and b.pagina["total"]==b.pagina["cercanos"]
    b.ampliar.click()
    assert b.pagina["total"]==7 and not w.expo.isVisible()
    assert all(c.icon().isNull() for c in b.tarjetas)
    assert not b.privada.isActive()
    captura(w,"buscar-resultados")
    assert w.reportes.isVisible()
    from PyQt5.QtWidgets import QLabel
    def inspeccionar():
        d=QApplication.activeModalWidget()
        assert d and d.windowTitle()==tr("Resumen local")
        texto=next(q.text() for q in d.findChildren(QLabel) if q.text().startswith("Penguin Frame Sorter 1.0.1  /  "))
        assert ("Completed queries" if en_ingles() else "Consultas completadas")+" · 1–4" in texto
        assert b.frase.text() not in texto and w.origen not in texto
        guardar=next(q for q in d.findChildren(QPushButton) if q.property("qa")=="guardarResumen")
        assert not guardar.isEnabled()
        captura(d,"resumen-local")
        d.reject()
    QTimer.singleShot(800,inspeccionar)
    w.reportes.click()
    assert not w.trabajando and b.pagina["total"]==7
    b.tipo.setCurrentIndex(b.tipo.findData("video"))
    assert b.pagina["total"]==2
    b.tipo.setCurrentIndex(b.tipo.findData(""))
    assert b.pagina["total"]==7
    QTimer.singleShot(120,confirmar)
    b.revelar.click()
    hasta(lambda:all(not c.icon().isNull() for c in b.tarjetas[:7]),110)
    assert b.privada.isActive()
    captura(w,"buscar-muestras")
    w.resize(1000,690)
    QTest.qWait(270)
    assert all(c.fontMetrics().horizontalAdvance(c.text())<=c.width()-35 for c in b.tarjetas[:7])
    assert all(not c.icon().isNull() and c.accessibleName() for c in b.tarjetas[:7])
    captura(w,"buscar-compacta")
    w.tema.click()
    QTest.qWait(200)
    captura(w,"buscar-clara")
    w.tema.click()
    w.resize(1340,855)
    b.activacion(Qt.ApplicationInactive)
    assert not b.privada.isActive() and all(c.icon().isNull() for c in b.tarjetas)
    assert all(c.accessibleName()==c.property("rotulo") for c in b.tarjetas[:7])
    b.frase.setText("videos of colorful circles" if en_ingles() else "vídeos de círculos de colores")
    assert not b.pagina and not b.revelar.isEnabled() and b.buscar.isEnabled()
    QTest.keyClick(b.frase,Qt.Key_Return)
    hasta(lambda:not w.trabajando,110)
    assert b.tipo.currentData()=="video" and b.pagina["total"]==2
    abiertas=[]
    def vista():
        v=QApplication.activeModalWidget()
        if v is None:
            QTimer.singleShot(90,vista)
            return
        assert v.windowTitle()==tr("Vista privada") and not v.imagen.pixmap().isNull()
        assert v.privada.isActive() and v.privada.interval()==120000 and v.ruta.toPlainText()
        assert v.total>1 and v.mejor==v.actual and not v.coincidencia.isEnabled()
        if not abiertas:
            inicial=v.pix.toImage()
            captura(v,"buscar-instante")
            while v.actual:
                anterior=v.actual
                QTest.keyClick(v,Qt.Key_Left)
                hasta(lambda:not v.pidiendo,40)
                assert v.actual==anterior-1
            assert not v.anterior.isEnabled()
            for j in range(1,v.total):
                inicio=v.segundos
                if j==1:
                    QTest.keyClick(v,Qt.Key_Right)
                else:
                    v.siguiente.click()
                hasta(lambda:not v.pidiendo,40)
                assert v.actual==j and v.segundos>inicio
            assert not v.siguiente.isEnabled()
            if v.actual==v.mejor:
                v.anterior.click()
                hasta(lambda:not v.pidiendo,40)
            assert v.coincidencia.isEnabled()
            v.coincidencia.click()
            hasta(lambda:not v.pidiendo,40)
            assert v.actual==v.mejor and v.pix.toImage()==inicial
            QTest.keyClick(v,Qt.Key_Escape)
        elif len(abiertas)==1:
            (v.siguiente if v.actual==0 else v.anterior).click()
            assert v.pidiendo
            b.activacion(Qt.ApplicationInactive)
        else:
            v.privada.start(30)
            hasta(lambda:v.cerrada,4)
        assert v.cerrada and v.pix.isNull() and not v.privada.isActive()
        assert not v.ruta.toPlainText() and not v.titulo.text()
        abiertas.append(v)
    for paso in range(3):
        QTimer.singleShot(110,vista)
        b.tarjetas[0].click()
        assert len(abiertas)==paso+1 and b.visor is None
        hasta(lambda:not w.bus.cola,40)
        assert all(v.pix.isNull() and not v.ruta.toPlainText() for v in abiertas)
    contar("NAVEGAR_MUESTRAS_OK · Teclado, botones, cierre, respuesta tardía y temporizador")
    b.volver.click()
    assert w.stack.currentIndex()==1 and not b.pagina and not b.frase.text()
    assert a.raices=={"Lote","Reserva"} and a.frase.text()
    a.aplicar(a.raices|{"Lote adicional"})
    QTimer.singleShot(100,confirmar)
    a.arrancar.click()
    hasta(lambda:not w.trabajando,210)
    assert not b.ampliar.isChecked()
    b.ampliar.click()
    assert b.pagina["total"]==1
    b.salir.click()
    assert not w.trabajando and not w.origen and not w.buscar and not w.memoria
    assert not b.pagina and not b.frase.text() and not a.frase.text() and not e.frase.text()
    assert w.stack.currentIndex()==4
    w.bts["Selección"].click()
    assert w.stack.currentIndex()==0 and not w.entrada.origen.text()
    w.close()
    contar("GUI_BUSCAR_OK · 7 vistas privadas, 2 vídeos, 1 tras ampliar exclusiones, sin catálogo")
    contar("GUI_OK")

def memoria(w):
    presentacion(w)
    inicio=time.monotonic()
    while not w.info:
        assert time.monotonic()-inicio<60
        QTest.qWait(120)
    w.resize(1340,855)
    p=w.portada
    assert p.ram.isEnabled() and not p.ram.isChecked()
    p.origen.setText("/dev/shm/pfsorter-qa-"+os.environ["PFSORTER_QA"]+"/origen")
    p.asegurar.setChecked(True)
    p.clave.setText("Solo para probar")
    p.trabajo.setText("/inexistente")
    p.ram.click()
    assert not p.trabajo.text() and not p.clave.text() and not p.asegurar.isChecked()
    assert not p.elegir_cat.isEnabled() and not p.trabajo.isEnabled() and not p.asegurar.isEnabled()
    p.solo.setChecked(True)
    QTest.qWait(100)
    captura(w,"prueba-ram")
    assert p.avanzar.isEnabled()
    p.avanzar.click()
    assert w.memoria and not w.trabajo and w.stack.currentIndex()==1
    a=w.alcance
    w.resize(1480,955)
    QTest.qWait(240)
    root=a.arbol.topLevelItem(0)
    for i in range(root.childCount()):
        item=root.child(i)
        if item.data(0,Qt.UserRole) in ("Lote","Reserva"):
            item.setSelected(True)
    a.lote(True)
    assert set(a.raices)=={"Lote","Reserva"}
    a.perfil.setCurrentIndex(0)
    captura(w,"exclusiones-ram")
    QTimer.singleShot(100,confirmar)
    a.arrancar.click()
    while w.trabajando:
        assert time.monotonic()-inicio<140
        QTest.qWait(180)
    assert w.disponible and w.galeria.total==4 and not w.expo.isVisible()
    w.ir("Repetidas")
    assert w.galeria.total==3 and "RAM" in w.priv.text()
    herencia(w)
    p=w.portada
    assert not w.memoria and not w.trabajo and not w.disponible and not w.galeria.filas
    assert not p.origen.text() and p.ram.isChecked()
    w.close()
    contar("GUI_OK")

def escala(w):
    inicio=time.monotonic()
    while not w.info:
        assert time.monotonic()-inicio<60
        QTest.qWait(120)
    w.resize(1920,1000)
    base="/dev/shm/pfsorter-qa-"+os.environ["PFSORTER_QA"]
    w.portada.origen.setText(base+"/origen")
    w.portada.trabajo.setText(base+"/catalogo")
    w.portada.asegurar.setChecked(True)
    w.portada.clave.setText("Clave de prueba 19")
    w.portada.solo.setChecked(True)
    w.portada.avanzar.click()
    assert w.stack.currentIndex()==1
    QTest.qWait(180)
    a=w.alcance
    if not a.raices:
        root=a.arbol.topLevelItem(0)
        for i in range(root.childCount()):
            item=root.child(i)
            if item.data(0,Qt.UserRole) in ("Lote","Reserva"):
                item.setSelected(True)
        a.lote(True)
    assert set(a.raices)=={"Lote","Reserva"}
    a.perfil.setCurrentIndex(0)
    contar(["modo",a.modo.currentIndex()])
    QTimer.singleShot(100,confirmar)
    a.arrancar.click()
    assert w.trabajando
    fase=""
    while w.trabajando:
        QTest.qWait(280)
        # Test-only ceiling on shared CPUs. Never changes product timeouts.
        assert time.monotonic()-inicio<3600
        if w.proceso.fase.text()!=fase:
            fase=w.proceso.fase.text()
            contar([fase,round(time.monotonic()-inicio,2)])
    QTest.qWait(400)
    g=w.galeria
    assert w.stack.currentIndex()==2 and g.total==8 and g.res["rutas"]==200000
    av=w.peticion("estado")["progreso"]
    contar(["contenidos",g.total,"rutas",g.res["rutas"],"reutilizados",av["reusados"],"catalogo",av["tam_catalogo"]])
    ini=time.monotonic()
    w.ir("Repetidas")
    assert g.total==199992 and len(g.filas)==60
    contar(["repetidas",round(time.monotonic()-ini,4)])
    ini=time.monotonic()
    g.pagina(2500)
    assert g.pos==150000 and g.lista.count()==60
    contar(["pagina",round(time.monotonic()-ini,4)])
    w.ir("Todas las rutas")
    g.buscar.setText("fotos")
    ini=time.monotonic()
    g.primera()
    assert g.total==200000
    contar(["busqueda",round(time.monotonic()-ini,4)])
    ini=time.monotonic()
    g.pagina(3000)
    assert g.pos==180000 and g.lista.count()==60
    contar(["busqueda_pagina",round(time.monotonic()-ini,4)])
    w.close()
    contar("ESCALA_OK")

def hasta(condicion,segundos=40):
    inicio=time.monotonic()
    while not condicion():
        assert time.monotonic()-inicio<segundos
        QTest.qWait(120)

def al_mostrar(titulo,accion):
    # A request can run a nested event loop before QDialog.exec_ starts.
    # Do not mistake a slow response for a visible report dialog.
    fin=time.monotonic()+25
    def observar():
        v=QApplication.activeModalWidget()
        if v and v.isVisible() and v.windowTitle()==titulo:
            accion(v)
            return
        assert time.monotonic()<fin,"No apareció el diálogo solicitado"
        QTimer.singleShot(40,observar)
    QTimer.singleShot(80,observar)


def muestra(w):
    from visor import HojaPrivada,Visor,Comparar
    from dialogos import Medicion,Rendimiento,Personas
    hasta(lambda:bool(w.info))
    presentacion(w)
    w.resize(1480,955)
    base="/dev/shm/pfsorter-qa-"+os.environ["PFSORTER_QA"]
    w.portada.origen.setText(base+"/origen")
    w.portada.trabajo.setText(base+"/catalogo")
    w.portada.solo.setChecked(True)
    w.portada.avanzar.click()
    a=w.alcance
    QTest.qWait(300)
    root=a.arbol.topLevelItem(0)
    for i in range(root.childCount()):
        item=root.child(i)
        if item.data(0,Qt.UserRole) in ("Lote","Reserva"):
            item.setSelected(True)
    a.lote(True)
    assert set(a.raices)=={"Lote","Reserva"}
    a.perfil.setCurrentIndex(0)
    a.caras.setChecked(True)
    captura(w,"prueba-seleccion")
    QTimer.singleShot(100,confirmar)
    a.arrancar.click()
    assert w.trabajando
    def vigilar():
        if w.cerrando:
            return
        modal=QApplication.activeModalWidget()
        if modal:
            contar(["modal",modal.windowTitle()])
        elif w.trabajando:
            contar(["trabajo",w.proceso.fase.text()])
        QTimer.singleShot(8000,vigilar)
    QTimer.singleShot(10000,vigilar)
    hasta(lambda:not w.trabajando,830)
    g=w.galeria
    assert w.disponible
    contar(["galeria",g.res["rutas"],g.res["principales"],g.res["adicionales"],g.res["privadas"],g.res["conjuntos"]])
    assert g.res["adicionales"]==2
    g.tam.setValue(204)
    def visibles():
        return [r["u"] for i,r in enumerate(g.filas) if not r["privado"]
            and g.lista.visualItemRect(g.lista.item(i)).intersects(g.lista.viewport().rect())]
    hasta(lambda:len(g.pix)>=5 and all(u in g.pix for u in visibles()))
    QTest.qWait(900)
    captura(w,"biblioteca")
    from galeria import Filtros,Valores
    filtros=Filtros(g)
    def elegir_carpeta():
        v=QApplication.activeModalWidget()
        if not isinstance(v,Valores):
            QTimer.singleShot(60,elegir_carpeta)
            return
        assert v.elegir.isEnabled() and v.filas and v.lista.count()>0
        captura(v,"carpetas")
        v.elegir.click()
    QTimer.singleShot(250,elegir_carpeta)
    filtros.elegir("carpeta")
    assert filtros.carpeta_id and filtros.campos["carpeta"].text()
    filtros.aplicar()
    g.primera()
    assert g.filtros["carpeta_id"] and g.total>0
    contar("ELECCION_CARPETA_OK")
    g.limpiar()
    hasta(lambda:all(u in g.pix for u in visibles()))
    w.resize(2180,950)
    QTest.qWait(1200)
    captura(w,"panoramica")
    w.resize(1440,905)
    assert g.res["personas"]
    h=Personas(w)
    h.show()
    hasta(lambda:h.lista.count()>0 and not h.lista.item(0).icon().isNull())
    captura(h,"rostros")
    h.reject()
    QTest.qWait(120)
    normales=[i for i,e in enumerate(g.filas) if not e["privado"]]
    for i in normales[:2]:
        g.lista.item(i).setSelected(True)
    assert g.comparar.isEnabled()
    x=Comparar(g,normales[:2])
    x.show()
    QTest.qWait(1200)
    captura(x,"comparar")
    x.accept()
    QTest.qWait(100)
    z=Visor(g,normales[0])
    z.show()
    hasta(lambda:z.im.pix is not None)
    captura(z,"visor")
    componentes=[]
    def comprobar_dialogo(v):
        from PyQt5.QtWidgets import QTreeWidget
        tabla=v.findChild(QTreeWidget)
        assert tabla and tabla.topLevelItemCount()>0
        componentes.append(True)
        v.reject()
    al_mostrar(tr("Rutas e integridad"),comprobar_dialogo)
    contar("COMPONENTES")
    z.copias.click()
    assert componentes==[True]
    z.zoom.setValue(125)
    z.activateWindow()
    QTest.qWait(120)
    QTest.keyClick(z,Qt.Key_Right)
    QTest.qWait(300)
    assert z.indice==normales[0]+1
    if z.isVisible():
        z.accept()
    QTest.qWait(100)
    assert w.peticion("accion",accion="deshacer")["cambios"]==1
    assert w.peticion("accion",accion="deshacer")["cambios"]==0
    contar("VISOR_OK")
    w.ir("Revisión privada")
    QTest.qWait(300)
    assert g.total>=4 and not g.pix and not g.pendientes
    captura(w,"privadas")
    q=HojaPrivada(g)
    q.show()
    hasta(lambda:q.n==len(g.filas))
    hasta(lambda:any(not q.lista.item(i).icon().isNull() for i in range(q.n)))
    q.lista.item(0).setSelected(True)
    q.guardar.click()
    assert q.elegidos==[0] and not g.pix
    w.ir("Biblioteca")
    g.buscar.setText("videos" if en_ingles() else "vídeos")
    g.primera()
    assert g.total==2 and all(r["privado"] for r in g.filas)
    contar("VIDEOS")
    z=Visor(g,0)
    z.show()
    assert z.dato is None and not z.im.pix
    z.privada.click()
    hasta(lambda:z.im.pix is not None)
    z.peli.click()
    hasta(lambda:z.pos>.16)
    z.peli.click()
    z.accept()
    w.ir("Biblioteca")
    contar("REPRODUCCION_OK")
    m=Medicion(w,w.peticion("medicion"))
    m.show()
    QTest.qWait(180)
    m.accept()
    d=Rendimiento(w,g.res)
    d.show()
    QTest.qWait(170)
    captura(d,"rendimiento")
    d.accept()
    comprobar_exportacion(w,base)
    w.close()
    contar("GUI_OK")


def comprobar_exportacion(w,base):
    from dialogos import Copias,Simulacion,Informe
    from PyQt5.QtWidgets import QTreeWidget,QPlainTextEdit
    hechos=[]
    def esperar():
        if w.cerrando:
            return
        m=QApplication.activeModalWidget()
        if not m:
            QTimer.singleShot(100,esperar)
            return
        if not hechos:
            assert isinstance(m,Copias)
            assert not m.anio.isChecked() and not m.priv.isChecked()
            assert not m.carpetas_en.isChecked()
            if en_ingles():
                m.carpetas_en.click()
            assert not m.temas.isChecked() and not m.temas.isEnabled()
            m.destino.setText(base+"/copias")
            m.priv.setChecked(True)
            assert m.temas.isEnabled() and not m.temas.isChecked()
            m.temas.setChecked(True)
            m.priv.setChecked(False)
            assert not m.temas.isChecked() and not m.temas.isEnabled()
            m.priv.setChecked(True)
            m.temas.setChecked(True)
            hechos.append("destino")
            m.ok.click()
        elif hechos==["destino"]:
            assert isinstance(m,Simulacion) and m.d["cuentas"]["principales"]==26
            assert m.d["temas_privados"] and not m.d["anio"]
            assert m.d["carpetas_en"] is en_ingles()
            privada,normal,repetida=("Private","Organized","Duplicates") if en_ingles() else ("Privadas","Organizadas","Repetidas")
            assert m.privado.text().endswith("/"+privada+"/")
            assert all(p.split("/")[0] in (privada,normal,repetida) for p in m.d["arbol"])
            assert m.d["cuentas"]["adicionales"]==2 and m.d["cuentas"]["aux"]==2
            assert not m.permiso.isChecked() and not m.crear.isEnabled()
            captura(m,"previa-copias")
            def arbol(v):
                l=v.findChild(QTreeWidget)
                assert l and l.topLevelItemCount()>0
                captura(v,"arbol")
                hechos.append("arbol")
                v.accept()
            al_mostrar(tr("Árbol de carpetas previsto"),arbol)
            m.arbol.click()
            assert hechos[-1]=="arbol"
            m.permiso.click()
            assert m.crear.isEnabled()
            hechos.append("crear")
            m.crear.click()
        else:
            assert hechos[-1]=="crear" and m.windowTitle()=="Penguin Frame Sorter"
            captura(m,"resultado-copias")
            m.accept()
            hechos.append("fin")
            return
        QTimer.singleShot(120,esperar)
    QTimer.singleShot(120,esperar)
    w.expo.click()
    hasta(lambda:hechos[-1]=="fin",90)
    assert w.peticion("informe")["filas"]==[]
    informe=Informe(w,"informe")
    informe.show()
    QTest.qWait(200)
    assert informe.tabla.rowCount()==30 and all(x["estado"]=="VERIFICADA" for x in informe.filas)
    captura(informe,"informe")
    def atributos(v):
        t=v.findChild(QPlainTextEdit)
        assert tr("Bytes idénticos y SHA-256 verificado · ") in t.toPlainText() and tr("Modificación") in t.toPlainText()
        t.verticalScrollBar().setValue(t.verticalScrollBar().maximum())
        captura(v,"atributos")
        hechos.append("atributos")
        v.accept()
    al_mostrar(tr("Detalles de la ruta"),atributos)
    informe.ver(0,0)
    assert hechos[-1]=="atributos"
    informe.accept()
    contar("EXPORTACION_GUI_OK 28 medios y 2 auxiliares · árbol, autorización privada e informe")

def lotes(w):
    """Ejercicio bilingüe con dibujos del paquete de demostración y controles reales de Qt."""
    from PyQt5.QtCore import QRect
    from PyQt5.QtWidgets import QComboBox,QTableWidget,QLabel,QCheckBox
    from idioma import decimal
    hasta(lambda:bool(w.info),90)
    w.resize(1430,960)
    if "bilingual_" in os.environ["PFSORTER_QA"]:
        w.idioma.click()
        assert en_ingles()
    ram=os.environ["PFSORTER_QA"].startswith("gui_etiquetas_ram_")
    base="/dev/shm/pfsorter-qa-"+os.environ["PFSORTER_QA"]
    w.portada.origen.setText(base+"/origen")
    if ram:
        assert w.portada.ram.isEnabled()
        w.portada.ram.click()
        assert not w.portada.trabajo.text() and not w.portada.trabajo.isEnabled()
    else:
        w.portada.trabajo.setText(base+"/catalogo")
    w.portada.solo.setChecked(True)
    w.portada.avanzar.click()
    a=w.alcance
    hasta(lambda:a.arbol.topLevelItemCount()>0 and a.arbol.topLevelItem(0).childCount()>1)
    raiz=a.arbol.topLevelItem(0)
    for i in range(raiz.childCount()):
        item=raiz.child(i)
        item.setSelected(item.data(0,Qt.UserRole) in ("Lote","Reserva"))
    a.lote(True)
    assert set(a.raices)=={"Lote","Reserva"}
    a.perfil.setCurrentIndex(0)
    QTimer.singleShot(100,confirmar)
    a.arrancar.click()
    assert w.trabajando
    contar("Analizando la galería sintética para el ejercicio de corrección")
    hasta(lambda:not w.trabajando,830)
    g=w.galeria
    assert w.disponible and g.total==26 and len(g.filas)==26
    assert w.memoria==ram and w.expo.isVisible()!=ram
    # El conductor solo revela las rutas de dibujos generados por este ensayo.
    local={}
    def detalle(r):
        return w.peticion("detalle",u=r["u"],revelar=True)
    for r in g.filas:
        for _,ruta in detalle(r)["rutas"]:
            assert ruta not in local
            local[ruta]=r["gid"]
    figura_a="Naturaleza/Figura A.png"
    otro="Naturaleza/Figura B.png"
    figura_c="Naturaleza/Figura C.png"
    aves=["Naturaleza/"+s+".png" for s in ("Alas de limón","Cielo","Sombra")]
    visita="Naturaleza/Visita.png"
    assert len(local)==28 and len(set(local.values()))==26
    assert local[figura_a]==local["Viajes/Vista adicional.png"]
    def fila(ruta):
        return next(r for r in g.filas if r["gid"]==local[ruta])
    def etiquetas(ruta):
        return detalle(fila(ruta))["etiquetas"]
    def seleccionar(rutas):
        if g.todos.isChecked():
            g.todos.click()
        g.lista.clearSelection()
        ids={local[x] for x in rutas}
        for i,r in enumerate(g.filas):
            if r["gid"] in ids:
                g.lista.item(i).setSelected(True)
        assert len(g.indices())==len(ids) and g.etiquetar.isEnabled()
    def boton(d,texto):
        b,=[x for x in d.findChildren(QPushButton) if x.text()==tr(texto) and x.isVisible()]
        assert b.isEnabled()
        return b
    def al_abrir(titulo,fn):
        # El bucle de Qt procesa temporizadores mientras espera al catálogo.
        # Esperar el diálogo concreto, no un retardo supuesto de la consulta.
        limite=time.monotonic()+35
        hecho=[]
        def intentar():
            d=QApplication.activeModalWidget()
            if d is not None and d.windowTitle()==titulo and d.isVisible():
                fn()
                hecho.append(True)
                return
            assert time.monotonic()<limite
            QTimer.singleShot(60,intentar)
        QTimer.singleShot(100,intentar)
        return hecho
    def marcar(rutas,k,evaluar,valor,foto=False):
        seleccionar(rutas)
        def responder():
            d=QApplication.activeModalWidget()
            assert d.windowTitle()==tr("Corrección por lote")
            combos=d.findChildren(QComboBox)
            lista,=[c for c in combos if c.findData(k)>=0]
            salida,=[c for c in combos if c.findText(tr("Reservar para evaluar la IA"))>=0]
            lista.setCurrentIndex(lista.findData(k))
            assert lista.currentText()==g.nombres[k]
            assert salida.currentIndex()==0 and salida.currentText()==tr("Corregir las sugerencias")
            preferencia,=[q for q in d.findChildren(QCheckBox) if q.text()==tr("Usar como tema principal al copiar")]
            assert not preferencia.isChecked() and preferencia.isVisible()!=ram
            if not ram:
                preferencia.click()
                assert preferencia.isChecked()
            salida.setCurrentIndex(int(evaluar))
            assert preferencia.isEnabled()!=evaluar
            if evaluar:
                assert not preferencia.isChecked()
            QTest.qWait(70)
            ayuda,=[q for q in d.findChildren(QLabel) if q.wordWrap()]
            h=ayuda.fontMetrics().boundingRect(QRect(0,0,ayuda.width(),1600),Qt.TextWordWrap,ayuda.text()).height()
            assert 0<h<=ayuda.height() and d.height()<=660
            if not ram:
                assert preferencia.fontMetrics().horizontalAdvance(preferencia.text())+25<=preferencia.width()
                if not evaluar and valor==1:
                    preferencia.setChecked(False)
            if foto:
                captura(d,"correccion")
            boton(d,{0:"Cancelar",1:"Sí corresponde",-1:"No corresponde"}[valor]).click()
        hecho=al_abrir(tr("Corrección por lote"),responder)
        g.etiquetar.click()
        assert hecho and g.total==26
    def medidas(k):
        return next(r for r in w.peticion("medicion")["filas"] if r["k"]==k)
    def comprobar_tabla(k,datos,foto=False):
        def porcentaje(a,b):
            return decimal(f"{a*100/b:.1f} %") if b else "—"
        def leer():
            d=QApplication.activeModalWidget()
            assert d.windowTitle()==tr("Calidad de las sugerencias")
            t=d.findChild(QTableWidget)
            i,=[i for i in range(t.rowCount()) if t.item(i,0).text()==g.nombres[k]]
            t.scrollToItem(t.item(i,0))
            assert t.horizontalHeaderItem(8).text()==tr("Fuera")
            n,vp,fp,fn,pendientes,fuera=datos
            esperado=[str(n),str(vp) if n else "—",str(fp) if n else "—",str(fn) if n else "—",
                      porcentaje(vp,vp+fp),porcentaje(vp,vp+fn),porcentaje(pendientes,n),str(fuera)]
            assert [t.item(i,j).text() for j in range(1,9)]==esperado
            t.selectRow(i)
            if foto:
                for ancho,alto in ((740,480),(1060,670)):
                    d.resize(ancho,alto)
                    QTest.qWait(140)
                    t.scrollToItem(t.item(i,0))
                    largo=max(t.fontMetrics().horizontalAdvance(n) for n in g.nombres.values())
                    assert t.columnWidth(0)>=largo
                    assert (t.horizontalScrollBar().maximum()>0)==(ancho==740)
                    captura(d,"calidad-compacta" if ancho==740 else "calidad")
                contar("LECTURA_OK · ayuda sin recortar, categorías legibles en 740 y 1060")
            boton(d,"Cerrar").click()
        def abrir():
            v=QApplication.activeModalWidget()
            assert v.windowTitle()==tr("Informes del catálogo")
            leido=al_abrir(tr("Calidad de las sugerencias"),leer)
            boton(v,"Calidad por categoría").click()
            assert leido
            boton(v,"Cerrar").click()
        hecho=al_abrir(tr("Informes del catálogo"),abrir)
        w.reportes.click()
        assert hecho
    originales={x:etiquetas(x) for x in aves+[visita,figura_a,otro,figura_c]}
    comprobar_tabla(13,(0,0,0,0,0,0))
    marcar(aves,13,True,0)
    assert medidas(13)["n"]==0
    marcar(aves,13,True,1,True)
    marcar([visita],13,True,-1)
    assert all(etiquetas(x)==originales[x] for x in originales)
    # Recuento independiente a partir de las decisiones previas a la reserva.
    def decision(x):
        if fila(x)["estado"]!="OK":
            return 0
        return next((t[3] for t in originales[x] if t[0]==13),-1)
    vp=sum(decision(x)==1 for x in aves)
    fp=int(decision(visita)==1)
    pendientes=sum(decision(x)==0 for x in aves+[visita])
    esperado=(4,vp,fp,3-vp,pendientes,0)
    assert tuple(medidas(13)[i] for i in ("n","vp","fp","fn","pendientes","excluidos"))==esperado
    comprobar_tabla(13,esperado,True)
    contar(["Rótulos de prueba, sin medir precisión real","n vp fp fn pendientes fuera",list(esperado)])
    # La reserva no es una corrección. Un ejemplo corregido se excluye al medir.
    marcar([figura_a,figura_c],3,False,1)
    for ruta in (figura_a,figura_c):
        assert [3,1.,6,1] in etiquetas(ruta)
    marcar([otro],3,False,-1)
    assert not any(t[0]==3 for t in etiquetas(otro))
    marcar([figura_a],3,True,1)
    assert medidas(3)["n"]==0 and medidas(3)["excluidos"]==1
    comprobar_tabla(3,(0,0,0,0,0,1))
    g.deshacer.click()
    assert medidas(3)["excluidos"]==0 and [3,1.,6,1] in etiquetas(figura_a)
    g.deshacer.click()
    assert etiquetas(otro)==originales[otro] and [3,1.,6,1] in etiquetas(figura_c)
    g.deshacer.click()
    assert all(etiquetas(x)==originales[x] for x in originales)
    assert medidas(13)["n"]==4
    contar("LOTES_OK · 2 positivas, 1 negativa, 1 reserva excluida, 3 deshacer, duplicado agrupado")
    def agrupar(aceptar):
        if not g.todos.isChecked():
            g.todos.click()
        def confirmar_grupo():
            d=QApplication.activeModalWidget()
            assert d.windowTitle()=="Penguin Frame Sorter"
            boton(d,"Aplicar al lote" if aceptar else "Volver").click()
        def marcar_grupo():
            d=QApplication.activeModalWidget()
            assert d.windowTitle()==tr("Marcas del catálogo")
            boton(d,"Apartar").click()
        elegido=al_abrir(tr("Marcas del catálogo"),marcar_grupo)
        confirmado=al_abrir("Penguin Frame Sorter",confirmar_grupo)
        g.marcar.click()
        assert elegido and confirmado
    assert all(r["marca"]==0 for r in g.filas)
    agrupar(False)
    assert all(r["marca"]==0 for r in g.filas)
    agrupar(True)
    assert len(g.filas)==26 and all(r["marca"]==-1 for r in g.filas)
    g.deshacer.click()
    assert len(g.filas)==26 and all(r["marca"]==0 for r in g.filas)
    g.deshacer.click()
    assert medidas(13)["n"]==3
    g.deshacer.click()
    assert medidas(13)["n"]==0
    contar("FILTRO_COMPLETO_OK · cancelación, 26 marcas, 1 deshacer, 2 reservas deshechas")
    if ram:
        QTimer.singleShot(100,confirmar)
    w.close()
    assert w.cerrando
    contar("GUI_OK")
