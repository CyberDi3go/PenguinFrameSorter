"""Penguin Frame Sorter, interfaz nativa. No usa WebEngine, red, portales, shell ni miniaturas del escritorio."""
import sys
import os
from base import B,vigencia,comprobar
from estilo import *
import puntero
from base import recinto
from conceptos import CHARLA,IAS,SIN_TARJETA
from seleccion import Portada,Alcance,Selector
from explorar import EntradaIA,ResultadosIA
from galeria import Galeria,cuantas
from conversacion import Conversacion
from carpetas import Hueco,Telon
from ajustes import Hoja,Paso,acerca,atajos_ui,grupo,guia_ui,opciones_ui
from dialogos import Ordenar,Mudanza,Simulacion,Informe,Etiquetas,Rendimiento,cifra

VERSION="2.0"
ANCHA,ESCASA=224,64      # Barra lateral con nombres y solo con iconos.
APLICACION="local.pfsorter.PenguinFrameSorter"

# Los pasos del análisis, con palabras corrientes. Los nombres internos no cambian.
PASOS={"Comprobando motores locales":(1,"Preparando la IA"),"Inventario":(1,"Buscando tus fotos y vídeos"),
       "Firmas, SHA-256 y bytes":(2,"Comprobando los archivos y buscando repetidas"),
       "Auxiliares":(2,"Comprobando los archivos y buscando repetidas"),
       "Clasificando por temas":(3,"Clasificando por temas"),
       "Relacionando archivos que van juntos":(4,"Relacionando archivos que van juntos"),
       "Buscando caras":(4,"Buscando caras"),"Juntando las caras iguales":(4,"Juntando las caras iguales"),
       "Similares y personas":(4,"Buscando fotos parecidas")}

def plazo(s):
    """Minutos enteros. Un total con segundos baila y promete más de lo que se sabe."""
    if s<60:
        return tr("queda menos de 1 min")
    m=-(-s//60)
    return tr("quedan unos {0}",f"{m//60} h {m%60:02d} min" if m>=60 else f"{m} min")

def avance(a):
    """«43 %  ·  quedan unos 12 min», siempre del trabajo entero."""
    p=a["progreso"]
    return porcentaje(p["hecha"]//100)+("  ·  "+plazo(p["queda"]) if p["queda"] is not None else
        "  ·  "+tr("calculando el tiempo") if a["trabajando"] and not a["pausa"] else "")

class Anillo(QAbstractButton):
    """Un círculo que se va llenando. Hay algo en marcha y deja usar lo demás."""
    def __init__(self,funcion):
        super().__init__()
        self.parte=0.
        self.parado=False
        self.setFixedSize(30,30)
        self.setCheckable(True)
        self.clicked.connect(lambda _:funcion())
    def poner(self,parte,parado,texto):
        self.parte,self.parado=parte,parado
        self.setAccessibleName(texto)
        self.update()
    def enterEvent(self,ev):
        self.update()
    leaveEvent=enterEvent
    def paintEvent(self,_):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.underMouse() or self.isChecked() or self.hasFocus():
            p.setPen(Qt.NoPen)
            p.setBrush(tinta("control_encima" if self.isDown() or self.isChecked() else "control"))
            p.drawRoundedRect(QRectF(self.rect()),8,8)
        r=QRectF(7.5,7.5,15,15)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(tinta("control_pulsado"),3))
        p.drawEllipse(r)
        p.setPen(QPen(tinta("texto" if self.parado else "foco"),3,Qt.SolidLine,Qt.RoundCap))
        p.drawArc(r,90*16,-int(max(.02,self.parte)*360*16))
        p.end()

class Trabajo(QWidget):
    """Una frase, una barra y el tiempo que falta. Lo técnico, bajo demanda."""
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.titulo=etiqueta("","h1",True)
        self.titulo.setAlignment(Qt.AlignCenter)
        self.fase=etiqueta("","h3",True)
        self.fase.setAlignment(Qt.AlignCenter)
        self.texto=Cifras("texto",Qt.AlignHCenter)
        self.nota=etiqueta("","menor",True)
        self.nota.setAlignment(Qt.AlignCenter)
        self.progreso=QProgressBar()
        self.progreso.setTextVisible(False)
        self.pausa=boton(tr("Pausar"),self.pausar)
        self.pausado=self.aplazable=False
        self.cancelar=boton(tr("Cancelar"),self.parar)
        self.datos={k:Cifras("texto") for k in ("archivos","paso","leido","problemas","calcula")}
        self.incidencia=etiqueta("","texto",True)
        self.incidencia.setAlignment(Qt.AlignCenter)
        self.volver=boton(tr("Volver"),self.regresar,"primario")
        # Una línea por dato, con el nombre a un lado y la cifra al otro.
        piezas=[]
        for k,rotulo in (("archivos",tr("Archivos")),("paso",tr("En este paso")),("leido",tr("Leído del disco")),
                         ("problemas",tr("Con problemas")),("calcula",tr("Calcula"))):
            piezas+=([linea()] if piezas else [])+[fila(etiqueta(rotulo,"menor"),1,self.datos[k])]
        self.detalles=QWidget()
        self.detalles.setLayout(columna(panel(*piezas,margen=14,espacio=9),self.nota,espacio=12))
        self.detalles.layout().setContentsMargins(0,0,0,0)
        self.detalles.hide()
        self.dibujo=Dibujo("carpeta-azul",96)
        self.mas=boton(tr("Ver detalles"),self.alternar,"plano")
        self.setLayout(caja([1,(self.dibujo,0,Qt.AlignCenter),centrado(self.titulo,self.fase,self.progreso,self.texto,
            self.incidencia,fila(1,self.cancelar,self.pausa,self.volver,1),fila(1,self.mas,1),self.detalles,ancho=560),2],margen=24,espacio=15))
    def alternar(self):
        self.detalles.setVisible(self.detalles.isHidden())
        # El dibujo deja su sitio a la lista, para que quepa en ventanas bajas.
        self.dibujo.setVisible(self.detalles.isHidden())
        self.mas.setText(tr("Ver detalles") if self.detalles.isHidden() else tr("Ocultar detalles"))
    def aviso(self,texto=""):
        """Solo cuando algo lo pide. Lo demás está en los detalles."""
        self.incidencia.setText(texto)
        self.incidencia.setVisible(bool(texto))
    def reiniciar(self):
        self.pausado=self.aplazable=False
        self.cancelar.setText(tr("Cancelar"))
        self.pausa.show()
        self.cancelar.show()
        self.volver.hide()
        self.pausa.setText(tr("Pausar"))
        self.fase.clear()
        self.progreso.setRange(0,0)
        self.titulo.setText(tr("Preparando"))
        self.texto.setText(tr("Comprobando que todo está en orden."))
        for v in self.datos.values():
            v.setText("—")
        self.nota.setText("" if self.owner.memoria else
            tr("Todo se va guardando. Puedes cerrar la aplicación y seguir otro día."))
        self.aviso(tr("Esta sesión está solo en memoria. No cierres la aplicación hasta terminar.") if self.owner.memoria else "")
    def cargar(self,a):
        p=a["progreso"]
        self.pausado=a["pausa"]
        self.pausa.setText(tr("Reanudar") if self.pausado else tr("Pausar"))
        self.titulo.setText(tr({"analisis":"Analizando tus fotos","apertura":"Abriendo tus fotos","simulacion":"Preparando las copias",
                             "exportacion":"Creando las copias","agrupar":"Buscando a las personas","prever_orden":"Preparando las carpetas",
                             "aplicar_orden":"Moviendo tus fotos a sus carpetas","deshacer_orden":"Devolviendo tus fotos a su sitio"}.get(a["operacion"],"Procesando")))
        if a["operacion"]=="agrupar" and not self.aplazable:
            self.aplazable=True
            self.cancelar.setText(tr("Dejarlo para otro día"))
            self.nota.setText(tr("No se mueve ni se cambia nada. Si lo dejas a medias, la próxima vez sigue desde ahí."))
        paso,nombre=PASOS.get(p["fase"],(0,p["fase"])) if a["operacion"]=="analisis" else (0,p["fase"])
        self.fase.setText((tr("En pausa  ·  ") if self.pausado else "")+(tr("Paso {0} de {1}",paso,4)+"  ·  " if paso else "")+tr(nombre))
        # La barra es del trabajo entero. Mientras se buscan los archivos no se sabe cuántos hay.
        if p["hecha"] or p["total"] or not a["trabajando"]:
            self.progreso.setRange(0,10000)
            self.progreso.setValue(p["hecha"])
            self.texto.setText(avance(a))
        else:
            self.progreso.setRange(0,0)
            self.texto.setText(tr("Archivos encontrados  ·  ")+formato(p["hechos"]) if p["hechos"] else "")
        self.datos["archivos"].setText(formato(p["rutas"] or p["hechos"]))
        self.datos["paso"].setText(formato(p["hechos"])+(tr(" de ")+formato(p["total"]) if p["total"] else ""))
        self.datos["leido"].setText(bytes_humanos(p["bytes"]+p["en_copia"]))
        self.datos["problemas"].setText(formato(p["incidencias"]))
        etiqueta_motor="CPU"
        if a["motor"] and not a["motor"].get("clip"):
            etiqueta_motor=tr("Sin inteligencia artificial")
        elif a["motor"]:
            etiqueta_motor=self.owner.poner_motor(a["motor"])
        self.datos["calcula"].setText({"CPU":tr("Procesador"),"GPU":tr("Tarjeta gráfica")}.get(etiqueta_motor,etiqueta_motor))
        if a["operacion"]=="exportacion":
            self.nota.setText(tr("Cada copia se compara con su original. Si lo dejas a medias, lo ya copiado se queda."))
        if not a["trabajando"]:
            self.pausa.hide()
            self.cancelar.hide()
            self.volver.show()
    def pausar(self):
        a=self.owner.peticion("pausa",valor=not self.pausado)
        if a:
            self.cargar(a)
    def parar(self):
        texto=(tr("Lo que ya está hecho sigue disponible hasta que cierres la aplicación.") if self.owner.memoria
               else tr("Lo que ya está hecho se guarda. Puedes seguir cuando quieras."))
        if self.aplazable or confirmar(self,tr("¿Parar ahora?"),texto,tr("Parar"),tr("Seguir")):
            self.fase.setText(tr("Parando…"))
            self.owner.peticion("cancelar")
    def regresar(self):
        if self.owner.disponible:
            self.owner.ir("Biblioteca")
        else:
            self.owner.ir("Selección")

class Muestra(QAbstractButton):
    """Un círculo con los colores del tema. El elegido lleva su marca."""
    def __init__(self,cual,ayuda,funcion):
        super().__init__()
        self.cual=cual
        self.setCheckable(True)
        self.setFixedSize(46,46)
        self.setToolTip(ayuda)
        self.setAccessibleName(ayuda)
        self.clicked.connect(lambda _:funcion())
    def paintEvent(self,_):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r=QRectF(self.rect()).adjusted(4,4,-4,-4)
        p.setPen(QPen(tinta("foco") if self.isChecked() or self.hasFocus() else tinta("borde_control"),2.4 if self.isChecked() else 1.2))
        p.setBrush(QColor({OSCURO:"#36363a",CLARO:"#ffffff",NEGRO:"#000000"}[self.cual]))
        p.drawEllipse(r)
        if self.isChecked():
            punto=QRectF(r.right()-13,r.bottom()-13,16,16)
            p.setPen(Qt.NoPen)
            p.setBrush(tinta("acento_fondo"))
            p.drawEllipse(punto)
            pintar(p,"hecho",punto.adjusted(3.5,3.5,-3.5,-3.5),QColor("#ffffff"))

class Ventana(Marco,QMainWindow):
    CABECERA=57
    def __init__(self,sock,ajustes={}):
        super().__init__()
        self.setWindowTitle("Penguin Frame Sorter")
        self.info={}
        self.bus=Puente(sock)
        for tecla,paso in (("Ctrl++",1),("Ctrl+=",1),("Ctrl+-",-1),("Ctrl+0",0)):
            QShortcut(QKeySequence(tecla),self,activated=lambda paso=paso:self.ampliar(paso)).setAutoRepeat(False)
        self.origen=self.trabajo=self.destino=""
        self.disponible=self.trabajando=self.resumen_listo=self.detras=False
        self.menu_activo=False
        self.memoria=False
        self.buscar=False
        # Solo en esta sesión. Quien comparte pantalla puede tapar lo sensible.
        self.preferencias=dict(ajustes)
        self.ocultar=self.preferencias.get("ocultar",False)
        self.resumen_posible=False
        self.turno=0
        self.cerrando=False
        self.timer=QTimer(self)
        self.timer.setInterval(460)
        self.timer.timeout.connect(self.consultar)
        self.pidiendo=False
        self.enmarcar(Qt.Window)
        self.setMinimumSize(ESTRECHA,MINIMO[1])
        self.resize(1340,855)
        self.construir()
        self.bus.pedir("inicio",self.inicial)

    def construir(self):
        self.bts={}
        # Barra lateral. Solo tres sitios.
        self.lateral=QFrame()
        self.lateral.setObjectName("rail")
        self.lateral.resize(ANCHA,1)
        self.hueco=Hueco(self.lateral)
        self.hueco.setFixedWidth(ANCHA)
        self.nav=QButtonGroup(self.lateral)
        self.nav.setExclusive(True)
        self.cuentas={}
        def seccion(clave,rotulo,dibujo):
            b=simbolo(boton("  "+rotulo,lambda:self.ir(clave),"nav"),dibujo)
            b.setCheckable(True)
            n=self.cuentas[clave]=etiqueta("","menor")
            n.setAttribute(Qt.WA_TransparentForMouseEvents)
            b.setLayout(fila(1,n))
            b.layout().setContentsMargins(0,0,10,0)
            b.setMinimumHeight(38)
            b.setAccessibleName(rotulo)
            self.nav.addButton(b)
            self.bts[clave]=b
            return b
        self.marca=QLabel()
        # Quién calcula. Al pulsarlo se abre el sitio donde se cambia.
        self.calculo=simbolo(boton("  CPU",self.opciones,"nav"),"chip")
        self.calculo.setMinimumHeight(38)
        self.calculo.setAccessibleName(tr("Quién hace los cálculos. Pulsa para cambiarlo."))
        self.plegada=False
        self.nombre=etiqueta("Penguin\nFrame Sorter","h3")
        self.lateral.setLayout(caja([fila(self.marca,self.nombre,1,espacio=10),
            seccion("Biblioteca",tr("Carpetas"),"carpeta"),seccion("Personas",tr("Personas"),"personas"),seccion("Repetidas",tr("Repetidas"),"copias"),
            1,self.calculo],margen=10,espacio=4))
        self.lateral.layout().setContentsMargins(9,13,9,13)
        self.lateral.layout().insertSpacing(1,10)
        # Cabecera
        self.blateral=simbolo(boton("",self.alternar_barra,"plano","barra"),"lateral",tr("Encoger o desplegar la barra lateral (F9)"))
        QShortcut(QKeySequence("F9"),self,activated=lambda:self.blateral.isVisible() and self.alternar_barra()).setAutoRepeat(False)
        self.volver=simbolo(boton("",self.atras,"plano","atras"),"atras",tr("Atrás"))
        self.ubicacion=etiqueta("Penguin Frame Sorter","barra")
        self.detalle=etiqueta("","menor")
        for w in (self.ubicacion,self.detalle):
            w.setMinimumWidth(60)
            w.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        self.expo=boton(tr("Ordenar"),self.exportar,"primario","exportar")
        self.bcharla=simbolo(boton(" "+tr("Asistente"),lambda:self.charla.alternar(),"","charla"),"charla",tr("Mostrar u ocultar el asistente (Ctrl+K)"))
        self.bcharla.setCheckable(True)
        QShortcut(QKeySequence("Ctrl+K"),self,activated=lambda:self.bcharla.isVisible() and self.charla.alternar()).setAutoRepeat(False)
        self.bmenu=simbolo(boton("",self.menu,"plano","menu"),"menu")
        self.bmenu.setAccessibleName(tr("Menú principal (F10)"))
        self.bmenu.setCheckable(True)
        QShortcut(QKeySequence("F10"),self,activated=self.bmenu.click).setAutoRepeat(False)
        QShortcut(QKeySequence("Alt+Left"),self,activated=self.volver.click).setAutoRepeat(False)
        QShortcut(QKeySequence("Ctrl+F"),self,activated=lambda:self.galeria.buscar.setFocus()).setAutoRepeat(False)
        self.stack=QStackedWidget()
        self.anillo=Anillo(self.ver_tarea)
        self.anillo.hide()
        self.tarea_flotante=self.crear_tarea()
        self.menu_flotante=self.crear_menu()
        # El panel abierto y el botón que lo abrió. Solo hay uno cada vez.
        self.panel_abierto=self.boton_abierto=None
        self.portada=Portada(self)
        self.alcance=Alcance(self)
        self.galeria=Galeria(self)
        self.charla=Conversacion(self)
        self.proceso=Trabajo(self)
        self.entrada=EntradaIA(self)
        self.visual=ResultadosIA(self)
        self.galeria.buscar.setMinimumWidth(150)
        self.galeria.buscar.setMaximumWidth(280)
        titulos=QWidget()
        titulos.setLayout(caja([1,self.ubicacion,self.detalle,1],espacio=1))
        banda=QFrame()
        banda.setObjectName("banda")
        banda.setFixedHeight(56)
        banda.setLayout(fila(self.blateral,self.volver,(titulos,3),(self.galeria.buscar,2),self.bcharla,self.expo,self.anillo,self.bmenu,
            BotonVentana("minimizar",tr("Minimizar"),self.showMinimized),BotonVentana("maximizar",tr("Maximizar"),self.maximizar),
            BotonVentana("cerrar",tr("Cerrar"),self.close),espacio=8))
        banda.layout().setContentsMargins(16,0,12,0)
        for w in (self.portada,self.alcance,self.galeria,self.proceso,self.entrada,self.visual):
            v=QWidget()
            v.setLayout(caja([w]))
            # Las fotos llegan hasta el borde, con la barra de desplazamiento pegada a él.
            v.layout().setContentsMargins(*((24,4,0,0) if w is self.galeria else (24,4,24,16)))
            if w not in (self.galeria,self.visual):
                hoja_larga=QScrollArea()
                hoja_larga.setWidgetResizable(True)
                hoja_larga.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
                hoja_larga.setWidget(v)
                v=hoja_larga
                if getattr(w,"pie",None):
                    # El botón de empezar siempre a la vista, aunque la página sea larga.
                    v=QWidget()
                    v.setLayout(columna((hoja_larga,1),w.pie,espacio=0))
                    v.layout().setContentsMargins(0,0,0,0)
            self.stack.addWidget(v)
        derecha=QWidget()
        derecha.setLayout(columna(banda,fila((self.stack,1),self.charla,espacio=0),espacio=0))
        w=QWidget()
        w.setObjectName("fondo")
        w.setLayout(fila(self.hueco,(derecha,1),espacio=0))
        w.layout().setContentsMargins(1,1,1,1)
        self.derecha=derecha
        self.lateral.setParent(w)
        self.telon=Telon(w,self.lateral)
        self.setCentralWidget(w)
        for flotante in (self.menu_flotante,self.tarea_flotante):
            flotante.setParent(w)
            flotante.hide()
        self.aviso_flotante=Tostada(w)
        self.reajuste=QTimer(self)
        self.reajuste.setSingleShot(True)
        self.reajuste.setInterval(600)
        self.reajuste.timeout.connect(self.reajustar)
        self.sitio=entorno(self.screen())
        # Un monitor que se apaga desaparece para el escritorio. Al volver, cada
        # ventana recupera el tamaño y el sitio que tenía.
        self.lugares={}
        self.ahora=None
        self.volviendo=0
        self.con_pantalla=not sin_pantalla(self.screen())
        self.vigia=QTimer(self)
        self.vigia.timeout.connect(self.vigilar_pantalla)
        self.vigia.start(1000)
        self.medida=None
        self.rotular_tamano()
        self.pagina_actual(0)

    # Menú ----------------------------------------------------------------
    def crear_menu(self):
        """Un panel propio dentro de la ventana, no una ventana nueva."""
        def entrada(rotulo,funcion,nombre=""):
            return boton(rotulo,lambda:(self.cerrar_menu(),funcion()),"fila",nombre)
        self.menor=simbolo(boton("",lambda:self.ampliar(-1),"plano"),"menos",tr("Reducir el tamaño de la interfaz")+"  ·  Ctrl+−")
        self.mayor=simbolo(boton("",lambda:self.ampliar(1),"plano"),"mas",tr("Ampliar la interfaz")+"  ·  Ctrl++")
        self.tam=etiqueta("","h3")
        self.tam.setAlignment(Qt.AlignCenter)
        self.tam.setMinimumWidth(52)
        self.temas={t:Muestra(t,ayuda,lambda t=t:self.cambiar_tema(t)) for t,ayuda in
                    ((OSCURO,tr("Tema oscuro")),(CLARO,tr("Tema claro")),(NEGRO,tr("Tema negro para pantallas OLED")))}
        self.idioma=entrada("Español" if en_ingles() else "English",self.cambiar_idioma)
        self.bts["Selección"]=entrada(tr("Cambiar de carpeta…"),lambda:self.ir("Selección"))
        self.nuevas=entrada(tr("Buscar fotos nuevas"),self.buscar_nuevas,"nuevas")
        self.bts["Buscar con IA"]=entrada(tr("Buscar sin guardar nada…"),lambda:self.ir("Buscar con IA"))
        self.ajustes=entrada(tr("Gestionar carpetas…"),self.etiquetas)
        self.reportes=entrada(tr("Informes…"),self.informes,"informes")
        self.configurar=entrada(tr("Preferencias"),self.opciones)
        self.teclas=entrada(tr("Atajos de teclado"),lambda:atajos_ui(self))
        self.ayuda=entrada(tr("Guía rápida"),self.guia)
        self.acerca=entrada(tr("Acerca de Penguin Frame Sorter"),self.creditos)
        for tecla,b in (("Ctrl+I",self.reportes),("Ctrl+,",self.configurar),("Ctrl+?",self.teclas),("F1",self.ayuda)):
            QShortcut(QKeySequence(tecla),self,activated=lambda b=b:self.con_tecla(b)).setAutoRepeat(False)
        self.rotular_tema()
        tamanos_menu=fila(etiqueta(tr("Tamaño"),""),1,self.menor,self.tam,self.mayor,espacio=2)
        tamanos_menu.setContentsMargins(12,0,4,0)
        m=panel(fila(1,*self.temas.values(),1,espacio=18),linea(),tamanos_menu,self.idioma,linea(),self.nuevas,self.bts["Selección"],self.bts["Buscar con IA"],self.ajustes,
                self.reportes,linea(),self.configurar,self.teclas,self.ayuda,self.acerca,estilo="menu",margen=8,espacio=2)
        m.setFixedWidth(280)
        return self.sombrear(m)
    def con_tecla(self,b):
        """Lo mismo que pulsar en el menú, si ahora se puede."""
        if b.isEnabled() and not b.isHidden() and not self.cerrando:
            b.click()
    def sombrear(self,m):
        sombra=QGraphicsDropShadowEffect(m)
        sombra.setBlurRadius(28)
        sombra.setOffset(0,5)
        sombra.setColor(QColor(0,0,0,110))
        m.setGraphicsEffect(sombra)
        return m
    def menu(self):
        self.abrir_panel(self.menu_flotante,self.bmenu)
    def ver_tarea(self):
        self.abrir_panel(self.tarea_flotante,self.anillo)
    def abrir_panel(self,m,b):
        if m.isVisible():
            self.cerrar_menu()
            return
        self.cerrar_menu()
        m.adjustSize()
        m.move(self.centralWidget().width()-m.width()-12,54)
        m.show()
        m.raise_()
        b.setChecked(True)
        self.panel_abierto,self.boton_abierto=m,b
        QApplication.instance().installEventFilter(self)
        next(x for x in m.findChildren(QPushButton) if x.isVisible() and x.isEnabled()).setFocus()
    def cerrar_menu(self):
        if self.panel_abierto is None:
            return
        QApplication.instance().removeEventFilter(self)
        self.panel_abierto.hide()
        self.boton_abierto.setChecked(False)
        self.panel_abierto=self.boton_abierto=None
    def eventFilter(self,obj,ev):
        # Solo mientras hay un panel abierto. Esc o un clic fuera lo cierran.
        m,b=self.panel_abierto,self.boton_abierto
        if m is None:
            return super().eventFilter(obj,ev)
        if ev.type()==QEvent.KeyPress and ev.key()==Qt.Key_Escape:
            self.cerrar_menu()
            b.setFocus()
            return True
        if ev.type()==QEvent.MouseButtonPress and isinstance(obj,QWidget) and obj is not b and \
                obj is not m and not m.isAncestorOf(obj):
            self.cerrar_menu()
        return super().eventFilter(obj,ev)

    # Repaso con la segunda IA, mientras se usa lo demás -------------------
    def crear_tarea(self):
        self.tarea_barra=QProgressBar()
        self.tarea_barra.setTextVisible(False)
        self.tarea_barra.setRange(0,10000)
        self.tarea_texto=etiqueta("","texto")
        self.tarea_quien=etiqueta("","menor",True)
        self.tarea_pausa=boton(tr("Pausar"),self.pausar_tarea)
        self.tarea_parar=boton(tr("Parar"),self.parar_tarea)
        m=panel(etiqueta(tr("Repasando las fotos"),"h3"),self.tarea_barra,self.tarea_texto,self.tarea_quien,
                fila((self.tarea_pausa,1),(self.tarea_parar,1),espacio=8),estilo="menu",margen=16,espacio=10)
        m.setFixedWidth(300)
        return self.sombrear(m)
    def seguir_detras(self,a):
        """El análisis ya está guardado y se puede usar todo. El repaso sigue aparte."""
        nueva,acababa=not self.detras,self.trabajando
        self.detras=True
        self.trabajando=False
        texto=avance(a)
        nombre=self.poner_motor(a["motor"]) if a["motor"] else "CPU"
        self.anillo.poner(a["progreso"]["hecha"]/10000,a["pausa"],tr("Repasando las fotos")+"  ·  "+texto)
        self.tarea_barra.setValue(a["progreso"]["hecha"])
        self.tarea_texto.setText(tr("En pausa  ·  ")+texto if a["pausa"] else texto)
        self.tarea_quien.setText(tr("Lo hace tu tarjeta gráfica.") if nombre=="GPU" else tr("Lo hace el procesador."))
        self.tarea_pausa.setText(tr("Reanudar") if a["pausa"] else tr("Pausar"))
        self.tarea_en_pausa=a["pausa"]
        self.anillo.show()
        self.timer.start()
        if nueva:
            self.disponible=True
            self.alcance.modo.model().item(2).setEnabled(True)
            self.navegacion()
            if acababa:
                QApplication.alert(self)
                self.resultados("Biblioteca")
                self.burbuja(tr("Tus carpetas están listas. Sigo repasando por detrás."))
    def quitar_tarea(self):
        self.detras=False
        if self.panel_abierto is self.tarea_flotante:
            self.cerrar_menu()
        self.anillo.hide()
    def repasar(self):
        """Empieza de nuevo con lo que se acaba de elegir en los ajustes."""
        self.enviar_estado("repasar",**self.calcular_con())
    def pausar_tarea(self):
        a=self.peticion("pausa",valor=not self.tarea_en_pausa)
        if a:
            self.recibir(a)
    def parar_tarea(self):
        a=self.peticion("cancelar")
        if a:
            self.recibir(a)
    def acabar_tarea(self,a):
        """Las cuentas cambian sin mover a la persona de sitio ni quitarle lo elegido."""
        self.timer.stop()
        self.quitar_tarea()
        p=a["progreso"]
        if p["error_fase"]:
            self.fallo(p["error_fase"])
            return
        if self.stack.currentIndex()==2 and QApplication.activeModalWidget() is None and not self.charla.cuantas_elegidas():
            self.resultados()
        else:
            self.contar()
        self.burbuja(tr("Repaso parado. Seguirá al volver a abrir la carpeta.") if p["fase"]=="Cancelado" else tr("Repaso terminado."))
    def maximizar(self):
        self.showNormal() if self.isMaximized() else self.showMaximized()
    def mouseDoubleClickEvent(self,ev):
        if ev.button()==Qt.LeftButton and self.mapFromGlobal(ev.globalPos()).y()<self.CABECERA:
            self.maximizar()
    def changeEvent(self,ev):
        super().changeEvent(ev)
        if ev.type()==QEvent.WindowStateChange and self.centralWidget():
            for w in (self.centralWidget(),self.lateral,self.charla):
                w.setProperty("lleno",self.lleno())
                w.style().unpolish(w)
                w.style().polish(w)
    def plegar(self):
        """La barra lateral con nombres o solo con iconos. En una ventana estrecha, siempre encogida."""
        sitio=self.width()-ANCHA-self.charla.width()*(not self.charla.isHidden())
        estrecha=sitio<MINIMO[0]-ANCHA
        self.blateral.setVisible(not estrecha and not self.lateral.isHidden())
        self.poner_barra(estrecha or self.preferencias.get("barra",True) is False)
    def alternar_barra(self):
        self.telon.acabar()
        self.recordar(barra=self.plegada)
        self.poner_barra(not self.plegada,True)
    def poner_barra(self,plegada,animar=False):
        if self.plegada==plegada:
            return
        self.telon.acabar()
        ancho=ESCASA if plegada else ANCHA
        antes=Telon.retrato(self.derecha) if animar else None
        self.plegada=plegada
        def rotular():
            for w in (self.nombre,*self.cuentas.values()):
                w.setVisible(not plegada)
            self.rotular_calculo()
            for clave in self.cuentas:
                b=self.bts[clave]
                b.setText("" if plegada else "  "+b.accessibleName())
                b.setToolTip(b.accessibleName() if plegada else "")
            self.lateral.resize(ancho,self.lateral.height())
        self.hueco.setFixedWidth(ancho)
        if not animar:
            rotular()
            return
        # El contenido se coloca una vez, ya en su sitio final. Solo se mueve su imagen.
        desde=self.lateral.width()
        self.centralWidget().layout().activate()
        self.galeria.redimensionar()
        despues=Telon.retrato(self.derecha)
        for n in self.cuentas.values():
            n.hide()
        if not plegada:
            # Los nombres ya están puestos y la barra los va descubriendo.
            rotular()
            self.lateral.resize(desde,self.lateral.height())
        self.telon.mover(antes,despues,desde,ancho,rotular)
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        if hasattr(self,"telon"):
            self.telon.acabar()
        self.plegar()
        if hasattr(self,"panel_abierto"):
            self.cerrar_menu()
    def burbuja(self,texto,accion=None):
        """Aviso breve que desaparece solo. Con una acción, (rótulo, función), lleva su botón."""
        q=self.aviso_flotante
        q.decir(texto,accion)
        q.move((self.centralWidget().width()+self.lateral.width()*self.lateral.isVisible()-q.width())//2,
               self.centralWidget().height()-q.height()-28)

    # Cabecera ------------------------------------------------------------
    def encabezar(self,titulo,detalle="",atras=False):
        self.ubicacion.setText(titulo)
        self.detalle.setText(detalle)
        self.detalle.setVisible(bool(detalle))
        self.volver.setVisible(atras)
    def pagina_actual(self,i):
        """Cambiar de página con su título. La galería pone el suyo."""
        if i!=self.stack.currentIndex():
            self.aviso_flotante.hide()
        self.stack.setCurrentIndex(i)
        carpeta=mostrar(self.origen.rsplit("/",1)[-1])
        if i!=2:
            self.encabezar(*{0:("Penguin Frame Sorter","",False),
                1:(tr("Qué carpetas incluir"),carpeta,True),
                3:(tr("Trabajando"),carpeta,False),
                4:(tr("Buscar sin guardar nada"),"",True),
                5:(tr("Resultados"),carpeta,False)}[i])
        self.navegacion()
    def atras(self):
        i=self.stack.currentIndex()
        if i==2:
            self.galeria.atras()
        elif i==1:
            self.ir("Biblioteca") if self.disponible else self.nuevo()
        elif i==4:
            self.pagina_actual(0)
    def marcar_seccion(self,clave):
        self.nav.setExclusive(False)
        for k in ("Biblioteca","Personas","Repetidas"):
            self.bts[k].setChecked(k==clave)
        self.nav.setExclusive(True)

    def event(self,ev):
        # Otra pantalla u otra escala del escritorio con la ventana abierta.
        if ev.type() in (QEvent.Move,QEvent.Resize,QEvent.WindowActivate,QEvent.UpdateRequest) and hasattr(self,"medida"):
            if ev.type()==QEvent.Move and self.reajuste.isActive():
                self.reajuste.start()
            self.rotular_tamano()
        return super().event(ev)

    def vigilar_pantalla(self):
        """Recordar los sitios solo cuando llevan un segundo quietos en una pantalla de verdad."""
        self.rotular_tamano()
        if self.volviendo or self.reajuste.isActive():
            self.volviendo=max(0,self.volviendo-1)
            self.ahora=None
            return
        antes,self.ahora=self.ahora,lugares_abiertos()
        if self.ahora and self.ahora==antes:
            self.lugares.pop(self.sitio,None)
            self.lugares[self.sitio]=antes
            if len(self.lugares)>8:
                self.lugares.pop(next(iter(self.lugares)))

    def rotular_tamano(self):
        p=self.screen()
        if self.con_pantalla and sin_pantalla(p):
            # Sin monitor no hay medidas que valgan. No se toca nada hasta que vuelva.
            self.reajuste.stop()
            self.sitio=None
            self.volviendo=15
            return
        sitio=entorno(p)
        if sitio!=self.sitio:
            # Otra pantalla u otra escala. Esperar a que la ventana se quede quieta.
            if self.sitio and self.sitio[1]!=sitio[1]:
                self.volviendo=15
            self.sitio=sitio
            self.reajuste.start(2500 if self.volviendo and sitio not in self.lugares else 600)
        k,todos=aumento(p),aumentos(p)
        if (tamano(p),k,todos)==self.medida:
            return
        self.medida=(tamano(p),k,todos)
        self.marca.setPixmap(icono_pfsorter(32,p.devicePixelRatio()))
        self.tam.setText(porcentaje(k))
        self.menor.setEnabled(k>todos[0])
        self.mayor.setEnabled(k<todos[-1])

    def reajustar(self):
        """Adaptar el tamaño a la pantalla en la que ha quedado la ventana."""
        if self.cerrando:
            return
        if not self.isVisible() or self.isMinimized():
            self.sitio=None
            return
        if abs(objetivo(self.screen())-tamano(self.screen()))>4:
            if QApplication.activeModalWidget() or QApplication.activePopupWidget():
                self.reajuste.start()
                return
            cambiar_tamano(self,objetivo(self.screen()),True)
        if self.volviendo and self.sitio in self.lugares:
            recolocar(self.lugares[self.sitio])
            self.volviendo=0
        self.rotular_tamano()

    def ampliar(self,paso):
        """Hacer la interfaz más grande o más pequeña. Con 0 vuelve al 100 %."""
        p=self.screen()
        k,todos=aumento(p),aumentos(p)
        nuevo=100 if not paso else next((z for z in (todos if paso>0 else reversed(todos))
                                         if (z-k)*paso>0),k)
        if self.cerrando or QApplication.activeModalWidget():
            return
        elegir_aumento(nuevo)
        if objetivo(p)!=tamano(p):
            cambiar_tamano(self,objetivo(p))
        self.rotular_tamano()
        self.recordar(aumento=nuevo)

    def recordar(self,**cambios):
        """Save interface choices in the progress folder. Never paths or searches."""
        self.preferencias.update(cambios)
        if not self.info.get("progreso") or self.cerrando:
            return
        try:
            self.bus.ahora("ajustes",valores=self.preferencias)
        except Fallo:
            # La elección sigue activa en esta sesión. No interrumpe nada.
            pass

    def rotular_tema(self):
        for t,b in self.temas.items():
            b.setChecked(t==tema())

    def cambiar_tema(self,nuevo):
        aplicar_tema(nuevo)
        self.recordar(tema=nuevo)
        self.rotular_tema()
        for w in (self.galeria.lista,self.galeria.cuadricula):
            w.viewport().update()

    def cambiar_idioma(self):
        # Rebuild only the idle, pre-collection screen. The supervisor, IPC
        # connection, privacy checks and model selection stay in place.
        if self.origen or self.trabajando or self.cerrando:
            return
        if self.portada.clave.displayText():
            mensaje(self,"English · Español",tr("Borra la contraseña antes de cambiar de idioma."))
            return
        anterior=self.portada
        entrada=self.entrada
        buscando=self.stack.currentIndex()==4
        vieja=self.takeCentralWidget()
        vieja.hide()
        elegir_idioma("es" if en_ingles() else "en")
        self.recordar(idioma="en" if en_ingles() else "es")
        self.construir()
        if self.info:
            self.inicial(self.info)
        for campo in ("origen","trabajo"):
            getattr(self.portada,campo).setText(getattr(anterior,campo).text())
        for opcion in ("asegurar","ram","solo"):
            getattr(self.portada,opcion).setChecked(getattr(anterior,opcion).isChecked())
        self.portada.validar()
        if buscando:
            self.entrada.origen.setText(entrada.origen.text())
            self.entrada.frase.setText(entrada.frase.text())
            self.entrada.solo.setChecked(entrada.solo.isChecked())
            self.entrada.fijar(entrada.heredar)
            self.ir("Buscar con IA")
        vieja.deleteLater()
        self.idioma.setFocus()

    def inicial(self,a):
        if a.get("error"):
            self.fallo(a["error"])
            return
        self.info=a
        if a.get("carpetas_fp"):
            origen,catalogo,self.destino=a["carpetas_fp"]
            self.portada.origen.setText(origen)
            self.portada.trabajo.setText(catalogo)
        self.portada.cargar(a)
        self.entrada.cargar(a)
        self.poner_motor({})
        self.configurar.setEnabled(True)

    def fallo(self,c):
        if c in REVOCAR_VISTA:
            if self.buscar:
                self.visual.vaciar()
                self.timer.stop()
                self.turno+=1
                self.pidiendo=self.trabajando=False
                self.pagina_actual(1)
            elif self.disponible and self.stack.currentIndex()==2:
                self.pagina_actual(1)
            self.invalidar()
        dialogo_error(self,c)

    def peticion(self,op,**kw):
        try:
            return self.bus.ahora(op,**kw)
        except Fallo as e:
            self.fallo(e.codigo)
            return None

    def navegacion(self):
        for k,b in self.bts.items():
            b.setEnabled(not self.trabajando and (k=="Buscar con IA" or not self.buscar and
                         (k=="Selección" or self.disponible)))
        i=self.stack.currentIndex()
        dentro=self.disponible and not self.trabajando and not self.buscar
        for w in (self.lateral,self.hueco):
            w.setVisible(dentro and i in (1,2))
        self.plegar()
        self.galeria.buscar.setVisible(dentro and i==2)
        self.resumen_posible=(self.disponible or self.resumen_listo) and not self.trabajando
        self.reportes.setVisible(self.resumen_posible)
        self.expo.setVisible(dentro and i==2 and not self.memoria)
        self.bcharla.setVisible(dentro and i==2 and self.hay_segunda())
        if not (dentro and i==2) and self.charla.isVisible():
            self.charla.cerrar()
        elif not self.bcharla.isHidden() and self.preferencias.get("asistente") and self.charla.isHidden():
            self.charla.mostrar(foco=False)
        self.ajustes.setVisible(dentro)
        self.nuevas.setVisible(dentro and not self.detras)
        self.bts["Selección"].setVisible(bool(self.origen) and not self.buscar)
        self.bts["Buscar con IA"].setVisible(not self.buscar)
        self.configurar.setEnabled(bool(self.info) and not self.trabajando)
        self.idioma.setEnabled(not self.origen and not self.trabajando)
        self.idioma.setToolTip("" if not self.origen else tr("Para cambiar el idioma, vuelve antes a la pantalla de inicio."))
    def elegir(self,campo,titulo,indice=0,sobre=None):
        if self.info.get("elegible"):
            # The desktop shows its own window. Only the folder chosen there
            # becomes available, and the source stays read-only for every role.
            self.eligiendo=True
            try:
                r=self.peticion("elegir",i=indice,ingles=en_ingles(),ventana=int((sobre or self).winId()))
            finally:
                self.eligiendo=False
            if r is None or r.get("cancelado"):
                return
            a=r if indice else self.peticion("inicio")
            if a is not None:
                self.info.update(a)
                self.carpetas_nuevas(indice)
            return
        if self.info.get("carpetas_fp"):
            mensaje(self,tr("Carpetas de Flatpak"),tr("Tu escritorio no ofrece la ventana para elegir carpetas. Instala xdg-desktop-portal y vuelve a abrir la aplicación, o autoriza las carpetas a mano.\n\n1. Cierra la aplicación. En los permisos de Flatpak de tu escritorio, concede solo la ruta completa de la copia de trabajo en lectura. Por ejemplo, ~/Fotos:ro. Nunca concedas toda tu carpeta personal.\n\n2. Para guardar el catálogo, añade una carpeta independiente llamada Catalogos con escritura. Solo para exportar, añade otra llamada Copias. Usa carpetas privadas y vacías fuera del origen.\n\n3. Vuelve a abrir la aplicación y comprueba las rutas. Retira los permisos en el escritorio al terminar. Para usarlos una sola vez, consulta FLATPAK.md."))
            return
        d=Selector(self,titulo,campo.text() or self.info.get("inicio","/"))
        if d.exec_():
            campo.setText(d.actual)
    def carpetas_nuevas(self,indice):
        origen,catalogo,self.destino=self.info["carpetas_fp"]
        if indice:
            return
        self.portada.origen.setText(origen)
        self.portada.trabajo.setText("" if self.portada.ram.isChecked() else catalogo)
        self.entrada.origen.setText(origen)
        self.portada.situacion()
        self.portada.validar()
        self.entrada.validar()

    def nuevo(self,para_buscar=False):
        buscaba=self.buscar
        if buscaba and self.trabajando and not confirmar(self,tr("¿Dejar esta búsqueda?"),
                tr("Se para y se pierden los resultados, porque no se guardan."),tr("Dejarla")):
            return False
        if not buscaba and not para_buscar and self.memoria and not confirmar(self,tr("¿Cambiar de carpeta?"),
                tr("Elegiste no guardar nada en el disco. Se pierden las carpetas, los nombres y los cambios de esta sesión."),tr("Cambiar"),peligro=True):
            return False
        self.turno+=1
        self.pidiendo=False
        self.timer.stop()
        if self.peticion("nuevo") is None:
            return False
        self.trabajando=False
        self.visual.vaciar()
        self.entrada.vaciar()
        self.alcance.frase.setText("")
        self.buscar=False
        self.memoria=False
        self.origen=self.trabajo=""
        self.invalidar()
        self.portada.solo.setChecked(False)
        self.portada.origen.clear()
        self.portada.trabajo.clear()
        self.portada.clave.clear()
        if self.info.get("carpetas_fp"):
            origen,catalogo,self.destino=self.info["carpetas_fp"]
            self.portada.origen.setText(origen)
            if not self.portada.ram.isChecked():
                self.portada.trabajo.setText(catalogo)
        self.alcance.arbol.clear()
        self.alcance.filtro.clear()
        self.alcance.excluidas.clear()
        self.alcance.raices.clear()
        self.alcance.pendientes.clear()
        self.alcance.ambito=""
        self.alcance.base=""
        self.alcance.etiqueta.clear()
        self.pagina_actual(0)
        if buscaba:
            self.ir("Buscar con IA")
        return True
    def invalidar(self):
        self.resumen_listo=False
        if self.detras:
            self.timer.stop()
            self.quitar_tarea()
        self.galeria.descartar_perfil()
        self.disponible=False
        self.navegacion()
    def abierto(self,r,buscar=False):
        self.buscar=buscar
        self.menu_activo=True
        self.memoria=r["memoria"]
        self.origen=(self.entrada if buscar else self.portada).origen.text().rstrip("/")
        self.trabajo="" if buscar else self.portada.trabajo.text().rstrip("/")
        self.alcance.cargar(r)
        self.pagina_actual(1)
        # Lo que ya está analizado se abre sin más pasos.
        if r.get("listo") is True and not buscar and not self.alcance.pendientes and not self.alcance.cambio:
            self.alcance.seguir("guardado")
    def ir(self,vista):
        if self.trabajando:
            return
        if vista=="Buscar con IA":
            if self.buscar:
                return
            if self.origen:
                if self.alcance.pendientes:
                    self.fallo("REVISAR_RAICES")
                    return
                origen,ramas=self.origen,sorted(self.alcance.raices)
                sello=self.alcance.ambito
                cambio=self.alcance.cambio
                if not confirmar(self,tr("¿Buscar sin guardar nada?"),
                    tr("Se cierra lo que tienes abierto y se busca en la misma carpeta, sin tocar lo que dejaste fuera.")+
                    (" "+tr("Se pierden las carpetas, los nombres y los cambios de esta sesión.") if self.memoria else ""),
                    tr("Continuar")) or not self.nuevo(True):
                    return
                self.entrada.origen.setText(origen)
                self.entrada.fijar((origen,ramas,sello,cambio))
            if not self.entrada.origen.text():
                self.entrada.origen.setText(self.portada.origen.text())
            self.portada.clave.setText("")
            self.pagina_actual(4)
            self.entrada.validar()
            self.entrada.frase.setFocus()
            return
        if vista=="Selección":
            self.entrada.vaciar()
            self.galeria.vaciar()
            self.pagina_actual(1 if self.origen else 0)
        elif self.disponible:
            g=self.galeria
            self.pagina_actual(2)
            if vista in ("Biblioteca","Personas"):
                self.marcar_seccion(vista)
                g.ir_a(("inicio",) if vista=="Biblioteca" else ("personas",),False)
            elif vista=="Repetidas":
                self.marcar_seccion(vista)
                g.ir_a(g.sitio(vista),False)
            else:
                self.marcar_seccion("Biblioteca")
                g.camino=[("inicio",)]
                g.colocar(g.sitio(vista))

    def ejecutar(self,op,**kw):
        self.resumen_listo=False
        self.aviso_flotante.hide()
        self.quitar_tarea()
        self.trabajando=True
        self.turno+=1
        self.timer.stop()
        self.proceso.reiniciar()
        if op=="iniciar":
            self.galeria.descartar_perfil()
            self.disponible=False
        else:
            self.galeria.vaciar()
        if self.buscar:
            self.visual.preparar(kw["frase"])
            self.alcance.frase.setText("")
            self.pagina_actual(5)
        else:
            self.pagina_actual(3)
        self.enviar_estado(op,**kw)

    def editar_busqueda(self):
        self.resumen_listo=False
        self.timer.stop()
        self.turno+=1
        self.pidiendo=False
        texto=self.visual.frase.text()
        self.visual.vaciar()
        self.fin()
        self.pagina_actual(1)
        self.alcance.frase.setText(texto)
        self.alcance.aplicar(self.alcance.raices)

    def enviar_estado(self,op,**kw):
        turno=self.turno
        self.bus.pedir(op,lambda a:self.recibir(a) if turno==self.turno else None,**kw)

    def consultar(self):
        if self.pidiendo or not (self.trabajando or self.detras):
            return
        self.pidiendo=True
        self.enviar_estado("estado")

    def recibir(self,a):
        self.pidiendo=False
        if self.cerrando:
            return
        self.resumen_listo=bool(a.get("progreso") and not a.get("trabajando",True))
        if self.buscar:
            error=a.get("error") or a.get("progreso",{}).get("error_fase")
            if error or not a.get("busqueda"):
                self.fin()
                self.visual.vaciar()
                self.pagina_actual(1)
                if error:
                    self.fallo(error)
                return
            self.visual.cargar(a)
            return
        if a.get("error"):
            if self.detras:
                self.timer.stop()
                self.quitar_tarea()
                self.fallo(a["error"])
                return
            self.fin()
            self.fallo(a["error"])
            self.proceso.regresar()
            return
        if a["trabajando"] and a["operacion"]=="repaso":
            self.seguir_detras(a)
            return
        if self.detras:
            self.acabar_tarea(a)
            return
        self.proceso.cargar(a)
        if a["trabajando"]:
            self.timer.start()
            return
        self.fin()
        # Si la persona está en otra ventana, el escritorio le avisa de que ha terminado.
        QApplication.alert(self)
        p=a["progreso"]
        if p["error_fase"]:
            self.proceso.aviso(tr(ERRORES.get(p["error_fase"],"Operación incompleta.")))
            self.fallo(p["error_fase"])
            return
        if p["fase"]=="Cancelado" and a["operacion"]!="agrupar":
            self.proceso.aviso(tr("Lo que ya estaba hecho se ha guardado. Puedes seguir cuando quieras."))
            return
        self.disponible=a["listo"]
        self.alcance.modo.model().item(2).setEnabled(True)
        self.navegacion()
        if self.disponible:
            self.resultados("Biblioteca")
        if a["operacion"]=="agrupar" and self.disponible:
            self.pagina_actual(2)
            if self.charla.tras_caras is None:
                self.ir("Personas")
            else:
                self.charla.con_caras(p["fase"]!="Cancelado")
        if a["operacion"]=="simulacion" and a["simulacion"]:
            Simulacion(self,a["simulacion"]).exec_()
        elif a["operacion"]=="prever_orden" and a["orden"]:
            Mudanza(self,a["orden"]).exec_()
        elif a["operacion"] in ("aplicar_orden","deshacer_orden") and a["ordenado"]:
            self.tras_ordenar(a["ordenado"])
        elif a["operacion"]=="exportacion" and a["informe"]:
            r=a["informe"]
            lineas=[tr("Copiados y comprobados · {0}",cuantas(r["medios"])),tr("Carpeta · {0}",r["carpeta"])]
            if r["aux"]:
                lineas.append(tr("Archivos que las acompañan · {0}",formato(r["aux"])))
            if r["pendientes"]:
                lineas.append(tr("Sin copiar · {0}. Repite la copia para terminar.",formato(r["pendientes"])))
            if r["provisionales"]:
                lineas.append(tr("Archivos a medias de otro intento · {0}. No se han borrado.",formato(r["provisionales"])))
            lineas.append("\n"+tr("Tus originales siguen igual. El informe guardado junto a las copias tiene los detalles."))
            mensaje(self,tr("Copias listas") if r["estado"]=="COMPLETO" else tr("Copias incompletas"),"\n".join(lineas))
    def tras_ordenar(self,r):
        fallos=sum(r["errores"].values())
        texto=(tr("{0} archivos han vuelto a su sitio.",formato(r["hechos"])) if r["volver"] else
               tr("{0} archivos están ya en la carpeta de su tema. No se ha borrado nada.",formato(r["hechos"])))
        if fallos:
            texto+="\n\n"+tr("{0} no se pudieron mover y siguen donde estaban.",formato(fallos))+" "+" ".join(
                tr(ERRORES.get(k,ERRORES["CAMBIO"])) for k in r["errores"])
        if r["volver"] or not r["hechos"]:
            mensaje(self,tr("Hecho"),texto)
        elif aviso(self,tr("Tus fotos están ordenadas"),texto,(tr("Deshacer"),tr("Entendido")))==1:
            self.devolver_orden()
    def fin(self):
        self.timer.stop()
        self.trabajando=False
        self.navegacion()
    def resultados(self,vista=None):
        """Volver a leer las cuentas. Sin vista, seguir en el mismo sitio."""
        d=self.peticion("resumen")
        r=self.peticion("rejilla") if d is not None else None
        if r is None:
            return
        self.contar(d,r)
        if vista:
            self.ir(vista)
            return
        g=self.galeria
        self.pagina_actual(2)
        alto=g.lista.verticalScrollBar().value()
        g.mostrar()
        QTimer.singleShot(0,lambda:g.lista.verticalScrollBar().setValue(alto))
    def contar(self,d=None,r=None):
        d=d or self.peticion("resumen")
        r=r or (self.peticion("rejilla") if d is not None else None)
        if r is None:
            return
        self.galeria.actualizar_resumen(d,r)
        self.cuentas["Repetidas"].setText(formato(r["repetidas"]) if r["repetidas"] else "")

    def exportar(self):
        if self.memoria:
            mensaje(self,tr("Solo en memoria"),tr(ERRORES["SOLO_RAM"]))
            return
        if self.galeria.res.get("muestra"):
            mensaje(self,tr("Solo has analizado una muestra"),tr("Para ordenar hace falta analizar la carpeta entera. Elígela otra vez y pulsa Empezar."))
            return
        Ordenar(self).exec_()
    def ordenable(self):
        """Solo una carpeta elegida en la ventana del escritorio admite mover lo suyo."""
        return not self.memoria and self.info.get("ordenable",not self.info.get("carpetas_fp"))
    def devolver_orden(self,padre=None):
        n=self.galeria.res.get("ordenadas",0)
        if not n or not confirmar(padre or self,tr("¿Deshacer la última ordenación?"),
                tr("{0} archivos volverán a la carpeta donde estaban. Las carpetas creadas se quedan, aunque estén vacías.",formato(n)),tr("Devolver")):
            return False
        QTimer.singleShot(0,lambda:self.ejecutar("deshacer_orden",confirmar=True))
        return True
    def etiquetas(self):
        if Etiquetas(self).exec_():
            self.resultados()
    def resumen_local(self):
        if self.trabajando or not self.resumen_posible:
            return
        a=self.peticion("cifras",ingles=en_ingles())
        if a is None:
            return
        d=QDialog(self)
        d.setWindowTitle(tr("Resumen local"))
        d.resize(590,545)
        texto=etiqueta(a["texto"],"texto",True)
        texto.setTextInteractionFlags(Qt.NoTextInteraction)
        texto.setAlignment(Qt.AlignLeft|Qt.AlignTop)
        area=QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(panel(texto,margen=16))
        permiso=bool(recinto.FLATPAK and self.info.get("montadas_fp") and self.info["montadas_fp"][1])
        def guardar():
            d.accept()
            r=self.peticion("guardar_cifras")
            if r is not None:
                mensaje(self,tr("Resumen guardado"),tr("Léelo antes de compartirlo. Está en un archivo nuevo.\n\n{0}",mostrar(self.info["carpetas_fp"][1])+"/Informes PenguinFrameSorter/"+r["archivo"]))
        crear=boton(tr("Guardar .txt"),guardar,"primario","guardarResumen")
        crear.setEnabled(permiso)
        cerrar=boton(tr("Cerrar"),d.reject)
        aviso=(tr("Se guarda solo este texto, en la carpeta del progreso.")
               if permiso else tr("En esta sesión no se guarda nada en el disco, así que solo se puede leer."))
        montar(d,Cabecera(tr("Resumen en texto"),[cerrar],[crear]),
            etiqueta(tr("No lleva nombres, carpetas, temas ni texto de tus fotos, y las cifras son aproximadas. La aplicación no lo envía a ningún sitio."),"texto",True),
            (area,1),etiqueta(aviso,"menor",True),espacio=12)
        cerrar.setFocus()
        d.exec_()

    def informes(self):
        if self.buscar or not self.disponible:
            self.resumen_local()
            return
        r=self.galeria.res
        d=Hoja(self)
        def abrir(op):
            if confirmar(self,tr("¿Ver los nombres de tus archivos?"),tr("El informe enseña nombres y carpetas. Comprueba que nadie más ve la pantalla."),tr("Ver informe")):
                Informe(self,op).exec_()
        def dato(nombre,n,detalle=""):
            return renglon(nombre,detalle,cifra(formato(n)))
        d.poner(tr("Informes"),
            grupo(tr("Tu carpeta"),
                dato(tr("Fotos y vídeos"),r["rutas"],tr("Entre {0} archivos.",formato(r["totales"])) if r["totales"]>r["rutas"] else ""),
                dato(tr("Distintos"),r["principales"]),
                dato(tr("Copias repetidas"),r["adicionales"],tr("Exactamente iguales a otra.")) if r["adicionales"] else None,
                dato(tr("Archivos que van juntos"),r["conjuntos"],tr("Como un RAW con su JPEG o una foto con su vídeo.")) if r["conjuntos"] else None,
                dato(tr("No se abrieron"),r["pendientes"]) if r["pendientes"] else None,
                renglon(tr("Espacio que ocupan"),tr("En el disco son {0}, porque algún archivo tiene dos nombres.",bytes_humanos(r["ocupacion"]))
                        if r["enlaces"] and r["ocupacion"]!=r["bytes"] else "",cifra(bytes_humanos(r["bytes"])))),
            grupo(tr("Ver más"),
                Paso(tr("Rendimiento"),tr("Cuánto ha tardado y en qué."),lambda:Rendimiento(self,r).exec_()) if r.get("rendimiento") else None,
                Paso(tr("Resumen en texto"),tr("Cifras aproximadas, sin nombres ni carpetas, por si quieres compartirlas."),self.resumen_local),
                Paso(tr("Lo que no se abrió"),tr("Archivos con problemas y los que dejaste fuera."),lambda:abrir("incidencias")),
                None if self.memoria else Paso(tr("Las últimas copias"),tr("Dónde está la copia de cada archivo."),lambda:abrir("informe"))))
        d.mostrar()

    def creditos(self):
        acerca(self,VERSION)

    def importar_modelos(self):
        dlg=Selector(self,tr("Elegir carpeta local de modelos"),self.info.get("inicio","/"))
        if dlg.exec_():
            dato=self.peticion("modelos_locales",ruta=dlg.actual)
            if dato:
                self.info.update(dato)
                self.portada.cargar(self.info)
                mensaje(self,tr("Modelos verificados"),tr("Se usarán en esta sesión sin copiarlos. Conserva la carpeta conectada y separada de tus archivos."))

    def opciones(self):
        opciones_ui(self)

    def poner_motor(self,motor):
        """Quién calcula, al pie de la ventana y en las opciones."""
        self.grafica=(motor.get("grafica",""),motor.get("codigo",0))
        self.ia=motor.get("ia","")
        nombre="CPU" if self.grafica[0] in SIN_TARJETA else "GPU"
        self.rotular_calculo()
        return nombre

    def calculador(self):
        """Con trabajo en marcha, quien calcula de verdad. En reposo, lo que se va a usar."""
        estado=self.grafica[0]
        if self.trabajando or self.detras:
            return "CPU" if estado in SIN_TARJETA else "GPU"
        return "GPU" if self.usar_grafica() and estado!="procesador" else "CPU"

    def rotular_calculo(self):
        self.calculo.setText("" if self.plegada else "  "+self.calculador())

    def hay_segunda(self):
        return all(self.info.get("modelos",{}).get(k) for k in CHARLA)

    def usar_repaso(self):
        """Que la segunda IA mire las menos claras al terminar. Activado de fábrica."""
        return self.hay_segunda() and self.preferencias.get("repaso",True) is not False

    def usar_grafica(self):
        return bool(self.info.get("grafica")) and self.preferencias.get("calculo","auto")=="auto"

    def potencia(self):
        return self.preferencias.get("potencia","auto")

    def calcular_con(self):
        """Lo elegido en las opciones, para acompañar a cada trabajo."""
        return dict(grafica=self.usar_grafica(),potencia=self.potencia())

    def estado_grafica(self):
        if not self.info.get("grafica"):
            return tr("No disponible. Se usa el procesador.")
        if not self.usar_grafica():
            return tr("Todo se calcula en el procesador.")
        estado,numero=self.grafica
        if estado=="procesador":
            return (tr("No hay una tarjeta compatible. Se usa el procesador.") if numero==26 else
                    tr("En este equipo el procesador es más rápido que la gráfica integrada.") if numero==27 else
                    tr("La segunda IA no cabe en la memoria libre de la tarjeta. La hace el procesador.") if numero==28 else
                    tr("No ha pasado la comprobación ({0}). Se usa el procesador.",numero))
        return {"":tr("Acelera la IA en tarjetas compatibles. Se comprueba al empezar el análisis."),
                "preparando":tr("Preparándose. Mientras tanto trabaja el procesador.")
                }.get(estado,tr("En uso · {0}",estado)+(" · "+IAS[self.ia] if self.ia in IAS else ""))

    def olvidar(self):
        """Borrar el progreso de todas las carpetas. Nunca llega a las fotos."""
        r=self.peticion("olvidar",contar=True)
        if r is None:
            return
        n=r["carpetas"]+r["fuera"]
        if not n:
            mensaje(self,tr("Borrar lo guardado"),tr("No hay nada guardado."))
            return
        if not confirmar(self,tr("¿Borrar lo guardado?"),
                (tr("Se borra lo que la aplicación sabe de 1 carpeta de fotos.") if n==1 else
                 tr("Se borra lo que la aplicación sabe de {0} carpetas de fotos.",formato(n)))+" "+
                tr("También los temas y los nombres que hayas corregido.")+"\n\n"+
                tr("Tus fotos y tus copias no se tocan. La próxima vez se analizan desde cero."),tr("Borrar"),peligro=True):
            return
        if self.origen and not self.nuevo():
            return
        r=self.peticion("olvidar",contar=False)
        if r is not None:
            mensaje(self,tr("Borrar lo guardado"),tr("Borrado. Ya puedes empezar de cero.") if not r["fuera"] else
                    tr("Algo no se ha podido borrar. Cierra la aplicación, vuelve a abrirla e inténtalo otra vez."))

    def buscar_nuevas(self):
        """Volver a recorrer la carpeta. Solo se leen las fotos nuevas o cambiadas."""
        # Las caras pueden haberse buscado después de elegir las opciones.
        self.alcance.guardadas["caras"]=self.alcance.guardadas["caras"] or bool(self.galeria.res.get("caras"))
        self.alcance.seguir("reanudar")

    def abrir_progreso(self):
        """The desktop shows the fixed folder. This process only sends the request."""
        self.peticion("mostrar",ventana=int(self.winId()))

    def integracion(self,d):
        """Solo en la edición portable: acceso del menú y modelos de otra carpeta."""
        def menu(quitar):
            if confirmar(self,tr("¿Quitar del menú?") if quitar else tr("¿Añadir al menú?"),
                (tr("Solo se quita el acceso. La aplicación y tus datos se quedan.") if quitar else
                 tr("La aplicación saldrá en tu menú. Después no muevas su carpeta de sitio."))+
                 "\n\n"+mostrar(self.info["menu"]), tr("Quitar acceso") if quitar else tr("Añadir al menú")):
                v=self.peticion("menu",quitar=quitar)
                if v is not None:
                    mensaje(d,tr("Menú de aplicaciones"),tr("Ya no está en tu menú.") if quitar else tr("Ya está en tu menú."))
        instalar=boton(tr("Añadir al menú"),lambda:menu(False))
        quitar=boton(tr("Quitar acceso"),lambda:menu(True))
        importar=boton(tr("Elegir…"),self.importar_modelos)
        for b in (instalar,quitar,importar):
            b.setEnabled(not self.menu_activo)
        return [grupo(tr("Edición portable"),
            renglon(tr("Modelos de otra carpeta"),tr("Se comprueban antes de usarlos."),importar),
            renglon(tr("Acceso en el menú"),tr("Para abrir la aplicación desde tu menú. Hazlo antes de elegir una carpeta de fotos."),
                fila(instalar,quitar,espacio=6)))]
    def guia(self):
        if self.buscar or self.stack.currentIndex()==4:
            guia_ui(self,True)
            return
        guia_ui(self)
    def detener(self):
        if not self.cerrando:
            self.cerrando=True
            self.timer.stop()
            self.visual.vaciar()
            self.galeria.vaciar()
        return self.bus.fin()

    def closeEvent(self,ev):
        if self.cerrando:
            ev.accept()
            return
        if getattr(self,"eligiendo",False):
            # The desktop folder window is open on top. It has to close first.
            ev.ignore()
            return
        texto=(tr("Se para y se pierden los resultados, porque no se guardan.") if self.buscar
               else tr("Elegiste no guardar nada en el disco. Se pierden las carpetas, los nombres y los cambios de esta sesión.") if self.memoria
               else tr("Lo que ya está hecho se guarda. Al volver a abrir la carpeta, sigue por donde iba."))
        if (self.memoria or self.trabajando) and not confirmar(self,tr("¿Cerrar Penguin Frame Sorter?"),texto,tr("Cerrar"),peligro=self.memoria):
            ev.ignore()
            return
        self.detener()
        ev.accept()

def vigilar_escala(w):
    """El escritorio puede cambiar su escala con la aplicación abierta.
    Qt avisa antes de actualizar las medidas. Leerlas en la vuelta siguiente."""
    app=QApplication.instance()
    aviso=lambda *_: QTimer.singleShot(0,w.rotular_tamano)
    seguir=lambda s: s.logicalDotsPerInchChanged.connect(aviso)
    for s in app.screens():
        seguir(s)
    app.screenAdded.connect(seguir)

def mostrar_interfaz(sock,fallo,ajustes={}):
    preparar_pantalla()
    # El escritorio une la ventana con su icono por este nombre, el mismo que
    # declara el acceso del menú. Sin él no deja fijarla en la barra.
    app=QApplication([APLICACION])
    app.setDesktopFileName(APLICACION)
    # Hasta la 2.0 inicial se guardaba el tamaño real. Ya no vale como porcentaje.
    ajustes={k:v for k,v in ajustes.items() if k!="zoom"}
    tamano_inicial(app,ajustes.get("aumento",100))
    if app.primaryScreen() is not None:
        puntero.preparar(puntero.del_escritorio(),escala_propia(app.primaryScreen()),
                         escala_escritorio(app.primaryScreen())/100)
    elegir_idioma(ajustes.get("idioma","es"))
    # KDE y XFCE miran este nombre para unir la ventana con su acceso. GNOME, el anterior.
    app.setApplicationName(APLICACION)
    app.setApplicationDisplayName("Penguin Frame Sorter")
    app.setOrganizationName("Penguin Frame Sorter")
    app.setQuitOnLastWindowClosed(True)
    comprobar(not B.sin_conexiones())
    vigencia()
    app.setStyle("Fusion")
    aplicar_tema(ajustes.get("tema",OSCURO))
    app.setWindowIcon(icono_ventanas())
    escudo=SinPortapapeles()
    app.installEventFilter(escudo)
    def excepcion(tipo,e,traza):
        detalle_prueba(e)
        QMessageBox.warning(None,"Penguin Frame Sorter",tr(ERRORES.get(codigo(e),ERRORES["INTERNO"])))
    sys.excepthook=excepcion
    if fallo:
        # The language selector is deliberately unavailable in this state.
        es=ERRORES[fallo]
        elegir_idioma("en")
        en=tr(es)
        mensaje(None,"Acceso bloqueado  ·  Access blocked",
                es+" No se ha abierto la colección.\n\n"+
                en+" Your collection was not opened.",
                ("Cerrar  ·  Close",))
        return
    w=Ventana(sock,ajustes)
    w.show()
    vigilar_escala(w)
    try:
        estado=app.exec_()
    finally:
        # Keep QApplication alive while the widget tree and the event
        # filter are released, including termination outside closeEvent.
        cerrado=w.detener()
        app.removeEventFilter(escudo)
        w.deleteLater()
        app.sendPostedEvents(None,QEvent.DeferredDelete)
    comprobar(estado==0 and cerrado,"INTERNO")
