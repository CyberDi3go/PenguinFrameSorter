"""Iconos de Papirus pintados con QPainter. Sin archivos SVG ni temas del sistema.

Constant outlines only, see papirus.py. Single-color symbols take the ink of the
current theme, as Papirus and Papirus-Dark do. Folders keep their own colors.
"""
from PyQt5.QtCore import Qt,QRectF
from PyQt5.QtGui import QPainter,QPainterPath,QPixmap,QIcon,QColor
from papirus import ICONOS

_contornos={}

def contornos(nombre):
    if nombre not in _contornos:
        lado,capas=ICONOS[nombre]
        res=[]
        for color,opacidad,trazos in capas:
            q=QPainterPath()
            q.setFillRule(Qt.WindingFill)
            for op,*v in trazos:
                if op=="M":
                    q.moveTo(*v)
                elif op=="L":
                    q.lineTo(*v)
                elif op=="C":
                    q.cubicTo(*v)
                else:
                    q.closeSubpath()
            res.append((color,opacidad,q))
        _contornos[nombre]=lado,tuple(res)
    return _contornos[nombre]

def pintar(p,nombre,r,color="#ffffff",capas=slice(None)):
    r=QRectF(r)
    lado,figuras=contornos(nombre)
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.translate(r.topLeft())
    p.scale(r.width()/lado,r.height()/lado)
    base=p.opacity()
    for propio,opacidad,q in figuras[capas]:
        p.setOpacity(base*opacidad)
        p.setBrush(QColor(propio or color))
        p.drawPath(q)
    p.restore()

def icono(nombre,color,lado=16):
    """Several sizes so that Qt never enlarges a small bitmap."""
    q=QIcon()
    for z in (1,1.25,1.5,2,3):
        m=QPixmap(round(lado*z),round(lado*z))
        m.fill(Qt.transparent)
        p=QPainter(m)
        pintar(p,nombre,QRectF(0,0,m.width(),m.height()),color)
        p.end()
        q.addPixmap(m)
    return q
