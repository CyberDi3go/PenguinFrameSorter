"""Encaje con el escritorio. Puntero, nombre de la ventana y botones que no se cortan.

Synthetic widgets only, without a display.
"""
import ast,os,sys
from pathlib import Path
BASE=Path.cwd()
os.environ["PFSORTER_LIB"]=str(BASE/"build/barrera.so")
sys.path.insert(0,str(BASE/"pfsorter"))
from PyQt5.QtCore import Qt,QPoint,QRect
from PyQt5.QtWidgets import QApplication,QFrame,QLineEdit,QPushButton,QToolTip,QWidget
app=QApplication(["escritorio","-platform","offscreen"])
import puntero
from estilo import Renglones,SinPortapapeles,aplicar_tema,boton,simbolo

# El tamaño que publica el escritorio manda, entre límites. Sin él, la escala.
for texto,lado in ((b"Xft.dpi:\t192\nXcursor.size:\t48\nXcursor.theme:\tX\n",48),(b"Xcursor.size: 24",24),
                   (b"*Xcursor.size:\t48",0),(b"Xcursor.size:\t-3",0),(b"Xcursor.size:\t99999",0),(b"",0),(None,0)):
    assert puntero.interpretar(texto)==lado,texto
for datos,lado in (((48,1,2),48),((24,1,1),24),((24,2,2),48),((0,1,2),48),((0,1,1),24),((9999,1,1),256),((1,1,1),24)):
    puntero.preparar(*datos)
    for forma in (Qt.ArrowCursor,Qt.IBeamCursor,Qt.PointingHandCursor,*puntero.GIROS):
        c=puntero.puntero(forma)
        assert c.shape()==Qt.BitmapCursor and c.pixmap().width()==c.pixmap().height()==lado,(datos,forma)
        assert 0<=c.hotSpot().x()<lado and 0<=c.hotSpot().y()<lado
        im=c.pixmap().toImage()
        vistos=sum(im.pixelColor(x,y).alpha()>128 for x in range(lado) for y in range(lado))
        assert lado*lado*.06<vistos<lado*lado*.6,(datos,forma,vistos)
ventana=QWidget()
campo=QLineEdit(ventana)
for w in (ventana,campo):
    puntero.vestir(w)
    assert w.cursor().shape()==Qt.BitmapCursor

# Los botones pasan al renglón siguiente. Ninguno se sale, se corta ni pisa a otro.
barra=QFrame()
botones=[QPushButton("Botón "+"largo "*(i%3)) for i in range(7)]
barra.setLayout(Renglones(botones))
botones[2].hide()
renglones=set()
for ancho in range(barra.minimumSizeHint().width(),900,37):
    barra.resize(ancho,barra.heightForWidth(ancho))
    barra.layout().setGeometry(barra.rect())
    zonas=[b.geometry() for b in botones if b is not botones[2]]
    for i,z in enumerate(zonas):
        assert barra.rect().contains(z),(ancho,i)
        assert not any(z.intersects(o) for o in zonas[:i]),(ancho,i)
    assert all(b.width()>=b.sizeHint().width() for b in botones if b is not botones[2])
    renglones.add(len({z.y() for z in zonas}))
assert 1 in renglones and max(renglones)>2

# Los botones de solo icono son redondos y los letreros tienen las esquinas limpias.
aplicar_tema("oscuro")
filtro=SinPortapapeles()
app.installEventFilter(filtro)
redondo=simbolo(boton("",None,"plano"),"menu","Ayuda")
redondo.setCheckable(True)
redondo.setChecked(True)
redondo.show()
assert redondo.width()==redondo.height()==30
im=redondo.grab().toImage()
assert im.pixelColor(3,3)==im.pixelColor(0,0)!=im.pixelColor(15,3)
QToolTip.showText(QPoint(9,9),"Ayuda",redondo)
letrero,=(w for w in app.topLevelWidgets() if w.metaObject().className()=="QTipLabel")
im=letrero.grab().toImage()
assert im.pixelColor(0,0).alpha()==0 and im.pixelColor(im.width()//2,2).alpha()==255
QToolTip.hideText()
redondo.close()

# La ventana y el acceso del menú se llaman igual, o el escritorio no los une.
ID="local.pfsorter.PenguinFrameSorter"
arbol=ast.parse((BASE/"pfsorter/interfaz.py").read_text("utf-8"))
nombre=[n.value.value for n in arbol.body if isinstance(n,ast.Assign) and n.targets[0].id=="APLICACION" and isinstance(n.value,ast.Constant)]
assert nombre==[ID]
arranque=[ast.unparse(n.args[0]) for n in ast.walk(arbol) if isinstance(n,ast.Call) and ast.unparse(n.func)=="QApplication"]
assert arranque==["[APLICACION]"],arranque
assert "StartupWMClass={ID}" in (BASE/"util/flatpak.py").read_text("utf-8")
assert "StartupWMClass="+ID in (BASE/"pfsorter/control.py").read_text("utf-8")
print("Puntero al tamaño del escritorio, botones enteros y ventana reconocible. ESCRITORIO_OK")
