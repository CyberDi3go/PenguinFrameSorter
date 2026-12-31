"""Penguin Frame Sorter, interfaz nativa. No usa WebEngine, red, portales, shell ni miniaturas del escritorio."""
import sys
import os
from base import B,vigencia,comprobar
from estilo import *
from base import recinto
from seleccion import Portada,Alcance,Selector
from explorar import EntradaIA,ResultadosIA
from galeria import Galeria,VISTAS
from dialogos import Copias,Simulacion,Informe,Etiquetas,Personas,Medicion,Rendimiento

class Trabajo(QWidget):
    def __init__(self,owner):
        super().__init__()
        self.owner=owner
        self.titulo=etiqueta(tr("Procesando la colección"),"h1")
        self.fase=etiqueta(tr("Iniciando motores…"),"h2")
        self.texto=etiqueta("","texto",True)
        self.metrica=etiqueta("","texto",True)
        self.progreso=QProgressBar()
        self.progreso.setTextVisible(False)
        self.pausa=boton(tr("Pausar"),self.pausar)
        self.pausado=False
        self.cancelar=boton(tr("Cancelar"),self.parar)
        self.contadores=[etiqueta("0","numero") for _ in range(3)]
        self.incidencia=etiqueta(tr("No se crean vistas previas hasta completar la comprobación de privacidad."),"cuidado",True)
        self.volver=boton(tr("Volver"),self.regresar,"primario")
        valores=fila(*[(panel(etiqueta(t,"ceja"),v,margen=16),1) for t,v in zip(
            [tr("RUTAS"),tr("CONTENIDO LEÍDO"),tr("INCIDENCIAS")],self.contadores)])
        self.parciales=boton(tr("Ver recuentos"),self.recuentos,"liga")
        self.setLayout(columna(1,etiqueta(tr("PROCESO LOCAL"),"verde"),self.titulo,
            panel(fila(self.fase,1,self.parciales),self.progreso,self.texto,margen=25,espacio=16),
            valores,self.metrica,self.incidencia,fila(self.cancelar,1,self.pausa,self.volver),2,espacio=17))
    def recuentos(self):
        r=self.owner.peticion("resumen")
        if r:
            mensaje(self,tr("Recuento parcial"),tr("Rutas inventariadas  ")+formato(r["totales"])+tr("\nMedios  ")+formato(r["rutas"])+
                    tr("\nContenidos  ")+formato(r["principales"])+tr("\nAdicionales  ")+formato(r["adicionales"])+
                    tr("\nSeguimos comprobando la privacidad. El recuento puede variar."))
    def reiniciar(self):
        self.pausado=False
        self.pausa.show()
        self.cancelar.show()
        self.volver.hide()
        self.pausa.setText(tr("Pausar"))
        self.fase.setText(tr("Preparando…"))
        self.progreso.setRange(0,0)
        self.titulo.setText(tr("Procesando en tu equipo"))
        self.texto.setText(tr("Se está verificando el entorno."))
        self.incidencia.setText(tr("Las previsualizaciones se muestran una vez comprobada la privacidad."))
    def cargar(self,a):
        p=a["progreso"]
        self.pausado=a["pausa"]
        self.pausa.setText(tr("Reanudar") if self.pausado else tr("Pausar"))
        self.titulo.setText(tr({"analisis":"Analizando la colección","simulacion":"Calculando espacio y conflictos",
                             "exportacion":"Copiando y verificando"}.get(a["operacion"],"Procesando")))
        self.fase.setText((tr("En pausa  ·  ") if self.pausado else "")+tr(p["fase"]))
        if p["total"]:
            self.progreso.setRange(0,p["total"])
            self.progreso.setValue(p["hechos"])
        else:
            self.progreso.setRange(0,0 if a["trabajando"] else 1)
        self.contadores[0].setText(formato(p["rutas"] or p["hechos"]))
        self.contadores[1].setText(bytes_humanos(p["bytes"]+p["en_copia"]))
        self.contadores[2].setText(formato(p["incidencias"]))
        self.texto.setText(formato(p["hechos"])+(tr(" de ")+formato(p["total"]) if p["total"] else "")+
            tr("  ·  {0} elementos/s  ·  Restante de esta fase  ",f"{p['velocidad']:.1f}")+tiempo(p["eta"]))
        motor=a["motor"].get("acelerador","CPU")
        etiqueta_motor={"VULKAN":"Vulkan AMD · "+bytes_humanos(a["motor"].get("vram",0))+tr(" reservados"),
                        "CPU_RESPALDO":tr("CPU · aceleración no disponible")}.get(motor,"CPU")
        if a["motor"] and not a["motor"].get("clip"):
            etiqueta_motor=tr("Clasificación visual inactiva")
        self.owner.conexion.setText(tr("●   Solo local   ·   ")+("GPU" if motor=="VULKAN" else "CPU"))
        tasa="  ·  "+bytes_humanos(p["tasa"])+"/s" if p.get("tasa") else ""
        cabecera=tr("Solo en memoria  ") if self.owner.memoria else tr("Catálogo  ")
        self.metrica.setText(cabecera+bytes_humanos(p["tam_catalogo"])+tr("   ·   Libres  ")+bytes_humanos(p["libres"])+
          tr("   ·   Pico del catálogo  ")+bytes_humanos(p["rss_catalogo"]*1024)+
          tr("   ·   Pico de análisis  ")+bytes_humanos(max(p["rss"],a["motor"].get("rss",0))*1024)+
          tr("\nLectura  ")+tiempo(p["lectura"])+tr("   ·   Fotos  ")+tiempo(p["ia"])+tr("   ·   Vídeo  ")+tiempo(p["video"])+
          tr("   ·   Verificación y copia  ")+tiempo(p["verificacion"])+
          "\n"+etiqueta_motor+(tr("   ·   Lectura media")+tasa if tasa else ""))
        if a["operacion"]=="exportacion":
            self.incidencia.setText(tr("Una interrupción conserva las salidas verificadas. Los provisionales permanecen marcados como incompletos."))
        if not a["trabajando"]:
            self.pausa.hide()
            self.cancelar.hide()
            self.volver.show()
    def pausar(self):
        a=self.owner.peticion("pausa",valor=not self.pausado)
        if a:
            self.cargar(a)
    def parar(self):
        texto=(tr("El progreso de la sesión permanece en memoria hasta que cierres o cambies de origen.") if self.owner.memoria
               else tr("Se conserva el progreso confirmado y todas las copias ya creadas."))
        if confirmar(self,tr("Cancelar operación"),texto,tr("Detener")):
            self.fase.setText(tr("Deteniendo la operación y cerrando lectores…"))
            self.owner.peticion("cancelar")
    def regresar(self):
        if self.owner.disponible:
            self.owner.ir("Biblioteca")
        else:
            self.owner.ir("Selección")

class Ventana(QMainWindow):
    def __init__(self,sock):
        super().__init__()
        self.setWindowTitle(tr("Penguin Frame Sorter  ·  Archivo local"))
        self.info={}
        self.bus=Puente(sock)
        for tecla,paso in (("Ctrl++",1),("Ctrl+=",1),("Ctrl+-",-1),("Ctrl+0",0)):
            QShortcut(QKeySequence(tecla),self,activated=lambda paso=paso:self.ampliar(paso)).setAutoRepeat(False)
        self.origen=self.trabajo=self.destino=""
        self.disponible=self.trabajando=self.resumen_listo=False
        self.menu_activo=False
        self.memoria=False
        self.buscar=False
        self.turno=0
        self.cerrando=False
        self.timer=QTimer(self)
        self.timer.setInterval(460)
        self.timer.timeout.connect(self.consultar)
        self.pidiendo=False
        self.setMinimumSize(*MINIMO)
        self.resize(1340,855)
        self.construir()
        self.bus.pedir("inicio",self.inicial)

    def construir(self):
        self.setWindowTitle(tr("Penguin Frame Sorter  ·  Archivo local"))
        lateral=QFrame()
        lateral.setObjectName("rail")
        lateral.setFixedWidth(220)
        self.marca=marca=QLabel()
        logo=etiqueta("Penguin\nFrame Sorter","h1")
        logo.setStyleSheet("font-size:17px;letter-spacing:-.3px;")
        self.bts={}
        self.nav=QButtonGroup(lateral)
        self.nav.setExclusive(True)
        def seccion(s,icono):
            b=boton(icono+"    "+tr(s),lambda:self.ir(s),"nav")
            if s in ("No se pudo analizar","Similares y ráfagas"):
                b.setStyleSheet("font-size:12px;padding-left:8px;padding-right:2px;")
            b.setCheckable(True)
            self.nav.addButton(b)
            self.bts[s]=b
            return b
        self.conexion=etiqueta(tr("●  Iniciando"),"menor")
        items=[fila(marca,logo,1,espacio=12),linea(),etiqueta(tr("COLECCIÓN"),"ceja"),
               seccion("Selección","▤"),seccion("Buscar con IA","◉"),
               seccion("Biblioteca","▦"),seccion("Repetidas","▣"),
               seccion("Similares y ráfagas","◈"),seccion("Todas las rutas","≡"),
               linea(),etiqueta(tr("REVISIÓN"),"ceja"),seccion("Revisión privada","▧"),
               seccion("Por revisar","◷"),seccion("Sin clasificar","○"),seccion("No se pudo analizar","△"),
               seccion("Conservadas","✓"),seccion("Apartadas","−"),1]
        nav=panel(*items,estilo="",margen=0,espacio=4)
        scroll=QScrollArea()
        scroll.setWidget(nav)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.configurar=boton(tr("⚙   Opciones"),self.opciones,"nav")
        self.idioma=boton("Español" if en_ingles() else "English",self.cambiar_idioma,"preferencia")
        self.tema=boton("",self.cambiar_tema,"preferencia")
        self.rotular_tema()
        self.menor=boton("A−",lambda:self.ampliar(-1),"preferencia")
        self.mayor=boton("A+",lambda:self.ampliar(1),"preferencia")
        self.tam=etiqueta("","menor")
        self.tam.setAlignment(Qt.AlignCenter)
        self.menor.setAccessibleName(tr("Reducir el tamaño de la interfaz"))
        self.mayor.setAccessibleName(tr("Ampliar la interfaz"))
        self.menor.setToolTip(self.menor.accessibleName()+"  ·  Ctrl+−")
        self.mayor.setToolTip(self.mayor.accessibleName()+"  ·  Ctrl++")
        self.medida=None
        self.rotular_tamano()
        lateral.setLayout(caja([(scroll,1),fila((self.menor,1),(self.tam,1),(self.mayor,1),espacio=6),
            fila((self.idioma,1),(self.tema,1),espacio=6),linea(),
            self.configurar,self.conexion,etiqueta(tr("1.0.1   ·   Sin conexión") if recinto.FLATPAK else tr("1.0-dev   ·   Validación"),"menor")],margen=15,espacio=8))
        self.ubicacion=etiqueta(tr("Archivo local"),"h3")
        self.ubicacion.setMinimumWidth(75)
        self.ubicacion.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        self.priv=etiqueta(tr("●  Verificando"),"sello")
        self.expo=boton(tr("Exportar copias"),self.exportar,"primario","exportar")
        self.reportes=boton(tr("Informes"),self.informes,nombre="informes")
        self.reportes.setToolTip(tr("Resumen local (.txt)")+"  ·  Ctrl+I")
        QShortcut(QKeySequence("Ctrl+I"),self.reportes,activated=self.resumen_local).setAutoRepeat(False)
        self.ajustes=boton(tr("Etiquetas"),self.etiquetas)
        self.personas=boton(tr("Personas"),self.personas_ui)
        self.ayuda=boton(tr("Guía"),self.guia)
        banda=panel(fila((self.ubicacion,1),self.priv,self.ayuda,self.personas,self.ajustes,self.reportes,self.expo),
                  estilo="banda",margen=13)
        self.stack=QStackedWidget()
        self.portada=Portada(self)
        self.alcance=Alcance(self)
        self.galeria=Galeria(self)
        self.proceso=Trabajo(self)
        self.entrada=EntradaIA(self)
        self.visual=ResultadosIA(self)
        for w in (self.portada,self.alcance,self.galeria,self.proceso,self.entrada,self.visual):
            if w in (self.portada,self.alcance,self.entrada):
                v=QScrollArea()
                v.setWidgetResizable(True)
                v.setWidget(w)
                self.stack.addWidget(v)
            else:
                self.stack.addWidget(w)
        derecha=QWidget()
        espacio=QWidget()
        espacio.setLayout(caja([(self.stack,1)],margen=21))
        derecha.setLayout(columna(banda,(espacio,1),espacio=0))
        w=QWidget()
        w.setLayout(fila(lateral,(derecha,1),espacio=0))
        self.setCentralWidget(w)
        self.bts["Selección"].setChecked(True)
        self.navegacion()

    def event(self,ev):
        # Otra pantalla u otra escala del escritorio con la ventana abierta.
        if ev.type() in (QEvent.Move,QEvent.Resize,QEvent.WindowActivate,QEvent.UpdateRequest) and hasattr(self,"medida"):
            self.rotular_tamano()
        return super().event(ev)

    def rotular_tamano(self):
        k,todos=tamano(self.screen()),tamanos(self.screen())
        if (k,todos)==self.medida:
            return
        self.medida=(k,todos)
        self.marca.setPixmap(icono_pfsorter(42,k/100))
        self.tam.setText(f"{k} %")
        self.menor.setEnabled(k>todos[0])
        self.mayor.setEnabled(k<todos[-1])

    def ampliar(self,paso):
        """Cambiar el tamaño de toda la interfaz. Con 0 vuelve al 100 %."""
        k,todos=tamano(self.screen()),tamanos(self.screen())
        nuevo=100 if not paso else next((z for z in (todos if paso>0 else reversed(todos))
                                         if (z-k)*paso>0),k)
        if nuevo==k or self.cerrando or QApplication.activeModalWidget():
            return
        cambiar_tamano(self,nuevo)
        self.rotular_tamano()

    def rotular_tema(self):
        self.tema.setText("◐  "+tr("Oscuro") if tema_claro() else "☀  "+tr("Claro"))
        self.tema.setToolTip(tr("Usar el tema oscuro") if tema_claro() else tr("Usar el tema claro"))
        self.tema.setAccessibleName(self.tema.toolTip())

    def cambiar_tema(self):
        aplicar_tema(not tema_claro())
        self.rotular_tema()
        self.galeria.lista.viewport().update()

    def cambiar_idioma(self):
        # Rebuild only the idle, pre-collection screen. The supervisor, IPC
        # connection, privacy checks and model selection stay in place.
        if self.origen or self.trabajando or self.cerrando:
            return
        if self.portada.clave.displayText():
            mensaje(self,"English · Español",tr("Borra la contraseña antes de cambiar de idioma."))
            return
        anterior=self.portada
        entrada=self.entrada
        buscando=self.stack.currentIndex()==4
        vieja=self.takeCentralWidget()
        vieja.hide()
        elegir_idioma("es" if en_ingles() else "en")
        self.construir()
        if self.info:
            self.inicial(self.info)
        for campo in ("origen","trabajo"):
            getattr(self.portada,campo).setText(getattr(anterior,campo).text())
        for opcion in ("asegurar","ram","solo"):
            getattr(self.portada,opcion).setChecked(getattr(anterior,opcion).isChecked())
        self.portada.validar()
        if buscando:
            self.entrada.origen.setText(entrada.origen.text())
            self.entrada.frase.setText(entrada.frase.text())
            self.entrada.solo.setChecked(entrada.solo.isChecked())
            self.entrada.fijar(entrada.heredar)
            self.ir("Buscar con IA")
        vieja.deleteLater()
        self.idioma.setFocus()

    def inicial(self,a):
        if a.get("error"):
            self.fallo(a["error"])
            return
        self.info=a
        if a.get("carpetas_fp"):
            origen,catalogo,self.destino=a["carpetas_fp"]
            self.portada.origen.setText(origen)
            self.portada.trabajo.setText(catalogo)
        self.portada.cargar(a)
        self.entrada.cargar(a)
        self.priv.setText(tr("●  Red bloqueada"))
        self.conexion.setText(tr("●   Solo local   ·   CPU"))
        self.conexion.setObjectName("conexion")
        self.conexion.style().polish(self.conexion)
        self.configurar.setEnabled(True)

    def fallo(self,c):
        if c in REVOCAR_VISTA:
            if self.buscar:
                self.visual.vaciar()
                self.timer.stop()
                self.turno+=1
                self.pidiendo=self.trabajando=False
                self.stack.setCurrentIndex(1)
            elif self.disponible and self.stack.currentIndex()==2:
                self.stack.setCurrentIndex(1)
                self.bts["Selección"].setChecked(True)
            self.invalidar()
        dialogo_error(self,c)

    def peticion(self,op,**kw):
        try:
            return self.bus.ahora(op,**kw)
        except Fallo as e:
            self.fallo(e.codigo)
            return None

    def navegacion(self):
        for k,b in self.bts.items():
            b.setEnabled(not self.trabajando and (k=="Buscar con IA" or not self.buscar and
                         (k=="Selección" or self.disponible)))
        self.reportes.setVisible((self.disponible or self.resumen_listo) and not self.trabajando)
        for b in (self.expo,self.ajustes,self.personas):
            b.setVisible(self.disponible and not self.trabajando and not (b is self.expo and self.memoria))
        self.configurar.setEnabled(bool(self.info) and not self.trabajando)
        self.idioma.setEnabled(not self.origen and not self.trabajando)
        self.idioma.setToolTip(tr("Elige el idioma antes de abrir una colección.") if not self.origen else
            tr("Para cambiar el idioma, vuelve a Selección y pulsa Cambiar origen."))
    def elegir(self,campo,titulo,indice=0,sobre=None):
        if self.info.get("elegible"):
            # The desktop shows its own window. Only the folder chosen there
            # becomes available, and the source stays read-only for every role.
            self.eligiendo=True
            try:
                r=self.peticion("elegir",i=indice,ingles=en_ingles(),ventana=int((sobre or self).winId()))
            finally:
                self.eligiendo=False
            if r is None or r.get("cancelado"):
                return
            a=r if indice else self.peticion("inicio")
            if a is not None:
                self.info.update(a)
                self.carpetas_nuevas(indice)
            return
        if self.info.get("carpetas_fp"):
            mensaje(self,tr("Carpetas de Flatpak"),tr("Tu escritorio no ofrece la ventana para elegir carpetas. Instala xdg-desktop-portal y vuelve a abrir la aplicación, o autoriza las carpetas a mano.\n\n1. Cierra la aplicación. En los permisos de Flatpak de tu escritorio, concede solo la ruta completa de la copia de trabajo en lectura. Por ejemplo, ~/Fotos:ro. Nunca concedas toda tu carpeta personal.\n\n2. Para guardar el catálogo, añade una carpeta independiente llamada Catalogos con escritura. Solo para exportar, añade otra llamada Copias. Usa carpetas privadas y vacías fuera del origen.\n\n3. Vuelve a abrir la aplicación y comprueba las rutas. Retira los permisos en el escritorio al terminar. Para usarlos una sola vez, consulta FLATPAK.md."))
            return
        d=Selector(self,titulo,campo.text() or self.info.get("inicio","/"))
        if d.exec_():
            campo.setText(d.actual)
    def carpetas_nuevas(self,indice):
        origen,catalogo,self.destino=self.info["carpetas_fp"]
        if indice:
            return
        self.portada.origen.setText(origen)
        self.portada.trabajo.setText("" if self.portada.ram.isChecked() else catalogo)
        self.entrada.origen.setText(origen)
        self.portada.situacion()
        self.portada.validar()
        self.entrada.validar()

    def nuevo(self,para_buscar=False):
        buscaba=self.buscar
        if buscaba and self.trabajando and not confirmar(self,tr("Cerrar búsqueda"),
                tr("Se detendrá la búsqueda y se descartarán los resultados en memoria."),tr("Cerrar")):
            return False
        if not buscaba and not para_buscar and self.memoria and not confirmar(self,tr("Cerrar la sesión en memoria"),
                tr("Perderás el perfil, las decisiones y el progreso de esta sesión."),tr("Cambiar origen")):
            return False
        self.turno+=1
        self.pidiendo=False
        self.timer.stop()
        if self.peticion("nuevo") is None:
            return False
        self.trabajando=False
        self.visual.vaciar()
        self.entrada.vaciar()
        self.alcance.frase.setText("")
        self.buscar=False
        self.memoria=False
        self.priv.setText(tr("●  Red bloqueada"))
        self.origen=self.trabajo=""
        self.invalidar()
        self.portada.solo.setChecked(False)
        self.portada.origen.clear()
        self.portada.trabajo.clear()
        self.portada.clave.clear()
        if self.info.get("carpetas_fp"):
            origen,catalogo,self.destino=self.info["carpetas_fp"]
            self.portada.origen.setText(origen)
            if not self.portada.ram.isChecked():
                self.portada.trabajo.setText(catalogo)
        self.alcance.arbol.clear()
        self.alcance.filtro.clear()
        self.alcance.excluidas.clear()
        self.alcance.raices.clear()
        self.alcance.pendientes.clear()
        self.alcance.ambito=""
        self.alcance.base=""
        self.alcance.etiqueta.clear()
        self.stack.setCurrentIndex(0)
        self.ubicacion.setText(tr("Archivo local"))
        self.bts["Selección"].setChecked(True)
        if buscaba:
            self.ir("Buscar con IA")
        return True
    def invalidar(self):
        self.resumen_listo=False
        self.galeria.descartar_perfil()
        self.disponible=False
        self.navegacion()
    def abierto(self,r,buscar=False):
        self.buscar=buscar
        self.menu_activo=True
        self.memoria=r["memoria"]
        self.priv.setText(tr("●  Solo RAM · Sin red") if self.memoria else tr("●  Red bloqueada"))
        self.origen=(self.entrada if buscar else self.portada).origen.text().rstrip("/")
        self.trabajo="" if buscar else self.portada.trabajo.text().rstrip("/")
        self.ubicacion.setText("▸   "+mostrar(self.origen.rsplit("/",1)[-1]))
        self.alcance.cargar(r)
        self.stack.setCurrentIndex(1)
        self.navegacion()
    def ir(self,vista):
        if self.trabajando:
            return
        if vista=="Buscar con IA":
            if self.buscar:
                return
            if self.origen:
                if self.alcance.pendientes:
                    self.bts["Selección"].setChecked(True)
                    self.fallo("REVISAR_RAICES")
                    return
                origen,ramas=self.origen,sorted(self.alcance.raices)
                sello=self.alcance.ambito
                cambio=self.alcance.cambio
                if not confirmar(self,tr("Buscar con IA"),
                    tr("Se cerrará la colección actual. Se conservarán el origen y las exclusiones para revisarlos. Las decisiones de una sesión solo en memoria se perderán."),
                    tr("Continuar")) or not self.nuevo(True):
                    if self.stack.currentIndex()==2:
                        self.bts[self.galeria.vista_actual].setChecked(True)
                    else:
                        self.bts["Selección"].setChecked(True)
                    return
                self.entrada.origen.setText(origen)
                self.entrada.fijar((origen,ramas,sello,cambio))
            if not self.entrada.origen.text():
                self.entrada.origen.setText(self.portada.origen.text())
            self.portada.clave.setText("")
            self.bts[vista].setChecked(True)
            self.stack.setCurrentIndex(4)
            self.entrada.validar()
            self.entrada.frase.setFocus()
            return
        self.bts[vista].setChecked(True)
        if vista=="Selección":
            self.entrada.vaciar()
            self.galeria.vaciar()
            self.stack.setCurrentIndex(1 if self.origen else 0)
        elif self.disponible:
            self.stack.setCurrentIndex(2)
            self.galeria.cargar(vista)

    def ejecutar(self,op,**kw):
        self.resumen_listo=False
        self.trabajando=True
        self.turno+=1
        self.timer.stop()
        self.proceso.reiniciar()
        if op=="iniciar":
            self.galeria.descartar_perfil()
            self.disponible=False
        else:
            self.galeria.vaciar()
        self.navegacion()
        if self.buscar:
            self.visual.preparar(kw["frase"])
            self.alcance.frase.setText("")
            self.stack.setCurrentIndex(5)
        else:
            self.stack.setCurrentIndex(3)
        self.enviar_estado(op,**kw)

    def editar_busqueda(self):
        self.resumen_listo=False
        self.timer.stop()
        self.turno+=1
        self.pidiendo=False
        texto=self.visual.frase.text()
        self.visual.vaciar()
        self.fin()
        self.stack.setCurrentIndex(1)
        self.alcance.frase.setText(texto)
        self.alcance.aplicar(self.alcance.raices)

    def enviar_estado(self,op,**kw):
        turno=self.turno
        self.bus.pedir(op,lambda a:self.recibir(a) if turno==self.turno else None,**kw)

    def consultar(self):
        if self.pidiendo or not self.trabajando:
            return
        self.pidiendo=True
        self.enviar_estado("estado")

    def recibir(self,a):
        self.pidiendo=False
        if self.cerrando:
            return
        self.resumen_listo=bool(a.get("progreso") and not a.get("trabajando",True))
        if self.buscar:
            error=a.get("error") or a.get("progreso",{}).get("error_fase")
            if error or not a.get("busqueda"):
                self.fin()
                self.visual.vaciar()
                self.stack.setCurrentIndex(1)
                if error:
                    self.fallo(error)
                return
            self.visual.cargar(a)
            return
        if a.get("error"):
            self.fin()
            self.fallo(a["error"])
            self.proceso.regresar()
            return
        self.proceso.cargar(a)
        if a["trabajando"]:
            self.timer.start()
            return
        self.fin()
        p=a["progreso"]
        if p["error_fase"]:
            self.proceso.incidencia.setText(tr(ERRORES.get(p["error_fase"],"Operación incompleta.")))
            self.fallo(p["error_fase"])
            return
        if p["fase"]=="Cancelado":
            self.proceso.incidencia.setText(tr("Se conservó lo confirmado. Puedes retomar la tarea al volver al perfil."))
            return
        self.disponible=a["listo"]
        self.alcance.modo.model().item(2).setEnabled(True)
        self.navegacion()
        if self.disponible:
            self.resultados("Biblioteca")
        if a["operacion"]=="simulacion" and a["simulacion"]:
            Simulacion(self,a["simulacion"]).exec_()
        elif a["operacion"]=="exportacion" and a["informe"]:
            r=a["informe"]
            titulo=tr("Contenido verificado") if r["estado"]=="COMPLETO" else tr("Exportación incompleta")
            mensaje(self,titulo,tr("{0} medios y {1} auxiliares verificados byte a byte y por SHA-256.\n\n{2} pendientes · {3} sin campos interpretables · {4} con diferencias de atributos.\n\nProvisionales de intentos anteriores sin validar y sin borrar · {5}\nCarpeta {6}\nConsulta el informe privado para ver las rutas y las diferencias.",r['medios'], r['aux'], r['pendientes'], r['internos'], r['limitaciones'], r['provisionales'], r['carpeta']))
    def fin(self):
        self.timer.stop()
        self.trabajando=False
        self.navegacion()
    def resultados(self,vista=None):
        d=self.peticion("resumen")
        if d is None:
            return
        self.galeria.actualizar_resumen(d)
        self.stack.setCurrentIndex(2)
        if vista:
            self.bts[vista].setChecked(True)
        self.galeria.cargar(vista)
        if vista and d["pos"] and d["pos"]<self.galeria.total:
            self.galeria.pos=d["pos"]//self.galeria.pag*self.galeria.pag
            self.galeria.cargar()
            self.galeria.lista.setCurrentRow(d["pos"]%self.galeria.pag)

    def exportar(self):
        if self.memoria:
            mensaje(self,tr("Solo en memoria"),tr(ERRORES["SOLO_RAM"]))
            return
        if self.galeria.res.get("muestra"):
            mensaje(self,tr("Muestra parcial"),tr("Selecciona toda la colección y termina el análisis para simular una exportación completa."))
            return
        Copias(self).exec_()
    def etiquetas(self):
        if Etiquetas(self).exec_():
            self.resultados()
    def personas_ui(self):
        if not self.galeria.res.get("personas"):
            mensaje(self,tr("Sin grupos de personas"),tr("Activa «Agrupar rostros» en Selección. Se omiten contenidos privados, documentos y caras que no se detecten con suficiente evidencia."))
            return
        if Personas(self).exec_():
            self.resultados()
    def resumen_local(self):
        if self.trabajando or not self.reportes.isVisible():
            return
        a=self.peticion("cifras",ingles=en_ingles())
        if a is None:
            return
        d=QDialog(self)
        d.setWindowTitle(tr("Resumen local"))
        d.resize(590,545)
        texto=etiqueta(a["texto"],"texto",True)
        texto.setTextInteractionFlags(Qt.NoTextInteraction)
        texto.setMargin(14)
        area=QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(texto)
        permiso=bool(recinto.FLATPAK and self.info.get("montadas_fp") and self.info["montadas_fp"][1])
        def guardar():
            d.accept()
            r=self.peticion("guardar_cifras")
            if r is not None:
                mensaje(self,tr("Resumen guardado"),tr("Revisa el texto antes de compartirlo. Se ha creado un archivo nuevo.\n\n{0}",mostrar(self.info["carpetas_fp"][1])+"/Informes PenguinFrameSorter/"+r["archivo"]))
        crear=boton(tr("Guardar .txt"),guardar,"primario","guardarResumen")
        crear.setEnabled(permiso)
        cerrar=boton(tr("Cerrar"),d.reject)
        aviso=(tr("Se guardará solo este texto en la carpeta del catálogo. El archivo permanecerá al cerrar la aplicación.")
               if permiso else tr("Solo vista previa. Para guardar, abre el Flatpak con una carpeta privada Catalogos autorizada. Puedes mantener el perfil en memoria."))
        d.setLayout(caja([etiqueta(tr("Resumen local"),"h2"),
            etiqueta(tr("Sin nombres, rutas, temas ni texto reconocido. Los intervalos revelan cifras aproximadas. El programa no envía el informe."),"texto",True),
            (area,1),etiqueta(aviso,"menor",True),fila(1,cerrar,crear)],margen=19,espacio=12))
        cerrar.setFocus()
        d.exec_()

    def informes(self):
        if self.buscar or not self.disponible:
            self.resumen_local()
            return
        r=self.galeria.res
        d=QDialog(self)
        d.setWindowTitle(tr("Informes del catálogo"))
        d.setMinimumWidth(490)
        def abrir(op):
            if op=="medicion":
                a=self.peticion("medicion")
                if a:
                    Medicion(self,a).exec_()
                return
            if confirmar(self,tr("Informe privado"),tr("Se mostrarán nombres, rutas y detalles de verificación. Comprueba que tu pantalla es privada."),tr("Ver informe")):
                Informe(self,op).exec_()
        detalle_destino=boton(tr("Destino y verificación de cada ruta"),lambda:abrir("informe"))
        detalle_destino.setVisible(not self.memoria)
        d.setLayout(caja([etiqueta(tr("Recuento del perfil"),"h2"),
             etiqueta(tr("{0} entradas inventariadas · {1} medios\n{2} contenidos · {3} copias adicionales\n{4} conjuntos · {5} etiquetas aceptadas\n{6} rutas con enlaces físicos\n{7} análisis fallidos o pendientes\n\nSuma de las rutas {8}\nPor inodo compartido {9}",r['totales'], r['rutas'], r['principales'], r['adicionales'], r['conjuntos'], r['etiquetas'], r['enlaces'], r['pendientes'], bytes_humanos(r['bytes']), bytes_humanos(r['ocupacion'])),"texto",True),
              fila(boton(tr("Calidad por categoría"),lambda:abrir("medicion")),
                   boton(tr("Rendimiento"),lambda:Rendimiento(self,r).exec_() if r.get("rendimiento") else None)),
              boton(tr("Resumen local (.txt)"),self.resumen_local,"primario","resumenLocal"),
              boton(tr("Incidencias y omisiones"),lambda:abrir("incidencias")),
              detalle_destino,fila(1,boton(tr("Cerrar"),d.accept))],margen=21,espacio=15))
        d.exec_()

    def info_modelos(self):
        a=self.info
        if not a:
            return
        m=a["modelos"]
        lineas=["  •  "+k+"    "+(tr("Verificado") if v else tr("Inactivo")) for k,v in m.items()]
        mensaje(self,tr("Motores y formatos"),"\n".join(lineas)+
            tr("\n\nLa CPU verifica CLIP al analizar. Si está disponible, activa «Probar GPU AMD» para comparar una inferencia con la CPU. El cálculo vuelve a CPU si Vulkan falla.")+
            (tr("\n\nSe desactiva el OCR porque hay intercambio a disco o no se pudo comprobar su estado.") if a["swap"] else "")+
            tr("\n\nPillow, libheif y libjxl para imágenes, LibRaw para RAW y FFmpeg para vídeo. Se muestrean secuencias compatibles. El resultado depende del códec y el archivo."
            "\n\nPara recuperar modelos abre Opciones antes de elegir una colección. Puedes usar una carpeta «modelos» completa de otra copia verificada de esta versión. Los pesos se validan por SHA-256 sin descargas."))

    def importar_modelos(self):
        dlg=Selector(self,tr("Elegir carpeta local de modelos"),self.info.get("inicio","/"))
        if dlg.exec_():
            dato=self.peticion("modelos_locales",ruta=dlg.actual)
            if dato:
                self.info.update(dato)
                self.portada.cargar(self.info)
                mensaje(self,tr("Modelos verificados"),tr("Se usarán en esta sesión sin copiarlos. Conserva la carpeta conectada y separada de tus archivos."))

    def opciones(self):
        d=QDialog(self)
        d.setMinimumWidth(500)
        d.setWindowTitle(tr("Opciones de Penguin Frame Sorter"))
        def menu(quitar):
            if confirmar(self,tr("Integración voluntaria"),
                (tr("Retira solamente el acceso creado por este lanzador. Conserva todos los datos.") if quitar else
                 tr("Crea un acceso al lanzador en el menú de tu usuario. Conserva la carpeta portable en su ubicación."))+
                 "\n\n"+mostrar(self.info["menu"]), tr("Quitar acceso") if quitar else tr("Añadir al menú")):
                v=self.peticion("menu",quitar=quitar)
                if v is not None:
                    mensaje(d,tr("Menú de aplicaciones"),tr("Acceso retirado.") if quitar else tr("Acceso creado para tu usuario."))
        instalar=boton(tr("Añadir al menú"),lambda:menu(False))
        quitar=boton(tr("Quitar acceso"),lambda:menu(True))
        importar=boton(tr("Usar modelos de otra carpeta"),self.importar_modelos)
        for b in (instalar,quitar,importar):
            b.setEnabled(not self.menu_activo and not self.info.get("carpetas_fp"))
        integracion=[importar,linea(),etiqueta(tr("Acceso opcional del menú"),"h3"),
            etiqueta(tr("Usa estas opciones antes de elegir una colección. Desinstalar el acceso no borra el catálogo ni las copias."),"menor",True),
            fila(instalar,quitar)]
        if self.info.get("carpetas_fp"):
            integracion=[linea(),etiqueta(tr("Carpetas de Flatpak"),"h3"),etiqueta(
                tr("La aplicación solo ve las carpetas que eliges en la ventana de tu escritorio. El origen se abre en solo lectura."),"menor",True)]
        d.setLayout(caja([etiqueta(tr("Datos y privacidad"),"h2"),
            etiqueta(tr("Originales de solo lectura y sin red. Sin historial, miniaturas persistentes ni registros de diagnóstico."),"texto",True),
            etiqueta(tr("No se guardan búsquedas, miniaturas ni un catálogo. Sin OCR, identificación de personas ni exportación.") if self.buscar else tr(ERRORES["SOLO_RAM"]) if self.memoria else
                     (tr("Catálogo en ")+mostrar(self.trabajo)+"/Catalogo PenguinFrameSorter/") if self.trabajo else tr("Todavía no hay un catálogo abierto."),"menor",True),
            boton(tr("Ver formatos y modelos"),self.info_modelos),*integracion,
            linea(),etiqueta(tr("Proyecto de CyberDi3go · Código propio generado íntegramente por IA.\nGPL v3 o posterior · Sin garantía en la medida permitida por la ley."),"menor",True),
            fila(1,boton(tr("Cerrar"),d.accept))],margen=22,espacio=14))
        d.exec_()
    def guia(self):
        if self.buscar or self.stack.currentIndex()==4:
            mensaje(self,tr("Buscar con IA"),tr("1. Describe lo que buscas y elige una copia local. Puedes escribir en español o en inglés.\n\n2. Revisa las exclusiones antes de empezar. Cada carpeta marcada queda fuera con todas sus subcarpetas.\n\n3. Se ordenan los resultados por parecido. Cambia el tema o incluye los parecidos débiles para ampliar la búsqueda.\n\n4. Pulsa Ver foto o Ver vídeo para abrir una muestra privada. Editar las exclusiones descarta los resultados. No se guarda el historial."))
            return
        mensaje(self,tr("Guía rápida"),
            tr("1. Usa una copia local sin sincronización. Elige otra para el catálogo o activa «Solo en memoria» para una prueba sin guardar ni exportar.\n\n"
            "2. Despliega solo las ramas necesarias y marca las que quieras excluir. Revisa la lista y pulsa Iniciar.\n\n"
            "3. En Biblioteca usa Ctrl, Mayús o Todo el filtro para decidir por lote. Las flechas del visor marcan Apartar, Después o Conservar. Ctrl+Z deshace.\n\n"
            "4. Para reanudar, vuelve a elegir el mismo origen y catálogo. Una exclusión nueva requiere recalcular el perfil.\n\n"
            "5. Simula las copias en otra carpeta. La autorización del grupo privado va por separado. Consulta después Informes."))
    def detener(self):
        if not self.cerrando:
            self.cerrando=True
            self.timer.stop()
            self.visual.vaciar()
            self.galeria.vaciar()
        return self.bus.fin()

    def closeEvent(self,ev):
        if self.cerrando:
            ev.accept()
            return
        if getattr(self,"eligiendo",False):
            # The desktop folder window is open on top. It has to close first.
            ev.ignore()
            return
        texto=(tr("Se detendrá la búsqueda y se descartarán los resultados en memoria.") if self.buscar
               else tr("El perfil, las decisiones y el progreso de esta sesión se perderán al cerrar.") if self.memoria
               else tr("Se detendrá el trabajo y se conservará lo verificado."))
        if (self.memoria or self.trabajando) and not confirmar(self,tr("Cerrar Penguin Frame Sorter"),texto,tr("Cerrar")):
            ev.ignore()
            return
        self.detener()
        ev.accept()

def vigilar_escala(w):
    """El escritorio puede cambiar su escala con la aplicación abierta.
    Qt avisa antes de actualizar las medidas. Leerlas en la vuelta siguiente."""
    app=QApplication.instance()
    aviso=lambda *_: QTimer.singleShot(0,w.rotular_tamano)
    seguir=lambda s: s.logicalDotsPerInchChanged.connect(aviso)
    for s in app.screens():
        seguir(s)
    app.screenAdded.connect(seguir)

def mostrar_interfaz(sock,fallo):
    preparar_pantalla()
    app=QApplication(["PenguinFrameSorter"])
    tamano_inicial(app)
    app.setApplicationName("Penguin Frame Sorter")
    app.setOrganizationName("Penguin Frame Sorter")
    app.setQuitOnLastWindowClosed(True)
    comprobar(not B.sin_conexiones())
    vigencia()
    app.setStyle("Fusion")
    aplicar_tema(False)
    app.setWindowIcon(icono_ventanas())
    escudo=SinPortapapeles()
    app.installEventFilter(escudo)
    def excepcion(tipo,e,traza):
        detalle_prueba(e)
        QMessageBox.warning(None,"Penguin Frame Sorter",tr(ERRORES.get(codigo(e),ERRORES["INTERNO"])))
    sys.excepthook=excepcion
    if fallo:
        # The language selector is deliberately unavailable in this state.
        es=ERRORES[fallo]
        elegir_idioma("en")
        en=tr(es)
        mensaje(None,"Acceso bloqueado  ·  Access blocked",
                es+" No se ha abierto la colección. Consulta EMPEZAR.md.\n\n"+
                en+" Your collection was not opened. See START.md.",
                ("Cerrar  ·  Close",))
        return
    w=Ventana(sock)
    w.show()
    vigilar_escala(w)
    try:
        estado=app.exec_()
    finally:
        # Keep QApplication alive while the widget tree and the event
        # filter are released, including termination outside closeEvent.
        cerrado=w.detener()
        app.removeEventFilter(escudo)
        w.deleteLater()
        app.sendPostedEvents(None,QEvent.DeferredDelete)
    comprobar(estado==0 and cerrado,"INTERNO")
