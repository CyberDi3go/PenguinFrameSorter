"""Preferencias, modelos, atajos y acerca de, con la forma de las preferencias de GNOME.

Groups with a title, a card of rows in each one and the control on the right.
Anything with more to read opens as a second page inside the same window.
"""
from estilo import *
from base import recinto
from conceptos import IAS,SEGUNDAS

CAMARAS="DNG, CR2, CR3, NEF, ARW, RAF, ORF, RW2, PEF, SRW"

class Interruptor(QAbstractButton):
    """Encendido o apagado, para lo que se aplica al momento."""
    def __init__(self,nombre,puesto=False,funcion=None):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(puesto)
        self.setFixedSize(46,26)
        self.setAccessibleName(nombre)
        if funcion:
            self.toggled.connect(funcion)
    def enterEvent(self,ev):
        self.update()
    leaveEvent=enterEvent
    def paintEvent(self,ev):
        si=self.isChecked()
        p=QPainter(self)
        p.setOpacity(1 if self.isEnabled() else .45)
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
    def __init__(self,titulo,detalle,funcion,izquierda="",final="sigue"):
        super().__init__()
        self.setObjectName("paso")
        self.setAutoDefault(False)
        self.setAccessibleName(titulo)
        self.clicked.connect(lambda _:funcion())
        self.flecha=Dibujo(final,16)
        w=renglon(titulo,detalle,self.flecha,izquierda)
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

class Plegable(Paso):
    """Renglón entero que enseña o esconde lo que lleva debajo."""
    def __init__(self,titulo,detalle,funcion,izquierda=""):
        super().__init__(titulo,detalle,funcion,izquierda,"abajo")
    def abrir(self,abierto):
        self.flecha.vuelto=abierto
        self.flecha.update()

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
        self.atras=simbolo(boton("",self.volver,"plano"),"atras",tr("Atrás"))
        self.cerrar=cierre(self)
        self.cabecera=Cabecera("",[self.atras],[self.cerrar])
        self.titulo=self.cabecera.titulo
        self.setLayout(caja([self.cabecera,(self.pila,1)],espacio=0))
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
        self.cabecera.titular(self.titulos[-1])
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
        alto=(alto if alto>0 else dentro.sizeHint().height())+self.cabecera.height()+2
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
            detalle=tr("Lo que no se pueda abrir aparece en «No se abrieron». No se cambia ni se pierde.")))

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

def guia_ui(padre,sin_guardar=False):
    """Los pasos, de la carpeta a las fotos ordenadas, o los de buscar sin guardar nada."""
    d=Hoja(padre)
    if sin_guardar:
        d.poner(tr("Buscar sin guardar nada"),lista(
            renglon(tr("Escribe qué buscas"),tr("En español o en inglés, por ejemplo «playa al atardecer»."),None,"buscar"),
            renglon(tr("Elige la carpeta"),tr("Solo se lee. En el paso siguiente puedes dejar carpetas fuera."),None,"foto"),
            renglon(tr("Mira los resultados"),tr("Salen tapados. Pulsa «Mostrar las fotos» para verlos todos, o uno para abrirlo en grande."),None,"carpeta"),
            renglon(tr("No queda nada"),tr("Al cerrar se pierden la búsqueda y los resultados."),None,"candado")))
        return d.mostrar()
    d.poner(tr("Guía rápida"),lista(
        renglon(tr("Elige tu carpeta"),tr("La que tiene tus fotos y vídeos. Al analizarla solo se lee."),None,"foto"),
        renglon(tr("Deja fuera lo que quieras"),tr("Marca las carpetas que no quieres tocar. La aplicación no las abre."),None,"filtro"),
        renglon(tr("Mira tus carpetas"),tr("Cada foto está en la carpeta de su tema. Si una no encaja, elígela y pulsa «Cambiar de carpeta». Ctrl+Z deshace."),None,"carpeta"),
        renglon(tr("Encuentra a las personas"),tr("En Personas están las fotos de cada una. Ponles nombre para buscarlas después."),None,"personas"),
        renglon(tr("Ordena"),tr("Mueve cada foto a su carpeta ahí mismo, o crea copias ordenadas en otro sitio. Las repetidas van aparte, a «Repetidas apartadas». Nunca se borra nada y puedes deshacerlo."),None,"copias"),
        renglon(tr("Cierra cuando quieras"),tr("Todo se va guardando. Al elegir la misma carpeta, sigue por donde iba."),None,"hecho")),
        lista(Paso(tr("Atajos de teclado"),"",lambda:d.abrir(tr("Atajos de teclado"),*atajos()))))
    return d.mostrar()

def atajos():
    def tecla(texto,*teclas):
        return renglon(texto,"",fila(*[etiqueta(t,"tecla") for t in teclas],espacio=5))
    mayus=tr("Mayús")
    return (grupo(tr("En cualquier momento"),
                tecla(tr("Menú principal"),"F10"),tecla(tr("Preferencias"),"Ctrl",","),tecla(tr("Guía rápida"),"F1"),
                tecla(tr("Atajos de teclado"),"Ctrl","?"),
                tecla(tr("Agrandar la interfaz"),"Ctrl","+"),tecla(tr("Reducir la interfaz"),"Ctrl","−"),tecla(tr("Tamaño normal"),"Ctrl","0")),
            grupo(tr("En tus carpetas"),
                tecla(tr("Buscar"),"Ctrl","F"),tecla(tr("Asistente"),"Ctrl","K"),tecla(tr("Barra lateral"),"F9"),
                tecla(tr("Atrás"),"Alt","←"),tecla(tr("Informes"),"Ctrl","I")),
            grupo(tr("Con las fotos"),
                tecla(tr("Ver en grande"),tr("Espacio")),tecla(tr("Anterior o siguiente"),"←","→"),
                tecla(tr("Elegir todas"),"Ctrl","A"),tecla(tr("Elegir varias seguidas"),mayus,tr("Clic")),
                tecla(tr("Deshacer el último cambio"),"Ctrl","Z")))

def atajos_ui(padre):
    d=Hoja(padre)
    d.poner(tr("Atajos de teclado"),*atajos())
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
            # El análisis empieza con lo elegido. El repaso se cambia en marcha.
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
    d.poner(tr("Preferencias"),*partes)
    return d.mostrar()
