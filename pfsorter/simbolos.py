"""Símbolos propios en una cuadrícula de 16 x 16. Sin archivos ni temas de iconos.

Own drawings only. Paths, circles and arcs painted with QPainter.
"""
from PyQt5.QtCore import Qt,QPointF,QRectF
from PyQt5.QtGui import QPainter,QPainterPath,QPen,QPixmap,QIcon,QColor

# t: trazo y si se cierra · c: círculo · p: punto · r: rectángulo · a: arco
FIGURAS={
 "carpeta":[("t",[(1.75,4),(1.75,12.5),(2.5,13.25),(13.5,13.25),(14.25,12.5),(14.25,5.5),(13.5,4.75),(8,4.75),(6.5,3.25),(2.5,3.25)],1)],
 "copias":[("r",5.25,1.75,9,9,1.75),("t",[(5,5.25),(3.5,5.25),(1.75,7),(1.75,12.5),(3.5,14.25),(9,14.25),(10.75,12.5),(10.75,11)],0)],
 "duda":[("c",8,8,6.25),("t",[(6,6.2),(6.6,4.9),(8,4.4),(9.5,5),(10,6.3),(9.3,7.5),(8,8.3),(8,9.4)],0),("p",8,11.6,.95)],
 "candado":[("r",3.25,7.25,9.5,7,1.5),("a",8,6.5,2.9,0,180),("t",[(5.1,6.5),(5.1,7.2)],0),("t",[(10.9,6.5),(10.9,7.2)],0),("p",8,10.7,1.1)],
 "buscar":[("c",6.75,6.75,4.75),("t",[(10.3,10.3),(14.2,14.2)],0)],
 "atras":[("t",[(10,2.75),(4.75,8),(10,13.25)],0)],
 "sigue":[("t",[(6,2.75),(11.25,8),(6,13.25)],0)],
 "abajo":[("t",[(2.75,6),(8,11.25),(13.25,6)],0)],
 "menu":[("t",[(2.5,4),(13.5,4)],0),("t",[(2.5,8),(13.5,8)],0),("t",[(2.5,12),(13.5,12)],0)],
 "hecho":[("t",[(3,8.5),(6.5,12),(13.2,4.5)],0)],
 "cerrar":[("t",[(3.75,3.75),(12.25,12.25)],0),("t",[(12.25,3.75),(3.75,12.25)],0)],
 "escudo":[("t",[(8,1.5),(13.75,3.5),(13.5,8.5),(11.5,12),(8,14.5),(4.5,12),(2.5,8.5),(2.25,3.5)],1),("t",[(5.4,8),(7.3,9.9),(10.7,6)],0)],
 "alerta":[("t",[(8,2),(14.5,13.75),(1.5,13.75)],1),("t",[(8,6.3),(8,9.7)],0),("p",8,11.8,.9)],
 "filtro":[("t",[(2,4),(14,4)],0),("t",[(4.5,8),(11.5,8)],0),("t",[(6.5,12),(9.5,12)],0)],
 "foto":[("r",1.75,2.75,12.5,10.5,1.75),("c",5.4,6.2,1.1),("t",[(2.3,12),(6.2,8.7),(8.4,10.6),(11,7.6),(13.9,10.6)],0)],
 "video":[("r",1.75,3.5,12.5,9,1.75),("t",[(6.6,5.8),(10.3,8),(6.6,10.2)],1)],
 "deshacer":[("t",[(5.5,2.5),(2.5,5.5),(5.5,8.5)],0),("t",[(2.8,5.5),(9.5,5.5)],0),("a",9.5,9.25,3.75,-90,180),("t",[(9.5,13),(6,13)],0)],
 "mas":[("t",[(8,3),(8,13)],0),("t",[(3,8),(13,8)],0)],
 "menos":[("t",[(3,8),(13,8)],0)],
}

def pintar(p,nombre,r,color,grosor=1.5):
    r=QRectF(r)
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    p.translate(r.topLeft())
    p.scale(r.width()/16,r.height()/16)
    pluma=QPen(QColor(color),grosor,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin)
    for tipo,*v in FIGURAS[nombre]:
        p.setPen(pluma)
        p.setBrush(Qt.NoBrush)
        if tipo=="t":
            q=QPainterPath(QPointF(*v[0][0]))
            for punto in v[0][1:]:
                q.lineTo(*punto)
            if v[1]:
                q.closeSubpath()
            p.drawPath(q)
        elif tipo=="c":
            p.drawEllipse(QPointF(v[0],v[1]),v[2],v[2])
        elif tipo=="p":
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(color))
            p.drawEllipse(QPointF(v[0],v[1]),v[2],v[2])
        elif tipo=="r":
            p.drawRoundedRect(QRectF(*v[:4]),v[4],v[4])
        else:
            p.drawArc(QRectF(v[0]-v[2],v[1]-v[2],2*v[2],2*v[2]),v[3]*16,v[4]*16)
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
