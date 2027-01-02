"""Panel del asistente. Se le pide con palabras y la aplicación hace lo de siempre.

ES · La red solo traduce la frase a una orden con campos fijos. Aquí se convierte
en un filtro o en un cambio normal: primero se ve la lista, después se confirma y
siempre se puede deshacer. La conversación vive en memoria y se pierde al cerrar.
EN · The network only turns a phrase into an order with fixed fields. This panel
turns it into an ordinary filter or change: the list is shown first, then the
person confirms, and it can always be undone. The chat is never stored.
"""
import datetime
import re
from estilo import *
from idioma import nombre_carpeta
from temas import TEMAS,CARPETAS
import asistente
from asistente import simple
from faltas import sin_faltas
from nombres import arreglar

# Fotos elegidas por las que se puede preguntar a la vez, y las que sirven de ejemplo.
MIRADAS,MODELOS=6,12

ANCHO=372
PASO=250

class Dicho(QLabel):
    """Una frase de la conversación, siempre con el alto que pide su ancho."""
    def ajustar(self):
        self.setMinimumHeight(max(0,self.heightForWidth(self.width())))
    def resizeEvent(self,e):
        super().resizeEvent(e)
        self.ajustar()
    def changeEvent(self,e):
        super().changeEvent(e)
        if e.type() in (QEvent.StyleChange,QEvent.FontChange):
            self.ajustar()

class Entrada(QPlainTextEdit):
    """Crece con la frase. Intro envía y Mayúsculas con Intro cambia de línea."""
    enviada=pyqtSignal()
    def __init__(self):
        super().__init__()
        self.setObjectName("peticion")
        self.setPlaceholderText(tr("Pide lo que quieras de tus fotos"))
        self.setAccessibleName(self.placeholderText())
        self.setContextMenuPolicy(Qt.NoContextMenu)
        self.setAcceptDrops(False)
        self.setTabChangesFocus(True)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.textChanged.connect(self.medir)
        self.medir()
    def medir(self):
        lineas=max(1,min(5,int(self.document().size().height())))
        self.setFixedHeight(self.fontMetrics().lineSpacing()*lineas+22)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded if lineas==5 else Qt.ScrollBarAlwaysOff)
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        self.medir()
    def keyPressEvent(self,ev):
        if ev.key() in (Qt.Key_Return,Qt.Key_Enter) and not ev.modifiers()&Qt.ShiftModifier:
            self.enviada.emit()
            return
        super().keyPressEvent(ev)

class Conversacion(QFrame):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.g=owner.galeria
        self.setObjectName("charla")
        self.setFixedWidth(ANCHO)
        self.anterior=[]
        self.en_curso=None
        self.turno=0
        self.falta=None     # Cambio que espera el nombre de su carpeta.
        self.tras_caras=None  # Lo que se pidió antes de tener las caras.
        self.miradas=[]     # Fotos elegidas que faltan por mirar.
        self.pensando=None
        self.acciones=None
        self.timer=QTimer(self)
        self.timer.setInterval(PASO)
        self.timer.timeout.connect(self.mirar_estado)
        self.preguntando=self.preguntando_cotejo=False
        # Búsqueda de la que la segunda IA mira ahora lo que no estaba claro.
        self.cotejo=None
        self.reloj_cotejo=QTimer(self)
        self.reloj_cotejo.setInterval(700)
        self.reloj_cotejo.timeout.connect(self.mirar_cotejo)
        self.cuerpo=QWidget()
        self.cuerpo.setLayout(caja([1],espacio=9))
        self.cuerpo.layout().setContentsMargins(14,6,14,10)
        self.hoja=QScrollArea()
        self.hoja.setWidgetResizable(True)
        self.hoja.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.hoja.setWidget(self.cuerpo)
        self.hoja.verticalScrollBar().rangeChanged.connect(lambda _,b:self.hoja.verticalScrollBar().setValue(b))
        self.adjunto=etiqueta("","menor")
        # Una foto de fuera de la biblioteca, para buscar otras como ella.
        self.foto=False
        self.mini=QLabel()
        self.mini.setFixedSize(52,52)
        self.mini.setAlignment(Qt.AlignCenter)
        self.ficha=QFrame()
        self.ficha.setObjectName("fichaFoto")
        self.ficha.setLayout(fila(self.mini,(etiqueta(tr("Tu foto. Pídeme otras con esa persona o esa cosa."),"menor",True),1),
            simbolo(boton("",self.quitar_foto,"plano","quitarFoto"),"cerrar",tr("Quitar la foto")),espacio=8))
        self.ficha.layout().setContentsMargins(6,6,4,6)
        self.ficha.hide()
        self.badjuntar=simbolo(boton("",self.adjuntar,"plano","adjuntarFoto"),"adjuntar",tr("Enseñarle una foto de tu equipo"))
        self.badjuntar.setProperty("redondo","grande")
        self.badjuntar.setFixedSize(40,40)
        self.entrada=Entrada()
        self.entrada.enviada.connect(self.enviar)
        self.benviar=simbolo(boton("",self.enviar,"primario","enviarCharla"),"enviar",tr("Enviar (Intro)"))
        self.benviar.setProperty("redondo","grande")
        self.benviar.setFixedSize(40,40)
        self.entrada.textChanged.connect(self.habilitar)
        pie=QWidget()
        pie.setLayout(columna(self.adjunto,self.ficha,caja([(self.badjuntar,0,Qt.AlignBottom),(self.entrada,1),(self.benviar,0,Qt.AlignBottom)],True,espacio=8),espacio=5))
        pie.layout().setContentsMargins(14,6,14,14)
        self.bborrar=boton(tr("Borrar conversación"),self.borrar,"liga","borrarCharla")
        self.bborrar.setToolTip(tr("No queda nada de lo hablado. Tus fotos siguen igual."))
        cima=QWidget()
        cima.setLayout(fila(etiqueta(tr("Asistente"),"h3"),1,
            self.bborrar,
            simbolo(boton("",self.alternar,"plano","cerrarCharla"),"cerrar",tr("Ocultar el asistente (Ctrl+K)"))))
        cima.layout().setContentsMargins(16,0,8,0)
        cima.setFixedHeight(56)
        self.setLayout(columna(cima,(self.hoja,1),pie,espacio=0))
        self.layout().setContentsMargins(0,0,0,0)
        self.limpiar()
        self.hide()

    # Ventana del panel -----------------------------------------------------
    def alternar(self):
        """Lo decide la persona y se recuerda en las demás secciones y la próxima vez."""
        ver=not self.isVisible()
        self.owner.recordar(asistente=ver)
        self.mostrar() if ver else self.cerrar()
    def mostrar(self,foco=True):
        self.show()
        self.owner.plegar()
        self.owner.bcharla.setChecked(True)
        self.seleccion()
        if not foco:
            return
        self.entrada.setFocus()
        # Cargarlo ya ahorra la espera de la primera pregunta.
        if self.owner.disponible and not self.owner.trabajando and self.en_curso is None:
            self.pedir("preparar","")
    def cerrar(self):
        self.hide()
        self.owner.plegar()
        self.owner.bcharla.setChecked(False)
    def borrar(self):
        """Borrar la conversación entera. Cerrar el proceso de la IA suelta también lo que tenía en memoria."""
        self.terminar()
        self.entrada.clear()
        self.entrada.document().clearUndoRedoStacks()
        if self.foto:
            self.quitar_foto()
        self.limpiar()
        self.owner.bus.pedir("charla_fin",lambda _:None)
        self.owner.burbuja(tr("Conversación borrada"))
        self.seleccion()
        self.habilitar()
        self.entrada.setFocus()
    def limpiar(self):
        """Olvidar lo hablado. No cambia nada de la biblioteca."""
        self.dejar_cotejo(False)
        self.turno+=1
        self.tras_caras=self.falta=None
        self.anterior=[]
        self.miradas=[]
        self.frase=""
        self.pensando=self.acciones=None
        caja_=self.cuerpo.layout()
        while caja_.count()>1:
            q=caja_.takeAt(1).widget()
            if q:
                q.hide()
                q.deleteLater()
        self.decir(tr("Dime qué buscas o qué quieres cambiar. Enseño el resultado antes de tocar nada y siempre se puede deshacer."))
        fichas=[tr("Atardeceres en la playa"),tr("Documentos donde ponga factura"),tr("Vídeos en los que salga un perro")]
        self.ofrecer([(s,lambda s=s:self.enviar(s),"ficha") for s in fichas],vertical=True)
    def olvidar(self):
        """El catálogo se ha cerrado o ha cambiado."""
        self.timer.stop()
        self.en_curso=None
        self.olvidar_foto()
        self.limpiar()
        self.cerrar()

    # Burbujas ---------------------------------------------------------------
    def decir(self,texto,mia=False):
        q=Dicho()
        q.setTextFormat(Qt.PlainText)
        q.setObjectName("dicho" if mia else "respuesta")
        self.cuerpo.layout().addWidget(q,0,Qt.AlignRight if mia else Qt.AlignLeft)
        return self.escribir(q,texto)
    def escribir(self,q,texto):
        # Una palabra interminable también tiene que poder partirse.
        q.setText(re.sub(r"(\S{24})(?=\S)","\\1\u200b",texto))
        # La letra definitiva llega con el estilo. Medir antes cortaría la frase.
        q.ensurePolished()
        ancho=ANCHO-28-(44 if q.objectName()=="dicho" else 14)
        q.setWordWrap(False)
        q.setMinimumWidth(0)
        q.setMaximumWidth(16777215)
        natural=q.sizeHint().width()+2
        q.setWordWrap(True)
        q.setFixedWidth(min(ancho,natural))
        return q
    def ofrecer(self,botones,vertical=False):
        """Botones bajo la última respuesta. Los de antes dejan de servir."""
        if self.acciones is not None:
            self.acciones.hide()
            self.acciones.deleteLater()
            self.acciones=None
        if not botones:
            return
        w=QWidget()
        piezas=[boton(t,f,e,"charla-"+e) for t,f,e in botones]
        ancho=sum(b.sizeHint().width()+8 for b in piezas)
        if vertical or ancho>ANCHO-30:
            w.setLayout(caja([(b,0,Qt.AlignLeft) for b in piezas],espacio=6))
        else:
            w.setLayout(fila(*piezas,1,espacio=8))
        self.acciones=w
        self.cuerpo.layout().addWidget(w)
    def pensar(self,texto=""):
        if self.pensando is not None:
            self.pensando.hide()
            self.pensando.deleteLater()
            self.pensando=None
        if texto:
            self.pensando=self.decir(texto)
            self.pensando.setObjectName("pensando")
            self.pensando.setStyleSheet("")
            self.pensando.style().polish(self.pensando)
    def habilitar(self):
        s=self.entrada.toPlainText().strip()
        self.benviar.setEnabled(bool(s) and not self.ocupado() and len(s)<=asistente.TOPE)
    def ocupado(self):
        return self.en_curso not in (None,"preparar")
    def seleccion(self):
        """Recordar sobre qué fotos se está hablando."""
        self.badjuntar.setVisible(bool(self.owner.info.get("ventanas")))
        n=0 if self.foto else self.cuantas_elegidas()
        self.adjunto.setText(tr("Hablas de la foto elegida") if n==1 else tr("Hablas de las {0} elegidas",formato(n)) if n else "")
        self.adjunto.setVisible(bool(n))
    def cuantas_elegidas(self):
        g=self.g
        if g.interior.currentIndex()!=1 or self.owner.stack.currentIndex()!=2:
            return 0
        return g.total if g.todos.isChecked() else len(g.indices())
    def adjuntar(self):
        """La ventana del escritorio entrega una sola foto, en solo lectura."""
        if self.ocupado() or self.owner.trabajando or not self.owner.disponible:
            return
        r=self.owner.peticion("adjuntar",ingles=en_ingles(),ventana=int(self.owner.winId()))
        if r is None or r.get("cancelado"):
            return
        im=QImage(bytes(r["_bin"]),r["w"],r["h"],r["w"]*3,QImage.Format_RGB888)
        lado=int(52*self.devicePixelRatioF())
        p=QPixmap.fromImage(im).scaled(lado,lado,Qt.KeepAspectRatio,Qt.SmoothTransformation)
        p.setDevicePixelRatio(self.devicePixelRatioF())
        self.mini.setPixmap(p)
        self.foto=True
        self.ficha.show()
        self.seleccion()
        self.ofrecer([(s,lambda s=s:self.enviar(s),"ficha") for s in
                      (tr("Busca a esta persona"),tr("Busca fotos como esta"),tr("¿Qué se ve en esta foto?"))],vertical=True)
        self.entrada.setFocus()
    def quitar_foto(self):
        self.olvidar_foto()
        self.owner.bus.pedir("soltar",lambda r:None)
        self.seleccion()
    def olvidar_foto(self):
        self.mini.clear()
        self.ficha.hide()
        self.foto=False
    def en_lista(self):
        return self.owner.stack.currentIndex()==2 and self.g.lugar[0]=="lista"

    # Hablar con el motor ----------------------------------------------------
    def pedir(self,clase,frase,**mas):
        turno=self.turno
        def respuesta(r):
            if turno!=self.turno and clase!="preparar":
                self.en_curso=None
                return
            if r.get("error"):
                self.terminar()
                if clase!="preparar":
                    self.decir(tr(ERRORES.get(r["error"],ERRORES["CHARLA"])))
                self.habilitar()
                return
            self.timer.start()
        self.en_curso=clase
        self.owner.bus.pedir("charla",respuesta,clase=clase,frase=frase,carpetas=self.carpetas(),
            hoy=datetime.date.today().isoformat(),ingles=en_ingles(),antes=self.anterior[-1:],
            pantalla=self.g.total if self.en_lista() else 0,elegidas=1 if self.foto else self.cuantas_elegidas(),
            potencia=self.owner.potencia(),**mas)
    def terminar(self):
        self.timer.stop()
        self.en_curso=None
        self.pensar()
    def mirar_estado(self):
        if self.preguntando:
            return
        self.preguntando=True
        turno=self.turno
        def respuesta(r):
            self.preguntando=False
            if r.get("espera"):
                if self.pensando is not None and r["espera"]=="preparar":
                    self.pensando.setText(tr("Preparando el asistente…"))
                elif self.pensando is not None:
                    self.pensando.setText(tr("Mirando la foto…") if r["espera"]=="mirar" else tr("Pensando…"))
                return
            if self.en_curso=="preparar" or "orden" not in r and "texto" not in r and not r.get("error") and not r.get("cerrada"):
                if self.en_curso=="preparar":
                    self.terminar()
                    self.habilitar()
                return
            self.terminar()
            if turno!=self.turno:
                self.habilitar()
                return
            if r.get("error") or r.get("cerrada"):
                self.decir(tr(ERRORES.get(r.get("error"),ERRORES["CHARLA"])))
            elif "orden" in r:
                self.cumplir(self.frase,r["orden"])
            else:
                nombre=self.miradas.pop(0)[2] if self.miradas else ""
                self.decir((nombre+"\n" if nombre else "")+(r["texto"] or tr(ERRORES["CHARLA"])))
                if self.miradas:
                    self.mirar_otra()
            self.habilitar()
        self.owner.bus.pedir("charla_estado",respuesta)
    def enviar(self,frase=None):
        frase=(self.entrada.toPlainText() if frase is None else frase).strip()
        if not frase or self.ocupado() or len(frase)>asistente.TOPE:
            return
        self.entrada.clear()
        self.ofrecer([])
        if self.cotejo:
            self.dejar_cotejo()
            self.owner.bus.pedir("cotejo_fin",lambda r:None)
        self.decir(frase,True)
        if self.owner.trabajando or not self.owner.disponible:
            self.decir(tr("Ahora hay un trabajo en marcha. Podré ayudarte cuando termine.") if self.owner.trabajando
                       else tr("Abre primero una carpeta y deja que termine el análisis."))
            return
        falta,self.falta=self.falta,None
        nombre=asistente.es_nombre(frase) if falta else ""
        if nombre:
            # Es la respuesta a «¿a qué carpeta?». No hace falta volver a interpretar nada.
            return self.cambiar(dict(falta,destino=asistente.carpeta_de(nombre,self.carpetas()) or nombre))
        self.frase=sin_faltas(" ".join(frase.split()),asistente.conocidas(),self.carpetas(),
            [n for _,n,_ in self.g.res.get("personas",[]) if n])
        self.miradas=[]
        self.pensar(tr("Preparando el asistente…") if self.en_curso=="preparar" else tr("Pensando…"))
        self.pedir("orden",self.frase)
        self.habilitar()

    # Carpetas y personas por su nombre --------------------------------------
    def cuantas_hay(self,que):
        """Cuántas carpetas o personas hay, con lo que ya se ve en la barra lateral."""
        if que=="personas":
            n=len(self.g.res.get("personas",[]))
            con=sum(1 for _,nombre,_ in self.g.res.get("personas",[]) if nombre)
            return tr("No hay personas agrupadas.") if not n else tr("Hay 1 persona.") if n==1 else tr("Hay {0} personas, {1} con nombre.",formato(n),formato(con))
        n=sum(1 for c in (*self.g.datos["carpetas"],*self.g.datos["propias"]) if c["n"])
        return tr("Hay 1 carpeta con fotos.") if n==1 else tr("Hay {0} carpetas con fotos.",formato(n))
    def sitios(self):
        """Nombre de cada carpeta y su filtro. Las que reúnen temas van primero."""
        g=self.g
        r={}
        for clave,_,_ in CARPETAS:
            r[nombre_carpeta(clave)]=dict(carpeta=clave)
        for k,n in g.nombres.items():
            if k not in TEMAS or TEMAS[k][3] not in ("ref","priv"):
                # Un tema que se llama como su carpeta es la carpeta entera.
                if n not in r or sum(t[0]==TEMAS.get(k,("",))[0] for t in TEMAS.values())==1:
                    r[n]=dict(k=k,estado="aceptadas")
        return r
    def carpetas(self):
        return list(self.sitios())[:200]
    def destino(self,nombre):
        """Número de la carpeta de destino o cero si todavía no existe."""
        for k,n in self.g.nombres.items():
            if simple(n)==simple(nombre) and (k not in TEMAS or TEMAS[k][3] not in ("ref","priv")):
                return k
        # Una carpeta con varios temas recibe las fotos en su tema general.
        for clave,_,_ in CARPETAS:
            if simple(nombre_carpeta(clave))==simple(nombre):
                hojas=[k for k,t in TEMAS.items() if t[0]==clave and t[3] not in ("ref","priv") and k in self.g.nombres]
                if len(hojas)==1:
                    return hojas[0]
                return -1
        return 0

    # De la orden al filtro ---------------------------------------------------
    def sitio(self,o,amplio=False):
        """Lugar de la galería que enseña lo que pide la orden, o None si falta algo."""
        g=self.g
        vista,k,estado,carpeta,filtros,frase="Biblioteca",0,"","",{},""
        if (o["fotos"]=="estas" or o["fotos"]=="elegidas" and not self.foto and g.todos.isChecked()) and self.en_lista():
            _,vista,k,estado,carpeta,previos,frase=g.lugar
            filtros=dict(g.filtros)
        especial=asistente.lugar(self.frase,o)
        if especial:
            vista=especial
            if vista=="Dudas":
                return ("dudas",)
        elif o["carpeta"] and o["fotos"]!="elegidas":
            d=self.sitios().get(o["carpeta"])
            if d is None:
                return None
            todo=asistente.busqueda(o["carpeta"],g.temas_de(o["carpeta"])) if (
                o["orden"] in ("ver","contar") and o["fotos"]=="todas" and not o["busca"] and not o["sin"] and
                asistente.concepto(o["carpeta"])[0] and not asistente.abre_carpeta(self.frase)) else {}
            if not todo:
                k,estado,carpeta=d.get("k",0),d.get("estado",""),d.get("carpeta","")
        if o["persona"]:
            claves={n:p for p,n,_ in g.res.get("personas",[]) if n}
            gente=asistente.gente_pedida(self.frase,claves,o["destino"]) or [o["persona"]]
            if any(n not in claves for n in gente):
                return None
            filtros["persona"]=claves[gente[0]]
            if len(gente)>1:
                filtros["junto"]=[claves[n] for n in gente[1:4]]
                if asistente.cualquiera(self.frase,gente):
                    filtros["alguien"]=True
            if asistente.a_solas(self.frase,claves)[1]:
                filtros["solos"]=True
        fuera=self.sin_ellos(o)
        if fuera:
            claves={n:p for p,n,_ in g.res.get("personas",[]) if n}
            filtros["fuera"]=[claves[n] for n in fuera]
        miden=asistente.medidas(self.frase)[0] if o["orden"] in ("ver","contar","mover","apartar","conservar") else {}
        if miden:
            filtros["medidas"]=miden
        if o["tipo"]:
            filtros["tipo"]=o["tipo"]
        if o["calidad"]:
            filtros["calidad"]=asistente.CALIDADES[o["calidad"]]
        if asistente.sin_malas(self.frase)[0]:
            filtros["sin_calidad"]=asistente.CALIDADES[asistente.sin_malas(self.frase)[0]]
        p={a:o[b] for a,b in (("sin","sin"),("texto","texto"),("desde","desde"),("hasta","hasta")) if o[b]}
        if fuera:
            p["sin"]=asistente.sin_personas(o["sin"],fuera)
            if not p["sin"]:
                p.pop("sin")
        if o["carpeta"] and not especial and todo:
            # También las que lo enseñan con claridad desde otra carpeta.
            p.update(todo,frase=o["carpeta"])
        if o["busca"] and not especial:
            p["frase"]=o["busca"]
            temas=g.temas_de(o["busca"])
            p.update(asistente.busqueda(o["busca"],temas))
        if o["fotos"]=="elegidas" and not self.foto:
            # «De las elegidas, las que salga un perro». Se busca solo entre ellas.
            p["entre"]=[g.filas[i]["gid"] for i in g.indices()]
        if self.foto and o["fotos"]=="elegidas":
            p["cara" if asistente.de_persona(self.frase) else "como"]="adjunta"
            p["exacto"]=asistente.exacta(self.frase)
        if o["cuantas"]:
            p["tope"]=o["cuantas"]
        sentido=asistente.por_fecha(self.frase)[0] if o["orden"]!="misma_persona" else 0
        if sentido:
            p["fecha"]=sentido
        if p:
            if amplio:
                p["amplio"]=True
            elif (p.get("frase") or p.get("sin")) and not o["cuantas"] and self.owner.hay_segunda() and not self.owner.memoria and (
                    o["orden"] in ("ver","contar") or self.owner.usar_grafica()):
                # La segunda IA confirma lo que no está claro. Con la tarjeta mira más, y también antes de un cambio.
                p["cotejo"]=2 if self.owner.usar_grafica() else 1
            filtros["pedidos"]=([*filtros.get("pedidos",[]),p])[-4:]
        return g.sitio(vista,k,estado,carpeta,filtros,frase)
    def sin_ellos(self,o):
        """Las personas que la petición deja fuera: «en la playa sin Ana»."""
        return asistente.sin_gente(self.frase,[n for _,n,_ in self.g.res.get("personas",[]) if n])[1][:4] if o["sin"] else []
    def describir(self,o,n=None):
        """«34 vídeos de «perros» en «Capturas»». Solo repite lo que se ha entendido."""
        tipo=o["tipo"]
        if n is None:
            r=tr("vídeos") if tipo=="video" else tr("fotos") if tipo=="foto" else tr("fotos y vídeos")
        elif n==1:
            r=tr("1 vídeo") if tipo=="video" else tr("1 foto") if tipo=="foto" else tr("1 foto o vídeo")
        else:
            r=(tr("{0} vídeos",formato(n)) if tipo=="video" else tr("{0} fotos",formato(n)) if tipo=="foto" else
               tr("{0} fotos y vídeos",formato(n)))
        if o["busca"]:
            r+=tr(" de «{0}»",o["busca"])
        if o["texto"]:
            r+=tr(" donde pone «{0}»",o["texto"])
        if o["sin"]:
            r+=tr(" sin «{0}»",o["sin"])
        if o["persona"]:
            gente=asistente.gente_pedida(self.frase,[n for _,n,_ in self.g.res.get("personas",[]) if n],o["destino"])[:4] or [o["persona"]]
            quienes,otra=", ".join(gente[:-1]),gente[-1]
            r+=tr(" con {0}",otra if not quienes else tr("{0} o {1}",quienes,otra) if asistente.cualquiera(self.frase,gente) else tr("{0} y {1}",quienes,otra))
        if o["calidad"]:
            r+={"borrosa":tr(" con poca nitidez"),"oscura":tr(" muy oscuras"),"pequeña":tr(" de poca resolución"),"baja":tr(" con baja calidad")}[o["calidad"]]
        if o["carpeta"]:
            r+=tr(" en «{0}»",o["carpeta"])
        a,b=(fecha_corta(o[x]) for x in ("desde","hasta"))
        if a and b:
            r+=tr(" del {0}",a) if a==b else tr(" entre el {0} y el {1}",a,b)
        elif a or b:
            r+=tr(" desde el {0}",a) if a else tr(" hasta el {0}",b)
        if o["persona"] and asistente.a_solas(self.frase,[n for _,n,_ in self.g.res.get("personas",[]) if n])[1]:
            r+=tr(", sin nadie más")
        miden=asistente.medidas(self.frase)[0] if o["orden"] in ("ver","contar","mover","apartar","conservar") else {}
        if "forma" in miden:
            r+={"vertical":tr(" en vertical"),"horizontal":tr(" en horizontal"),"cuadrada":tr(" de forma cuadrada"),"panoramica":tr(" de forma panorámica")}[miden["forma"]]
        for clave,dice in (("duracion",cuanto_dura),("peso",cuanto_pesa)):
            if clave in miden:
                a,b=miden[clave]
                r+=tr(" de unos {0}",dice((a+b)/2)) if a and b else tr(" de más de {0}",dice(a)) if a else tr(" de menos de {0}",dice(b))
        malas=asistente.sin_malas(self.frase)[0]
        if malas:
            r+=tr(", sin las oscuras") if malas=="oscura" else tr(", sin las borrosas")
        sentido=asistente.por_fecha(self.frase)[0] if o["orden"]=="ver" and n!=1 else 0
        if sentido:
            r+=tr(", primero las más recientes") if sentido>0 else tr(", primero las más antiguas")
        return r
    @staticmethod
    def filtro_de(lugar):
        _,vista,k,estado,carpeta,filtros,frase=lugar
        return dict(dict(filtros),vista=vista,k=k,estado_tema=estado,carpeta_tema=carpeta,buscar=frase,pos=0,limite=1)
    def contar(self,lugar):
        d=self.owner.peticion("consulta",filtro=self.filtro_de(lugar),revelar=False)
        return None if d is None else d["total"]
    def ensenar(self,lugar):
        self.owner.marcar_seccion("Biblioteca")
        self.owner.pagina_actual(2)
        self.g.ir_a_resultado(lugar)

    # Cumplir ------------------------------------------------------------------
    def cumplir(self,frase,o):
        self.anterior=[[frase,{k:v for k,v in o.items() if v}]]
        orden=o["orden"]
        if asistente.de_repetidas(frase,o):
            self.decir(tr("No borro nada. Al ordenar en carpetas, una de cada se queda en su tema y las copias exactas van a «Repetidas apartadas». Estas son."))
            return self.ensenar(self.g.sitio("Repetidas"))
        if asistente.de_mi(frase,[n for _,n,_ in self.g.res.get("personas",[]) if n]):
            return self.decir(tr("No sé quién eres tú. En Personas, ponle tu nombre a tu cara y pídemelo con él."))
        if orden in ("ver","contar","hablar") and asistente.de_cuantas(frase):
            return self.decir(self.cuantas_hay(asistente.de_cuantas(frase)))
        if orden in ("ver","contar"):
            return self.ver(o)
        if orden in ("mover","quitar","apartar","conservar","desmarcar"):
            return self.cambiar(o)
        if orden in ("parecidas","misma_persona","mirar","llamar"):
            return self.una(frase,o)
        if orden=="deshacer":
            return self.deshacer()
        if orden=="copiar":
            self.decir(tr("Abro la ventana para ordenar en carpetas. Antes de mover o copiar nada verás un resumen."))
            QTimer.singleShot(0,self.owner.exportar)
            return
        self.pensar(tr("Pensando…"))
        self.pedir("hablar",frase)
    def ver(self,o):
        lugar=self.sitio(o)
        if lugar is None:
            return self.decir(tr("No encuentro esa carpeta o persona."))
        if lugar[0]=="dudas":
            return self.decir(tr("No queda nada por revisar. Todo está en su carpeta."))
        n=self.contar(lugar)
        if n is None:
            return
        pedidos=dict(lugar[5]).get("pedidos",[])
        if any(p.get("cotejo") for p in pedidos):
            return self.comprobar(o,lugar,n)
        ampliar=self.ampliar(o,n)
        if not n:
            self.decir(tr("No encuentro {0}.",self.describir(o)) if not ampliar else
                       tr("No hay nada claro de {0}, pero sí algo que podría serlo.",self.describir(o)))
            return self.ofrecer(ampliar)
        self.presentar(o,lugar,n)
        self.ofrecer(self.verlas(o,lugar)+ampliar)
    def ampliar(self,o,n):
        """Lo que se parece menos, solo si la persona lo pide."""
        mas=(self.contar(self.sitio(o,True)) or 0)-n if o["busca"] and not o["cuantas"] else 0
        return [(tr("Ver también {0} menos claras",formato(mas)) if mas>1 else tr("Ver también 1 menos clara"),
                 lambda:self.ensenar(self.sitio(o,True)),"")] if mas>0 else []
    def verlas(self,o,lugar):
        return [(tr("Verlas"),lambda:self.ensenar(lugar),"")] if o["orden"]=="contar" else []
    def presentar(self,o,lugar,n):
        if o["orden"]=="contar":
            return self.decir(tr("Hay {0}.",self.describir(o,n)))
        self.ensenar(lugar)
        self.decir(tr("Aquí tienes {0}.",self.describir(o,n)))

    # Comprobar lo que no está claro -------------------------------------------
    def comprobar(self,o,lugar,n):
        """Lo claro se enseña ya. Lo demás lo mira la segunda IA y se añade si es."""
        a=self.owner.peticion("cotejar",filtro=self.filtro_de(lugar),**self.owner.calcular_con())
        if a is None:
            return
        if n:
            self.presentar(o,lugar,n)
        if a["acabado"]:
            if not n:
                self.decir(tr("No encuentro {0}.",self.describir(o)))
            return self.ofrecer(self.verlas(o,lugar) if n else self.ampliar(o,n))
        self.ofrecer(self.verlas(o,lugar) if n else [])
        self.cotejo=dict(o=o,lugar=lugar,n=n,nuevas=0,turno=self.turno,
                         dicho=self.decir(self.decir_cotejo(a)))
        self.reloj_cotejo.start()
    def decir_cotejo(self,a):
        return tr("Miro una a una {0} que podrían serlo…",formato(a["total"])) if a["total"]>1 else tr("Miro otra que podría serlo…")
    def dejar_cotejo(self,avisar=True):
        """Otra petición ocupa su sitio. Lo que ya se ha confirmado se queda en la lista."""
        c,self.cotejo=self.cotejo,None
        self.reloj_cotejo.stop()
        if c and avisar:
            self.escribir(c["dicho"],tr("He dejado de mirar las que no estaban claras."))
    def mirar_cotejo(self):
        c=self.cotejo
        if c is None or self.preguntando_cotejo:
            return
        self.preguntando_cotejo=True
        def respuesta(a):
            self.preguntando_cotejo=False
            if c is not self.cotejo:
                return
            if a.get("error"):
                return self.dejar_cotejo()
            if a["nuevas"]!=c["nuevas"]:
                c["nuevas"]=a["nuevas"]
                if c["o"]["orden"]=="ver" and not c["n"]:
                    # No había nada claro. La primera confirmada ya se enseña.
                    c["n"]=-1
                    self.ensenar(c["lugar"])
                elif self.g.lugar==c["lugar"] and self.owner.stack.currentIndex()==2:
                    self.g.crecer()
            if a["acabado"]:
                self.acabar_cotejo(c,a)
        self.owner.bus.pedir("cotejo_estado",respuesta)
    def acabar_cotejo(self,c,a):
        self.dejar_cotejo(False)
        if c.get("seguir"):
            self.escribir(c["dicho"],tr("Comprobado."))
            return c["seguir"]()
        o,k=c["o"],a["nuevas"]
        n=self.contar(c["lugar"])
        if n is None:
            return
        if not n:
            texto=tr("No encuentro {0}.",self.describir(o))
        elif o["orden"]=="contar" and k:
            texto=tr("Comprobado. En total hay {0}.",self.describir(o,n))
        elif not k:
            texto=tr("Comprobado. No hay ninguna más.")
        elif c["n"]==-1:
            texto=tr("Comprobado. Aquí tienes {0}.",self.describir(o,n))
        else:
            texto=tr("Comprobado. He añadido {0} al final.",formato(k)) if k>1 else tr("Comprobado. He añadido 1 al final.")
        self.escribir(c["dicho"],texto)
        # Solo queda por ofrecer lo que no ha dado tiempo a mirar.
        self.ofrecer((self.verlas(o,c["lugar"]) if n else [])+(self.ampliar(o,n) if a["hechos"]<a["total"] else []))
    def cambiar(self,o,mirado=False):
        """Preparar un cambio y pedir que se confirme. Con «mirado», la segunda IA ya ha comprobado las fotos."""
        g=self.g
        orden=o["orden"]
        k=0
        dichas=asistente.cuantas(self.frase) if o["fotos"]=="elegidas" and not self.foto else 0
        n=self.cuantas_elegidas()
        if dichas and n and dichas!=n:
            return self.decir(tr("Hablas de {0}, pero hay {1} elegidas. Revisa cuáles son y pídemelo otra vez.",formato(dichas),formato(n)))
        if orden=="mover":
            if not o["destino"]:
                self.falta=o
                return self.decir(tr("¿A qué carpeta las llevo? Dime su nombre, aunque todavía no exista."))
            k=self.destino(o["destino"])
            if k<0:
                hojas=[g.nombres[i] for i,t in TEMAS.items() if nombre_carpeta(t[0])==o["destino"] and t[3] not in ("ref","priv") and i in g.nombres]
                self.decir(tr("«{0}» tiene varias carpetas dentro. ¿A cuál las llevo?",o["destino"]))
                return self.ofrecer([(n,lambda n=n:self.cambiar(dict(o,destino=n)),"ficha") for n in hojas],vertical=True)
        elif orden=="quitar" and o["persona"] and not o["carpeta"] and o["fotos"]=="elegidas" and not self.foto:
            # «Estas no son de Ana».
            persona=next((p for p,n,_ in g.res.get("personas",[]) if n==o["persona"]),"")
            grupos=[g.filas[i]["gid"] for i in g.indices()]
            if not persona or not grupos or g.todos.isChecked():
                return self.decir(tr("Elige primero las fotos con el círculo de su esquina."))
            if g.separar(persona,grupos):
                self.decir(tr("Hecho. Ya no están con {0}.",o["persona"]))
            return
        elif orden=="quitar":
            d=self.sitios().get(o["carpeta"],{}) if o["carpeta"] else dict(k=g.k) if self.en_lista() else {}
            k=d.get("k",0)
            if not k:
                return self.decir(tr("Abre la carpeta de la que quieres sacarlas, o dime a cuál las llevo."))
        # «De estas, aparta las borrosas» no es apartarlas todas.
        concreta=any(o[c] for c in ("busca","sin","texto","persona","tipo","desde","hasta","calidad")) or bool(asistente.medidas(self.frase)[0])
        elegidas=o["fotos"]=="elegidas" and not self.foto and not concreta
        if o["fotos"]=="elegidas" and not self.foto and not self.cuantas_elegidas():
            return self.decir(tr("Elige primero las fotos con el círculo de su esquina."))
        if elegidas:
            n=self.cuantas_elegidas()
        else:
            lugar=self.sitio(o)
            if lugar is None:
                return self.decir(tr("No encuentro esa carpeta o persona."))
            if lugar[0]=="dudas":
                return self.decir(tr("No queda nada por revisar. Todo está en su carpeta."))
            if o["fotos"]=="todas" and lugar==g.sitio():
                return self.decir(tr("Dime cuáles. Por ejemplo, «las que salgan ordenadores»."))
            if not mirado and any(p.get("cotejo") for p in dict(lugar[5]).get("pedidos",[])):
                a=self.owner.peticion("cotejar",filtro=self.filtro_de(lugar),**self.owner.calcular_con())
                if a is None:
                    return
                if not a["acabado"]:
                    self.cotejo=dict(o=o,lugar=lugar,n=0,nuevas=0,turno=self.turno,seguir=lambda:self.cambiar(o,True),
                                     dicho=self.decir(tr("Antes miro una a una {0} que podrían serlo…",formato(a["total"]))
                                                      if a["total"]>1 else tr("Antes miro otra que podría serlo…")))
                    self.reloj_cotejo.start()
                    return
            n=self.contar(lugar)
            if n is None:
                return
            if not n:
                return self.decir(tr("No encuentro {0}. No he cambiado nada.",self.describir(o)))
            if lugar!=g.lugar or not self.en_lista() or n!=g.total:
                self.ensenar(lugar)
            n=g.total
            # Con pocas quedan elegidas una a una, para poder soltar las que no sean.
            if n<=len(g.filas):
                g.lista.selectAll()
            else:
                g.todos.setChecked(True)
        nueva=orden=="mover" and not k
        que=self.describir(o if not elegidas else dict(asistente.VACIA),n)
        texto={"mover":tr("Voy a mover {0} a la carpeta nueva «{1}».",que,o["destino"]) if nueva else
                       tr("Voy a mover {0} a «{1}».",que,o["destino"]),
               "quitar":tr("Voy a sacar {0} de «{1}».",que,g.nombres.get(k,"")),
               "apartar":tr("Voy a apartar {0}. Al ordenar irán a la carpeta «Apartadas». No se borra nada.",que),
               "conservar":tr("Voy a marcar como favoritas {0}.",que),
               "desmarcar":tr("Voy a quitar la marca a {0}.",que)}[orden]
        if not elegidas:
            texto+=" "+(tr("Son las que están elegidas. Suelta las que no quieras.") if n<=len(g.filas) else
                        tr("Están en pantalla para que las revises."))
        self.decir(texto)
        rotulo={"mover":tr("Mover"),"quitar":tr("Sacar"),"apartar":tr("Apartar"),"conservar":tr("Marcar"),"desmarcar":tr("Quitar marca")}[orden]
        marca=(g.revision,g.total)
        self.ofrecer([(rotulo,lambda:self.ejecutar(o,k,marca),"primario"),(tr("Cancelar"),self.cancelar,"")])
    def cancelar(self):
        self.ofrecer([])
        self.g.quitar_seleccion()
        self.decir(tr("De acuerdo. No he cambiado nada."))
    def ejecutar(self,o,k,marca):
        g=self.g
        self.ofrecer([])
        if not self.en_lista() or marca!=(g.revision,g.total):
            return self.decir(tr("La lista ha cambiado mientras tanto. Pídemelo otra vez."))
        todos=g.todos.isChecked()
        grupos=[] if todos else [g.filas[i]["gid"] for i in g.indices()]
        if not todos and not grupos:
            return self.decir(tr("No queda ninguna elegida. No he cambiado nada."))
        if todos and g.filtro()!=g.ultimo_filtro:
            return self.decir(tr("La lista ha cambiado mientras tanto. Pídemelo otra vez."))
        orden=o["orden"]
        if orden=="mover" and not k:
            r=self.owner.peticion("categoria",k=0,nombre=o["destino"][:78])
            if r is None:
                return
            k=r["k"]
        accion,valor={"mover":("mover",1),"quitar":("etiqueta",-1),"apartar":("marca",-1),
                      "conservar":("marca",1),"desmarcar":("marca",0)}[orden]
        d=self.owner.peticion("accion",accion=accion,k=k,valor=valor,grupos=grupos,todos=todos,filtro=g.ultimo_filtro,independiente=False)
        if d is None:
            return self.decir(tr("No he podido hacerlo. No ha cambiado nada."))
        n=g.total if todos else len(grupos)
        self.owner.resultados()
        que=tr("1 foto o vídeo") if n==1 else tr("{0} fotos y vídeos",formato(n))
        self.decir({"mover":tr("Hecho. {0} en «{1}».",que,o["destino"]),"quitar":tr("Hecho. {0} fuera de esa carpeta.",que),
                    "apartar":tr("Hecho. {0} apartadas.",que),
                    "conservar":tr("Hecho. {0} entre tus favoritas.",que),"desmarcar":tr("Hecho. {0} sin marca.",que)}[orden])
        ver=[(tr("Abrir «{0}»",self.g.nombres.get(k,o["destino"])[:18]),lambda:self.ensenar(g.sitio(k=k,estado="aceptadas")),"")] if orden=="mover" else []
        self.ofrecer([*ver,(tr("Deshacer"),self.deshacer,"")])
    def deshacer(self):
        self.ofrecer([])
        r=self.owner.peticion("accion",accion="deshacer")
        if r is None:
            return
        if r["cambios"]:
            self.owner.resultados()
        self.decir(tr("Último cambio deshecho.") if r["cambios"] else tr("No hay cambios que deshacer."))
    def una(self,frase,o):
        """Lo que se pregunta sobre la foto elegida, o sobre unas pocas."""
        g=self.g
        if self.foto:
            return self.con_foto(frase,o["orden"])
        orden=o["orden"]
        tope=MIRADAS if orden=="mirar" else MODELOS
        n=self.cuantas_elegidas()
        if not n:
            return self.decir(tr("Elige primero las fotos con el círculo de su esquina."))
        if n>tope or g.todos.isChecked() and n>len(g.filas):
            return self.decir(tr("Son demasiadas a la vez. Elige {0} como mucho y pídemelo otra vez.",tope))
        d=g.filas[:n] if g.todos.isChecked() else [g.filas[i] for i in g.indices()]
        if orden=="mirar":
            if self.owner.ocultar and any(x.get("privado") for x in d):
                return self.decir(tr("Esa foto está oculta. Muestra el contenido sensible para preguntar por ella."))
            self.miradas=[(frase,x["u"],x["ruta"].rsplit("/",1)[-1] if n>1 else "") for x in d]
            return self.mirar_otra()
        if orden=="llamar":
            return self.llamar(o,d)
        self.como_esta(frase,d[0]["gid"] if n==1 else [x["gid"] for x in d],orden=="misma_persona",n)
    def mirar_otra(self):
        """Preguntar por la siguiente de las elegidas. Contesta de una en una."""
        frase,u,_=self.miradas[0]
        self.pensar(tr("Mirando la foto…"))
        self.pedir("mirar",frase,u=u)
    def con_foto(self,frase,orden):
        """Lo mismo sobre la foto que se ha enseñado desde fuera."""
        if orden=="mirar":
            self.pensar(tr("Mirando la foto…"))
            return self.pedir("mirar",frase,u="adjunta")
        if orden=="llamar":
            return self.decir(tr("Para poner un nombre, elige a esa persona en una foto de tu biblioteca."))
        self.como_esta(frase,"adjunta",orden=="misma_persona",0)
    def como_esta(self,frase,cual,persona,propias):
        """Enseñar las que se parecen a una foto. «propias» cuenta la que ya es de la biblioteca."""
        g=self.g
        if persona and not g.res.get("caras"):
            return self.pedir_caras(lambda:self.como_esta(frase,cual,persona,propias))
        lugar=lambda **mas:g.sitio(filtros=dict(pedidos=[{"cara" if persona else "como":cual,**mas}]))
        exacta=not persona and asistente.exacta(frase)
        este=lugar(exacto=True) if exacta else lugar()
        n=self.contar(este)
        if n is None:
            return
        mas=0 if persona else (self.contar(lugar(amplio=True)) or 0)-n
        ampliar=[(tr("Ver también {0} menos parecidas",formato(mas)) if mas>1 else tr("Ver también 1 menos parecida"),
                  lambda:self.ensenar(lugar(amplio=True)),"")] if mas>0 else []
        if n<=propias:
            self.decir(tr("No encuentro más fotos de esa persona.") if persona else tr("No hay ninguna que se le parezca bastante."))
            return self.ofrecer(ampliar)
        self.ensenar(este)
        que=self.describir(dict(asistente.VACIA),n-propias)
        self.decir(tr("Esa persona sale en {0}.",que) if persona else
                   tr("He encontrado {0}, de más a menos parecido.",que))
        self.ofrecer(ampliar)
    def pedir_caras(self,seguir):
        """Las caras no se miran hasta que hacen falta. Después se sigue con lo pedido."""
        if self.owner.memoria:
            return self.decir(tr("Para eso hace falta «Agrupar por personas», en las opciones avanzadas al empezar."))
        def buscar():
            self.tras_caras=seguir
            self.owner.ejecutar("agrupar")
        self.decir(tr("Para eso tengo que fijarme antes en las caras de tus fotos. Solo hace falta una vez y no cambia nada de sitio."))
        self.ofrecer([(tr("Buscar las caras"),buscar,"primario")])
    def con_caras(self,hecho):
        """Las caras ya están, o se ha dejado para otro día."""
        seguir,self.tras_caras=self.tras_caras,None
        self.mostrar(foco=False)
        if not hecho:
            self.decir(tr("Lo he dejado a medias. La próxima vez sigo desde ahí."))
        elif seguir is not None:
            self.ofrecer([])
            seguir()
    def llamar(self,o,fotos):
        """Poner nombre a quien sale en la foto elegida, o en todas ellas."""
        nombre=o["destino"]
        gente=None
        for d in fotos:
            r=self.owner.peticion("detalle",u=d["u"])
            if r is None:
                return
            salen=r.get("personas") or []
            gente=salen if gente is None else [p for p in gente if p in salen]
        if not nombre:
            return self.decir(tr("Dime cómo se llama, por ejemplo «esta es Ana»."))
        if not gente and not self.g.res.get("caras"):
            return self.pedir_caras(lambda:self.llamar(o,fotos))
        nombres={p:n for p,n,_ in self.g.res.get("personas",[])}
        if gente and (len(gente)>1 or nombres.get(gente[0]) and simple(nombres[gente[0]])!=simple(nombre)):
            # Sale más de una persona, o esa cara ya era de otra. Cambian solo las fotos elegidas.
            r=self.g.decir_quien(nombre,"",[d["gid"] for d in fotos])
            if r:
                self.decir(tr("Hecho. Ahora puedes pedirme «fotos de {0}».",nombre) if r["hechas"] else tr("Salen varias personas. Elige una foto en la que esté sola."))
            return
        if len(gente)!=1:
            return self.decir(tr("Para ponerle nombre hace falta una foto en la que se vea bien la cara de esa persona, y mejor si sale sola.")
                              if not gente else tr("Salen varias personas. Elige una foto en la que esté sola."))
        # Un nombre casi igual a otro ya puesto es ese otro.
        bueno,seguro=arreglar(nombre,[n for _,n,_ in self.g.res.get("personas",[]) if n])
        nombre=bueno if bueno and seguro else nombre
        if self.owner.peticion("cara",persona=gente[0],accion="nombrar",nombre=nombre) is None:
            return
        self.owner.resultados()
        self.decir(tr("Hecho. Ahora puedes pedirme «fotos de {0}».",nombre))

def cuanto_dura(t):
    """90 como «1 min 30 s»."""
    t=max(1,round(t))
    partes=((t//3600,"h"),(t%3600//60,"min"),(t%60,"s"))
    return " ".join(f"{n} {u}" for n,u in partes if n)

def cuanto_pesa(n):
    """Bytes como «20 MB», con las mismas palabras con las que se piden."""
    n,u=next((n/v,u) for v,u in ((1<<30,"GB"),(1<<20,"MB"),(1,"B")) if n>=v or v==1)
    return decimal(f"{n:.4g}")+" "+u

def fecha_corta(s):
    """2024-07-01 como «1/7/2024», o a la inglesa si toca."""
    if not s:
        return ""
    a,m,d=s.split("-")
    return f"{int(d)}/{int(m)}/{a}" if not en_ingles() else f"{a}-{m}-{d}"
