"""Navegación local sin QFileDialog, portales, historial ni previsualizaciones."""
from estilo import *
from conceptos import PERFILES,MAX_PROCESOS,indice_mb,tope_procesos
from explorar import entrada_tema,tema_valido
from base import ruta_visible
from ajustes import Interruptor,Plegable

class Selector(QDialog):
    def __init__(self,principal,titulo,ruta,limite=""):
        super().__init__(principal)
        self.owner=principal
        self.limite=limite
        self.setWindowTitle("Penguin Frame Sorter  ·  "+titulo)
        self.resize(690,545)
        self.camino=campo(tr("Ruta completa de la carpeta"))
        self.camino.setText(ruta)
        self.camino.returnPressed.connect(self.abrir)
        self.lista=QListWidget()
        self.lista.setObjectName("sueltas")
        self.lista.itemDoubleClicked.connect(self.entrar)
        self.aviso=etiqueta("","menor",True)
        self.actual=""
        self.elegir=boton(tr("Elegir esta carpeta"),self.usar,"primario")
        self.elegir.setEnabled(False)
        self.mas=boton(tr("Más carpetas"),lambda:self.abrir(True),"liga")
        self.mas.hide()
        self.arriba=simbolo(boton("",self.subir,"plano"),"atras",tr("Subir a la carpeta que la contiene"))
        abrir=boton(tr("Abrir"),self.abrir)
        montar(self,Cabecera(titulo,[boton(tr("Cancelar"),self.reject)],[self.elegir]),
             fila(self.arriba,(self.camino,1),abrir),(self.lista,1),fila(self.mas,(self.aviso,1)))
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
        self.aviso.setText(tr("Pulsa Abrir para ver las carpetas que hay dentro."))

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
            item=QListWidgetItem(dibujo_icono("carpeta",tinta("texto"),16),ruta_visible(k))
            item.setData(Qt.UserRole,k)
            item.setSizeHint(QSize(100,38))
            self.lista.addItem(item)
        self.desde=d["rutas"][-1] if d["rutas"] else ""
        self.mas.setVisible(d["mas"])
        self.elegir.setEnabled(bool(p!="/"))
        self.aviso.setText(tr("Doble clic para entrar en una carpeta.") if self.lista.count() else tr("No tiene carpetas dentro."))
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
        self.trabajo=campo(tr("Fuera de la carpeta de fotos"))
        self.clave=campo(tr("Contraseña · mínimo 8 caracteres"),True)
        self.asegurar=Interruptor(tr("Proteger el progreso con una contraseña"))
        self.clave.setVisible(False)
        self.asegurar.toggled.connect(self.clave.setVisible)
        self.avanzar=boton(tr("Continuar"),self.continuar,"pildora","preparar")
        self.avanzar.setEnabled(False)
        self.falta=etiqueta("","menor",True)
        self.falta.setAlignment(Qt.AlignCenter)
        self.solo=QCheckBox(tr("Tengo otra copia de estas fotos"))
        self.solo.toggled.connect(self.validar)
        self.ram=Interruptor(tr("No guardar nada en el disco"))
        self.ram.setEnabled(False)
        self.ram.toggled.connect(self.cambiar_catalogo)
        self.elegir_origen=boton(tr("Elegir…"),lambda:owner.elegir(self.origen,tr("Elegir carpeta de fotos")),nombre="origen")
        self.elegir_cat=boton(tr("Elegir…"),lambda:owner.elegir(self.trabajo,tr("Elegir carpeta del progreso")),nombre="catalogo")
        self.aviso_cat=etiqueta("","menor",True)
        self.aviso_clave=etiqueta("","menor",True)
        # En Flatpak la ruta es interna del sistema y no dice nada. Se enseña el nombre de la carpeta.
        self.lugar=etiqueta("","menor",True)
        self.lugar.hide()
        for entrada in (self.origen,self.trabajo,self.clave):
            entrada.textChanged.connect(self.validar)
        self.origen.textChanged.connect(self.nombrar)
        self.asegurar.toggled.connect(self.validar)
        self.cambiar_catalogo(False)
        self.avanzadas=QWidget()
        self.sitio_cat=renglon(tr("Carpeta del progreso"),columna_en(fila((self.trabajo,1),self.elegir_cat),self.aviso_cat))
        self.avanzadas.setLayout(caja([linea(),self.sitio_cat,linea(),
            renglon(tr("Proteger el progreso con una contraseña"),columna_en(self.clave,self.aviso_clave),self.asegurar),linea(),
            renglon(tr("No guardar nada en el disco"),tr("Al cerrar se pierde todo y no se pueden crear copias."),self.ram)],espacio=0))
        self.avanzadas.hide()
        self.desplegar=Plegable(tr("Opciones avanzadas"),tr("Contraseña y no guardar nada"),self.alternar)
        self.advertencia=etiqueta("","menor",True)
        self.advertencia.setAlignment(Qt.AlignCenter)
        tarjeta=lista(
            renglon(tr("Carpeta de fotos"),columna_en(self.origen,self.lugar),self.elegir_origen,"foto"),
            renglon(self.solo,""),self.desplegar)
        tarjeta.layout().addWidget(self.avanzadas)
        lema=etiqueta(tr("Nunca se borra nada. Todo se queda en este equipo."),"texto",True)
        lema.setAlignment(Qt.AlignCenter)
        titulo=etiqueta(tr("Ordena tus fotos por temas"),"h1",True)
        titulo.setAlignment(Qt.AlignCenter)
        self.logo=QLabel()
        self.logo.setPixmap(icono_pfsorter(96,3))
        self.logo.setAlignment(Qt.AlignCenter)
        self.setLayout(caja([2,centrado(self.logo,titulo,lema,tarjeta,self.falta,fila(1,self.avanzar,1),self.advertencia,espacio=14),3]))
    def alternar(self):
        abiertas=self.avanzadas.isHidden()
        self.avanzadas.setVisible(abiertas)
        self.desplegar.abrir(abiertas)
    def nombrar(self):
        """El nombre de la carpeta elegida, sin la ruta interna de Flatpak."""
        ruta=self.origen.text()
        self.lugar.setText(mostrar(ruta.rstrip("/").rsplit("/",1)[-1]) if ruta else tr("Pulsa Elegir para buscar tu carpeta"))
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
        self.trabajo.setPlaceholderText(tr("No se guarda nada") if memoria else
            tr("Se prepara al elegir tus fotos") if propio else tr("Fuera de la carpeta de fotos"))
        self.aviso_cat.setText(tr("Sirve para carpetas de hasta 5.000 archivos.")
            if memoria else tr("La aplicación lo guarda en su propia carpeta. Ábrela desde Preferencias.") if propio
            else tr("Elige una carpeta que no se sincronice con la nube. Dentro se crea «Catalogo PenguinFrameSorter»."))
        self.aviso_clave.setText(tr("Sin nada guardado no hace falta.")
            if memoria else tr("No se puede recuperar. Protege el progreso guardado, no tus fotos ni las copias."))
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
               tr("Elige la carpeta donde están tus fotos y vídeos.") if not ruta_valida(self.origen.text()) else
               tr("Falta la carpeta del progreso.") if not ubicacion else
               tr("Falta la contraseña, de 8 caracteres o más.") if self.asegurar.isChecked() and len(self.clave.text())<8 else
               tr("Marca la casilla «{0}» para continuar.",self.solo.text()) if not self.solo.isChecked() else "")
        self.falta.setText(falta)
        self.avanzar.setEnabled(bool(self.owner.info) and not falta)
    def cargar(self,a):
        self.ram.setEnabled(not a["swap"])
        self.ram.setToolTip(tr(ERRORES["RAM_NO_SEGURA"]) if a["swap"] else
                    tr("Se pierde todo al cerrar o al cambiar de carpeta."))
        if a.get("carpetas_fp"):
            for entrada in (self.origen,self.trabajo):
                entrada.setReadOnly(True)
            self.origen.setPlaceholderText(tr("Pulsa Elegir para buscar tu carpeta"))
            self.origen.hide()
            self.lugar.show()
            self.nombrar()
            self.situacion()
        self.validar()
    def situacion(self):
        """Flatpak. Notices for the folders available at this moment."""
        a=self.owner.info
        origen,catalogo,_=a["montadas_fp"]
        # The catalog lives in the private app folder, with nothing to choose.
        propio=bool(a["propio"] or a["elegible"])
        self.elegir_cat.setVisible(not propio)
        self.trabajo.setVisible(not propio)
        aviso=("" if not origen else
               tr("Este equipo no permite trabajar sin guardar. Autoriza la carpeta Catalogos para continuar.") if not catalogo and a["swap"] else
               tr("La aplicación solo ve esa carpeta. Al analizar solo lee, y no mueve nada sin que lo confirmes."))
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
        self.setWindowTitle(tr("Dejar fuera por su ruta"))
        self.resize(665,445)
        self.texto=QPlainTextEdit()
        self.texto.setAcceptDrops(False)
        self.texto.setUndoRedoEnabled(False)
        self.texto.setContextMenuPolicy(Qt.NoContextMenu)
        self.texto.setInputMethodHints(Qt.ImhSensitiveData|Qt.ImhNoPredictiveText)
        self.texto.setPlaceholderText(tr("Ejemplo\nTrabajo\nArchivo/Proyectos"))
        self.texto.setAccessibleName(tr("Carpetas que se excluirán"))
        self.texto.setTabChangesFocus(True)
        self.aviso=etiqueta("","menor",True)
        self.sumar=boton(tr("Dejar fuera"),self.guardar,"primario","sumarRutas")
        montar(self,Cabecera(tr("Dejar fuera por su ruta"),[boton(tr("Cancelar"),self.reject)],[self.sumar]),
             etiqueta(tr("Escribe o pega una carpeta por línea. Vale el nombre dentro de «{0}» o la ruta completa.",ruta_visible(alcance.base.rsplit("/",1)[-1],60)),"texto",True),
             (self.texto,1),self.aviso,espacio=13)
        self.texto.textChanged.connect(self.revisar)
        self.revisar()
        ajustar_ventana(self)

    def revisar(self):
        rutas=set()
        try:
            rutas=rutas_escritas(self.texto.toPlainText(),self.alcance.base)
            s="" if not rutas else tr("1 carpeta. Se comprueba que existe sin abrirla.") if len(rutas)==1 else tr("{0} carpetas. Se comprueba que existen sin abrirlas.",len(rutas))
        except ValueError as e:
            s=tr("Revisa la línea {0}. Si el nombre lleva signos raros, márcala en la lista.",e.args[0])
        except Fallo:
            s=tr("Son demasiadas a la vez. Hazlo en varias tandas.")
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
        p.setBrush(tinta("acento_fondo") if marcada else QColor(0,0,0,0))
        p.setPen(QPen(tinta("acento_fondo" if marcada else "borde_control"),1.6))
        p.drawRoundedRect(rect,5,5)
        if marcada:
            p.setPen(QPen(tinta("sobre_color"),2,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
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
        self.filtro=campo(tr("Buscar una carpeta"))
        self.filtro.textChanged.connect(self.filtrar)
        self.excluidas=QListWidget()
        self.excluidas.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.cuantas=etiqueta("","h3")
        self.arbol.itemSelectionChanged.connect(self.eligiendo)
        # Con varias elegidas a la vez se marcan o se desmarcan juntas.
        self.varias=QWidget()
        self.varias.setLayout(fila(boton(tr("Dejar fuera"),lambda:self.lote(True)),boton(tr("Volver a incluir"),lambda:self.lote(False)),1))
        self.varias.layout().setContentsMargins(0,0,0,0)
        self.varias.hide()
        self.anadir=boton(tr("Escribir la ruta…"),self.por_ruta,"liga","excluirRutas")
        self.incluir=boton(tr("Volver a incluir"),self.restaurar)
        self.izquierda=panel(self.filtro,(self.arbol,1),self.varias,
              fila((etiqueta(tr("Con Ctrl o Mayús eliges varias."),"menor",True),1),self.anadir),margen=14,espacio=10)
        self.derecha=panel(self.cuantas,(self.excluidas,1),
              fila((etiqueta(tr("No se abren, ni ellas ni lo que tienen dentro."),"menor",True),1),self.incluir),margen=14,espacio=10)
        self.derecha.hide()
        self.excluidas.itemSelectionChanged.connect(self.eligiendo)
        self.perfil=opciones(list(PERFILES))
        self.perfil.setMinimumWidth(154)
        self.perfil.currentIndexChanged.connect(self.perfil_nuevo)
        self.modo=opciones([tr("Toda la carpeta"),tr("Solo una muestra"),tr("Reanudar")])
        self.modo.setMinimumWidth(170)
        self.procesos=QSpinBox()
        self.procesos.setRange(1,MAX_PROCESOS)
        self.procesos.setMinimumWidth(58)
        self.ocr=Interruptor(tr("Leer el texto de las fotos"))
        self.caras=Interruptor(tr("Agrupar por personas"))
        self.detalle=etiqueta("","menor",True)
        self.arrancar=boton(tr("Empezar"),self.confirmar,"pildora","iniciar")
        self.titulo=etiqueta("","texto",True)
        self.titulo.setAlignment(Qt.AlignCenter)
        self.frase=entrada_tema()
        self.frase.hide()
        # Lo que no tiene sentido al buscar sin guardar va en su propia tarjeta.
        self.propias=lista(
            renglon(tr("Qué analizar"),tr("Una muestra sirve para probar antes con pocas fotos."),self.modo),
            renglon(tr("Agrupar por personas"),tr("Compara las caras para juntar las fotos de cada persona. Todo se queda en este equipo."),self.caras),
            renglon(tr("Leer el texto de las fotos"),tr("En español y en inglés. Ayuda a reconocer los documentos."),self.ocr))
        self.ajustes=QWidget()
        self.ajustes.setLayout(columna(self.propias,lista(
            renglon(tr("Calidad"),self.detalle,self.perfil),
            renglon(tr("Trabajos a la vez"),tr("Más trabajos van más deprisa y usan más procesador y más memoria."),self.procesos)),espacio=12))
        self.ajustes.layout().setContentsMargins(0,0,0,0)
        self.ajustes.hide()
        self.desplegar=Plegable(tr("Opciones avanzadas"),"",self.alternar)
        self.pie=QWidget()
        self.pie.setLayout(fila(1,self.arrancar,1))
        self.pie.layout().setContentsMargins(0,10,0,16)
        dentro=QWidget()
        dentro.setLayout(columna(self.titulo,self.frase,fila((self.izquierda,11),(self.derecha,8),espacio=13),
             lista(self.desplegar),self.ajustes,espacio=14))
        dentro.layout().setContentsMargins(0,0,0,0)
        dentro.setMaximumWidth(1060)
        dentro.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Preferred)
        self.dentro=dentro
        self.arbol.setMinimumHeight(220)
        self.setLayout(fila(1,(dentro,1000),1,espacio=0))
    def alternar(self):
        self.ajustes.setVisible(self.ajustes.isHidden())
        self.desplegar.abrir(not self.ajustes.isHidden())
    def eligiendo(self):
        """Los botones salen cuando hay algo elegido con lo que usarlos."""
        self.varias.setVisible(len([k for k in self.arbol.selectedItems() if k.data(0,Qt.UserRole)])>1)
        self.incluir.setEnabled(bool(self.excluidas.selectedItems()) or bool(self.pendientes))
    def perfil_nuevo(self):
        r=PERFILES[self.perfil.currentData()]
        tope=tope_procesos(self.owner.info.get("cpu",1),self.owner.info.get("disponible",0),self.perfil.currentData())
        self.procesos.setMaximum(tope)
        self.procesos.setValue(tope)
        texto=tr("Mira cada foto a {0} píxeles y unos {1} momentos de cada vídeo.",formato(r["lado"]),r["muestras"])
        if self.owner.buscar:
            mb=indice_mb(self.owner.info.get("para_indice"),self.perfil.currentData())
            texto+=" "+tr("Usa hasta {0} MiB de memoria.",formato(mb))
        self.detalle.setText(texto)
    def cargar(self,r):
        self.base=self.owner.origen
        self.guardadas=r["opciones"]
        buscar=self.owner.buscar
        hecho=r["reanudar"] and not buscar
        self.titulo.setText(tr("Tu progreso está guardado. Pulsa Continuar para seguir. Si la IA ha mejorado desde la última vez, volverá a mirar todas las fotos.") if hecho else
                            tr("Se incluye toda la carpeta. Si hay algo que no quieres tocar, márcalo y la aplicación no lo abrirá."))
        self.arrancar.setText(tr("Buscar") if buscar else tr("Continuar") if hecho else tr("Empezar"))
        self.frase.setVisible(buscar)
        self.frase.setText(self.owner.entrada.frase.text() if buscar else "")
        self.owner.entrada.frase.setText("")
        self.propias.setVisible(not buscar)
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
        self.perfil.setCurrentIndex(max(0,self.perfil.findData(o["perfil"] if r["reanudar"] else "Máxima precisión")))
        self.perfil_nuevo()
        if r["reanudar"]:
            self.procesos.setValue(o["procesos"])
        self.modo.model().item(2).setEnabled(r["reanudar"])
        self.modo.setCurrentIndex(2 if r["reanudar"] else 0)
        self.ocr.setEnabled(bool(self.owner.info["ocr"]))
        self.ocr.setChecked(bool(o["ocr"] and self.owner.info["ocr"]))
        self.caras.setEnabled(all(self.owner.info["modelos"][k] for k in ("sface.onnx","yunet.onnx")))
        self.caras.setChecked((o["caras"] or not r["reanudar"]) and self.caras.isEnabled())
        if self.pendientes:
            mensaje(self,tr("Revisa lo que dejaste fuera"),tr(ERRORES["REVISAR_RAICES"]))
        elif self.cambio:
            mensaje(self,tr("Revisa lo que dejaste fuera"),tr("Una de esas carpetas ha cambiado o ya no está. Comprueba la lista antes de seguir."))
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
                mensaje(self,tr("Revisa lo que dejaste fuera"),tr("Elige en la lista de la derecha las que pone «Revisar»."))
                return
            if not confirmar(self,tr("¿Dejar de tenerlas fuera?"),
                    tr("Ya no se encuentran donde estaban, quizá porque las moviste. Si quieres que sigan fuera, márcalas en su sitio nuevo antes de empezar."),tr("Quitarlas de la lista")):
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
        self.incluir.setText(tr("Revisar") if self.pendientes else tr("Volver a incluir"))
        self.cuantas.setText(tr("Por revisar  ·  {0}",len(self.pendientes)) if self.pendientes else tr("Se quedan fuera  ·  {0}",len(self.raices)))
        self.derecha.setVisible(bool(self.raices))
        self.dentro.setMaximumWidth(1060 if self.raices else 760)
        for r in sorted(self.raices,key=lambda p:(p not in self.pendientes,p)):
            texto=ruta_visible(r,None)
            item=QListWidgetItem(tr("Revisar  ·  {0}",texto) if r in self.pendientes else texto)
            if self.pendientes and r not in self.pendientes:
                item.setFlags(Qt.NoItemFlags)
            item.setData(Qt.UserRole,r)
            self.excluidas.addItem(item)
        self.bloqueo=False
        self.eligiendo()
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
    def seguir(self,modo):
        """Con lo que ya se eligió la primera vez."""
        if self.pendientes:
            self.owner.fallo("REVISAR_RAICES")
            return
        self.owner.ejecutar("iniciar",modo=modo,opciones=dict(self.guardadas),ramas=sorted(self.raices),
                            ambito=self.ambito,confirmado=True,revisado=self.cambio,
                            **self.owner.calcular_con(),repaso=self.owner.usar_repaso())
    def confirmar(self):
        if self.pendientes:
            self.owner.fallo("REVISAR_RAICES")
            return
        modo=("todo","muestra","reanudar")[self.modo.currentIndex()]
        o=dict(modelo="preciso",perfil=self.perfil.currentData(),procesos=self.procesos.value(),
               caras=self.caras.isChecked(),ocr=self.ocr.isChecked())
        if not self.owner.buscar:
            self.guardadas=o
        if modo!="reanudar":
            self.owner.recordar(modelo=o["modelo"])
        if self.owner.buscar:
            if not tema_valido(self.frase):
                self.owner.fallo("FRASE")
                return
            n=len(self.raices)
            texto=tr("Se mira toda la carpeta, solo para leer.") if not n else tr("Se mira toda la carpeta menos la que has dejado fuera, solo para leer.") if n==1 else tr("Se mira toda la carpeta menos las {0} que has dejado fuera, solo para leer.",formato(n))
            texto+=" "+tr("Los resultados salen tapados hasta que decidas verlos.")
            if self.cambio:
                texto+="\n\n"+tr("Alguna carpeta que dejaste fuera ha cambiado. Sigue solo si la lista está bien.")
            if confirmar(self,tr("¿Empezar a buscar?"),texto,tr("Buscar")):
                self.owner.ejecutar("iniciar",modo="busqueda",opciones=dict(o,caras=False,ocr=False),
                    frase=self.frase.text(),ramas=sorted(self.raices),ambito=self.ambito,confirmado=True,revisado=self.cambio,
                    **self.owner.calcular_con())
            return
        # Empezar empieza. Solo se pregunta cuando algo cambia lo que se espera.
        avisos=[]
        if modo=="muestra":
            avisos.append(tr("Vas a analizar solo una muestra de unas 96 fotos y vídeos. Para ordenar la carpeta hace falta analizarla entera."))
        if self.cambio:
            avisos.append(tr("Alguna carpeta que dejaste fuera ha cambiado. Sigue solo si la lista está bien."))
        if not self.ocr.isChecked():
            avisos.append(tr("Sin leer el texto de las fotos, la aplicación no sabe cuáles son documentos y trata todas como contenido delicado."))
        if not avisos or confirmar(self,tr("¿Empezar así?"),"\n\n".join(avisos),tr("Empezar")):
            self.owner.ejecutar("iniciar",modo=modo,opciones=o,ramas=sorted(self.raices),
                                  ambito=self.ambito,confirmado=True,revisado=self.cambio,
                                  **self.owner.calcular_con(),repaso=self.owner.usar_repaso())
