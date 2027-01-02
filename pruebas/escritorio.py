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
from estilo import Cifras,Renglones,SinPortapapeles,aplicar_tema,boton,simbolo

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

# Los botones de solo icono son cuadrados con las esquinas redondeadas y los letreros tienen las esquinas limpias.
aplicar_tema("oscuro")
filtro=SinPortapapeles()
app.installEventFilter(filtro)
redondo=simbolo(boton("",None,"plano"),"menu","Ayuda")
redondo.setCheckable(True)
redondo.setChecked(True)
redondo.show()
assert redondo.width()==redondo.height()==30
im=redondo.grab().toImage()
assert im.pixelColor(1,1)==im.pixelColor(0,0)!=im.pixelColor(3,3)==im.pixelColor(15,3)
QToolTip.showText(QPoint(9,9),"Ayuda",redondo)
letrero,=(w for w in app.topLevelWidgets() if w.metaObject().className()=="QTipLabel")
im=letrero.grab().toImage()
assert im.pixelColor(0,0).alpha()==0 and im.pixelColor(im.width()//2,2).alpha()==255
QToolTip.hideText()
redondo.close()

# Al avanzar las cifras, la línea no se mueve.
anchos=set()
for hechos in (11111,24680,27900,80888):
    linea=Cifras("texto",Qt.AlignHCenter)
    linea.setText(f"{hechos} de 54321")
    anchos.add(linea.sizeHint().width())
assert len(anchos)==1

# La fecha de una foto se lee en el idioma elegido. Una que no encaja se deja igual.
import idioma
for lengua,esperada in (("en","Aug 9, 2024, 10:11"),("es","9 ago 2024, 10:11")):
    idioma.elegir_idioma(lengua)
    assert idioma.fecha_legible("2024-08-09T10:11:12.5+02:00")==esperada
assert [idioma.fecha_legible(x) for x in ("","2024-00-01","sin fecha")]==["","2024-00-01","sin fecha"]
# El avance es el del trabajo entero, nunca retrocede y el tiempo se acerca al real.
from rumbo import Rumbo,RITMOS
def simular(conocidas,ritmos,reales,repaso=False,otra=-1):
    r=Rumbo("repaso" if repaso else "analisis",ritmos,conocidas=conocidas,otra=otra>=0)
    reloj=anterior=0.
    vistos=[]
    for fase,parte,n in (("La segunda IA repasa las fotos","dudar",400),*[("La segunda IA mira otra vez las más difíciles","otra",otra)]*(otra>=0)) if repaso else (("Inventario","",0),("Firmas, SHA-256 y bytes","leer",2000),("Auxiliares","aux",0),("Comprobando motores locales","",0),
            ("Clasificando por temas","mirar",2000),("Relacionando archivos que van juntos","juntar",2000),("Similares y personas","parecer",2000),
            ("Comprobando el inventario de origen","cotejar",2000)):
        r.fase(fase,n)
        t0=reloj
        for h in range(n+1):
            a=dict(fase=fase,hechos=h,total=n,reusados=min(h,conocidas) if parte=="mirar" else 0)
            if h and not (parte=="mirar" and h<=conocidas):
                reloj+=reales[parte]
            hecha,queda=r.medir(a,reloj-t0)
            assert anterior<=hecha<=1,(fase,h)
            anterior=hecha
            vistos.append((fase,h,hecha,queda,reloj))
    assert hecha>.999
    return vistos,reloj
reales=dict(RITMOS,mirar=.3,dudar=2.)
vistos,fin=simular(0,{},reales)
assert all(v[3] is None for v in vistos if v[0]!="Clasificando por temas" and v[4]<40)
for repaso in (False,True):
    vistos,fin=simular(0,{"mirar":.3},reales,repaso)
    for fase,h,hecha,queda,t in vistos:
        if fase=="Clasificando por temas" and h>200 or repaso and h>8:
            assert abs(queda-(fin-t))<fin*.05 and abs(hecha-t/fin)<.05,(fase,h,hecha,queda,fin-t)
# Con la IA más precisa hay una segunda vuelta con las difíciles. El tiempo la cuenta desde el principio, haya más o menos.
for otra in (0,40,68,110):
    vistos,fin=simular(0,{},dict(reales,otra=1.6),True,otra)
    for fase,h,hecha,queda,t in vistos:
        if h>20 or fase.endswith("difíciles"):
            # En la primera vuelta aún no se sabe cuántas saldrán difíciles. En la segunda el tiempo ya es exacto.
            assert abs(queda-(fin-t))<fin*(.02 if fase.endswith("difíciles") else .16) and abs(hecha-t/fin)<.16,(otra,fase,h,hecha,queda,fin-t)
# Al retomar un análisis a medias, lo ya hecho cuenta.
vistos,_=simular(1000,{"mirar":.3},reales)
assert next(v for v in vistos if v[:2]==("Clasificando por temas",1000))[2]>.45
# Ningún texto de la aplicación habla de material de prueba.
from ingles import INGLES
assert not [k for k,v in INGLES.items() if "desechable" in k or "de prueba" in k or "disposable" in v or "test file" in v]
# La ficha de una foto explica qué la acompaña sin siglas sueltas.
from visor import relacion_legible
assert [relacion_legible(x) for x in ("XMP","LIVE")]==["Tiene un archivo de ajustes (XMP)","Foto en movimiento, con su vídeo"]
# Las horas de una copia conservan todas sus cifras, aun antes de 1970 o fuera del calendario.
assert [idioma.instante_legible(x) for x in (1723198272000000005,-2,-1,10**30)]==[
    "9 ago 2024, 10:11:12,000000005","31 dic 1969, 23:59:59,999999998","No consta",str(10**30)]

# El borde del foco sale con el teclado y no con el ratón.
from PyQt5.QtTest import QTest
ventana=QWidget()
uno,dos=QPushButton("Uno",ventana),QPushButton("Dos",ventana)
dos.move(0,60)
ventana.show()
ventana.activateWindow()
app.processEvents()
QTest.mouseClick(uno,Qt.LeftButton)
uno.setFocus()
assert uno.hasFocus() and uno.property("raton") is True
QTest.keyClick(uno,Qt.Key_Tab)
assert dos.hasFocus() and not dos.property("raton")
ventana.close()

# Al volver de otro escritorio, la ventana sigue donde estaba aunque llene el alto.
from PyQt5.QtCore import QEvent,QObject
from PyQt5.QtWidgets import QMainWindow
class Vistas(QObject):
    del_sistema=0
    def eventFilter(self,obj,ev):
        self.del_sistema+=ev.type()==QEvent.Show and ev.spontaneous()
        return False
sitio=app.primaryScreen().availableGeometry()
mosaico=QMainWindow()
vistas=Vistas()
mosaico.installEventFilter(vistas)
mosaico.show()
mosaico.setGeometry(8,8,sitio.width()//2,sitio.height()-10)
antes=mosaico.geometry()
for estado in (Qt.WindowMinimized,Qt.WindowNoState):
    mosaico.windowHandle().setWindowState(estado)
    app.processEvents()
assert vistas.del_sistema and mosaico.geometry()==antes,(vistas.del_sistema,mosaico.geometry())
mosaico.close()

# La ventana y el acceso del menú se llaman igual, o el escritorio no los une.
ID="local.pfsorter.PenguinFrameSorter"
arbol=ast.parse((BASE/"pfsorter/interfaz.py").read_text("utf-8"))
nombre=[n.value.value for n in arbol.body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="APLICACION" and isinstance(n.value,ast.Constant)]
assert nombre==[ID]
arranque=[ast.unparse(n.args[0]) for n in ast.walk(arbol) if isinstance(n,ast.Call) and ast.unparse(n.func)=="QApplication"]
assert arranque==["[APLICACION]"],arranque
# GNOME mira el nombre de arranque. KDE y XFCE, el de la aplicación.
nombres=[ast.unparse(n.args[0]) for n in ast.walk(arbol) if isinstance(n,ast.Call) and ast.unparse(n.func)=="app.setApplicationName"]
assert nombres==["APLICACION"],nombres
assert "StartupWMClass={ID}" in (BASE/"util/flatpak.py").read_text("utf-8")
assert "StartupWMClass="+ID in (BASE/"pfsorter/control.py").read_text("utf-8")
# Los porcentajes que ofrece la ventana son los que se pueden guardar.
import estilo
arbol=ast.parse((BASE/"plataformas/flatpak/recinto.py").read_text("utf-8"))
valores,=(ast.literal_eval(n.value) for n in arbol.body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=="VALORES")
assert valores["aumento"]==estilo.AUMENTOS and 100 in estilo.AUMENTOS
print("Puntero al tamaño del escritorio, botones enteros y ventana reconocible. ESCRITORIO_OK")
