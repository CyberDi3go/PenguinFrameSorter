"""Cuadrícula de carpetas y página de lo que queda por revisar.

Covers stay in RAM and follow the same reveal rules as any other preview.
"""
from estilo import *
from papirus import ICONOS

CELDA=QSize(168,196)

class Dibujante(QStyledItemDelegate):
    """Una carpeta con su portada, el nombre y la cuenta."""
    def __init__(self,vista):
        super().__init__(vista)
        self.vista=vista
    def sizeHint(self,op,ix):
        return CELDA
    def paint(self,p,op,ix):
        d=ix.data(Qt.UserRole)
        if not d:
            return
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r=QRectF(op.rect).adjusted(4,4,-4,-4)
        encima=op.state & QStyle.State_MouseOver
        foco=op.state & QStyle.State_HasFocus and self.vista.con_teclado
        if encima or foco:
            p.setPen(QPen(tinta("foco"),2) if foco else Qt.NoPen)
            p.setBrush(tinta("encima"))
            p.drawRoundedRect(r.adjusted(1,1,-1,-1),12,12)
        # Carpeta de Papirus. Con portada, la foto ocupa el sitio de la hoja
        # y el frente baja para dejarla ver.
        lado=136
        z=lado/64
        x,y=r.center().x()-lado/2,r.top()-3
        dibujo=QRectF(x,y,lado,lado)
        foto=QRectF(x+8*z,y+16*z,48*z,27*z)
        frente=QRectF(x+4*z,y+39*z,56*z,18*z)
        pix=self.vista.pix.get(d.get("portada"))
        if pix:
            p.save()
            p.translate(0,z)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0,0,0,50))
            p.drawRoundedRect(QRectF(x+4*z,y+22*z,56*z,35*z),2.8*z,2.8*z)
            p.restore()
            pintar(p,"carpeta-azul",dibujo,capas=slice(1,2))
            p.fillRect(QRectF(x+4*z,y+40*z,56*z,10*z),QColor(ICONOS["carpeta-azul"][1][1][0]))
            forma=QPainterPath()
            forma.addRoundedRect(foto,2.8*z,2.8*z)
            p.save()
            p.setClipPath(forma)
            e=max(foto.width()/pix.width(),foto.height()/pix.height())
            p.drawPixmap(foto,pix,QRectF((pix.width()-foto.width()/e)/2,(pix.height()-foto.height()/e)/2,
                                         foto.width()/e,foto.height()/e))
            p.restore()
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0,0,0,50))
            p.drawRoundedRect(frente.translated(0,-z/2),2.8*z,2.8*z)
            p.setBrush(QColor(ICONOS["carpeta-azul"][1][4][0]))
            p.drawRoundedRect(frente,2.8*z,2.8*z)
            pintar(p,"carpeta-azul",dibujo,capas=slice(5,6))
        else:
            pintar(p,"carpeta-azul",dibujo)
        if d.get("simbolo"):
            pintar(p,d["simbolo"],QRectF(frente.right()-23,frente.center().y()-8,16,16) if pix else
                   QRectF(x+lado/2-17,y+39*z-17,34,34),QColor("#1d344f"))
        def texto(alto,s,tam,negrita,tono):
            p.setFont(tipografia(tam,negrita))
            p.setPen(tinta(tono))
            p.drawText(QRectF(r.left()+4,r.top()+alto,r.width()-8,20),Qt.AlignCenter,
                       p.fontMetrics().elidedText(s,Qt.ElideRight,int(r.width()-10)))
        texto(125,d["nombre"],13,True,"texto")
        texto(144,d["detalle"],12,False,"tenue")
        if d.get("dudas"):
            texto(162,d["dudas"],12,False,"aviso")
        p.restore()

class Cuadricula(QListWidget):
    abierta=pyqtSignal(object)
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.pix={}
        self.revision=0
        self.cargando=self.con_teclado=False
        self.setObjectName("carpetas")
        self.setViewMode(QListWidget.IconMode)
        self.setResizeMode(QListWidget.Adjust)
        self.setMovement(QListWidget.Static)
        self.setSelectionMode(QAbstractItemView.NoSelection)
        self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setUniformItemSizes(True)
        self.setGridSize(CELDA)
        self.setItemDelegate(Dibujante(self))
        self.viewport().setAttribute(Qt.WA_Hover)
        self.viewport().setCursor(Qt.PointingHandCursor)
        self.itemClicked.connect(self.abrir)
        self.pausa=QTimer(self)
        self.pausa.setSingleShot(True)
        self.verticalScrollBar().valueChanged.connect(self.siguiente)
    def poner(self,filas):
        """Sustituir las carpetas. Covers already in RAM are kept when still used."""
        self.revision+=1
        self.cargando=False
        self.clear()
        usadas={d["portada"] for d in filas if d.get("portada")}
        self.pix={u:x for u,x in self.pix.items() if u in usadas}
        for d in filas:
            q=QListWidgetItem()
            q.setData(Qt.UserRole,d)
            q.setData(Qt.AccessibleTextRole,", ".join(d[c] for c in ("nombre","detalle","dudas") if d.get(c)))
            self.addItem(q)
        self.pendientes=[i for i,d in enumerate(filas) if d.get("portada") and d["portada"] not in self.pix]
        self.setCurrentRow(0)
        QTimer.singleShot(0,self.siguiente)
    def vaciar(self):
        self.pix={}
        self.poner([])
    def abrir(self,q):
        # El segundo clic de un doble clic no debe abrir lo que quede debajo.
        if q is None or self.pausa.isActive():
            return
        self.pausa.start(QApplication.doubleClickInterval())
        self.abierta.emit(q.data(Qt.UserRole))
    def keyPressEvent(self,ev):
        self.con_teclado=True
        if ev.key() in (Qt.Key_Return,Qt.Key_Enter,Qt.Key_Space):
            ev.accept()
            if not ev.isAutoRepeat():
                self.abrir(self.currentItem())
            return
        super().keyPressEvent(ev)
    def mousePressEvent(self,ev):
        self.con_teclado=False
        super().mousePressEvent(ev)
    def siguiente(self,*_):
        if self.cargando or not self.isVisible() or not getattr(self,"pendientes",[]):
            return
        zona=self.viewport().rect()
        i=next((x for x in self.pendientes if self.visualItemRect(self.item(x)).intersects(zona)),None)
        if i is None:
            return
        self.pendientes.remove(i)
        u=self.item(i).data(Qt.UserRole)["portada"]
        self.cargando=True
        turno=self.revision
        def recibida(z):
            if turno!=self.revision:
                return
            self.cargando=False
            if "_bin" in z:
                pix=imagen_rgb(z)
                if not pix.isNull():
                    self.pix[u]=pix
                    self.viewport().update()
            elif z.get("error") in REVOCAR_VISTA:
                self.vaciar()
                self.owner.fallo(z["error"])
                return
            QTimer.singleShot(0,self.siguiente)
        self.owner.bus.pedir("vista",recibida,u=u,lado=320,revelar=not self.owner.ocultar)
    def showEvent(self,ev):
        super().showEvent(ev)
        QTimer.singleShot(0,self.siguiente)
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        QTimer.singleShot(0,self.siguiente)

class Enlace(QPushButton):
    """Un renglón entero que se pulsa, con su cuenta y una flecha."""
    def __init__(self,titulo,detalle,dibujo,funcion):
        super().__init__()
        self.setObjectName("enlace")
        self.setCursor(Qt.PointingHandCursor)
        self.setAutoDefault(False)
        self.setAccessibleName(titulo)
        self.cuenta=etiqueta("","menor")
        textos=columna(etiqueta(titulo,"h3"),etiqueta(detalle,"menor"),espacio=2)
        linea_entera=caja([Dibujo(dibujo,20,"texto"),None,self.cuenta,Dibujo("sigue",16)],True,espacio=12)
        linea_entera.insertLayout(1,textos,1)
        linea_entera.setContentsMargins(14,6,12,6)
        self.setLayout(linea_entera)
        for w in self.findChildren(QWidget):
            w.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.clicked.connect(lambda _:funcion())

class PorRevisar(QScrollArea):
    """Lo que la IA no supo colocar. Debajo, otras listas de consulta."""
    def __init__(self,owner,ver_dudas):
        super().__init__()
        def enlace(vista,titulo,detalle,dibujo):
            b=Enlace(titulo,detalle,dibujo,lambda:owner.ir(vista) if vista!="Por revisar" else ver_dudas())
            owner.bts[vista]=b
            return b
        pendientes=lista(
            enlace("Por revisar",tr("Dudosas"),tr("La IA tiene una idea, pero necesita que la confirmes."),"duda"),
            enlace("Sin clasificar",tr("Sin tema"),tr("No encajan en ninguna carpeta."),"foto"),
            enlace("No se pudo analizar",tr("No se abrieron"),tr("Archivos dañados o de un formato sin lector."),"alerta"))
        otras=lista(
            enlace("Similares y ráfagas",tr("Parecidas"),tr("Fotos casi iguales. No son copias repetidas."),"copias"),
            enlace("Conservadas",tr("Conservadas"),tr("Las que has marcado para conservar."),"hecho"),
            enlace("Apartadas",tr("Apartadas"),tr("Las que has apartado. Los originales siguen en su sitio."),"menos"),
            enlace("Todas las rutas",tr("Todas las rutas"),tr("Cada archivo con su ubicación."),"carpeta"))
        self.listo=etiqueta(tr("No queda nada por revisar."),"texto")
        # Solo aparece si quedan dudosas que la segunda IA no ha mirado.
        self.repasar=boton(tr("Que otra IA mire las dudosas"),lambda:owner.ejecutar("repasar"),"","duda")
        self.repasar.hide()
        self.hay_segunda=owner.hay_segunda
        w=QWidget()
        w.setLayout(caja([centrado(self.listo,pendientes,fila(1,self.repasar,1),etiqueta(tr("Otras listas"),"ceja"),otras,ancho=680,espacio=12),1],margen=24))
        self.setWidget(w)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.bts=owner.bts
        self.repasables=0
    def ofrecer_repaso(self):
        self.repasar.setVisible(bool(self.repasables) and self.hay_segunda())
    def showEvent(self,ev):
        # Los resultados pueden llegar antes de saber qué modelos hay.
        super().showEvent(ev)
        self.ofrecer_repaso()
    def contar(self,r):
        q=r["revisar"]
        for vista,n in (("Por revisar",q["dudosas"]),("Sin clasificar",q["sin_tema"]),
                        ("No se pudo analizar",q["fallidas"]),("Similares y ráfagas",r["parecidas"])):
            self.bts[vista].cuenta.setText(formato(n))
        self.repasables=r["repasables"]
        self.ofrecer_repaso()
        self.listo.setVisible(not any(q.values()))
