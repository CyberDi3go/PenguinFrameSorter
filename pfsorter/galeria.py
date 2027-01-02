"""Carpetas por tema, mosaicos que se recorren con la rueda, filtros y correcciones por lote."""
from estilo import *
import asistente
from carpetas import CELDA,Cuadricula,Gente,Retratos,Suave
from idioma import mes_legible,nombre_carpeta
from nombres import arreglar
from temas import TEMAS,CARPETAS

VISTAS=["Biblioteca","Repetidas","Similares y ráfagas","No se pudo analizar","Revisión privada","Apartadas","Conservadas","Todas las rutas"]
TITULOS={"Biblioteca":"Todas","Conservadas":"Favoritas","Similares y ráfagas":"Parecidas",
         "No se pudo analizar":"No se abrieron","Revisión privada":"Contenido sensible"}
# Listas en las que importa dónde está cada archivo.
CON_NOMBRE=("Repetidas","Todas las rutas","No se pudo analizar")
# Fotos que llegan de una vez al bajar, y las que caben en una consulta.
TANDA,TOPE_CONSULTA=96,480

def cuantas(n):
    return tr("1 elemento") if n==1 else tr("{0} elementos",formato(n))

class Tarjeta(QStyledItemDelegate):
    def __init__(self,contenedor):
        super().__init__(contenedor.lista)
        self.g=contenedor
    def sizeHint(self,op,ix):
        return self.g.lista.gridSize()
    @staticmethod
    def circulo(r):
        return QRectF(r.right()-34,r.top()+10,24,24)
    def preparada(self,u,pix,tam,escala):
        """La miniatura ya recortada, redondeada y a su tamaño. Así moverla no cuesta nada."""
        medida=(round(tam.width()*escala),round(tam.height()*escala))
        lista=self.g.listas.get(u)
        if lista is not None and (lista.width(),lista.height())==medida:
            return lista
        self.g.listas[u]=lista=self.preparar(pix,tam,escala,9)
        return lista
    @staticmethod
    def preparar(pix,tam,escala,radio):
        lista=QPixmap(round(tam.width()*escala),round(tam.height()*escala))
        lista.setDevicePixelRatio(escala)
        lista.fill(Qt.transparent)
        q=QPainter(lista)
        q.setRenderHint(QPainter.Antialiasing)
        q.setRenderHint(QPainter.SmoothPixmapTransform)
        sitio=QRectF(0,0,lista.width()/escala,lista.height()/escala)
        forma=QPainterPath()
        forma.addRoundedRect(sitio,radio,radio)
        q.setClipPath(forma)
        q.fillRect(sitio,tinta("miniatura"))
        z=max(sitio.width()/pix.width(),sitio.height()/pix.height())
        q.drawPixmap(sitio,pix,QRectF((pix.width()-sitio.width()/z)/2,(pix.height()-sitio.height()/z)/2,
                                      sitio.width()/z,sitio.height()/z))
        q.end()
        return lista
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
        elegida=op.state & QStyle.State_Selected or self.g.todos.isChecked()
        forma=QPainterPath()
        forma.addRoundedRect(foto,9,9)
        oculta="ruta" not in d
        nombre=tr("Contenido oculto") if oculta else d["ruta"].rsplit("/",1)[-1]
        pix=self.g.pix.get(d["u"])
        if pix:
            p.drawPixmap(foto.topLeft(),self.preparada(d["u"],pix,foto.size(),p.device().devicePixelRatioF()))
        else:
            p.fillPath(forma,tinta("miniatura"))
            c=foto.center()
            pintar(p,"candado" if oculta else "alerta" if d["estado"] not in ("OK","PENDIENTE") else
                   "video-color" if d["tipo"]=="video" else "foto-color",QRectF(c.x()-18,c.y()-30,36,36),tinta("tenue"))
            p.setFont(tipografia(12))
            p.setPen(tinta("tenue"))
            p.drawText(QRectF(foto.left()+8,c.y()+10,foto.width()-16,18),Qt.AlignCenter,
                       p.fontMetrics().elidedText(nombre,Qt.ElideMiddle,int(foto.width()-16)))
        if elegida:
            p.fillPath(forma,QColor(28,113,216,70))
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
                placa(foto.x()+8,foto.y()+34 if d["n"]>1 else foto.y()+8,tr("Apartada") if d["marca"]<0 else tr("Favorita"))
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

class Mosaico(Suave):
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

class QuienEs(QDialog):
    """Las personas con nombre a la vista, primero las más parecidas, y un sitio para escribir otro."""
    def __init__(self,g,filas,escrito=""):
        super().__init__(g)
        self.nombre=""
        self.filas=filas
        self.setWindowTitle(tr("¿Quién es?"))
        self.escrito=campo(tr("Escribe su nombre"))
        self.escrito.setMaxLength(80)
        self.escrito.setText(escrito)
        self.guardar=boton(tr("Guardar"),self.aceptar,"primario")
        self.caras=Retratos(g.owner)
        self.caras.abierta.connect(lambda d:self.usar(d["nombre"]))
        self.caras.setVisible(bool(filas))
        montar(self,Cabecera(tr("¿Quién es?"),[boton(tr("Cancelar"),self.reject)],[self.guardar]),self.escrito,
            etiqueta(tr("Pulsa una cara o escribe un nombre. Se puede deshacer.") if filas else tr("Se puede deshacer."),"menor",True),
            *([(self.caras,1)] if filas else []),espacio=10)
        self.escrito.textChanged.connect(self.filtrar)
        self.escrito.returnPressed.connect(self.aceptar)
        sitio=g.owner.size()
        self.resize(min(700,max(420,sitio.width()-60)),min(600 if len(filas)>4 else 390,max(390,sitio.height()-60)) if filas else self.sizeHint().height())
        self.filtrar()
        self.escrito.setFocus()
        self.escrito.selectAll()
    def filtrar(self):
        from revision import simple
        s=simple(self.escrito.text().strip())
        self.guardar.setEnabled(bool(s))
        if self.filas:
            # Si nada coincide se ven todas. Lo escrito puede ser alguien nuevo.
            otro=arreglar(s,[d["nombre"] for d in self.filas])[0] if s else ""
            self.caras.poner([d for d in self.filas if s in simple(d["nombre"]) or d["nombre"]==otro] or self.filas)
    def aceptar(self):
        if self.escrito.text().strip():
            self.usar(self.escrito.text().strip())
    def usar(self,nombre):
        self.nombre=nombre
        self.accept()
    def done(self,n):
        super().done(n)
        self.caras.vaciar()
        self.deleteLater()

class QueCara(QDialog):
    """Las caras de una foto, para señalar de quién se habla."""
    def __init__(self,g,nombre,caras):
        super().__init__(g)
        self.cara=""
        self.setWindowTitle(tr("¿Quién es?"))
        self.caras=Retratos(g.owner)
        # Solo caras, sin nombre ni cuenta debajo.
        self.caras.ALTO=146
        self.caras.abierta.connect(self.usar)
        montar(self,Cabecera(tr("¿Cuál es {0}?",nombre),[boton(tr("Cancelar"),self.reject)],(),tr("Pulsa su cara.")),(self.caras,1))
        sitio=g.owner.size()
        # Una fila de caras no necesita el alto de tres.
        ancho=min(620,max(420,sitio.width()-60))
        renglones=-(-len(caras)//max(1,(ancho-60)//CELDA.width()))
        self.resize(ancho,min(92+self.caras.ALTO*min(3,renglones),max(260,sitio.height()-60)))
        self.caras.poner([dict(nombre="",detalle="",portada=c["id"],u=c["u"],caja=c["caja"]) for c in caras])
        self.caras.setFocus()
    def usar(self,d):
        self.cara=d["portada"]
        self.accept()
    def done(self,n):
        super().done(n)
        self.caras.vaciar()
        self.deleteLater()

class MoverA(QDialog):
    """Las carpetas a la vista, con las más probables delante. Un clic y listo."""
    def __init__(self,g,elegidas,cuantas=0):
        super().__init__(g)
        self.g=g
        self.k=0
        n=cuantas or len(elegidas)
        self.setWindowTitle(tr("Cambiar de carpeta"))
        self.filtro=campo(tr("Buscar una carpeta o escribir una nueva"))
        self.nueva=simbolo(boton(tr("Crear «{0}»",""),self.crear,"primario"),"mas")
        self.carpetas=Cuadricula(g.owner)
        self.carpetas.abierta.connect(self.usar)
        self.filas=g.fichas_destino(elegidas)
        # Lo que se va a mover, para no perderlo de vista.
        muestra=[]
        for d in elegidas[:4]:
            if d["u"] in g.pix:
                w=QLabel()
                w.setFixedSize(60,46)
                w.setPixmap(g.lista.itemDelegate().preparar(g.pix[d["u"]],QSizeF(60,46),self.devicePixelRatioF(),8))
                muestra.append(w)
        # Sin ninguna con ese nombre, se ofrece crearla en el sitio donde estarían.
        self.ninguna=etiqueta(tr("No hay ninguna carpeta con ese nombre."),"texto",True)
        self.ninguna.setAlignment(Qt.AlignCenter)
        self.nueva.setMinimumHeight(38)
        self.hueco=QWidget()
        self.hueco.setLayout(caja([2,(Dibujo("carpeta",64),0,Qt.AlignCenter),self.ninguna,3],espacio=12))
        montar(self,Cabecera(tr("¿A qué carpeta va?") if n==1 else tr("¿A qué carpeta van las {0}?",formato(n)),
                             [boton(tr("Cancelar"),self.reject)],(),tr("Pulsa una carpeta. Se puede deshacer.")),
            fila(*muestra,(self.filtro,1),self.nueva,espacio=8),(self.carpetas,1),(self.hueco,1),espacio=12)
        self.filtro.textChanged.connect(self.filtrar)
        self.filtro.returnPressed.connect(self.primera)
        sitio=g.owner.size()
        self.resize(min(746,max(420,sitio.width()-60)),min(680,max(420,sitio.height()-60)))
        self.filtrar()
        self.filtro.setFocus()
    def filtrar(self):
        from revision import simple
        escrito=self.filtro.text().strip()
        s=simple(escrito)
        # «Fotos de gatos» y «Gatos» son la misma carpeta para quien la busca.
        self.visibles=[d for d in self.filas if s in simple(d["nombre"]+" "+d["madre"])]
        self.visibles.sort(key=lambda d:bool(s) and not simple(d["nombre"]).startswith(s))
        self.carpetas.poner(self.visibles)
        self.nueva.setVisible(bool(s) and not any(simple(d["nombre"])==s for d in self.filas))
        self.nueva.setText(" "+tr("Crear «{0}»",escrito[:28]))
        self.carpetas.setVisible(bool(self.visibles))
        self.hueco.setVisible(not self.visibles)
    def primera(self):
        if self.visibles and self.filtro.text().strip():
            self.usar(self.visibles[0])
        elif not self.nueva.isHidden():
            self.crear()
    def crear(self):
        r=self.g.owner.peticion("categoria",k=0,nombre=self.filtro.text().strip())
        if r is not None:
            self.elegir(r["k"])
    def usar(self,d):
        self.elegir(d["destino"])
    def elegir(self,k):
        self.k=k
        self.g.recientes=[k,*(x for x in self.g.recientes if x!=k)][:3]
        self.accept()
    def done(self,n):
        super().done(n)
        self.carpetas.vaciar()
        self.deleteLater()

class Cuentas(QStyledItemDelegate):
    """El nombre a la izquierda y cuántas fotos tiene a la derecha."""
    ALTO=40
    def sizeHint(self,op,ix):
        return QSize(100,self.ALTO)
    def paint(self,p,op,ix):
        o=QStyleOptionViewItem(op)
        self.initStyleOption(o,ix)
        o.text=""
        o.widget.style().drawControl(QStyle.CE_ItemViewItem,o,p,o.widget)
        if ix.row()+1<ix.model().rowCount():
            p.fillRect(QRect(op.rect.left(),op.rect.bottom(),op.rect.width(),1),tinta("control"))
        r=QRectF(op.rect).adjusted(14,0,-16,0)
        n=ix.data(Qt.UserRole)
        for lado,s,tono in ((Qt.AlignRight,n or "","tenue"),(Qt.AlignLeft,ix.data(),"texto")):
            p.setFont(tipografia(13,False))
            p.setPen(tinta(tono))
            m=p.fontMetrics()
            p.drawText(r,int(lado|Qt.AlignVCenter),m.elidedText(s,Qt.ElideMiddle,int(r.width())))
            r.setRight(r.right()-m.horizontalAdvance(s)-12)

class Listado(Suave):
    """Tarjeta con carpetas y sus cuentas. Solo para leer, tan alta como haga falta."""
    def __init__(self,filas=(),tope=9):
        super().__init__()
        self.tope=tope
        self.setObjectName("tarjeta")
        self.setItemDelegate(Cuentas(self))
        self.setSelectionMode(QAbstractItemView.NoSelection)
        self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        for nombre,n in filas:
            q=QListWidgetItem(nombre.replace("/","  ›  "))
            q.setData(Qt.UserRole,formato(n))
            self.addItem(q)
        self.setMaximumHeight(max(1,self.count())*Cuentas.ALTO+2)
    def sizeHint(self):
        return QSize(300,min(max(1,self.count()),self.tope)*Cuentas.ALTO+2)
    def minimumSizeHint(self):
        return QSize(100,min(max(1,self.count()),2)*Cuentas.ALTO+2)

class Valores(QDialog):
    """Fechas, cámaras o carpetas que hay en la colección, con su cuenta."""
    TITULOS={"carpeta":"¿De qué carpeta?","fecha":"¿De cuándo?","dispositivo":"¿Con qué cámara?"}
    def __init__(self,parent,clave):
        super().__init__(parent)
        self.owner=parent.g.owner
        self.clave=clave
        self.setWindowTitle(tr(self.TITULOS[clave]))
        self.resize(480,505)
        self.lista=Suave()
        self.lista.setObjectName("tarjeta")
        self.lista.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.lista.setItemDelegate(Cuentas(self.lista))
        self.lista.itemActivated.connect(lambda _:self.usar())
        self.elegir=boton(tr("Elegir"),self.usar,"primario")
        self.lista.verticalScrollBar().valueChanged.connect(self.al_bajar)
        montar(self,Cabecera(tr(self.TITULOS[clave]),[boton(tr("Cancelar"),self.reject)],[self.elegir]),(self.lista,1))
        self.filas=[]
        self.leidas=0
        self.mas=True
        # Antes de los meses de cada año, el año entero.
        self.anios={d["nombre"]:d["n"] for d in (self.owner.peticion("valores",campo="anio") or {}).get("filas",[])} if clave=="fecha" else {}
        self.elegir.setEnabled(False)
        self.agregar(dict(nombre="",n=0,clave=""))
        self.cargar()
        if self.leidas:
            puesto=parent.valores[clave]
            self.lista.setCurrentRow(next((i for i,d in enumerate(self.filas) if puesto and d["nombre"]==puesto),1))
        else:
            self.lista.clear()
            self.lista.addItem(tr("Tus fotos no lo dicen"))
            self.lista.setEnabled(False)
    def cargar(self):
        r=self.owner.peticion("valores",campo=self.clave,pos=self.leidas) if self.mas else None
        self.mas=bool(r and r["mas"])
        if not r:
            return
        self.leidas+=len(r["filas"])
        for d in r["filas"]:
            anio=d["nombre"][:4]
            if anio in self.anios:
                self.agregar(dict(nombre=anio,n=self.anios.pop(anio),clave=""))
            self.agregar(d)
        self.elegir.setEnabled(bool(self.leidas))
    def agregar(self,d):
        self.filas.append(d)
        x=QListWidgetItem(("      " if self.clave=="fecha" and len(d["nombre"])>4 else "")+(rotulo_valor(self.clave,d["nombre"]) or tr("Cualquiera")))
        x.setData(Qt.UserRole,formato(d["n"]) if d["n"] else "")
        self.lista.addItem(x)
    def al_bajar(self,v):
        if v>self.lista.verticalScrollBar().maximum()-self.lista.verticalScrollBar().pageStep():
            self.cargar()
    def usar(self):
        i=self.lista.currentRow()
        if 0<=i<len(self.filas):
            self.dato=self.filas[i]
            self.accept()

def rotulo_valor(clave,v):
    """«2024-08» como agosto de 2024, y lo que está suelto en la carpeta elegida, con palabras."""
    return mes_legible(v) if clave=="fecha" else tr("Sin subcarpeta") if clave=="carpeta" and v=="/" else v

class Elige(QComboBox):
    """Como los otros desplegables, pero abre una lista con cuentas."""
    def __init__(self,funcion):
        super().__init__()
        self.addItem("")
        self.funcion=funcion
    def showPopup(self):
        self.funcion()
    def wheelEvent(self,ev):
        ev.ignore()

class Filtros(QDialog):
    """Una tarjeta con lo que se puede pedir a la vez. Nada se escribe a mano."""
    def __init__(self,g):
        super().__init__(g)
        self.g=g
        self.setWindowTitle(tr("Filtros"))
        self.setMinimumWidth(470)
        self.campos={}
        self.valores={k:g.filtros.get(k,"") for k in ("fecha","carpeta","dispositivo")}
        self.carpeta_id=g.filtros.get("carpeta_id","")
        renglones=[]
        for k,n,lista_ in [
            ("tipo",tr("Tipo"),[(tr("Fotos"),"foto"),(tr("Vídeos"),"video")]),
            ("calidad",tr("Calidad"),["Baja calidad","Oscuras","Borrosa","Resolución baja"]),
            ("persona",tr("Persona"),[(n+"  ·  "+str(c),p) for p,n,c in g.res.get("personas",[]) if n]),
            ("fecha",tr("Fecha"),None),("carpeta",tr("Carpeta de origen"),None),("dispositivo",tr("Cámara"),None)]:
            if k=="persona" and not lista_:
                continue
            if lista_:
                w=opciones([(tr("Cualquiera"),"")]+lista_)
                w.setCurrentIndex(max(0,w.findData(g.filtros.get(k,""))))
            else:
                w=Elige(lambda clave=k:self.elegir(clave))
            w.setFixedWidth(230)
            w.setAccessibleName(n)
            self.campos[k]=w
            renglones.append(renglon(n,"",w))
        self.rotular()
        quitar=boton(tr("Quitar todos"),self.limpiar)
        quitar.setMinimumHeight(38)
        quitar.setVisible(any(self.valores.values()) or any(g.filtros.get(k) for k in self.campos))
        montar(self,Cabecera(tr("Filtros"),[boton(tr("Cancelar"),self.reject)],[boton(tr("Aplicar"),self.aplicar,"primario")]),
            lista(*renglones),quitar,espacio=18)
    def rotular(self):
        for k,v in self.valores.items():
            s=rotulo_valor(k,v) if v else tr("Cualquiera")
            self.campos[k].setItemText(0,self.campos[k].fontMetrics().elidedText(s,Qt.ElideMiddle,180))
            self.campos[k].setToolTip(s if self.campos[k].itemText(0)!=s else "")
    def elegir(self,k):
        dialogo=Valores(self,k)
        if dialogo.exec_():
            self.valores[k]=dialogo.dato["nombre"]
            if k=="carpeta":
                self.carpeta_id=dialogo.dato["clave"]
            self.rotular()
    def limpiar(self):
        self.g.filtros={}
        self.accept()
    def aplicar(self):
        # Lo que se elige aquí sustituye a lo que pidió el asistente sobre lo mismo.
        sobra=("junto","alguien","solos") if "persona" in self.campos and self.campos["persona"].currentData()!=self.g.filtros.get("persona","") else ()
        for k in (*sobra,*(("sin_calidad",) if self.campos["calidad"].currentData() else ())):
            self.g.filtros.pop(k,None)
        self.g.filtros.update({k:w.currentData() for k,w in self.campos.items() if k not in self.valores},**self.valores)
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
        self.resultado=None
        self.recientes=[]
        self.pix={}
        self.listas={}
        self.pos=0
        self.total=0
        self.pag=TANDA
        self.sin_vista=set()
        self.trayendo=False
        self.revision=0
        self.cargando=False
        self.buscar=campo(tr("Buscar fotos"))
        self.buscar.setClearButtonEnabled(False)
        self.buscar.returnPressed.connect(self.buscar_todo)
        self.cuadricula=Cuadricula(owner)
        self.cuadricula.abierta.connect(self.entrar)
        self.gente=Gente(owner,self.entrar)
        self.gente.caras.opciones.connect(self.menu_cara)
        # En las fotos de una persona, su nombre se escribe ahí mismo.
        self.quien=campo(tr("Escribe su nombre"))
        self.quien.setMaxLength(80)
        self.quien.setFixedWidth(230)
        self.quien.returnPressed.connect(self.nombrar)
        self.quien.hide()
        self.mensaje=etiqueta("","texto",True)
        self.mensaje.setObjectName("")
        self.boton_banda=boton("",lambda:self.accion_banda())
        self.accion_banda=lambda:None
        self.banda=panel(fila((self.mensaje,1),self.quien,self.boton_banda),estilo="sugerencia",margen=0)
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
        self.deshacer=simbolo(boton(" "+tr("Deshacer"),self.volver_atras,"plano"),"deshacer",tr("Deshacer el último cambio (Ctrl+Z)"))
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
        self.lista.itemSelectionChanged.connect(self.eligiendo)
        self.lista.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lista.customContextMenuRequested.connect(self.con_boton_derecho)
        self.lista.verticalScrollBar().valueChanged.connect(self.al_bajar)
        self.lista.setObjectName("miniaturas")
        self.vacio=QWidget()
        self.nada=etiqueta("","h2")
        self.pista=etiqueta("","texto")
        self.vacio.setLayout(caja([1,(Dibujo("foto"),0,Qt.AlignCenter),(self.nada,0,Qt.AlignCenter),(self.pista,0,Qt.AlignCenter),2],espacio=12))
        self.seleccionadas=etiqueta("","h3")
        self.mover=simbolo(boton(" "+tr("Cambiar de carpeta"),self.mover_a,nombre="moverA"),"carpeta")
        self.ajena=simbolo(boton(" "+tr("No es esta persona"),self.separar,nombre="otraPersona"),"cerrar")
        # Lo que se usa de vez en cuando no compite con lo de siempre.
        self.mas=simbolo(boton("",self.desplegar,"plano","masAcciones"),"menu",tr("Más acciones"))
        self.soltar=simbolo(boton("",self.quitar_seleccion,"plano"),"cerrar",tr("Quitar la selección"))
        # Al elegir fotos, sus botones ocupan el sitio de las herramientas. Nada tapa las fotos.
        self.barra=QWidget()
        # Con el asistente abierto y la ventana pequeña no caben en una línea.
        self.barra.setLayout(Renglones((self.seleccionadas,self.ajena,self.mover,self.mas,self.soltar)))
        self.herramientas=QWidget()
        self.herramientas.setLayout(fila((self.aviso,1),self.deshacer,self.bfiltros,self.tam))
        # Al elegir, las fotos no se mueven de su sitio.
        for w in (self.barra,self.herramientas):
            w.layout().setContentsMargins(0,3,0,3)
            w.setMinimumHeight(40)
        self.anterior=simbolo(boton("",lambda:self.pagina(-1),"plano"),"atras",tr("Página anterior"))
        self.siguiente=simbolo(boton("",lambda:self.pagina(1),"plano"),"sigue",tr("Página siguiente"))
        self.counter=etiqueta("","menor")
        rejilla=QWidget()
        superior=columna(self.temas,self.banda,
            fila(self.todos,(self.herramientas,1),(self.barra,1),self.anterior,self.counter,self.siguiente),espacio=8)
        superior.setContentsMargins(0,0,24,0)
        rejilla.setLayout(columna(superior,(self.lista,1),(self.vacio,1),espacio=8))
        self.interior=QStackedWidget()
        for w in (self.cuadricula,rejilla,self.gente):
            self.interior.addWidget(w)
        self.setLayout(caja([self.interior]))
        QShortcut(QKeySequence("Ctrl+Z"),self,activated=self.volver_atras)
        QShortcut(QKeySequence("Space"),self.lista,activated=self.abrir)
        QShortcut(QKeySequence("Ctrl+A"),self.lista,activated=self.elegir_todas)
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
    def ir_a_resultado(self,lugar):
        """Una búsqueda o una petición sustituye a la anterior. Atrás sale de todas a la vez."""
        if self.lugar==self.resultado and self.camino:
            self.colocar(lugar)
        else:
            self.ir_a(lugar)
        self.resultado=self.lugar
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
        if clase in ("personas","sueltas"):
            self.interior.setCurrentIndex(2)
            self.mostrar_gente(clase=="sueltas")
            return
        self.vista_actual="Biblioteca"
        self.interior.setCurrentIndex(0)
        filas=[]
        def poner(nombre,x,destino,simbolo_carpeta="",cuenta=None):
            n=x["n"] if cuenta is None else cuenta
            filas.append(dict(nombre=nombre,detalle=cuantas(n),portada=x["portada"],simbolo=simbolo_carpeta,destino=destino))
        hoja=lambda k,estado: self.sitio(k=k,estado=estado)
        poner(tr("Todas"),dict(n=d["total"],portada=d["portada"]),self.sitio())
        for c in sorted(d["carpetas"],key=lambda c:-c["n"]):
            hojas=c["hojas"]
            poner(nombre_carpeta(c["c"]),c,self.sitio(carpeta=c["c"]) if len(hojas)>1 else hoja(hojas[0]["k"],"aceptadas"))
        for h in d["propias"]:
            poner(self.nombres.get(h["k"],""),h,hoja(h["k"],"aceptadas"))
        if d["fallidas"]:
            poner(tr("No se abrieron"),dict(n=d["fallidas"],portada=""),self.sitio("No se pudo analizar"),"alerta")
        self.encabezar(tr("Carpetas"),tr("{0} fotos y vídeos",formato(d["total"])))
        self.cuadricula.poner(filas)
        self.cuadricula.setFocus()
    def entrar(self,d):
        self.ir_a(d["destino"])
    def mostrar_gente(self,sueltas):
        """Las personas que más salen. Al final, las que solo salen una vez."""
        titulo=tr("Salen una sola vez") if sueltas else tr("Personas")
        self.encabezar(titulo,"")
        if not self.res.get("caras"):
            self.gente.avisar(tr("Las fotos de cada persona, juntas"),
                tr("Para eso hace falta «Agrupar por personas», en las opciones avanzadas al empezar.") if self.owner.memoria else
                tr("Solo hace falta una vez. Se hace en este equipo y no cambia nada de sitio."),not self.owner.memoria)
            return
        r=self.owner.peticion("rostros",sueltas=sueltas)
        if not r:
            return
        filas=[dict(nombre=f["nombre"] or tr("¿Quién es?"),anonima=not f["nombre"],detalle=cuantas(f["n"]),
                    portada=f["p"],u=f["u"],caja=f["caja"],destino=self.sitio(filtros=dict(persona=f["p"]))) for f in r["filas"]]
        cuantos=len(filas)
        if r["sueltas"] and not sueltas:
            filas.append(dict(nombre=tr("Salen una sola vez"),detalle=formato(r["sueltas"]),portada="",destino=("sueltas",)))
        if not filas:
            self.gente.avisar(tr("No hay caras claras en tus fotos"),tr("Solo se tienen en cuenta las que se ven bien y de cerca."))
            return
        self.encabezar(titulo,tr("1 persona") if cuantos==1 else tr("{0} personas",formato(cuantos)))
        self.gente.poner(filas,tr("Abre una cara para ver sus fotos. Con el botón derecho eliges quién es."))
    def persona(self):
        """La persona de la lista abierta, si es la suya."""
        return self.filtros.get("persona","") if self.lugar[0]=="lista" else ""
    def nombre_de(self,p):
        return next((n for q,n,_ in self.res.get("personas",[]) if q==p),"")
    def renombrar(self):
        self.quien.setText(self.nombre_de(self.persona()))
        self.quien.show()
        self.quien.setFocus()
        self.quien.selectAll()
        self.boton_banda.setText(tr("Guardar"))
        self.accion_banda=self.nombrar
    def nombrar(self):
        if self.persona() and self.quien.text().strip():
            self.decir_quien(self.quien.text().strip(),self.persona())
        else:
            self.quien.setFocus()
    def nombre_bueno(self,nombre,salvo=""):
        """Un nombre casi igual a otro ya puesto es ese otro. Si puede ser otra persona, se pregunta."""
        otro,seguro=arreglar(nombre,[n for p,n,_ in self.res.get("personas",[]) if n and p!=salvo])
        if not otro or seguro:
            return otro or nombre
        r=aviso(self,tr("¿Es {0}?",otro),tr("Ya tienes a «{0}» y has escrito «{1}».",otro,nombre),
                (tr("No, es otra persona"),tr("Sí, es {0}",otro)),True)
        return otro if r==2 else nombre if r==1 else ""
    def decir_quien(self,nombre,persona="",grupos=None):
        """Poner nombre a una persona entera o solo a unas fotos."""
        nombre=self.nombre_bueno(nombre,persona if grupos is None else "")
        if not nombre:
            return
        if grupos is not None:
            r=self.owner.peticion("cara",accion="asignar",persona=persona,grupos=grupos,nombre=nombre)
            if r and r["caras"]:
                # Varias caras en una sola foto. Se señala cuál es.
                d=QueCara(self,nombre,r["caras"])
                if not d.exec_() or not d.cara:
                    return None
                r=self.owner.peticion("cara",accion="asignar",persona=persona,grupos=grupos,nombre=nombre,cara=d.cara)
            if r is None:
                return
            if persona and r["hechas"]>=self.total and persona!=r["persona"]:
                self.atras()
            self.owner.resultados()
            n,dudosas=r["hechas"],r["dudosas"]
            self.owner.burbuja(" ".join(x for x in (
                (tr("1 foto de {0}.",nombre) if n==1 else tr("{0} fotos de {1}.",formato(n),nombre)) if n else "",
                (tr("En 1 salen varias caras y no está claro cuál es.") if dudosas==1 else
                 tr("En {0} salen varias caras y no está claro cuál es.",formato(dudosas))) if dudosas else "",
                tr("No se ve bien ninguna cara.") if not n and not dudosas else "") if x))
            return r
        r=self.owner.peticion("cara",accion="nombrar",persona=persona,nombre=nombre)
        if r is None:
            return
        junta=r["persona"]!=persona
        if junta and self.persona()==persona:
            # Ya había alguien con ese nombre. Ahora es una sola persona.
            self.lugar=self.sitio(filtros=dict(persona=r["persona"]))
            self.filtros=dict(persona=r["persona"])
        self.owner.resultados()
        self.owner.burbuja(tr("Juntadas con las demás de {0}",nombre) if junta else tr("Guardado: {0}",nombre))
    def fichas_personas(self,**para):
        r=self.owner.peticion("rostros",para=para)
        return [dict(nombre=f["nombre"],detalle=cuantas(f["n"]),portada=f["p"],u=f["u"],caja=f["caja"]) for f in r["filas"]] if r else []
    def ofrecer_personas(self,menu,persona="",grupos=None):
        """Los nombres más probables a un clic, y el resto en una ventana con sus caras."""
        filas=self.fichas_personas(**({"persona":persona} if persona else {}),**({"grupos":grupos} if grupos else {}))
        for d in filas[:6]:
            menu.addAction(d["nombre"].replace("&","&&"),lambda n=d["nombre"]:self.decir_quien(n,persona,grupos))
        if filas:
            menu.addSeparator()
        def otra():
            d=QuienEs(self,filas,self.nombre_de(persona) if persona and grupos is None else "")
            if d.exec_() and d.nombre:
                self.decir_quien(d.nombre,persona,grupos)
        menu.addAction(tr("Otra persona…") if filas else tr("Poner nombre…"),otra)
    def menu_cara(self,d,punto):
        """Botón derecho sobre una cara en Personas."""
        menu=self.menu_propio()
        menu.addAction(tr("Ver sus fotos"),lambda:self.entrar(d))
        menu.addSeparator()
        if d.get("anonima"):
            menu.addAction(tr("¿Quién es?")).setEnabled(False)
            self.ofrecer_personas(menu,d["portada"])
        else:
            def cambiar():
                x=QuienEs(self,[],d["nombre"])
                if x.exec_() and x.nombre:
                    self.decir_quien(x.nombre,d["portada"])
            menu.addAction(tr("Cambiar nombre"),cambiar)
            juntar=self.menu_propio(menu)
            juntar.setTitle(tr("Es la misma persona que"))
            self.ofrecer_personas(juntar,d["portada"])
            menu.addMenu(juntar)
        menu.popup(punto)
    def separar(self,persona="",grupos=None):
        """Lo elegido no es de esta persona. Pasa a otra, también sin nombre."""
        persona=persona or self.persona()
        grupos=grupos or [self.filas[i]["gid"] for i in self.indices()]
        if not persona or not grupos or self.todos.isChecked():
            return False
        if self.owner.peticion("cara",accion="separar",persona=persona,grupos=grupos) is None:
            return False
        if persona==self.persona() and len(grupos)>=self.total:
            self.atras()
        self.owner.resultados()
        self.owner.burbuja(tr("Ya no están con esta persona"))
        return True
    def encabezar(self,titulo,detalle=""):
        self.owner.encabezar(titulo,detalle,bool(self.camino))
    def titulo_lista(self):
        if self.palabra() and self.vista_actual=="Biblioteca" and not (self.k or self.carpeta):
            return tr("Resultados de «{0}»",self.buscar.text())
        if self.solo_persona():
            return self.nombre_de(self.persona()) or tr("¿Quién es?")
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
            return self.nombres.get(self.k,"")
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

    def fichas_destino(self,elegidas):
        """Las mismas, como carpetas: las que propone la IA, las últimas usadas y el resto por tamaño."""
        hojas={h["k"]:h for h in (*(h for c in self.datos["carpetas"] for h in c["hojas"]),*self.datos["propias"])}
        propuestas={}
        for d in elegidas[:3]:
            for orden,k in enumerate(d.get("cerca",())):
                propuestas[k]=propuestas.get(k,0)+1/(1+orden)
        propuestas=sorted((k for k in propuestas if k!=self.k),key=lambda k:-propuestas[k])[:3]
        filas=[]
        for k,_ in self.destinos():
            h=hojas.get(k,{})
            madre=nombre_carpeta(TEMAS[k][0]) if k in TEMAS else ""
            nombre=self.nombres[k]
            lugar=(0,propuestas.index(k)) if k in propuestas else (1,self.recientes.index(k)) if k in self.recientes else (2,-h.get("n",0))
            detalle=(tr("Quizá es esta") if lugar[0]==0 else tr("Usada hace poco") if lugar[0]==1 else
                     madre if madre!=nombre else cuantas(h.get("n",0)))
            if k!=self.k:
                filas.append((lugar,nombre,dict(nombre=nombre,madre=madre,detalle=detalle,portada=h.get("portada",""),destino=k)))
        return [d for *_,d in sorted(filas,key=lambda x:x[:2])]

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
        w=max(100,self.lista.maximumViewportSize().width()-self.lista.style().pixelMetric(QStyle.PM_ScrollBarExtent,None,self.lista.verticalScrollBar())-10)
        lado=int(w/max(1,w//self.tam.value()))
        self.lista.setGridSize(QSize(lado,int(lado*.76)+(40 if self.vista_actual in CON_NOMBRE else 0)))
        QTimer.singleShot(60,self.al_bajar)
    def vaciar(self):
        self.revision+=1
        self.total=0
        self.lista.clear()
        self.pix={}
        self.listas={}
        self.filas=[]
        self.sin_vista=set()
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
        self.recientes=[]
        self.gente.vaciar()
        self.buscar.clear()
        self.pos=0
        self.counter.clear()
        self.mensaje.clear()
        self.interior.setCurrentIndex(0)
    def actualizar_resumen(self,r,datos):
        self.res=r
        self.datos=datos
        self.nombres={k:nombre_categoria(k,n) for k,n,u in r.get("categorias",[])}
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
            self.ir_a_resultado(lugar)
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
    def solo_persona(self):
        """La lista es la de una persona y nada más la recorta."""
        return bool(self.persona()) and {k for k,v in self.filtros.items() if v}=={"persona"} and self.vista_actual=="Biblioteca" and not self.palabra()
    def completar(self):
        """Los nombres ya puestos se ofrecen al escribir."""
        q=QCompleter(sorted({n for _,n,_ in self.res.get("personas",[]) if n}),self.quien)
        q.setCaseSensitivity(Qt.CaseInsensitive)
        q.setFilterMode(Qt.MatchContains)
        self.quien.setCompleter(q)
    def filtro(self):
        return dict(self.filtros,vista=self.vista_actual,k=self.k,estado_tema=self.estado,carpeta_tema=self.carpeta,
                    buscar=self.palabra(),pos=self.pos,limite=self.pag)
    def madre(self):
        """Carpeta abierta con sus temas, si tiene más de uno."""
        if self.vista_actual!="Biblioteca" or self.palabra() or self.filtros:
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
        botones=[ficha(tr("Todo"),c["n"],self.sitio(carpeta=c["c"]),not self.k)]
        botones+=[ficha(self.nombres.get(h["k"],""),h["n"],self.sitio(k=h["k"],estado="aceptadas"),h["k"]==self.k)
                  for h in sorted(c["hojas"],key=lambda h:-h["n"]) if h["n"] or h["k"]==self.k]
        w=QWidget()
        w.setLayout(fila(*botones,1,espacio=6))
        self.temas.setWidget(w)
        elegida=next(b for b in botones if b.isChecked())
        turno=self.revision
        QTimer.singleShot(0,lambda:turno==self.revision and self.temas.ensureWidgetVisible(elegida))
    def avisar(self):
        """La banda de arriba explica la lista y ofrece como mucho un paso."""
        texto,rotulo,accion="","",None
        if self.res.get("muestra"):
            texto=tr("Solo se ha analizado una muestra. Reanuda el análisis para ver el resto.")
        elif {k for k,v in self.filtros.items() if v}=={"pedidos"}:
            if "como" in self.filtros["pedidos"][-1]:
                texto=tr("Las más parecidas a la primera, de más a menos.") if self.total>1 else tr("Ninguna otra se le parece bastante.")
        elif self.solo_persona():
            nombre=self.nombre_de(self.persona())
            self.quien.setText("")
            self.completar()
            if nombre:
                texto,rotulo,accion=tr("Si alguna no es de {0}, elígela y pulsa «No es esta persona».",nombre),tr("Cambiar nombre"),self.renombrar
            else:
                texto,rotulo,accion=tr("¿Quién es? Si ya le pusiste nombre a otra cara suya, escribe el mismo y se juntan."),tr("Guardar"),self.nombrar
        elif self.filtros:
            texto,rotulo,accion=tr("Solo ves una parte de tus fotos."),tr("Quitar filtros"),self.quitar_filtros
        elif self.vista_actual=="Repetidas" and self.total:
            texto=tr("Copias exactas, iguales byte a byte. Ocupan {0}. Al ordenar van a «Repetidas apartadas».",bytes_humanos(self.datos["repetidas_bytes"]))
        elif self.vista_actual=="Similares y ráfagas":
            texto=tr("Se parecen, pero no son copias exactas. Nunca se apartan solas.")
        self.mensaje.setText(texto)
        self.quien.setVisible(accion==self.nombrar)
        self.boton_banda.setText(rotulo)
        self.boton_banda.setVisible(bool(rotulo))
        self.accion_banda=accion or (lambda:None)
        self.banda.setVisible(bool(texto))
    def por_paginas(self):
        return self.owner.preferencias.get("paginas") is True
    def cargar(self):
        # Tras una corrección se vuelve a leer lo mismo que ya se había recorrido.
        quedan=self.pag if self.por_paginas() else max(self.pag,len(self.filas))
        self.vaciar()
        activos=sum(bool(v) for k,v in self.filtros.items() if k not in ("pedidos","persona","junto","alguien","solos","fuera","medidas","sin_calidad") or k=="persona" and not self.solo_persona())
        self.bfiltros.setText(" "+(tr("Filtros · {0}",activos) if activos else tr("Filtros")))
        self.ultimo_filtro=self.filtro()
        filas=[]
        while quedan>0:
            d=self.consultar(self.pos+len(filas),min(quedan,TOPE_CONSULTA))
            if not d:
                return
            self.total=d["total"]
            filas+=d["filas"]
            quedan-=len(d["filas"])
            if not d["filas"] or self.pos+len(filas)>=self.total:
                break
        if self.pos and not filas:
            self.pos=max(0,self.pos-self.pag)
            self.cargar()
            return
        self.encabezar(self.titulo_lista(),cuantas(self.total))
        self.avisar()
        self.separar_temas()
        self.aviso.clear()
        recortada=bool(self.palabra() or any(self.filtros.values()))
        sin=self.vista_actual=="Repetidas" and not recortada
        self.nada.setText(tr("No hay repetidas") if sin else tr("Aquí no hay nada"))
        self.pista.setText(tr("Ninguna de tus fotos está dos veces.") if sin else
                           tr("Prueba con otra palabra o quita los filtros.") if recortada else tr("Esta carpeta no tiene fotos ni vídeos."))
        self.vacio.setVisible(not filas)
        self.lista.setVisible(bool(filas))
        self.agregar(filas)
        self.ajustar_tam()
        varias=self.por_paginas() and self.total>self.pag
        for w in (self.anterior,self.siguiente,self.counter):
            w.setVisible(varias)
        self.anterior.setEnabled(self.pos>0)
        self.siguiente.setEnabled(self.pos+len(self.filas)<self.total)
        self.counter.setText(tr("{0}–{1} de {2}",formato(self.pos+1),formato(self.pos+len(self.filas)),formato(self.total)))
        self.seleccion()
        self.redimensionar()
    def consultar(self,pos,limite):
        return self.owner.peticion("consulta",filtro=dict(self.ultimo_filtro,pos=pos,limite=limite),revelar=not self.owner.ocultar)
    def agregar(self,filas):
        """Añadir al final, sin tocar lo que ya se ve ni lo elegido."""
        puestas={r["u"] for r in self.filas}
        for r in filas:
            if r["u"] in puestas:
                continue
            self.filas.append(r)
            item=QListWidgetItem()
            item.setData(Qt.UserRole,r)
            if "ruta" in r:
                item.setData(Qt.AccessibleTextRole,r["ruta"].rsplit("/",1)[-1])
            self.lista.addItem(item)
    def traer(self,ya=False):
        """Las siguientes de la lista, sin parar lo que se ve. Lo elegido sigue elegido."""
        if self.por_paginas() or not self.ultimo_filtro or not 0<len(self.filas)<self.total:
            return
        n,rev=len(self.filas),self.revision
        # Cuanto más se baja, más llega de una vez. La lista se recoloca menos veces.
        cuantas_mas=min(TOPE_CONSULTA,max(self.pag,n//6))
        if ya:
            d=self.consultar(n,cuantas_mas)
            if d and rev==self.revision and n==len(self.filas):
                self.llegan(d)
            return
        if self.trayendo:
            return
        self.trayendo=True
        def recibir(d):
            self.trayendo=False
            # Un fallo suelto no corta nada: al seguir bajando se vuelve a pedir.
            if rev!=self.revision or n!=len(self.filas):
                return
            if d.get("error") in REVOCAR_VISTA:
                self.vaciar()
                self.owner.fallo(d["error"])
            if "filas" not in d:
                return
            self.llegan(d)
            QTimer.singleShot(0,self.al_bajar)
        self.owner.bus.pedir("consulta",recibir,filtro=dict(self.ultimo_filtro,pos=n,limite=cuantas_mas),
                             revelar=not self.owner.ocultar)
    def crecer(self):
        """Hay más al final de la lista. Nada de lo que se ve cambia de sitio."""
        if self.por_paginas() or not self.filas:
            return self.cargar()
        n,rev=len(self.filas),self.revision
        def recibir(d):
            if "filas" not in d or rev!=self.revision or n!=len(self.filas):
                return
            self.total=d["total"]
            self.agregar(d["filas"])
            self.encabezar(self.titulo_lista(),cuantas(self.total))
            self.seleccion()
            QTimer.singleShot(0,self.al_bajar)
        self.owner.bus.pedir("consulta",recibir,filtro=dict(self.ultimo_filtro,pos=n,limite=self.pag),
                             revelar=not self.owner.ocultar)
    def llegan(self,d):
        if d["total"]!=self.total:
            # La lista ha cambiado por detrás. Se lee otra vez sin perder la selección ni el sitio.
            elegidas={self.filas[i]["u"] for i in self.indices()}
            todos,alto=self.todos.isChecked(),self.lista.verticalScrollBar().value()
            self.cargar()
            self.lista.blockSignals(True)
            for i,r in enumerate(self.filas):
                if r["u"] in elegidas:
                    self.lista.item(i).setSelected(True)
            self.lista.blockSignals(False)
            self.todos.setChecked(todos)
            self.seleccion()
            QTimer.singleShot(0,lambda:self.lista.verticalScrollBar().setValue(alto))
            return
        n=len(self.filas)
        self.agregar(d["filas"])
        if len(self.filas)==n:
            self.total=n
    def a_la_vista(self):
        """Primera y última posición que se ven. Las filas están en orden, así que basta con partir en dos."""
        alto=self.lista.viewport().height()
        def primera(cumple):
            a,b=0,len(self.filas)
            while a<b:
                m=(a+b)//2
                a,b=(a,m) if cumple(self.lista.visualItemRect(self.lista.item(m))) else (m+1,b)
            return a
        return primera(lambda r:r.bottom()>0),primera(lambda r:r.top()>=alto)-1
    def al_bajar(self,*_):
        if not self.filas or not self.lista.isVisible():
            return
        # Las siguientes llegan antes de tocar el final, para no esperar por ellas.
        fondo=self.lista.visualItemRect(self.lista.item(len(self.filas)-1)).top()
        if fondo<4*self.lista.viewport().height():
            self.traer()
        self.siguiente_mini()
    def siguiente_mini(self,*_):
        if self.cargando or not self.filas or not self.lista.isVisible():
            return
        a,b=self.a_la_vista()
        cabe=max(1,b-a+1)
        def falta(i):
            r=self.filas[i]
            return "ruta" in r and r["estado"] in ("OK","PENDIENTE") and r["u"] not in self.pix and r["u"] not in self.sin_vista
        # Primero lo que se ve y luego la pantalla siguiente.
        i=next((i for i in range(a,min(len(self.filas),b+1+cabe)) if falta(i)),None)
        if i is None:
            return
        r=self.filas[i]
        self.cargando=True
        rev=self.revision
        def aplicar(z):
            if rev!=self.revision:
                return
            self.cargando=False
            pix=imagen_rgb(z) if "_bin" in z else None
            if pix is not None and not pix.isNull():
                self.pix[r["u"]]=pix
                self.soltar_lejanas(i,cabe)
                self.lista.viewport().update(self.lista.visualItemRect(self.lista.item(i)))
            else:
                self.sin_vista.add(r["u"])
                if z.get("error") in REVOCAR_VISTA:
                    self.vaciar()
                    self.owner.fallo(z["error"])
                    return
            QTimer.singleShot(0,self.siguiente_mini)
        mostrar_tema={} if self.owner.ocultar or r["tipo"]!="video" or not self.k else dict(tema=self.k)
        self.owner.bus.pedir("vista",aplicar,u=r["u"],lado=440,revelar=not self.owner.ocultar,**mostrar_tema)
    def soltar_lejanas(self,i,cabe):
        """Las miniaturas viven solo en memoria. Al recorrer miles se sueltan las más lejanas."""
        tope=max(240,4*cabe)
        if len(self.pix)<=tope:
            return
        cerca=range(max(0,i-tope//3),min(len(self.filas),i+tope//3))
        quedan={self.filas[j]["u"] for j in cerca}
        self.pix={u:x for u,x in self.pix.items() if u in quedan}
        self.listas={u:x for u,x in self.listas.items() if u in quedan}
    def pagina(self,delta):
        self.pos=max(0,self.pos+delta*self.pag)
        self.cargar()
    def primera(self):
        self.pos=0
        self.vaciar()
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
    def eligiendo(self):
        # Elegir una a mano deja de ser «todas».
        if self.todos.isChecked() and self.lista.selectedItems():
            self.todos.setChecked(False)
        self.seleccion()
    def elegir_todas(self):
        # Con la rueda, «todas» son también las que aún no han llegado.
        if len(self.filas)<self.total and not self.por_paginas() and self.todos.isEnabled():
            self.todos.setChecked(True)
        else:
            self.lista.selectAll()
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
        if k:
            self.todos.setText(tr("Todo"))
        self.barra.setVisible(bool(k))
        self.herramientas.setVisible(not k)
        self.lista.viewport().update()
        self.ajena.setVisible(bool(self.persona()) and not todos and n<=1000)
        self.mas.setVisible(bool(self.acciones()) or self.con_caras())
        if hasattr(self.owner,"charla"):
            self.owner.charla.seleccion()
    def acciones(self):
        """Lo que además se puede hacer con lo elegido: (texto, función)."""
        indices=self.indices()
        if self.todos.isChecked() or not 0<len(indices)<3:
            return []
        if len(indices)==2:
            return [(tr("Comparar las dos"),self.comparacion)]
        d=self.filas[indices[0]]
        agrupada=self.vista_actual in ("Repetidas","Similares y ráfagas")
        r=[(tr("Ver en grande"),self.abrir)]
        if d.get("estado")=="OK" and not d.get("privado") and not agrupada:
            r.append((tr("Buscar más como esta"),self.mas_como))
        if agrupada:
            r.append((tr("Ver todas sus copias") if self.vista_actual=="Repetidas" else tr("Ver grupo"),self.mostrar_serie))
        return r
    def con_caras(self):
        """Lo elegido puede llevar el nombre de alguien."""
        return bool(self.res.get("caras")) and not self.todos.isChecked() and 0<len(self.indices())<=1000
    def menu_propio(self,padre=None):
        menu=QMenu(padre or self)
        menu.setWindowFlags(menu.windowFlags()|Qt.FramelessWindowHint|Qt.NoDropShadowWindowHint)
        menu.setAttribute(Qt.WA_TranslucentBackground)
        if padre is None:
            menu.aboutToHide.connect(menu.deleteLater)
        return menu
    def desplegar(self,punto=None):
        """Las mismas acciones desde el botón y con el botón derecho."""
        menu=self.menu_propio()
        if punto is not None and not self.todos.isChecked():
            menu.addAction(tr("Cambiar de carpeta"),self.mover_a)
            menu.addSeparator()
        for texto,hacer in self.acciones():
            menu.addAction(texto,hacer)
        if self.con_caras():
            quien=self.menu_propio(menu)
            quien.setTitle(tr("Es otra persona") if self.persona() else tr("¿Quién es?"))
            menu.addMenu(quien)
            self.ofrecer_personas(quien,self.persona(),[self.filas[i]["gid"] for i in self.indices()])
        if punto is None:
            menu.adjustSize()
            punto=self.mas.mapToGlobal(QPoint(self.mas.width()-menu.sizeHint().width(),self.mas.height()+6))
        menu.popup(punto)
    def con_boton_derecho(self,punto):
        q=self.lista.itemAt(punto)
        if q is None:
            return
        if not q.isSelected():
            self.lista.clearSelection()
            q.setSelected(True)
        self.desplegar(self.lista.viewport().mapToGlobal(punto))
    def accion(self,accion,valor=0,k=0,grupos=None):
        todos=self.todos.isChecked() and grupos is None
        if todos and (not self.total or self.filtro()!=self.ultimo_filtro):
            self.todos.setChecked(False)
            return False
        grupos=grupos if grupos is not None else [self.filas[i]["gid"] for i in self.indices()]
        if todos and not confirmar(self,tr("¿Aplicar a todo?"),tr("Cambiará la clasificación de {0} elementos, también los que no se ven ahora. Los originales no se tocan y puedes deshacerlo.",formato(self.total)),tr("Aplicar a todo")):
            return False
        return self.aplicar(accion,valor,k,grupos,todos)
    def aplicar(self,accion,valor,k,grupos,todos):
        d=self.owner.peticion("accion",accion=accion,k=k,valor=valor,grupos=grupos,todos=todos,filtro=self.ultimo_filtro,
                                independiente=False)
        if d is not None:
            hecho=tr("1 cambio guardado") if d["cambios"]==1 else tr("{0} cambios guardados",formato(d["cambios"]))
            if accion=="mover" and k in self.nombres:
                hecho=(tr("1 foto en «{0}»",self.nombres[k]) if d["cambios"]==1 else
                       tr("{0} fotos en «{1}»",formato(d["cambios"]),self.nombres[k]))
            self.decir(hecho,bool(d["cambios"]))
            return True
        return False
    def decir(self,texto,deshacer=False):
        self.ultimo_aviso=texto
        self.owner.burbuja(texto,*([(tr("Deshacer"),self.volver_atras)] if deshacer else []))
    def corregir(self,accion,valor,k=None):
        if self.accion(accion,valor,self.k if k is None else k):
            self.owner.resultados()
    def mover_a(self):
        todos=self.todos.isChecked()
        elegidas=[] if todos else [self.filas[i] for i in self.indices()]
        for d in elegidas[:3]:
            # Los otros temas que veía posibles la IA salen los primeros.
            if "cerca" not in d:
                d["cerca"]=(self.owner.peticion("detalle",u=d["u"],revelar=True) or {}).get("cerca",[])
        d=MoverA(self,elegidas,self.total if todos else 0)
        if d.exec_() and d.k:
            self.corregir("mover",1,d.k)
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
