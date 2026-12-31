"""Visor de detalle, comparación y decisiones de catálogo. Los píxeles solo residen en RAM."""
from estilo import *
from conceptos import RAZONES,muestra_tema

class Lienzo(QScrollArea):
    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignCenter)
        self.img=etiqueta("","menor")
        self.img.setAlignment(Qt.AlignCenter)
        self.setWidget(self.img)
        self.pix=None
        self.zoom=0
        self.setMinimumSize(250,190)
        self.setStyleSheet("QScrollArea {background:#0b1115;border:1px solid #25333a;border-radius:12px;}")
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        self.dibujar()
    def limpiar(self,s=""):
        self.pix=None
        self.img.clear()
        self.img.setText(s)
        self.img.adjustSize()
    def mostrar(self,z):
        self.pix=imagen_rgb(z)
        self.dibujar()
    def dibujar(self,*_):
        if not self.pix or self.pix.isNull():
            return
        # Al 100 %, un píxel de la muestra ocupa un píxel de la pantalla.
        d=self.devicePixelRatioF()
        tam=self.pix.size()*(self.zoom/100/d) if self.zoom else self.viewport().size()-QSize(6,6)
        w=encajar(self.pix,tam,self)
        self.img.resize(w.size()/d)
        self.img.setPixmap(w)
    def cambiar(self,z):
        self.zoom=z if z>=25 else 0
        self.dibujar()

def descripcion(m):
    d=m["meta"]
    tam=f'{d.get("w","?")} × {d.get("h","?")} px'
    duracion=f'   ·   {d["duracion"]:.2f} s' if d.get("duracion") else ""
    return (tam+duracion+"\n"+(d.get("fecha") or tr("Fecha desconocida"))+
            "\n"+(d.get("dispositivo") or tr("Dispositivo desconocido"))+
            tr("\nNitidez ")+str(d.get("nitidez","—"))+tr("  ·  Luz ")+str(d.get("luz","—")))

class Comparar(QDialog):
    def __init__(self,g,indices):
        super().__init__(g)
        self.setWindowTitle(tr("Comparación sin modificar los originales"))
        self.vigente=True
        self.resize(1240,780)
        h=fila()
        zoom=deslizador(0,225,0)
        revision=g.revision
        identificadores=[g.filas[i]["u"] for i in indices]
        if any(g.filas[i]["privado"] for i in indices) and not confirmar(g,tr("Comparación privada"),
              tr("La selección incluye elementos protegidos. Abre ambos solo en un lugar privado."),tr("Mostrar ambos")):
            QTimer.singleShot(0,self.reject)
            return
        # A failed detail request can clear the entire gallery. Do not start
        # either preview until all details have been authorized and checked.
        if g.revision!=revision:
            QTimer.singleShot(0,self.reject)
            return
        vistas=[]
        for u in identificadores:
            im=Lienzo()
            zoom.valueChanged.connect(im.cambiar)
            m=g.owner.peticion("detalle",u=u,revelar=True)
            if not m or g.revision!=revision:
                QTimer.singleShot(0,self.reject)
                return
            t=etiqueta(m["ruta"],"h3",True)
            h.addWidget(panel(t,(im,1),etiqueta(descripcion(m),"texto",True),margen=14),1)
            vistas.append((im,u))
        self.setLayout(caja([fila(etiqueta(tr("Comparar"),"h2"),1,etiqueta(tr("Ampliación")),zoom,boton(tr("Cerrar"),self.accept)),h],margen=17))
        def aplicar(z,img):
            if not self.vigente:
                return
            if z.get("error") in REVOCAR_VISTA:
                self.reject()
                g.owner.fallo(z["error"])
            elif "_bin" in z:
                img.mostrar(z)
            else:
                img.limpiar(tr("Sin previsualización"))
        for im,u in vistas:
            if self.vigente:
                g.owner.bus.pedir("vista",lambda z,img=im:aplicar(z,img),u=u,revelar=True,lado=2048)

    def done(self,n):
        self.vigente=False
        for cuadro in self.findChildren(Lienzo):
            cuadro.limpiar()
        super().done(n)
        self.deleteLater()

class Visor(QDialog):
    def __init__(self,g,i):
        super().__init__(g)
        self.setWindowTitle(tr("Penguin Frame Sorter  ·  Revisión"))
        self.resize(1180,780)
        self.g=g
        self.indice=i
        self.destino=None
        self.num=0
        self.dato=None
        self.activo=False
        self.esperando=False
        self.pos=0
        self.reproducir=QTimer(self)
        self.reproducir.timeout.connect(self.cuadro)
        self.titulo=etiqueta("","h2")
        self.posicion=etiqueta("","menor")
        self.info=etiqueta("","texto",True)
        self.categorias=etiqueta("","texto",True)
        self.info2=etiqueta("","menor",True)
        self.vinculos=etiqueta("","ambar",True)
        self.alerta=etiqueta("","menor",True)
        self.im=Lienzo()
        self.privada=boton(tr("Abrir contenido privado"),self.abrir_privada,"alerta")
        self.preferir=boton(tr("Usar como principal"),self.representar)
        self.copias=boton(tr("Rutas y componentes"),self.rutas)
        self.zoom=deslizador(0,240,0)
        self.zoom.setMaximumWidth(130)
        self.zoom.valueChanged.connect(self.im.cambiar)
        self.timeline=deslizador(0,1000,0)
        self.timeline.sliderReleased.connect(self.saltar)
        self.peli=boton(tr("▶ Reproducir"),self.alternar)
        self.momentos=opciones([])
        self.momentos.setMaximumWidth(360)
        self.momentos.activated.connect(self.momento)
        self.reloj=etiqueta("","menor")
        self.mini=panel(fila(self.peli,(self.timeline,1),self.reloj,self.momentos),margen=8,estilo="borde")
        self.anterior=boton("‹",lambda:self.ir(-1))
        self.siguiente=boton("›",lambda:self.ir(1))
        lateral=panel(self.privada,self.info,linea(),etiqueta(tr("ETIQUETAS Y EVIDENCIA"),"ceja"),
                      self.categorias,self.vinculos,self.info2,1,self.preferir,self.copias,self.alerta,margen=16,espacio=11)
        lateral.setFixedWidth(275)
        scroll=QScrollArea()
        scroll.setWidget(lateral)
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(292)
        top=fila(self.anterior,self.posicion,self.siguiente,1,self.titulo,1,
                 etiqueta("Zoom","menor"),self.zoom,boton(tr("Cerrar"),self.accept))
        centro=fila((self.im,1),scroll)
        abajo=fila(boton(tr("←   Apartar"),lambda:self.decidir(-1)),boton(tr("↓   Después"),lambda:self.decidir(0)),
                    boton(tr("Conservar   →"),lambda:self.decidir(1),"primario"),1,boton(tr("Deshacer"),self.deshacer))
        self.setLayout(caja([top,centro,self.mini,abajo],margen=18,espacio=12))
        for tecla,v in [("Left",-1),("Down",0),("Right",1)]:
            QShortcut(QKeySequence(tecla),self,activated=lambda v=v:self.decidir(v)).setAutoRepeat(False)
        QShortcut(QKeySequence("Ctrl+Z"),self,activated=self.deshacer)
        QShortcut(QKeySequence("Space"),self,activated=self.alternar)
        self.cargar()

    def keyPressEvent(self,ev):
        # Al volver de otro diálogo, el compositor puede entregar el evento
        # directamente al visor antes de reactivar sus atajos de ventana.
        flechas={Qt.Key_Left:-1,Qt.Key_Down:0,Qt.Key_Right:1}
        if ev.key() in flechas and ev.modifiers()==Qt.NoModifier:
            ev.accept()
            if not ev.isAutoRepeat():
                self.decidir(flechas[ev.key()])
            return
        super().keyPressEvent(ev)

    def detener(self):
        self.activo=False
        self.reproducir.stop()
        self.num+=1
        self.im.limpiar()
    def done(self,n):
        self.detener()
        self.dato=None
        super().done(n)
        self.deleteLater()
    def cargar(self):
        self.detener()
        self.dato=None
        self.esperando=False
        r=self.g.filas[self.indice]
        self.u=r["u"]
        self.posicion.setText(tr("{0} de {1}",formato(self.g.pos + self.indice + 1), formato(self.g.total)))
        self.anterior.setEnabled(self.g.pos+self.indice>0)
        self.siguiente.setEnabled(self.g.pos+self.indice+1<self.g.total)
        self.info.clear()
        self.info2.clear()
        self.categorias.clear()
        self.vinculos.clear()
        self.mini.hide()
        self.momentos.clear()
        self.reloj.clear()
        self.privada.setVisible(r["privado"])
        self.preferir.hide()
        self.copias.hide()
        self.titulo.setText(tr("Revisión privada") if r["privado"] else tr("Vista ampliada"))
        self.alerta.setText(tr("Estas marcas solo cambian el catálogo."))
        self.zoom.setValue(0)
        self.timeline.setValue(0)
        self.pos=0
        self.peli.setText(tr("▶ Reproducir"))
        if r["privado"]:
            self.info.setText(tr("La imagen y sus datos permanecen ocultos hasta que decidas abrirlos."))
            self.im.limpiar(tr("Contenido protegido"))
        else:
            self.abrir_privada()
    def abrir_privada(self):
        d=self.g.owner.peticion("detalle",u=self.u,revelar=True)
        if not d:
            if not self.g.filas:
                self.detener()
                QTimer.singleShot(0,self.reject)
            return
        self.dato=d
        self.privada.hide()
        m=d["meta"]
        self.titulo.setText(QFontMetrics(tipografia(17,True)).elidedText(d["ruta"].rsplit("/",1)[-1],Qt.ElideMiddle,315))
        self.info.setText(descripcion(d)+"\n"+bytes_humanos(d["tam"])+"  ·  "+d["formato"].upper())
        self.categorias.setText("\n\n".join(self.g.nombres[k]+(tr(" · Candidata") if not ok else
            tr(" · Tema principal") if d["tema"]==k else "")+
            "\n"+tr(RAZONES.get(motivo,""))+"  ·  "+(tr("alta") if v>=.75 else tr("media") if v>=.48 else tr("baja"))
            for k,v,motivo,ok in d["etiquetas"][:8]) or tr("Sin clasificar"))
        notas=[]
        if m.get("codec"):
            equipo=m.get("decodificador","")
            notas.append(tr("Códec · {0}",m["codec"].upper()))
            if equipo and equipo!=m["codec"]:
                notas.append(tr("Decodificador · {0}",equipo))
        if d["relaciones"]:
            notas.append(" · ".join(sorted(set(tr(z[2])+(tr(" por revisar") if not z[3] else "") for z in d["relaciones"]))))
        if m.get("movimiento"):
            notas.append(tr("Movimiento integrado · ")+m["video_integrado"] if m.get("video_integrado") else tr("Foto con movimiento · solo imagen fija"))
        if m.get("solo_previa"):
            notas.append(tr("Solo previsualización RAW") if d["formato"]=="raw" else tr("Solo se analizó la imagen principal"))
        elif m.get("secuencia") or m.get("cuadros",1)>1:
            notas.append((str(m["cuadros"])+tr(" cuadros") if m.get("cuadros") else tr("Secuencia"))+
                    (tr(" · tiempos aproximados") if m.get("tiempo_estimado") else tr(" · muestreo")))
        if m.get("muestras_omitidas"):
            notas.append(tr("No se pudieron leer todos los fotogramas solicitados."))
        if d["grupo"]["estado"]!="OK":
            notas.append(tr("Análisis incompleto"))
        if d["firma"][-1]>1:
            notas.append(tr("Enlace físico compartido"))
        self.vinculos.setText("\n".join(notas))
        self.info2.setText(m.get("lector","")+" · "+str(d["grupo"]["n"])+tr(" rutas idénticas\n")+
                (tr("OCR evaluado") if d["ocr"] else tr("Sin OCR"))+
                (tr("\nGPS en el archivo") if m.get("gps") else "")+
                (tr("\nPerfil ICC") if m.get("icc") else ""))
        self.preferir.setVisible(d["grupo"]["primero"]!=self.u)
        self.copias.show()
        self.duracion=float(m.get("duracion",0))
        if self.duracion>0:
            self.mini.show()
            self.momentos.clear()
            tema=self.g.ultimo_filtro.get("k",0) if d["tipo"]=="video" else 0
            elegido=muestra_tema(d["momentos"],tema,self.duracion)
            for segundo,clases in d["momentos"]:
                orden=sorted(clases,key=lambda k:k!=tema)
                self.momentos.addItem(f"{segundo:.1f} s  "+" · ".join(self.g.nombres.get(k,"") for k in orden[:2]),segundo)
            self.momentos.setVisible(bool(d["momentos"]))
            if elegido is not None:
                self.momentos.setCurrentIndex(elegido)
                self.pos=float(self.momentos.currentData())
                self.timeline.setValue(int(1000*self.pos/self.duracion))
                self.alerta.setText(tr("Muestra del tema elegido. Vídeo sin sonido. La detección puede fallar."))
            else:
                self.alerta.setText(tr("Reproducción visual sin sonido. Los momentos son una muestra."))
        self.cuadro()
    def cuadro(self):
        if self.esperando or not self.dato:
            return
        self.esperando=True
        rev=self.num
        instante=self.pos
        if self.duracion:
            self.reloj.setText(f"{self.pos:.1f} / {self.duracion:.1f} s")
        def ver(z):
            if rev!=self.num:
                return
            self.esperando=False
            if z.get("error") in REVOCAR_VISTA:
                self.reject()
                self.g.owner.fallo(z["error"])
                return
            if "_bin" in z:
                self.im.mostrar(z)
            else:
                self.activo=False
                self.reproducir.stop()
                self.im.limpiar(tr("No se pudo mostrar este medio."))
            if self.activo:
                self.pos+=.15
                if self.pos>=self.duracion:
                    self.pos=0
                    self.alternar()
                self.timeline.setValue(int(1000*self.pos/self.duracion))
        self.g.owner.bus.pedir("vista",ver,u=self.u,revelar=True,lado=960 if self.activo else 2048,t=instante)
    def momento(self):
        self.pos=float(self.momentos.currentData())
        self.timeline.setValue(int(1000*self.pos/self.duracion))
        self.cuadro()
    def saltar(self):
        self.pos=max(0,min(self.duracion-.1,self.duracion*self.timeline.value()/1000))
        self.cuadro()
    def alternar(self):
        if not self.dato or not self.duracion:
            return
        self.activo=not self.activo
        if self.activo:
            self.reproducir.start(145)
        else:
            self.reproducir.stop()
        self.peli.setText(tr("Pausar") if self.activo else tr("▶ Reproducir"))
    def ir(self,delta):
        nuevo=self.indice+delta
        if not 0<=nuevo<len(self.g.filas):
            if not 0<=self.g.pos+nuevo<self.g.total:
                return
            self.g.pagina(delta)
            if not self.g.filas:
                self.reject()
                return
            nuevo=0 if delta>0 else len(self.g.filas)-1
        self.indice=nuevo
        self.g.owner.bus.pedir("posicion",lambda _:None,pos=self.g.pos+self.indice)
        self.cargar()
    def representar(self):
        if self.dato and self.g.accion("principal",self.u,grupos=[self.dato["gid"]]):
            self.preferir.hide()
            self.alerta.setText(tr("Ahora es la principal. Las demás copias se conservan."))
    def rutas(self):
        d=self.dato
        if not d:
            return
        v=QDialog(self)
        v.setWindowTitle(tr("Rutas e integridad"))
        v.resize(865,550)
        l=QTreeWidget()
        l.setHeaderLabels([tr("Ruta o componente"),tr("Relación"),tr("Estado")])
        l.setColumnWidth(0,425)
        l.setColumnWidth(1,185)
        l.header().setStretchLastSection(True)
        pos=0
        cuenta=etiqueta("","menor")
        def ver(p):
            nonlocal pos
            r=self.g.owner.peticion("componentes",u=d["u"],pos=p,revelar=True)
            if not r:
                v.reject()
                return
            pos=p
            l.clear()
            for a in r["rutas"]:
                principal=a["u"]==d["grupo"]["primero"]
                item=QTreeWidgetItem([a["ruta"],tr("Principal") if principal else tr("Adicional"),
                                      tr("Actual") if a["u"]==self.u else ""])
                item.setData(0,Qt.UserRole,[a["u"],a["conjunto"]])
                l.addTopLevelItem(item)
                for u,ruta,tipo,clase,segura in a["enlaces"]:
                    hijo=QTreeWidgetItem([ruta,{"LIVE":"Live Photo","RAW_JPEG":tr("RAW y JPEG")}.get(clase,clase),
                                          tr("Vinculada") if segura else tr("Por revisar")])
                    hijo.setData(0,Qt.UserRole,[u if tipo!="aux" else "",a["conjunto"] if segura else ""])
                    item.addChild(hijo)
                item.setExpanded(True)
            cuenta.setText(tr("{0}–{1} de {2} rutas",pos + 1, pos + len(r['rutas']), r['total']))
            ant.setEnabled(pos>0)
            sig.setEnabled(pos+len(r["rutas"])<r["total"])
            l.setCurrentItem(l.topLevelItem(0))
            actualizar()
        def elegir(key):
            if key=="grupo":
                valor=d["gid"]
            else:
                item=l.currentItem()
                if not item:
                    return
                valor=item.data(0,Qt.UserRole)[int(key=="conjunto")]
            if valor:
                self.destino={key:valor}
                v.accept()
        def actualizar():
            item=l.currentItem()
            u,c=item.data(0,Qt.UserRole) if item else ("","")
            uno.setEnabled(bool(u))
            juntos.setEnabled(bool(c))
        ant=boton("‹",lambda:ver(pos-40))
        sig=boton("›",lambda:ver(pos+40))
        l.itemSelectionChanged.connect(actualizar)
        uno=boton(tr("Ver medio"),lambda:elegir("unica"))
        juntos=boton(tr("Ver conjunto"),lambda:elegir("conjunto"))
        v.setLayout(caja([etiqueta(tr("Copias y componentes"),"h2",True),
              etiqueta(tr("Cada ruta de primer nivel tiene el mismo tamaño, SHA-256 y contenido completo. Los componentes figuran debajo de su propia versión. Las relaciones por revisar son solo indicios."),"menor",True),
              l,fila(ant,cuenta,sig,1),fila(boton(tr("Todas las copias"),lambda:elegir("grupo")),juntos,uno,1,
                                         boton(tr("Volver"),v.reject,"primario"))],margen=20))
        ver(0)
        if v.exec_() and self.destino:
            self.accept()
        v.deleteLater()
    def decidir(self,v):
        if self.g.accion("marca",v,grupos=[self.g.filas[self.indice]["gid"]]):
            if self.g.pos+self.indice+1>=self.g.total:
                self.accept()
            else:
                self.ir(1)
    def deshacer(self):
        resultado=self.g.owner.peticion("accion",accion="deshacer")
        if resultado and resultado["cambios"]:
            self.ir(-1)
        elif resultado:
            self.alerta.setText(tr("No hay cambios que deshacer."))


class HojaPrivada(QDialog):
    """Solo una página solicitada de forma explícita. Los píxeles no vuelven a la galería."""
    def __init__(self,g):
        super().__init__(g)
        self.setWindowTitle(tr("Penguin Frame Sorter  ·  Revisión privada"))
        self.g=g
        self.n=0
        self.elegidos=[]
        self.tema=g.ultimo_filtro.get("k",0)
        self.vigente=True
        self.resize(1060,730)
        self.lista=QListWidget()
        self.lista.setViewMode(QListWidget.IconMode)
        self.lista.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.lista.setResizeMode(QListWidget.Adjust)
        self.lista.setMovement(QListWidget.Static)
        self.lista.setIconSize(QSize(217,150))
        self.lista.setGridSize(QSize(248,192))
        self.lista.setDragEnabled(False)
        self.lista.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.contador=etiqueta(tr("Abriendo la página…"),"menor")
        for i in range(len(g.filas)):
            self.lista.addItem(tr("N.º {0}",g.pos+i+1))
        self.guardar=boton(tr("Usar selección"),self.seleccionar,"primario")
        self.guardar.setEnabled(False)
        self.lista.itemSelectionChanged.connect(lambda:self.guardar.setEnabled(bool(self.lista.selectedItems())))
        self.setLayout(caja([etiqueta(tr("Revisión privada temporal"),"h2"),
            etiqueta(tr("Selecciona con Ctrl o Mayús para revisar un lote. Al cerrar se ocultan todos los elementos. La reproducción y las rutas solo se abren en el visor individual."),"cuidado",True),
            (self.lista,1),fila(self.contador,1,boton(tr("Ocultar y volver"),self.reject),self.guardar)],margen=20,espacio=15))
        QTimer.singleShot(60,self.siguiente)

    def seleccionar(self):
        self.elegidos=[self.lista.row(z) for z in self.lista.selectedItems()]
        self.accept()

    def siguiente(self):
        if not self.vigente or self.n>=len(self.g.filas):
            return
        i=self.n
        self.n+=1
        def aplicar(z):
            if not self.vigente:
                return
            if "_bin" in z:
                self.lista.item(i).setIcon(QIcon(imagen_rgb(z)))
                if "muestra_tema" in z:
                    self.lista.item(i).setText(tr("N.º {0} · muestra a {1} s",self.g.pos+i+1,f'{z["muestra_tema"]:.1f}'))
            elif z.get("error") in REVOCAR_VISTA:
                self.reject()
                self.g.owner.fallo(z["error"])
                return
            else:
                self.lista.item(i).setText(tr("Sin vista previa"))
            self.contador.setText(tr("{0} de {1} solicitudes",self.n, len(self.g.filas)))
            QTimer.singleShot(12,self.siguiente)
        self.g.owner.bus.pedir("vista",aplicar,u=self.g.filas[i]["u"],revelar=True,lado=320,tema=self.tema)

    def done(self,n):
        self.vigente=False
        self.lista.clear()
        from PyQt5.QtGui import QPixmapCache
        QPixmapCache.clear()
        super().done(n)
        self.deleteLater()
