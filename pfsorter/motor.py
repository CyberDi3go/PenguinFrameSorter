"""Bucle transaccional del catálogo, sin acceso a las rutas de la colección."""
import collections
import select
import sqlite3
from base import *
from almacen import Almacen,iniciar_privado
from inventario import Inventario
from revision import Revision
from planes import Planes
from encargos import Encargos
from ordenar import Ordenes
from conceptos import PERFILES,MAX_PROCESOS
from busqueda import Buscador
from estadisticas import proyectar
from rumbo import Rumbo

def validar_opciones(o,buscar):
    # Reject unexpected capabilities before opening the reader and in the catalog.
    comprobar(type(o) is dict and o.keys()==
              {"perfil","procesos","ocr","caras","modelo"},"SELECCION")
    comprobar(type(o["perfil"]) is str and o["perfil"] in PERFILES and
              type(o["procesos"]) is int and 1<=o["procesos"]<=MAX_PROCESOS and
              o["modelo"]=="preciso" and
              type(o["ocr"]) is bool and type(o["caras"]) is bool,"SELECCION")
    if buscar:
        comprobar(not o["ocr"] and not o["caras"],"SELECCION")

def progreso():
    return dict(fase="En espera",total=0,hechos=0,rutas=0,bytes=0,en_copia=0,incidencias=0,
                ia=0.,video=0.,n_foto=0,n_video=0,fotogramas=0,lectura=0.,verificacion=0.,rss=0,
                reusados=0,parciales=0,plan="",error_fase="")

TAREAS=("simular","exportar","iniciar","repasar","agrupar","prever_orden","aplicar_orden","deshacer_orden")
LECTURAS=("consulta","resumen","rejilla","incidencias","posicion","informe","atributos","vista","detalle","componentes")

class Motor(Almacen,Inventario,Revision,Planes,Encargos,Ordenes):
    def __init__(self,clave,origen,memoria=False):
        Almacen.__init__(self,clave,origen,memoria)
        self.medios=self.lector=self.destino=self.trabajo=None
        self.buscador=None
        self.excluidas=set(self.cargar("exclusiones"))
        self.simulacion=None
        self.informe=self.cargar("informe",None)
        self.avance=progreso()
        self.rumbo=Rumbo("",{})
        self.motor={}
        self.pausado=False
        self.suspendido=None
        self.pausas=0.
        self.operacion=""
        self.inicio=self.t0=time.monotonic()
        inicial={"modelo":"preciso","perfil":"Equilibrado","procesos":1,"caras":False,"ocr":True}
        # Los catálogos de la 1.0 no conocen el modelo y pueden traer «gpu».
        guardadas=self.cargar("opciones",inicial)
        self.opciones={k:guardadas.get(k,v) for k,v in inicial.items()}
        self.recuento_fijo=self.resumen_actual=self.rejilla_actual=None
        self.referencias={}
        self.umbrales={k:u for k,_,u in self.categorias()}

    def reloj(self):
        return (self.suspendido if self.suspendido is not None else time.monotonic())-self.pausas

    def ajustar_pausa(self,valor):
        if valor and not self.pausado:
            self.suspendido=time.monotonic()
        elif not valor and self.pausado:
            self.pausas+=time.monotonic()-self.suspendido
            self.suspendido=None
        self.pausado=valor

    def fase(self,nombre,total=0):
        self.t0=self.reloj()
        self.avance.update(fase=nombre,hechos=0,total=total,error_fase="")
        self.rumbo.fase(nombre,total)
        self.confirmar()

    def estado(self):
        n=self.reloj() if self.trabajo else getattr(self,"fin",self.inicio)
        dur=n-self.inicio
        dt=n-self.t0
        a=self.avance.copy()
        a["rss_catalogo"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        a["segundos"]=int(dur)
        den=a["lectura"] or dur
        a["tasa"]=int(a["bytes"]/den) if den>1 and self.operacion=="analisis" else 0
        a["velocidad"]=a["hechos"]/max(.01,dt)
        a["eta"]=int((a["total"]-a["hechos"])/max(.001,a["velocidad"])) if (
            dt>6 and a["hechos"]>=8 and a["total"]>=a["hechos"] and self.trabajo and not self.pausado) else None
        hecha,a["queda"]=self.rumbo.medir(a,dt)
        if self.pausado or not self.trabajo:
            a["queda"]=None
        # Sobre 10.000, para que la barra avance también en una colección muy grande.
        a["hecha"]=10000 if a["fase"]=="Finalizado" else min(9999,int(hecha*10000))
        if self.memoria:
            a["tam_catalogo"]=self.escalar("PRAGMA page_count")*4096
            a["libres"]=(128<<20)-a["tam_catalogo"]
        else:
            a["tam_catalogo"]=os.stat(self.archivo).st_size
            disco=os.statvfs(".")
            a["libres"]=disco.f_bavail*disco.f_frsize
        return dict(progreso=a,trabajando=self.trabajo is not None,pausa=self.pausado,
                    busqueda=self.buscador.estado() if self.buscador else None,
                    listo=self.cargar("listo",False),motor=self.motor,operacion=self.operacion,
                    simulacion=self.simulacion,informe=self.informe,orden=self.orden,ordenado=self.ordenado)

    def recuento_inventario(self):
        n=self.activas()
        g=self.escalar("SELECT count(*) FROM grupos")
        cnt=n.get("foto",0)+n.get("video",0)
        return dict(rutas=cnt,principales=g,adicionales=cnt-g,
                 totales=sum(n.values()),tipos=n,
                 incidencias=self.escalar("SELECT count(*) FROM rutas WHERE activo=1 AND problema<>'' AND problema<>'DOCUMENTO'"),
                 conjuntos=self.escalar("SELECT count(DISTINCT conjunto) FROM rutas WHERE activo=1 AND conjunto<>''"),
                 bytes=self.escalar("SELECT sum(tam) FROM rutas WHERE activo AND tipo IN ('foto','video','aux')"),
                 ocupacion=self.escalar("SELECT sum(tam) FROM (SELECT max(tam) tam FROM rutas WHERE activo AND tipo IN ('foto','video','aux') GROUP BY fisico)"),
                 enlaces=self.escalar("SELECT count(*) FROM rutas WHERE activo AND tipo IN ('foto','video') AND json_extract(firma,'$[6]')>1"),
                 pendientes=self.escalar("SELECT count(*) FROM grupos WHERE estado<>'OK'"),
                 muestra=self.cargar("muestra",False))

    def totales(self):
        # Navegar, ampliar y marcar una foto no exige volver a sumar cientos
        # de miles de tamaños. Nada se reutiliza antes del cierre del análisis.
        listo=self.cargar("listo",False)
        epoca=self.cargar("epoca")
        if listo and self.resumen_actual and self.resumen_actual[0]==epoca:
            res=dict(self.resumen_actual[1])
        else:
            res=dict(self.recuento_fijo) if listo and self.recuento_fijo else self.recuento_inventario()
            if listo and not self.recuento_fijo:
                self.recuento_fijo=dict(res)
            res.update(etiquetas=self.escalar("SELECT count(*) FROM etiquetas WHERE aceptada=1"),
                       privadas=self.escalar("SELECT count(*) FROM grupos WHERE privado=1"),
                       similares=self.escalar("SELECT count(*) FROM grupos WHERE similar<>''"),
                       categorias=self.categorias(),personas=self.personas())
            # One scan of the covering index. Retain the split so the user
            # can focus on the uncertain suggestions of a single topic.
            por_categoria={}
            candidatas={}
            for k,aceptada,n in self.sql("""SELECT k,aceptada,count(*) FROM etiquetas
                                            WHERE aceptada>=0 GROUP BY k,aceptada"""):
                por_categoria[k]=por_categoria.get(k,0)+n
                if not aceptada:
                    candidatas[k]=n
            res.update(por_categoria=por_categoria,candidatas=candidatas)
            if res["muestra"]:
                res["procesados"]=self.escalar("SELECT count(*) FROM grupos WHERE estado<>'PENDIENTE'")
                res["privadas_muestra"]=self.escalar("SELECT count(*) FROM grupos WHERE privado=1 AND estado<>'PENDIENTE'")
            if listo:
                self.resumen_actual=(epoca,dict(res))
        res["pos"]=self.cargar("posicion",0)
        res["caras"]=self.opciones["caras"]
        if listo:
            res["rendimiento"]=self.cargar("rendimiento",{})
            res["copia_anterior"]=self.cargar("informe",{})
            res["ordenadas"]=self.ordenadas()
        return res

    def incidencias(self,q):
        base=" FROM rutas WHERE activo=1 AND problema<>''"
        args=[]
        if q.get("u"):
            base+=" AND u=?"
            args.append(q["u"])
        return dict(total=self.escalar("SELECT count(*)"+base,args),filas=[
            dict(u=u,ruta=ruta_visible(self.leer(p),None if args else 1024) if q.get("revelar") is True else "",codigo=c)
            for u,p,c in self.sql("SELECT u,ruta,problema"+base+" ORDER BY u LIMIT 100 OFFSET ?",(*args,max(0,int(q.get("pos",0)))))])

    def sustituir(self,nombre,nuevo=None):
        actual=getattr(self,nombre)
        if actual:
            actual.close()
        setattr(self,nombre,nuevo)

    def detener(self,err=None):
        self.buscador=None
        self.parar_cotejo()
        if self.trabajo is not None:
            self.trabajo.close()
            self.trabajo=None
            self.ajustar_pausa(False)
            self.fin=self.reloj()
            self.avance["fase"]="Interrumpido" if err else "Cancelado"
            self.avance["error_fase"]=err or ""
            if self.operacion=="analisis":
                self.guardar("listo",False)
            self.confirmar()

    def resolver(self,q):
        vigencia()
        op=q["op"]
        if self.memoria:
            comprobar(op not in ("destino","ordenador","prever_orden","aplicar_orden","deshacer_orden","repasar","agrupar","simular","exportar","informe","atributos","prevision"),"SOLO_RAM")
        if op=="estado":
            return self.estado()
        if op=="cifras":
            return {"indices":proyectar(self)}
        if op=="fin":
            self.detener()
            return {}
        if op=="cancelar":
            self.detener()
            return self.estado()
        if op=="pausa":
            comprobar(type(q.get("valor")) is bool,"SELECCION")
            if self.trabajo:
                self.ajustar_pausa(q["valor"])
                self.confirmar()
            return self.estado()
        if op=="cerrar_perfil":
            self.detener()
            self.cerrar_charla()
            self.soltar()
            self.sustituir("lector")
            self.sustituir("destino")
            self.sustituir("ordenador")
            self.simulacion=self.orden=None
            self.informe=None
            self.invalidar()
            return {}
        if self.buscador is not None:
            if op=="pagina_ia":
                return self.buscador.pagina(q)
            if op=="vista_ia":
                return self.buscador.vista(q)
            if op=="nueva_frase":
                comprobar(not self.pausado,"PENDIENTE")
                self.buscador.cambiar(q.get("frase"))
                q.pop("frase",None)
                if self.trabajo is None:
                    # Exclude time spent viewing results between completed searches.
                    self.t0=self.reloj()
                    self.inicio+=self.t0-self.fin
                    self.trabajo=self.buscador.ejecutar()
                return self.estado()
            raise Fallo("SOLO_RAM")
        comprobar(op not in ("nueva_frase","pagina_ia","vista_ia"),"NUEVA_BUSQUEDA")
        if op=="consulta":
            return self.consulta(q["filtro"],q.get("revelar") is True)
        # El repaso de las dudosas va por detrás y deja usar la biblioteca. Una tarea
        # nueva ocupa su sitio. Lo que le faltaba sigue pendiente para otra vez.
        detras=self.trabajo is not None and self.operacion=="repaso"
        if detras and op in TAREAS:
            self.detener()
        elif detras and op not in LECTURAS:
            self.confirmar()
        if op=="valores":
            comprobar(detras or not self.trabajo,"PENDIENTE")
            return self.valores(q)
        if op=="resumen":
            return self.totales()
        if op=="rejilla":
            return self.rejilla()
        if op=="incidencias":
            return self.incidencias(q)
        if op=="posicion":
            self.guardar("posicion",max(0,int(q["pos"])))
            return {}
        if op=="informe":
            return self.mapa(q)
        if op=="atributos":
            return self.atributos(q)
        if op=="vista":
            return self.vista(q)
        if op=="detalle":
            return self.detalle(q)
        if op=="componentes":
            return self.componentes(q)
        comprobar(detras or not self.trabajo,"PENDIENTE")
        if op=="medicion":
            return self.medicion()
        if op=="charla":
            return self.asistir(q)
        if op=="charla_estado":
            return self.estado_charla()
        if op=="cotejar":
            return self.empezar_cotejo(q)
        if op=="cotejo_estado":
            return dict(self.avance_cotejo or dict(total=0,hechos=0,nuevas=0,acabado=True))
        if op=="cotejo_fin":
            return self.parar_cotejo()
        if op=="charla_fin":
            # Tampoco se queda en memoria lo último que se buscó.
            self.parar_cotejo()
            self.frases=self.cotejadas_de=self.atendidos=None
            return self.cerrar_charla()
        if op=="adjunta":
            return self.adjuntar(q)
        if op=="soltar":
            return self.soltar()
        if op=="rostros":
            return self.galeria_caras(q)
        if op=="prevision":
            return self.prevision(q)
        if op in ("destino","lector","medios","ordenador"):
            self.sustituir(op,ipc(q))
            if op=="destino":
                self.simulacion=None
            return {}
        if op in TAREAS:
            self.avance=progreso()
            self.suspendido=None
            self.pausas=0.
            self.t0=self.inicio=time.monotonic()
            self.pausado=False
            self.operacion=("apertura" if op=="iniciar" and q.get("modo")=="guardado" else
                            {"simular":"simulacion","exportar":"exportacion","iniciar":"analisis"}.get(op,op))
            self.ordenado=None
            self.rumbo=Rumbo(self.operacion,self.cargar("ritmos",{}),op=="iniciar" and q["opciones"].get("caras") is True,
                self.escalar("SELECT count(*) FROM resultados WHERE version=?",(self.cargar("version",""),)))
            if op in ("repasar","agrupar"):
                comprobar(self.cargar("listo",False) and self.medios,"REVISION")
                self.simulacion=self.orden=None
                if op=="repasar":
                    self.grafica=q.get("grafica") is True
                self.trabajo=self.repasar() if op=="repasar" else self.agrupar()
            elif op=="prever_orden":
                self.orden=None
                self.trabajo=self.prever_orden(q)
            elif op=="aplicar_orden":
                self.trabajo=self.aplicar_orden(q)
            elif op=="deshacer_orden":
                self.orden=None
                self.trabajo=self.deshacer_orden(q)
            elif op=="simular":
                self.simulacion=None
                self.informe=None
                self.trabajo=self.planificar(q)
            elif op=="exportar":
                self.informe=None
                self.trabajo=self.exportar(q)
            else:
                comprobar(self.lector and self.medios)
                self.excluidas=set(q["exclusiones"])
                self.opciones=q["opciones"]
                self.grafica=q.get("grafica") is True
                validar_opciones(self.opciones,q.get("modo")=="busqueda")
                # El análisis necesita la memoria que ocupa el asistente.
                self.cerrar_charla()
                self.cerrar_segunda()
                self.soltar()
                self.simulacion=self.informe=self.orden=None
                if q.get("modo")=="busqueda":
                    comprobar(self.memoria,"SOLO_RAM")
                    self.operacion="busqueda"
                    self.buscador=Buscador(self,q.pop("frase",None),q.get("indice"))
                    self.trabajo=self.buscador.ejecutar()
                else:
                    self.trabajo=self.retomar(q) if q.get("modo")=="guardado" else self.ejecutar_analisis(q)
            self.paso()
            return self.estado()
        if op in ("accion","cara","categoria"):
            self.simulacion=self.orden=None
            try:
                return {"accion":self.accion,"cara":self.gestionar_cara,"categoria":self.categoria}[op](q)
            except BaseException:
                self.db.rollback()
                self.en_transaccion()
                raise
        raise Fallo("SELECCION")

    def paso(self):
        try:
            next(self.trabajo)
        except StopIteration:
            self.trabajo=None
            self.fin=self.reloj()
            self.avance["fase"]="Finalizado"
            self.confirmar()
        except BaseException as e:
            detalle_prueba(e)
            lleno=self.memoria and (isinstance(e,MemoryError) or
                  getattr(e,"sqlite_errorcode",None)==sqlite3.SQLITE_FULL)
            self.detener("TOPE_RAM" if lleno else codigo(e))

def servidor(sock,fd,origen,clave):
    memoria=fd is None
    if memoria:
        if recinto.FLATPAK:
            recinto.limitar([])
        # Ahora no hay acceso a ficheros ni descriptor
        # de carpeta, ni escrituras disponibles antes de abrir SQLite.
        proteger()
        candado=None
    else:
        candado=iniciar_privado(fd)
    try:
        m=Motor(clave,origen,memoria)
    except sqlite3.DatabaseError as e:
        if getattr(e,"sqlite_errorcode",None)==sqlite3.SQLITE_FULL:
            raise Fallo("TOPE_RAM" if memoria else "ESPACIO") from None
        raise Fallo("CATALOGO") from None
    del clave
    enviar(sock,{"exclusiones":m.cargar("exclusiones"),"opciones":m.opciones,
                 "reanudar":bool(m.cargar("perfil",None)),"listo":m.cargar("listo",False) is True,"categorias":m.categorias(),
                 "memoria":memoria,"cifrado":bool(m.cofre.k),"posicion":m.cargar("posicion",0)})
    try:
        while True:
            if m.cotejo or m.trabajo and not m.pausado:
                limite_t=time.monotonic()+.045
                while (m.cotejo or m.trabajo and not m.pausado) and time.monotonic()<limite_t:
                    if m.cotejo:
                        m.paso_cotejo()
                    if m.trabajo and not m.pausado:
                        m.paso()
                if not select.select([sock],[],[],0)[0]:
                    continue
            q=recibir(sock)
            try:
                salida=m.resolver(q)
            except Exception as e:
                detalle_prueba(e)
                salida={"error":codigo(e)}
            finally:
                if "_fd" in q:
                    os.close(q.pop("_fd"))
            responder(sock,salida)
            if q["op"]=="fin":
                return
    finally:
        m.detener()
        m.cerrar_charla()
        m.cerrar_segunda()
        m.soltar()
        m.cerrar()
        if candado is not None:
            os.close(candado)
