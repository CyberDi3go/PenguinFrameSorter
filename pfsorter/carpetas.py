"""Cuadrícula de carpetas, rueda suave y página de lo que queda por revisar.

Covers stay in RAM and follow the same reveal rules as any other preview.
"""
import math
from PyQt5.QtCore import QEasingCurve,QElapsedTimer,QVariantAnimation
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

class Suave(QListWidget):
    """La rueda desliza la lista hasta su sitio en vez de saltar."""
    PASO,FRENO=150,.07
    def __init__(self):
        super().__init__()
        self.meta=self.va=0.
        self.pulso=QTimer(self)
        self.pulso.setTimerType(Qt.PreciseTimer)
        self.pulso.setInterval(8)
        self.pulso.timeout.connect(self.deslizar)
        self.reloj=QElapsedTimer()
    def wheelEvent(self,ev):
        b=self.verticalScrollBar()
        giro=ev.angleDelta().y()
        # Un panel táctil ya da el movimiento exacto.
        if not ev.pixelDelta().isNull() or not giro or ev.modifiers():
            self.pulso.stop()
            super().wheelEvent(ev)
            return
        ev.accept()
        if not self.pulso.isActive() or abs(self.va-b.value())>2:
            self.va=self.meta=float(b.value())
        # Cambiar de sentido responde al momento.
        if (self.meta-self.va)*-giro<0:
            self.meta=self.va
        self.meta=min(float(b.maximum()),max(float(b.minimum()),self.meta-giro/120*self.PASO))
        if not self.pulso.isActive():
            self.reloj.start()
            self.pulso.start()
    def deslizar(self):
        b=self.verticalScrollBar()
        if abs(self.va-b.value())>2:
            # Alguien ha movido la barra o ha cambiado la lista.
            self.pulso.stop()
            return
        t=min(.05,self.reloj.restart()/1000)
        self.va+=(self.meta-self.va)*(1-math.exp(-t/self.FRENO))
        if abs(self.meta-self.va)<.5:
            self.va=self.meta
            self.pulso.stop()
        b.setValue(round(self.va))

class Telon(QWidget):
    """Lo de antes se funde con lo de después mientras se mueve la barra lateral.

    The list is laid out once, not on every frame, so the movement stays smooth."""
    TIEMPO,CABECERA=240,56
    def __init__(self,padre,barra):
        super().__init__(padre)
        self.barra=barra
        self.fotos=()
        self.anima=QVariantAnimation(self)
        self.anima.setDuration(self.TIEMPO)
        self.anima.setEasingCurve(QEasingCurve.OutCubic)
        self.anima.valueChanged.connect(self.paso)
        self.anima.finished.connect(self.acabar)
        self.hide()
    @staticmethod
    def retrato(w):
        d=w.devicePixelRatioF()
        pix=QPixmap((QSizeF(w.size())*d).toSize())
        pix.setDevicePixelRatio(d)
        pix.fill(tinta("ventana"))
        w.render(pix,QPoint(),QRegion(),QWidget.DrawChildren)
        return pix
    def mover(self,antes,despues,a,b,fin):
        self.fotos,self.a,self.b,self.fin=(antes,despues),a,b,fin
        self.setGeometry(self.parentWidget().rect().adjusted(1,1,-1,-1))
        # Las esquinas de la ventana siguen redondas.
        borde=QPainterPath()
        borde.addRoundedRect(QRectF(self.rect()),13,13)
        self.clearMask() if self.window().lleno() else self.setMask(QRegion(borde.toFillPolygon().toPolygon()))
        self.show()
        self.raise_()
        self.barra.raise_()
        self.anima.setStartValue(float(a))
        self.anima.setEndValue(float(b))
        self.anima.start()
    def paso(self,x):
        if self.fotos:
            self.barra.resize(round(x),self.barra.height())
            self.update()
    def acabar(self):
        """También corta una animación a medias, por ejemplo al cambiar el tamaño de la ventana."""
        if self.fotos:
            self.fotos=()
            self.anima.stop()
            self.hide()
            self.fin()
    def paintEvent(self,ev):
        if not self.fotos:
            return
        x=self.barra.width()
        p=QPainter(self)
        p.fillRect(self.rect(),tinta("ventana"))
        antes,despues=self.fotos
        ancho,medio=self.width(),(self.width()+max(self.a,self.b))//2
        # En la cabecera, el título va con la barra y los botones no se mueven.
        p.setClipRect(QRect(x,0,medio-x,self.CABECERA),Qt.IntersectClip)
        p.drawPixmap(x,0,despues)
        p.setClipping(False)
        p.setClipRect(QRect(medio,0,ancho-medio,self.CABECERA))
        p.drawPixmap(self.b,0,despues)
        p.setClipRect(QRect(x,self.CABECERA,ancho-x,self.height()-self.CABECERA))
        p.drawPixmap(x,0,antes)
        p.setOpacity(max(0.,min(1.,(x-self.a)/(self.b-self.a))))
        p.drawPixmap(x,0,despues)
        p.end()

class Hueco(QWidget):
    """Sitio de la barra lateral. Ella va encima y se mueve por su cuenta."""
    def __init__(self,barra):
        super().__init__()
        self.barra=barra
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        self.seguir()
    def moveEvent(self,ev):
        super().moveEvent(ev)
        self.seguir()
    def seguir(self):
        self.barra.setGeometry(self.x(),self.y(),self.barra.width(),self.height())

class Retratista(Dibujante):
    """La cara de una persona en un círculo, su nombre y en cuántas fotos sale."""
    LADO=118
    def paint(self,p,op,ix):
        d=ix.data(Qt.UserRole)
        if not d:
            return
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r=QRectF(op.rect).adjusted(4,4,-4,-4)
        foco=op.state & QStyle.State_HasFocus and self.vista.con_teclado
        if op.state & QStyle.State_MouseOver or foco:
            p.setPen(QPen(tinta("foco"),2) if foco else Qt.NoPen)
            p.setBrush(tinta("encima"))
            p.drawRoundedRect(r.adjusted(1,1,-1,-1),12,12)
        lado=self.LADO
        zona=QRectF(r.center().x()-lado/2,r.top()+10,lado,lado)
        pix=self.vista.pix.get(d.get("portada"))
        p.setPen(Qt.NoPen)
        if pix:
            # Como pincel, el borde del círculo queda suave.
            pincel=QBrush(pix)
            pincel.setTransform(QTransform.fromTranslate(zona.x(),zona.y()).scale(lado/pix.width(),lado/pix.height()))
            p.setBrush(pincel)
            p.drawEllipse(zona)
        else:
            p.setBrush(tinta("encima"))
            p.drawEllipse(zona)
            pintar(p,"personas",QRectF(zona.center().x()-24,zona.center().y()-24,48,48),tinta("tenue"))
        for alto,s,tam,negrita,tono in ((137,d["nombre"],13,not d.get("anonima"),"tenue" if d.get("anonima") else "texto"),
                                        (157,d["detalle"],12,False,"tenue")):
            p.setFont(tipografia(tam,negrita))
            p.setPen(tinta(tono))
            p.drawText(QRectF(r.left()+4,r.top()+alto,r.width()-8,20),Qt.AlignCenter,
                       p.fontMetrics().elidedText(s,Qt.ElideRight,int(r.width()-10)))
        p.restore()

class Cuadricula(Suave):
    abierta=pyqtSignal(object)
    LADO=320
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
        d=self.item(i).data(Qt.UserRole)
        u=d["portada"]
        self.cargando=True
        turno=self.revision
        def recibida(z):
            if turno!=self.revision:
                return
            self.cargando=False
            if "_bin" in z:
                pix=self.recortar(imagen_rgb(z),d)
                if not pix.isNull():
                    self.pix[u]=pix
                    self.viewport().update()
            elif z.get("error") in REVOCAR_VISTA:
                self.vaciar()
                self.owner.fallo(z["error"])
                return
            QTimer.singleShot(0,self.siguiente)
        self.owner.bus.pedir("vista",recibida,u=d.get("u",u),lado=self.LADO,revelar=not self.owner.ocultar)
    def recortar(self,pix,d):
        return pix
    def showEvent(self,ev):
        super().showEvent(ev)
        QTimer.singleShot(0,self.siguiente)
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        QTimer.singleShot(0,self.siguiente)

class PorRevisar(QWidget):
    """Las carpetas con fotos que la IA no tiene claras. Se abre una y se dice si son de ahí."""
    def __init__(self,owner,abrir):
        super().__init__()
        self.listo=etiqueta("","texto",True)
        self.carpetas=Cuadricula(owner)
        self.carpetas.abierta.connect(abrir)
        # Solo aparece si quedan dudosas que la segunda IA no ha mirado.
        self.repasar=boton(tr("Colocarlas todas"),lambda:owner.repasar(),"","duda")
        self.repasar.hide()
        self.hay_segunda=owner.hay_segunda
        self.repasando=lambda:owner.detras
        arriba=fila((self.listo,1),self.repasar,espacio=12)
        arriba.setContentsMargins(0,0,24,0)
        self.setLayout(columna(arriba,(self.carpetas,1),espacio=10))
        self.repasables=0
        self.sueltas=0
    def poner(self,filas,sueltas):
        self.sueltas=sueltas
        self.explicar(bool(filas))
        self.carpetas.poner(filas)
    def explicar(self,hay):
        self.listo.setText(tr("No queda nada por revisar. Todo está en su carpeta.") if not hay else
            tr("Todo está en su carpeta, menos lo que no se pudo abrir.") if not self.sueltas else
            tr("La segunda IA las está colocando. No tienes que hacer nada.") if self.repasando() else
            tr("Faltan estas por colocar. Pulsa el botón y se colocan solas.") if self.repasables and self.hay_segunda() else
            tr("Faltan estas por colocar. Abre una carpeta y elige tú."))
    def vaciar(self):
        self.carpetas.vaciar()
    def ofrecer_repaso(self):
        self.repasar.setVisible(bool(self.repasables) and self.hay_segunda() and not self.repasando())
        self.explicar(self.carpetas.count()>0)
    def showEvent(self,ev):
        # Los resultados pueden llegar antes de saber qué modelos hay.
        super().showEvent(ev)
        self.ofrecer_repaso()
    def contar(self,r):
        self.repasables=r["repasables"]
        self.ofrecer_repaso()

class Retratos(Cuadricula):
    """Las caras, recortadas de una foto de cada persona. Nada se guarda en disco."""
    LADO=960
    opciones=pyqtSignal(object,QPoint)
    def __init__(self,owner):
        super().__init__(owner)
        self.setItemDelegate(Retratista(self))
    def mousePressEvent(self,ev):
        # El botón derecho enseña el menú y no abre a la persona.
        if ev.button()==Qt.RightButton:
            ev.accept()
            return
        super().mousePressEvent(ev)
    def contextMenuEvent(self,ev):
        q=self.currentItem() if ev.reason()==QContextMenuEvent.Keyboard else self.itemAt(ev.pos())
        ev.accept()
        if q is not None and q.data(Qt.UserRole).get("portada"):
            sitio=self.visualItemRect(q).center() if ev.reason()==QContextMenuEvent.Keyboard else ev.pos()
            self.opciones.emit(q.data(Qt.UserRole),self.viewport().mapToGlobal(sitio))
    def recortar(self,pix,d):
        # La caja va de 0 a 1 en un cuadrado con la foto centrada.
        lado=max(pix.width(),pix.height())
        x,y,w,h=d["caja"]
        medio=min(max(w,h)*lado*.68,pix.width()/2,pix.height()/2)
        cx=(x+w/2-.5)*lado+pix.width()/2
        cy=(y+h/2-.5)*lado+pix.height()/2
        cx=min(max(cx,medio),pix.width()-medio)
        cy=min(max(cy,medio),pix.height()-medio)
        cara=pix.copy(QRect(int(cx-medio),int(cy-medio),max(1,int(2*medio)),max(1,int(2*medio))))
        return cara if cara.width()<=360 else cara.scaled(360,360,Qt.KeepAspectRatio,Qt.SmoothTransformation)

class Gente(QWidget):
    """Una cara por persona. Se abre y salen todas sus fotos."""
    def __init__(self,owner,abrir):
        super().__init__()
        self.texto=etiqueta("","texto",True)
        self.caras=Retratos(owner)
        self.caras.abierta.connect(abrir)
        self.titulo=etiqueta("","h2")
        self.titulo.setAlignment(Qt.AlignCenter)
        self.nota=etiqueta("","texto",True)
        self.nota.setAlignment(Qt.AlignCenter)
        self.nota.setFixedWidth(430)
        self.empezar=boton(tr("Buscar a las personas"),lambda:owner.ejecutar("agrupar"),"primario","buscarPersonas")
        self.vacio=QWidget()
        self.vacio.setLayout(caja([1,(Dibujo("personas"),0,Qt.AlignCenter),(self.titulo,0,Qt.AlignCenter),
            fila(1,self.nota,1),(self.empezar,0,Qt.AlignCenter),2],espacio=12))
        arriba=fila((self.texto,1))
        arriba.setContentsMargins(0,0,24,0)
        self.setLayout(columna(arriba,(self.caras,1),(self.vacio,1),espacio=10))
    def poner(self,filas,texto=""):
        self.texto.setText(texto)
        self.texto.show()
        self.caras.show()
        self.vacio.hide()
        self.caras.poner(filas)
        self.caras.setFocus()
    def avisar(self,titulo,nota,empezar=False):
        """Sin caras que enseñar: por qué, y el botón si se puede hacer algo."""
        self.caras.vaciar()
        self.caras.hide()
        self.texto.hide()
        self.titulo.setText(titulo)
        self.nota.setText(nota)
        self.empezar.setVisible(empezar)
        self.vacio.show()
    def vaciar(self):
        self.caras.vaciar()
