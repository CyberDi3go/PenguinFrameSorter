"""Diálogos de simulación, informes privados, personas y categorías."""
from estilo import *
from idioma import instante_legible
from conceptos import ramas_copias
from ajustes import Interruptor
from galeria import cuantas,Listado

def cifra(texto):
    """Un dato a la derecha de su renglón."""
    return etiqueta(texto,"texto")

class Rendimiento(QDialog):
    """Cuánto ha tardado el último análisis y en qué se ha ido el tiempo."""
    def __init__(self,owner,res):
        super().__init__(owner)
        self.setWindowTitle(tr("Coste del último análisis"))
        self.setMinimumWidth(560)
        t=res["rendimiento"]
        e=res.get("copia_anterior",{})
        tasa=t["bytes"]/max(.01,t["lectura"])
        def dato(n,valor,detalle=""):
            return renglon(n,detalle,cifra(valor))
        aux=[]
        if t["muestra"]:
            for k,n in (("foto",tr("Fotos que faltan")),("video",tr("Vídeos que faltan"))):
                faltan=t["resto"].get(k,0)
                if faltan:
                    estimado=t["estimacion"].get(k)
                    aux.append(dato(n,formato(faltan),tr("Todavía no se puede calcular cuánto tardarán.") if estimado is None else
                                    tr("Tardarían unos {0}. Es una orientación.",tiempo(estimado))))
        montar(self,Cabecera(tr("Rendimiento"),(),[cierre(self)],
                (tr("Solo una muestra") if t["muestra"] else tr("Toda la carpeta"))+"  ·  "+tr(t["perfil"])+"  ·  "+
                (tr("1 proceso") if t["procesos"]==1 else tr("Hasta {0} procesos",t["procesos"]))),
            lista(dato(tr("Tiempo total"),tiempo(t["segundos"]),tr("Sin contar las pausas.")),
                  dato(tr("Leer los archivos y buscar repetidas"),tiempo(t["lectura"]),
                       tr("{0} leídos, a {1} por segundo.",bytes_humanos(t["bytes"]),bytes_humanos(tasa))),
                  dato(tr("Mirar las fotos y los vídeos"),tiempo(t["visual"])),
                  dato(tr("Última copia"),tiempo(e["segundos"])) if e else None),
            lista(renglon(tr("Fotos analizadas"),tr("Entre todos los procesos suman {0}.",tiempo(t["ia"])),cifra(formato(t["n_foto"]))),
                  renglon(tr("Vídeos analizados"),tr("Entre todos los procesos suman {0}.",tiempo(t["video"])),cifra(formato(t["n_video"]))),
                  dato(tr("Momentos de vídeo mirados"),formato(t["fotogramas"])),
                  dato(tr("Ya estaban hechas de antes"),formato(t["reusados"])),
                  dato(tr("Leídas solo en parte"),formato(t["parciales"])) if t.get("parciales") else None,
                  dato(tr("Memoria del proceso más grande"),bytes_humanos(t["rss"]*1024)) if t["rss"] else None),
            lista(*aux) if aux else None,espacio=16)

class Ordenar(QDialog):
    """Dónde quedan las fotos ordenadas. En su propia carpeta o copiadas en otra."""
    def __init__(self,owner):
        super().__init__(owner)
        self.owner=owner
        self.setWindowTitle(tr("Ordenar en carpetas"))
        self.setMinimumWidth(600)
        puede=owner.ordenable()
        self.aqui,self.fuera=QRadioButton(),QRadioButton()
        self.aqui.setObjectName("ordenarAqui")
        self.fuera.setObjectName("ordenarFuera")
        self.aqui.setAccessibleName(tr("Ordenar esta misma carpeta"))
        self.fuera.setAccessibleName(tr("Crear copias ordenadas en otra carpeta"))
        self.grupo=QButtonGroup(self)
        for b in (self.aqui,self.fuera):
            self.grupo.addButton(b)
        self.aqui.setEnabled(puede)
        (self.aqui if puede else self.fuera).setChecked(True)
        self.sub=Interruptor(tr("Usar subcarpetas"),owner.preferencias.get("subcarpetas",True))
        self.anio=Interruptor(tr("Separar por año y mes"))
        self.otra=QCheckBox(tr("Tengo otra copia de estas fotos en otro sitio"))
        self.otra.setObjectName("otraCopia")
        self.ok=boton(tr("Siguiente"),self.seguir,"primario","seguirOrden")
        self.propio=QWidget()
        self.propio.setLayout(columna(lista(
            renglon(tr("Usar subcarpetas"),tr("Animales / Perros. Si se apaga, todos los animales van juntos en Animales."),self.sub),
            renglon(tr("Separar por año y mes"),tr("Dentro de cada tema, según la fecha de la foto."),self.anio)),
            lista(renglon(self.otra,etiqueta(tr("Se mueven tus archivos de verdad. No se borra ninguno y puedes deshacerlo, pero por seguridad ten otra copia."),"ambar",True))),
            espacio=16))
        self.propio.layout().setContentsMargins(0,0,0,0)
        n=owner.galeria.res.get("ordenadas",0)
        self.vuelta=boton(tr("Deshacer…"),self.volver,nombre="deshacerOrden")
        deshacer=lista(renglon(tr("Deshacer la última ordenación"),tr("{0} archivos vuelven a la carpeta donde estaban.",formato(n)),self.vuelta))
        deshacer.setVisible(bool(n) and puede)
        montar(self,Cabecera(tr("Ordenar en carpetas"),[boton(tr("Cancelar"),self.reject)],[self.ok]),
            lista(renglon(tr("Ordenar esta misma carpeta"),tr("Mueve cada foto y cada vídeo a la carpeta de su tema. No ocupa más espacio.") if puede else
                          tr(ERRORES["ORDEN_SITIO"]),None,"",self.aqui),
                  renglon(tr("Crear copias ordenadas en otra carpeta"),tr("Tus fotos se quedan como están. Hace falta espacio libre."),None,"",self.fuera)),
            self.propio,deshacer,1,espacio=16)
        self.aqui.toggled.connect(self.refrescar)
        self.otra.toggled.connect(self.refrescar)
        self.refrescar()
    def refrescar(self):
        aqui=self.aqui.isChecked()
        self.propio.setVisible(aqui)
        self.ok.setEnabled(not aqui or self.otra.isChecked())
        QTimer.singleShot(0,lambda:ajustar_alto(self))
    def seguir(self):
        self.accept()
        if self.fuera.isChecked():
            QTimer.singleShot(0,lambda:Copias(self.owner).exec_())
            return
        juntas=not self.sub.isChecked()
        self.owner.recordar(subcarpetas=not juntas)
        anio=self.anio.isChecked()
        QTimer.singleShot(0,lambda:self.owner.ejecutar("prever_orden",fecha=anio,juntas=juntas,carpetas_en=en_ingles()))
    def volver(self):
        if self.owner.devolver_orden(self):
            self.accept()

class Mudanza(QDialog):
    """Lo que se va a mover, antes de mover nada."""
    def __init__(self,owner,d):
        super().__init__(owner)
        self.owner=owner
        self.d=d
        self.setWindowTitle(tr("Revisar antes de mover"))
        self.setMinimumWidth(620)
        c=d["cuentas"]
        notas=[]
        if c["sin"]:
            notas.append(tr("{0} sin un tema claro irán a «{1}».",cuantas(c["sin"]),next((p for p in d["arbol"] if p in ("Sin clasificar","Unclassified")),"")))
        if c["repetidas"]:
            n,sitio=formato(c["repetidas"]),ramas_copias(any(p==ramas_copias(True)[2] for p in d["arbol"]))[2]
            notas.append(tr("Una copia repetida irá a «{0}».",sitio) if c["repetidas"]==1 else
                         tr("Las {0} copias repetidas irán a «{1}» y en cada tema quedará una sola.",n,sitio))
        if c["fuera"]:
            notas.append(tr("{0} archivos se quedan donde están, porque su carpeta es una de las que has excluido.",formato(c["fuera"])))
        if c["pendientes"]:
            notas.append(tr("{0} archivos se quedan donde están, porque no se pudieron leer o no son fotos ni vídeos.",formato(c["pendientes"])))
        notas.append(tr("Las carpetas que se queden vacías no se borran."))
        self.ok=boton(tr("Mover {0} archivos",formato(c["mover"])) if c["mover"]!=1 else tr("Mover 1 archivo"),self.iniciar,"primario","moverYa")
        self.ok.setEnabled(c["mover"]>0)
        montar(self,Cabecera(tr("Así quedará tu carpeta"),[boton(tr("Cancelar"),self.reject)],[self.ok]),
            etiqueta((tr("Todavía no se ha movido nada. {0} archivos ya están en su sitio.",formato(c["quietos"])) if c["quietos"]>1 else
                      tr("Todavía no se ha movido nada.")) if c["mover"] else
                     tr("Todo está ya en su sitio. No hay nada que mover."),"texto",True),
            (Listado(sorted(d["arbol"].items())),1),etiqueta("\n".join(notas),"menor",True))
    def iniciar(self):
        self.accept()
        QTimer.singleShot(0,lambda:self.owner.ejecutar("aplicar_orden",id=self.d["id"],otra_copia=True))

class Copias(QDialog):
    """Paso 1. Qué copiar y dónde. Nothing is written yet."""
    def __init__(self,owner):
        super().__init__(owner)
        self.owner=owner
        self.setWindowTitle(tr("Crear copias"))
        self.setMinimumWidth(600)
        self.destino=campo(tr("Carpeta vacía, fuera de tus fotos"))
        self.destino.setText(owner.destino)
        self.ruta_autorizada=None
        if owner.info.get("carpetas_fp"):
            self.autorizar()
            self.destino.setReadOnly(True)
            self.destino.setPlaceholderText(tr("Elige una carpeta vacía"))
        self.sub=Interruptor(tr("Usar subcarpetas"),owner.preferencias.get("subcarpetas",True))
        self.anio=Interruptor(tr("Separar por año y mes"))
        self.ok=boton(tr("Siguiente"),self.simular,"primario")
        self.destino.textChanged.connect(self.validar_destino)
        self.validar_destino()
        r=owner.galeria.res
        montar(self,Cabecera(tr("Crear copias ordenadas"),[boton(tr("Cancelar"),self.reject)],[self.ok],tr("Paso 1 de 2")),
            etiqueta(tr("Se crea una carpeta nueva con tus fotos por temas. Las tuyas se quedan como están."),"texto",True),
            lista(renglon(tr("Guardar en"),self.destino,boton(tr("Elegir…"),self.elegir,nombre="copias"),"carpeta")),
            lista(renglon(tr("Usar subcarpetas"),tr("Animales / Perros. Si se apaga, todos los animales van juntos en Animales."),self.sub),
                  renglon(tr("Separar por año y mes"),tr("Dentro de cada tema, según la fecha de la foto."),self.anio)),
            etiqueta(tr("Las {0} copias repetidas irán a «{1}» y en cada tema quedará una sola. Si algún día quieres liberar espacio, bastará con borrar esa carpeta.",
                formato(r["adicionales"]),ramas_copias(en_ingles())[2]),"menor",True) if r["adicionales"] else None,1,espacio=16)
    def autorizar(self):
        info=self.owner.info
        self.ruta_autorizada=info["carpetas_fp"][2] if info["montadas_fp"][2] else ""
    def elegir(self):
        self.owner.elegir(self.destino,tr("Dónde guardar las copias"),2,self)
        if self.ruta_autorizada is not None:
            self.autorizar()
            self.destino.setText(self.ruta_autorizada)
            self.validar_destino()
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
        # El resumen cuenta con lo sensible y pide ahí el permiso, una sola vez.
        privadas=bool(self.owner.galeria.res["privadas"])
        juntas=not self.sub.isChecked()
        self.owner.recordar(subcarpetas=not juntas)
        self.owner.copia=dict(destino=self.owner.destino,fecha=self.anio.isChecked(),carpetas_en=en_ingles(),juntas=juntas)
        QTimer.singleShot(0,lambda:self.owner.ejecutar("simular",privados=privadas,temas_privados=privadas,**self.owner.copia))

class Simulacion(QDialog):
    """Paso 2. The exact plan, checked without writing, and its consent."""
    def __init__(self,owner,d):
        super().__init__(owner)
        self.owner=owner
        self.d=d
        self.setWindowTitle(tr("Revisar las copias"))
        self.setMinimumWidth(620)
        c=d["cuentas"]
        n=lambda k:formato(c.get(k,0))
        resumen=tr("{0} en su tema",n("principales"))+("  ·  "+tr("{0} repetidas aparte",n("adicionales")) if c.get("adicionales") else "")
        junto=tr("También {0} archivos que las acompañan, como los ajustes de edición.",n("aux")) if c.get("aux") else tr("Tus fotos se quedan como están.")
        notas=[]
        if c.get("pendientes"):
            notas.append(tr("{0} archivos no se copiarán porque no se pudieron leer o no son fotos ni vídeos. Están en Informes.",n("pendientes")))
        if c.get("incompatibles"):
            notas.append(tr("Hay nombres demasiado largos para ese disco. Elige otra carpeta."))
        self.continuar=QCheckBox(tr("Seguir con las copias que quedaron a medias"))
        self.continuar.setVisible(bool(d["reanudar"]))
        self.continuar.setChecked(bool(d["reanudar"]))
        self.continuar.toggled.connect(self.cambiar_ruta)
        self.ruta=etiqueta("","menor",True)
        self.privado=etiqueta("","ambar",True)
        self.permiso=QCheckBox(tr("Copiar también los documentos y lo sensible · {0}",n("privadas")))
        self.permiso.setVisible(bool(d["privados"]))
        self.permiso.toggled.connect(self.refrescar)
        self.lista=Listado(sorted(d["arbol"].items()),6)
        self.arbol=boton(tr("Ver archivo por archivo"),self.abrir_arbol,"liga")
        self.arbol.setEnabled(bool(d["arbol"]))
        self.bytes=etiqueta("","h3",True)
        self.cabe=etiqueta("","verde")
        self.crear=boton(tr("Crear copias"),self.iniciar,"primario")
        self.sin=boton(tr("Seguir sin ellos"),self.excluir)
        sensibles=lista(renglon(columna_en(self.permiso,fila((etiqueta(tr("Márcalo para copiarlos con lo demás, o sigue sin ellos."),"menor",True),1),self.sin,espacio=12),espacio=6)))
        sensibles.setVisible(bool(d["privados"]))
        montar(self,Cabecera(tr("Revisar las copias"),[boton(tr("Cancelar"),self.reject)],[self.crear],tr("Paso 2 de 2")),
             etiqueta(tr("Todavía no se ha copiado nada.")+" "+tr("Cada copia se compara byte a byte con su original."),"texto",True),self.continuar,
             lista(renglon(tr("Guardar en"),self.ruta,None,"carpeta"),
                   renglon(resumen,junto,None,"copias"),
                   renglon(self.bytes,self.cabe,None,"hecho")),
             fila(etiqueta(tr("Carpetas que se crearán"),"h3"),1,self.arbol),(self.lista,1),
             etiqueta("\n".join(notas),"ambar",True) if notas else None,self.privado,sensibles,espacio=13)
        self.refrescar()
    def abrir_arbol(self):
        v=QDialog(self)
        v.setWindowTitle(tr("Carpetas que se crearán"))
        v.resize(820,600)
        l=QTreeWidget()
        l.setHeaderLabels([tr("Carpeta"),tr("Tipo"),tr("Tamaño")])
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
        ant=simbolo(boton("",lambda:ver(pos-120),"plano"),"atras",tr("Página anterior"))
        sig=simbolo(boton("",lambda:ver(pos+120),"plano"),"sigue",tr("Página siguiente"))
        montar(v,Cabecera(tr("Carpetas que se crearán"),(),[cierre(v)]),
            etiqueta(tr("Aquí cada archivo se ve con un código en vez de su nombre. Las copias sí conservan el nombre."),"menor",True),
            l,fila(ant,cuenta,sig,1))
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
        cabe=c["libres"]>=req
        self.bytes.setText(tr("Necesita {0}",bytes_humanos(req)))
        self.cabe.setText(tr("Cabe. Hay {0} libres.",bytes_humanos(c["libres"])) if cabe else
                          tr("No cabe. Solo hay {0} libres.",bytes_humanos(c["libres"])))
        self.cabe.setObjectName("verde" if cabe else "ambar")
        self.cabe.style().polish(self.cabe)
        faltan=c.get("sin_autorizar",0)
        self.privado.setText(tr("{0} elementos sensibles no se copiarán porque no los has incluido.",formato(faltan)) if faltan else "")
        self.privado.setVisible(bool(faltan))
        self.sin.setVisible(bool(d["privados"]) and not self.permiso.isChecked())
        self.crear.setText(tr("Seguir copiando") if re else tr("Crear copias"))
        self.crear.setEnabled((not d["privados"] or self.permiso.isChecked()) and cabe and
                         not c.get("incompatibles") and bool(d["arbol"]))
    def excluir(self):
        """Un resumen nuevo sin lo sensible. Aquí todavía no se copia nada."""
        self.accept()
        QTimer.singleShot(0,lambda:self.owner.ejecutar("simular",privados=False,temas_privados=False,**self.owner.copia))
    def iniciar(self):
        d=self.d
        continuar=self.continuar.isChecked()
        ruta=d["destino"]+"/PenguinFrameSorter-"+(d["reanudar"] if continuar else d["id"])+(
            "" if d["temas_privados"] else "/"+ramas_copias(d["carpetas_en"])[0])
        permiso=ruta if self.permiso.isChecked() else ""
        self.accept()
        QTimer.singleShot(0,lambda:self.owner.ejecutar("exportar",id=d["id"],confirmar=True,
            reanudar=continuar,confirmar_privado=permiso))

class Informe(QDialog):
    """Archivo por archivo: dónde quedó cada copia, o por qué no se abrió."""
    ESTADOS={"VERIFICADA":"Copiada y comprobada","PENDIENTE":"Sin copiar","RESERVADA":"No incluida","CAMBIO":"Ha cambiado desde entonces"}
    INTERNOS={"COINCIDEN":"Iguales","NO_INTERPRETABLE":"No se pueden comparar","AUXILIAR":"Acompaña a otra"}
    def __init__(self,owner,op):
        super().__init__(owner)
        self.owner=owner
        self.op=op
        self.pos=0
        self.nombres=owner.galeria.nombres
        self.setWindowTitle(tr("Informe con nombres"))
        self.resize(1040,640)
        self.tabla=QTableWidget()
        self.tabla.setObjectName("tarjeta")
        self.tabla.setShowGrid(False)
        self.tabla.setWordWrap(False)
        self.tabla.setTextElideMode(Qt.ElideMiddle)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.verticalHeader().hide()
        self.tabla.verticalHeader().setDefaultSectionSize(38)
        self.tabla.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.tabla.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
        cabecera=self.tabla.horizontalHeader()
        cabecera.setSectionResizeMode(QHeaderView.Interactive)
        cabecera.setDefaultAlignment(Qt.AlignLeft|Qt.AlignVCenter)
        cabecera.setHighlightSections(False)
        cabecera.setStretchLastSection(op!="informe")
        self.anterior=simbolo(boton("",lambda:self.cargar(-100),"plano"),"atras",tr("Página anterior"))
        self.siguiente=simbolo(boton("",lambda:self.cargar(100),"plano"),"sigue",tr("Página siguiente"))
        self.paginas=etiqueta("","menor")
        self.h=etiqueta("","texto",True)
        self.tabla.cellDoubleClicked.connect(self.ver)
        montar(self,Cabecera(tr("Las últimas copias") if op=="informe" else tr("Lo que no se abrió"),(),[cierre(self)]),self.h,
            (self.tabla,1),fila(1,self.anterior,self.paginas,self.siguiente,1))
        self.cargar(0)
    def cargar(self,delta):
        self.pos=max(0,self.pos+delta)
        r=self.owner.peticion(self.op,pos=self.pos,revelar=True)
        if r is None:
            return
        self.h.setText((tr("De dónde salió cada archivo y dónde está su copia.") if self.op=="informe" else
                        tr("Archivos que no se pudieron leer o que se dejaron fuera. Siguen en su sitio."))+" "+
                       (tr("Haz doble clic en una fila para verla entera.") if r["total"] else tr("No hay ninguno.")))
        self.paginas.setText(tr("{0} – {1} de {2}",formato(self.pos+1 if r["total"] else 0),formato(self.pos+len(r["filas"])),formato(r["total"])))
        self.anterior.setEnabled(self.pos>0)
        self.siguiente.setEnabled(self.pos+100<r["total"])
        for w in (self.anterior,self.paginas,self.siguiente):
            w.setVisible(r["total"]>100)
        cab=([tr("Original"),tr("Resultado"),tr("Copia"),tr("Datos de la foto"),tr("Qué no coincide"),tr("Grupo"),tr("Temas"),tr("Copia a medias"),tr("Código")]
              if self.op=="informe" else [tr("Archivo"),tr("Motivo"),tr("Código")])
        self.tabla.setColumnCount(len(cab))
        self.tabla.setRowCount(len(r["filas"]))
        self.tabla.setHorizontalHeaderLabels(cab)
        self.filas=r["filas"]
        for i,k in enumerate(r["filas"]):
            if self.op=="informe":
                valores=[k["origen"],tr(self.ESTADOS.get(k["estado"],k["estado"])),k["destino"],tr(self.INTERNOS.get(k["internos"],k["internos"])),", ".join(tr(atributo) for atributo in k["diferencias"]),k["gid"],
                  ", ".join(self.nombres.get(j,str(j)) for j in k["etiquetas"]),k["provisional"],k["error"]]
            else:
                valores=[k["ruta"],tr(ERRORES.get(k["codigo"],"Pendiente de revisar")),k["codigo"]]
            for j,texto in enumerate(valores):
                self.tabla.setItem(i,j,QTableWidgetItem(texto))
        for i in range(len(cab)):
            self.tabla.setColumnWidth(i,(330 if i in (0,2) else 230 if i==1 else 180) if self.op=="informe" else (400,420,120)[i])
    def ver(self,i,j):
        q=QDialog(self)
        q.setWindowTitle(tr("Detalles de la ruta"))
        q.resize(600,440)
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
                lineas.append(tr("Valores de cada ruta · horas en UTC"))
                for k,rotulo in nombres.items():
                    def texto(v):
                        if k=="modo":
                            return oct(v)
                        if k=="xattr":
                            return ", ".join(sorted(mostrar(x) for x in v)) or tr("Ninguno")
                        return instante_legible(v) if k in ("atime","mtime","ctime","nacimiento") else str(v)
                    lineas.append(rotulo+tr("\nOrigen     ")+texto(a["origen"][k])+tr("\nCopia       ")+texto(a["copia"][k]))
        t.setPlainText("\n\n".join(lineas))
        montar(q,Cabecera(tr("Detalles"),(),[cierre(q)]),(t,1))
        q.exec_()

class Etiquetas(QDialog):
    """Cambiar el nombre de una carpeta o crear otra."""
    def __init__(self,owner):
        super().__init__(owner)
        self.owner=owner
        self.setWindowTitle(tr("Gestionar carpetas"))
        self.setMinimumWidth(460)
        self.d={k:n for k,n,_ in owner.galeria.res["categorias"]}
        self.lista=opciones([(nombre_categoria(k,n),k) for k,n in self.d.items()]+[(tr("+ Carpeta nueva"),0)])
        self.nuevo=campo(tr("Nombre de la carpeta"))
        self.lista.currentIndexChanged.connect(self.cargar)
        self.cargar()
        for w,nombre in ((self.lista,tr("Carpeta")),(self.nuevo,tr("Nombre"))):
            w.setFixedWidth(270)
            w.setAccessibleName(nombre)
        montar(self,Cabecera(tr("Gestionar carpetas"),[boton(tr("Cancelar"),self.reject)],[boton(tr("Guardar"),self.aplicar,"primario")]),
             lista(renglon(tr("Carpeta"),"",self.lista),renglon(tr("Nombre"),"",self.nuevo)),
             etiqueta(tr("Las carpetas que crees tú se llenan cuando mueves fotos a ellas. La IA aprende de esos ejemplos en el siguiente análisis."),"menor",True))
    def cargar(self):
        k=self.lista.currentData()
        self.nuevo.setText(nombre_categoria(k,self.d.get(k,"")))
    def aplicar(self):
        k=self.lista.currentData()
        nombre=self.nuevo.text()
        # Saving without changes must preserve the catalog's original name.
        if k in self.d and nombre==nombre_categoria(k,self.d[k]):
            nombre=self.d[k]
        if self.owner.peticion("categoria",k=k,nombre=nombre):
            self.accept()
