"""Diálogos de simulación, informes privados, personas y categorías."""
from estilo import *
from idioma import instante_legible
from conceptos import ramas_copias
from galeria import cuantas

class Rendimiento(QDialog):
    def __init__(self,owner,res):
        super().__init__(owner)
        self.setWindowTitle(tr("Coste del último análisis"))
        self.resize(620,625 if res["rendimiento"].get("resto") else 550)
        self.setMinimumWidth(590)
        t=res["rendimiento"]
        e=res.get("copia_anterior",{})
        tasa=t["bytes"]/max(.01,t["lectura"])
        texto=(tr("Muestra · ") if t["muestra"] else tr("Selección completa · "))+tr(t["perfil"])+tr("  ·  Procesos simultáneos ≤ {0}",t['procesos'])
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
        self.sub=QCheckBox()
        self.sub.setAccessibleName(tr("Usar subcarpetas"))
        self.sub.setChecked(owner.preferencias.get("subcarpetas",True))
        self.anio=QCheckBox()
        self.anio.setAccessibleName(tr("Separar por año y mes"))
        self.otra=QCheckBox(tr("Tengo otra copia de estas fotos en otro sitio"))
        self.otra.setObjectName("otraCopia")
        self.ok=boton(tr("Siguiente"),self.seguir,"primario","seguirOrden")
        self.detalles=columna(lista(
            renglon(tr("Usar subcarpetas"),tr("Animales / Perros. Sin marcar, todos los animales van juntos en Animales."),self.sub),
            renglon(tr("Separar por año y mes"),tr("Dentro de cada tema, según la fecha de la foto."),self.anio)),
            etiqueta(tr("Recuerda tener otra copia en otro sitio, por seguridad. Se mueven tus archivos de verdad. No se borra ninguno y después puedes devolverlos a donde estaban."),"ambar",True),
            self.otra,espacio=14)
        self.propio=QWidget()
        self.propio.setLayout(self.detalles)
        self.detalles.setContentsMargins(0,0,0,0)
        n=owner.galeria.res.get("ordenadas",0)
        self.vuelta=boton(tr("Deshacer la última ordenación"),self.volver,"plano","deshacerOrden")
        self.vuelta.setVisible(bool(n) and puede)
        self.setLayout(caja([etiqueta(tr("Ordenar en carpetas"),"h2"),
            lista(renglon(tr("Ordenar esta misma carpeta"),tr("Mueve cada foto y cada vídeo a la carpeta de su tema. No ocupa más espacio.") if puede else
                          tr(ERRORES["ORDEN_SITIO"]),None,"",self.aqui),
                  renglon(tr("Crear copias ordenadas en otra carpeta"),tr("Tus fotos se quedan como están. Hace falta espacio libre."),None,"",self.fuera)),
            self.propio,1,fila(boton(tr("Cancelar"),self.reject),self.vuelta,1,self.ok)],margen=24,espacio=16))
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
        self.resize(620,620)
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
        carpetas=QListWidget()
        for k,v in sorted(d["arbol"].items()):
            carpetas.addItem(f"{k.replace('/',' / ')}   ·   {formato(v)}")
        self.ok=boton(tr("Mover {0} archivos",formato(c["mover"])) if c["mover"]!=1 else tr("Mover 1 archivo"),self.iniciar,"primario","moverYa")
        self.ok.setEnabled(c["mover"]>0)
        self.setLayout(caja([etiqueta(tr("Así quedará tu carpeta"),"h2"),
            etiqueta((tr("Todavía no se ha movido nada. {0} archivos ya están en su sitio.",formato(c["quietos"])) if c["quietos"]>1 else
                      tr("Todavía no se ha movido nada.")) if c["mover"] else
                     tr("Todo está ya en su sitio. No hay nada que mover."),"texto",True),
            (carpetas,1),etiqueta("\n".join(notas),"menor",True),
            fila(boton(tr("Cancelar"),self.reject),1,self.ok)],margen=24,espacio=14))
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
        self.sub=QCheckBox()
        self.sub.setAccessibleName(tr("Usar subcarpetas"))
        self.sub.setChecked(owner.preferencias.get("subcarpetas",True))
        self.anio=QCheckBox()
        self.anio.setAccessibleName(tr("Separar por año y mes"))
        self.ok=boton(tr("Siguiente"),self.simular,"primario")
        self.destino.textChanged.connect(self.validar_destino)
        self.validar_destino()
        r=owner.galeria.res
        self.setLayout(caja([fila(etiqueta(tr("Crear copias ordenadas"),"h2"),1,etiqueta(tr("Paso 1 de 2"),"menor")),
            etiqueta(tr("Se crea una carpeta nueva con tus fotos por temas. Los originales no se mueven, no se cambian y no se borran."),"texto",True),
            lista(renglon(tr("Guardar en"),self.destino,boton(tr("Elegir…"),self.elegir,nombre="copias"),"carpeta"),
                  renglon(tr("Usar subcarpetas"),tr("Animales / Perros. Sin marcar, todos los animales van juntos en Animales."),self.sub),
                  renglon(tr("Separar por año y mes"),tr("Dentro de cada tema, según la fecha de la foto."),self.anio)),
            etiqueta(tr("Las {0} copias repetidas irán a «{1}» y en cada tema quedará una sola. Si algún día quieres liberar espacio, bastará con borrar esa carpeta.",
                formato(r["adicionales"]),ramas_copias(en_ingles())[2]),"texto",True) if r["adicionales"] else None,
            1,fila(boton(tr("Cancelar"),self.reject),1,self.ok)],margen=24,espacio=16))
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
        self.resize(680,640)
        c=d["cuentas"]
        n=lambda k:formato(c.get(k,0))
        resumen=tr("{0} en su tema   ·   {1} repetidas apartadas   ·   {2} archivos auxiliares",n("principales"),n("adicionales"),n("aux"))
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
        self.permiso=QCheckBox(tr("Copiar también los documentos y el contenido sensible · {0}",n("privadas")))
        self.permiso.setVisible(bool(d["privados"]))
        self.permiso.toggled.connect(self.refrescar)
        self.lista=QListWidget()
        self.lista.setMinimumHeight(96)
        self.arbol=boton(tr("Ver todo"),self.abrir_arbol)
        self.arbol.setEnabled(bool(d["arbol"]))
        for k,v in sorted(d["arbol"].items()):
            self.lista.addItem(f"{k}   ·   {formato(v)}")
        self.bytes=etiqueta("","h3",True)
        self.cabe=etiqueta("","verde")
        self.crear=boton(tr("Crear copias"),self.iniciar,"primario")
        self.sin=boton(tr("Seguir sin ellos"),self.excluir)
        self.setLayout(caja([fila(etiqueta(tr("Revisar las copias"),"h2"),1,etiqueta(tr("Paso 2 de 2"),"menor")),
             etiqueta(tr("Comprobado sin escribir nada."),"texto"),self.continuar,
             lista(renglon(tr("Guardar en"),self.ruta,None,"carpeta"),
                   renglon(resumen,tr("Cada copia se compara byte a byte con su original."),None,"copias"),
                   renglon(self.bytes,self.cabe,None,"hecho")),
             fila(etiqueta(tr("Carpetas que se crearán"),"h3"),1,self.arbol),(self.lista,1),
             etiqueta("\n".join(notas),"ambar",True) if notas else None,self.privado,self.permiso,
             fila(boton(tr("Cancelar"),self.reject),1,self.sin,self.crear)],margen=24,espacio=13))
        self.refrescar()
    def abrir_arbol(self):
        v=QDialog(self)
        v.setWindowTitle(tr("Carpetas que se crearán"))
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
        ant=simbolo(boton("",lambda:ver(pos-120),"plano"),"atras",tr("Página anterior"))
        sig=simbolo(boton("",lambda:ver(pos+120),"plano"),"sigue",tr("Página siguiente"))
        v.setLayout(caja([etiqueta(tr("Carpetas que se crearán"),"h2"),
            etiqueta(tr("Los nombres se conservan al copiar. Aquí se muestra solo su identificador."),"menor",True),
            l,fila(ant,cuenta,sig,1,boton(tr("Volver"),v.accept,"primario"))],margen=24))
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
    def __init__(self,owner,op):
        super().__init__(owner)
        self.owner=owner
        self.op=op
        self.pos=0
        self.nombres=owner.galeria.nombres
        self.setWindowTitle(tr("Informe con nombres"))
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
                        if self.op=="informe" else tr("Archivos que no se pudieron leer o que se dejaron fuera. "))+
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
        q.setLayout(caja([t,fila(1,boton(tr("Volver"),q.accept))],margen=18))
        q.exec_()

class Etiquetas(QDialog):
    def __init__(self,owner):
        super().__init__(owner)
        self.owner=owner
        self.setWindowTitle(tr("Gestionar carpetas"))
        self.setMinimumWidth(460)
        self.d={k:(n,u) for k,n,u in owner.galeria.res["categorias"]}
        self.lista=opciones([(nombre_categoria(k,n),k) for k,(n,_) in self.d.items()]+[(tr("+ Carpeta nueva"),0)])
        self.nuevo=campo(tr("Nombre de la carpeta"))
        self.umbral=QDoubleSpinBox()
        self.umbral.setDecimals(2)
        self.umbral.setSingleStep(.04)
        self.umbral.setRange(.32,.96)
        self.lista.currentIndexChanged.connect(self.cargar)
        self.cargar()
        self.setLayout(caja([etiqueta(tr("Gestionar carpetas"),"h2"),self.lista,self.nuevo,
             fila(etiqueta(tr("Seguridad mínima de la IA")),self.umbral),
             etiqueta(tr("Con un valor más alto acierta más y deja más fotos en Por revisar."),"menor",True),
             etiqueta(tr("Las carpetas que crees tú se llenan cuando mueves fotos a ellas. La IA aprende de esos ejemplos en el siguiente análisis."),"cuidado",True),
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
        self.nombre.setMinimumWidth(200)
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
            etiqueta(tr("Los grupos son sugerencias. Solo tú puedes confirmar la identidad y el parentesco."),"menor",True),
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
        g.camino=[("inicio",)]
        g.colocar(g.sitio(filtros=dict(persona=self.filas[i]["p"])))
        self.accept()
