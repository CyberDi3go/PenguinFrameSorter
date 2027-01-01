"""Carpetas por tema, mosaicos paginados, filtros y correcciones por lote."""
from estilo import *
import asistente
from carpetas import Cuadricula,PorRevisar
from idioma import nombre_carpeta
from temas import TEMAS,CARPETAS

VISTAS=["Biblioteca","Repetidas","Similares y ráfagas","Por revisar","Sin clasificar",
        "No se pudo analizar","Revisión privada","Apartadas","Conservadas","Todas las rutas"]
TITULOS={"Biblioteca":"Todas","Similares y ráfagas":"Parecidas","Por revisar":"Dudosas","Sin clasificar":"Sin tema",
         "No se pudo analizar":"No se abrieron","Revisión privada":"Contenido sensible"}
# Listas en las que importa dónde está cada archivo.
CON_NOMBRE=("Repetidas","Todas las rutas","No se pudo analizar")

def cuantas(n):
    return tr("1 elemento") if n==1 else tr("{0} elementos",formato(n))

def sin_confirmar(d):
    """Hay un tema posible y ninguno seguro."""
    temas=d.get("etiquetas") or []
    return bool(temas) and not any(ok==1 for *_,ok in temas)

class Tarjeta(QStyledItemDelegate):
    def __init__(self,contenedor):
        super().__init__(contenedor.lista)
        self.g=contenedor
    def sizeHint(self,op,ix):
        return self.g.lista.gridSize()
    @staticmethod
    def circulo(r):
        return QRectF(r.right()-34,r.top()+10,24,24)
    def paint(self,p,op,ix):
        d=ix.data(Qt.UserRole)
        if not d:
            return
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r=QRectF(op.rect).adjusted(4,4,-4,-4)
        con_nombre=self.g.vista_actual in CON_NOMBRE
        foto=r.adjusted(0,0,0,-40) if con_nombre else r
        elegida=op.state & QStyle.State_Selected
        forma=QPainterPath()
        forma.addRoundedRect(foto,9,9)
        oculta="ruta" not in d
        nombre=tr("Contenido oculto") if oculta else d["ruta"].rsplit("/",1)[-1]
        pix=self.g.pix.get(d["u"])
        p.save()
        p.setClipPath(forma)
        p.fillRect(foto,tinta("miniatura"))
        if pix:
            z=max(foto.width()/pix.width(),foto.height()/pix.height())
            p.drawPixmap(foto,pix,QRectF((pix.width()-foto.width()/z)/2,(pix.height()-foto.height()/z)/2,
                                         foto.width()/z,foto.height()/z))
        else:
            c=foto.center()
            pintar(p,"candado" if oculta else "alerta" if d["estado"] not in ("OK","PENDIENTE") else
                   "video-color" if d["tipo"]=="video" else "foto-color",QRectF(c.x()-18,c.y()-30,36,36),tinta("tenue"))
            p.setFont(tipografia(12))
            p.setPen(tinta("tenue"))
            p.drawText(QRectF(foto.left()+8,c.y()+10,foto.width()-16,18),Qt.AlignCenter,
                       p.fontMetrics().elidedText(nombre,Qt.ElideMiddle,int(foto.width()-16)))
        if elegida:
            p.fillRect(foto,QColor(28,113,216,70))
        p.restore()
        def placa(x,y,texto):
            p.setFont(tipografia(11,True))
            w=p.fontMetrics().horizontalAdvance(texto)+16
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0,0,0,170))
            p.drawRoundedRect(QRectF(x,y,w,20),10,10)
            p.setPen(QColor("#ffffff"))
            p.drawText(QRectF(x,y,w,20),Qt.AlignCenter,texto)
        if not oculta:
            if self.g.vista_actual=="Similares y ráfagas" and d.get("similar"):
                placa(foto.x()+8,foto.y()+8,"≈ "+d["similar"][:5].upper())
            elif self.g.vista_actual!="Repetidas" and d["n"]>1:
                placa(foto.x()+8,foto.y()+8,f"× {d['n']}")
            if d["tipo"]=="video":
                t=int(d.get("duracion") or 0)
                placa(foto.x()+8,foto.bottom()-28,f"▶ {t//60}:{t%60:02d}" if t else "▶")
            if d["marca"]:
                placa(foto.x()+8,foto.y()+34 if d["n"]>1 else foto.y()+8,tr("Apartada") if d["marca"]<0 else tr("Conservada"))
            if self.g.con_dudosas() and sin_confirmar(d):
                # Una dudosa entre las demás se ve de lejos.
                p.setBrush(Qt.NoBrush)
                p.setPen(QPen(QColor("#f5c211"),3))
                p.drawPath(forma)
                p.setFont(tipografia(11,True))
                w=p.fontMetrics().horizontalAdvance(tr("¿Es de aquí?"))+18
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#f5c211"))
                rotulo=QRectF(foto.right()-w-8,foto.bottom()-29,w,21)
                p.drawRoundedRect(rotulo,10.5,10.5)
                p.setPen(QColor("#241f00"))
                p.drawText(rotulo,Qt.AlignCenter,tr("¿Es de aquí?"))
        if elegida or op.state & QStyle.State_MouseOver:
            c=self.circulo(QRectF(op.rect))
            p.setPen(QPen(QColor("#ffffff"),1.6))
            p.setBrush(tinta("acento_fondo") if elegida else QColor(0,0,0,110))
            p.drawEllipse(c)
            if elegida:
                pintar(p,"hecho",c.adjusted(5,5,-5,-5),QColor("#ffffff"))
        if elegida or op.state & QStyle.State_HasFocus:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(tinta("foco"),3 if elegida else 1.5))
            p.drawPath(forma)
        if con_nombre:
            p.setFont(tipografia(12,True))
            p.setPen(tinta("texto"))
            ancho=int(r.width()-6)
            p.drawText(QRectF(r.left()+3,r.bottom()-37,ancho,18),Qt.AlignLeft|Qt.AlignVCenter,
                       p.fontMetrics().elidedText(nombre,Qt.ElideMiddle,ancho))
            p.setFont(tipografia(11))
            p.setPen(tinta("tenue"))
            lugar="" if oculta else d["ruta"].rpartition("/")[0] or tr("Carpeta principal")
            p.drawText(QRectF(r.left()+3,r.bottom()-19,ancho,16),Qt.AlignLeft|Qt.AlignVCenter,
                       p.fontMetrics().elidedText(lugar,Qt.ElideMiddle,ancho))
        p.restore()

class Mosaico(QListWidget):
    """El círculo de la esquina elige una foto sin perder las demás."""
    medido=pyqtSignal()
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        if ev.size().width()!=ev.oldSize().width():
            self.medido.emit()
    def mousePressEvent(self,ev):
        q=self.itemAt(ev.pos())
        if q and ev.button()==Qt.LeftButton and Tarjeta.circulo(QRectF(self.visualItemRect(q))).adjusted(-6,-6,6,6).contains(QPointF(ev.pos())):
            q.setSelected(not q.isSelected())
            self.setCurrentItem(q,QItemSelectionModel.NoUpdate)
            ev.accept()
            return
        super().mousePressEvent(ev)
    def mouseDoubleClickEvent(self,ev):
        q=self.itemAt(ev.pos())
        if q and Tarjeta.circulo(QRectF(self.visualItemRect(q))).adjusted(-6,-6,6,6).contains(QPointF(ev.pos())):
            self.mousePressEvent(ev)
            return
        super().mouseDoubleClickEvent(ev)

class MoverA(QDialog):
    """Elegir una carpeta de la lista o crear una propia."""
    def __init__(self,g):
        super().__init__(g)
        self.g=g
        self.k=0
        self.setWindowTitle(tr("Mover a otra carpeta"))
        self.resize(440,540)
        self.filtro=campo(tr("Buscar una carpeta o escribir una nueva"))
        self.lista=QListWidget()
        for k,ruta in g.destinos():
            q=QListWidgetItem(ruta)
            q.setData(Qt.UserRole,k)
            self.lista.addItem(q)
        self.nueva=boton("",self.crear)
        self.ok=boton(tr("Mover"),self.usar,"primario","mover")
        self.lista.currentRowChanged.connect(lambda i:self.ok.setEnabled(i>=0))
        self.lista.itemDoubleClicked.connect(lambda _:self.usar())
        self.filtro.textChanged.connect(self.filtrar)
        self.filtro.returnPressed.connect(self.usar)
        self.ok.setEnabled(False)
        self.setLayout(caja([etiqueta(tr("Mover a otra carpeta"),"h2"),
            etiqueta(tr("Solo cambia la clasificación. Los originales siguen en su sitio."),"menor",True),
            self.filtro,(self.lista,1),self.nueva,fila(boton(tr("Cancelar"),self.reject),1,self.ok)],margen=24,espacio=12))
        self.filtrar()
        self.filtro.setFocus()
    def filtrar(self):
        from revision import simple
        s=simple(self.filtro.text().strip())
        primera=None
        igual=False
        for i in range(self.lista.count()):
            q=self.lista.item(i)
            q.setHidden(s not in simple(q.text()))
            igual|=simple(q.text().rpartition("›")[2].strip())==s
            if primera is None and not q.isHidden():
                primera=i
        self.lista.setCurrentRow(primera if s and primera is not None else -1)
        self.nueva.setVisible(bool(s) and not igual)
        self.nueva.setText(tr("Crear la carpeta «{0}»",self.filtro.text().strip()[:40]))
    def crear(self):
        r=self.g.owner.peticion("categoria",k=0,nombre=self.filtro.text().strip(),umbral=.68)
        if r is not None:
            self.k=r["k"]
            self.accept()
    def usar(self):
        q=self.lista.currentItem()
        if q and not q.isHidden():
            self.k=q.data(Qt.UserRole)
            self.accept()

class Valores(QDialog):
    def __init__(self,parent,clave):
        super().__init__(parent)
        self.owner=parent.g.owner
        self.clave=clave
        nombre={"carpeta":tr("Carpetas"),"fecha":tr("Mes de captura"),"dispositivo":tr("Dispositivos")}[clave]
        self.setWindowTitle("Penguin Frame Sorter  ·  "+nombre)
        self.resize(540,505)
        self.lista=QListWidget()
        self.lista.itemDoubleClicked.connect(lambda _:self.usar())
        self.anterior=boton("‹",lambda:self.cargar(self.pos-48))
        self.siguiente=boton("›",lambda:self.cargar(self.pos+48))
        self.elegir=boton(tr("Usar filtro"),self.usar,"primario")
        self.cuenta=etiqueta("","menor")
        self.setLayout(caja([etiqueta(nombre,"h2"),
            etiqueta(tr("Se cuentan todas las fotos menos el contenido sensible. Los demás filtros se aplican al volver."),"texto",True),
            (self.lista,1),fila(self.anterior,self.cuenta,self.siguiente,1,boton(tr("Cancelar"),self.reject),self.elegir)],
            margen=20,espacio=14))
        self.pos=0
        self.cargar(0)
    def cargar(self,pos):
        r=self.owner.peticion("valores",campo=self.clave,pos=pos)
        self.lista.clear()
        self.anterior.setEnabled(False)
        self.siguiente.setEnabled(False)
        self.elegir.setEnabled(False)
        if not r:
            return
        self.pos=r["pos"]
        self.filas=r["filas"]
        for d in self.filas:
            self.lista.addItem(formato(d["n"])+"    ·    "+d["nombre"])
        self.elegir.setEnabled(bool(self.filas))
        if self.filas:
            self.lista.setCurrentRow(0)
        self.anterior.setEnabled(self.pos>0)
        self.siguiente.setEnabled(r["mas"])
        self.cuenta.setText(f"{self.pos+1}–{self.pos+len(self.filas)}" if self.filas else tr("Sin resultados"))
    def usar(self):
        i=self.lista.currentRow()
        if i>=0:
            self.dato=self.filas[i]
            self.accept()

class Filtros(QDialog):
    def __init__(self,g):
        super().__init__(g)
        self.g=g
        self.setWindowTitle(tr("Filtros"))
        self.setMinimumWidth(490)
        layout=QFormLayout()
        layout.setSpacing(12)
        self.campos={}
        self.carpeta_id=g.filtros.get("carpeta_id","")
        for k,n,lista in [
            ("tipo",tr("Tipo"),[(tr("Fotos"),"foto"),(tr("Vídeos"),"video")]),
            ("calidad",tr("Calidad"),["Baja calidad","Oscuras","Borrosa","Resolución baja"]),
            ("persona",tr("Persona"),[(n+"  ·  "+str(c),p) for p,n,c in g.res.get("personas",[])]),
            ("fecha",tr("Fecha"),tr("AAAA, AAAA-MM o AAAA-MM-DD")),
            ("carpeta",tr("Carpeta"),tr("Ruta relativa exacta")),
            ("dispositivo",tr("Dispositivo"),tr("Modelo exacto de la cámara"))]:
            if k=="persona" and not lista:
                continue
            if isinstance(lista,list):
                w=opciones([(tr("Cualquiera"),"")]+lista)
                w.setCurrentIndex(max(0,w.findData(g.filtros.get(k,""))))
            else:
                w=campo(lista)
                w.setText(g.filtros.get(k,""))
                if k=="carpeta":
                    w.textChanged.connect(self.olvidar)
            self.campos[k]=w
            layout.addRow(n,w if isinstance(lista,list) else fila((w,1),boton(tr("Elegir…"),lambda clave=k:self.elegir(clave),"liga")))
        self.setLayout(caja([etiqueta(tr("Combinar filtros"),"h2"),layout,
            fila(boton(tr("Limpiar"),self.limpiar),1,boton(tr("Cancelar"),self.reject),boton(tr("Aplicar"),self.aplicar,"primario"))],
            margen=20,espacio=18))
    def olvidar(self,*_):
        self.carpeta_id=""
    def elegir(self,k):
        dialogo=Valores(self,k)
        if dialogo.exec_():
            self.campos[k].setText(dialogo.dato["nombre"])
            if k=="carpeta":
                self.carpeta_id=dialogo.dato["clave"]
    def limpiar(self):
        self.g.filtros={}
        self.accept()
    def aplicar(self):
        self.g.filtros.update({k:(v.text() if isinstance(v,QLineEdit) else v.currentData()) for k,v in self.campos.items()})
        self.g.filtros["carpeta_id"]=self.carpeta_id
        self.accept()

class Galeria(QWidget):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.nombres={}
        self.filtros={}
        self.res={}
        self.datos=None
        self.filas=[]
        self.ultimo_filtro={}
        self.vista_actual="Biblioteca"
        self.k=0
        self.estado=self.carpeta=""
        # Dónde está la persona y por dónde ha pasado, solo en esta sesión.
        self.lugar=("inicio",)
        self.camino=[]
        self.pix={}
        self.pos=0
        self.total=0
        self.pag=96
        self.revision=0
        self.cargando=False
        self.buscar=campo(tr("Buscar en tus fotos"))
        self.buscar.setClearButtonEnabled(False)
        self.buscar.returnPressed.connect(self.buscar_todo)
        self.cuadricula=Cuadricula(owner)
        self.cuadricula.abierta.connect(self.entrar)
        self.revisar=PorRevisar(owner,lambda:self.ir_a(("dudas",)))
        self.mensaje=etiqueta("","texto",True)
        self.mensaje.setObjectName("")
        self.boton_banda=boton("",lambda:self.accion_banda())
        self.accion_banda=lambda:None
        self.banda=panel(fila((self.mensaje,1),self.boton_banda),estilo="sugerencia",margen=0)
        self.banda.layout().setContentsMargins(15,7,7,7)
        self.banda.setMinimumHeight(48)
        # Los temas de una carpeta se separan aquí mismo, sin otro nivel que abrir.
        self.temas=QScrollArea()
        self.temas.setFixedHeight(42)
        self.temas.setWidgetResizable(True)
        self.temas.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.temas.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.todos=QCheckBox(tr("Elegir todo"))
        self.todos.toggled.connect(self.seleccion)
        self.aviso=etiqueta("","menor")
        self.bfiltros=simbolo(boton(tr("Filtros"),self.filtrar,"plano"),"filtro")
        self.deshacer=simbolo(boton("",self.volver_atras,"plano"),"deshacer",tr("Deshacer el último cambio (Ctrl+Z)"))
        self.tam=deslizador(120,320,176)
        self.tam.setFixedWidth(108)
        self.tam.setToolTip(tr("Tamaño de las miniaturas"))
        self.tam.setAccessibleName(self.tam.toolTip())
        self.tam.valueChanged.connect(self.redimensionar)
        self.lista=Mosaico()
        self.lista.medido.connect(lambda:QTimer.singleShot(0,self.redimensionar))
        self.lista.setViewMode(QListWidget.IconMode)
        self.lista.setResizeMode(QListWidget.Adjust)
        self.lista.setMovement(QListWidget.Static)
        self.lista.setSelectionRectVisible(True)
        self.lista.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.lista.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.lista.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lista.setUniformItemSizes(True)
        self.lista.setItemDelegate(Tarjeta(self))
        self.lista.viewport().setAttribute(Qt.WA_Hover)
        self.lista.itemDoubleClicked.connect(lambda x:self.abrir(self.lista.row(x)))
        self.lista.itemSelectionChanged.connect(self.seleccion)
        self.lista.verticalScrollBar().valueChanged.connect(self.siguiente_mini)
        self.lista.setObjectName("miniaturas")
        self.vacio=QWidget()
        self.vacio.setLayout(caja([1,(Dibujo("foto"),0,Qt.AlignCenter),(etiqueta(tr("Aquí no hay nada"),"h2"),0,Qt.AlignCenter),
            (etiqueta(tr("Prueba con otra palabra o quita los filtros."),"texto"),0,Qt.AlignCenter),2],espacio=12))
        self.seleccionadas=etiqueta("","h3")
        self.confirmar=boton(tr("Sí, lo son"),lambda:self.corregir("etiqueta",1,self.propuesta()),"primario","confirmarTema")
        self.mover=boton(tr("Mover a…"),self.mover_a,nombre="moverA")
        self.negar=boton(tr("No es de aquí"),lambda:self.corregir("etiqueta",-1,self.propuesta() or self.k),nombre="noEs")
        self.ver=boton(tr("Ver"),self.abrir)
        self.comparar=boton(tr("Comparar"),self.comparacion)
        self.serie=boton(tr("Ver grupo"),self.mostrar_serie)
        self.como=boton(tr("Más como esta"),self.mas_como,nombre="masComo")
        self.como.setToolTip(tr("Busca las fotos que más se parecen a la elegida."))
        self.marcar=boton(tr("Marcar…"),self.marcas)
        self.soltar=simbolo(boton("",self.quitar_seleccion,"plano"),"cerrar",tr("Quitar la selección"))
        self.barra=QFrame()
        self.barra.setObjectName("flotante")
        # Con el asistente abierto y la ventana pequeña no caben en una línea.
        self.barra.setLayout(Renglones((self.seleccionadas,self.confirmar,self.negar,self.mover,self.ver,self.comparar,
                                        self.como,self.serie,self.marcar,self.soltar)))
        self.barra.layout().setContentsMargins(16,7,8,7)
        self.anterior=simbolo(boton("",lambda:self.pagina(-1),"plano"),"atras",tr("Página anterior"))
        self.siguiente=simbolo(boton("",lambda:self.pagina(1),"plano"),"sigue",tr("Página siguiente"))
        self.counter=etiqueta("","menor")
        rejilla=QWidget()
        rejilla.setLayout(columna(self.temas,self.banda,fila(self.todos,(self.aviso,1),self.deshacer,self.bfiltros,self.tam),
            (self.lista,1),(self.vacio,1),self.barra,fila(1,self.anterior,self.counter,self.siguiente,1),espacio=8))
        self.interior=QStackedWidget()
        for w in (self.cuadricula,rejilla,self.revisar):
            self.interior.addWidget(w)
        self.setLayout(caja([self.interior]))
        QShortcut(QKeySequence("Ctrl+Z"),self,activated=self.volver_atras)
        QShortcut(QKeySequence("Space"),self.lista,activated=self.abrir)
        QShortcut(QKeySequence("Ctrl+A"),self.lista,activated=self.lista.selectAll)
        self.buscar.textChanged.connect(self.consulta_editada)
        self.seleccion()

    # Navegación ---------------------------------------------------------
    def ir_a(self,lugar,apilar=True):
        """Mostrar un sitio. «Atrás» vuelve al anterior de la misma sección."""
        if apilar:
            self.camino.append(self.lugar)
        else:
            self.camino=[]
        self.colocar(lugar)
    def atras(self):
        if self.camino:
            self.colocar(self.camino.pop())
    def colocar(self,lugar):
        self.lugar=lugar
        self.pos=0
        self.vaciar()
        self.filtros={}
        self.k=0
        self.estado=self.carpeta=""
        self.buscar.clear()
        if lugar[0]=="lista":
            _,self.vista_actual,self.k,self.estado,self.carpeta,filtros,frase=lugar
            self.filtros=dict(filtros)
            self.buscar.setText(frase)
        self.mostrar()
    def sitio(self,vista="Biblioteca",k=0,estado="",carpeta="",filtros=(),frase=""):
        return ("lista",vista,k,estado,carpeta,tuple(dict(filtros).items()),frase)
    def mostrar(self):
        """Pintar el sitio actual con los datos que ya hay."""
        if not self.datos:
            return
        clase=self.lugar[0]
        if clase=="lista":
            self.interior.setCurrentIndex(1)
            self.cargar()
            return
        d=self.datos
        if clase=="revisar":
            self.interior.setCurrentIndex(2)
            self.encabezar(tr("Por revisar"),cuantas(sum(d["revisar"].values())))
            return
        self.vista_actual="Biblioteca"
        self.interior.setCurrentIndex(0)
        filas=[]
        def poner(nombre,x,destino,simbolo_carpeta="",cuenta=None):
            n=x["n"] if cuenta is None else cuenta
            dudas=x.get("dudas",0) if clase!="dudas" else 0
            filas.append(dict(nombre=nombre,detalle=cuantas(n),portada=x["portada"],simbolo=simbolo_carpeta,destino=destino,
                 dudas=tr("1 dudosa") if dudas==1 else tr("{0} dudosas",formato(dudas)) if dudas else ""))
        hoja=lambda k,estado: self.sitio(k=k,estado=estado)
        if clase=="dudas":
            for h in (*(h for c in d["carpetas"] for h in c["hojas"]),*d["propias"]):
                if h["dudas"]:
                    poner(self.nombres.get(h["k"],""),h,hoja(h["k"],"candidatas"),"duda",h["dudas"])
            self.encabezar(tr("Dudosas"),cuantas(d["revisar"]["dudosas"]))
        else:
            poner(tr("Todas"),dict(n=d["total"],portada=d["portada"]),self.sitio())
            for c in sorted(d["carpetas"],key=lambda c:-c["n"]):
                hojas=c["hojas"]
                poner(nombre_carpeta(c["c"]),c,self.sitio(carpeta=c["c"]) if len(hojas)>1 else hoja(hojas[0]["k"],"aceptadas"))
            for h in d["propias"]:
                poner(self.nombres.get(h["k"],""),h,hoja(h["k"],"aceptadas"))
            sin=d["revisar"]["sin_tema"]
            if sin:
                poner(tr("Sin tema"),dict(n=sin,portada=""),self.sitio("Sin clasificar"),"duda")
            self.encabezar(tr("Carpetas"),tr("{0} fotos y vídeos",formato(d["total"])))
        self.cuadricula.poner(filas)
        self.cuadricula.setFocus()
    def entrar(self,d):
        self.ir_a(d["destino"])
    def encabezar(self,titulo,detalle=""):
        self.owner.encabezar(titulo,detalle,bool(self.camino))
    def titulo_lista(self):
        if self.palabra() and self.vista_actual=="Biblioteca" and not (self.k or self.carpeta):
            return tr("Resultados de «{0}»",self.buscar.text())
        for p in reversed(self.filtros.get("pedidos",[])):
            if p.get("como"):
                return tr("Más como esta")
            if p.get("cara"):
                return tr("La misma persona")
            if p.get("frase"):
                return tr("Resultados de «{0}»",p["frase"])
            if p.get("texto"):
                return tr("Donde pone «{0}»",p["texto"])
        if self.k and self.madre():
            return nombre_carpeta(TEMAS[self.k][0])
        if self.k:
            n=self.nombres.get(self.k,"")
            return tr("{0} · por confirmar",n) if self.estado=="candidatas" else n
        if self.carpeta:
            return nombre_carpeta(self.carpeta)
        return tr(TITULOS.get(self.vista_actual,self.vista_actual))
    def destinos(self):
        """Carpetas a las que se puede mover, con su carpeta madre delante."""
        r=[]
        for clave,_,_ in CARPETAS:
            propias=[k for k,t in TEMAS.items() if t[0]==clave and t[3] not in ("ref","priv") and k in self.nombres]
            for k in propias:
                madre=nombre_carpeta(clave)
                r.append((k,self.nombres[k] if self.nombres[k]==madre else madre+"  ›  "+self.nombres[k]))
        return r+[(k,n) for k,n in self.nombres.items() if k not in TEMAS]

    # Lista de fotos -----------------------------------------------------
    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        QTimer.singleShot(0,self.redimensionar)
    def ajustar_tam(self):
        # Con poco sitio sobra el tamaño de las miniaturas, no el texto de al lado.
        self.tam.setVisible(bool(self.filas) and self.width()>=440)
    def redimensionar(self,*_):
        self.ajustar_tam()
        # Qt reserva el ancho de la barra de desplazamiento al repartir las columnas.
        w=max(100,self.lista.maximumViewportSize().width()-self.lista.style().pixelMetric(QStyle.PM_ScrollBarExtent,None,self.lista.verticalScrollBar())-2)
        lado=int(w/max(1,w//self.tam.value()))
        self.lista.setGridSize(QSize(lado,int(lado*.76)+(40 if self.vista_actual in CON_NOMBRE else 0)))
        QTimer.singleShot(60,self.siguiente_mini)
    def vaciar(self):
        self.revision+=1
        self.total=0
        self.lista.clear()
        self.pix={}
        self.filas=[]
        self.pendientes=[]
        self.cargando=False
        self.todos.setChecked(False)
        self.seleccion()
    def descartar_perfil(self):
        self.vaciar()
        self.cuadricula.vaciar()
        self.owner.charla.olvidar()
        self.datos=None
        self.res={}
        self.nombres={}
        self.filtros={}
        self.ultimo_filtro={}
        self.k=0
        self.estado=self.carpeta=""
        self.lugar=("inicio",)
        self.camino=[]
        self.buscar.clear()
        self.pos=0
        self.counter.clear()
        self.mensaje.clear()
        self.interior.setCurrentIndex(0)
    def actualizar_resumen(self,r,datos):
        self.res=r
        self.datos=datos
        self.nombres={k:nombre_categoria(k,n) for k,n,u in r.get("categorias",[])}
        self.revisar.contar(datos)
    def consulta_editada(self):
        # Editar la frase no cambia lo que ya se ve. Tampoco puede ampliar un lote.
        self.todos.setChecked(False)
        self.seleccion()
    def buscar_todo(self):
        s=self.buscar.text().strip()
        if not self.datos:
            return
        self.owner.stack.setCurrentIndex(2)
        repetida=self.lugar[0]=="lista" and bool(self.lugar[-1]) and bool(self.camino)
        if s:
            lugar=self.sitio(frase=s)
            if not self.conocida(s):
                # Cualquier otra frase se busca por lo que se ve en cada foto y cada vídeo.
                self.owner.burbuja(tr("Buscando…"))
                lugar=self.sitio(filtros=self.por_contenido(s),frase=s)
            self.colocar(lugar) if repetida else self.ir_a(lugar)
        elif repetida:
            self.atras()
    def por_contenido(self,s):
        """Una frase escrita en la caja, como filtros. «Con baja calidad» no es algo que se vea."""
        resto,mala=asistente.mala_calidad(s)
        resto=asistente.sin_relleno(resto)
        r=dict(calidad="Baja calidad") if mala else {}
        if resto:
            r["pedidos"]=[dict(frase=resto[:200],**asistente.busqueda(resto,self.temas_de(resto)))]
        return r
    def conocida(self,s):
        """Nombre de una persona o de un archivo."""
        from revision import simple
        nombres=[n for _,n,_ in self.res.get("personas",[])]
        return ("." in s.strip(" .") or "_" in s or any(x.isdigit() for x in s) or len(s)<3
                or simple(s) in {simple(n) for n in nombres if n})
    def temas_de(self,s):
        """Carpetas que se llaman justo así. Todo lo suyo responde a la búsqueda."""
        dentro=[c for c,_,_ in CARPETAS if asistente.carpeta_de(s,[nombre_carpeta(c)])]
        return [k for k,n in self.nombres.items() if asistente.carpeta_de(s,[n]) or k in TEMAS and TEMAS[k][0] in dentro]
    def palabra(self):
        """Lo escrito en la caja, salvo si ya se busca por lo que se ve."""
        s=self.buscar.text()
        visto=self.por_contenido(s.strip()[:200]) if s.strip() else {}
        return "" if visto and all(self.filtros.get(k)==v for k,v in visto.items()) else s
    def con_dudosas(self):
        """Una carpeta abierta enseña también las que podrían ir en ella, delante y marcadas."""
        return (self.vista_actual=="Biblioteca" and (bool(self.carpeta) or bool(self.k) and self.estado=="aceptadas") and
                not self.filtros and not self.palabra())
    def filtro(self):
        f=self.filtro_base()
        return dict(f,dudosas=True) if self.con_dudosas() else f
    def filtro_base(self):
        return dict(self.filtros,vista=self.vista_actual,k=self.k,estado_tema=self.estado,carpeta_tema=self.carpeta,
                    buscar=self.palabra(),pos=self.pos,limite=self.pag)
    def madre(self):
        """Carpeta abierta con sus temas, si tiene más de uno."""
        if self.vista_actual!="Biblioteca" or self.estado=="candidatas" or self.palabra() or self.filtros:
            return None
        clave=self.carpeta or (TEMAS[self.k][0] if self.k in TEMAS else "")
        c=next((c for c in self.datos["carpetas"] if c["c"]==clave),None)
        return c if c and len(c["hojas"])>1 else None
    def separar_temas(self):
        c=self.madre()
        self.temas.setVisible(c is not None)
        if c is None:
            return
        def ficha(rotulo,n,destino,puesta):
            b=boton(rotulo+"  "+formato(n),lambda:self.colocar(destino),"ficha")
            b.setCheckable(True)
            b.setChecked(puesta)
            return b
        botones=[ficha(tr("Todo"),c["n"]+c["dudas"],self.sitio(carpeta=c["c"]),not self.k)]
        botones+=[ficha(self.nombres.get(h["k"],""),h["n"]+h["dudas"],self.sitio(k=h["k"],estado="aceptadas"),h["k"]==self.k)
                  for h in sorted(c["hojas"],key=lambda h:-h["n"]) if h["n"] or h["k"]==self.k or h["dudas"]]
        w=QWidget()
        w.setLayout(fila(*botones,1,espacio=6))
        self.temas.setWidget(w)
        elegida=next(b for b in botones if b.isChecked())
        turno=self.revision
        QTimer.singleShot(0,lambda:turno==self.revision and self.temas.ensureWidgetVisible(elegida))
    def avisar(self):
        """La banda de arriba explica la lista y ofrece como mucho un paso."""
        texto,rotulo,accion="","",None
        hoja=next((h for c in (*self.datos["carpetas"],dict(hojas=self.datos["propias"])) for h in c["hojas"] if h["k"]==self.k),None)
        if self.res.get("muestra"):
            texto=tr("Solo se ha analizado una muestra. Reanuda el análisis para ver el resto.")
        elif {k for k,v in self.filtros.items() if v}=={"pedidos"}:
            if "como" in self.filtros["pedidos"][-1]:
                texto=tr("Las más parecidas a la primera, de más a menos.") if self.total>1 else tr("Ninguna otra se le parece bastante.")
        elif self.filtros:
            texto,rotulo,accion=tr("Lista filtrada."),tr("Quitar filtros"),self.quitar_filtros
        elif self.vista_actual=="Repetidas" and self.total:
            texto=tr("Copias exactas de otra foto, comprobadas byte a byte. Ocupan {0}. Al ordenar, una de cada va a la carpeta de su tema y estas a «Repetidas apartadas».",bytes_humanos(self.datos["repetidas_bytes"]))
        elif self.vista_actual=="Similares y ráfagas":
            texto=tr("Las que llevan el mismo código se parecen. No son copias exactas y nunca se apartan solas.")
        elif self.estado=="candidatas":
            texto=tr("La IA cree que son de «{0}». Elige las que acierta y pulsa «Sí, lo son».",self.nombres.get(self.k,""))
            if self.total and not any(self.filtros.values()):
                rotulo,accion=tr("Lo son todas"),self.aceptar_todas
        elif self.con_dudosas():
            madre=next((c for c in self.datos["carpetas"] if c["c"]==self.carpeta),None) if self.carpeta else hoja
            n=madre["dudas"] if madre else 0
            if n:
                texto=(tr("La del borde amarillo es dudosa. Elígela y di si es de aquí o muévela.") if n==1 else
                       tr("Las {0} del borde amarillo son dudosas. Elígelas y di si son de aquí o muévelas.",formato(n)))
                if self.k:
                    rotulo,accion=tr("Ver solo esas"),lambda:self.ir_a(self.sitio(k=self.k,estado="candidatas"))
        self.mensaje.setText(texto)
        self.boton_banda.setText(rotulo)
        self.boton_banda.setVisible(bool(rotulo))
        self.accion_banda=accion or (lambda:None)
        self.banda.setVisible(bool(texto))
    def cargar(self):
        self.vaciar()
        activos=sum(bool(v) for k,v in self.filtros.items() if k!="pedidos")
        self.bfiltros.setText(" "+(tr("Filtros · {0}",activos) if activos else tr("Filtros")))
        self.ultimo_filtro=self.filtro()
        d=self.owner.peticion("consulta",filtro=self.ultimo_filtro,revelar=not self.owner.ocultar)
        if not d:
            return
        self.total=d["total"]
        self.filas=d["filas"]
        if self.pos and not self.filas:
            self.pos=max(0,self.pos-self.pag)
            self.cargar()
            return
        self.encabezar(self.titulo_lista(),cuantas(self.total))
        self.avisar()
        self.separar_temas()
        self.aviso.clear()
        self.vacio.setVisible(not self.filas)
        self.lista.setVisible(bool(self.filas))
        self.ajustar_tam()
        for r in self.filas:
            item=QListWidgetItem()
            item.setData(Qt.UserRole,r)
            if "ruta" in r:
                item.setData(Qt.AccessibleTextRole,r["ruta"].rsplit("/",1)[-1])
            self.lista.addItem(item)
        self.pendientes=[i for i,r in enumerate(self.filas) if "ruta" in r and r["estado"] in ("OK","PENDIENTE")]
        varias=self.total>self.pag
        for w in (self.anterior,self.siguiente,self.counter):
            w.setVisible(varias)
        self.anterior.setEnabled(self.pos>0)
        self.siguiente.setEnabled(self.pos+len(self.filas)<self.total)
        self.counter.setText(tr("{0}–{1} de {2}",formato(self.pos+1),formato(self.pos+len(self.filas)),formato(self.total)))
        self.seleccion()
        self.redimensionar()
    def siguiente_mini(self,*_):
        if self.cargando or not self.isVisible() or not self.pendientes:
            return
        rect=self.lista.viewport().rect().adjusted(0,-10,0,65)
        i=next((x for x in self.pendientes if self.lista.visualItemRect(self.lista.item(x)).intersects(rect)),None)
        if i is None:
            return
        self.pendientes.remove(i)
        r=self.filas[i]
        self.cargando=True
        rev=self.revision
        def aplicar(z):
            if rev!=self.revision:
                return
            self.cargando=False
            if "_bin" in z:
                pix=imagen_rgb(z)
                if not pix.isNull():
                    self.pix[r["u"]]=pix
                    self.lista.viewport().update(self.lista.visualItemRect(self.lista.item(i)))
            elif z.get("error") in REVOCAR_VISTA:
                self.vaciar()
                self.owner.fallo(z["error"])
                return
            QTimer.singleShot(0,self.siguiente_mini)
        mostrar_tema={} if self.owner.ocultar or r["tipo"]!="video" or not self.k else dict(tema=self.k)
        self.owner.bus.pedir("vista",aplicar,u=r["u"],lado=440,revelar=not self.owner.ocultar,**mostrar_tema)
    def pagina(self,delta):
        self.pos=max(0,self.pos+delta*self.pag)
        self.cargar()
    def primera(self):
        self.pos=0
        self.cargar()
    def quitar_filtros(self):
        self.filtros={}
        self.primera()
    def filtrar(self):
        if Filtros(self).exec_():
            self.primera()

    # Selección y correcciones -------------------------------------------
    def indices(self):
        return sorted(self.lista.row(i) for i in self.lista.selectedItems())
    def propuesta(self):
        """El tema que se confirma con la selección, o 0 si no todas son dudosas del mismo."""
        if self.estado=="candidatas":
            return self.k
        if self.todos.isChecked() or not self.con_dudosas():
            return 0
        temas=set()
        for i in self.indices():
            d=self.filas[i]
            temas.add(d["etiquetas"][0][0] if sin_confirmar(d) else 0)
        return temas.pop() if len(temas)==1 else 0
    def quitar_seleccion(self):
        self.todos.setChecked(False)
        self.lista.clearSelection()
    def seleccion(self,*_):
        n=len(self.indices())
        todos=self.todos.isChecked()
        self.todos.setEnabled(bool(self.total) and self.palabra()==self.ultimo_filtro.get("buscar",""))
        k=self.total if todos else n
        self.todos.setText(tr("Elegir todo ({0})",formato(self.total)) if self.total else tr("Elegir todo"))
        self.seleccionadas.setText(tr("1 elegida") if k==1 else tr("{0} elegidas",formato(k)))
        self.barra.setVisible(bool(k))
        dudosas=self.estado=="candidatas"
        agrupada=self.vista_actual in ("Repetidas","Similares y ráfagas")
        k_dudosa=self.propuesta() if k else 0
        self.confirmar.setVisible(bool(k_dudosa))
        self.confirmar.setText(tr("Sí, lo es") if k==1 else tr("Sí, lo son"))
        self.negar.setVisible(bool(self.k or k_dudosa))
        self.ver.setVisible(not todos and n==1)
        self.comparar.setVisible(not todos and n==2)
        self.serie.setVisible(agrupada and not todos and n==1)
        una=self.filas[self.indices()[0]] if n==1 and not todos else {}
        self.como.setVisible(una.get("estado")=="OK" and not una.get("privado") and not agrupada and not dudosas)
        self.marcar.setVisible(not dudosas)
        if hasattr(self.owner,"charla"):
            self.owner.charla.seleccion()
    def accion(self,accion,valor=0,k=0,grupos=None):
        todos=self.todos.isChecked() and grupos is None
        if todos and (not self.total or self.filtro()!=self.ultimo_filtro):
            self.todos.setChecked(False)
            return False
        grupos=grupos if grupos is not None else [self.filas[i]["gid"] for i in self.indices()]
        if todos and not confirmar(self,tr("Aplicar a todo"),tr("Cambiará la clasificación de {0} elementos, también los de otras páginas. Los originales no se tocan y puedes deshacerlo.",formato(self.total)),tr("Aplicar a todo")):
            return False
        d=self.owner.peticion("accion",accion=accion,k=k,valor=valor,grupos=grupos,todos=todos,filtro=self.ultimo_filtro,
                                independiente=False)
        if d is not None:
            self.decir(tr("1 cambio guardado") if d["cambios"]==1 else tr("{0} cambios guardados",formato(d["cambios"])))
            return True
        return False
    def decir(self,texto):
        self.ultimo_aviso=texto
        self.owner.burbuja(texto)
    def corregir(self,accion,valor,k=None):
        if self.accion(accion,valor,self.k if k is None else k):
            self.owner.resultados()
    def aceptar_todas(self):
        """Confirmar de una vez una carpeta entera de dudosas. Se puede deshacer."""
        self.todos.setChecked(True)
        n=self.total
        if self.accion("etiqueta",1,self.k):
            nombre=self.nombres.get(self.k,"")
            # Vuelve a la lista de dudosas, lista para la siguiente carpeta.
            self.lugar=self.camino.pop() if self.camino else ("dudas",)
            self.pos=0
            self.owner.resultados()
            self.decir(tr("1 foto en «{0}».",nombre) if n==1 else tr("{0} fotos en «{1}».",formato(n),nombre))
    def mover_a(self):
        d=MoverA(self)
        if d.exec_() and d.k:
            self.corregir("mover",1,d.k)
    def marcas(self):
        d=QDialog(self)
        d.setWindowTitle(tr("Marcar"))
        d.setLayout(caja([etiqueta(tr("Marcar la selección"),"h2"),
             etiqueta(tr("Apartar es reversible. No borra ni mueve ningún original."),"texto",True),
             fila(boton(tr("Apartar"),lambda:d.done(1)),boton(tr("Quitar marca"),lambda:d.done(2)),1,boton(tr("Conservar"),lambda:d.done(3),"primario"))],margen=24,espacio=16))
        v=d.exec_()
        if v and self.accion("marca",v-2):
            self.owner.resultados()
    def volver_atras(self):
        resultado=self.owner.peticion("accion",accion="deshacer")
        if resultado and resultado["cambios"]:
            self.decir(tr("Cambio deshecho"))
            self.owner.resultados()
        elif resultado:
            self.decir(tr("No hay cambios que deshacer."))
    def mas_como(self):
        indices=self.indices()
        if len(indices)==1 and not self.todos.isChecked():
            self.ir_a(self.sitio(filtros=dict(pedidos=[dict(como=self.filas[indices[0]]["gid"])])))
    def mostrar_serie(self):
        indices=self.indices()
        if len(indices)!=1 or self.todos.isChecked():
            return
        r=self.filas[indices[0]]
        if self.vista_actual=="Repetidas":
            self.ir_a(self.sitio("Todas las rutas",filtros=dict(grupo=r["gid"])))
        elif self.vista_actual=="Similares y ráfagas" and r.get("similar"):
            self.ir_a(self.sitio("Similares y ráfagas",filtros=dict(similares=r["similar"])))
    def abrir(self,i=None):
        if not self.filas:
            return
        from visor import Visor
        i=i if i is not None else max(0,self.lista.currentRow())
        x=Visor(self,i)
        x.exec_()
        if not self.owner.disponible:
            return
        if x.destino:
            self.ir_a(self.sitio("Todas las rutas",filtros=x.destino))
            return
        if x.cambios:
            self.owner.resultados()
        if x.indice<len(self.filas):
            self.lista.setCurrentRow(x.indice)
    def comparacion(self):
        from visor import Comparar
        if len(self.indices())==2:
            Comparar(self,self.indices()).exec_()
