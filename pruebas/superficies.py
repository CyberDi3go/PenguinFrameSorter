"""G · Interfaces sintéticas frente a monitores ilustrados. Sin capturar el escritorio.

Desarrollo y reserva utilizan pantallas distintas. Todas las variantes y el
monitor de cada pantalla se quedan en su conjunto. No hay fotos de cámara.
"""
from pathlib import Path
import ast, io, os, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter
from calidad import Laboratorio, etiqueta, mapa
from arte import fuente, setup, escena, base


def controles():
    """Seis controles Qt fuera de pantalla para el banco de desarrollo."""
    from PyQt5 import QtCore as C, QtGui as G, QtWidgets as Q
    app=Q.QApplication(["controles","-platform","offscreen"])
    app.setStyle("Fusion")
    app.setFont(G.QFont("DejaVu Sans",11))

    def pintar(w,ancho,alto):
        # Render only the constructed widget, never the desktop or a window handle.
        w.resize(ancho,alto)
        w.ensurePolished()
        w.show()
        app.processEvents()
        imagen=G.QImage(w.size(),G.QImage.Format_RGB32)
        imagen.fill(C.Qt.white)
        w.render(imagen)
        w.hide()
        datos=imagen.constBits().asstring(imagen.byteCount())
        return Image.frombytes("RGB",(w.width(),w.height()),datos,"raw","BGRX")

    tabla=Q.QTableWidget(28,6)
    tabla.setHorizontalHeaderLabels(["Serie","Color","Lugar","Turno","Tamaño","Estado"])
    tabla.setAlternatingRowColors(True)
    for i in range(28):
        for j,v in enumerate([i+1,("Lima","Azul","Amarillo")[i%3],("Interior","Exterior")[i%2],
                              i%9+1,24*i+120,("Por revisar","Correcto","Listo")[i%3]]):
            tabla.setItem(i,j,Q.QTableWidgetItem(str(v)))
        tabla.setRowHeight(i,24)
    tabla.setColumnWidth(2,170)
    tabla.setColumnWidth(5,150)
    tabla.selectRow(4)
    yield pintar(tabla,771,552)

    panel=Q.QTabWidget()
    form=Q.QWidget()
    f=Q.QFormLayout(form)
    f.addRow("Modo",Q.QLineEdit("Luz de mañana"))
    f.addRow("Paleta",Q.QComboBox())
    for i,key in enumerate(["Brillo","Contraste","Nitidez","Saturación","Sombras"]):
        s=Q.QSlider(C.Qt.Horizontal)
        s.setValue((37*i+25)%100)
        f.addRow(key,s)
    for t in ("Reflejar los colores","Alinear elementos","Vista previa"):
        f.addRow(Q.QCheckBox(t))
    f.addRow(Q.QPushButton("Cancelar"),Q.QPushButton("Aplicar"))
    panel.addTab(form,"Ajustes")
    panel.addTab(Q.QWidget(),"General")
    panel.addTab(Q.QWidget(),"Opciones")
    yield pintar(panel,513,411)

    editor=Q.QPlainTextEdit()
    editor.setStyleSheet("background:#112134;color:#a6f1c8;padding:10px")
    editor.setFont(G.QFont("DejaVu Sans Mono",10))
    editor.setPlainText("\n".join(f"  {n:02d}    Tarea local {17*n:03d}     Celdas completadas {n*n:05d}    OK"
                                  for n in range(1,38)))
    yield pintar(editor,810,522)

    fecha=Q.QCalendarWidget()
    fecha.setFirstDayOfWeek(C.Qt.Monday)
    fecha.setLocale(C.QLocale(C.QLocale.Spanish,C.QLocale.Spain))
    fecha.setSelectedDate(C.QDate(2025,5,21))
    fecha.setGridVisible(True)
    yield pintar(fecha,642,416)

    arbol=Q.QTreeWidget()
    arbol.setHeaderLabels(["Álbum","Hojas","Soporte"])
    arbol.setColumnWidth(0,296)
    for n,zona in enumerate(["Bosque","Mar","Costa","Cumbre","Valle"]):
        p=Q.QTreeWidgetItem(arbol,[zona])
        for i,k in enumerate(["Primavera","Verano","Otoño","Invierno"]):
            Q.QTreeWidgetItem(p,[k,str(7*n+2*i+6),"Papel"])
        p.setExpanded(True)
    arbol.setAlternatingRowColors(True)
    yield pintar(arbol,631,421)

    lista=Q.QListWidget()
    lista.setStyleSheet("background:#273449;color:#f9f9ff;padding:6px;")
    lista.setSpacing(3)
    for tema in ("Archivos locales","Aspecto","Idioma","Ajustes de pantalla",
                 "Reproducción","Ahorro","Carpetas","Actualizaciones","Acerca del programa"):
        item=Q.QListWidgetItem(tema)
        item.setSizeHint(C.QSize(320,48))
        item.setCheckState(C.Qt.Checked if len(tema)%2 else C.Qt.Unchecked)
        lista.addItem(item)
    lista.setCurrentRow(3)
    yield pintar(lista,368,552)


def monitor(captura,n):
    """Ilustración física con teclado y bisel, sin EXIF de cámara."""
    lienzo=setup(829+n)
    panel=captura.resize((514,278),Image.Resampling.LANCZOS)
    lienzo.paste(panel,(70,59))
    return lienzo.rotate(2.4+n%3,resample=Image.Resampling.BICUBIC,
                         fillcolor="#484458").filter(ImageFilter.GaussianBlur(radius=.58))


def desarrollo():
    for i,im in enumerate(controles()):
        yield ("captura",im)
        yield ("monitor",monitor(im,i))
        a,b=im.size
        yield ("recorte",im.crop((a//12,b//8,11*a//12,7*b//8)))
    for i,tipo in enumerate(["apuntes","perro","privada","paisaje","familia","ave"]):
        yield ("otra",escena(tipo,i+331))


def miniaturas():
    """Los ejemplos de desarrollo en tamaños reducidos o fragmentos sin cabecera."""
    for k,im in desarrollo():
        if k=="recorte":
            w,h=im.size
            im=im.crop((w//3,0,w,h))
        im.thumbnail((347,231),Image.Resampling.LANCZOS)
        b=io.BytesIO()
        im.save(b,"JPEG",quality=65)
        with Image.open(io.BytesIO(b.getvalue())) as jpeg:
            yield k,jpeg.convert("RGB")


def movil(n):
    """Cuatro diseños móviles inventados, ajenos a los controles de ajuste."""
    oscura=n in (0,3)
    bg,fg,fondo,acento=("#192333","#f5f4ed","#293748","#82d2c2") if oscura else (
        "#f5f7fb","#283a51","#ffffff","#165abc")
    w,h=(414,812) if n in (0,2) else (490,880)
    im=Image.new("RGB",(w,h),bg)
    d=ImageDraw.Draw(im)
    d.text((19,10),"09:34",font=fuente(13,True),fill=fg)
    for x in range(4):
        d.rectangle((w-84+5*x,24-3*x,w-81+5*x,26),fill=fg)
    d.rectangle((w-46,14,w-19,25),outline=fg,width=2)
    d.rectangle((w-43,17,w-25,22),fill=fg)
    d.line((0,92,w,92),fill=acento)
    d.text((22,47),("Mensajes","Tiempo de lectura","Preferencias","Pendientes")[n],font=fuente(24,True),fill=fg)
    if n==0:
        for i,t in enumerate(("¿Vamos mañana?","Sí. A las diez.",
                "¿Nos vemos en la puerta?","De acuerdo.","Llevaré algo de fruta.",
                "¡Muchas gracias!","Hasta mañana.")):
            a=fuente(17).getlength(t)+45
            x,y=(w-a-18 if i%2 else 18),120+82*i
            d.rounded_rectangle((x,y,x+a,y+64),13,fill="#245d61" if i%2 else fondo)
            d.text((x+15,y+9),t,fill=fg,font=fuente(17))
            d.text((x+a-53,y+39),f"09:{20+i:02d}",fill=acento,font=fuente(12))
        d.rounded_rectangle((15,h-87,w-15,h-34),24,fill=fondo)
        d.text((39,h-73),"Escribe algo",font=fuente(17),fill=fg)
    elif n==1:
        d.rounded_rectangle((18,123,w-18,431),12,fill=fondo)
        d.text((40,156),"7 h 15 min",fill=fg,font=fuente(34,True))
        for i,z in enumerate([98,40,89,137,69,166,135]):
            x=51+i*57
            d.rounded_rectangle((x,389-z,x+24,389),6,fill=acento)
            d.text((x+6,393),"LMXJVSD"[i],fill=fg,font=fuente(15))
        for i,t in enumerate(("Esta semana","Semana pasada","Objetivo","Media diaria")):
            y=459+i*86
            d.text((35,y),t,font=fuente(18),fill=fg)
            d.rounded_rectangle((35,y+40,w-35,y+48),4,fill="#d9e3ed")
            d.rounded_rectangle((35,y+40,360-62*i,y+48),4,fill=acento)
    elif n==2:
        for i,t in enumerate(("Dispositivos","Aplicaciones","Notificaciones","Sonido","Almacenamiento",
                               "Pantalla","Fondos de pantalla","Accesibilidad","Privacidad","Ayuda")):
            y=116+i*63
            d.line((75,y+46,w-24,y+46),fill="#bbcbd8")
            d.ellipse((18,y,54,y+36),fill=("#b51f45","#2d72ae","#209682","#a84292")[i%4])
            d.text((75,y+5),t,font=fuente(18),fill=fg)
            d.line((w-36,y+10,w-27,y+19,w-36,y+28),width=2,fill=acento)
    else:
        for i,t in enumerate(("Preparar desayuno","Buscar las llaves","Revisar el correo",
                              "Cuidar las plantas","Salir al jardín","Rellenar la botella","Leer el libro")):
            y=114+i*92
            d.rounded_rectangle((18,y,w-18,y+77),12,fill=fondo)
            d.ellipse((36,y+24,64,y+52),outline=acento,width=3)
            d.text((88,y+12),t,font=fuente(20),fill=fg)
            d.text((88,y+45),("Hoy","Esta semana")[i//4],font=fuente(14),fill=acento)
        d.ellipse((w-86,h-97,w-24,h-35),fill=acento)
        d.text((w-55,h-68),"+",font=fuente(32,True),fill=bg,anchor="mm")
    d.rounded_rectangle((w//2-67,h-18,w//2+67,h-13),2,fill=fg)
    return im


def escritorio(n):
    im=Image.new("RGB",(928,609),("#201b2a" if n else "#f8f6f3"))
    d=ImageDraw.Draw(im)
    if n:
        for i,t in enumerate(("Notas","Proyectos","Recursos","Ajustes")):
            x=i*165
            d.rectangle((x,0,x+164,39),fill="#483353" if i==1 else "#2c2835")
            d.text((x+15,10),t,fill="#fff2ea",font=fuente(15))
        for i in range(20):
            y=57+i*26
            color=("#e6bc8f","#dbc1e9","#98d2d3","#cfe69c")[i%4]
            d.text((25,y),str(i+1).rjust(2),font=fuente(14),fill="#bbb6ca")
            d.text((86+16*(i%4),y),("inventario","nuevas entradas","script de ejemplo",
                                      "muestra de datos")[i%4]+"   "+str(129*i),font=fuente(16),fill=color)
        d.line((67,40,67,608),fill="#413f48")
        d.rectangle((0,583,927,608),fill="#514693")
        d.text((20,587),"Local   /   Sin cambios",font=fuente(13),fill="white")
    else:
        d.rectangle((0,0,928,59),fill="#26374c")
        d.text((42,16),"Novedades",font=fuente(20,True),fill="white")
        for i,t in enumerate(("Portada","Cursos","Talleres","Búsqueda")):
            d.text((420+i*125,19),t,font=fuente(15),fill="white")
        for i,t in enumerate(("Color y forma","El taller","Ideas nuevas","Materiales")):
            x,y=25+448*(i%2),86+i//2*257
            d.rounded_rectangle((x,y,x+426,y+230),10,fill="#ffffff",outline="#d7d4d0")
            d.rectangle((x+13,y+15,x+401,y+120),fill=("#aadbde","#a9b5de","#dab7a2","#a4d5b9")[i])
            d.ellipse((x+128,y+21,x+228,y+116),fill="#ffe7b0")
            d.text((x+17,y+137),t,font=fuente(19,True),fill="#282939")
            d.text((x+17,y+182),"Ver el artículo completo",font=fuente(15),fill="#12698c")
    return im


def reserva():
    for i,im in enumerate([movil(i) for i in range(4)]+[escritorio(i) for i in range(2)]):
        yield ("captura",im)
        w,h=im.size
        # Recompress the cropped variant. All three labels stay on this side of the split.
        b=io.BytesIO()
        im.crop((w//14,h//7,w-w//13,7*h//8)).save(b,"JPEG",quality=75)
        with Image.open(io.BytesIO(b.getvalue())) as jpeg:
            yield ("recorte",jpeg.convert("RGB"))
        sala=base("#bcb3a5","#656663")
        d=ImageDraw.Draw(sala)
        d.rectangle((0,394,800,540),fill="#544237")
        d.rounded_rectangle((92,25,715,376),12,fill="#131722",outline="#c4cad2",width=4)
        d.rectangle((354,374,443,431),fill="#2a2c2c")
        d.ellipse((250,408,548,442),fill="#242424")
        for fila in range(5):
            for col in range(15):
                x,y=153+col*28-3*fila,451+fila*15
                d.rectangle((x,y,x+25,y+13),fill="#e1dfdf",outline="#302f32")
        d.ellipse((632,451,702,522),fill="#313532")
        d.rectangle((602,400,726,527),outline="#38251a",width=3)
        sala.paste(im.resize((587,310),Image.Resampling.BICUBIC),(109,42))
        yield ("monitor",sala.rotate(-4-i*.64,resample=Image.Resampling.BICUBIC,
                                     fillcolor="#b3aba3").filter(ImageFilter.GaussianBlur(radius=.72)))
    for i in range(6):
        # Non-screen controls spanning paper, figures, a poster and repetitive graphics.
        im=base("#d5bca4","#aae1ea")
        d=ImageDraw.Draw(im)
        if i==0:
            d.polygon([(90,101),(644,11),(704,455),(149,522)],fill="white")
            for j in range(10):
                y=149+j*34
                d.line((157,y,578,y-70),fill="#9ca9be",width=3)
        elif i==1:
            for j in range(8):
                x=55+j*93
                d.rectangle((x,177,x+64,442),fill=("#ec6147","#3f58b3","#385835")[j%3])
                d.polygon([(x-12,177),(x+31,126),(x+72,177)],fill="#50362a")
                for k in range(3):
                    d.rectangle((x+14,218+65*k,x+45,249+65*k),fill="#ffffeb")
        elif i==2:
            d.ellipse((130,100,683,486),fill="#438052")
            d.ellipse((164,129,656,463),fill="#ffffcd")
            for j in range(18):
                x=249+(j*157)%310
                y=204+j*83%157
                d.ellipse((x-25,y-23,x+26,y+25),fill="#a6362d")
        elif i==3:
            d.rounded_rectangle((82,83,730,497),27,fill="#583350")
            d.text((400,222),"PAUSA",font=fuente(112,True),fill="#fff1ba",anchor="mm")
            d.text((400,348),"un día a la vez",font=fuente(49),fill="white",anchor="mm")
        elif i==4:
            for x in (186,372,598):
                d.ellipse((x-123,330,x+114,639),fill="#b25566")
                d.ellipse((x-81,144,x+81,364),fill="#d99c67")
                d.arc((x-92,72,x+91,391),172,362,fill="#4b3932",width=30)
                for t in (x-35,x+35):
                    d.ellipse((t-8,231,t+8,246),fill="#272322")
                d.arc((x-33,280,x+33,316),11,171,fill="#502f3a",width=7)
        else:
            for u in range(36):
                y=15+u*16
                d.line((0,y,800,y),fill=("#175337","#c37939")[u%2],width=7)
            d.ellipse((230,111,559,449),fill="#b92b4a")
        yield ("otra",im)


def casos(grupo,d):
    with tempfile.TemporaryDirectory(prefix="qt-",dir=d) as ruta:
        os.environ.update(QT_QPA_PLATFORM="offscreen",HOME=ruta,TMPDIR=ruta,
                          XDG_RUNTIME_DIR=ruta,XDG_CACHE_HOME=ruta,XDG_CONFIG_HOME=ruta,
                          QT_ACCESSIBILITY="0",QT_NO_GLIB="1",TZ="UTC",
                          DBUS_SESSION_BUS_ADDRESS="disabled:",DBUS_SYSTEM_BUS_ADDRESS="disabled:")
        for k in ("DISPLAY","WAYLAND_DISPLAY","XAUTHORITY","QT_PLUGIN_PATH","QML2_IMPORT_PATH"):
            os.environ.pop(k,None)
        if grupo=="nuevo":
            from contraste import contraste
            lote=contraste
        else:
            lote={"ajuste":desarrollo,"pequenas":miniaturas,"reserva":reserva}[grupo]
        for i,(tipo,im) in enumerate(lote()):
            nombre=d/"origen"/etiqueta(i)
            im.save(nombre,format="PNG")
            yield tipo


def informe(tipos,salida,grupo):
    datos={}
    for linea in salida.splitlines():
        if linea.startswith(b"['panel', "):
            _,i,privado,captura,equipo=ast.literal_eval(linea.decode("ascii"))
            assert i not in datos and i in range(len(tipos))
            datos[i]=(privado,captura,equipo)
    n=len(tipos)
    assert n==24 and sorted(datos)==list(range(n))
    assert sorted(tipos)==sorted(["captura","monitor","otra","recorte"]*6)
    if grupo=="nuevo":
        print("Pistas de alineación en revisión privada",
              sum(r[0] and r[1][2]==9 and r[1][0]==0 for r in datos.values()))
    if grupo in ("ajuste","pequenas"):
        for i,k in enumerate(tipos):
            print(i,k,*datos[i])
    for tipo in sorted(set(tipos)):
        d=[datos[i] for i,t in enumerate(tipos) if tipo==t]
        print(tipo,len(d),"protegidas",sum(r[0] for r in d),
              "como captura",sum(r[1][0]==1 for r in d),
              "como equipo",sum(r[2][0]==1 for r in d))
    for j,k in enumerate(("captura","monitor"),1):
        verdad={i for i,t in enumerate(tipos) if t==k or (k=="captura" and t=="recorte")}
        si={i for i,r in datos.items() if r[j][0]==1}
        dudas=sum(d[j][0]==0 for d in datos.values())
        vp,fp,fn=len(si&verdad),len(si-verdad),len(verdad-si)
        print(k,"VP",vp,"FP",fp,"FN",fn,
              "precisión",round(100*vp/(vp+fp),2) if vp+fp else "sin positivos",
              "exhaustividad",round(100*vp/len(verdad),2),
              "pendientes",dudas,"de",n,round(100*dudas/n,2),"%")
    print("SUPERFICIES_OK · 24/24 rutas y bytes de origen intactos. Sin medios personales.")


def run(lanzador,grupo):
    assert __debug__ and os.getuid()!=0 and os.getpid()==1
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    with Laboratorio(lanzador) as l:
        tipos=list(casos(grupo,l.base))
        inicial=mapa(l.fotos)
        print("G ·",grupo,"· controles, recortes y monitores de prueba",len(tipos),flush=True)
        salida=l.hacer("superficies",limite=1400)
        assert inicial==mapa(l.fotos) and not list(l.salida.iterdir())
        informe(tipos,salida,grupo)


if __name__=="__main__":
    import argparse
    argumentos=argparse.ArgumentParser()
    argumentos.add_argument("lanzador")
    grupo=argumentos.add_mutually_exclusive_group()
    for entrada in ("ajuste","pequenas","nuevo"):
        grupo.add_argument("--"+entrada,action="store_const",dest="grupo",const=entrada)
    a=argumentos.parse_args()
    run(a.lanzador,a.grupo or "reserva")
