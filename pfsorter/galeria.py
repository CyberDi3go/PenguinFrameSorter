"""Mosaicos paginados, selección por lote y filtros combinables."""
from estilo import *
from conceptos import RAZONES
from revision import simple

VISTAS=["Biblioteca","Repetidas","Similares y ráfagas","Por revisar","Sin clasificar",
        "No se pudo analizar","Revisión privada","Apartadas","Conservadas","Todas las rutas"]

class Tarjeta(QStyledItemDelegate):
    def __init__(self,contenedor):
        super().__init__(contenedor.lista)
        self.g=contenedor
    def sizeHint(self,op,ix):
        return self.g.lista.gridSize()
    def paint(self,p,op,ix):
        d=ix.data(Qt.UserRole)
        if not d:
            return
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r=QRectF(op.rect).adjusted(5,5,-5,-5)
        sel=op.state & QStyle.State_Selected
        p.setBrush(QColor(tinta("#1a3b33" if sel else "#19232a")))
        p.setPen(QPen(QColor(tinta(VERDE if sel else "#2b3841")),2 if sel else 1))
        p.drawRoundedRect(r,11,11)
        foto=r.adjusted(5,5,-5,-56)
        forma=QPainterPath()
        forma.addRoundedRect(foto,8,8)
        p.save()
        p.setClipPath(forma)
        p.fillRect(foto,QColor(tinta("#222e36" if not d["privado"] else "#1c2a31")))
        pix=self.g.pix.get(d["u"])
        if pix and not d["privado"]:
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            w,h=pix.width(),pix.height()
            escala=max(foto.width()/w,foto.height()/h)
            origen=QRectF((w-foto.width()/escala)/2,(h-foto.height()/escala)/2,foto.width()/escala,foto.height()/escala)
            p.drawPixmap(foto,pix,origen)
        elif d["privado"]:
            c=foto.center()
            p.setPen(QPen(QColor(tinta("#90a9ac")),2))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(QRectF(c.x()-10,c.y()-3,20,16),4,4)
            p.drawArc(QRectF(c.x()-6,c.y()-15,12,20),0,180*16)
            p.drawLine(QPointF(c.x(),c.y()+4),QPointF(c.x(),c.y()+7))
        else:
            p.setPen(QColor(tinta("#81939b")))
            p.setFont(tipografia(21))
            p.drawText(foto,Qt.AlignCenter,"◇")
        p.restore()
        def placa(x,y,texto,fondo="#cf12211f",color="#effcf6"):
            p.setFont(tipografia(11,True))
            w=p.fontMetrics().horizontalAdvance(texto)+15
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(fondo))
            p.drawRoundedRect(QRectF(x,y,w,21),6,6)
            p.setPen(QColor(color))
            p.drawText(QRectF(x,y,w,21),Qt.AlignCenter,texto)
        if not d["privado"]:
            if self.g.vista_actual=="Similares y ráfagas" and d.get("similar"):
                placa(foto.x()+7,foto.y()+7,"≈ "+d["similar"][:5].upper())
            elif self.g.vista_actual=="Repetidas":
                placa(foto.x()+7,foto.y()+7,"= "+d["gid"][:5].upper())
            elif d["n"]>1:
                placa(foto.x()+7,foto.y()+7,f"× {d['n']}")
            elif d["tipo"]=="video":
                placa(foto.x()+7,foto.y()+7,"▶")
            if d["marca"]:
                placa(foto.x()+7,foto.bottom()-29,tr("Apartada") if d["marca"]<0 else tr("Conservar"))
        if sel:
            placa(foto.right()-31,foto.top()+7,"✓",VERDE,"#12231e")
        p.setFont(tipografia(12,True))
        p.setPen(QColor(tinta("#deebef")))
        w=int(r.width()-22)
        nombre=tr("Contenido privado") if d["privado"] else d["ruta"].rsplit("/",1)[-1]
        p.drawText(QPointF(r.left()+11,r.bottom()-33),p.fontMetrics().elidedText(nombre,Qt.ElideMiddle,w))
        p.setFont(tipografia(11))
        if d["privado"]:
            detalle=tr("Abrir a petición")
            p.setPen(QColor(tinta("#97b2bc")))
        else:
            tags=d["etiquetas"]
            if tags:
                k,valor,motivo,ok=next((x for x in tags if x[0]==self.g.tema_actual),tags[0])
                detalle=("" if ok else tr("¿"))+self.g.nombres.get(k,tr("Etiqueta"))+("" if ok else "?")
                if len(tags)>1:
                    detalle+="  +"+str(len(tags)-1)
                p.setPen(QColor(tinta(VERDE if ok else "#ecc08b")))
            else:
                detalle=d["fecha"] or tr("Fecha desconocida")
                p.setPen(QColor(tinta("#9aadb8")))
        p.drawText(QPointF(r.left()+11,r.bottom()-14),p.fontMetrics().elidedText(detalle,Qt.ElideRight,w))
        p.restore()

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
            etiqueta(tr("Se cuentan las rutas públicas de toda la selección. Los demás filtros se aplican al volver a la galería."),"texto",True),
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
        self.cuenta.setText(f"{self.pos+1}–{self.pos+len(self.filas)}" if self.filas else tr("Sin datos públicos"))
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
            ("reserva",tr("Evaluación"),[(tr("Con ejemplos reservados"),1)]),
            ("confianza",tr("Evidencia del tema") if g.categorias.currentData() else tr("Evidencia"),
             ["Alta","Media","Baja"]+([] if g.categorias.currentData() else ["Candidata"])),
            ("calidad",tr("Calidad"),["Oscuras","Borrosa","Resolución baja"]),
            ("persona",tr("Persona"),[(n+"  ·  "+str(c),p) for p,n,c in g.res.get("personas",[])]),
            ("fecha",tr("Fecha"),tr("AAAA, AAAA-MM o AAAA-MM-DD")),
            ("carpeta",tr("Carpeta"),tr("Ruta relativa exacta")),
            ("dispositivo",tr("Dispositivo"),tr("Modelo exacto de la cámara"))]:
            if isinstance(lista,list):
                w=opciones([(tr("Cualquiera"),"")]+lista)
                w.setCurrentIndex(max(0,w.findData(g.filtros.get(k,""))))
            else:
                w=campo(lista)
                w.setText(g.filtros.get(k,""))
                if k=="carpeta":
                    w.textChanged.connect(self.olvidar)
            self.campos[k]=w
            layout.addRow(n,w if isinstance(lista,list) else fila((w,1),boton(tr("Ver lista"),lambda clave=k:self.elegir(clave),"liga")))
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
        self.filas=[]
        self.ultimo_filtro={}
        self.vista_actual="Biblioteca"
        self.pix={}
        self.pos=0
        self.total=0
        self.pag=60
        self.revision=0
        self.cargando=False
        self.titulo=etiqueta(tr("Biblioteca"),"h1")
        self.sub=etiqueta("","menor")
        self.buscar=campo(tr("Buscar por etiquetas, personas o contenido…"))
        self.buscar.returnPressed.connect(self.primera)
        self.categorias=opciones([tr("Categorías")])
        self.categorias.setMinimumWidth(190)
        self.categorias.setMaximumWidth(260)
        self.categorias.activated.connect(self.primera)
        self.estado_tema=opciones([])
        self.estado_tema.setMinimumWidth(207)
        self.estado_tema.setToolTip(tr("Totales del tema antes de aplicar la vista y los demás filtros. Las aceptadas incluyen tus confirmaciones."))
        self.estado_tema.hide()
        self.estado_tema.activated.connect(self.primera)
        self.tema_actual=0
        self.bfiltros=boton(tr("Filtros"),self.filtrar)
        self.privada=boton(tr("Revisar página"),self.revisar_privadas,"alerta")
        self.privada.hide()
        self.serie=boton(tr("Ver grupo"),self.mostrar_serie)
        self.serie.setToolTip(tr("Selecciona una entrada para ver el grupo entero y revisarlo por lote."))
        self.serie.hide()
        self.tam=deslizador(126,320,192)
        self.tam.setFixedWidth(108)
        self.tam.valueChanged.connect(self.redimensionar)
        self.lista=QListWidget()
        self.lista.setViewMode(QListWidget.IconMode)
        self.lista.setResizeMode(QListWidget.Adjust)
        self.lista.setMovement(QListWidget.Static)
        self.lista.setSelectionRectVisible(True)
        self.lista.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.lista.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.lista.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lista.setUniformItemSizes(True)
        self.lista.setItemDelegate(Tarjeta(self))
        self.lista.itemDoubleClicked.connect(lambda x:self.abrir(self.lista.row(x)))
        self.lista.itemSelectionChanged.connect(self.seleccion)
        self.lista.verticalScrollBar().valueChanged.connect(self.siguiente_mini)
        self.lista.setObjectName("miniaturas")
        self.vacio=etiqueta(tr("Nada que mostrar con estos filtros."),"texto")
        self.vacio.setAlignment(Qt.AlignCenter)
        self.vacio.hide()
        self.todos=QCheckBox(tr("Todo el filtro"))
        self.todos.toggled.connect(self.seleccion)
        self.ver=boton(tr("Ver"),self.abrir)
        self.comparar=boton(tr("Comparar"),self.comparacion)
        self.etiquetar=boton(tr("Etiquetar"),self.etiquetas)
        self.marcar=boton(tr("Decidir"),self.marcas)
        self.deshacer=boton("↶",self.deshacer)
        self.deshacer.setToolTip(tr("Deshacer el último lote · Ctrl+Z"))
        self.anterior=boton("‹",lambda:self.pagina(-1))
        self.siguiente=boton("›",lambda:self.pagina(1))
        self.counter=etiqueta("","menor")
        self.seleccionadas=etiqueta("","menor")
        self.mensaje=etiqueta("","ambar",True)
        self.mensaje.hide()
        self.aviso=etiqueta("","menor")
        self.setLayout(columna(fila(self.titulo,1,self.privada,self.serie,etiqueta(tr("Mosaico"),"menor"),self.tam),
            fila((self.sub,1),self.estado_tema),
            fila((self.buscar,1),boton(tr("Buscar"),self.primera),self.categorias,self.bfiltros,boton("×",self.limpiar)),
            self.mensaje,(self.lista,1),(self.vacio,1),
            fila(self.todos,self.seleccionadas,1,self.ver,self.comparar,self.etiquetar,self.marcar,self.deshacer),
            linea(),fila(self.aviso,1,self.anterior,self.counter,self.siguiente),espacio=9))
        QShortcut(QKeySequence("Ctrl+Z"),self,activated=self.deshacer.click)
        QShortcut(QKeySequence("Space"),self.lista,activated=self.abrir)
        self.buscar.textChanged.connect(self.consulta_editada)
        self.seleccion()

    def resizeEvent(self,ev):
        super().resizeEvent(ev)
        self.redimensionar()
    def redimensionar(self):
        w=max(100,self.lista.viewport().width()-14)
        n=max(1,w//self.tam.value())
        lado=int(w/n)
        self.lista.setGridSize(QSize(lado,int(lado*.68)+68))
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
        self.res={}
        self.nombres={}
        self.filtros={}
        self.ultimo_filtro={}
        self.categorias.clear()
        self.actualizar_estado_tema()
        self.buscar.clear()
        self.pos=self.total=0
        self.privada.hide()
        self.serie.hide()
        self.sub.clear()
        self.counter.clear()
        self.mensaje.clear()
        self.seleccion()
    def actualizar_resumen(self,r):
        self.res=r
        self.nombres={k:nombre_categoria(k,n) for k,n,u in r.get("categorias",[])}
        k=self.categorias.currentData()
        self.categorias.clear()
        self.categorias.addItem(tr("Todas las etiquetas"),0)
        for i,n in self.nombres.items():
            cant=r["por_categoria"].get(str(i),0)
            self.categorias.addItem(n+" · "+formato(cant),i)
        self.categorias.setCurrentIndex(max(0,self.categorias.findData(k)))
        self.sub.setText("   ·   ".join(formato(r[k])+" "+tr(s) for k,s in
             (("rutas","rutas"),("principales","contenidos"),("adicionales","adicionales"),("privadas","protegidos"))))
        if r.get("muestra"):
            self.sub.setText(tr("Muestra de ")+formato(r["procesados"])+tr(" entre ")+formato(r["principales"])+
                tr(" contenidos   ·   ")+formato(r["privadas_muestra"])+tr(" protegidos en la muestra"))
    def actualizar_estado_tema(self):
        k=self.categorias.currentData() or 0
        estado=self.estado_tema.currentData() if self.tema_actual==k else ""
        self.tema_actual=k
        self.estado_tema.clear()
        self.estado_tema.setVisible(bool(k))
        if not k:
            return
        if self.filtros.get("confianza")=="Candidata":
            del self.filtros["confianza"]
            estado="candidatas"
        total=self.res["por_categoria"].get(str(k),0)
        dudas=self.res["candidatas"].get(str(k),0)
        self.estado_tema.addItem(tr("Todo el tema · {0}",formato(total)),"")
        self.estado_tema.addItem(tr("Aceptadas · {0}",formato(total-dudas)),"aceptadas")
        self.estado_tema.addItem(tr("Por confirmar · {0}",formato(dudas)),"candidatas")
        self.estado_tema.setCurrentIndex(max(0,self.estado_tema.findData(estado)))
    def consulta_editada(self):
        self.todos.setChecked(False)
        self.seleccion()
        if self.total:
            self.aviso.setText(tr("Pulsa Buscar o Intro para aplicar la consulta.") if
                               self.buscar.text()!=self.ultimo_filtro.get("buscar","") else
                               tr("Doble clic para revisar  ·  Ctrl o Mayús para seleccionar"))
    def filtro(self):
        return dict(self.filtros,vista=self.vista_actual,k=self.categorias.currentData() or 0,
            estado_tema=self.estado_tema.currentData() or "",buscar=self.buscar.text(),pos=self.pos,limite=self.pag)
    def cargar(self,vista=None):
        if vista:
            self.pos=0
            self.vista_actual=vista
            self.titulo.setText(tr(vista))
            self.filtros={}
            self.buscar.clear()
            self.categorias.setCurrentIndex(0)
        self.vaciar()
        self.actualizar_estado_tema()
        self.bfiltros.setText(tr("Filtros •") if any(self.filtros.values()) else tr("Filtros"))
        self.aviso.setText(tr("Doble clic para revisar  ·  Ctrl o Mayús para seleccionar"))
        alcance=any(self.filtros.get(k) for k in ("unica","grupo","conjunto","similares"))
        agrupando=self.vista_actual in ("Similares y ráfagas","Repetidas")
        self.serie.setVisible(agrupando)
        self.serie.setText(tr("Ver todos") if self.filtros.get("similares") else tr("Ver grupo"))
        self.mensaje.setVisible(alcance or agrupando or self.vista_actual=="Revisión privada" or self.res.get("muestra",False))
        if self.res.get("muestra",False):
            if self.vista_actual=="Todas las rutas":
                self.mensaje.setText(tr("Inventario completo. Los elementos fuera de la muestra siguen ocultos hasta terminar el análisis."))
            else:
                self.mensaje.setText(tr("Solo se muestra la selección de prueba. Consulta el tiempo en Informes y reanuda para completar el análisis."))
        elif alcance:
            self.mensaje.setText(tr("Viendo las rutas del grupo o conjunto elegido. Pulsa × para volver a todos los resultados."))
        elif self.vista_actual=="Repetidas":
            self.mensaje.setText(tr("Solo copias adicionales idénticas. Selecciona una y pulsa «Ver grupo» para incluir la principal."))
        elif self.vista_actual=="Similares y ráfagas":
            self.mensaje.setText(tr("Las fotos con el mismo código son parecidas. Elige una para revisar el grupo o dos para comparar."))
        else:
            self.mensaje.setText(tr("Las previsualizaciones privadas solo se abren cuando lo pides."))
        self.ultimo_filtro=self.filtro()
        d=self.owner.peticion("consulta",filtro=self.ultimo_filtro)
        if not d:
            return
        self.total=d["total"]
        self.filas=d["filas"]
        self.privada.setVisible(self.vista_actual=="Revisión privada" and bool(self.filas))
        if self.pos and not self.filas:
            self.primera()
            return
        self.vacio.setVisible(not self.filas)
        self.lista.setVisible(bool(self.filas))
        for r in self.filas:
            item=QListWidgetItem()
            item.setData(Qt.UserRole,r)
            self.lista.addItem(item)
        self.pendientes=[i for i,r in enumerate(self.filas) if not r["privado"]]
        self.anterior.setEnabled(self.pos>0)
        self.siguiente.setEnabled(self.pos+len(self.filas)<self.total)
        self.counter.setText(tr("{0}–{1} de {2}",formato(self.pos + 1 if self.filas else 0), formato(self.pos + len(self.filas)), formato(self.total)))
        self.seleccion()
        self.redimensionar()
    def siguiente_mini(self,*_):
        if self.cargando or not self.isVisible() or not getattr(self,"pendientes",[]):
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
                self.pix[r["u"]]=imagen_rgb(z)
                self.lista.viewport().update(self.lista.visualItemRect(self.lista.item(i)))
            elif z.get("error") in REVOCAR_VISTA:
                self.vaciar()
                self.owner.fallo(z["error"])
                return
            QTimer.singleShot(5,self.siguiente_mini)
        self.owner.bus.pedir("vista",aplicar,u=r["u"],lado=440)
    def pagina(self,delta):
        self.pos=max(0,self.pos+delta*self.pag)
        self.owner.bus.pedir("posicion",lambda _:None,pos=self.pos)
        self.cargar()
    def limpiar(self):
        self.buscar.clear()
        self.categorias.setCurrentIndex(0)
        self.filtros={}
        self.primera()
    def primera(self):
        self.pos=0
        self.cargar()
    def filtrar(self):
        if Filtros(self).exec_():
            self.primera()
    def indices(self):
        return sorted(self.lista.row(i) for i in self.lista.selectedItems())
    def seleccion(self):
        n=len(self.indices())
        todos=self.todos.isChecked()
        self.todos.setEnabled(bool(self.total) and self.buscar.text()==self.ultimo_filtro.get("buscar",""))
        self.seleccionadas.setText(formato(self.total if todos else n)+tr(" seleccionadas"))
        self.comparar.setEnabled(not todos and n==2)
        self.ver.setEnabled(bool(self.filas) and not todos)
        self.serie.setEnabled(bool(self.filtros.get("similares")) or (not todos and n==1))
        self.etiquetar.setEnabled(bool(todos or n))
        self.marcar.setEnabled(bool(todos or n))
    def mostrar_serie(self):
        if self.filtros.get("similares"):
            self.limpiar()
            return
        indices=self.indices()
        if len(indices)!=1 or self.todos.isChecked():
            return
        r=self.filas[indices[0]]
        if self.vista_actual=="Repetidas":
            self.owner.ir("Todas las rutas")
            self.filtros={"grupo":r["gid"]}
        elif self.vista_actual=="Similares y ráfagas" and r.get("similar"):
            self.filtros={"similares":r["similar"]}
            self.buscar.clear()
            self.categorias.setCurrentIndex(0)
        else:
            return
        self.primera()
    def accion(self,accion,valor=0,k=0,grupos=None):
        todos=self.todos.isChecked() and grupos is None
        if todos and (not self.total or self.filtro()!=self.ultimo_filtro):
            self.todos.setChecked(False)
            self.aviso.setText(tr("Pulsa Buscar o Intro para aplicar la consulta."))
            return False
        grupos=grupos if grupos is not None else [self.filas[i]["gid"] for i in self.indices()]
        if todos and not confirmar(self,tr("Aplicar al filtro completo"),tr("Se modificará la decisión de catálogo de {0} resultados, también los de otras páginas. Los originales se conservan.",formato(self.total)),tr("Aplicar al lote")):
            return False
        d=self.owner.peticion("accion",accion=accion,k=k,valor=valor,grupos=grupos,todos=todos,filtro=self.ultimo_filtro,
                                independiente=accion=="evaluar")
        if d is not None:
            self.aviso.setText(tr("{0} decisiones guardadas",d['cambios']))
            return True
        return False
    def etiquetas(self):
        d=QDialog(self)
        d.setWindowTitle(tr("Corrección por lote"))
        lista=opciones([(v,k) for k,v in self.nombres.items()])
        lista.setCurrentIndex(max(0,lista.findData(self.categorias.currentData())))
        lista.setMinimumWidth(300)
        destino=opciones([tr("Corregir las sugerencias"),tr("Reservar para evaluar la IA")])
        textos=[tr("La corrección se aplicará ahora. Puedes usar varias fotos públicas distintas de tu mascota como referencias al volver a analizar."),
                tr("Marca si la etiqueta es correcta en toda la selección. Reserva escenas que no hayas usado para ajustar el sistema. Incluye juntas sus ráfagas y variantes. Estas respuestas solo sirven para el informe de calidad.")]
        # Reserve the taller wrapped description before showing either choice.
        # Switching from correction to evaluation must not hide the last lines.
        ayuda=etiqueta("","menor",True)
        ayuda.setFixedWidth(424)
        ayuda.setAlignment(Qt.AlignLeft|Qt.AlignTop)
        ayuda.ensurePolished()
        alto=0
        for texto in textos:
            ayuda.setText(texto)
            alto=max(alto,ayuda.heightForWidth(ayuda.width()))
        ayuda.setMinimumHeight(alto+6)
        ayuda.setText(textos[0])
        principal=QCheckBox(tr("Usar como tema principal al copiar"))
        principal.setVisible(not self.owner.memoria)
        principal.setToolTip(tr("Al confirmar la etiqueta, se usará para elegir la carpeta. Se mantienen los otros temas y la protección de privacidad."))
        def cambiar(i):
            ayuda.setText(textos[i])
            principal.setEnabled(i==0)
            if i:
                principal.setChecked(False)
        destino.currentIndexChanged.connect(cambiar)
        d.setLayout(caja([etiqueta(tr("Etiquetas por lote"),"h2"),lista,destino,ayuda,principal,
            fila(boton(tr("Cancelar"),d.reject),1,boton(tr("No corresponde"),lambda:d.done(2)),boton(tr("Sí corresponde"),d.accept,"primario"))],margen=20,espacio=16))
        v=d.exec_()
        accion="evaluar" if destino.currentIndex() else ("tema" if principal.isChecked() and v==1 else "etiqueta")
        if v and self.accion(accion,1 if v==1 else -1,lista.currentData()):
            self.owner.resultados()
    def marcas(self):
        d=QDialog(self)
        d.setWindowTitle(tr("Marcas del catálogo"))
        d.setLayout(caja([etiqueta(tr("Decidir en grupo"),"h2"),
             etiqueta(tr("Apartar es reversible y no excluye de la exportación."),"menor"),
             fila(boton(tr("Apartar"),lambda:d.done(1)),boton(tr("Después"),lambda:d.done(2)),boton(tr("Conservar"),lambda:d.done(3),"primario"))],margen=22))
        v=d.exec_()
        if v and self.accion("marca",v-2):
            self.cargar()
    def deshacer(self):
        resultado=self.owner.peticion("accion",accion="deshacer")
        if resultado and resultado["cambios"]:
            self.owner.resultados()
        elif resultado:
            self.aviso.setText(tr("No hay cambios que deshacer."))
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
            self.owner.ir("Todas las rutas")
            self.filtros=x.destino
            self.primera()
            return
        self.owner.resultados()
        if x.indice<len(self.filas):
            self.lista.setCurrentRow(x.indice)
    def revisar_privadas(self):
        if self.vista_actual!="Revisión privada" or not self.filas:
            return
        from visor import HojaPrivada
        if not confirmar(self,tr("Mostrar esta página protegida"),
              tr("Se verán temporalmente {0} imágenes o fotogramas privados. Si has elegido un tema, se usará la primera muestra del vídeo que lo sugiera, cuando exista. Pueden aparecer datos sensibles. Comprueba que nadie más ve la pantalla.",len(self.filas)),tr("Abrir página")):
            return
        hoja=HojaPrivada(self)
        if hoja.exec_() and self.filas:
            self.todos.setChecked(False)
            self.lista.clearSelection()
            for i in hoja.elegidos:
                self.lista.item(i).setSelected(True)

    def comparacion(self):
        from visor import Comparar
        if len(self.indices())==2:
            Comparar(self,self.indices()).exec_()
