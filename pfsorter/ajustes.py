"""Opciones, modelos y acerca de, con la forma de las preferencias de GNOME.

Groups with a title, a card of rows in each one and the control on the right.
Anything with more to read opens as a second page inside the same window.
"""
from estilo import *
from base import recinto
from conceptos import IAS,SEGUNDAS

CAMARAS="DNG, CR2, CR3, NEF, ARW, RAF, ORF, RW2, PEF, SRW"

class Interruptor(QAbstractButton):
    """Encendido o apagado, para lo que se aplica al momento."""
    def __init__(self,nombre,puesto,funcion):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(puesto)
        self.setFixedSize(46,26)
        self.setAccessibleName(nombre)
        self.toggled.connect(funcion)
    def enterEvent(self,ev):
        self.update()
    leaveEvent=enterEvent
    def paintEvent(self,ev):
        si=self.isChecked()
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(tinta(("acento_encima" if self.underMouse() else "acento_fondo") if si else
                         "control_pulsado" if self.underMouse() else "control_encima"))
        r=QRectF(self.rect())
        p.drawRoundedRect(r,13,13)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QRectF(self.width()-23 if si else 3,3,20,20))
        if self.hasFocus():
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(tinta("texto" if si else "foco"),2))
            p.drawRoundedRect(r.adjusted(1,1,-1,-1),12,12)
        p.end()

def tramos(opciones,actual,funcion):
    """Elegir una entre pocas, todas a la vista. (valor, texto, nombre para las pruebas)"""
    marco=QFrame()
    marco.setObjectName("tramos")
    grupo=QButtonGroup(marco)
    piezas=[]
    for v,texto,nombre in opciones:
        b=boton(texto,lambda v=v:funcion(v),"tramo",nombre)
        b.setCheckable(True)
        b.setChecked(v==actual)
        grupo.addButton(b)
        piezas.append(b)
    marco.setLayout(caja(piezas,True,margen=3,espacio=2))
    marco.setSizePolicy(QSizePolicy.Fixed,QSizePolicy.Fixed)
    marco.botones=piezas
    return marco

class Paso(QPushButton):
    """Renglón entero que lleva a otra página."""
    def __init__(self,titulo,detalle,funcion,izquierda=""):
        super().__init__()
        self.setObjectName("paso")
        self.setAutoDefault(False)
        self.setAccessibleName(titulo)
        self.clicked.connect(lambda _:funcion())
        w=renglon(titulo,detalle,Dibujo("sigue",16),izquierda)
        for x in [w,*w.findChildren(QWidget)]:
            x.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setLayout(caja([w]))
        self.dentro=w
    def sizeHint(self):
        return self.dentro.sizeHint()
    def hasHeightForWidth(self):
        return True
    def heightForWidth(self,a):
        return self.layout().heightForWidth(a)

def grupo(titulo,*renglones,detalle=""):
    """Título, una frase si hace falta y la tarjeta con sus renglones."""
    w=QWidget()
    cabeza=etiqueta(titulo,"h3")
    nota=etiqueta(detalle,"menor",True) if detalle else None
    for x in (cabeza,nota):
        if x is not None:
            x.setContentsMargins(4,0,4,0)
    w.setLayout(caja([cabeza,nota,lista(*renglones)],espacio=6))
    return w

def valor(texto,bien=True):
    """Un dato a la derecha, con su marca."""
    w=QWidget()
    w.setLayout(caja([Dibujo("hecho" if bien else "alerta",16,"exito" if bien else "tenue"),etiqueta(texto,"menor")],True,espacio=6))
    return w

class Hoja(QDialog):
    """Ventana de preferencias: cabecera con el título en el centro y páginas que entran y salen."""
    ANCHO=600
    def __init__(self,padre):
        super().__init__(padre)
        self.setWindowTitle("Penguin Frame Sorter")
        self.pila=QStackedWidget()
        self.titulos=[]
        self.titulo=etiqueta("","barra")
        self.titulo.setAlignment(Qt.AlignCenter)
        self.atras=simbolo(boton("",self.volver,"plano"),"atras",tr("Atrás"))
        self.cerrar=BotonVentana("cerrar",tr("Cerrar"),self.accept)
        hueco=QWidget()
        hueco.setLayout(caja([self.cerrar],True))
        izquierda=QWidget()
        izquierda.setLayout(caja([self.atras,1],True))
        for w in (hueco,izquierda):
            w.setFixedWidth(40)
        cabecera=QWidget()
        cabecera.setFixedHeight(48)
        cabecera.setLayout(fila(izquierda,(self.titulo,1),hueco))
        cabecera.layout().setContentsMargins(12,0,4,0)
        self.setLayout(caja([cabecera,(self.pila,1)],espacio=0))
        self.layout().setContentsMargins(1,1,1,1)
    def poner(self,titulo,*piezas):
        dentro=QWidget()
        dentro.setLayout(caja([*piezas,1],espacio=22))
        dentro.layout().setContentsMargins(24,8,24,26)
        area=QScrollArea()
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        area.setFocusPolicy(Qt.NoFocus)
        area.setWidget(dentro)
        self.titulos.append(titulo)
        self.pila.addWidget(area)
        return area
    def abrir(self,titulo,*piezas):
        """Una página más. Atrás la quita."""
        area=self.poner(titulo,*piezas)
        self.pila.setCurrentWidget(area)
        self.rotular()
        (self.atras if self.atras.isVisible() else self.cerrar).setFocus()
    def volver(self):
        if self.pila.count()>1:
            area=self.pila.currentWidget()
            self.pila.removeWidget(area)
            area.deleteLater()
            self.titulos.pop()
            self.rotular()
    def rotular(self):
        self.titulo.setText(self.titulos[-1])
        self.atras.setVisible(len(self.titulos)>1)
    def keyPressEvent(self,ev):
        if ev.key()==Qt.Key_Escape and len(self.titulos)>1:
            self.volver()
            return
        super().keyPressEvent(ev)
    def mostrar(self):
        """Tan alta como lo que contiene, sin pasarse de la ventana que hay detrás."""
        self.rotular()
        for w in self.findChildren(QWidget):
            w.ensurePolished()
        dentro=self.pila.widget(0).widget()
        alto=dentro.layout().totalHeightForWidth(self.ANCHO-2)
        alto=(alto if alto>0 else dentro.sizeHint().height())+50
        detras=self.parentWidget().window().height()-24 if self.parentWidget() else alto
        self.setFixedSize(self.ANCHO,max(360,min(alto,detras)))
        return self.exec_()

def modelos(d,info):
    """Qué inteligencia artificial lleva, si está comprobada y qué archivos abre."""
    m=info["modelos"]
    def ia(titulo,detalle,*archivos):
        bien=all(m.get(k) for k in archivos)
        return renglon(titulo,detalle,valor(tr("Comprobado") if bien else tr("Inactivo"),bien))
    d.abrir(tr("Modelos y formatos"),
        grupo(tr("Inteligencia artificial"),
            ia(tr("Reconocimiento de fotos"),"SigLIP 2 · Google","preciso.onnx"),
            ia(tr("Segunda IA, la más precisa"),IAS["fuerte"]+" · Google",*SEGUNDAS["fuerte"]),
            ia(tr("Segunda IA ligera y asistente"),IAS["ligera"]+" · Alibaba",*SEGUNDAS["ligera"]),
            ia(tr("Búsqueda con palabras"),"SigLIP 2 · Google","preciso-texto.onnx","preciso-fichas.q8","preciso-palabras.model"),
            ia(tr("Personas"),"YuNet, SFace · OpenCV","yunet.onnx","sface.onnx"),
            ia(tr("Lectura de texto"),tr("Apagada, porque este equipo puede pasar memoria al disco.") if info["swap"] else "Tesseract",
               "spa.traineddata","eng.traineddata"),
            detalle=tr("Viene incluida y funciona en tu equipo, sin conexión. Cada modelo se comprueba antes de usarlo.")),
        grupo(tr("Formatos que abre"),
            renglon(tr("Fotos"),"JPEG, PNG, WebP, GIF, BMP, TIFF"),
            renglon(tr("Fotos de móvil"),"HEIC, HEIF, AVIF, JPEG XL"),
            renglon(tr("Cámaras (RAW)"),CAMARAS),
            renglon(tr("Vídeos"),"MP4, MOV, MKV, WebM, AVI, MTS, 3GP, MPEG"),
            detalle=tr("Lo que no se pueda abrir aparece en Por revisar. No se cambia ni se pierde.")))

def acerca(padre,version):
    d=Hoja(padre)
    def centro(t,nombre):
        q=etiqueta(t,nombre,True)
        q.setAlignment(Qt.AlignCenter)
        return q
    logo=QLabel()
    logo.setPixmap(icono_pfsorter(112,3))
    logo.setAlignment(Qt.AlignCenter)
    numero=etiqueta(version,"version")
    numero.setAlignment(Qt.AlignCenter)
    cabeza=QWidget()
    cabeza.setLayout(caja([logo,centro("Penguin Frame Sorter","h1"),centro("CyberDi3go","texto"),fila(1,numero,1)],espacio=8))
    textos=[lista(Paso(tr("Modelos y formatos"),"",lambda:modelos(d,padre.info))) if padre.info else None,
            centro(tr("Ordena fotos y vídeos por temas en tu equipo, sin conexión y sin borrar nunca nada."),"texto"),
            centro(tr("Software libre con licencia GPL-3.0-or-later, sin ninguna garantía."),"menor")]
    d.poner(tr("Acerca de"),cabeza,*textos)
    return d.mostrar()

def opciones_ui(v):
    """La ventana principal guarda cada cambio. Aquí solo se dibuja y se le avisa."""
    d=Hoja(v)
    info=v.info
    def sensible(x):
        v.ocultar=x
        v.recordar(ocultar=x)
        refrescar()
    def refrescar():
        if v.disponible:
            v.galeria.vaciar()
            v.resultados()
    def pasar(x):
        if x!=(v.preferencias.get("paginas") is True):
            v.recordar(paginas=x)
            refrescar()
    automatico=boton(tr("Automático"),lambda:(d.accept(),QTimer.singleShot(0,lambda:v.ampliar(0))))
    partes=[grupo(tr("Apariencia"),
        renglon(tr("Tamaño de la interfaz"),tr("Se adapta a tu pantalla. Con Ctrl + y Ctrl − la cambias."),automatico),
        renglon(tr("Recorrer las fotos"),tr("Todas seguidas o de página en página."),
            tramos(((False,tr("Con la rueda"),"rueda"),(True,tr("Por páginas"),"paginas")),v.preferencias.get("paginas") is True,pasar)),
        renglon(tr("Ocultar lo sensible"),tr("Tapa los documentos y otras imágenes delicadas hasta que pulses en ellas."),
            Interruptor(tr("Ocultar lo sensible"),v.ocultar,sensible)))]

    # Solo el paquete Flatpak lleva el motor de la tarjeta.
    tarjeta=segunda=potencia=None
    if info.get("carpetas_fp"):
        detalle=etiqueta(v.estado_grafica(),"menor",True)
        def calcular(x):
            # El análisis empieza con lo elegido. El repaso de las dudosas se cambia en marcha.
            if x==v.preferencias.get("calculo","auto"):
                return
            v.recordar(calculo=x)
            if v.grafica[0]=="procesador":
                v.grafica=("",0)
            v.rotular_calculo()
            detalle.setText(v.estado_grafica())
            if v.detras and not v.tarea_en_pausa:
                v.repasar()
        elegir=tramos((("auto",tr("Tarjeta gráfica"),"calculo-auto"),("cpu",tr("Procesador"),"calculo-cpu")),
                      "auto" if v.usar_grafica() else "cpu",calcular)
        elegir.setEnabled(bool(info.get("grafica")))
        tarjeta=renglon(tr("Calcular con"),detalle,elegir)
    if v.hay_segunda():
        segunda=renglon(tr("Repasar con la segunda IA"),tr("Coloca lo que la primera no tenía claro y corrige fallos."),
            Interruptor(tr("Repasar con la segunda IA"),v.usar_repaso(),lambda x:v.recordar(repaso=x)))
        cual={"auto":tr("Usa la más precisa que quepa en tu tarjeta gráfica."),
              "maxima":tr("Siempre la más precisa. Pide unos 9 GB libres en la tarjeta. Con el procesador tarda mucho."),
              "ligera":tr("Acierta algo menos. Pide unos 5 GB libres en la tarjeta.")}
        nota=etiqueta(cual[v.potencia()],"menor",True)
        def forzar(x):
            if x==v.potencia():
                return
            v.recordar(potencia=x)
            nota.setText(cual[x])
            if v.detras and not v.tarea_en_pausa:
                v.repasar()
        potencia=renglon(tr("Segunda IA"),nota,tramos((("auto",tr("Automática"),"potencia-auto"),("maxima",tr("Precisa"),"potencia-maxima"),
                                                      ("ligera",tr("Ligera"),"potencia-ligera")),v.potencia(),forzar))
    partes.append(grupo(tr("Inteligencia artificial"),tarjeta,segunda,potencia,
        Paso(tr("Modelos y formatos"),tr("Qué lleva la aplicación y qué archivos abre."),lambda:modelos(d,info)) if info else None))
    sitio=info.get("progreso","")
    if sitio:
        abrir=boton(tr("Abrir carpeta"),v.abrir_progreso)
        abrir.setEnabled(bool(info.get("ventanas")))
        quitar=boton(tr("Borrar…"),lambda:(d.accept(),QTimer.singleShot(0,v.olvidar)),"alerta","olvidar")
        quitar.setEnabled(not v.trabajando)
        partes.append(grupo(tr("Tus datos"),
            renglon(tr("Progreso guardado"),mostrar(sitio),abrir),
            renglon(tr("Borrar lo guardado"),tr("Para empezar de cero. No toca tus fotos."),quitar)))
    if not info.get("carpetas_fp"):
        partes+=v.integracion(d)
    partes.append(etiqueta(tr("Todo se queda en tu equipo. La aplicación no tiene acceso a Internet, nunca borra ni cambia una foto y solo mueve archivos si tú lo confirmas."),"menor",True))
    d.poner(tr("Opciones"),*partes)
    return d.mostrar()
