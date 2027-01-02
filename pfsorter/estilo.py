"""Componentes nativos. Se pintan sin archivos temporales ni servicios del escritorio."""
import sys
import os
import math
import re
import ctypes as C
from PyQt5.QtCore import (Qt,QSize,QSizeF,QPoint,QPointF,QRectF,QRect,QTimer,QEvent,QObject,
    QThread,pyqtSignal,pyqtSlot,QEventLoop,QItemSelectionModel)
from PyQt5.QtGui import (QColor,QFont,QPalette,QIcon,QPainter,QPen,QBrush,QPainterPath,QLinearGradient,
    QPixmap,QImage,QPolygonF,QKeySequence,QFontMetrics,QRegion,QTransform,QContextMenuEvent)
from PyQt5.QtWidgets import (QApplication,QWidget,QLabel,QLineEdit,QPushButton,QToolButton,
    QVBoxLayout,QHBoxLayout,QGridLayout,QFormLayout,QFrame,QMainWindow,QScrollArea,
    QDialog as _Dialogo,QMessageBox,QAbstractItemView,QSlider,QSplitter,QStackedWidget,
    QComboBox as _Combo,QCheckBox as _Casilla,QRadioButton,QSpinBox as _Entero,QDoubleSpinBox as _Decimal,
    QStyleOptionButton,QStyleOptionSpinBox,QStyleOptionViewItem,QTreeWidget,QTreeWidgetItem,
    QTableWidget,QTableWidgetItem,QGraphicsDropShadowEffect,QHeaderView,QListWidget,QListWidgetItem,
    QListView,QStyledItemDelegate,QStyle,QSizePolicy,QButtonGroup,QProgressBar,
    QShortcut,QMenu,QAbstractButton,QPlainTextEdit,QLayout,QDialogButtonBox,QCompleter)
from base import ERRORES,Fallo,codigo,mostrar,detalle_prueba,pedir
from rutas import partes
from idioma import tr,nombre_categoria,en_ingles,elegir_idioma,decimal,porcentaje
from paleta import color,tema,tema_claro,hoja,OSCURO,CLARO,NEGRO
from simbolos import pintar,icono as dibujo_icono
from emblema import TRAZOS
from puntero import vestir

# These errors invalidate a page even when it came from an asynchronous
# thumbnail, comparison, or video request. Never retain the previous image.
REVOCAR_VISTA=frozenset(("CAMBIO","EXCLUSION_CAMBIADA","CERRADO","PROTECCION",
                        "EXCLUIDA","INTERCAMBIO","PERFIL","MONTAJE"))

PAL="""
* { font-family:"Inter","DejaVu Sans"; font-size:14px; color:@texto; outline:0; }
QWidget { background:transparent; }
QMainWindow, QDialog { background:transparent; }
QWidget#fondo { background:@ventana; border:1px solid @borde; border-radius:14px; }
QWidget#fondo[lleno="true"] { border-color:@ventana; border-radius:0; }
QFrame, QLabel { border:0; }
QLabel#h1 { font-size:27px; font-weight:800; }
QLabel#h2 { font-size:19px; font-weight:bold; }
QLabel#h3 { font-size:14px; font-weight:bold; }
QLabel#barra { font-size:16px; font-weight:bold; }
QLabel#texto { color:@tenue; }
QLabel#menor { color:@tenue; font-size:12px; }
QLabel#verde { color:@exito; font-size:12px; font-weight:bold; }
QLabel#ambar { color:@aviso; font-size:12px; }
QLabel#ceja { color:@tenue; font-size:12px; font-weight:bold; }
QLabel#numero { font-size:19px; font-weight:bold; }
QLabel#cuidado { background:@banda_aviso; border-radius:9px; padding:9px 13px; font-size:12px; }
QFrame#rail { background:@lateral; border-right:1px solid @borde; border-top-left-radius:13px; border-bottom-left-radius:13px; }
QFrame#rail[lleno="true"] { border-radius:0; }
QFrame#panel, QFrame#borde { background:@tarjeta; border:1px solid @borde; border-radius:12px; }
QDialog QFrame#panel, QDialog QFrame#borde { background:@tarjeta_dialogo; }
QFrame#menu, QFrame#flotante { background:@emergente; border:1px solid @borde; border-radius:15px; }
QMenu { background:@emergente; border:1px solid @borde; border-radius:12px; padding:6px; }
QMenu::item { padding:9px 18px; border-radius:8px; }
QMenu::item:selected { background:@encima; }
QMenu::item:disabled { color:@tenue; }
QMenu::separator { height:1px; background:@borde; margin:5px 8px; }
QFrame#charla { background:@lateral; border-left:1px solid @borde; border-bottom-right-radius:13px; }
QFrame#charla[lleno="true"] { border-radius:0; }
QLabel#respuesta, QLabel#pensando { background:@tarjeta; border-radius:14px; border-bottom-left-radius:5px; padding:9px 13px; }
QLabel#pensando { color:@tenue; }
QLabel#dicho { background:@acento_fondo; color:@sobre_color; border-radius:14px; border-bottom-right-radius:5px; padding:9px 13px; }
QPlainTextEdit#peticion { background:@control; border:2px solid transparent; border-radius:12px; padding:6px 8px; }
QPlainTextEdit#peticion:focus { border-color:@foco; }
QFrame#fichaFoto { background:@tarjeta; border-radius:12px; }
QFrame#sugerencia { background:@banda_info; border-radius:12px; }
QLabel#tecla { background:@control; border-bottom:2px solid @borde; border-radius:6px; padding:2px 8px; font-size:12px; font-weight:bold; }
QFrame#linea { background:@borde; min-height:1px; max-height:1px; }
QDialog QFrame#linea { background:@control; }
QPushButton { background:@control; border:2px solid transparent; border-radius:9px;
     padding:5px 15px; min-height:20px; font-weight:bold; }
QPushButton:hover { background:@control_encima; }
QPushButton:pressed, QPushButton:checked { background:@control_pulsado; }
QPushButton:focus { border-color:@foco; }
QPushButton[raton="true"]:focus, QToolButton[raton="true"]:focus { border-color:transparent; }
QPushButton:disabled { color:@inactivo; }
QPushButton#primario { background:@acento_fondo; color:@sobre_color; }
QPushButton#primario:hover { background:@acento_encima; }
QPushButton#primario:pressed { background:@acento_pulsado; }
QPushButton#primario:disabled { background:@control; color:@inactivo; }
QPushButton#pildora { background:@acento_fondo; color:@sobre_color; border-radius:22px; min-height:30px; padding:5px 34px; }
QPushButton#pildora:hover { background:@acento_encima; }
QPushButton#pildora:pressed { background:@acento_pulsado; }
QPushButton#pildora:disabled { background:@control; color:@inactivo; }
QPushButton#plano, QPushButton#liga { background:transparent; padding:5px 8px; }
QPushButton#liga { color:@acento; }
QPushButton#liga:disabled { color:@inactivo; }
QPushButton#plano:hover, QPushButton#liga:hover { background:@encima; }
QPushButton#plano:pressed, QPushButton#plano:checked, QPushButton#liga:pressed { background:@pulsado; }
QPushButton#nav, QPushButton#fila { background:transparent; text-align:left; padding:7px 10px; font-weight:normal; }
QPushButton#nav:hover, QPushButton#fila:hover { background:@encima; }
QPushButton#nav:checked { background:@elegido; font-weight:bold; }
QPushButton#nav:checked:hover { background:@elegido_encima; }
QPushButton#nav:pressed, QPushButton#fila:pressed { background:@pulsado; }
QPushButton#enlace { background:transparent; min-height:50px; padding:0; border-radius:12px; }
QPushButton#enlace:hover { background:@encima; }
QPushButton#enlace:pressed { background:@pulsado; }
QPushButton#paso { background:transparent; border-radius:11px; padding:0; }
QPushButton#paso:hover { background:@encima; }
QPushButton#paso:pressed { background:@pulsado; }
QFrame#tramos { background:@control; border-radius:10px; }
QPushButton#tramo { background:transparent; border:2px solid transparent; border-radius:7px; padding:2px 12px; min-height:20px; font-weight:normal; }
QPushButton#tramo:hover { background:@encima; }
QPushButton#tramo:checked { background:@tramo; }
QPushButton#tramo:focus { border-color:@foco; }
QLabel#version { background:@control; color:@acento; border-radius:12px; padding:3px 14px; font-weight:bold; }
QPushButton#ficha { border-radius:15px; min-height:22px; padding:2px 14px; font-weight:normal; }
QPushButton#ficha:checked { background:@acento_fondo; color:@sobre_color; }
QPushButton#alerta { background:@peligro_fondo; color:@sobre_color; }
QPushButton#alerta:hover { background:@peligro_encima; }
QPushButton[redondo="true"], QPushButton#plano[redondo="true"] { border-radius:8px; padding:0;
     min-width:26px; max-width:26px; min-height:26px; max-height:26px; }
QPushButton[redondo="grande"], QPushButton#plano[redondo="grande"] { border-radius:20px; padding:0;
     min-width:36px; max-width:36px; min-height:36px; max-height:36px; }
QLineEdit,QComboBox,QSpinBox,QDoubleSpinBox,QPlainTextEdit {
   background:@control; border:2px solid transparent; border-radius:9px;
   selection-background-color:@acento_fondo; selection-color:@sobre_color; padding:5px 9px; min-height:20px; }
QLineEdit { min-height:22px; }
QPlainTextEdit { background:@vista; border:1px solid @borde; }
QLineEdit:hover, QComboBox:hover { background:@control_encima; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QPlainTextEdit:focus { border-color:@foco; }
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled { color:@inactivo; }
QComboBox::drop-down { border:0; width:22px; }
QComboBox::down-arrow { image:none; width:0; height:0; }
QComboBox QAbstractItemView { background:@emergente; border:1px solid @borde; border-radius:9px; padding:4px; }
QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::down-button {
    background:transparent; width:20px; border:none; }
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow, QSpinBox::down-arrow, QDoubleSpinBox::down-arrow { image:none; width:0; height:0; }
QAbstractItemView { border:1px solid @borde; background:@vista; border-radius:12px; alternate-background-color:@ventana;
   selection-background-color:@marcado; selection-color:@texto; padding:4px; }
QTreeView { show-decoration-selected:0; }
QAbstractItemView:focus { border-color:@foco; }
QListView::item, QTreeView::item { min-height:28px; padding:3px; border-radius:6px; }
QListView::item:hover, QTreeView::item:hover { background:@encima; }
QTreeWidget#arbol::indicator { width:16px; height:16px; }
QTreeView::item:selected, QTableView::item:selected, QListView::item:selected { background:@marcado; color:@texto; }
QTableView { gridline-color:@borde; }
QTableView#tarjeta { background:@tarjeta_dialogo; padding:0; }
QTableView#tarjeta::item { padding:0 10px; border-bottom:1px solid @control; }
QHeaderView { background:transparent; border:0; border-radius:0; padding:0; }
QHeaderView::section { border:0; border-bottom:1px solid @borde; padding:8px 13px; background:transparent; color:@tenue; font-weight:bold; font-size:12px; }
QTableCornerButton::section { background:@vista; border:0; }
QListWidget#miniaturas, QListWidget#carpetas { background:transparent; border:0; padding:0; border-radius:0; }
QListWidget#miniaturas::item, QListWidget#carpetas::item { background:transparent; padding:0; }
QListWidget#tarjeta { background:@tarjeta; border:1px solid @borde; border-radius:12px; padding:0; }
QDialog QListWidget#tarjeta { background:@tarjeta_dialogo; }
QListWidget#tarjeta::item { background:transparent; border-radius:0; padding:0; }
QListWidget#sueltas { background:@tarjeta_dialogo; padding:6px; }
QListWidget#sueltas::item { padding:3px 8px; border-radius:8px; }
QListWidget#tarjeta::item:hover { background:@encima; }
QListWidget#tarjeta::item:selected { background:@marcado; }
QFrame#tostada { background:@burbuja; border-radius:19px; }
QFrame#tostada QLabel { color:@sobre_color; font-weight:bold; }
QFrame#tostada QPushButton { background:@sobre_burbuja; color:@sobre_color; border-radius:13px; padding:1px 12px; }
QFrame#tostada QPushButton:hover { background:@sobre_burbuja_encima; }
QCheckBox { spacing:10px; padding:2px; }
QCheckBox:disabled { color:@inactivo; }
QCheckBox::indicator { width:16px; height:16px; border:2px solid @borde_control; border-radius:6px; }
QCheckBox::indicator:hover { border-color:@texto; }
QCheckBox::indicator:checked { background:@acento_fondo; border-color:@acento_fondo; }
QCheckBox::indicator:disabled { border-color:@borde; background:transparent; }
QCheckBox::indicator:focus { border-color:@foco; }
QRadioButton { spacing:0px; padding:2px; }
QRadioButton::indicator { width:16px; height:16px; border:2px solid @borde_control; border-radius:10px; }
QRadioButton::indicator:hover { border-color:@texto; }
QRadioButton::indicator:checked { width:8px; height:8px; border:6px solid @acento_fondo; background:#ffffff; }
QRadioButton::indicator:focus { border-color:@foco; }
QScrollArea { background:transparent; border:0; }
QScrollArea#visor { background:@visor; border-radius:12px; }
QScrollArea#visor QLabel { color:@sobre_color; }
QScrollBar { background:transparent; border:0; }
QScrollBar:vertical { width:12px; margin:0; }
QScrollBar:horizontal { height:12px; margin:0; }
QScrollBar::handle { background:@asa; border-radius:3px; }
QScrollBar::handle:vertical { min-height:44px; margin:3px 3px 3px 3px; }
QScrollBar::handle:horizontal { min-width:44px; margin:3px 3px 3px 3px; }
QScrollBar::handle:hover, QScrollBar::handle:pressed { background:@asa_encima; border-radius:4px; }
QScrollBar::handle:vertical:hover, QScrollBar::handle:vertical:pressed { margin:3px 2px; }
QScrollBar::handle:horizontal:hover, QScrollBar::handle:horizontal:pressed { margin:2px 3px; }
QScrollBar::add-line, QScrollBar::sub-line { width:0;height:0; }
QScrollBar::add-page, QScrollBar::sub-page { background:transparent; }
QToolButton { background:@tarjeta; border:1px solid @borde; border-radius:12px; padding:6px; }
QToolButton:hover { background:@control_encima; }
QToolButton:focus { border-color:@foco; }
QProgressBar { background:@carril; border:0; border-radius:4px; min-height:8px; max-height:8px; }
QProgressBar::chunk { background:@acento_fondo; border-radius:4px; }
QSlider { min-height:20px; }
QSlider::groove:horizontal { height:4px; border-radius:2px; background:@carril; }
QSlider::sub-page:horizontal { background:@acento_fondo; border-radius:2px; }
QSlider::handle:horizontal { background:#ffffff; border:1px solid @borde_control; width:16px; margin:-7px 0; border-radius:9px; }
QToolTip { background:@burbuja; color:@sobre_color; padding:3px 6px; border:0; border-radius:10px; }
"""

MINIMO=(984,665)
ESTRECHA=880        # Media pantalla de 1920 puntos con los márgenes de un mosaico.

def tinta(nombre):
    return QColor(*color(nombre))

def aplicar_tema(nuevo):
    app=QApplication.instance()
    estilo=hoja(PAL,nuevo)
    paleta=app.style().standardPalette()
    # Fusion obtains input placeholders, disabled text and popup colors from
    # the palette. The same tone is used in the hand-painted gallery.
    for rol,c in ((QPalette.Base,"vista"),(QPalette.Window,"ventana"),
           (QPalette.Button,"emergente"),(QPalette.WindowText,"texto"),
           (QPalette.Text,"texto"),(QPalette.ButtonText,"texto"),
           (QPalette.Highlight,"acento_fondo"),(QPalette.HighlightedText,"sobre_color"),
           (QPalette.PlaceholderText,"tenue"),(QPalette.AlternateBase,"ventana")):
        paleta.setColor(rol,tinta(c))
    app.setPalette(paleta)
    app.setStyleSheet(estilo)
    for w in app.allWidgets():
        if isinstance(w,QPushButton) and w.property("simbolo"):
            colorear(w)

def _flecha(p,x,y,arriba=False):
    a=1 if arriba else -1
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(tinta("tenue"),1.8,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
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
            p.setPen(QPen(tinta("sobre_color" if self.isEnabled() else "inactivo"),2.2,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
            p.drawPolyline(QPolygonF([QPointF(x-4,y),QPointF(x-1,y+3),QPointF(x+5,y-4)]))
            p.end()

class Asa(QWidget):
    """Borde invisible para cambiar el tamaño de una ventana sin marco."""
    def __init__(self,ventana,lados):
        super().__init__(ventana)
        self.lados=lados
        derecha,abajo=bool(lados&Qt.RightEdge),bool(lados&Qt.BottomEdge)
        izquierda,arriba=bool(lados&Qt.LeftEdge),bool(lados&Qt.TopEdge)
        self.h,self.v=(1 if derecha else -1 if izquierda else 0),(1 if abajo else -1 if arriba else 0)
        self.setCursor(Qt.SizeHorCursor if not self.v else Qt.SizeVerCursor if not self.h else
                       Qt.SizeFDiagCursor if self.h==self.v else Qt.SizeBDiagCursor)
    def colocar(self,w,h,n=5,esquina=12):
        ancho,alto=(esquina if self.v else n) if self.h else w-2*esquina,(esquina if self.h else n) if self.v else h-2*esquina
        self.setGeometry(0 if self.h<0 else w-ancho if self.h else esquina,0 if self.v<0 else h-alto if self.v else esquina,ancho,alto)
        if self.h and self.v:
            # Solo el filo de la esquina, para no tapar los botones.
            dentro=QRect(0 if self.h>0 else n,0 if self.v>0 else n,ancho-n,alto-n)
            self.setMask(QRegion(0,0,ancho,alto)-QRegion(dentro))
    def mousePressEvent(self,ev):
        if ev.button()==Qt.LeftButton:
            self.window().windowHandle().startSystemResize(self.lados)

class Marco:
    """Una sola cabecera, como en las aplicaciones de GNOME.

    The window has no title bar of its own manager. The desktop still moves,
    resizes and tiles it, through the standard requests in Qt.
    """
    CABECERA=10000
    def enmarcar(self,tipo):
        self.setWindowFlags(tipo|Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.agarre=None
        self.asas=[Asa(self,Qt.Edges(k)) for k in (Qt.TopEdge,Qt.BottomEdge,Qt.LeftEdge,Qt.RightEdge,Qt.TopEdge|Qt.LeftEdge,
                   Qt.TopEdge|Qt.RightEdge,Qt.BottomEdge|Qt.LeftEdge,Qt.BottomEdge|Qt.RightEdge)]
    def lleno(self):
        return bool(self.windowState()&(Qt.WindowMaximized|Qt.WindowFullScreen))
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        libre=not self.lleno() and self.minimumSize()!=self.maximumSize()
        for a in self.asas:
            a.setVisible(libre)
            a.colocar(self.width(),self.height())
            a.raise_()
    def mousePressEvent(self,ev):
        self.agarre=ev.globalPos() if ev.button()==Qt.LeftButton and self.mapFromGlobal(ev.globalPos()).y()<self.CABECERA else None
    def mouseMoveEvent(self,ev):
        if self.agarre is not None and ev.buttons()&Qt.LeftButton and \
                (ev.globalPos()-self.agarre).manhattanLength()>=QApplication.startDragDistance():
            self.agarre=None
            self.windowHandle().startSystemMove()
    def mouseReleaseEvent(self,ev):
        self.agarre=None

class Velo(QWidget):
    """Oscurece la ventana que espera detrás de un diálogo."""
    def paintEvent(self,ev):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0,0,0,96))
        r=0 if self.window().windowState()&(Qt.WindowMaximized|Qt.WindowFullScreen) else 14
        p.drawRoundedRect(self.rect(),r,r)
        p.end()

class QDialog(Marco,_Dialogo):
    def __init__(self,*a):
        super().__init__(*a)
        self.velo=None
        self.enmarcar(Qt.Dialog)
    def paintEvent(self,ev):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(tinta("borde"),1))
        p.setBrush(tinta("dialogo"))
        r=0 if self.lleno() else 15
        p.drawRoundedRect(QRectF(self.rect()).adjusted(.5,.5,-.5,-.5),r,r)
        p.end()
    def showEvent(self,ev):
        super().showEvent(ev)
        detras=self.parentWidget().window() if self.parentWidget() else None
        if detras is not None and self.velo is None and detras.isVisible():
            self.velo=Velo(detras)
            self.velo.setGeometry(detras.rect())
            self.velo.show()
            self.velo.raise_()
    def hideEvent(self,ev):
        if self.velo is not None:
            self.velo.hide()
            self.velo.deleteLater()
            self.velo=None
        super().hideEvent(ev)

class BotonVentana(QAbstractButton):
    """Minimizar, maximizar y cerrar, redondos y discretos."""
    def __init__(self,que,ayuda,funcion):
        super().__init__()
        self.que=que
        self.setFixedSize(24,24)
        self.setAccessibleName(ayuda)
        self.setFocusPolicy(Qt.NoFocus)
        self.clicked.connect(lambda:funcion())
    def enterEvent(self,ev):
        self.update()
    leaveEvent=enterEvent
    def paintEvent(self,ev):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(tinta("control_pulsado" if self.isDown() else "control_encima" if self.underMouse() else "control"))
        p.drawEllipse(self.rect())
        p.setBrush(Qt.NoBrush)
        if self.hasFocus() and not self.property("raton"):
            p.setPen(QPen(tinta("foco"),2))
            p.drawEllipse(QRectF(self.rect()).adjusted(1,1,-1,-1))
        p.setPen(QPen(tinta("texto"),1.8,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        if self.que=="cerrar":
            p.drawLine(QPointF(8.5,8.5),QPointF(15.5,15.5))
            p.drawLine(QPointF(15.5,8.5),QPointF(8.5,15.5))
        elif self.que=="minimizar":
            p.drawLine(QPointF(8.5,15.5),QPointF(15.5,15.5))
        elif self.window().isMaximized():
            p.drawRect(QRectF(9.5,9.5,5,5))
        else:
            p.drawRect(QRectF(8.5,8.5,7,7))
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
    # Inter es la base de la letra de GNOME. DejaVu cubre los signos que le falten.
    f=QFont()
    f.setFamilies(["Inter","DejaVu Sans"])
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

class Cifras(QLabel):
    """Una línea en la que todas las cifras ocupan lo mismo. Así no se mueve al cambiar."""
    def __init__(self,estilo="texto",lado=Qt.AlignLeft):
        super().__init__()
        self.setTextFormat(Qt.PlainText)
        self.setObjectName(estilo)
        self.setAlignment(lado|Qt.AlignVCenter)
    def medidas(self):
        m=self.fontMetrics()
        cifra=max(m.horizontalAdvance(c) for c in "0123456789")
        # Los trozos sin cifras se miden y se dibujan enteros.
        return [(t,cifra if t.isdecimal() else m.horizontalAdvance(t)) for t in re.findall(r"\d|\D+",self.text())]
    def sizeHint(self):
        return QSize(sum(a for _,a in self.medidas())+2,self.fontMetrics().height())
    def minimumSizeHint(self):
        return self.sizeHint()
    def paintEvent(self,ev):
        p=QPainter(self)
        p.setPen(self.palette().color(self.foregroundRole()))
        partes=self.medidas()
        r=self.contentsRect()
        x=r.x()+(max(0,r.width()-sum(a for _,a in partes))//2 if self.alignment()&Qt.AlignHCenter else 0)
        for t,a in partes:
            p.drawText(QRect(x,r.y(),a,r.height()),Qt.AlignVCenter|Qt.TextDontClip|(Qt.AlignHCenter if t.isdecimal() else Qt.AlignLeft),t)
            x+=a
        p.end()

def colorear(b):
    blanco=b.objectName() in ("primario","pildora","alerta")
    b.setIcon(dibujo_icono(b.property("simbolo"),tinta("sobre_color" if blanco else "texto")))

def simbolo(b,nombre,ayuda=""):
    """Icono de un botón. The accessible name replaces the missing text."""
    b.setProperty("simbolo",nombre)
    if not b.text():
        b.setProperty("redondo","true")
    b.setIconSize(QSize(16,16))
    if ayuda:
        b.setToolTip(ayuda)
        b.setAccessibleName(ayuda)
    colorear(b)
    return b

def boton(texto,funcion=None,estilo="",nombre=""):
    b=QPushButton(texto)
    b.setObjectName(estilo)
    if nombre:
        b.setProperty("qa",nombre)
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
            (layout.addLayout if isinstance(i[0],QLayout) else layout.addWidget)(*i)
        elif i is not None:
            layout.addWidget(i)
    return layout

class Renglones(QLayout):
    """Botones en fila que pasan al renglón siguiente cuando no caben.

    El primero ocupa el hueco que sobra en el suyo. Los ocultos no cuentan."""
    def __init__(self,widgets,espacio=6):
        super().__init__()
        self.piezas=[]
        self.setSpacing(espacio)
        for w in widgets:
            self.addWidget(w)
    def addItem(self,i):
        self.piezas.append(i)
    def count(self):
        return len(self.piezas)
    def itemAt(self,i):
        return self.piezas[i] if 0<=i<len(self.piezas) else None
    def takeAt(self,i):
        return self.piezas.pop(i) if 0<=i<len(self.piezas) else None
    def expandingDirections(self):
        return Qt.Orientations(Qt.Horizontal)
    def hasHeightForWidth(self):
        return True
    def heightForWidth(self,ancho):
        return self.colocar(QRect(0,0,ancho,0),False)
    def setGeometry(self,r):
        super().setGeometry(r)
        self.colocar(r,True)
    def sizeHint(self):
        v=[i.sizeHint() for i in self.piezas if not i.isEmpty()]
        m=self.contentsMargins()
        return QSize(sum(s.width() for s in v)+self.spacing()*max(0,len(v)-1)+m.left()+m.right(),
                     max((s.height() for s in v),default=0)+m.top()+m.bottom())
    def minimumSize(self):
        v=[i.sizeHint() for i in self.piezas if not i.isEmpty()]
        m=self.contentsMargins()
        return QSize(max((s.width() for s in v),default=0)+m.left()+m.right(),
                     max((s.height() for s in v),default=0)+m.top()+m.bottom())
    def colocar(self,r,mover):
        m,e=self.contentsMargins(),self.spacing()
        ancho=r.width()-m.left()-m.right()
        lineas=[[]]
        usado=0
        for i in self.piezas:
            if i.isEmpty():
                continue
            s=i.sizeHint()
            if lineas[-1] and usado+e+s.width()>ancho:
                lineas.append([])
                usado=0
            usado+=s.width()+(e if lineas[-1] else 0)
            lineas[-1].append((i,s))
        y=r.y()+m.top()
        for linea in lineas:
            alto=max((s.height() for _,s in linea),default=0)
            libre=ancho-sum(s.width() for _,s in linea)-e*max(0,len(linea)-1)
            x=r.x()+m.left()
            for n,(i,s) in enumerate(linea):
                w=min(s.width(),ancho)
                if n==0 and i is self.piezas[0]:
                    w+=max(0,libre)
                if mover:
                    i.setGeometry(QRect(x,y+(alto-s.height())//2,w,s.height()))
                x+=w+e
            y+=alto+e
        return y-e-r.y()+m.bottom()

def fila(*args,espacio=9):
    return caja(args,True,espacio=espacio)

def columna(*args,espacio=10):
    return caja(args,espacio=espacio)

def columna_en(*items,espacio=5):
    w=QWidget()
    w.setLayout(columna(*items,espacio=espacio))
    return w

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
    return tr("Escribe la ruta completa, desde la primera /. No puede llevar // ni .. dentro.")

def opciones(textos):
    w=QComboBox()
    w.setMaxVisibleItems(16)
    w.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    w.setMinimumContentsLength(min(18,max([9]+[len(tr(str(i[0] if isinstance(i,(tuple,list)) else i))) for i in textos])))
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

class Cabecera(QWidget):
    """Como en los diálogos de GNOME: cancelar a un lado, el título en el centro y lo principal al otro."""
    def __init__(self,titulo="",izquierda=(),derecha=(),detalle=""):
        super().__init__()
        self.entero=titulo
        self.titulo=etiqueta(titulo,"barra")
        self.detalle=etiqueta(detalle,"menor")
        for w in (self.titulo,self.detalle):
            w.setAlignment(Qt.AlignCenter)
            w.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        self.detalle.setVisible(bool(detalle))
        self.lados=[QWidget(),QWidget()]
        self.lados[0].setLayout(caja([*izquierda,1],True,espacio=8))
        self.lados[1].setLayout(caja([1,*derecha],True,espacio=8))
        self.setLayout(fila(self.lados[0],(caja([1,self.titulo,self.detalle,1],espacio=0),1),self.lados[1],espacio=10))
        self.layout().setContentsMargins(10,0,10,0)
        self.setFixedHeight(54)
    def titular(self,titulo):
        self.entero=titulo
        self.repartir()
    def event(self,ev):
        r=super().event(ev)
        if ev.type() in (QEvent.LayoutRequest,QEvent.Resize,QEvent.Show,QEvent.StyleChange):
            self.repartir()
        return r
    def repartir(self):
        """Los dos lados miden lo mismo, para que el centro sea el de la ventana. Si no cabe, cada uno lo suyo."""
        a=[w.layout().sizeHint().width() for w in self.lados]
        m=self.titulo.fontMetrics()
        libre=self.width()-40
        anchos=[max(a)]*2 if 2*max(a)+m.horizontalAdvance(self.entero)+2<=libre else a
        for w,x in zip(self.lados,anchos):
            if w.minimumWidth()!=x or w.maximumWidth()!=x:
                w.setFixedWidth(x)
        self.titulo.setText(m.elidedText(self.entero,Qt.ElideMiddle,max(0,libre-sum(anchos))))

def montar(d,cabecera,*piezas,espacio=14,margen=24):
    """El cuerpo de un diálogo debajo de su cabecera."""
    dentro=caja(piezas,espacio=espacio)
    dentro.setContentsMargins(margen,6,margen,margen)
    d.setLayout(caja([cabecera,(dentro,1)],espacio=0))
    d.layout().setContentsMargins(1,1,1,1)

def cierre(d):
    """La cruz redonda de las ventanas en las que no hay nada que aceptar."""
    b=BotonVentana("cerrar",tr("Cerrar"),d.accept)
    b.setFocusPolicy(Qt.TabFocus)
    return b

def aviso(padre,titulo,texto,botones=None,seguro=False,peligro=False):
    """Aviso corto, centrado y con los botones a todo lo ancho.

    Devuelve el número del botón pulsado, desde 1, o 0 si se cierra sin pulsar."""
    if botones is None:
        botones=(tr("Entendido"),)
    d=QDialog(padre)
    d.setWindowTitle("Penguin Frame Sorter")
    b=[]
    for i,s in enumerate(botones):
        b.append(boton(s,lambda i=i:d.done(i+1),("alerta" if peligro else "primario") if i==len(botones)-1 else ""))
        b[-1].setMinimumHeight(38)
    corto=len(texto)<=320
    t=etiqueta(texto,"texto",True)
    t.setTextInteractionFlags(Qt.NoTextInteraction)
    h=etiqueta(titulo,"h2",True)
    h.setAlignment(Qt.AlignCenter)
    if corto:
        t.setAlignment(Qt.AlignHCenter|Qt.AlignTop)
    acciones=fila(*((k,1) for k in b),espacio=12)
    d.setLayout(caja([h,(t,1),acciones],margen=24,espacio=14))
    ancho=420 if corto else 520
    for w in d.findChildren(QWidget):
        w.ensurePolished()
    d.setFixedSize(ancho,d.layout().totalHeightForWidth(ancho))
    b[0 if seguro else -1].setFocus()
    return d.exec_()

def mensaje(padre,titulo,texto,botones=None,seguro=False,peligro=False):
    """Verdadero solo si se pulsa el botón principal, que es el último."""
    return aviso(padre,titulo,texto,botones,seguro,peligro)==len(botones or (0,))

def confirmar(padre,titulo,texto,si=None,no=None,peligro=False):
    """Pregunta antes de seguir. En rojo solo lo que no tiene vuelta atrás."""
    return mensaje(padre,titulo,texto,(no or tr("Cancelar"),si or tr("Continuar")),True,peligro)

def imagen_rgb(z):
    w,h=z["w"],z["h"]
    b=bytes(z["_bin"])
    if w<1 or h<1 or w*h*3!=len(b):
        return QPixmap()
    return QPixmap.fromImage(QImage(b,w,h,w*3,QImage.Format_RGB888).copy())

def encajar(pix,tam,w):
    """Ajustar una muestra a los píxeles reales de la ventana, sin emborronarla."""
    d=w.devicePixelRatioF()
    # Con decimales. Redondear dos veces perdía un píxel en escalas como 165 %.
    z=pix.scaled((QSizeF(tam)*d).toSize(),Qt.KeepAspectRatio,Qt.SmoothTransformation)
    z.setDevicePixelRatio(d)
    return z

def _pintura(color,zona):
    """Color liso o degradado vertical, con transparencia opcional al final."""
    def tono(s):
        c=QColor(s[:7])
        c.setAlpha(int(s[7:] or "FF",16))
        return c
    if isinstance(color,str):
        return QBrush(tono(color))
    g=QLinearGradient(0,zona.top(),0,zona.bottom())
    g.setColorAt(0,tono(color[0]))
    g.setColorAt(1,tono(color[1]))
    return QBrush(g)

def icono_pfsorter(t=64,detalle=1):
    """Render the built-in paths directly. No image decoder or filesystem access."""
    lienzo=QPixmap(round(t*detalle),round(t*detalle))
    lienzo.setDevicePixelRatio(detalle)
    lienzo.fill(Qt.transparent)
    p=QPainter(lienzo)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(t/512,t/512)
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
        p.fillPath(trazo,_pintura(color,trazo.boundingRect()))
    p.end()
    return lienzo

def icono_ventanas():
    icono=QIcon()
    for lado in (16,20,24,32,40,48,64,96,128,256):
        icono.addPixmap(icono_pfsorter(lado))
    return icono

class Dibujo(QWidget):
    """Símbolo grande de una página de estado."""
    def __init__(self,nombre,lado=80,tono="tenue"):
        super().__init__()
        self.nombre,self.tono=nombre,tono
        self.vuelto=False
        self.setFixedSize(lado,lado)
    def paintEvent(self,e):
        p=QPainter(self)
        if self.vuelto:
            p.translate(self.width(),self.height())
            p.rotate(180)
        pintar(p,self.nombre,self.rect(),tinta(self.tono))
        p.end()

def renglon(titulo,detalle="",derecha=None,izquierda="",izq=None):
    """Una línea de una lista, con explicación debajo y un control a la derecha."""
    textos=[titulo if isinstance(titulo,QWidget) else etiqueta(titulo,"h3",True)]
    if detalle!="":
        textos.append(detalle if isinstance(detalle,QWidget) else etiqueta(detalle,"menor",True))
    w=QWidget()
    piezas=[Dibujo(izquierda,20,"texto") if izquierda else izq,(QWidget(),1),derecha]
    piezas[1][0].setLayout(columna(*textos,espacio=2))
    w.setLayout(caja(piezas,True,espacio=12))
    w.layout().setContentsMargins(14,10,12,10)
    w.setMinimumHeight(60 if detalle!="" else 48)
    return w

def lista(*renglones,estilo="panel"):
    """Tarjeta con renglones separados por una línea."""
    piezas=[]
    for r in renglones:
        if r is not None:
            piezas+=[linea(),r] if piezas else [r]
    return panel(*piezas,estilo=estilo,margen=0,espacio=0)

class Tostada(QFrame):
    """Aviso breve sobre la ventana, con un botón si se puede hacer algo. Se va solo."""
    def __init__(self,padre):
        super().__init__(padre)
        self.setObjectName("tostada")
        self.texto=etiqueta("","aviso")
        self.hacer=None
        self.boton=boton("",self.pulsar)
        self.boton.setFocusPolicy(Qt.NoFocus)
        self.setLayout(fila(self.texto,self.boton,espacio=14))
        self.apagar=QTimer(self)
        self.apagar.setSingleShot(True)
        self.apagar.timeout.connect(self.hide)
        self.hide()
    def pulsar(self):
        hacer,self.hacer=self.hacer,None
        self.hide()
        if hacer:
            hacer()
    def decir(self,texto,accion=None):
        """La acción es (rótulo, función)."""
        self.hacer=accion[1] if accion else None
        self.texto.setText(texto)
        self.boton.setText(accion[0] if accion else "")
        self.boton.setVisible(bool(accion))
        self.layout().setContentsMargins(18,7,8 if accion else 18,7)
        # Solo un botón se lleva el clic. Lo demás pasa a lo que hay debajo.
        self.setAttribute(Qt.WA_TransparentForMouseEvents,not accion)
        self.ensurePolished()
        self.layout().activate()
        self.resize(self.sizeHint().expandedTo(QSize(0,38)))
        self.show()
        self.raise_()
        self.apagar.start(6500 if accion else 3200)

def centrado(*items,ancho=600,espacio=15):
    """Columna estrecha en el centro de la página."""
    w=QWidget()
    w.setLayout(caja(items,espacio=espacio))
    w.setMaximumWidth(ancho)
    w.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Preferred)
    return fila(1,(w,1000),1,espacio=0)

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

# Tamaño de la interfaz. El 100 % es el que corresponde a cada pantalla según la
# escala del escritorio, también si es personalizada. La persona lo hace más
# grande o más pequeño a partir de ahí. Qt amplía texto, controles y dibujos con
# la nitidez de la pantalla. El factor del escritorio (Xft.dpi) llega por X11.
AUMENTOS=(50,65,80,90,100,110,125,150,175,200)
_factor=1.0
_aumento=100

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
    """Píxeles reales por cada cien de la interfaz, con la escala del escritorio incluida."""
    return round(100*pantalla.devicePixelRatio())

def cabida(pantalla):
    """El mayor tamaño real con el que la ventana mínima cabe en la pantalla."""
    z,d=pantalla.availableGeometry(),pantalla.devicePixelRatio()
    return max(100,int(min((100*z.width()*d+1)/MINIMO[0],(100*z.height()*d+1)/(MINIMO[1]+30))))

def aumentos(pantalla):
    """Porcentajes que se pueden elegir. Nunca tan grandes que no quepan ni ilegibles."""
    base,tope=ideal(pantalla),cabida(pantalla)
    return [k for k in AUMENTOS if k==100 or 80<=base*k/100<=tope]

def aumento(pantalla):
    """El porcentaje en uso. Si en esta pantalla no cabe el elegido, el más cercano."""
    return min(aumentos(pantalla),key=lambda k:(abs(k-_aumento),k))

def elegir_aumento(k):
    global _aumento
    _aumento=k if k in AUMENTOS else 100

def objetivo(pantalla):
    """El tamaño real que toca en esa pantalla."""
    return round(ideal(pantalla)*aumento(pantalla)/100)

def tamano_inicial(app,elegido=100):
    """Seguir la pantalla y el porcentaje que la persona dejó guardado."""
    elegir_aumento(elegido)
    pantalla=app.primaryScreen()
    if pantalla is not None:
        _fijar(pantalla,objetivo(pantalla))

def escala_propia(pantalla):
    """La escala que el escritorio comunica, sin el factor de esta aplicación."""
    return pantalla.devicePixelRatio()/_factor

def escala_escritorio(pantalla):
    """Porcentaje. Se descuenta el factor propio para poder volver a él en cualquier momento."""
    propio=escala_propia(pantalla)
    real=pantalla.devicePixelRatio()
    z=pantalla.availableGeometry()
    # Muchos escritorios no comunican su escala a X11. En una pantalla de 4K
    # sin ese dato, la letra de 13 píxeles no se puede leer.
    return propio*100 if propio>=1.1 else 150 if min(z.width(),z.height())*real>=1900 else 100

def ideal(pantalla):
    """El tamaño real que corresponde a la escala del escritorio, sea cual sea, si cabe."""
    justo=escala_escritorio(pantalla)
    # A X11 le llega una sola escala, la de la pantalla más densa. En otra con
    # bastantes menos píxeles todo saldría enorme. Ahí se reduce en proporción.
    lado=lambda p:min(p.geometry().width(),p.geometry().height())*p.devicePixelRatio()
    parte=lado(pantalla)/max(map(lado,(pantalla,*QApplication.screens())))
    if parte<.8:
        justo*=parte
    return min(max(100,round(justo)),cabida(pantalla),300)

def entorno(pantalla):
    """Cambia al pasar a otra pantalla o al tocar su escala o su resolución."""
    z,d=pantalla.geometry(),pantalla.devicePixelRatio()
    return pantalla.name(),len(QApplication.screens()),round(20*escala_propia(pantalla)),round(z.width()*d/16),round(z.height()*d/16)

def sin_pantalla(pantalla):
    """Qt pone una pantalla inventada, con el nombre del servidor, cuando se va la última."""
    return pantalla.name().startswith(":")

def lugares_abiertos():
    """Dónde está cada ventana visible, para devolverla ahí si la pantalla se va y vuelve."""
    # Algunos diálogos guardan en «pos» la página en la que están.
    return [(w,QWidget.pos(w),QWidget.size(w),w.isMaximized()) for w in QApplication.topLevelWidgets()
            if isinstance(w,(QMainWindow,QDialog)) and w.isVisible() and not w.isMinimized()]

def recolocar(lugares):
    for w,sitio,medida,maxima in lugares:
        try:
            if not w.isVisible() or w.isMinimized():
                continue
            if maxima!=w.isMaximized():
                w.showMaximized() if maxima else w.showNormal()
            # También maximizada. El escritorio contesta con la medida verdadera y
            # Qt deja de usar la que calculó sin pantalla.
            w.resize(medida)
            w.move(sitio)
        except RuntimeError:
            continue  # Un diálogo que ya se cerró.

def cambiar_tamano(ventana,pct,igual=False):
    """Recrear las ventanas nativas con otro factor. El contenido no cambia.
    Con igual, la ventana abarca lo mismo que antes, como pide otra pantalla."""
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
            # Mismo sitio, sin salir de la zona visible de la pantalla.
            a=pantalla.availableGeometry()
            if igual:
                ventana.resize(min(ancho,a.width()-24),min(alto,a.height()-44))
            else:
                ventana.resize(max(round(ancho*z),min(ancho,MINIMO[0])),round(alto*z))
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
        if isinstance(obj,QDialog) and obj.layout() and obj.layout().hasHeightForWidth():
            # Qt no cuenta las líneas de los textos que se parten al abrir un diálogo.
            justo=min(obj.layout().totalHeightForWidth(obj.width()),disponible.height()-44)
            if obj.height()<justo:
                obj.resize(obj.width(),justo)
        ancho=max(obj.minimumWidth(),disponible.width()-24)
        alto=max(obj.minimumHeight(),disponible.height()-44)
        if obj.width()>ancho or obj.height()>alto:
            obj.resize(min(obj.width(),ancho),min(obj.height(),alto))
            obj.move(disponible.center()-obj.rect().center())

def ajustar_alto(d):
    """El alto justo para sus textos. adjustSize lo recorta en pantallas bajas."""
    alto=max(d.layout().totalHeightForWidth(d.width()),d.layout().totalMinimumSize().height())
    d.resize(d.width(),min(alto,max(d.minimumHeight(),d.screen().availableGeometry().height()-44)))

class SinPortapapeles(QObject):
    raton=True
    def eventFilter(self,obj,ev):
        if ev.type() in (QEvent.Polish,QEvent.CursorChange):
            vestir(obj)
        if ev.type() in (QEvent.KeyPress,QEvent.MouseButtonPress,QEvent.FocusIn):
            # El borde del foco guía a quien usa el teclado. Con el ratón sobra.
            if ev.type()!=QEvent.FocusIn:
                self.raton=ev.type()==QEvent.MouseButtonPress
            w=obj if ev.type()!=QEvent.KeyPress else QApplication.focusWidget()
            if isinstance(w,(QPushButton,QToolButton,BotonVentana)) and bool(w.property("raton"))!=self.raton:
                w.setProperty("raton",self.raton)
                w.style().unpolish(w)
                w.style().polish(w)
                w.update()
        if ev.type()==QEvent.Polish and obj.metaObject().className()=="QTipLabel":
            # Sin fondo propio, las esquinas redondas del letrero se ven limpias.
            obj.setAttribute(Qt.WA_TranslucentBackground)
        # Al volver de otro escritorio también llega un Show, pero del sistema. Ahí la
        # ventana ya tiene el sitio que eligió la persona o su gestor de mosaicos.
        if ev.type()==QEvent.Show and not ev.spontaneous() and isinstance(obj,(QMainWindow,QDialog)) and obj.isWindow():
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
    mensaje(padre,tr("No se ha podido terminar"),texto+tr("\n\nCódigo ")+c)
