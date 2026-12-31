"""Diálogos de simulación, informes privados, personas y categorías."""
from estilo import *
from conceptos import CATEGORIAS,ramas_copias

class Rendimiento(QDialog):
    def __init__(self,owner,res):
        super().__init__(owner)
        self.setWindowTitle(tr("Coste del último análisis"))
        self.resize(620,625 if res["rendimiento"].get("resto") else 550)
        self.setMinimumWidth(590)
        t=res["rendimiento"]
        e=res.get("copia_anterior",{})
        tasa=t["bytes"]/max(.01,t["lectura"])
        texto=(tr("Muestra · ") if t["muestra"] else tr("Selección completa · "))+tr(t["perfil"])+"  ·  "+(
               tr("GPU AMD") if t["motor"]=="VULKAN" else "CPU")+tr("  ·  Procesos simultáneos ≤ {0}",t['procesos'])
        def renglon(a,b):
            return fila(etiqueta(a),1,etiqueta(b,"h3"))
        aux=[]
        if t["muestra"]:
            d=t.get("diversidad")
            if d:
                aux.append(etiqueta(tr("Muestra de {0} candidatos en {1}. Selección con {2} dispositivos y {3} años identificados, {4} formatos y {5} patrones visuales.",d['candidatos'], tiempo(d['segundos']), d['dispositivos'], d['epocas'], d['formatos'], d['aspectos']),"menor",True))
            for k,v in (("foto",tr("fotos")),("video",tr("vídeos"))):
                n=t["resto"].get(k,0)
                if n:
                    estimado=t["estimacion"].get(k)
                    aux.append(renglon(tr("Análisis de ")+formato(n)+" "+v+tr(" restantes"),
                        tr("Faltan datos") if estimado is None else "≈ "+tiempo(estimado)))
            if aux:
                aux.append(etiqueta(tr("Orientación para el mismo perfil con al menos cinco mediciones nuevas por tipo. Puede variar mucho por duración o por reutilización. Hay que sumar la relectura y los índices."),"cuidado",True))
        aux.append(renglon(tr("Última copia y verificación"),tiempo(e["segundos"]) if e else tr("Sin medición")))
        self.setLayout(caja([etiqueta(tr("Rendimiento local"),"h2"),etiqueta(texto,"menor",True),
            panel(renglon(tr("Inventario, SHA-256 y comparación"),tiempo(t["lectura"])),
                  renglon(tr("Lectura para la integridad"),bytes_humanos(t["bytes"])+" · "+bytes_humanos(tasa)+"/s"),
                  renglon(tr("Fase de análisis visual"),tiempo(t["visual"])),
                  renglon(tr("Tiempo total sin pausas"),tiempo(t["segundos"])),margen=14,espacio=9),
            etiqueta(tr("Los procesos pueden trabajar a la vez. Sus tiempos acumulados se solapan."),"menor",True),
            renglon(tr("Fotos procesadas · ")+formato(t["n_foto"]),tiempo(t["ia"])),
            renglon(tr("Vídeos procesados · ")+formato(t["n_video"]),tiempo(t["video"])),
            renglon(tr("Fotogramas de secuencias"),formato(t["fotogramas"])),
            renglon(tr("Resultados reutilizados"),formato(t["reusados"])),
            renglon(tr("Contenidos con lectura parcial"),formato(t["parciales"])) if t.get("parciales") else None,
            renglon(tr("Máximo de un proceso de análisis"),bytes_humanos(t["rss"]*1024) if t["rss"] else tr("Sin medición")),
            linea(),*aux,fila(1,boton(tr("Volver"),self.accept,"primario"))],margen=20,espacio=10))

class Copias(QDialog):
    def __init__(self,owner):
        super().__init__(owner)
        self.owner=owner
        self.setWindowTitle(tr("Penguin Frame Sorter  ·  Exportar copias"))
        self.setMinimumWidth(580)
        self.destino=campo(tr("Carpeta local independiente"))
        self.destino.setText(owner.destino)
        self.ruta_autorizada=None
        if owner.info.get("carpetas_fp"):
            self.autorizar()
            self.destino.setReadOnly(True)
            self.destino.setPlaceholderText(tr("Elige una carpeta vacía"))
        self.anio=QCheckBox(tr("Crear subcarpetas por año y mes de captura"))
        self.carpetas_en=QCheckBox(tr("Carpetas en inglés"))
        self.carpetas_en.setToolTip(tr("Solo para las carpetas nuevas. Conserva los nombres de los archivos. Al reanudar, usa la misma opción."))
        self.priv=QCheckBox(tr("Incluir privadas por separado"))
        self.temas=QCheckBox(tr("Mostrar temas en sus carpetas"))
        self.temas.setEnabled(False)
        self.priv.toggled.connect(self.autorizacion)
        self.ok=boton(tr("Simular"),self.simular,"primario")
        self.destino.textChanged.connect(self.validar_destino)
        self.validar_destino()
        r=owner.galeria.res
        datos=(formato(r["principales"])+tr(" principales   ·   ")+formato(r["adicionales"])+tr(" adicionales   ·   ")+
                formato(r["tipos"].get("aux",0))+tr(" auxiliares"))
        self.setLayout(caja([etiqueta(tr("Simular la exportación"),"h2"),etiqueta(datos,"texto",True),
            etiqueta(tr("Destino de las copias"),"h3"),fila(self.destino,boton(
                tr("Elegir…"),self.elegir,nombre="copias")),
            fila(self.anio,1,self.carpetas_en),linea(),etiqueta(formato(r["privadas"])+tr(" contenidos protegidos"),"h3"),
            fila(self.priv,1,self.temas),etiqueta(tr("Sin autorización quedarán pendientes. Las copias conservan la ubicación si existe. Ni las copias ni los nombres de las carpetas están cifrados."),"menor",True),
            etiqueta(tr("La colección completa puede necesitar tanto espacio como todas sus rutas juntas. La simulación no escribe en el destino."),"cuidado",True),
            fila(boton(tr("Cancelar"),self.reject),1,self.ok)],margen=23,espacio=15))
    def autorizar(self):
        info=self.owner.info
        self.ruta_autorizada=info["carpetas_fp"][2] if info["montadas_fp"][2] else ""
    def elegir(self):
        self.owner.elegir(self.destino,tr("Destino local"),2,self)
        if self.ruta_autorizada is not None:
            self.autorizar()
            self.destino.setText(self.ruta_autorizada)
            self.validar_destino()
    def autorizacion(self,incluir):
        if not incluir:
            self.temas.setChecked(False)
        self.temas.setEnabled(incluir)
    def validar_destino(self):
        valida=ruta_valida(self.destino.text()) and (
            self.ruta_autorizada is None or self.destino.text()==self.ruta_autorizada)
        self.ok.setEnabled(valida)
        self.destino.setToolTip("" if valida else ayuda_ruta())
    def simular(self):
        self.validar_destino()
        if not self.ok.isEnabled():
            return
        self.owner.destino=self.destino.text().rstrip("/")
        self.accept()
        QTimer.singleShot(0,lambda:self.owner.ejecutar("simular",destino=self.owner.destino,
             fecha=self.anio.isChecked(),privados=self.priv.isChecked(),temas_privados=self.temas.isChecked(),
             carpetas_en=self.carpetas_en.isChecked()))

class Simulacion(QDialog):
    def __init__(self,owner,d):
        super().__init__(owner)
        self.owner=owner
        self.d=d
        self.setWindowTitle(tr("Confirmación de copias"))
        self.resize(730,670)
        c=d["cuentas"]
        n=lambda k:formato(c.get(k,0))
        resumen=(tr("{0} principales    ·    {1} adicionales    ·    {2} auxiliares\n{3} conjuntos    ·    {4} etiquetas    ·    {5} relaciones por revisar\n{6} relaciones se conservarán mediante el catálogo entre carpetas distintas\n{7} colisiones resueltas con subcarpetas    ·    {8} incidencias pendientes",n('principales'), n('adicionales'), n('aux'), n('conjuntos'), n('etiquetas'), n('logicas'), n('separadas'), n('colisiones'), n('pendientes')))
        self.continuar=QCheckBox(tr("Reanudar y verificar de nuevo las salidas existentes"))
        self.continuar.setVisible(bool(d["reanudar"]))
        self.continuar.setChecked(bool(d["reanudar"]))
        self.continuar.toggled.connect(self.cambiar_ruta)
        self.ruta=etiqueta("","texto",True)
        self.privado=etiqueta("","ambar",True)
        self.permiso=QCheckBox(tr("Confirmo el destino privado sin cifrar y los temas visibles") if d["temas_privados"]
                                else tr("Confirmo el destino del grupo privado sin cifrar"))
        self.permiso.setVisible(bool(d["privados"]))
        self.permiso.toggled.connect(self.refrescar)
        self.lista=QListWidget()
        self.lista.setMinimumHeight(78)
        self.arbol=boton(tr("Ver árbol"),self.abrir_arbol)
        self.arbol.setEnabled(bool(d["arbol"]))
        for k,v in sorted(d["arbol"].items()):
            self.lista.addItem(f"  {formato(v):>7}     {k}/")
        self.bytes=etiqueta("","h3",True)
        self.crear=boton(tr("Crear copias"),self.iniciar,"primario")
        self.setLayout(caja([etiqueta(tr("Comprueba las copias previstas"),"h2"),self.continuar,
             self.ruta,etiqueta(resumen,"menor",True),self.lista,fila((self.bytes,1),self.arbol),
             etiqueta(tr("Sistema {0} · margen {1}. Se verifican bytes, fecha de modificación y atributos. Creación, cambio de estado, permisos y precisión pueden variar.",d['fs'], bytes_humanos(c['margen'])),"menor",True),
             linea(),self.privado,self.permiso,
             fila(boton(tr("Cancelar"),self.reject),1,self.crear)],margen=21,espacio=12))
        self.refrescar()
    def abrir_arbol(self):
        v=QDialog(self)
        v.setWindowTitle(tr("Árbol de carpetas previsto"))
        v.resize(865,600)
        l=QTreeWidget()
        l.setHeaderLabels([tr("Carpeta o identificador de ruta"),tr("Tipo"),tr("Tamaño")])
        l.setColumnWidth(0,512)
        l.setColumnWidth(1,124)
        pos=0
        cuenta=etiqueta("","menor")
        def ver(p):
            nonlocal pos
            r=self.owner.peticion("prevision",id=self.d["id"],pos=p)
            if not r:
                v.reject()
                return
            pos=r["pos"]
            l.clear()
            ramas={"":l.invisibleRootItem()}
            for base,u,tam,rol in sorted(r["filas"]):
                inicio=""
                for carpeta in base.split("/"):
                    camino=inicio+"/"+carpeta
                    if camino not in ramas:
                        ramas[camino]=QTreeWidgetItem(ramas[inicio],[carpeta])
                    inicio=camino
                QTreeWidgetItem(ramas[inicio],[u,tr(rol),bytes_humanos(tam)])
            l.expandAll()
            cuenta.setText(tr("{0} – {1} de {2}",formato(pos + 1), formato(pos + len(r['filas'])), formato(r['total'])))
            ant.setEnabled(pos>0)
            sig.setEnabled(pos+len(r["filas"])<r["total"])
        ant=boton("‹",lambda:ver(pos-120))
        sig=boton("›",lambda:ver(pos+120))
        v.setLayout(caja([etiqueta(tr("Carpetas que se crearán"),"h2"),
            etiqueta(tr("Cada página muestra hasta 120 rutas. Los nombres se conservan al copiar y se ocultan en esta simulación."),"menor",True),
            l,fila(ant,cuenta,sig,1,boton(tr("Volver"),v.accept,"primario"))],margen=20))
        ver(0)
        v.exec_()
        v.deleteLater()
    def cambiar_ruta(self):
        self.permiso.setChecked(False)
        self.refrescar()
    def refrescar(self):
        d=self.d
        re=self.continuar.isChecked()
        c=d["cuentas"]
        path=d["destino"]+"/PenguinFrameSorter-"+(d["reanudar"] if re else d["id"])
        self.ruta.setText(mostrar(path))
        req=c["necesarios"] if re else c["asignacion"]+c["margen"]
        self.bytes.setText(tr("Necesarios ")+bytes_humanos(req)+tr("   ·   Disponibles ")+bytes_humanos(c["libres"]))
        self.privado.setText((tr("Destino privado\n")+mostrar(path)+"/"+ramas_copias(d["carpetas_en"])[0]+"/") if d["privados"] else
            tr("{0} rutas privadas sin autorización. Si quedan pendientes, el informe indicará una exportación incompleta.",c.get('sin_autorizar', 0)))
        self.crear.setText(tr("Reanudar copias") if re else tr("Crear copias"))
        self.crear.setEnabled((not d["privados"] or self.permiso.isChecked()) and c["libres"]>=req and
                         not c.get("incompatibles") and bool(d["arbol"]))
    def iniciar(self):
        d=self.d
        continuar=self.continuar.isChecked()
        ruta=d["destino"]+"/PenguinFrameSorter-"+(d["reanudar"] if continuar else d["id"])+"/"+ramas_copias(d["carpetas_en"])[0]
        permiso=ruta if self.permiso.isChecked() else ""
        self.accept()
        QTimer.singleShot(0,lambda:self.owner.ejecutar("exportar",id=d["id"],confirmar=True,
            reanudar=continuar,confirmar_privado=permiso))

class Informe(QDialog):
    def __init__(self,owner,op):
        super().__init__(owner)
        self.owner=owner
        self.op=op
        self.pos=0
        self.nombres=owner.galeria.nombres
        self.setWindowTitle(tr("Informe privado"))
        self.resize(1060,620)
        self.tabla=QTableWidget()
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.verticalHeader().hide()
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.anterior=boton(tr("Anterior"),lambda:self.cargar(-100))
        self.siguiente=boton(tr("Siguiente"),lambda:self.cargar(100))
        self.paginas=etiqueta("","menor")
        self.h=etiqueta("","texto",True)
        self.tabla.cellDoubleClicked.connect(self.ver)
        self.setLayout(caja([etiqueta(tr("Correspondencia de rutas") if op=="informe" else tr("Incidencias y omisiones"),"h2"),self.h,
            self.tabla,fila(self.paginas,1,self.anterior,self.siguiente,boton(tr("Cerrar"),self.accept))],margen=20))
        self.cargar(0)
    def cargar(self,delta):
        self.pos=max(0,self.pos+delta)
        r=self.owner.peticion(self.op,pos=self.pos,revelar=True)
        if r is None:
            return
        self.h.setText((tr("Resultado de la última exportación. CAMBIO indica una ruta distinta en el último inventario. ")
                        if self.op=="informe" else tr("Datos privados bajo demanda. "))+
                       tr("Haz doble clic en una fila para leer los campos completos."))
        self.paginas.setText(formato(self.pos+1 if r["total"] else 0)+" – "+formato(self.pos+len(r["filas"]))+tr(" de ")+formato(r["total"]))
        self.anterior.setEnabled(self.pos>0)
        self.siguiente.setEnabled(self.pos+100<r["total"])
        cab=([tr("Origen"),tr("Resultado"),tr("Destino"),tr("Campos"),tr("Atributos diferentes"),tr("Grupo"),tr("Etiquetas"),tr("Provisional"),tr("Código")]
              if self.op=="informe" else [tr("Ruta"),tr("Código"),tr("Motivo")])
        self.tabla.setColumnCount(len(cab))
        self.tabla.setRowCount(len(r["filas"]))
        self.tabla.setHorizontalHeaderLabels(cab)
        self.filas=r["filas"]
        for i,k in enumerate(r["filas"]):
            if self.op=="informe":
                valores=[k["origen"],tr(k["estado"]),k["destino"],tr(k["internos"]),", ".join(tr(atributo) for atributo in k["diferencias"]),k["gid"],
                  ", ".join(self.nombres.get(j,str(j)) for j in k["etiquetas"]),k["provisional"],k["error"]]
            else:
                valores=[k["ruta"],k["codigo"],tr(ERRORES.get(k["codigo"],"Pendiente de revisar"))]
            for j,texto in enumerate(valores):
                self.tabla.setItem(i,j,QTableWidgetItem(texto))
        for i in range(len(cab)):
            self.tabla.setColumnWidth(i,300 if i in (0,2) else 156)
    def ver(self,i,j):
        q=QDialog(self)
        q.setWindowTitle(tr("Detalles de la ruta"))
        q.resize(600,415)
        t=QPlainTextEdit()
        t.setReadOnly(True)
        t.setTextInteractionFlags(Qt.NoTextInteraction)
        u=self.filas[i]["u"]
        r=self.owner.peticion(self.op,u=u,revelar=True)
        if not r or len(r["filas"])!=1 or r["filas"][0]["u"]!=u:
            return
        detalle=r["filas"][0]
        rutas={0:detalle["origen"],2:detalle["destino"]} if self.op=="informe" else {0:detalle["ruta"]}
        lineas=[]
        for k in range(self.tabla.columnCount()):
            valor=rutas.get(k,self.tabla.item(i,k).text())
            if valor:
                lineas.append(self.tabla.horizontalHeaderItem(k).text()+"\n"+valor)
        if self.op=="informe" and self.filas[i]["estado"]=="VERIFICADA":
            a=self.owner.peticion("atributos",u=self.filas[i]["u"],revelar=True)
            if a:
                lineas.append(tr("Bytes idénticos y SHA-256 verificado · ")+formato(a["bytes"])+" bytes")
                nombres={"modo":tr("Permisos (octal)"),"uid":tr("Usuario"),"gid":tr("Grupo"),"atime":tr("Acceso"),
                    "mtime":tr("Modificación"),"ctime":tr("Cambio de estado"),"nacimiento":tr("Creación"),"xattr":tr("Atributos extendidos")}
                lineas.append(tr("Valores de cada ruta · tiempos Unix en nanosegundos · −1 si la creación no consta"))
                for k,rotulo in nombres.items():
                    def texto(v):
                        if k=="modo":
                            return oct(v)
                        if k=="xattr":
                            return ", ".join(sorted(mostrar(x) for x in v)) or tr("Ninguno")
                        return str(v)
                    lineas.append(rotulo+tr("\nOrigen     ")+texto(a["origen"][k])+tr("\nCopia       ")+texto(a["copia"][k]))
        t.setPlainText("\n\n".join(lineas))
        q.setLayout(caja([t,fila(1,boton(tr("Volver"),q.accept))],margen=18))
        q.exec_()

class Etiquetas(QDialog):
    def __init__(self,owner):
        super().__init__(owner)
        self.owner=owner
        self.setWindowTitle(tr("Ajustes de la colección"))
        self.setMinimumWidth(460)
        self.d={k:(n,u) for k,n,u in owner.galeria.res["categorias"]}
        self.lista=opciones([(nombre_categoria(k,n),k) for k,(n,_) in self.d.items()]+[(tr("+ Nueva etiqueta"),0)])
        self.nuevo=campo(tr("Nombre de la etiqueta"))
        self.umbral=QDoubleSpinBox()
        self.umbral.setDecimals(2)
        self.umbral.setSingleStep(.04)
        self.umbral.setRange(.32,.96)
        self.lista.currentIndexChanged.connect(self.cargar)
        self.cargar()
        self.setLayout(caja([etiqueta(tr("Etiquetas y umbrales"),"h2"),self.lista,self.nuevo,
             fila(etiqueta(tr("Aceptar a partir de")),self.umbral),
             etiqueta(tr("El valor indica evidencia relativa, sin equivalencia con una probabilidad de acierto. Los casos con menos evidencia seguirán como candidatos."),"menor",True),
             etiqueta(tr("Las etiquetas personales requieren confirmación. La protección privada sigue activa aunque se cambie el nombre."),"cuidado",True),
             fila(boton(tr("Cancelar"),self.reject),1,boton(tr("Guardar"),self.aplicar,"primario"))],margen=22,espacio=14))
    def cargar(self):
        n,v=self.d.get(self.lista.currentData(),("",.68))
        self.nuevo.setText(nombre_categoria(self.lista.currentData(),n))
        self.umbral.setValue(v)
    def aplicar(self):
        k=self.lista.currentData()
        nombre=self.nuevo.text()
        # A threshold-only edit must preserve the catalog's original name.
        if k in self.d and nombre==nombre_categoria(k,self.d[k][0]):
            nombre=self.d[k][0]
        if self.owner.peticion("categoria",k=k,nombre=nombre,umbral=self.umbral.value()):
            self.accept()

class Personas(QDialog):
    def __init__(self,owner):
        super().__init__(owner)
        self.owner=owner
        self.setWindowTitle(tr("Penguin Frame Sorter  ·  Personas"))
        self.resize(955,705)
        self.rev=0
        self.pos=0
        self.filas=[]
        self.nombre=campo(tr("Nombre elegido por ti"))
        self.nombre.setMaxLength(80)
        self.n=len(owner.galeria.indices())
        self.lista=QListWidget()
        self.lista.setViewMode(QListWidget.IconMode)
        self.lista.setMovement(QListWidget.Static)
        self.lista.setResizeMode(QListWidget.Adjust)
        self.lista.setGridSize(QSize(168,167))
        self.lista.setIconSize(QSize(129,122))
        self.lista.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.lista.setDragEnabled(False)
        self.lista.setSpacing(5)
        self.lista.itemDoubleClicked.connect(lambda _:self.buscar())
        self.otra=opciones([(tr("Grupo de destino"),"")]+[
            (n+" · "+formato(c),p) for p,n,c in owner.galeria.res["personas"]])
        self.otra.setMinimumWidth(210)
        self.otra.setMaximumWidth(360)
        self.ficha=etiqueta("","menor",True)
        self.lista.currentRowChanged.connect(self.actualizar)
        self.pagina=etiqueta("","menor")
        self.ant=boton("‹",lambda:self.cargar(self.pos-24))
        self.sig=boton("›",lambda:self.cargar(self.pos+24))
        self.separar=boton(tr("Separar selección"),lambda:self.editar("separar"))
        self.error=boton(tr("Falso positivo"),lambda:self.editar("error"))
        self.separar.setEnabled(self.n>0)
        self.error.setEnabled(self.n>0)
        self.setLayout(caja([fila(etiqueta(tr("Grupos de rostros"),"h2"),1,self.pagina,self.ant,self.sig),
            etiqueta(tr("Vista temporal de fotos sin protección privada. Los grupos son sugerencias. Solo tú puedes confirmar la identidad y el parentesco."),"menor",True),
            (self.lista,1),fila((self.ficha,1),boton(tr("Ver fotos del grupo"),self.buscar,"primario")),linea(),
            fila((self.nombre,1),boton(tr("Nombrar"),lambda:self.editar("nombrar")),1,
                 self.otra,boton(tr("Unir al destino"),lambda:self.editar("unir"))),
            fila(etiqueta(tr("{0} fotos seleccionadas en la biblioteca",self.n),"menor"),1,
                self.separar,self.error,boton(tr("Volver"),self.reject))],margen=20,espacio=12))
        self.cargar(0)

    def cargar(self,pos):
        r=self.owner.peticion("rostros",pos=pos)
        if not r:
            return
        self.rev+=1
        self.pos=r["pos"]
        self.lista.clear()
        self.filas=r["filas"]
        self.ant.setEnabled(self.pos>0)
        self.sig.setEnabled(r["mas"])
        self.pagina.setText(tr("Grupos ")+formato(self.pos+1)+" – "+formato(self.pos+len(self.filas)))
        for g in self.filas:
            titulo=g["nombre"]+"  ·  "+formato(g["n"])
            if self.otra.findData(g["p"])<0:
                self.otra.addItem(titulo,g["p"])
            item=QListWidgetItem(QFontMetrics(self.lista.font()).elidedText(titulo,Qt.ElideMiddle,153))
            item.setSizeHint(self.lista.gridSize())
            self.lista.addItem(item)
        self.lista.setCurrentRow(0)
        self.mini(0,self.rev)

    def actualizar(self,i):
        if 0<=i<len(self.filas):
            d=self.filas[i]
            self.ficha.setText(d["nombre"]+"   ·   "+formato(d["n"])+tr(" fotos   ·   Doble clic para revisar"))
            self.nombre.clear()

    def mini(self,i,rev):
        if rev!=self.rev or i>=len(self.filas):
            return
        g=self.filas[i]
        def mostrar_cara(z):
            if rev!=self.rev:
                return
            if "_bin" in z:
                im=imagen_rgb(z)
                lado=max(im.width(),im.height())
                x,y,w,h=g["caja"]
                medio=max(1,int(round(max(w,h)*lado*.66)))
                cx=int((x+w/2-.5)*lado+im.width()/2)
                cy=int((y+h/2-.5)*lado+im.height()/2)
                area=QRect(cx-medio,cy-medio,2*medio,2*medio).intersected(im.rect())
                if area.isValid():
                    self.lista.item(i).setIcon(QIcon(im.copy(area)))
            elif z.get("error") in ("CAMBIO","EXCLUIDA","PROTECCION","CERRADO","PRIVADO"):
                self.reject()
                self.owner.fallo(z["error"])
                return
            QTimer.singleShot(15,lambda:self.mini(i+1,rev))
        self.owner.bus.pedir("vista",mostrar_cara,u=g["u"],lado=640)

    def done(self,n):
        self.rev+=1
        self.lista.clear()
        from PyQt5.QtGui import QPixmapCache
        QPixmapCache.clear()
        super().done(n)
        self.deleteLater()

    def editar(self,accion):
        grupos=[self.owner.galeria.filas[i]["gid"] for i in self.owner.galeria.indices()]
        i=self.lista.currentRow()
        if i<0 or accion in ("separar","error") and not grupos:
            return
        p=self.filas[i]["p"]
        if accion=="unir":
            if not self.otra.currentData() or self.otra.currentData()==p:
                self.ficha.setText(tr("Selecciona otro grupo en la lista de destino."))
                return
            if not confirmar(self,tr("Unir grupos"),tr("El grupo seleccionado pasará al de destino. Puedes deshacerlo desde la biblioteca."),tr("Unir")):
                return
        if self.owner.peticion("cara",accion=accion,persona=p,con=self.otra.currentData(),
             grupos=grupos,nombre=self.nombre.text()) is not None:
            self.accept()

    def buscar(self):
        i=self.lista.currentRow()
        if i<0:
            return
        g=self.owner.galeria
        g.filtros={"persona":self.filas[i]["p"]}
        g.vista_actual="Biblioteca"
        self.owner.bts["Biblioteca"].setChecked(True)
        g.titulo.setText(self.filas[i]["nombre"])
        g.pos=0
        g.buscar.clear()
        g.categorias.setCurrentIndex(0)
        self.accept()


class Medicion(QDialog):
    def __init__(self,owner,datos):
        super().__init__(owner)
        self.setWindowTitle(tr("Calidad de las sugerencias"))
        self.resize(1060,670)
        self.setMinimumSize(740,480)
        tabla=QTableWidget(len(datos["filas"]),9)
        tabla.setHorizontalHeaderLabels([tr("Categoría"),"N",tr("Aciertos"),tr("Falsos +"),tr("Omitidos"),tr("Precisión"),tr("Exhaustividad"),tr("Pendientes"),tr("Fuera")])
        tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tabla.verticalHeader().hide()
        # Names must remain legible on a compact screen. If the columns
        # do not fit, allow scrolling instead of shrinking the category.
        tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        tabla.horizontalHeader().setMinimumSectionSize(40)
        tabla.horizontalHeader().setStretchLastSection(True)
        tabla.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
        def porcentaje(a,b):
            return decimal(f"{100*a/b:.1f} %") if b else "—"
        for i,r in enumerate(datos["filas"]):
            n,vp,fp,fn=r["n"],r["vp"],r["fp"],r["fn"]
            valores=[owner.galeria.nombres.get(r["k"],tr("Categoría")),n,vp if n else "—",
                   fp if n else "—",fn if n else "—",porcentaje(vp,vp+fp),porcentaje(vp,vp+fn),
                   porcentaje(r["pendientes"],n),r["excluidos"]]
            for j,t in enumerate(valores):
                item=QTableWidgetItem(str(t))
                item.setToolTip(str(t))
                if j:
                    item.setTextAlignment(Qt.AlignCenter)
                tabla.setItem(i,j,item)
        self.setLayout(caja([etiqueta(tr("Evaluación independiente"),"h2"),
            etiqueta(tr("En la galería usa Etiquetar y elige «Reservar para evaluar la IA». Incluye ejemplos positivos y negativos de escenas distintas a las que usaste al ajustar el sistema."),"texto",True),
            tabla,etiqueta(tr("N cuenta contenidos con respuesta. Aciertos son positivos aceptados correctamente. Las candidatas y los fallos quedan pendientes y cuentan como omitidos si eran positivos. Un guion indica que faltan datos."),"menor",True),
            etiqueta(tr("Fuera indica ejemplos de ajuste o relacionados con ellos. Las series que el programa no detecte deben mantenerse juntas manualmente. Las identidades de mascotas siempre requieren confirmación."),"menor",True),
            fila(1,boton(tr("Cerrar"),self.accept,"primario"))],margen=20,espacio=14))
