"""Punteros del ratón dibujados aquí, con el tamaño del escritorio.

La ventana no puede leer los temas de punteros del equipo, y sin ellos Qt usa
los del servidor gráfico, que miden unos pocos píxeles en cualquier pantalla.
EN · The window cannot read the cursor themes of the computer. Without them Qt
falls back to the bitmaps of the X server, a few pixels wide on any screen.
"""
import ctypes as C
import re
from PyQt5.QtCore import Qt,QPointF
from PyQt5.QtGui import QColor,QCursor,QPainter,QPainterPath,QPen,QPixmap,QPolygonF
from PyQt5.QtWidgets import QWidget

NORMAL=24
_lado=NORMAL
_hechos={}
GIROS={Qt.SizeHorCursor:0,Qt.SplitHCursor:0,Qt.SizeVerCursor:90,Qt.SplitVCursor:90,
       Qt.SizeFDiagCursor:45,Qt.SizeBDiagCursor:-45}

def interpretar(texto):
    """El tamaño que el escritorio publica para las aplicaciones X11. 0 si no lo dice."""
    m=re.search(rb"^Xcursor\.size:[ \t]*([0-9]{1,4})[ \t]*$",texto or b"",re.M)
    return int(m[1]) if m else 0

def del_escritorio():
    """Una propiedad de la pantalla. Sin archivos, y antes de cerrar las conexiones."""
    x=C.CDLL("libX11.so.6")
    x.XOpenDisplay.restype=C.c_void_p
    x.XOpenDisplay.argtypes=[C.c_char_p]
    x.XResourceManagerString.restype=C.c_char_p
    x.XResourceManagerString.argtypes=x.XCloseDisplay.argtypes=[C.c_void_p]
    d=x.XOpenDisplay(None)
    if not d:
        return 0
    try:
        return interpretar(x.XResourceManagerString(d))
    finally:
        x.XCloseDisplay(d)

def preparar(publicado,escala,supuesta):
    """El tamaño del escritorio. Algunos lo publican sin incluir su escala, y
    otros no publican nada. Entonces vale la que se supone por la pantalla."""
    global _lado
    _lado=round(min(256,max(16,publicado,NORMAL*(escala if publicado else max(escala,supuesta)))))
    _hechos.clear()

def _flecha():
    return QPolygonF([QPointF(*p) for p in ((0,0),(0,15.4),(3.6,12.1),(6.1,17.6),(8.7,16.4),(6.2,11),(11,11))]),(2.5,2)

def _texto():
    c=QPainterPath()
    for x0,x1,y in ((-3,3,-8),(-3,3,8)):
        c.moveTo(x0,y)
        c.lineTo(x1,y)
    c.moveTo(0,-8)
    c.lineTo(0,8)
    return c

def _doble():
    return QPolygonF([QPointF(*p) for p in ((-9,0),(-4,-5),(-4,-1.3),(4,-1.3),(4,-5),(9,0),(4,5),(4,1.3),(-4,1.3),(-4,5))])

def puntero(forma):
    """Negro con borde blanco. Se ve sobre cualquier fondo y tema."""
    clave=forma if forma==Qt.IBeamCursor or forma in GIROS else Qt.ArrowCursor
    if clave in _hechos:
        return _hechos[clave]
    k=_lado/NORMAL
    dibujo=QPixmap(_lado,_lado)
    dibujo.fill(Qt.transparent)
    p=QPainter(dibujo)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(k,k)
    negro,blanco=QColor(0,0,0),QColor(255,255,255)
    if clave==Qt.ArrowCursor:
        figura,(x,y)=_flecha()
    else:
        x=y=NORMAL/2
    p.translate(x,y)
    if clave==Qt.IBeamCursor:
        trazo=_texto()
        p.strokePath(trazo,QPen(blanco,3.4,Qt.SolidLine,Qt.SquareCap))
        p.strokePath(trazo,QPen(negro,1.4,Qt.SolidLine,Qt.SquareCap))
    else:
        if clave!=Qt.ArrowCursor:
            p.rotate(GIROS[clave])
            figura=_doble()
        p.setPen(QPen(blanco,2.4,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        p.setBrush(blanco)
        p.drawPolygon(figura)
        p.setPen(Qt.NoPen)
        p.setBrush(negro)
        p.drawPolygon(figura)
    p.end()
    _hechos[clave]=QCursor(dibujo,round(x*k),round(y*k))
    return _hechos[clave]

def vestir(w):
    """Al aparecer un control o cambiar de puntero. Los demás heredan el de su ventana."""
    if isinstance(w,QWidget) and (w.isWindow() or w.testAttribute(Qt.WA_SetCursor)):
        forma=w.cursor().shape()
        if forma!=Qt.BitmapCursor:
            w.setCursor(puntero(forma))
