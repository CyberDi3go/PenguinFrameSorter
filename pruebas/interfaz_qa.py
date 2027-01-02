"""Conductor exclusivo de la variante de pruebas. Envía capturas sintéticas a su proceso padre."""
import os,sys,base64,time
from PyQt5.QtCore import QBuffer,QByteArray,QIODevice,QPoint,QRect,QTimer,Qt
from PyQt5.QtWidgets import QApplication,QPushButton,QDialog
from PyQt5.QtTest import QTest
from integracion import contar
from idioma import tr,en_ingles,nombre_categoria
from paleta import tema_claro
from estilo import tema,CLARO,OSCURO,NEGRO

def presentacion(w):
    """Ejercita los controles de sesión. Ninguna traducción se usa como clave."""
    assert tema()==OSCURO and not en_ingles()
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
    # Los tres temas se eligen en el menú, que es un panel de la propia ventana.
    QTest.mouseClick(w.bmenu,Qt.LeftButton)
    QTest.qWait(150)
    assert w.menu_flotante.isVisible()
    captura(w,"menu")
    for t in (NEGRO,CLARO):
        QTest.mouseClick(w.temas[t],Qt.LeftButton)
        QTest.qWait(160)
        assert tema()==t and w.temas[t].isChecked() and w.preferencias["tema"]==t
        captura(w,"negro-es" if t==NEGRO else "claro-es")
    w.cerrar_menu()
    for i in range(3):
        w.idioma.click()
        QTest.qWait(200)
        assert en_ingles()==(i%2==0) and tema_claro()
        assert w.portada.origen.text()=="/Photos/Archivo local"
        assert w.portada.trabajo.text()=="/PenguinFrameSorter Library"
        assert not w.portada.solo.isChecked() and not w.portada.avanzar.isEnabled()
        assert w.portada.clave.text()==""
    assert w.idioma.text()=="Español" and w.ayuda.text()=="Quick guide"
    assert w.expo.text().strip()=="Organize" and w.portada.avanzar.text()=="Continue"
    assert w.calculo.text().strip()=="CPU"
    assert w.alcance.perfil.itemText(0)=="Low resource use" and w.alcance.perfil.itemData(0)=="Ahorro"
    assert nombre_categoria(2,"Aves de referencia")=="Reference birds"
    assert nombre_categoria(45,"Aves de referencia")=="Aves de referencia"
    assert nombre_categoria(1,"Abrir")=="Abrir"
    w.portada.origen.clear()
    w.portada.trabajo.clear()
    w.cambiar_tema(OSCURO)
    assert not tema_claro()
    QTest.qWait(210)
    captura(w,"oscuro-en")
    w.cambiar_tema(CLARO)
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
def excluir(a):
    """Excluir Lote y Reserva con sus casillas del árbol."""
    hasta(lambda:a.arbol.topLevelItemCount()>0 and a.arbol.topLevelItem(0).childCount()>1)
    root=a.arbol.topLevelItem(0)
    for i in range(root.childCount()):
        item=root.child(i)
        item.setSelected(item.data(0,Qt.UserRole) in ("Lote","Reserva"))
    a.lote(True)
    assert set(a.raices)=={"Lote","Reserva"}
    a.perfil.setCurrentIndex(0)

def carpetas(w):
    """Nombre, recuento y destino de cada carpeta de la cuadrícula."""
    q=w.galeria.cuadricula
    return [q.item(i).data(Qt.UserRole) for i in range(q.count())]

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
    assert not w.portada.avanzar.isEnabled() and w.portada.falta.text()
    w.portada.solo.setChecked(True)
    w.portada.avanzar.click()
    assert w.stack.currentIndex()==1 and not w.lateral.isVisible()
    QTest.qWait(180)
    a=w.alcance
    assert not w.idioma.isEnabled()
    excluir(a)
    assert not hasattr(a,"modelo")
    captura(w,"seleccion")
    a.arrancar.click()
    assert w.trabajando and QApplication.activeModalWidget() is None
    QTest.qWait(240)
    captura(w,"proceso")
    while w.trabajando:
        QTest.qWait(180)
        assert time.monotonic()-t<190
    hasta(lambda:not w.detras,190)
    QTest.qWait(900)
    # Al terminar se ven carpetas, no una lista ni un aviso que interpretar.
    g=w.galeria
    assert w.stack.currentIndex()==2 and w.lateral.isVisible() and g.interior.currentIndex()==0
    assert len(w.nav.buttons())==4 and set(w.cuentas)=={"Biblioteca","Personas","Repetidas","Revisar"}
    filas=carpetas(w)
    assert filas[0]["nombre"]==tr("Todas") and g.datos["total"]==4
    captura(w,"carpetas")
    # En media pantalla, la barra lateral se queda en iconos y todo cabe entero.
    w.resize(900,700)
    QTest.qWait(160)
    assert w.width()==900 and w.plegada and w.lateral.width()==64
    for b in (*w.nav.buttons(),w.bcharla,w.expo,w.bmenu):
        zona=QRect(b.mapTo(w,QPoint()),b.size())
        assert w.rect().contains(zona) and b.width()>=b.sizeHint().width() and b.accessibleName()+b.text()
    captura(w,"estrecha")
    w.resize(1420,860)
    QTest.qWait(160)
    assert not w.plegada and w.nav.buttons()[0].text().strip()==tr("Carpetas")
    g.entrar(filas[0])
    QTest.qWait(210)
    assert g.total==4 and g.interior.currentIndex()==1 and w.volver.isVisible()
    captura(w,"galeria")
    # La barra lateral se encoge y se despliega con su botón, con las fotos puestas.
    for ancho in (64,224):
        fotos=g.lista.width()
        w.blateral.click()
        QTest.qWait(60)
        assert w.telon.isVisible() and 64<=w.lateral.width()<=224
        QTest.qWait(600)
        assert not w.telon.isVisible() and w.lateral.width()==ancho and w.plegada==(ancho==64) and g.total==4
        assert g.lista.width()-fotos==(160 if ancho==64 else -160) and w.nombre.isVisible()==(ancho==224)
    w.blateral.click()
    w.resize(1400,850)
    assert not w.telon.isVisible() and w.plegada
    w.blateral.click()
    w.resize(1420,860)
    QTest.qWait(160)
    assert not w.plegada and w.lateral.width()==224 and w.bts["Biblioteca"].text().strip()==tr("Carpetas")
    w.volver.click()
    assert g.interior.currentIndex()==0 and not w.volver.isVisible()
    w.bts["Repetidas"].click()
    QTest.qWait(210)
    assert g.total==3 and w.cuentas["Repetidas"].text()=="3"
    captura(w,"repetidas")
    # Cambiar el tamaño con la colección abierta conserva la vista y los datos.
    # La pantalla virtual es menor que la ventana. Fijar aquí el factor.
    from estilo import tamano,cambiar_tamano
    cambiar_tamano(w,125)
    QTest.qWait(400)
    assert tamano(w.screen())==125 and w.isVisible() and w.stack.currentIndex()==2 and g.total==3
    captura(w,"repetidas-125")
    cambiar_tamano(w,100)
    w.resize(1420,860)
    QTest.qWait(300)
    assert tamano(w.screen())==100 and g.total==3
    from temas import TEMAS
    if en_ingles():
        assert w.ubicacion.text()=="Duplicates" and len(g.nombres)==len(TEMAS)
        assert g.nombres[1]=="Faces and portraits"
        w.cambiar_tema(OSCURO)
        assert not tema_claro() and g.total==3
        w.cambiar_tema(CLARO)
        assert tema_claro() and g.total==3
    g.lista.item(0).setSelected(True)
    assert g.barra.isVisible() and g.mas.isVisible()
    cantidad=g.filas[0]["n"]
    dict(g.acciones())[tr("Ver todas sus copias")]()
    assert g.vista_actual=="Todas las rutas" and g.total==cantidad and sum(e["principal"] for e in g.filas)==1
    contar("GRUPO_COMPLETO_OK")
    from galeria import Filtros,Valores
    f=Filtros(g)
    if en_ingles():
        assert "confianza" not in f.campos
        assert f.campos["calidad"].itemData(3)=="Borrosa" and f.campos["calidad"].itemText(3)=="Blurry"
        contar("FILTRO_BILINGUE_OK")
    f.show()
    QTest.qWait(120)
    captura(f,"filtros")
    def verificar():
        v=QApplication.activeModalWidget()
        if not isinstance(v,Valores):
            QTimer.singleShot(60,verificar)
            return
        if v.elegir.isEnabled():
            assert v.filas
            v.elegir.click()
        else:
            assert not v.filas and not v.lista.count()
            v.reject()
    QTimer.singleShot(250,verificar)
    f.elegir("carpeta")
    f.aplicar()
    g.primera()
    assert g.filtros["grupo"]
    g.quitar_filtros()
    assert g.total==7
    contar("LISTA_FILTROS_OK")
    w.bts["Revisar"].click()
    QTest.qWait(150)
    assert g.interior.currentIndex()==2
    captura(w,"por-revisar")
    g.buscar.setText("prueba de cambio")
    w.ir("Selección")
    a.aplicar(a.raices|{"Lote adicional"})
    assert not w.disponible and not g.buscar.text() and not g.nombres and not g.res and not g.filtros and not g.datos
    assert g.total==0 and not g.filas and not g.pix and not g.sin_vista and not g.ultimo_filtro
    assert not g.cuadricula.count() and not w.expo.isVisible() and not w.reportes.isVisibleTo(w.menu_flotante)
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
        assert not en_ingles() and w.ayuda.text()=="Guía rápida"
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
    assert w.stack.currentIndex()==4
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
    assert not hasattr(a,"modelo")
    excluir(a)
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
    assert w.trabajando and w.stack.currentIndex()==5
    hasta(lambda:not w.trabajando,210)
    assert not b.ampliar.isChecked() and b.pagina["total"]==b.pagina["cercanos"]
    b.ampliar.click()
    assert b.pagina["total"]==7 and not w.expo.isVisible()
    assert all(c.icon().isNull() for c in b.tarjetas)
    assert not b.privada.isActive()
    captura(w,"buscar-resultados")
    assert w.resumen_posible and not w.expo.isVisible()
    from PyQt5.QtWidgets import QLabel
    def inspeccionar():
        d=QApplication.activeModalWidget()
        assert d and d.windowTitle()==tr("Resumen local")
        texto=next(q.text() for q in d.findChildren(QLabel) if q.text().startswith("Penguin Frame Sorter 2.0  /  "))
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
    antes=tema()
    w.cambiar_tema(CLARO)
    QTest.qWait(200)
    captura(w,"buscar-clara")
    w.cambiar_tema(antes)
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
        assert v.windowTitle()==tr("Vista previa") and not v.imagen.pixmap().isNull()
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
    excluir(a)
    captura(w,"exclusiones-ram")
    a.arrancar.click()
    while w.trabajando:
        assert time.monotonic()-inicio<140
        QTest.qWait(180)
    assert w.disponible and w.galeria.datos["total"]==4 and not w.expo.isVisible()
    w.ir("Repetidas")
    assert w.galeria.total==3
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
    if a.raices:
        assert set(a.raices)=={"Lote","Reserva"}
        a.perfil.setCurrentIndex(0)
    else:
        excluir(a)
    contar(["modo",a.modo.currentIndex()])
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
    assert w.stack.currentIndex()==2 and g.datos["total"]==8 and g.res["rutas"]==200000
    av=w.peticion("estado")["progreso"]
    contar(["contenidos",g.datos["total"],"rutas",g.res["rutas"],"reutilizados",av["reusados"],"catalogo",av["tam_catalogo"]])
    ini=time.monotonic()
    w.ir("Repetidas")
    assert g.total==199992 and len(g.filas)==g.pag
    contar(["repetidas",round(time.monotonic()-ini,4)])
    ini=time.monotonic()
    g.pagina(1500)
    assert g.pos==1500*g.pag and g.lista.count()==g.pag
    contar(["pagina",round(time.monotonic()-ini,4)])
    w.ir("Todas las rutas")
    g.buscar.setText("fotos")
    ini=time.monotonic()
    g.primera()
    assert g.total==200000
    contar(["busqueda",round(time.monotonic()-ini,4)])
    ini=time.monotonic()
    g.pagina(1800)
    assert g.pos==1800*g.pag and g.lista.count()==g.pag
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
    from visor import Visor,Comparar
    from dialogos import Rendimiento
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
    excluir(a)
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
    # Las carpetas se ven ya. El repaso de las dudosas sigue por detrás, con su círculo arriba.
    g=w.galeria
    assert w.disponible and w.detras and w.anillo.isVisible() and w.stack.currentIndex()==2 and w.expo.isVisible()
    w.anillo.click()
    assert w.tarea_flotante.isVisible() and not w.menu_flotante.isVisible() and "%" in w.tarea_texto.text()
    QTest.qWait(200)
    captura(w,"repaso-detras")
    w.tarea_pausa.click()
    assert w.detras and w.tarea_en_pausa and w.tarea_pausa.text()==tr("Reanudar")
    w.tarea_pausa.click()
    assert w.detras and not w.tarea_en_pausa
    w.bmenu.click()
    assert w.menu_flotante.isVisible() and not w.tarea_flotante.isVisible()
    w.cerrar_menu()
    g.entrar(carpetas(w)[0])
    hasta(lambda:g.interior.currentIndex()==1 and g.total>0)
    w.ir("Biblioteca")
    hasta(lambda:not w.detras,830)
    assert not w.anillo.isVisible() and g.interior.currentIndex()==0
    contar("REPASO_DETRAS_OK")
    contar(["galeria",g.res["rutas"],g.res["principales"],g.res["adicionales"],g.res["privadas"],g.res["conjuntos"]])
    assert g.res["adicionales"]==2
    # Las portadas de las carpetas salen de sus propias fotos.
    hasta(lambda:not g.cuadricula.pendientes and not g.cuadricula.cargando)
    QTest.qWait(300)
    filas=carpetas(w)
    assert len(filas)>3 and len({f["nombre"] for f in filas})==len(filas)
    captura(w,"biblioteca")
    contar(["carpetas",len(filas)])
    contar(["cuentas",[c["n"] for c in g.datos["carpetas"]],[h["n"] for h in g.datos["propias"]],g.datos["total"],g.datos["revisar"]])
    # Toda foto está en una carpeta y una sola vez. El repaso no deja ninguna suelta.
    d=g.datos
    assert not d["revisar"]["dudosas"] and not d["revisar"]["sin_tema"],d["revisar"]
    assert d["total"]==sum(c["n"] for c in d["carpetas"])+sum(h["n"] for h in d["propias"])+d["revisar"]["dudosas"]+d["revisar"]["sin_tema"]+d["revisar"]["fallidas"]
    grande=max(filas[1:],key=lambda f:len(f["destino"][4]))
    g.entrar(grande)
    QTest.qWait(300)
    assert g.total>0 and w.volver.isVisible()
    captura(w,"carpeta")
    w.volver.click()
    g.entrar(filas[0])
    g.tam.setValue(204)
    def visibles():
        return [r["u"] for i,r in enumerate(g.filas) if r["estado"]=="OK"
            and g.lista.visualItemRect(g.lista.item(i)).intersects(g.lista.viewport().rect())]
    # Se ve todo en su tema, también lo sensible, sin desbloquear una a una.
    hasta(lambda:len(g.pix)>=5 and all(u in g.pix for u in visibles()))
    QTest.qWait(900)
    captura(w,"todas")
    from galeria import Filtros,Valores
    filtros=Filtros(g)
    def elegir_carpeta():
        v=QApplication.activeModalWidget()
        if not isinstance(v,Valores):
            QTimer.singleShot(60,elegir_carpeta)
            return
        assert v.elegir.isEnabled() and v.filas and v.lista.count()>0
        captura(v,"carpetas-origen")
        v.elegir.click()
    QTimer.singleShot(250,elegir_carpeta)
    filtros.elegir("carpeta")
    assert filtros.carpeta_id and filtros.campos["carpeta"].text()
    filtros.aplicar()
    g.primera()
    assert g.filtros["carpeta_id"] and g.total>0
    contar("ELECCION_CARPETA_OK")
    g.quitar_filtros()
    hasta(lambda:all(u in g.pix for u in visibles()))
    w.resize(2180,950)
    QTest.qWait(1200)
    captura(w,"panoramica")
    w.resize(1440,905)
    # Personas: una cara por persona, se abre, se le pone nombre y se saca lo que no es suyo.
    assert g.res["personas"] and g.res["caras"]
    donde=w.galeria.lugar
    w.bts["Personas"].click()
    caras=g.gente.caras
    hasta(lambda:caras.count()>0 and caras.pix)
    primera=caras.item(0).data(Qt.UserRole)
    assert primera["nombre"]==tr("¿Quién es?") and w.ubicacion.text()==tr("Personas") and g.gente.vacio.isHidden()
    captura(w,"personas")
    g.entrar(primera)
    QTest.qWait(250)
    n=g.total
    assert n>1 and g.solo_persona() and g.quien.isVisible() and w.ubicacion.text()==tr("¿Quién es?")
    g.quien.setText("Ana de Ensayo")
    QTest.keyClick(g.quien,Qt.Key_Return)
    QTest.qWait(250)
    assert w.ubicacion.text()=="Ana de Ensayo" and g.total==n and not g.quien.isVisible()
    assert not g.ajena.isVisible()
    g.lista.item(0).setSelected(True)
    assert g.ajena.isVisible()
    captura(w,"persona")
    g.ajena.click()
    QTest.qWait(250)
    assert g.total==n-1
    g.volver_atras()
    QTest.qWait(250)
    assert g.total==n
    w.volver.click()
    QTest.qWait(150)
    assert "Ana de Ensayo" in [caras.item(i).data(Qt.UserRole)["nombre"] for i in range(caras.count())]
    # Botón derecho sobre una cara: los nombres ya puestos, a un clic. Con una letra bailada, también.
    otra=next((caras.item(i).data(Qt.UserRole) for i in range(caras.count()) if caras.item(i).data(Qt.UserRole).get("anonima")),None)
    if otra:
        cuantas_habia=caras.count()
        g.menu_cara(otra,w.mapToGlobal(QPoint(400,300)))
        menu=QApplication.activePopupWidget()
        nombres=[x.text() for x in menu.actions()]
        assert "Ana de Ensayo" in nombres and tr("Otra persona…") in nombres
        captura(menu,"quien-es")
        menu.close()
        g.decir_quien("Ana de Ensyao",otra["portada"])
        QTest.qWait(250)
        assert [n for _,n,_ in g.res["personas"] if n]==["Ana de Ensayo"] and caras.count()==cuantas_habia-1
        contar("QUIEN_ES_OK")
    g.ir_a(donde,False)
    QTest.qWait(250)
    normales=[i for i,e in enumerate(g.filas) if e["estado"]=="OK" and e["tipo"]!="video" and not e["privado"]]
    for i in normales[:2]:
        g.lista.item(i).setSelected(True)
    assert g.mas.isVisible() and [t for t,_ in g.acciones()]==[tr("Comparar las dos")]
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
    assert w.peticion("accion",accion="deshacer")["cambios"]==0
    contar("VISOR_OK")
    g.buscar.setText("videos" if en_ingles() else "vídeos")
    g.buscar_todo()
    assert g.total==2 and all(r["tipo"]=="video" for r in g.filas)
    contar("VIDEOS")
    z=Visor(g,0)
    z.show()
    hasta(lambda:z.im.pix is not None)
    z.peli.click()
    hasta(lambda:z.pos>.16)
    z.peli.click()
    z.accept()
    w.ir("Biblioteca")
    contar("REPRODUCCION_OK")
    d=Rendimiento(w,g.res)
    d.show()
    QTest.qWait(170)
    captura(d,"rendimiento")
    d.accept()
    comprobar_exportacion(w,base)
    w.close()
    contar("GUI_OK")

def comprobar_exportacion(w,base):
    from dialogos import Ordenar,Copias,Simulacion,Informe
    from PyQt5.QtWidgets import QCheckBox,QTreeWidget,QPlainTextEdit
    hechos=[]
    descartada=[]
    def esperar():
        if w.cerrando:
            return
        m=QApplication.activeModalWidget()
        if not m:
            QTimer.singleShot(100,esperar)
            return
        if not hechos:
            # Ordenar en el sitio exige decir que hay otra copia. Copiar fuera no mueve nada.
            assert isinstance(m,Ordenar) and not m.ok.isEnabled()
            assert m.aqui.isChecked() and m.aqui.isEnabled() and m.propio.isVisible()
            captura(m,"ordenar")
            m.otra.click()
            assert m.ok.isEnabled()
            m.fuera.click()
            assert m.ok.isEnabled() and not m.propio.isVisible()
            hechos.append("elegir")
            m.ok.click()
        elif hechos==["elegir"]:
            assert isinstance(m,Copias)
            # Con subcarpetas y sin fechas mientras no se pidan. El permiso se pide solo en el resumen.
            assert m.sub.isChecked() and not m.anio.isChecked() and len(m.findChildren(QCheckBox))==2
            # La segunda vez recuerda la carpeta elegida.
            assert m.ok.isEnabled()==bool(descartada)
            m.destino.setText(base+"/copias")
            assert m.ok.isEnabled()
            captura(m,"crear-copias")
            hechos.append("destino")
            m.ok.click()
        elif hechos==["elegir","destino"] and not descartada:
            # Sin dar permiso se puede seguir, con otro resumen que deja fuera lo sensible.
            assert isinstance(m,Simulacion) and not m.crear.isEnabled() and m.sin.isVisible()
            descartada.append(m.d["cuentas"]["privadas"])
            m.sin.click()
        elif hechos==["elegir","destino"] and len(descartada)==1:
            assert isinstance(m,Simulacion) and not m.d["privados"] and not m.d["temas_privados"]
            assert m.d["cuentas"]["sin_autorizar"]==descartada[0]>0 and m.privado.isVisible()
            assert not m.permiso.isVisible() and not m.sin.isVisible() and m.crear.isEnabled()
            captura(m,"previa-sin-sensible")
            descartada.append("vista")
            hechos.clear()
            m.reject()
            QTimer.singleShot(0,w.expo.click)
        elif hechos==["elegir","destino"]:
            assert isinstance(m,Simulacion) and m.d["cuentas"]["principales"]==26
            assert m.d["temas_privados"] and not m.d["anio"]
            assert m.d["carpetas_en"] is en_ingles()
            from conceptos import ramas_copias
            _,normal,repetida=ramas_copias(en_ingles())
            assert {p.split("/")[0] for p in m.d["arbol"]}=={normal,repetida}
            assert m.d["cuentas"]["adicionales"]==2 and m.d["cuentas"]["aux"]==2
            assert not m.permiso.isChecked() and not m.crear.isEnabled()
            captura(m,"previa-copias")
            def arbol(v):
                l=v.findChild(QTreeWidget)
                assert l and l.topLevelItemCount()>0
                captura(v,"arbol")
                hechos.append("arbol")
                v.accept()
            al_mostrar(tr("Carpetas que se crearán"),arbol)
            m.arbol.click()
            assert hechos[-1]=="arbol"
            m.permiso.click()
            assert m.crear.isEnabled() and not m.sin.isVisible()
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
    hasta(lambda:hechos[-1:]==["fin"],90)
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
    """Mover, confirmar, apartar y deshacer con los controles reales, sobre dibujos sintéticos."""
    from PyQt5.QtCore import QRect
    from PyQt5.QtWidgets import QLabel
    from galeria import MoverA
    from idioma import nombre_carpeta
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
    excluir(a)
    a.arrancar.click()
    assert w.trabajando
    contar("Analizando la galería sintética para el ejercicio de corrección")
    hasta(lambda:not w.trabajando and not w.detras,830)
    g=w.galeria
    assert w.disponible and w.memoria==ram and w.expo.isVisible()!=ram
    def todas():
        w.ir("Biblioteca")
        g.entrar(carpetas(w)[0])
    todas()
    assert g.total==26 and len(g.filas)==26
    # El conductor solo consulta las rutas de dibujos generados por este ensayo.
    local={}
    def detalle(r):
        return w.peticion("detalle",u=r["u"],revelar=True)
    for r in g.filas:
        for _,ruta in detalle(r)["rutas"]:
            assert ruta not in local
            local[ruta]=r["gid"]
    figura_a="Naturaleza/Figura A.png"
    figura_c="Naturaleza/Figura C.png"
    visita="Naturaleza/Visita.png"
    assert len(local)==28 and len(set(local.values()))==26
    assert local[figura_a]==local["Viajes/Vista adicional.png"]
    def fila(ruta):
        todas()
        return next(r for r in g.filas if r["gid"]==local[ruta])
    def aceptadas(ruta):
        return {t[0] for t in detalle(fila(ruta))["etiquetas"] if t[3]==1}
    def seleccionar(rutas):
        g.quitar_seleccion()
        assert not g.barra.isVisible()
        ids={local[x] for x in rutas}
        for i,r in enumerate(g.filas):
            if r["gid"] in ids:
                g.lista.item(i).setSelected(True)
        assert len(g.indices())==len(ids) and g.barra.isVisible()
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
                fn(d)
                hecho.append(True)
                return
            assert time.monotonic()<limite
            QTimer.singleShot(60,intentar)
        QTimer.singleShot(100,intentar)
        return hecho
    def mover(rutas,k,foto=False,cancelar=False):
        todas()
        seleccionar(rutas)
        def responder(d):
            assert isinstance(d,MoverA) and len(d.filas)>30 and d.nueva.isHidden()
            d.filtro.setText(g.nombres[k])
            assert d.visibles[0]["destino"]==k and d.nueva.isHidden()
            primera=d.carpetas.item(0)
            assert primera.data(Qt.UserRole)["nombre"]==g.nombres[k]
            QTest.qWait(70)
            for q in d.findChildren(QLabel):
                if q.wordWrap() and q.isVisible():
                    h=q.fontMetrics().boundingRect(QRect(0,0,q.width(),1600),Qt.TextWordWrap,q.text()).height()
                    assert 0<h<=q.height()
            if foto:
                captura(d,"mover")
            if cancelar:
                boton(d,"Cancelar").click()
            else:
                QTest.mouseClick(d.carpetas.viewport(),Qt.LeftButton,pos=d.carpetas.visualItemRect(primera).center())
        hecho=al_abrir(tr("Cambiar de carpeta"),responder)
        g.mover.click()
        assert hecho
    originales={x:aceptadas(x) for x in (figura_a,figura_c,visita)}
    mover([visita],13,cancelar=True)
    assert aceptadas(visita)==originales[visita]
    mover([figura_a,figura_c],232,True)
    assert aceptadas(figura_a)==aceptadas(figura_c)=={232}
    mover([visita],13)
    assert aceptadas(visita)=={13}
    # La carpeta nueva aparece en la pantalla principal con su cuenta.
    w.ir("Biblioteca")
    cuadro={f["nombre"]:f for f in carpetas(w)}
    assert nombre_carpeta("paisajes") in cuadro and nombre_carpeta("animales") in cuadro
    # «Ninguna» la saca de la carpeta abierta sin llevarla a otra.
    g.ir_a(g.sitio(k=13,estado="aceptadas"))
    assert local[visita] in {r["gid"] for r in g.filas}
    seleccionar([visita])
    assert g.mover.isVisible() and not g.confirmar.isVisible()
    hecho=al_abrir(tr("Cambiar de carpeta"),lambda d:d.usar(d.filas[-1]))
    g.mover.click()
    assert hecho
    assert local[visita] not in {r["gid"] for r in g.filas} and 13 not in aceptadas(visita)
    g.volver_atras()
    assert aceptadas(visita)=={13}
    g.volver_atras()
    assert aceptadas(visita)==originales[visita]
    assert aceptadas(figura_a)=={232}
    g.volver_atras()
    assert all(aceptadas(x)==originales[x] for x in originales)
    contar("LOTES_OK · 3 movidas, 1 cancelada, 1 rechazada, 3 deshacer, duplicado agrupado")
    # Una carpeta propia se crea al escribir su nombre.
    todas()
    seleccionar([figura_c])
    propia="Dibujos de prueba"
    def nueva(d):
        d.filtro.setText(propia)
        QTest.qWait(60)
        assert d.nueva.isVisible() and not d.visibles
        d.nueva.click()
    hecho=al_abrir(tr("Cambiar de carpeta"),nueva)
    g.mover.click()
    assert hecho
    w.ir("Biblioteca")
    suya=next(f for f in carpetas(w) if f["nombre"]==propia)
    g.entrar(suya)
    assert g.total==1 and g.filas[0]["gid"]==local[figura_c]
    captura(w,"carpeta-propia")
    g.volver_atras()
    assert aceptadas(figura_c)==originales[figura_c]
    contar("CARPETA_PROPIA_OK")
    def agrupar(aceptar):
        todas()
        g.todos.click()
        assert g.todos.isChecked()
        elegido=al_abrir(tr("Cambiar de carpeta"),lambda d:d.usar(next(f for f in d.filas if f["destino"]==232)))
        confirmado=al_abrir("Penguin Frame Sorter",lambda d:boton(d,"Aplicar a todo" if aceptar else "Volver").click())
        g.mover.click()
        assert elegido and confirmado
    def juntas():
        todas()
        assert len(g.filas)==26
        return sum({t[0] for t in r["etiquetas"] if t[3]==1}=={232} for r in g.filas)
    antes=juntas()
    assert antes<26
    agrupar(False)
    assert juntas()==antes
    agrupar(True)
    assert juntas()==26
    g.volver_atras()
    assert juntas()==antes
    contar("FILTRO_COMPLETO_OK · cancelación, 26 movidas, 1 deshacer")
    if ram:
        QTimer.singleShot(100,confirmar)
    w.close()
    assert w.cerrando
    contar("GUI_OK")

