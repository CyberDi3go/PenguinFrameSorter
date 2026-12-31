"""Navegación local sin QFileDialog, portales, historial ni previsualizaciones."""
from estilo import *
from base import recinto
from conceptos import PERFILES,MAX_PROCESOS,indice_mb,tope_procesos
from explorar import entrada_tema,tema_valido
from base import ruta_visible

class Selector(QDialog):
    def __init__(self,principal,titulo,ruta,limite=""):
        super().__init__(principal)
        self.owner=principal
        self.limite=limite
        self.setWindowTitle("Penguin Frame Sorter  ·  "+titulo)
        self.resize(690,545)
        self.camino=campo(tr("Escribe una ruta local absoluta"))
        self.camino.setText(ruta)
        self.camino.returnPressed.connect(self.abrir)
        self.lista=QListWidget()
        self.lista.itemDoubleClicked.connect(self.entrar)
        self.aviso=etiqueta(tr("No hay vistas previas ni historial de navegación."),"menor",True)
        self.actual=""
        self.elegir=boton(tr("Elegir esta carpeta"),self.usar,"primario")
        self.elegir.setEnabled(False)
        self.mas=boton(tr("Más carpetas"),lambda:self.abrir(True),"liga")
        self.mas.hide()
        self.arriba=boton("↑",self.subir)
        abrir=boton(tr("Abrir"),self.abrir)
        self.setLayout(caja([etiqueta(titulo,"h2"),fila(self.arriba,self.camino,abrir),
             self.lista,fila(self.mas,(self.aviso,1)),fila(boton(tr("Cancelar"),self.reject),1,self.elegir)],margen=22))
        # Opening the picker must not list HOME or any previously chosen path.
        self.camino.textChanged.connect(self.pendiente)
        self.pendiente()

    def pendiente(self):
        self.actual=""
        self.desde=""
        self.lista.clear()
        self.mas.hide()
        self.elegir.setEnabled(False)
        self.arriba.setEnabled(False)
        self.aviso.setText(tr("Comprueba la ruta y pulsa Abrir para ver las subcarpetas de ese nivel."))

    def abrir(self,mas=False):
        escrito=self.camino.text()
        if not ruta_valida(escrito,True):
            self.pendiente()
            self.aviso.setText(ayuda_ruta())
            return
        p=escrito.rstrip("/") or "/"
        if self.limite:
            if p!=self.limite and not p.startswith(self.limite+"/"):
                self.pendiente()
                self.aviso.setText(tr("Elige una carpeta dentro de {0}.",ruta_visible(self.limite)))
                return
        if mas and (not self.desde or self.actual!=p):
            return
        try:
            d=self.owner.bus.ahora("carpetas",ruta=p,desde=self.desde if mas else "")
        except Fallo as e:
            self.pendiente()
            self.aviso.setText(tr(ERRORES[e.codigo]))
            return
        self.actual=p
        self.arriba.setEnabled(p not in (self.limite,"/"))
        if not mas:
            self.lista.clear()
        for k in d["rutas"]:
            item=QListWidgetItem("▸    "+ruta_visible(k))
            item.setData(Qt.UserRole,k)
            self.lista.addItem(item)
        self.desde=d["rutas"][-1] if d["rutas"] else ""
        self.mas.setVisible(d["mas"])
        self.elegir.setEnabled(bool(p!="/"))
        self.aviso.setText(tr("Doble clic para entrar en una carpeta.") if self.lista.count() else tr("Sin subcarpetas visibles."))
    def subir(self):
        if not self.arriba.isEnabled() or not self.actual:
            return
        self.camino.setText(self.camino.text().rstrip("/").rpartition("/")[0] or "/")
        self.abrir()
    def entrar(self,item):
        if not self.actual:
            return
        ruta=self.actual.rstrip("/")+"/"+item.data(Qt.UserRole)
        if not ruta_valida(ruta):
            self.aviso.setText(ayuda_ruta())
            return
        self.camino.setText(ruta)
        self.abrir()
    def usar(self):
        if self.actual and self.actual==self.camino.text().rstrip("/") and self.elegir.isEnabled():
            self.accept()

class Portada(QWidget):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.origen=campo(tr("Carpeta con fotos y vídeos"))
        self.trabajo=campo(tr("Fuera del origen y del destino"))
        self.clave=campo(tr("Contraseña del catálogo · mínimo 8 caracteres"),True)
        self.asegurar=QCheckBox(tr("Cifrar los datos privados con contraseña"))
        self.clave.setVisible(False)
        self.asegurar.toggled.connect(self.clave.setVisible)
        self.estado=etiqueta(tr("Comprobando motores locales…"),"menor",True)
        self.seg=etiqueta(tr("Verificando entorno"),"verde",True)
        self.modelo=etiqueta(tr("Comprobando integridad…"),"texto",True)
        self.analisis=etiqueta(tr("Comprobando disponibilidad…"),"texto",True)
        self.grafica=etiqueta(tr("Motor de CPU"),"texto",True)
        self.avanzar=boton(tr("Revisar carpetas   →"),self.continuar,"primario","preparar")
        self.avanzar.setEnabled(False)
        self.falta=etiqueta("","ambar",True)
        self.falta.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
        self.solo=QCheckBox(tr("Conservo otra copia fuera de la aplicación") if recinto.FLATPAK
                            else tr("He elegido material desechable de prueba"))
        self.solo.toggled.connect(self.validar)
        self.ram=QCheckBox(tr("Solo en memoria"))
        self.ram.setEnabled(False)
        self.ram.toggled.connect(self.cambiar_catalogo)
        self.elegir_origen=boton(tr("Elegir…"),lambda:owner.elegir(self.origen,tr("Elegir carpeta de origen")),nombre="origen")
        self.elegir_cat=boton(tr("Elegir…"),lambda:owner.elegir(self.trabajo,tr("Elegir carpeta para el catálogo")),nombre="catalogo")
        self.aviso_cat=etiqueta("","menor",True)
        self.aviso_clave=etiqueta("","menor",True)
        self.aviso_cat.setMinimumHeight(32)
        self.aviso_clave.setMinimumHeight(32)
        for entrada in (self.origen,self.trabajo,self.clave):
            entrada.textChanged.connect(self.validar)
        self.asegurar.toggled.connect(self.validar)
        self.cambiar_catalogo(False)
        rutas=panel(etiqueta(tr("Ubicaciones"),"h2"),
            etiqueta(tr("Carpeta de origen"),"h3"),
            fila((self.origen,1),self.elegir_origen),
            etiqueta(tr("Solo lectura. Se respetarán tus exclusiones."),"menor",True),
            fila(etiqueta(tr("Catálogo privado"),"h3"),1,self.ram),
            fila((self.trabajo,1),self.elegir_cat),self.aviso_cat,
            self.asegurar,self.clave,
            self.aviso_clave,
            1,espacio=10,margen=20)
        motores=panel(etiqueta(tr("Estado del equipo"),"h2"),self.seg,linea(),
            etiqueta(tr("RECONOCIMIENTO"),"ceja"),self.modelo,self.analisis,
            etiqueta(tr("PROCESAMIENTO"),"ceja"),self.grafica,1,
            fila(boton(tr("Formatos y motores"),owner.info_modelos,"liga"),1),espacio=11,margen=20)
        self.advertencia=etiqueta(tr("Comprueba las rutas y conserva otra copia independiente.") if recinto.FLATPAK else tr("Pendiente de validación en Arch Linux. Prueba solo con archivos desechables."),"cuidado",True)
        centro=QWidget()
        centro.setLayout(columna(VistaPortada(),
            fila((rutas,11),(motores,8),espacio=16),
            self.advertencia,
            fila(self.solo,(self.falta,1),self.avanzar),espacio=15))
        centro.setMinimumWidth(690)
        self.setLayout(columna((centro,1),espacio=0))
    def cambiar_catalogo(self,memoria):
        if memoria:
            self.asegurar.setChecked(False)
            self.trabajo.clear()
            self.clave.clear()
        for w in (self.trabajo,self.elegir_cat,self.asegurar):
            w.setEnabled(not memoria)
        if not memoria and not self.trabajo.text() and self.owner.info.get("carpetas_fp"):
            self.trabajo.setText(self.owner.info["carpetas_fp"][1])
        # Without a granted Catalogos folder the app uses its own private one.
        propio=self.owner.info.get("propio") or (self.owner.info.get("elegible") and
                                                 not self.owner.info["carpetas_fp"][1])
        self.trabajo.setPlaceholderText(tr("Sin carpeta de catálogo") if memoria else
            tr("Se prepara al elegir la carpeta de origen") if propio else tr("Fuera del origen y del destino"))
        self.aviso_cat.setText(tr("Hasta 5.000 entradas y 128 MiB de catálogo. Sin archivos ni copias.")
            if memoria else tr("Lo guarda la aplicación en su carpeta privada, uno por cada origen.") if propio
            else tr("Usa una carpeta local sin sincronización. Se guardará en «Catalogo PenguinFrameSorter»."))
        self.aviso_clave.setText(tr("Al cerrar o cambiar de origen se pierden las decisiones y el perfil.")
            if memoria else tr("La contraseña no se puede recuperar. Las copias quedan sin cifrar."))
        self.validar()
    def validar(self):
        ubicacion=ruta_valida(self.trabajo.text()) or (self.ram.isChecked() and self.ram.isEnabled())
        for campo_ruta in (self.origen,self.trabajo):
            invalida=campo_ruta.text() and not ruta_valida(campo_ruta.text())
            campo_ruta.setToolTip(ayuda_ruta() if invalida else "")
        if self.owner.info.get("carpetas_fp"):
            origen,catalogo,_=self.owner.info["carpetas_fp"]
            lectura,escritura,_=self.owner.info["montadas_fp"]
            guardado=bool(catalogo) and escritura and self.trabajo.text()==catalogo
            en_ram=self.ram.isChecked() and self.ram.isEnabled() and not self.trabajo.text()
            ubicacion=lectura and self.origen.text()==origen and ubicacion and (
                en_ram or (not self.ram.isChecked() and guardado))
        # Say what is missing instead of leaving a disabled button unexplained.
        falta=("" if not self.owner.info else
               tr("Falta elegir la carpeta con tus fotos y vídeos.") if not ruta_valida(self.origen.text()) else
               tr("Falta la carpeta del catálogo.") if not ubicacion else
               tr("Falta la contraseña, de 8 caracteres o más.") if self.asegurar.isChecked() and len(self.clave.text())<8 else
               tr("Falta marcar la casilla de la izquierda.") if not self.solo.isChecked() else "")
        self.falta.setText(falta)
        self.avanzar.setEnabled(bool(self.owner.info) and not falta)
    def cargar(self,a):
        self.ram.setEnabled(not a["swap"])
        self.ram.setToolTip(tr(ERRORES["RAM_NO_SEGURA"]) if a["swap"] else
                    tr("Sesión en memoria. Se pierde al cerrar o cambiar de origen."))
        self.seg.setText(tr("●  Red bloqueada · procesos aislados"))
        if a.get("carpetas_fp"):
            self.seg.setText(tr("●  Flatpak · Sin red · Landlock activo"))
            for entrada in (self.origen,self.trabajo):
                entrada.setReadOnly(True)
            self.origen.setPlaceholderText(tr("Pulsa Elegir para buscar tu carpeta"))
            self.situacion()
        modelos=a["modelos"]
        clip=tr("CLIP · imagen y texto") if modelos["bpe.gz"] else tr("CLIP · solo imagen")
        self.modelo.setText(clip if modelos["clip.f16"] else tr("CLIP no disponible"))
        self.analisis.setText(("OCR · ES + EN" if a["ocr"] else tr("OCR desactivado"))+
              (tr("   ·   Rostros opcionales") if modelos["yunet.onnx"] and modelos["sface.onnx"] else tr("   ·   Sin rostros")))
        gpu=tr("Sin GPU AMD compatible detectada")
        if a.get("carpetas_fp"):
            gpu=tr("Flatpak · cálculo por CPU")
        elif a["gpu"]:
            gpu=a["gpu"][0][0]+" · "+bytes_humanos(a["gpu"][0][1])+" VRAM"
            gpu+=tr(" · pendiente de prueba") if a["acelerador"]=="PENDIENTE" else tr(" · CPU activa")
        self.grafica.setText("CPU  ·  "+str(a["cpu"])+tr(" hilos disponibles\n")+bytes_humanos(a["ram"])+tr(" de RAM\n")+gpu)
        self.validar()
    def situacion(self):
        """Flatpak. Notices for the folders available at this moment."""
        a=self.owner.info
        origen,catalogo,_=a["montadas_fp"]
        # The catalog lives in the private app folder, with nothing to choose.
        self.elegir_cat.setVisible(not a["propio"] and not a["elegible"])
        aviso=(tr("Pulsa Elegir y busca la carpeta con tus fotos y vídeos. La aplicación solo verá esa carpeta, en solo lectura.") if not origen else
               tr("Modo en memoria no disponible. Autoriza Catalogos por separado para continuar.") if not catalogo and a["swap"] else
               tr("Origen en solo lectura. Usa una copia local sin sincronización. La carpeta de las copias se elige al exportar."))
        self.advertencia.setText(aviso)
        if origen and not catalogo and not a["swap"]:
            self.ram.setChecked(True)
        self.cambiar_catalogo(self.ram.isChecked())
    def continuar(self):
        if not self.avanzar.isEnabled():
            return
        a=self.owner.peticion("abrir",origen=self.origen.text().rstrip("/"),trabajo=self.trabajo.text().rstrip("/"),
                memoria=self.ram.isChecked(),clave=self.clave.text() if self.asegurar.isChecked() else "")
        self.clave.clear()
        if a is not None:
            self.owner.abierto(a)

def rutas_escritas(texto,base):
    """Parse literal paths only. No expansion, directory reads or partial import."""
    if len(texto)>65536:
        raise Fallo("TOPE_EXCLUSIONES")
    rutas=set()
    for i,cadena in enumerate(texto.split("\n"),1):
        if not cadena:
            continue
        p=cadena.removesuffix("/")
        if p.startswith("/") and p.startswith(base+"/"):
            p=p[len(base)+1:]
        if (not p or not p.isprintable() or "//" in cadena or p.lower().startswith(("file:","smb:","nfs:")) or
                p.startswith(("/","~")) or any(c in p for c in "*?[]\\") or
                any(t!=t.strip() for t in p.split("/")) or not ruta_valida(base+"/"+p)):
            raise ValueError(i)
        rutas.add(p)
        if len(rutas)>4096:
            raise Fallo("TOPE_EXCLUSIONES")
    return rutas

class AgregarRutas(QDialog):
    """Only submit a complete reviewed list. The controller checks identities."""
    def __init__(self,alcance):
        super().__init__(alcance)
        self.alcance=alcance
        self.setWindowTitle(tr("Excluir carpetas por ruta"))
        self.resize(665,445)
        self.texto=QPlainTextEdit()
        self.texto.setAcceptDrops(False)
        self.texto.setUndoRedoEnabled(False)
        self.texto.setContextMenuPolicy(Qt.NoContextMenu)
        self.texto.setInputMethodHints(Qt.ImhSensitiveData|Qt.ImhNoPredictiveText)
        self.texto.setPlaceholderText(tr("Ejemplo\nCarpeta privada\nArchivo/Proyectos"))
        self.texto.setAccessibleName(tr("Carpetas que se excluirán"))
        self.texto.setTabChangesFocus(True)
        self.aviso=etiqueta("","menor",True)
        self.sumar=boton(tr("Añadir a exclusiones"),self.guardar,"primario","sumarRutas")
        self.setLayout(caja([etiqueta(tr("Excluir carpetas por ruta"),"h2"),
             etiqueta(tr("Escribe o pega con Ctrl+V una carpeta por línea. Usa rutas relativas al origen o rutas completas dentro de él. No se admiten patrones."),"texto",True),
             etiqueta(tr("Origen · {0}",ruta_visible(alcance.base,130)),"menor",True),
             (self.texto,1),self.aviso,fila(boton(tr("Cancelar"),self.reject),1,self.sumar)],margen=20,espacio=13))
        self.texto.textChanged.connect(self.revisar)
        self.revisar()
        ajustar_ventana(self)

    def revisar(self):
        rutas=set()
        try:
            rutas=rutas_escritas(self.texto.toPlainText(),self.alcance.base)
            s=tr("Se comprobarán {0} rutas sin listar su contenido. Revisa las raíces finales antes de iniciar.",len(rutas))
        except ValueError as e:
            s=tr("Revisa la línea {0}. Usa el árbol para nombres con caracteres especiales.",e.args[0])
        except Fallo:
            s=tr("Usa grupos más pequeños. Máximo de 65.536 caracteres y 4.096 carpetas.")
        self.sumar.setEnabled(bool(rutas))
        self.aviso.setText(s)
        return rutas

    def guardar(self):
        rutas=self.revisar()
        if rutas and self.alcance.aplicar(rutas,True):
            self.accept()


class CasillasCarpeta(QStyledItemDelegate):
    """Keep the native check state and hit target visible in both palettes."""
    def paint(self,p,opcion,indice):
        super().paint(p,opcion,indice)
        estado=indice.data(Qt.CheckStateRole)
        if estado is None:
            return
        o=QStyleOptionViewItem(opcion)
        self.initStyleOption(o,indice)
        r=o.widget.style().subElementRect(QStyle.SE_ItemViewItemCheckIndicator,o,o.widget)
        if r.isEmpty():
            return
        rect=QRectF(r).adjusted(.5,.5,-.5,-.5)
        x,y=rect.center().x(),rect.center().y()
        marcada=estado==Qt.Checked
        p.save()
        p.setClipRect(opcion.rect,Qt.IntersectClip)
        p.setRenderHint(QPainter.Antialiasing)
        fondo=tinta("#11191e")
        borde=tinta("#aec5ce")
        if marcada:
            fondo=borde="#76dfbc" if o.state&QStyle.State_Selected else tinta("#76dfbc")
        p.setBrush(QColor(fondo))
        p.setPen(QPen(QColor(borde),1.25))
        p.drawRoundedRect(rect,3,3)
        if marcada:
            color="#123c30" if o.state&QStyle.State_Selected else tinta("#123c30")
            p.setPen(QPen(QColor(color),2,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
            p.drawPolyline(QPolygonF([QPointF(x-4,y),QPointF(x-1,y+3),QPointF(x+4,y-3)]))
        p.restore()


class Alcance(QWidget):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.raices=set()
        self.pendientes=set()
        self.ambito=""
        self.bloqueo=False
        self.cambio=False
        self.etiqueta=etiqueta("","menor",True)
        self.arbol=QTreeWidget()
        self.arbol.setObjectName("arbol")
        self.arbol.setItemDelegate(CasillasCarpeta(self.arbol))
        self.arbol.setHeaderHidden(True)
        self.arbol.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.arbol.itemExpanded.connect(self.expandir)
        self.arbol.itemChanged.connect(self.marcada)
        self.filtro=campo(tr("Buscar entre las carpetas visibles"))
        self.filtro.textChanged.connect(self.filtrar)
        self.excluidas=QListWidget()
        self.excluidas.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.cuantas=etiqueta(tr("Ninguna carpeta excluida"),"h3")
        izquierda=panel(etiqueta(tr("Marca las carpetas que quieras excluir"),"h3",True),
              self.filtro,self.arbol,
              fila(boton(tr("Excluir selección"),lambda:self.lote(True)),boton(tr("Volver a incluir"),lambda:self.lote(False)),1),
              etiqueta(tr("Usa Ctrl o Mayús para seleccionar varias. Solo se abre la rama que despliegas."),"menor",True),
              margen=14,espacio=9)
        self.anadir=boton(tr("Añadir rutas"),self.por_ruta,"liga","excluirRutas")
        self.incluir=boton(tr("Incluir seleccionadas"),self.restaurar,"liga")
        derecha=panel(self.cuantas,self.excluidas,
              fila(self.incluir,1,self.anadir),
              etiqueta(tr("Cada exclusión abarca todas sus subcarpetas. No se cuenta el contenido de esas ramas."),"menor",True),margen=14,espacio=9)
        self.perfil=opciones(list(PERFILES))
        self.perfil.setMinimumWidth(154)
        self.perfil.currentIndexChanged.connect(self.perfil_nuevo)
        self.modo=opciones([tr("Toda la selección"),tr("Muestra diversa"),tr("Reanudar")])
        self.modo.setMinimumWidth(170)
        self.procesos=QSpinBox()
        self.procesos.setRange(1,MAX_PROCESOS)
        self.procesos.setMinimumWidth(58)
        self.ocr=QCheckBox("OCR · ES + EN")
        self.caras=QCheckBox(tr("Agrupar rostros"))
        self.gpu=QCheckBox(tr("Probar GPU AMD"))
        self.gpu.setToolTip(tr("Comprueba una inferencia de CLIP con Vulkan. Ante un fallo se usa la CPU."))
        self.detalle=etiqueta("","menor",True)
        self.arrancar=boton(tr("Iniciar   →"),self.confirmar,"primario","iniciar")
        self.titulo=etiqueta(tr("Carpetas y análisis"),"h1")
        self.frase=entrada_tema()
        self.frase.hide()
        self.setLayout(columna(self.titulo,self.etiqueta,
             fila((izquierda,11),(derecha,8),espacio=13),
             panel(self.frase,fila(self.modo,self.perfil,etiqueta(tr("Procesos"),"menor"),self.procesos,1),
                   fila(self.ocr,self.caras,self.gpu,1),self.detalle,margen=14,espacio=8),
             fila(boton(tr("Cambiar origen"),owner.nuevo),1,self.arrancar),espacio=13))
    def perfil_nuevo(self):
        r=PERFILES[self.perfil.currentData()]
        tope=tope_procesos(self.owner.info.get("cpu",1),self.owner.info.get("disponible",0),self.perfil.currentData())
        self.procesos.setMaximum(tope)
        self.procesos.setValue(tope)
        texto=tr("Hasta {0} px · {1} momentos por vídeo más refinamiento · {2} MiB de espacio virtual por decodificador.",r['lado'],r['muestras'],r['mb'])
        if self.owner.buscar:
            mb=indice_mb(self.owner.info.get("para_indice"),self.perfil.currentData())
            texto+=tr(" Índice visual en RAM de hasta {0} MiB.",mb)
        self.detalle.setText(texto)
    def cargar(self,r):
        self.base=self.owner.origen
        buscar=self.owner.buscar
        self.titulo.setText(tr("Exclusiones de búsqueda") if buscar else tr("Carpetas y análisis"))
        self.arrancar.setText(tr("Buscar   →") if buscar else tr("Iniciar   →"))
        self.frase.setVisible(buscar)
        self.frase.setText(self.owner.entrada.frase.text() if buscar else "")
        self.owner.entrada.frase.setText("")
        for campo in (self.modo,self.ocr,self.caras):
            campo.setVisible(not buscar)
        self.etiqueta.setText(ruta_visible(self.base))
        self.raices=set(r["exclusiones"])
        self.pendientes={r["exclusiones"][i] for i in r["pendientes"]}
        self.ambito=r["ambito"]
        self.cambio=r["cambio"]
        self.arbol.clear()
        self.filtro.clear()
        root=QTreeWidgetItem([ruta_visible(self.base.rsplit("/",1)[-1])])
        root.setData(0,Qt.UserRole,"")
        root.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
        self.arbol.addTopLevelItem(root)
        self.actualizar()
        if not self.pendientes:
            root.setExpanded(True)
        o=r["opciones"]
        self.perfil.setCurrentIndex(max(0,self.perfil.findData(o["perfil"])))
        self.perfil_nuevo()
        if r["reanudar"]:
            self.procesos.setValue(o["procesos"])
        self.modo.model().item(2).setEnabled(r["reanudar"])
        self.modo.setCurrentIndex(2 if r["reanudar"] else 0)
        self.ocr.setEnabled(bool(self.owner.info["ocr"]))
        self.ocr.setChecked(bool(o["ocr"] and self.owner.info["ocr"]))
        self.caras.setEnabled(all(self.owner.info["modelos"][k] for k in ("sface.onnx","yunet.onnx")))
        self.caras.setChecked(o["caras"] and self.caras.isEnabled())
        self.gpu.setEnabled(self.owner.info["acelerador"]=="PENDIENTE" and
                            self.owner.info["modelos"]["clip.f16"] and self.owner.info["disponible"]>=2600<<20)
        self.gpu.setChecked(False)
        if self.pendientes:
            mensaje(self,tr("Revisa las exclusiones"),tr(ERRORES["REVISAR_RAICES"]))
        elif self.cambio:
            mensaje(self,tr("Revisa las exclusiones"),tr("Una carpeta del perfil cambió de identidad o desapareció. Comprueba las raíces antes de continuar."))
    def expandir(self,item):
        if not item.childCount():
            self.pagina(item)
    def pagina(self,item,desde="",siguiente=None):
        r=item.data(0,Qt.UserRole)
        if r is None or r in self.raices or self.pendientes:
            return
        ruta=self.base+("/"+r if r else "")
        d=self.owner.peticion("carpetas",ruta=ruta,desde=desde)
        if d is None:
            if siguiente is None:
                item.setExpanded(False)
            return
        self.bloqueo=True
        try:
            if siguiente is not None:
                self.arbol.removeItemWidget(siguiente,0)
                item.takeChild(item.indexOfChild(siguiente))
            for nombre in d["rutas"]:
                ruta_hija=(r+"/" if r else "")+nombre
                h=QTreeWidgetItem([ruta_visible(nombre)])
                h.setData(0,Qt.UserRole,ruta_hija)
                h.setFlags(h.flags()|Qt.ItemIsUserCheckable)
                marcada=ruta_hija in self.raices
                h.setCheckState(0,Qt.Checked if marcada else Qt.Unchecked)
                h.setChildIndicatorPolicy(QTreeWidgetItem.DontShowIndicator if marcada
                                          else QTreeWidgetItem.ShowIndicator)
                item.addChild(h)
            if d["mas"] and d["rutas"]:
                # Fetch one page per click, even when a directory contains
                # many thousands of siblings. Never expand children here.
                otra=QTreeWidgetItem()
                otra.setFlags(Qt.ItemIsEnabled)
                item.addChild(otra)
                ultimo=d["rutas"][-1]
                b=boton(tr("Más carpetas"),lambda:self.pagina(item,ultimo,otra),"liga")
                self.arbol.setItemWidget(otra,0,b)
        finally:
            self.bloqueo=False
        if not item.childCount():
            item.setChildIndicatorPolicy(QTreeWidgetItem.DontShowIndicator)
        self.filtrar()
    def por_ruta(self):
        d=AgregarRutas(self)
        try:
            d.exec_()
        finally:
            d.texto.clear()
            d.deleteLater()
    def aplicar(self,ramas,agregar=False,resolver=False):
        self.owner.invalidar()
        d=self.owner.peticion("marcar",ramas=sorted(ramas),agregar=agregar,resolver=resolver)
        if d is None:
            self.actualizar()
            return False
        self.raices=set(d["ramas"])
        self.pendientes={d["ramas"][i] for i in d["pendientes"]}
        self.ambito=d["ambito"]
        self.cambio=bool(d["cambio"])
        self.actualizar()
        return True
    def marcada(self,item,col):
        if self.bloqueo:
            return
        r=item.data(0,Qt.UserRole)
        if r:
            self.aplicar(self.raices|{r} if item.checkState(0)==Qt.Checked else self.raices-{r})
    def lote(self,excluir):
        lista={k.data(0,Qt.UserRole) for k in self.arbol.selectedItems()}-{"",None}
        if lista:
            self.aplicar(self.raices|lista if excluir else self.raices-lista)
    def restaurar(self):
        elegidas={k.data(Qt.UserRole) for k in self.excluidas.selectedItems()}
        if self.pendientes:
            if not elegidas or not elegidas<=self.pendientes:
                mensaje(self,tr("Revisa las exclusiones"),tr("Solo se pueden revisar las exclusiones señaladas. Selecciona una o varias en la lista de la derecha."))
                return
            if not confirmar(self,tr("Revisa las exclusiones"),
                    tr("Vas a retirar {0} exclusiones del perfil actual. Las carpetas anteriores podrían estar en otra ubicación. Si quieres mantenerlas fuera, vuelve a marcarlas en su ubicación actual antes de iniciar. El análisis seguirá detenido.",len(elegidas)),tr("Retirar del perfil")):
                return
        if elegidas and self.aplicar(self.raices-elegidas,resolver=bool(self.pendientes)) and not self.pendientes:
            self.arbol.collapseAll()
            root=self.arbol.topLevelItem(0)
            root.takeChildren()
            root.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
            root.setExpanded(True)
    def actualizar(self):
        self.bloqueo=True
        def rec(item):
            r=item.data(0,Qt.UserRole)
            if r:
                item.setCheckState(0,Qt.Checked if r in self.raices else Qt.Unchecked)
                if r in self.raices:
                    item.setExpanded(False)
                    item.takeChildren()
                    item.setChildIndicatorPolicy(QTreeWidgetItem.DontShowIndicator)
                else:
                    item.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
            for i in range(item.childCount()):
                rec(item.child(i))
        if self.arbol.topLevelItemCount():
            rec(self.arbol.topLevelItem(0))
        self.excluidas.clear()
        for w in (self.arbol,self.filtro,self.anadir,self.arrancar):
            w.setEnabled(not self.pendientes)
        self.incluir.setText(tr("Revisar seleccionadas") if self.pendientes else tr("Incluir seleccionadas"))
        self.cuantas.setText(tr("Cambios por revisar   ·   {0}",len(self.pendientes))
                            if self.pendientes else tr("Raíces excluidas   ·   ")+str(len(self.raices)))
        for r in sorted(self.raices,key=lambda p:(p not in self.pendientes,p)):
            texto=ruta_visible(r,None)
            item=QListWidgetItem(tr("Revisar   ·   {0}",texto) if r in self.pendientes else texto)
            if self.pendientes and r not in self.pendientes:
                item.setFlags(Qt.NoItemFlags)
            item.setData(Qt.UserRole,r)
            self.excluidas.addItem(item)
        self.bloqueo=False
    def filtrar(self):
        s=self.filtro.text().strip().casefold()
        def rec(a):
            if a.data(0,Qt.UserRole) is None:
                return False
            interesa=s in a.text(0).casefold()
            for i in range(a.childCount()):
                interesa=rec(a.child(i)) or interesa
            a.setHidden(not interesa and bool(a.parent()))
            return interesa
        if self.arbol.topLevelItemCount():
            rec(self.arbol.topLevelItem(0))
    def confirmar(self):
        if self.pendientes:
            self.owner.fallo("REVISAR_RAICES")
            return
        modo=("todo","muestra","reanudar")[self.modo.currentIndex()]
        o=dict(perfil=self.perfil.currentData(),procesos=self.procesos.value(),
               caras=self.caras.isChecked(),ocr=self.ocr.isChecked(),gpu=self.gpu.isChecked())
        if self.owner.buscar:
            if not tema_valido(self.frase):
                self.owner.fallo("FRASE")
                return
            texto=tr("{0} carpetas excluidas con todos sus descendientes.\n\nSe buscará en fotos y vídeos de la carpeta elegida. Solo lectura, sin OCR ni identificación facial. Los resultados estarán ocultos hasta que decidas verlos.",len(self.raices))
            if self.cambio:
                texto+=tr("\n\nHe revisado los cambios del perfil y confirmo las exclusiones actuales.")
            if self.gpu.isChecked():
                texto+=tr("\n\nSe probará Vulkan con CLIP y una imagen sintética antes de enviar imágenes reducidas al dispositivo local.")
            if confirmar(self,tr("Confirmar búsqueda local"),texto,tr("Buscar")):
                self.owner.ejecutar("iniciar",modo="busqueda",opciones=dict(o,caras=False,ocr=False),
                    frase=self.frase.text(),ramas=sorted(self.raices),ambito=self.ambito,confirmado=True,revisado=self.cambio)
            return
        texto=(tr("{0} · {1} · {2} raíces excluidas\n\nLos originales se abrirán en solo lectura. ",self.modo.currentText(), tr(o['perfil']), len(self.raices)))
        if self.owner.memoria:
            texto+=tr(ERRORES["SOLO_RAM"])
        else:
            texto+=tr("El catálogo guardará decisiones y progreso. Las copias se exportan después.")
        if modo=="muestra":
            texto+=tr("\n\nLa muestra inventaría las rutas. Compara en memoria hasta 192 candidatos por fecha, dispositivo y aspecto. Analiza hasta 96 contenidos distintos.")
        if self.cambio:
            texto+=tr("\n\nHe revisado los cambios del perfil y confirmo las exclusiones actuales.")
        if not self.ocr.isChecked():
            texto+=tr("\n\nSin OCR, todo se mantiene en revisión privada.")
        if self.caras.isChecked():
            texto+=tr("\n\nSe crearán vectores faciales locales de elementos públicos. Los grupos son sugerencias.")
        if self.gpu.isChecked():
            texto+=tr("\n\nSe probará Vulkan con CLIP y una imagen sintética antes de enviar imágenes reducidas al dispositivo local.")
        if confirmar(self,tr("Confirmar análisis"),texto,tr("Iniciar")):
            self.owner.ejecutar("iniciar",modo=modo,opciones=o,ramas=sorted(self.raices),
                                  ambito=self.ambito,confirmado=True,revisado=self.cambio)
