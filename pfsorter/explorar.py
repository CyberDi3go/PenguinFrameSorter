"""Búsqueda visual local. Sólo se revelan resultados por petición expresa.

The UI never receives embeddings. Each page has a short-lived identifier,
so late previews cannot unmask a different page or a new search.
"""
from estilo import *
from base import recinto
from frases import interpretar

def entrada_tema():
    q=campo(tr("Ej. playa al atardecer"))
    q.setInputMethodHints(Qt.ImhSensitiveData|Qt.ImhNoPredictiveText|Qt.ImhNoAutoUppercase)
    q.setAccessibleName(tr("Tema visual"))
    q.setMaxLength(121)
    return q

def tema_valido(campo):
    try:
        interpretar(campo.text())
        return True
    except Fallo:
        return False

class EntradaIA(QWidget):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.heredar=None
        self.origen=campo(tr("Carpeta con fotos y vídeos"))
        self.origen.setAccessibleName(tr("Carpeta de origen"))
        self.frase=entrada_tema()
        self.aviso=etiqueta("","menor",True)
        self.solo=QCheckBox(tr("Conservo otra copia fuera de la aplicación") if recinto.FLATPAK
                            else tr("He elegido material desechable de prueba"))
        self.avanzar=boton(tr("Revisar exclusiones   →"),self.continuar,"primario","prepararBusqueda")
        self.avanzar.setEnabled(False)
        self.elegir=boton(tr("Elegir…"),lambda:owner.elegir(self.origen,tr("Elegir carpeta de origen")),nombre="rutaBusqueda")
        for w in (self.origen,self.frase):
            w.textChanged.connect(self.validar)
            w.returnPressed.connect(self.continuar)
        self.solo.toggled.connect(self.validar)
        inicio=panel(etiqueta(tr("Tema visual"),"h2"),self.frase,
            etiqueta(tr("Describe lo que se ve. Por ejemplo, «playa al atardecer» o «vídeos de un perro». Algunas palabras se interpretan mejor en inglés."),"menor",True),
            linea(),etiqueta(tr("Buscar dentro de"),"h3"),
            fila((self.origen,1),self.elegir),self.aviso,1,espacio=12)
        seguro=panel(etiqueta(tr("Búsqueda en memoria"),"h2"),
            etiqueta(tr("●  CLIP local   ·   Sin red"),"verde",True),
            etiqueta(tr("Revisa las excepciones antes de empezar. Se analizarán las fotos y los vídeos permitidos. Puedes filtrar los resultados por tipo."),"texto",True),
            linea(),etiqueta(tr("No se guardan búsquedas, miniaturas ni un catálogo. Sin OCR, identificación de personas ni exportación."),"menor",True),
            etiqueta(tr("Las imágenes se ocultan hasta que tú decidas verlas."),"menor",True),1,espacio=12)
        self.setLayout(columna(VistaPortada(True),fila((inicio,11),(seguro,8),espacio=16),
             etiqueta(tr("Busca en una copia local sin sincronización. El origen se abre en solo lectura.") if recinto.FLATPAK else tr("Versión de prueba · Usa una carpeta local de material desechable sin sincronización."),"cuidado",True),
             fila(self.solo,1,self.avanzar),espacio=15))
        self.setMinimumWidth(690)

    def cargar(self,a):
        if a.get("carpetas_fp"):
            self.origen.setReadOnly(True)
            self.origen.setPlaceholderText(tr("Pulsa Elegir para buscar tu carpeta"))
        self.origen.setText(a.get("carpetas_fp",[""])[0])
        self.validar()

    def vaciar(self):
        self.fijar(None)
        self.origen.setText("")
        self.frase.setText("")
        self.solo.setChecked(False)

    def fijar(self,anterior):
        self.heredar=anterior
        self.origen.setReadOnly(anterior is not None or bool(self.owner.info.get("carpetas_fp")))
        self.elegir.setEnabled(anterior is None)
        self.validar()

    def validar(self):
        info=self.owner.info
        if not info:
            return
        valida=ruta_valida(self.origen.text())
        if self.heredar and self.origen.text().rstrip("/")!=self.heredar[0]:
            aviso=tr(ERRORES["CAMBIO"])
            valida=False
        elif info["swap"]:
            aviso=tr(ERRORES["RAM_NO_SEGURA"])
            valida=False
        elif not all(info["modelos"].get(k) for k in ("clip.f16","bpe.gz")):
            aviso=tr("La búsqueda requiere el modelo CLIP y su vocabulario verificados.")
            valida=False
        elif info.get("carpetas_fp") and (not info["montadas_fp"][0] or
                self.origen.text()!=info["carpetas_fp"][0]):
            aviso=tr("Falta elegir la carpeta con tus fotos y vídeos.")
            valida=False
        elif not valida and self.origen.text():
            aviso=ayuda_ruta()
        elif self.heredar:
            aviso=tr("Revisa las {0} exclusiones de esta sesión antes de buscar.",len(self.heredar[1]))
        else:
            aviso=tr("Podrás excluir varias carpetas y todas sus subcarpetas en el siguiente paso.")
        if valida and not tema_valido(self.frase):
            aviso=tr("Falta escribir el tema que quieres buscar.")
        elif valida and not self.solo.isChecked():
            aviso=tr("Falta marcar la casilla «{0}».",self.solo.text())
        self.aviso.setText(aviso)
        self.avanzar.setEnabled(valida and self.solo.isChecked() and tema_valido(self.frase))

    def continuar(self):
        if not self.avanzar.isEnabled():
            return
        p=self.origen.text().rstrip("/")
        a=self.owner.peticion("abrir",origen=p,trabajo="",memoria=True,buscar=True)
        if a is None:
            return
        if self.heredar:
            d=self.owner.peticion("marcar",ramas=self.heredar[1],ambito=self.heredar[2])
            if d is None:
                self.owner.peticion("nuevo")
                return
            a.update(exclusiones=d["ramas"],cambio=d["cambio"] or self.heredar[3],ambito=d["ambito"])
        self.fijar(None)
        self.owner.abierto(a,True)

class ImagenIA(QDialog):
    """Only keep the visible sample. Never start a second request in flight."""
    def __init__(self,owner,dato,indice):
        super().__init__(owner)
        self.setWindowTitle(tr("Vista privada"))
        self.resize(960,710)
        self.grupo=owner
        self.ronda=owner.ronda
        self.indice=indice
        self.pase=owner.pagina["pase"]
        self.pidiendo=False
        self.cerrada=False
        self.titulo=etiqueta("","h2",True)
        self.imagen=etiqueta()
        self.imagen.setAlignment(Qt.AlignCenter)
        self.imagen.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Ignored)
        self.ruta=QPlainTextEdit()
        self.ruta.setPlainText(dato["ruta"])
        self.ruta.setReadOnly(True)
        self.ruta.setTextInteractionFlags(Qt.NoTextInteraction)
        self.ruta.setFocusPolicy(Qt.NoFocus)
        self.ruta.setContextMenuPolicy(Qt.NoContextMenu)
        self.ruta.setAcceptDrops(False)
        self.ruta.setFixedHeight(58)
        self.ruta.setAccessibleName(tr("Ruta dentro del origen"))
        self.mejor=dato["mejor"]
        self.total=dato["muestras"]
        navegacion=None
        if self.total>1:
            self.posicion=etiqueta("","h3")
            self.posicion.setAlignment(Qt.AlignCenter)
            self.anterior=boton(tr("Anterior"),lambda:self.ir(self.actual-1))
            self.siguiente=boton(tr("Siguiente"),lambda:self.ir(self.actual+1))
            self.coincidencia=boton(tr("Mejor parecido  ·  {0}",self.mejor+1),lambda:self.ir(self.mejor),"instante")
            self.anterior.setToolTip(tr("Muestra anterior (flecha izquierda)"))
            self.siguiente.setToolTip(tr("Muestra siguiente (flecha derecha)"))
            for tecla,b in ((Qt.Key_Left,self.anterior),(Qt.Key_Right,self.siguiente)):
                atajo=QShortcut(QKeySequence(tecla),self)
                atajo.setAutoRepeat(False)
                atajo.activated.connect(b.click)
            navegacion=fila(self.anterior,self.posicion,self.siguiente,1,self.coincidencia)
        self.setLayout(caja([fila((self.titulo,1),boton(tr("Ocultar"),self.accept)),
            (self.imagen,1),navegacion,etiqueta(tr("Ruta dentro del origen"),"menor"),self.ruta],margen=16))
        self.privada=QTimer(self)
        self.privada.setSingleShot(True)
        self.privada.timeout.connect(self.ocultar)
        self.mostrar(dato)
        ajustar_ventana(self)
        self.privada.start(120000)

    def mostrar(self,dato):
        self.pidiendo=False
        self.actual=dato["muestra"]
        self.segundos=dato["t"]
        self.pix=imagen_rgb(dato)
        texto=tr("Vídeo") if dato["tipo"]=="video" else tr("Foto")
        if self.segundos is not None:
            texto+=tr("   ·   Muestra a los {0} s",decimal(f"{self.segundos:.2f}"))
        if dato["parcial"]:
            texto+=tr("   ·   Vista parcial")
        self.titulo.setText(texto)
        if self.total>1:
            self.posicion.setText(tr("{0} de {1}",self.actual+1,self.total))
            self.anterior.setEnabled(self.actual>0)
            self.siguiente.setEnabled(self.actual+1<self.total)
            self.coincidencia.setEnabled(self.actual!=self.mejor)
        self.ajustar()

    def keyPressEvent(self,ev):
        # A newly active modal window can receive the first keystroke
        # directly before its QShortcuts become active.
        if self.total>1 and ev.modifiers()==Qt.NoModifier and ev.key() in (Qt.Key_Left,Qt.Key_Right):
            ev.accept()
            if not ev.isAutoRepeat():
                self.ir(self.actual+(-1 if ev.key()==Qt.Key_Left else 1))
            return
        super().keyPressEvent(ev)

    def ir(self,numero):
        if self.cerrada or self.pidiendo or numero==self.actual or not 0<=numero<self.total:
            return
        pagina=self.grupo
        app=pagina.owner
        def vigente():
            return (not self.cerrada and pagina.visor is self and self.isVisible()
                    and not app.cerrando and pagina.ronda==self.ronda
                    and pagina.pagina.get("pase")==self.pase)
        if not vigente():
            return
        self.pidiendo=True
        for b in (self.anterior,self.siguiente,self.coincidencia):
            b.setEnabled(False)
        self.titulo.setText(tr("Abriendo la muestra…"))
        self.imagen.clear()
        self.pix=QPixmap()
        def recibida(d):
            if not vigente():
                return
            if (d.get("error") or d.get("muestra")!=numero or d.get("muestras")!=self.total
                    or d.get("mejor")!=self.mejor):
                pagina.ocultar()
                app.fallo(d.get("error") or "PROTECCION")
                return
            self.mostrar(d)
        app.bus.pedir("vista_ia",recibida,pase=self.pase,i=self.indice,
                      revelar=True,lado=1536,muestra=numero)

    def ajustar(self):
        if not self.pix.isNull():
            self.imagen.setPixmap(encajar(self.pix,self.imagen.size(),self))

    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        self.ajustar()

    def ocultar(self):
        if not self.cerrada:
            self.reject()

    def done(self,resultado):
        self.cerrada=True
        self.privada.stop()
        self.imagen.clear()
        self.pix=QPixmap()
        self.ruta.clear()
        self.titulo.clear()
        self.pase=None
        super().done(resultado)

class ResultadoPrivado(QToolButton):
    """Keep placeholders independent of the picture, its size and its name."""
    pix=None

    def mostrar(self,pix=None):
        # A plain QIcon keeps a small portrait taller than the tile at high
        # density. Fit it to the real pixels first. None drops the preview.
        self.pix=pix
        self.setIcon(QIcon() if pix is None or pix.isNull() else QIcon(encajar(pix,self.iconSize(),self)))

    def paintEvent(self,ev):
        super().paintEvent(ev)
        if self.icon().isNull() and self.height()>=96:
            p=QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QPen(QColor(tinta("#90a9ac")),1.8))
            c=self.width()/2
            y=self.height()/2-29
            p.drawRoundedRect(QRectF(c-9,y-4,18,14),3,3)
            p.drawArc(QRectF(c-5.5,y-12,11,16),0,180*16)
            p.drawLine(QPointF(c,y+1),QPointF(c,y+5))
            p.end()

    def rotular(self,texto):
        # Keep the full label accessible even when the narrow layout needs a
        # shorter caption. Never carry the previous preview's time into a lock.
        self.completo=texto
        self.setAccessibleName(texto)
        self.ajustar_texto()

    def ajustar_texto(self):
        texto=getattr(self,"completo","")
        ancho=self.width()-46
        if self.fontMetrics().horizontalAdvance(texto)>ancho:
            texto=texto.replace("   ·   "," · ")
        if self.fontMetrics().horizontalAdvance(texto)>ancho and not self.icon().isNull():
            texto=texto.partition(" · ")[2] or texto
        self.setText(texto)

    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        self.ajustar_texto()
        self.setIconSize(QSize(max(80,self.width()-24),max(38,self.height()-43)))
        if self.pix is not None:
            self.mostrar(self.pix)

class ResultadosIA(QWidget):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.visor=None
        self.frase=entrada_tema()
        self.buscar=boton(tr("Buscar"),self.cambiar,"primario","nuevaFrase")
        self.tipo=opciones([(tr("Fotos y vídeos"),""),(tr("Solo fotos"),"foto"),(tr("Solo vídeos"),"video")])
        self.tipo.setMinimumWidth(max(178,58+max(self.tipo.fontMetrics().horizontalAdvance(
            self.tipo.itemText(i)) for i in range(self.tipo.count()))))
        self.aviso=etiqueta("","menor",True)
        self.contador=etiqueta("","h3",True)
        self.progreso=etiqueta("","verde",True)
        self.titulo=etiqueta(tr("Búsqueda visual"),"h1")
        self.pausa=boton(tr("Pausa"),self.pausar)
        self.volver=boton(tr("Editar exclusiones"),self.editar)
        self.salir=boton(tr("Cerrar búsqueda"),owner.nuevo)
        self.revelar=boton(tr("Mostrar página"),self.mostrar,"alerta","revelarIA")
        self.actualizar=boton(tr("Actualizar"),self.refrescar)
        self.ampliar=QCheckBox(tr("Incluir parecidos débiles"))
        self.ampliar.setToolTip(tr("Incluye también los archivos con menor parecido, ordenados por similitud."))
        self.anterior=boton("‹",lambda:self.avanzar(-12))
        self.siguiente=boton("›",lambda:self.avanzar(12))
        self.anterior.setAccessibleName(tr("Página anterior"))
        self.siguiente.setAccessibleName(tr("Página siguiente"))
        for b in (self.anterior,self.siguiente):
            b.setFixedWidth(40)
        self.grupo=QWidget()
        self.tarjetas=[]
        mosaico=QGridLayout(self.grupo)
        mosaico.setContentsMargins(0,0,0,0)
        mosaico.setSpacing(8)
        for i in range(12):
            b=ResultadoPrivado()
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Ignored)
            b.setMinimumSize(124,76)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _,j=i:self.ver(j))
            self.tarjetas.append(b)
            mosaico.addWidget(b,i//4,i%4)
        self.vacio=etiqueta("","menor",True)
        self.vacio.setAlignment(Qt.AlignCenter)
        self.centro=QStackedWidget()
        self.centro.addWidget(self.vacio)
        self.centro.addWidget(self.grupo)
        self.privada=QTimer(self)
        self.privada.setSingleShot(True)
        self.privada.timeout.connect(self.ocultar)
        QApplication.instance().applicationStateChanged.connect(self.activacion)
        self.setLayout(columna(fila(self.titulo,1,self.pausa,self.volver,self.salir),
               fila((self.frase,1),self.tipo,self.buscar),
               fila((self.progreso,1),self.ampliar,self.actualizar),self.aviso,(self.centro,1),
               fila((self.contador,1),self.revelar,self.anterior,self.siguiente),
               etiqueta(tr("Orden por parecido visual. Puede haber resultados aunque el tema no aparezca. Los vídeos se revisan por muestras."),"menor",True)))
        self.ronda=0
        self.vaciar()
        self.frase.textChanged.connect(self.escribir)
        self.frase.returnPressed.connect(self.cambiar)
        self.tipo.currentIndexChanged.connect(self.filtrar)
        self.ampliar.toggled.connect(self.refrescar)

    def activacion(self,estado):
        if estado!=Qt.ApplicationActive:
            self.ocultar()

    def ocultar(self):
        self.ronda+=1
        self.privada.stop()
        self.visible=False
        self.revelar.setText(tr("Mostrar página"))
        if isinstance(self.visor,ImagenIA):
            self.visor.ocultar()
        for b in self.tarjetas:
            b.mostrar()
            b.rotular(b.property("rotulo") or "")

    def descartar(self):
        self.ocultar()
        self.pagina={}
        self.centro.setCurrentIndex(0)
        self.revelar.setEnabled(False)
        self.anterior.setEnabled(False)
        self.siguiente.setEnabled(False)
        self.actualizar.setEnabled(False)
        self.contador.setText("")

    def vaciar(self):
        self.datos=None
        self.ordenando=True
        self.pendiente=True
        self.pos=0
        self.ultimo=-1
        self.descartar()
        self.frase.setText("")
        self.progreso.clear()
        self.aviso.clear()

    def preparar(self,texto):
        self.vaciar()
        self.frase.setPlaceholderText(tr("Ej. playa al atardecer"))
        self.frase.setText(texto)
        self.frase.setEnabled(False)
        self.tipo.setEnabled(False)
        self.ampliar.setChecked(False)
        self.ampliar.setEnabled(False)
        self.buscar.setEnabled(False)
        self.pausa.setEnabled(False)
        self.vacio.setText(tr("Preparando CLIP y el lector de solo lectura…"))

    def escribir(self):
        self.pendiente=True
        self.pos=0
        self.descartar()
        self.vacio.setText(tr("Escribe un tema breve y pulsa Buscar."))
        self.validar()

    def validar(self):
        lista=self.datos and not self.ordenando
        self.frase.setEnabled(bool(lista and self.datos["busqueda"]["repetir"]))
        self.tipo.setEnabled(bool(lista and not self.pendiente))
        self.ampliar.setEnabled(self.tipo.isEnabled())
        self.buscar.setEnabled(bool(lista and not self.datos["pausa"] and self.pendiente and tema_valido(self.frase)))

    def cambiar(self):
        if not self.buscar.isEnabled():
            return
        d=self.owner.peticion("nueva_frase",frase=self.frase.text())
        if d is not None:
            self.frase.setText(self.frase.text())
            self.descartar()
            self.owner.trabajando=True
            self.owner.navegacion()
            self.cargar(d)

    def pausar(self):
        if self.datos and self.datos["trabajando"]:
            a=self.owner.peticion("pausa",valor=not self.datos["pausa"])
            if a:
                self.cargar(a)

    def cargar(self,a):
        self.datos=a
        p=a["progreso"]
        d=a["busqueda"]
        self.pausa.setText(tr("Continuar") if a["pausa"] else tr("Pausa"))
        self.pausa.setEnabled(a["trabajando"] and not d["preparando"])
        fase=tr("En pausa") if a["pausa"] else tr(p["fase"])
        self.progreso.setText(tr("{0}   ·   {1} fotos   ·   {2} vídeos",fase,formato(p["n_foto"]),formato(p["n_video"])))
        self.aviso.setText(tr("{0} rutas vistas   ·   {1} omitidas   ·   {2} incidencias   ·   {3} vistas parciales   ·   {4} en RAM",
                     formato(p["rutas"]),formato(d["omitidas"]),formato(p["incidencias"]),formato(d["parciales"]),bytes_humanos(d["bytes"])))
        if not d["repetir"]:
            self.aviso.setText(self.aviso.text()+tr("   ·   Para otro tema, vuelve a las exclusiones e inicia un nuevo recorrido."))
        if d["preparando"]:
            self.ordenando=True
            self.descartar()
            self.vacio.setText(fase+"…")
        elif self.ordenando:
            self.ordenando=self.pendiente=False
            self.tipo.blockSignals(True)
            self.tipo.setCurrentIndex(max(0,self.tipo.findData(d["tipo"])))
            self.tipo.blockSignals(False)
        elif self.pendiente and not d["repetir"]:
            # A user may be typing as the visual descriptor budget runs out.
            # Keep completed results available without retaining a history.
            self.frase.setText("")
            self.frase.setPlaceholderText(tr("Resultados de la búsqueda en curso"))
            self.pendiente=False
        self.validar()
        if not self.ordenando and not self.pendiente:
            # Only the masked first page may refresh automatically. Keep
            # disclosed content and later pages stable until explicitly changed.
            if self.ultimo!=d["disponibles"] or not self.pagina:
                if not self.pagina or not (self.visible or self.pos or self.visor or
                                           any(b.isDown() for b in self.tarjetas)):
                    self.cargar_pagina()
                else:
                    self.actualizar.setEnabled(True)
        if a["trabajando"]:
            self.owner.timer.start()
        else:
            self.owner.fin()

    def refrescar(self):
        if not self.ordenando and not self.pendiente:
            self.pos=0
            self.cargar_pagina()

    def filtrar(self):
        self.refrescar()

    def cargar_pagina(self):
        self.descartar()
        p=self.owner.peticion("pagina_ia",tipo=self.tipo.currentData(),pos=self.pos,ampliar=self.ampliar.isChecked())
        if p is None:
            return
        self.pagina=p
        self.ultimo=self.datos["busqueda"]["disponibles"]
        total=p["total"]
        for i,b in enumerate(self.tarjetas):
            b.setVisible(i<len(p["filas"]))
            if i>=len(p["filas"]):
                continue
            foto=p["filas"][i]["tipo"]=="foto"
            s=tr("{0}   ·   Ver foto",formato(i+1+self.pos)) if foto else tr("{0}   ·   Ver vídeo",formato(i+1+self.pos))
            b.setProperty("rotulo",s)
            b.rotular(s)
        if total:
            self.centro.setCurrentIndex(1)
            self.contador.setText(tr("{0}–{1} de {2}   ·   Privados",formato(self.pos+1),formato(self.pos+len(p["filas"])),formato(total))+
                   tr("   ·   {0} cercanos",formato(p["cercanos"])))
            self.revelar.setEnabled(True)
        elif p["disponibles"]:
            self.vacio.setText(tr("Sin coincidencias claras. Prueba otro tema o activa «Incluir parecidos débiles»."))
        else:
            self.vacio.setText(tr("Todavía no hay resultados para este filtro.") if self.datos["trabajando"] else
                              tr("No hay resultados para este filtro. Comprueba el tipo de archivo y las exclusiones."))
        self.anterior.setEnabled(self.pos>0)
        self.siguiente.setEnabled(self.pos+12<total)

    def avanzar(self,salto):
        self.pos=max(0,self.pos+salto)
        self.cargar_pagina()

    def mostrar(self):
        if self.visible:
            self.ocultar()
            return
        pase=self.pagina.get("pase")
        self.visible=True
        if not confirmar(self,tr("Mostrar resultados privados"),
             tr("Se mostrarán hasta doce imágenes de esta página durante dos minutos. Comprueba que solo tú ves la pantalla."),tr("Mostrar")):
            self.ocultar()
            return
        if pase!=self.pagina.get("pase") or not self.visible:
            self.ocultar()
            return
        self.revelar.setText(tr("Ocultar"))
        self.privada.start(120000)
        self.miniatura(0,self.ronda)

    def miniatura(self,i,ronda):
        if not self.visible or ronda!=self.ronda or i>=len(self.pagina.get("filas",[])):
            return
        def lista(d):
            if ronda!=self.ronda or not self.visible or self.owner.cerrando:
                return
            b=self.tarjetas[i]
            if d.get("error"):
                if d["error"] in REVOCAR_VISTA:
                    self.ocultar()
                    self.owner.fallo(d["error"])
                    return
                b.rotular(tr("Sin vista"))
            else:
                b.mostrar(imagen_rgb(d))
                s=tr("Foto") if d["tipo"]=="foto" else tr("Vídeo")
                if d["t"] is not None:
                    s+=tr("   ·   {0} s",decimal(f'{d["t"]:.1f}'))
                b.rotular(formato(self.pos+i+1)+"   ·   "+s)
            self.miniatura(i+1,ronda)
        self.owner.bus.pedir("vista_ia",lista,pase=self.pagina["pase"],i=self.pagina["filas"][i]["i"],revelar=True,lado=384)

    def ver(self,i):
        if self.visor or i>=len(self.pagina.get("filas",[])):
            return
        # Freeze the visible ranking while waiting for one explicit preview.
        self.visor=True
        ronda=self.ronda
        try:
            d=self.owner.peticion("vista_ia",pase=self.pagina["pase"],i=self.pagina["filas"][i]["i"],revelar=True,lado=1536)
            if d and ronda==self.ronda and not self.owner.cerrando:
                self.visor=ImagenIA(self,d,self.pagina["filas"][i]["i"])
                del d
                self.visor.exec_()
                self.visor.setParent(None)
        finally:
            self.visor=None

    def editar(self):
        if self.owner.trabajando and not confirmar(self,tr("Editar exclusiones"),
              tr("Se detendrá la búsqueda y se descartarán los resultados en memoria."),tr("Detener")):
            return
        self.owner.editar_busqueda()
