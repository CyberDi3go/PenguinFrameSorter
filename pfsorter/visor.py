"""Visor de detalle, comparación y decisiones de catálogo. Los píxeles solo residen en RAM."""
from estilo import *
from idioma import fecha_legible
from conceptos import RAZONES,muestra_tema

def relacion_legible(clase):
    """Qué acompaña a la foto, sin las siglas internas del catálogo."""
    return {"LIVE":tr("Foto en movimiento, con su vídeo"),"RAW_JPEG":tr("La misma toma en RAW y en JPEG")}.get(
        clase,tr("Tiene un archivo de ajustes ({0})",clase))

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
        self.setObjectName("visor")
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
        tam=QSizeF(self.pix.size())*(self.zoom/100/d) if self.zoom else self.viewport().size()-QSize(6,6)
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
    return "\n".join(x for x in (tam+duracion,fecha_legible(d.get("fecha","")) or tr("Fecha desconocida"),d.get("dispositivo")) if x)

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
        if g.owner.ocultar and any(g.filas[i]["privado"] for i in indices) and not confirmar(g,tr("Hay una foto oculta"),
              tr("Una de las dos tiene contenido sensible. Comprueba que nadie más ve la pantalla."),tr("Mostrar ambos")):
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
            t=etiqueta(m["ruta"],"menor",True)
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
        self.setWindowTitle("Penguin Frame Sorter")
        # Si algo ha cambiado, la galería vuelve a contar al cerrar.
        self.cambios=False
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
        self.privada=boton(tr("Mostrar"),self.abrir_privada,"primario")
        self.preferir=boton(tr("Dejar esta como la buena"),self.representar)
        self.copias=boton(tr("Ver sus ubicaciones"),self.rutas)
        self.mover=boton(tr("Mover a…"),self.mover_a,nombre="moverVisor")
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
        self.anterior=simbolo(boton("",lambda:self.ir(-1),"plano"),"atras",tr("Anterior (flecha izquierda)"))
        self.siguiente=simbolo(boton("",lambda:self.ir(1),"plano"),"sigue",tr("Siguiente (flecha derecha)"))
        lateral=panel(self.privada,etiqueta(tr("Carpeta"),"ceja"),self.categorias,self.mover,linea(),
                      etiqueta(tr("Datos"),"ceja"),self.info,self.vinculos,self.info2,1,self.preferir,self.copias,self.alerta,margen=16,espacio=11)
        lateral.setFixedWidth(275)
        scroll=QScrollArea()
        scroll.setWidget(lateral)
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(292)
        top=fila(self.anterior,self.posicion,self.siguiente,1,self.titulo,1,
                 etiqueta("Zoom","menor"),self.zoom,boton(tr("Cerrar"),self.accept))
        centro=fila((self.im,1),scroll)
        self.apartar=boton(tr("Apartar"),lambda:self.decidir(-1))
        self.apartar.setToolTip(tr("Solo la marca. No borra ni mueve el original. Tecla A."))
        self.conservar=boton(tr("Conservar"),lambda:self.decidir(1))
        self.conservar.setToolTip(tr("Tecla C."))
        abajo=fila(1,self.apartar,self.conservar,simbolo(boton("",self.deshacer,"plano"),"deshacer",tr("Deshacer el último cambio (Ctrl+Z)")),1)
        self.setLayout(caja([top,centro,self.mini,abajo],margen=18,espacio=12))
        for tecla,accion in (("Left",lambda:self.ir(-1)),("Right",lambda:self.ir(1)),
                             ("A",lambda:self.decidir(-1)),("C",lambda:self.decidir(1))):
            QShortcut(QKeySequence(tecla),self,activated=accion).setAutoRepeat(False)
        QShortcut(QKeySequence("Ctrl+Z"),self,activated=self.deshacer)
        QShortcut(QKeySequence("Space"),self,activated=self.alternar)
        self.cargar()

    def keyPressEvent(self,ev):
        # Al volver de otro diálogo, el compositor puede entregar el evento
        # directamente al visor antes de reactivar sus atajos de ventana.
        teclas={Qt.Key_Left:lambda:self.ir(-1),Qt.Key_Right:lambda:self.ir(1),
                Qt.Key_A:lambda:self.decidir(-1),Qt.Key_C:lambda:self.decidir(1)}
        if ev.key() in teclas and ev.modifiers()==Qt.NoModifier:
            ev.accept()
            if not ev.isAutoRepeat():
                teclas[ev.key()]()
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
        oculta=r["privado"] and self.g.owner.ocultar
        self.privada.setVisible(oculta)
        self.mover.hide()
        self.preferir.hide()
        self.copias.hide()
        self.titulo.setText(tr("Contenido oculto") if oculta else "")
        self.alerta.clear()
        self.zoom.setValue(0)
        self.timeline.setValue(0)
        self.pos=0
        self.peli.setText(tr("▶ Reproducir"))
        if oculta:
            self.info.setText(tr("Has elegido ocultar lo sensible en Opciones."))
            self.im.limpiar(tr("Contenido oculto"))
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
        self.mover.show()
        m=d["meta"]
        self.titulo.setText(QFontMetrics(tipografia(17,True)).elidedText(d["ruta"].rsplit("/",1)[-1],Qt.ElideMiddle,315))
        self.info.setText(descripcion(d)+"\n"+bytes_humanos(d["tam"])+"  ·  "+d["formato"].upper())
        self.categorias.setText("\n".join(self.g.nombres.get(k,"")+("" if ok else tr("  ·  dudosa")) for k,v,motivo,ok in d["etiquetas"][:4]
                                          if ok>=0) or tr("Sin tema"))
        notas=[]
        if m.get("codec"):
            equipo=m.get("decodificador","")
            notas.append(tr("Códec · {0}",m["codec"].upper()))
            if equipo and equipo!=m["codec"]:
                notas.append(tr("Decodificador · {0}",equipo))
        if d["relaciones"]:
            notas+=sorted({relacion_legible(z[2])+(tr(" · por revisar") if not z[3] else "") for z in d["relaciones"]})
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
        otras=d["grupo"]["n"]-1
        self.info2.setText("\n".join(x for x in (
                tr("{0} copias idénticas más",formato(otras)) if otras>1 else tr("1 copia idéntica más") if otras else "",
                tr("Lleva la ubicación GPS") if m.get("gps") else "") if x))
        self.info2.setVisible(bool(self.info2.text()))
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
        self.cargar()
    def representar(self):
        if self.dato and self.g.accion("principal",self.u,grupos=[self.dato["gid"]]):
            self.cambios=True
            self.preferir.hide()
            self.alerta.setText(tr("Esta irá a su tema. Las demás, a Repetidas apartadas."))
    def mover_a(self):
        from galeria import MoverA
        d=MoverA(self.g)
        if d.exec_() and d.k and self.dato and self.g.accion("mover",1,d.k,grupos=[self.dato["gid"]]):
            self.cambios=True
            self.categorias.setText(self.g.nombres.get(d.k) or tr("Carpeta nueva"))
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
            self.cambios=True
            if self.g.pos+self.indice+1>=self.g.total:
                self.accept()
            else:
                self.ir(1)
    def deshacer(self):
        resultado=self.g.owner.peticion("accion",accion="deshacer")
        if resultado and resultado["cambios"]:
            self.cambios=True
            self.alerta.setText(tr("Cambio deshecho"))
        elif resultado:
            self.alerta.setText(tr("No hay cambios que deshacer."))
