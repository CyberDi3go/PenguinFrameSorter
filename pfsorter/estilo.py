"""Componentes nativos. Se pintan sin archivos temporales ni servicios del escritorio."""
import sys
import os
import math
import ctypes as C
from PyQt5.QtCore import (Qt,QSize,QPoint,QPointF,QRectF,QRect,QTimer,QEvent,QObject,
    QThread,pyqtSignal,pyqtSlot,QEventLoop,QItemSelectionModel)
from PyQt5.QtGui import (QColor,QFont,QPalette,QIcon,QPainter,QPen,QBrush,QPainterPath,
    QPixmap,QImage,QPolygonF,QLinearGradient,QKeySequence,QFontMetrics)
from PyQt5.QtWidgets import (QApplication,QWidget,QLabel,QLineEdit,QPushButton,QToolButton,
    QVBoxLayout,QHBoxLayout,QGridLayout,QFormLayout,QFrame,QMainWindow,QScrollArea,
    QDialog,QMessageBox,QAbstractItemView,QSlider,QSplitter,QStackedWidget,
    QComboBox as _Combo,QCheckBox as _Casilla,QSpinBox as _Entero,QDoubleSpinBox as _Decimal,
    QStyleOptionButton,QStyleOptionSpinBox,QStyleOptionViewItem,QTreeWidget,QTreeWidgetItem,
    QTableWidget,QTableWidgetItem,QHeaderView,QListWidget,QListWidgetItem,
    QListView,QStyledItemDelegate,QStyle,QSizePolicy,QButtonGroup,QProgressBar,
    QShortcut,QAbstractButton,QPlainTextEdit,QLayout,QDialogButtonBox)
from base import ERRORES,Fallo,codigo,mostrar,detalle_prueba,pedir
from rutas import partes
from idioma import tr,nombre_categoria,en_ingles,elegir_idioma,decimal
from paleta import color as tinta,tema_claro,hoja
from emblema import TRAZOS

# These errors invalidate a page even when it came from an asynchronous
# thumbnail, comparison, or video request. Never retain the previous image.
REVOCAR_VISTA=frozenset(("CAMBIO","EXCLUSION_CAMBIADA","CERRADO","PROTECCION",
                        "EXCLUIDA","INTERCAMBIO","PERFIL","MONTAJE"))

VERDE="#7ce3c2"
FONDO="#101519"
PAL="""
QWidget { background-color: #11171c; color: #ebf1f3; font-family: "DejaVu Sans"; font-size: 13px; }
QFrame, QLabel { background: transparent; border: 0; }
QLabel { color: #e6edee; }
QLabel#h1 { font-size: 26px; font-weight: bold; color: #f1f6f7; }
QLabel#h2 { font-size: 17px; font-weight: bold; }
QLabel#h3 { font-size: 14px; font-weight: bold; }
QLabel#texto { color: #a7b5be; font-size: 13px; }
QLabel#menor { color: #99aab5; font-size: 12px; }
QLabel#verde { color: #7ce3c2; font-size: 12px; font-weight: bold; }
QLabel#ambar { color: #f4bf83; font-size: 12px; }
QLabel#ceja { color: #879ca9; font-size: 10px; font-weight: bold; letter-spacing: 1.5px; }
QLabel#numero { color: #ecf7f6; font-size: 23px; font-weight: bold; }
QLabel#sello { background: #19372f; border: 1px solid #285046; color: #8ee8cd; border-radius: 12px; padding: 5px 12px; font-size:12px; }
QLabel#cuidado { background: #30291f; border: 1px solid #554531; color: #f4cb97; border-radius: 8px; padding: 9px 13px; font-size:12px; }
QFrame#rail { background:#0d1216; border-right: 1px solid #263038; }
QFrame#banda { background: #151d23; border-bottom:1px solid #29343b; }
QFrame#panel { background: #192229; border: 1px solid #2b3842; border-radius: 14px; }
QFrame#borde { background: #141d23; border: 1px solid #2c3941; border-radius: 9px; }
QFrame#linea { background:#29353d; min-height:1px; max-height:1px; }
QPushButton, QToolButton { background:#25313a; border: 1px solid #354550; border-radius:8px;
     padding:8px 13px; font-weight:500; color:#e7f0f3; min-height:17px; }
QPushButton:hover, QToolButton:hover { background:#30404a; border-color:#52706f; }
QPushButton:pressed { background:#182528; }
QPushButton:disabled { background:#1b2228; border-color:#252e34; color:#657781; }
QPushButton#instante:disabled { background:#19372f; border-color:#285046; color:#8ee8cd; }
QPushButton#primario { background:#79dfbd; color:#082b23; border:1px solid #83e2c6; font-weight:bold; padding:10px 18px; }
QPushButton#primario:hover { background:#9defd2; }
QPushButton#primario:disabled { background:#283d3a; color:#73948b; border-color:#324841; }
QPushButton#liga { color:#80dabe; border:0; background:transparent; padding:5px 3px; }
QPushButton#liga:hover { color:#bdffe9; }
QPushButton#nav { background:transparent; border:0; color:#aab8c0; text-align:left; padding:9px 10px; border-radius:7px; }
QPushButton#nav:disabled { color:#657582; }
QPushButton#nav:hover { background:#19242c; color:#ebf6f5; }
QPushButton#nav:checked { background:#16362f; color:#8eeace; font-weight:bold; }
QPushButton#alerta { color:#ffc892; background:#392e22; border-color:#615038; }
QPushButton:focus, QComboBox:focus, QLineEdit:focus, QListView:focus, QTreeWidget:focus { border-color:#71c5af; }
QLineEdit,QComboBox,QSpinBox,QDoubleSpinBox,QPlainTextEdit {
   background:#0f171c; border:1px solid #34444f; border-radius:7px;
   selection-background-color:#336858; selection-color:white; padding:8px 10px; min-height:17px; }
QLineEdit:disabled { color:#73848e; }
QComboBox::drop-down { border:0; width:22px; }
QComboBox::down-arrow { image:none; width:0; height:0; }
QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::down-button {
    background:transparent; width:20px; border:none; }
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow, QSpinBox::down-arrow, QDoubleSpinBox::down-arrow { image:none; width:0; height:0; }
QCheckBox:disabled {color:#73848e;}
QAbstractItemView { outline:0; border:1px solid #29373f; background:#11191e;
   border-radius:8px; alternate-background-color:#172128; selection-background-color:#235046; selection-color:#effffb; padding:4px; }
QListView::item, QTreeView::item { min-height:26px; padding:3px; }
QTreeWidget#arbol::indicator { width:16px; height:16px; }
QTreeView::item:selected, QTableView::item:selected, QListView::item:selected { background:#235046; }
QTableView { gridline-color:#283640; }
QHeaderView::section { border:0; padding:8px; background:#222d35; color:#b9c9d1; font-weight:bold; }
QCheckBox { background:transparent; spacing:8px; padding:2px; }
QCheckBox::indicator { width:16px; height:16px; border-radius:4px; border:1px solid #5a727f; background:#11191e; }
QCheckBox::indicator:checked { background:#76dfbc; border:1px solid #7ddfca; }
QCheckBox::indicator:hover { border:1px solid #7decc7; }
QCheckBox::indicator:disabled { border-color:#33434d; background:#1b272d; }
QScrollArea { background:transparent; border:0; }
QScrollBar { background:transparent; border:0; }
QScrollBar:vertical { width:10px; margin:0; }
QScrollBar:horizontal { height:10px; margin:0; }
QScrollBar::handle { background:#354550; border-radius:4px; min-width:28px; min-height:28px; }
QScrollBar::add-line, QScrollBar::sub-line { width:0;height:0; }
QScrollBar::add-page, QScrollBar::sub-page { background:transparent; }
QProgressBar { background:#0b141a; border-radius:4px; border:0; min-height:8px; max-height:8px; }
QProgressBar::chunk { background:#78daba; border-radius:4px; }
QSlider { min-height:18px; background:transparent; }
QSlider::groove:horizontal { height:4px; border-radius:2px; background:#394e57; }
QSlider::sub-page:horizontal { background:#75d8bb; border-radius:2px; }
QSlider::handle:horizontal { background:#a1f2d5; width:14px; margin:-5px 0; border-radius:7px; }
QToolTip { background:#1b292e; color:white; padding:6px; border:1px solid #37504f; }
QSplitter::handle { background:#172128; }
QListWidget#miniaturas {padding:0px;background:#11171c;border:none;}
QPushButton#preferencia {padding:5px 9px;border-radius:7px;font-size:12px;}
QLabel#conexion {color:#7ce3c2;font-size:12px;}
"""

MINIMO=(984,665)

def aplicar_tema(claro):
    app=QApplication.instance()
    estilo=hoja(PAL,claro)
    paleta=app.style().standardPalette()
    # Fusion obtains input placeholders, disabled text and popup colors from
    # the palette. The same tone is used in the hand-painted gallery.
    for rol,c in ((QPalette.Base,"#0f171c"),(QPalette.Window,"#11171c"),
           (QPalette.Button,"#25313a"),(QPalette.WindowText,"#e6edee"),
           (QPalette.Text,"#ebf1f3"),(QPalette.ButtonText,"#e7f0f3"),
           (QPalette.Highlight,"#235046"),(QPalette.HighlightedText,"#effffb"),
           (QPalette.PlaceholderText,"#99aab5"),(QPalette.AlternateBase,"#172128")):
        paleta.setColor(rol,QColor(tinta(c)))
    app.setPalette(paleta)
    app.setStyleSheet(estilo)

def _flecha(p,x,y,arriba=False):
    a=1 if arriba else -1
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(tinta("#aec5ce")),1.8,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
    p.drawPolyline(QPolygonF([QPointF(x-4,y+a*2),QPointF(x,y-a*2),QPointF(x+4,y+a*2)]))

class QComboBox(_Combo):
    def paintEvent(self,e):
        super().paintEvent(e)
        p=QPainter(self)
        _flecha(p,self.width()-14,self.height()/2)
        p.end()

class QCheckBox(_Casilla):
    def paintEvent(self,e):
        super().paintEvent(e)
        if self.isChecked():
            opt=QStyleOptionButton()
            self.initStyleOption(opt)
            r=self.style().subElementRect(QStyle.SE_CheckBoxIndicator,opt,self)
            x,y=r.center().x()+.5,r.center().y()+.5
            p=QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QPen(QColor(tinta("#123c30" if self.isEnabled() else "#7d919e")),2.2,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
            p.drawPolyline(QPolygonF([QPointF(x-4,y),QPointF(x-1,y+3),QPointF(x+5,y-4)]))
            p.end()

def _dibujar_pasadores(w):
    opt=QStyleOptionSpinBox()
    w.initStyleOption(opt)
    p=QPainter(w)
    for arriba,sub in ((True,QStyle.SC_SpinBoxUp),(False,QStyle.SC_SpinBoxDown)):
        r=w.style().subControlRect(QStyle.CC_SpinBox,opt,sub,w).center()
        _flecha(p,r.x(),r.y()+1,arriba)
    p.end()

class QSpinBox(_Entero):
    def paintEvent(self,e):
        super().paintEvent(e)
        _dibujar_pasadores(self)

class QDoubleSpinBox(_Decimal):
    def paintEvent(self,e):
        super().paintEvent(e)
        _dibujar_pasadores(self)

def formato(n):
    s=f"{int(n):,}"
    return s if en_ingles() else s.replace(",",".")

def bytes_humanos(n):
    for u in ("B","KiB","MiB","GiB","TiB","PiB"):
        if abs(n)<1024:
            return (decimal(f"{n:.1f}") if u!="B" else str(int(n)))+" "+u
        n/=1024
    return tr("Fuera de escala")

def tiempo(t):
    if t is None:
        return tr("calculando")
    t=max(0,int(t))
    return f"{t//3600:d} h {(t%3600)//60:02d} min" if t>=3600 else f"{t//60:d} min {t%60:02d} s"

def tipografia(tam=13,negrita=False):
    f=QFont("DejaVu Sans")
    f.setPixelSize(tam)
    f.setBold(negrita)
    return f

def etiqueta(texto="",estilo="texto",envolver=False):
    q=QLabel()
    q.setTextFormat(Qt.PlainText)
    q.setText(str(texto))
    q.setObjectName(estilo)
    q.setWordWrap(envolver)
    if envolver:
        q.setMinimumWidth(60)
    return q

def boton(texto,funcion=None,estilo="",nombre=""):
    b=QPushButton(texto)
    b.setObjectName(estilo)
    if nombre:
        b.setProperty("qa",nombre)
    b.setCursor(Qt.PointingHandCursor)
    b.setAutoDefault(False)
    if funcion:
        b.clicked.connect(lambda _:funcion())
    return b

def caja(items=(),horizontal=False,margen=0,espacio=10):
    layout=QHBoxLayout() if horizontal else QVBoxLayout()
    layout.setContentsMargins(margen,margen,margen,margen)
    layout.setSpacing(espacio)
    for i in items:
        if isinstance(i,int):
            layout.addStretch(i)
        elif isinstance(i,QLayout):
            layout.addLayout(i)
        elif isinstance(i,tuple):
            layout.addWidget(*i)
        elif i is not None:
            layout.addWidget(i)
    return layout

def fila(*args,espacio=9):
    return caja(args,True,espacio=espacio)

def columna(*args,espacio=10):
    return caja(args,espacio=espacio)

def panel(*items,estilo="panel",margen=19,espacio=12):
    f=QFrame()
    f.setObjectName(estilo)
    f.setLayout(caja(items,margen=margen,espacio=espacio))
    return f

def linea():
    f=QFrame()
    f.setObjectName("linea")
    return f

def campo(guia="",secreto=False):
    q=QLineEdit()
    q.setMaxLength(4096)
    q.setPlaceholderText(guia)
    q.setContextMenuPolicy(Qt.NoContextMenu)
    q.setDragEnabled(False)
    q.setAcceptDrops(False)
    if secreto:
        q.setEchoMode(QLineEdit.Password)
        q.setMaxLength(512)
    return q

def ruta_valida(texto,raiz=False):
    """Validate a displayed root without reading it. Never accept Qt's 4096-unit
    truncation as a shorter path. Only the picker can explicitly list /.
    No se aplica a los nombres dentro de la colección, que se tratan como bytes.
    """
    if not texto or not texto.isprintable() or "//" in texto or len(os.fsencode(texto))>=4096:
        return False
    if texto=="/":
        return raiz
    try:
        partes(texto.removesuffix("/"),True)
        return True
    except Fallo:
        return False

def ayuda_ruta():
    return tr("Usa una ruta local absoluta de menos de 4096 bytes, sin saltos de línea, controles, //, . ni .. como componentes.")

def opciones(textos):
    w=QComboBox()
    w.setMaxVisibleItems(16)
    w.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    w.setMinimumContentsLength(9)
    for item in textos:
        if isinstance(item,(tuple,list)):
            w.addItem(str(item[0]),item[1])
        else:
            w.addItem(tr(str(item)),item)
    return w

def deslizador(a,b,v):
    q=QSlider(Qt.Horizontal)
    q.setRange(a,b)
    q.setValue(v)
    return q

def mensaje(padre,titulo,texto,botones=None,seguro=False):
    if botones is None:
        botones=(tr("Entendido"),)
    d=QDialog(padre)
    d.setWindowTitle("Penguin Frame Sorter")
    d.setMinimumWidth(435)
    d.setMaximumWidth(590)
    b=[]
    for i,s in enumerate(botones):
        b.append(boton(s,lambda i=i:d.done(i+1),"primario" if i==len(botones)-1 else ""))
    t=etiqueta(texto,"texto",True)
    t.setTextInteractionFlags(Qt.NoTextInteraction)
    acciones=fila(1,*b)
    d.setLayout(caja([etiqueta(titulo,"h2",True),t,acciones],margen=22,espacio=19))
    if seguro:
        b[0].setFocus()
    return d.exec_()==len(botones)

def confirmar(padre,titulo,texto,si=None):
    return mensaje(padre,titulo,texto,(tr("Volver"),si or tr("Continuar")),True)

def imagen_rgb(z):
    w,h=z["w"],z["h"]
    b=bytes(z["_bin"])
    if w<1 or h<1 or w*h*3!=len(b):
        return QPixmap()
    return QPixmap.fromImage(QImage(b,w,h,w*3,QImage.Format_RGB888).copy())

def encajar(pix,tam,w):
    """Ajustar una muestra a los píxeles reales de la ventana, sin emborronarla."""
    d=w.devicePixelRatioF()
    z=pix.scaled(tam*d,Qt.KeepAspectRatio,Qt.SmoothTransformation)
    z.setDevicePixelRatio(d)
    return z

def icono_pfsorter(t=64,detalle=1):
    """Render the built-in paths directly. No image decoder or filesystem access."""
    lienzo=QPixmap(round(t*detalle),round(t*detalle))
    lienzo.setDevicePixelRatio(detalle)
    lienzo.fill(Qt.transparent)
    p=QPainter(lienzo)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(t/128,t/128)
    p.setPen(Qt.NoPen)
    for color,contorno in TRAZOS:
        trazo=QPainterPath()
        for op,*puntos in contorno:
            if op=="M":
                trazo.moveTo(*puntos)
            elif op=="L":
                trazo.lineTo(*puntos)
            else:
                trazo.cubicTo(*puntos)
        trazo.closeSubpath()
        p.fillPath(trazo,QColor(color))
    p.end()
    return lienzo

def icono_ventanas():
    icono=QIcon()
    for lado in (16,20,24,32,40,48,64,96,128,256):
        icono.addPixmap(icono_pfsorter(lado))
    return icono

class VistaPortada(QWidget):
    """Ilustración vectorial de bienvenida. No usa fotografías de ejemplo."""
    def __init__(self,buscar=False):
        super().__init__()
        self.buscar=buscar
        self.setMinimumHeight(129)
        self.setMaximumHeight(177)
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)

    def paintEvent(self,e):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r=QRectF(self.rect())
        forma=QPainterPath()
        forma.addRoundedRect(r,16,16)
        p.setClipPath(forma)
        w,h=self.width(),self.height()
        g=QLinearGradient(0,0,w,h)
        g.setColorAt(0,QColor("#192b30"))
        g.setColorAt(.65,QColor("#264b4a"))
        g.setColorAt(1,QColor("#527568"))
        p.fillRect(self.rect(),g)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#f8c083"))
        p.drawEllipse(QPointF(w-.81*h,.42*h),.24*h,.24*h)
        for z,color in enumerate(("#557d72","#36635e","#224a47","#173736")):
            pts=[(0,h)]
            for j in range(25):
                t=j/24
                alto=.42+.12*z+.085*math.sin(17*t+z*2)+.06*math.cos(34*t-z*.7)
                pts.append((w-3.1*h+t*3.1*h,h*alto))
            pts.append((w,h))
            p.setBrush(QColor(color))
            p.drawPolygon(QPolygonF([QPointF(x,y) for x,y in pts]))
        for z in range(17):
            x=w-h*(.04+z*.156)
            y=h*(.84+.07*math.sin(z*.7))
            largo=h*(.07+.07*(1+math.sin(5.5*z)))
            p.setBrush(QColor("#173736"))
            for k in range(3):
                dx=largo*(.125+.034*k)
                dy=largo*(.25*k)
                p.drawPolygon(QPolygonF([QPointF(x,y-largo+dy),QPointF(x-dx,y-.45*largo+dy),QPointF(x+dx,y-.45*largo+dy)]))
        g=QLinearGradient(0,0,w,0)
        g.setColorAt(0,QColor("#19302f"))
        g.setColorAt(.37,QColor("#1b3435"))
        g.setColorAt(.82,QColor(25,48,47,0))
        p.fillRect(self.rect(),g)
        p.setFont(tipografia(11,True))
        p.setPen(QColor("#91e6c6"))
        p.drawText(26,int(h*.5)-30,tr("BÚSQUEDA LOCAL") if self.buscar else tr("01    /    PREPARACIÓN"))
        p.setFont(tipografia(26 if w>=735 else 22,True))
        p.setPen(QColor("#f1f7f6"))
        p.drawText(25,int(h*.5)+5,tr("Busca por tema") if self.buscar else tr("Prepara tu colección"))
        p.setFont(tipografia(13))
        p.setPen(QColor("#c1d5d3"))
        p.drawText(26,int(h*.5)+32,tr("Encuentra fotos y momentos de vídeo.") if self.buscar else tr("Elige qué analizar y qué carpetas dejar fuera."))
        p.end()

class Canal(QObject):
    terminado=pyqtSignal(int,object)
    def __init__(self,sock):
        super().__init__()
        self.sock=sock
    @pyqtSlot(int,object)
    def enviar(self,n,q):
        try:
            a=pedir(self.sock,q["op"],**q["datos"])
        except BaseException as e:
            a={"error":codigo(e)}
        if n==0:
            # Final FIFO request. Wake no application callbacks during close.
            # The worker owns the socket until this response is complete.
            self.cierre.append(not a.get("error"))
            QThread.currentThread().quit()
            return
        self.terminado.emit(n,a)

class Puente(QObject):
    tarea=pyqtSignal(int,object)
    def __init__(self,cliente):
        super().__init__()
        self.contador=0
        self.cola={}
        self.hilo=QThread()
        self.canal=Canal(cliente)
        self.cerrado=False
        self.cierre=[]
        self.canal.cierre=self.cierre
        self.canal.moveToThread(self.hilo)
        self.hilo.finished.connect(self.canal.deleteLater)
        self.tarea.connect(self.canal.enviar)
        self.canal.terminado.connect(self.recibir)
        self.hilo.start()
    def pedir(self,op,fn,**kw):
        if self.cerrado:
            raise Fallo("CERRADO")
        self.contador+=1
        self.cola[self.contador]=fn
        self.tarea.emit(self.contador,{"op":op,"datos":kw})
    def recibir(self,k,r):
        fn=self.cola.pop(k,None)
        if fn:
            fn(r)
    def ahora(self,op,**kw):
        loop=QEventLoop()
        res={}
        def recibir(d):
            res.update(d)
            loop.quit()
        self.pedir(op,recibir,**kw)
        loop.exec_(QEventLoop.ExcludeUserInputEvents)
        if res.get("error"):
            raise Fallo(res["error"])
        return res
    def fin(self):
        # Never nest a Qt event loop inside closeEvent. Queue the last
        # operation behind outstanding requests and join the worker before
        # tearing down widgets. Ignore stale callbacks, not a failed close.
        if not self.cerrado:
            self.cerrado=True
            self.cola.clear()
            self.tarea.emit(0,{"op":"fin","datos":{}})
        return self.hilo.wait() and self.cierre==[True]

def seleccion_local(q,ev):
    """Usar los métodos locales de QLineEdit. En X11 la vía normal de teclas
    de selección también ofrece el texto como PRIMARY sin pulsar «Copiar»."""
    m=ev.matches
    k=QKeySequence
    if m(k.SelectAll):
        q.selectAll()
    elif m(k.SelectStartOfLine) or m(k.SelectStartOfBlock) or m(k.SelectStartOfDocument):
        q.home(True)
    elif m(k.SelectEndOfLine) or m(k.SelectEndOfBlock) or m(k.SelectEndOfDocument):
        q.end(True)
    elif m(k.SelectNextChar) or m(k.SelectPreviousChar):
        adelante=m(k.SelectNextChar)==(q.layoutDirection()==Qt.LeftToRight)
        q.cursorForward(True,1 if adelante else -1)
    elif m(k.SelectNextWord) or m(k.SelectPreviousWord):
        adelante=m(k.SelectNextWord)==(q.layoutDirection()==Qt.LeftToRight)
        (q.cursorWordForward if adelante else q.cursorWordBackward)(True)
    elif m(k.Undo) or m(k.Redo):
        if not q.isReadOnly():
            (q.undo if m(k.Undo) else q.redo)()
    elif m(k.DeleteEndOfLine) or m(k.DeleteCompleteLine):
        # La implementación ordinaria también copia antes de borrar.
        if not q.isReadOnly():
            if m(k.DeleteCompleteLine):
                q.selectAll()
            else:
                q.end(True)
            if q.hasSelectedText():
                q.del_()
    elif ev.key() in (Qt.Key_Direction_L,Qt.Key_Direction_R) or (
            ev.modifiers() & Qt.ControlModifier and ev.key() in (Qt.Key_Up,Qt.Key_Down)):
        pass
    else:
        return False
    ev.accept()
    return True

# Tamaño de la interfaz en esta sesión. Qt amplía texto, controles y dibujos con
# la nitidez de la pantalla. El factor del escritorio (Xft.dpi) llega por X11.
TAMANOS=(100,125,150,175,200,250,300)
_factor=1.0

def preparar_pantalla():
    """Antes de crear QApplication. No lee variables, archivos ni servicios."""
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

def _fijar(pantalla,pct):
    """Qt solo expone este factor en C++. La biblioteca es la incluida y anclada.
    La escala del escritorio puede cambiar con la ventana abierta. Se vuelve a leer."""
    global _factor
    f=C.CDLL("libQt5Gui.so.5",mode=os.RTLD_NOW|os.RTLD_NOLOAD)._ZN15QHighDpiScaling15setGlobalFactorEd
    f.argtypes,f.restype=[C.c_double],None
    nuevo=min(20.,max(.05,pct/100*_factor/max(.05,pantalla.devicePixelRatio())))
    f(nuevo)
    _factor=nuevo

def tamano(pantalla):
    """Porcentaje real en esa pantalla, con la escala del escritorio incluida."""
    return round(100*pantalla.devicePixelRatio())

def tamanos(pantalla):
    """Tamaños con los que la ventana mínima todavía cabe en la pantalla."""
    z,d=pantalla.availableGeometry(),pantalla.devicePixelRatio()
    return [k for k in TAMANOS if k==100 or MINIMO[0]*k<=100*z.width()*d+1 and (MINIMO[1]+30)*k<=100*z.height()*d+1]

def tamano_inicial(app):
    pantalla=app.primaryScreen()
    if pantalla is None:
        return
    propio=pantalla.devicePixelRatio()
    z=pantalla.availableGeometry()
    # Muchos escritorios no comunican su escala a X11. En una pantalla de 4K
    # sin ese dato, la letra de 13 píxeles no se puede leer.
    ideal=propio*100 if propio>=1.1 else 150 if min(z.width(),z.height())*propio>=1900 else 100
    _fijar(pantalla,min(tamanos(pantalla),key=lambda k:(abs(k-ideal),k)))

def cambiar_tamano(ventana,pct):
    """Recrear las ventanas nativas con otro factor. El contenido no cambia."""
    pantalla=ventana.screen()
    anterior=pantalla.devicePixelRatio()
    maxima=ventana.isMaximized()
    ancho,alto=ventana.width(),ventana.height()
    lugar=ventana.pos()-pantalla.geometry().topLeft()
    app=QApplication.instance()
    seguir=app.quitOnLastWindowClosed()
    app.setQuitOnLastWindowClosed(False)
    try:
        ventana.hide()
        for w in app.topLevelWindows():
            w.destroy()
        _fijar(pantalla,pct)
        if not maxima:
            z=anterior/pantalla.devicePixelRatio()
            ventana.resize(round(ancho*z),round(alto*z))
            # Mismo sitio, sin salir de la zona visible de la pantalla.
            a=pantalla.availableGeometry()
            p=pantalla.geometry().topLeft()+QPoint(round(lugar.x()*z),round(lugar.y()*z))
            ventana.move(max(a.left(),min(p.x(),a.right()-ventana.width())),
                         max(a.top(),min(p.y(),a.bottom()-ventana.height()-30)))
        ventana.showMaximized() if maxima else ventana.show()
        ventana.raise_()
        ventana.activateWindow()
    finally:
        app.setQuitOnLastWindowClosed(seguir)

def ajustar_ventana(obj):
    pantalla=obj.screen()
    if pantalla and not obj.isMaximized() and not obj.isFullScreen():
        disponible=pantalla.availableGeometry()
        ancho=max(obj.minimumWidth(),disponible.width()-24)
        alto=max(obj.minimumHeight(),disponible.height()-44)
        if obj.width()>ancho or obj.height()>alto:
            obj.resize(min(obj.width(),ancho),min(obj.height(),alto))
            obj.move(disponible.center()-obj.rect().center())

class SinPortapapeles(QObject):
    def eventFilter(self,obj,ev):
        if ev.type()==QEvent.Show and isinstance(obj,(QMainWindow,QDialog)) and obj.isWindow():
            ajustar_ventana(obj)
        if ev.type()==QEvent.KeyPress and (ev.matches(QKeySequence.Copy) or
                ev.matches(QKeySequence.Cut) or ev.matches(QKeySequence.Paste)):
            return True
        if ev.type() in (QEvent.MouseButtonPress,QEvent.MouseButtonRelease,
                          QEvent.MouseButtonDblClick) and ev.button()==Qt.MiddleButton:
            return True
        if isinstance(obj,QLineEdit):
            if ev.type()==QEvent.MouseButtonRelease and ev.button()==Qt.LeftButton and obj.hasSelectedText():
                return True
            if ev.type()==QEvent.KeyPress and seleccion_local(obj,ev):
                return True
        if ev.type() in (QEvent.DragEnter,QEvent.Drop,QEvent.ContextMenu):
            return True
        return False

def dialogo_error(padre,c):
    texto=tr(ERRORES.get(c,ERRORES["INTERNO"]))
    mensaje(padre,tr("Operación detenida"),texto+tr("\n\nCódigo ")+c)
