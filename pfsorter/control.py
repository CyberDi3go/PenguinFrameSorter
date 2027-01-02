"""El selector es el único proceso de navegación. Tras arrancar no puede escribir."""
import hashlib
import re
import select
import signal
from base import *
from rutas import (montajes,anclar,separar,disco,carpetas,limpiar_exclusiones,lector,excluida,
                   cruza,debajo,LOCALES,comprobar_destino)
from conceptos import indice_mb,tope_procesos,POTENCIAS,SOBRA_RAM
import motor
import medios
import exportar
import mover
import estadisticas
import guardar_txt
import portal

ACEPTADOS={"estado","pausa","cancelar","resumen","rejilla","consulta","valores","vista","detalle","componentes","accion","repasar","agrupar",
           "incidencias","medicion","charla","charla_estado","charla_fin","cotejar","cotejo_estado","cotejo_fin","soltar","posicion","categoria","cara","rostros","informe","atributos","prevision","exportar"}
ORDENES=("prever_orden","aplicar_orden","deshacer_orden")
BUSQUEDAS={"estado","pausa","cancelar","nueva_frase","pagina_ia","vista_ia"}
NOMBRE_LANZADOR="org.pfsorter.Organizador.desktop"
ESCRITURA_SEGURA=frozenset(("ext2","ext3","ext4","xfs","btrfs","f2fs","tmpfs"))

def intercambio(vigiladas=None):
    """Solo acepta ausencia comprobada de swap o zram sin escritura diferida."""
    revisadas=set()
    try:
        with open("/proc/swaps",encoding="ascii") as f:
            if next(f,"").split() != ["Filename","Type","Size","Used","Priority"]:
                return True
            for linea in f:
                columnas=linea.split()
                if len(columnas)!=5 or columnas[1]!="partition":
                    return True
                m=re.fullmatch(r"/dev/(zram[0-9]{1,10})",columnas[0])
                if not m:
                    return True
                estado="/sys/block/"+m[1]+"/backing_dev"
                if estado in revisadas or len(revisadas)>=32:
                    return True
                with open(estado,encoding="ascii") as s:
                    if s.read(32).strip()!="none":
                        return True
                revisadas.add(estado)
        if vigiladas is not None:
            vigiladas.update(revisadas)
        return False
    except (OSError,UnicodeError):
        return True

def recursos():
    cpu=len(os.sched_getaffinity(0))
    ram=os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")
    disponible=ram
    medido=False
    para_indice=0
    # Tener en cuenta los límites efectivos del grupo de control si existen.
    try:
        with open("/proc/meminfo") as f:
            for linea in f:
                if linea.startswith("MemAvailable:"):
                    disponible=min(ram,1024*int(linea.split()[1]))
                    medido=True
                    break
        with open("/sys/fs/cgroup/memory.max") as f:
            tope=f.read(40).strip()
        if tope!="max":
            with open("/sys/fs/cgroup/memory.current") as f:
                actual=int(f.read(40))
            ram=min(ram,int(tope))
            disponible=min(disponible,max(0,ram-actual))
        if medido:
            para_indice=disponible
    except (OSError,ValueError):
        pass
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            cuota,periodo=f.read(64).split()
        if cuota!="max":
            cpu=min(cpu,max(1,int(cuota)//int(periodo)))
    except (OSError,ValueError,ZeroDivisionError):
        pass
    return dict(cpu=cpu,ram=ram,disponible=disponible,para_indice=para_indice,
                swap=intercambio())

def acceso_menu(sock,fd,quitar,ruta):
    encerrar(fd)
    proteger(lectura=False)
    comprobar(not any(x in ruta for x in ('%','\\','"','\n','\r','$','\x60')),"INSTALAR")
    dato=("[Desktop Entry]\nType=Application\nName=Penguin Frame Sorter · Photos and videos\n"
          "Name[es]=Penguin Frame Sorter · Fotos y vídeos\n"
          "Comment=Local catalog and verified copies\n"
          "Comment[es]=Catálogo local y copias verificadas\nTerminal=false\n"
          'Exec="'+ruta+'/PenguinFrameSorter"\nIcon='+ruta+'/nucleo/PenguinFrameSorter.svg\n'
          'Categories=Graphics;Photography;\n'
          "StartupNotify=false\nStartupWMClass=local.pfsorter.PenguinFrameSorter\n").encode("utf-8")
    if quitar:
        with cerrar(os.open(NOMBRE_LANZADOR,SOLO|NA)) as f:
            t=os.fstat(f)
            comprobar(stat.S_ISREG(t.st_mode) and t.st_uid==os.getuid() and t.st_nlink==1 and
               t.st_size==len(dato) and os.read(f,len(dato)+1)==dato and
               identidad(t)==identidad(os.stat(NOMBRE_LANZADOR,follow_symlinks=False)),"INSTALAR")
            os.unlink(NOMBRE_LANZADOR)
    else:
        with cerrar(os.open(NOMBRE_LANZADOR,os.O_EXCL|os.O_CREAT|os.O_WRONLY|os.O_NOFOLLOW,0o600)) as f:
            exportar.escribir(f,dato)
            os.fsync(f)
    with cerrar(os.open("/",DIR)) as f:
        os.fsync(f)
    enviar(sock,{"instalado":not quitar})

def asignador(s,indices=(1,2)):
    """Una raíz vacía, sin ficheros ni sockets del equipo. No recibe descriptores del origen."""
    comprobar(not B.sin_conexiones())
    if recinto.FLATPAK:
        recinto.asignador(indices)
    else:
        encerrar(CORE+"/vacio")
    signal.signal(signal.SIGCHLD,signal.SIG_IGN)
    def asignar(q):
        if q["op"]=="fin":
            return {}
        if q["op"]=="memoria":
            comprobar("_fd" not in q,"SOLO_RAM")
            sub,_=hijo(motor.servidor,None,q["origen"],"")
            return {"_fd":sub.detach()}
        fd=q["_fd"]
        comprobar(stat.S_ISDIR(os.fstat(fd).st_mode))
        if q["op"]=="catalogo":
            funcion,args=motor.servidor,[fd,q["origen"],q["clave"]]
        elif q["op"]=="guardar_cifras" and recinto.FLATPAK:
            funcion,args=guardar_txt.servidor,[fd,q["indices"],q["ingles"]]
        elif q["op"]=="salida":
            funcion,args=exportar.servidor,[fd]
        elif q["op"]=="mover":
            funcion,args=mover.servidor,[fd,q["exclusiones"]]
        elif q["op"]=="menu" and not recinto.FLATPAK:
            funcion,args=acceso_menu,[fd,q["quitar"],ROOT]
        else:
            raise Fallo("SELECCION")
        sub,_=hijo(funcion,*args,conservar=(fd,))
        return {"_fd":sub.detach()}
    atender(s,asignar)

def inicio_hijo(sock):
    mensaje=recibir(sock)
    comprobar("error" not in mensaje,mensaje.get("error","PROTECCION"))
    return mensaje

def crear_analista(modelos,swap,motores=()):
    a,pid=hijo(medios.servidor,modelos,swap,motores,conservar=[modelos,*motores])
    try:
        return a,pid,inicio_hijo(a)
    except BaseException:
        terminar(a,pid)
        raise

class Control:
    def __init__(self,escritor,analista,pid_analista,info,autoridad,lectores=None,supervisor=None):
        self.escritor=escritor
        # Solo en Flatpak. Un escritor distinto para la carpeta de copias elegida.
        self.supervisor=supervisor
        self.copias=self.mudanzas=None
        self.relevo=False
        self.analista=analista
        self.pid_analista=pid_analista
        self.info=info
        self.cliente=None
        self.lector_pid=None
        self.lectores=lectores
        self.lector_delegado=False
        self.origen=self.trabajo=self.salida=""
        self.bloqueadas=[]
        self.vetadas=set()
        self.marcadas={}
        self.pendientes=set()
        self.ids={}
        self.activo=False
        self.memoria=False
        self.buscar=False
        self.elegido=False
        self.previa=None
        self.hogar=os.environ.get("PFSORTER_USUARIO","")
        self.menu=self.hogar+"/.local/share/applications"
        self.reservadas=[ROOT,autoridad,self.menu]
        self.ultima=0

    def modelos_locales(self,ruta):
        comprobar(not self.elegido and self.cliente is None,"SELECCION")
        tabla=montajes()
        elegida=separar([ruta],self.reservadas[:3],tabla)
        with cerrar(anclar(ruta,tabla)) as fd:
            comprobar_destino(ruta,fd,elegida,self.reservadas[:3])
            a,pid,datos=crear_analista(fd,self.info["swap"])
        if not all(datos["modelos"].values()):
            terminar(a,pid)
            raise Fallo("MODELO")
        terminar(self.analista,self.pid_analista)
        self.analista,self.pid_analista=a,pid
        self.reservadas[3:]=[ruta]
        self.info.update(datos)
        return datos

    def liberar_salida(self):
        if self.salida:
            self.ids.pop(self.salida,None)
            self.salida=""

    def cerrar(self):
        self.previa=None
        if self.cliente:
            try:
                pedir(self.cliente,"fin")
            except Exception:
                pass
            self.cliente.close()
            self.cliente=None
        self.abandonar_lector()
        if self.mudanzas:
            self.mudanzas.close()
            self.mudanzas=None
        self.ids={}
        self.origen=self.trabajo=self.salida=""
        self.activo=False
        self.memoria=False
        self.buscar=False
        self.bloqueadas=[]
        self.vetadas=set()
        self.marcadas={}
        self.pendientes=set()
        self.exclusiones={}
        self.ultima=0

    def validar(self,forzar=False):
        if not forzar and time.monotonic()-self.ultima<1.5:
            return
        vigencia()
        if (self.info["ocr"] or self.memoria) and intercambio():
            raise Fallo("INTERCAMBIO")
        tabla=montajes()
        comprobar(separar(list(self.ids),self.reservadas,tabla)==self.ids,"CAMBIO")
        self.ultima=time.monotonic()

    def abrir(self,q):
        self.cerrar()
        origen=q["origen"]
        trabajo=q["trabajo"]
        memoria=q.get("memoria") is True
        buscar=q.get("buscar",False)
        comprobar(type(buscar) is bool and (not buscar or memoria),"SOLO_RAM")
        if recinto.FLATPAK:
            recinto.comprobar_ruta(origen,0)
            if not memoria:
                recinto.comprobar_ruta(trabajo,1)
                pedir(self.supervisor,"catalogo")
        if memoria:
            comprobar(not trabajo and not q.get("clave"),"SOLO_RAM")
            comprobar(not self.info["swap"] and not intercambio(),"RAM_NO_SEGURA")
        registrado=recinto.visible(origen) if recinto.FLATPAK else origen
        tabla=montajes()
        self.ids=separar([origen] if memoria else [origen,trabajo],self.reservadas,tabla)
        if memoria:
            sub=ipc(pedir(self.escritor,"memoria",origen=[registrado,self.ids[origen]]))
        else:
            with cerrar(anclar(trabajo,tabla)) as d:
                comprobar_destino(trabajo,d,self.ids,self.reservadas)
                comprobar(self.ids[trabajo][2] in ESCRITURA_SEGURA,"DESTINO_LOCAL")
                comprobar(not os.fstatvfs(d).f_flag & os.ST_RDONLY,"PERMISO")
                sub=ipc(pedir(self.escritor,"catalogo",fd=d,origen=[registrado,self.ids[origen]],clave=q.get("clave","")))
        try:
            res=inicio_hijo(sub)
            comprobar(res["memoria"] is memoria)
            pedir(sub,"medios",fd=self.analista.fileno())
        except BaseException:
            sub.close()
            raise
        self.cliente=sub
        self.memoria=memoria
        self.buscar=buscar
        self.origen,self.trabajo=origen,trabajo
        self.elegido=True
        self.exclusiones=res["exclusiones"]
        self.bloqueadas=[origen+"/"+k for k in self.exclusiones]
        self.vetadas={tuple(d[:2]) for d in self.exclusiones.values()}
        # A previous root may now live elsewhere under the source. Never drop
        # its identity just because another directory reused its original name.
        tabla=montajes()
        ramas=limpiar_exclusiones(list(self.exclusiones))
        comprobar(len(ramas)==len(self.exclusiones),"PERFIL")
        self.marcadas=self.exclusiones.copy()
        for r in ramas:
            try:
                actual=self.identidad_exclusion(r,tabla,self.vetadas)
            except (Fallo,OSError) as e:
                if codigo(e) in ("PROTECCION","INTERCAMBIO","DISCO"):
                    raise
                self.pendientes.add(r)
            else:
                if actual!=self.exclusiones[r]:
                    self.pendientes.add(r)
                    self.vetadas.add(tuple(actual[:2]))
                    self.marcadas[r]=actual
        self.cambio=bool(self.pendientes)
        res.update(cambio=self.cambio,exclusiones=ramas,
                   pendientes=[i for i,r in enumerate(ramas) if r in self.pendientes],
                   ambito="" if self.pendientes else self.firma_alcance(self.marcadas))
        return res

    def identidad_exclusion(self,r,tabla,vetadas):
        anterior=tuple(self.marcadas.get(r,())[:2])
        with cerrar(anclar(self.origen+"/"+r,tabla,vetadas=vetadas,
                           origen=(self.origen,self.ids[self.origen]),raiz_previa=anterior)) as fd:
            return disco(fd,tabla)

    def validar_exclusiones(self,ramas,editar=False):
        tabla=montajes()
        vetadas=set(self.vetadas)
        perfil={}
        # Check shallower names first. On a case-insensitive volume a spelling
        # variant can otherwise route a second path through an excluded root.
        for r in sorted(ramas,key=lambda p:(p.count("/"),p)):
            nueva=r not in self.marcadas
            if nueva and editar:
                comprobar(not excluida(r,self.marcadas),"EXCLUIDA")
            try:
                actual=self.identidad_exclusion(r,tabla,vetadas)
            except (Fallo,OSError) as e:
                if (codigo(e) in ("PROTECCION","INTERCAMBIO","DISCO") or
                        codigo(e)=="CAMBIO" and not isinstance(e,(FileNotFoundError,NotADirectoryError))):
                    raise
                raise Fallo("RUTA_EXCLUSION" if nueva and editar else "EXCLUSION_CAMBIADA") from None
            perfil[r]=actual
            vetadas.add(tuple(actual[:2]))
        comprobar(len(serializar(perfil))<=4<<20,"TOPE_EXCLUSIONES")
        return perfil

    def comprobar_perfil(self):
        if self.exclusiones:
            vigente=self.validar_exclusiones(self.exclusiones)
            comprobar(vigente==self.exclusiones,"EXCLUSION_CAMBIADA")

    def firma_alcance(self,perfil):
        # Keep the origin and exclusions bound together across an in-session
        # handover to search. Nothing in this value grants access by itself.
        return hashlib.sha256(serializar([self.ids[self.origen],dict(sorted(perfil.items()))])).hexdigest()

    def verificar_marcadas(self,perfil,q):
        # A confirmation about an earlier, known change does not also approve
        # the replacement of a just-marked directory before the scan starts.
        if (any(r in self.marcadas and self.marcadas[r]!=v for r,v in perfil.items()) or
                "ambito" in q and q["ambito"]!=self.firma_alcance(perfil)):
            self.cambio=True
            self.vetadas.update(tuple(v[:2]) for r,v in perfil.items() if r in self.marcadas)
            raise Fallo("EXCLUSION_CAMBIADA")

    def interrumpir_perfil(self):
        # Stop any previous scan before validating an edit. Even a rejected
        # batch must not leave the old reader running behind the selection UI.
        if self.activo:
            try:
                pedir(self.cliente,"cerrar_perfil")
            finally:
                self.activo=False
                self.abandonar_lector()
                self.liberar_salida()

    def marcar(self,q):
        self.interrumpir_perfil()
        agregar=q.get("agregar",False)
        resolver=q.get("resolver",False)
        comprobar(type(agregar) is bool and type(resolver) is bool,"SELECCION")
        ramas=limpiar_exclusiones(q.get("ramas"))
        anteriores={p[len(self.origen)+1:] for p in self.bloqueadas}
        if self.pendientes:
            # Resolving a stale root is an explicit removal. Do not mix it with
            # additions or edits to healthy exclusions. No scan can start here.
            quitar=anteriores.difference(ramas)
            comprobar(resolver and not agregar and set(ramas)<anteriores and
                      quitar<=self.pendientes,"REVISAR_RAICES")
            self.validar(True)
            perfil={r:self.marcadas[r] for r in ramas}
            self.pendientes.difference_update(quitar)
            return self.fijar_marcadas(ramas,perfil)
        comprobar(not resolver,"SELECCION")
        if agregar:
            juntar=anteriores.union(ramas)
            comprobar(len(juntar)<=4096,"TOPE_EXCLUSIONES")
            ramas=limpiar_exclusiones(list(juntar))
            comprobar(set(ramas)!=anteriores,"YA_EXCLUIDA")
        comprobar(len(serializar(ramas))<=2<<20,"TOPE_EXCLUSIONES")
        self.validar(True)
        perfil=self.validar_exclusiones(ramas,editar=True)
        self.verificar_marcadas(perfil,q)
        return self.fijar_marcadas(ramas,perfil)

    def fijar_marcadas(self,ramas,perfil):
        # Only commit a new selection after checking every root. A typo cannot
        # partially apply a paste or remove a previously approved exclusion.
        self.marcadas=perfil
        self.vetadas={tuple(d[:2]) for d in perfil.values()}
        self.vetadas.update(tuple(self.exclusiones[r][:2]) for r in ramas if r in self.exclusiones)
        self.bloqueadas=[self.origen+"/"+r for r in ramas]
        return {"ramas":ramas,"cambio":self.cambio,
                "pendientes":[i for i,r in enumerate(ramas) if r in self.pendientes],
                "ambito":"" if self.pendientes else self.firma_alcance(perfil)}

    def abandonar_lector(self):
        if self.lector_delegado:
            pedir(self.lectores,"liberar")
            self.lector_delegado=False
        if self.lector_pid:
            terminar(None,self.lector_pid)
            self.lector_pid=None

    def iniciar(self,q):
        comprobar(q.get("modo") in ("todo","muestra","reanudar","guardado","busqueda") and
                  self.buscar==(q["modo"]=="busqueda"),"SELECCION")
        motor.validar_opciones(q.get("opciones"),self.buscar)
        # The window proposes this value. The supervisor enforces it.
        o=q["opciones"]
        o["procesos"]=min(o["procesos"],tope_procesos(self.info["cpu"],self.info["disponible"],o["perfil"],o["modelo"]))
        if recinto.FLATPAK:
            # Require the complete, verified bundle before creating a reader.
            recinto.verificar_modelos(self.info["modelos"])
        if self.buscar:
            comprobar(self.memoria and type(q.get("frase")) is str and
                      0<len(q["frase"])<=120,"FRASE")
        else:
            comprobar("frase" not in q,"SELECCION")
        if self.activo:
            self.interrumpir_perfil()
        else:
            self.liberar_salida()
        self.validar(True)
        comprobar(q.get("confirmado") is True,"PERFIL")
        comprobar(not self.pendientes,"REVISAR_RAICES")
        ramas=limpiar_exclusiones(q.get("ramas"))
        # Removing a root requires an explicit selection change before launch.
        comprobar(self.marcadas.keys()<=set(ramas),"PERFIL")
        perfil=self.validar_exclusiones(ramas)
        self.verificar_marcadas(perfil,q)
        if self.cambio or any(self.exclusiones.get(k,v)!=v for k,v in perfil.items()):
            comprobar(q.get("revisado") is True,"PERFIL")
        self.bloqueadas=[self.origen+"/"+k for k in perfil]
        self.vetadas={tuple(d[:2]) for d in perfil.values()}
        self.exclusiones=perfil
        self.marcadas=perfil
        self.cambio=False
        tabla=montajes()
        with cerrar(anclar(self.origen,tabla)) as fd:
            comprobar_destino(self.origen,fd,self.ids,self.reservadas)
            if recinto.FLATPAK:
                s=ipc(pedir(self.lectores,"lector",fd=fd,perfil=perfil))
                self.lector_delegado=True
            else:
                s,self.lector_pid=hijo(lector,fd,CORE+"/ranura",perfil,conservar=[fd])
        try:
            with s:
                comprobar(inicio_hijo(s).get("ro"))
                pedir(self.cliente,"lector",fd=s.fileno())
        except BaseException:
            self.abandonar_lector()
            raise
        self.activo=True
        self.validar(True)
        perfil_id=self.firma_alcance(perfil)
        extra={}
        if self.buscar:
            extra=dict(frase=q.pop("frase"),indice=indice_mb(self.info.get("para_indice"),q["opciones"]["perfil"]))
        # No cambia los resultados. Por eso no forma parte del perfil guardado.
        extra["grafica"]=q.get("grafica") is True and self.info.get("grafica") is True
        extra.update(self.potencia(q))
        extra["repaso"]=q.get("repaso") is True and not self.buscar
        return pedir(self.cliente,"iniciar",exclusiones=perfil,perfil_id=perfil_id,
                   modo=q["modo"],opciones=q["opciones"],**extra)

    def simular(self,q):
        comprobar(all(type(q.get(k,False)) is bool for k in ("privados","fecha","temas_privados","carpetas_en","juntas")),"SELECCION")
        comprobar(not q.get("temas_privados") or q.get("privados") is True,"PRIVADO")
        p=q["destino"]
        if recinto.FLATPAK:
            recinto.comprobar_ruta(p,2)
        tabla=montajes()
        identidades=separar([self.origen,self.trabajo,p],self.reservadas,tabla)
        # La salida anterior puede haberse desconectado. Se conserva la validación
        # de su plan hasta sustituir el escritor por el nuevo ya verificado.
        comprobar(all(identidades[k]==v for k,v in self.ids.items() if k in identidades),"CAMBIO")
        with cerrar(anclar(p,tabla)) as fd:
            comprobar_destino(p,fd,identidades,self.reservadas)
            ident=identidades[p]
            # The writer itself refuses a folder without private Linux modes.
            comprobar(ident[2] in ESCRITURA_SEGURA or recinto.FLATPAK and ident[2]=="portal","DESTINO_LOCAL")
            with ipc(pedir(self.copias or self.escritor,"salida",fd=fd)) as dest:
                r=inicio_hijo(dest)
                comprobar(r["disco"]==[ident[0],ident[1],ident[-1]],"CAMBIO")
                pedir(self.cliente,"destino",fd=dest.fileno())
        if self.salida:
            self.ids.pop(self.salida,None)
        self.ids[p]=ident
        self.salida=p
        d=dict(ruta=recinto.visible(p) if recinto.FLATPAK else p,sello=r["disco"],fs=ident[2],id=ident)
        return pedir(self.cliente,"simular",destino=d,privados=q["privados"],fecha=q["fecha"],
                     temas_privados=q.get("temas_privados",False),carpetas_en=q.get("carpetas_en",False),
                     juntas=q.get("juntas",False))

    def ordenar(self,q):
        """La persona decide ordenar su propia carpeta. Solo entonces existe quien mueve.

        That process gets the chosen folder alone and cannot read, write or
        delete. Every other one keeps its read-only view of the originals."""
        datos={"prever_orden":{"fecha","juntas","carpetas_en"},"aplicar_orden":{"id","otra_copia"},
               "deshacer_orden":{"confirmar"}}[q["op"]]
        comprobar(set(q)==datos|{"op"} and all(type(q[k]) is (str if k=="id" else bool) for k in datos),"SELECCION")
        self.validar(True)
        if q["op"]!="prever_orden":
            comprobar(q.get("otra_copia",q.get("confirmar")) is True,"SELECCION")
            if recinto.FLATPAK:
                nuevo=ipc(pedir(self.supervisor,"ordenar"))
                if self.mudanzas:
                    self.mudanzas.close()
                self.mudanzas=nuevo
            tabla=montajes()
            with cerrar(anclar(self.origen,tabla)) as fd:
                comprobar_destino(self.origen,fd,self.ids,self.reservadas)
                with ipc(pedir(self.mudanzas or self.escritor,"mover",fd=fd,exclusiones=self.exclusiones)) as dest:
                    comprobar(inicio_hijo(dest).get("listo"))
                    pedir(self.cliente,"ordenador",fd=dest.fileno())
        return pedir(self.cliente,**q)

    def cifras(self,q):
        # The GUI can request a preview and then commit that exact snapshot
        # once. It cannot provide measurements, a file name or any text.
        previa,self.previa=self.previa,None
        if q["op"]=="cifras":
            comprobar(set(q)=={"op","ingles"} and type(q["ingles"]) is bool,"SELECCION")
            self.validar(True)
            datos=pedir(self.cliente,"cifras")
            comprobar(set(datos)=={"indices"},"SELECCION")
            informe=estadisticas.texto(datos["indices"],q["ingles"])
            self.previa=(datos["indices"],q["ingles"])
            return {"texto":informe}
        comprobar(recinto.FLATPAK and set(q)=={"op"} and previa is not None,"SELECCION")
        p=recinto.CARPETAS[1]
        recinto.comprobar_ruta(p,1)
        pedir(self.supervisor,"catalogo")
        self.validar(True)
        tabla=montajes()
        ids=separar(list(dict.fromkeys([*self.ids,p])),self.reservadas,tabla)
        comprobar(all(ids[k]==v for k,v in self.ids.items()),"CAMBIO")
        with cerrar(anclar(p,tabla)) as fd:
            comprobar_destino(p,fd,ids,self.reservadas)
            comprobar(ids[p][2] in ESCRITURA_SEGURA,"DESTINO_LOCAL")
            comprobar(not os.fstatvfs(fd).f_flag & os.ST_RDONLY,"PERMISO")
            with ipc(pedir(self.escritor,"guardar_cifras",fd=fd,indices=previa[0],ingles=previa[1])) as dest:
                resultado=inicio_hijo(dest)
                return {"archivo":guardar_txt.nombre(resultado["numero"])}

    def carpetas_elegidas(self):
        return dict(carpetas_fp=[recinto.visible(r) for r in recinto.CARPETAS],
                    montadas_fp=[r in recinto.ACTIVAS for r in recinto.CARPETAS],
                    elegible=recinto.elegible() and self.info["ventanas"],
                    ordenable=recinto.CARPETAS[0] in recinto.HUESPED,
                    propio=recinto.CARPETAS[1].startswith(recinto.PROPIO+"/"))

    def elegir(self,q):
        """The person picks in the desktop window. The UI never sends a path."""
        comprobar(recinto.FLATPAK and set(q)=={"op","i","ingles","ventana"} and q["i"] in (0,2) and
                  not self.buscar,"SELECCION")
        if q["i"]==0:
            comprobar(self.cliente is None,"SELECCION")
        else:
            comprobar(self.activo and not self.memoria,"SELECCION")
        r=pedir(self.supervisor,"elegir",i=q["i"],ingles=q["ingles"],ventana=q["ventana"])
        if r.get("cancelado"):
            return {"cancelado":True}
        if q["i"]==0:
            # New roles, confined to the new source, take over after this reply.
            self.relevo=True
            return {}
        nuevas=ipc(r)
        if r["ruta"]!=recinto.CARPETAS[2]:
            # The previous simulation belongs to a folder no longer available.
            self.liberar_salida()
        try:
            recinto.conceder(2,r["ruta"],True)
        except BaseException:
            nuevas.close()
            raise
        if self.copias:
            self.copias.close()
        self.copias=nuevas
        return self.carpetas_elegidas()

    def adjuntar(self,q):
        """Una foto suelta que la persona elige en la ventana del escritorio.

        Only an open read-only descriptor and the file ending go through."""
        comprobar(recinto.FLATPAK and set(q)=={"op","ingles","ventana"} and self.info["ventanas"] and
                  self.activo and not self.memoria and not self.buscar,"SELECCION")
        r=pedir(self.supervisor,"foto",ingles=q["ingles"],ventana=q["ventana"])
        if r.get("cancelado"):
            return {"cancelado":True}
        with cerrar(r["_fd"]) as fd:
            self.validar(False)
            return pedir(self.cliente,"adjunta",fd=fd,extension=r["extension"])

    def potencia(self,q):
        """Qué modelo se intenta en la tarjeta y cuál abre el procesador. El grande, solo si se pide y cabe de sobra."""
        p=q.get("potencia","auto")
        comprobar(type(p) is str and p in POTENCIAS,"SELECCION")
        cabe=self.info.get("disponible",0)>=SOBRA_RAM
        return dict(potencia=p,propio="fuerte" if p=="maxima" and cabe else "ligera")

    def resolver(self,q):
        vigencia()
        op=q.get("op")
        comprobar(type(op) is str and 0<len(op)<=32,"SELECCION")
        comprobar("_fd" not in q and "_bin" not in q)
        if recinto.FLATPAK:
            for k in ("origen","trabajo","ruta","destino"):
                if k in q:
                    q[k]=recinto.interna(q[k])
        if op not in ("estado","charla","charla_estado","charla_fin","cotejo_estado","soltar","vista","vista_ia","detalle","consulta","pagina_ia","guardar_cifras"):
            self.previa=None
        if op=="inicio":
            if recinto.FLATPAK:
                return dict(self.info,inicio="",menu="",**self.carpetas_elegidas())
            return dict(self.info,inicio=self.hogar or "/",menu=self.menu)
        if op=="fin":
            return {}
        if op=="ajustes":
            comprobar(recinto.FLATPAK and set(q)=={"op","valores"},"SELECCION")
            return pedir(self.supervisor,"ajustes",valores=q["valores"])
        if op=="olvidar":
            # Con una colección abierta solo se puede contar. Su catálogo está en uso.
            comprobar(recinto.FLATPAK and set(q)=={"op","contar"} and type(q["contar"]) is bool and
                      (q["contar"] or self.cliente is None),"SELECCION")
            return pedir(self.supervisor,"olvidar",contar=q["contar"])
        if op=="mostrar":
            comprobar(recinto.FLATPAK and set(q)=={"op","ventana"} and self.info["ventanas"],"SELECCION")
            return pedir(self.supervisor,"mostrar",ventana=q["ventana"])
        if op=="elegir":
            return self.elegir(q)
        if op=="adjuntar":
            return self.adjuntar(q)
        if self.buscar:
            # Crossing to another source requires dropping this RAM session
            # first. The search picker cannot browse a sibling, parent or the
            # other two Flatpak grants, even through a direct IPC request.
            comprobar(op not in ("abrir","menu","modelos_locales"),"SOLO_RAM")
            if op=="carpetas":
                comprobar(type(q.get("ruta")) is str and debajo(q["ruta"],self.origen),"EXCLUIDA")
        if op=="carpetas":
            comprobar(not self.pendientes,"REVISAR_RAICES")
            if recinto.FLATPAK:
                # Flatpak grants specify exact roots. The directory tree
                # only becomes available after opening that exact source.
                recinto.comprobar_ruta(self.origen,0)
                comprobar(type(q.get("ruta")) is str and debajo(q["ruta"],self.origen),"PERMISO")
            origen=None
            if self.origen and debajo(q["ruta"],self.origen):
                origen=(self.origen,self.ids[self.origen])
            return carpetas(q["ruta"],self.bloqueadas,desde=q.get("desde",""),
                            vetadas=self.vetadas,origen=origen)
        if op=="abrir":
            return self.abrir(q)
        if op=="nuevo":
            self.cerrar()
            return {}
        if recinto.FLATPAK:
            comprobar(op not in ("menu","modelos_locales"),"INSTALAR")
        if op=="modelos_locales":
            return self.modelos_locales(q["ruta"])
        if op=="menu":
            comprobar(self.hogar and not self.elegido,"INSTALAR")
            with cerrar(anclar(self.menu)) as d:
                comprobar(os.fstat(d).st_uid==os.getuid(),"INSTALAR")
                with ipc(pedir(self.escritor,"menu",fd=d,quitar=bool(q["quitar"]))) as a:
                    return inicio_hijo(a)
        comprobar(self.cliente is not None,"ORIGEN")
        if op=="marcar":
            return self.marcar(q)
        if op=="iniciar":
            return self.iniciar(q)
        comprobar(self.activo,"REVISION")
        if op in ("cifras","guardar_cifras"):
            return self.cifras(q)
        if self.buscar:
            comprobar(op in BUSQUEDAS,"SOLO_RAM")
        if self.memoria:
            comprobar(op not in ("simular","exportar","informe","atributos","prevision","repasar","agrupar",*ORDENES),"SOLO_RAM")
        if op=="exportar":
            comprobar(self.salida,"SIN_PLAN")
        if op in ("nueva_frase","vista_ia","vista","detalle","charla","cotejar","repasar","agrupar","simular","exportar",*ORDENES):
            # O_PATH checks only. Also verify the exclusions before a preview,
            # even if a different image from the same page was just shown.
            try:
                self.comprobar_perfil()
            except BaseException:
                self.interrumpir_perfil()
                raise
        if op=="simular":
            return self.simular(q)
        if op in ORDENES:
            return self.ordenar(q)
        comprobar(op in (BUSQUEDAS if self.buscar else ACEPTADOS),"SELECCION")
        if op in ("charla","cotejar","repasar"):
            q.update(self.potencia(q))
        if op not in ("cancelar","fin","pausa"):
            try:
                self.validar(op in ("exportar","detalle","vista","vista_ia","nueva_frase"))
            except BaseException:
                self.cerrar()
                raise
        enviar(self.cliente,q)
        if op=="nueva_frase":
            q.pop("frase",None)
        d=recibir(self.cliente)
        comprobar("_fd" not in d)
        return d

def gui(sock,autoridad,fallo,ajustes=None):
    credencial=None
    if recinto.FLATPAK:
        recinto.interfaz(autoridad,fallo)
    elif not fallo:
        os.unshare(os.CLONE_NEWNS)
        if os.environ.get("DISPLAY"):
            tabla=montajes()
            with cerrar(anclar("/tmp/.X11-unix",tabla,False)) as disp:
                comprobar(B.enlazar_ro(disp,os.fsencode(CORE+"/tmp/.X11-unix"),0)==0)
            if autoridad:
                with cerrar(anclar(autoridad,tabla,False,True)) as auth:
                    comprobar(B.enlazar_ro(auth,os.fsencode(CORE+"/autoridad"),0)==0)
            os.environ["XAUTHORITY"]="/autoridad"
        encerrar(CORE)
        medios.biblioteca()
        os.environ["FONTCONFIG_FILE"]="/etc/fonts/fonts.conf"
        os.environ["QT_PLUGIN_PATH"]="/plugins"
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"]="/plugins/platforms"
    else:
        # Este único diálogo, sin canales al motor, puede preceder a chroot.
        # Limitar también aquí los recursos gráficos a ubicaciones locales.
        if os.environ.get("DISPLAY"):
            tabla=montajes()
            with cerrar(anclar("/tmp/.X11-unix",tabla,True)):
                pass
            if autoridad:
                credencial=anclar(autoridad,tabla,False,True)
            os.environ["XAUTHORITY"]=("/proc/self/fd/"+str(credencial) if credencial is not None else "/dev/null")
        for clave in ("HOME","XDG_CONFIG_HOME","XDG_CACHE_HOME","XDG_DATA_HOME","XDG_DATA_DIRS",
                      "XDG_RUNTIME_DIR","TMPDIR"):
            os.environ[clave]=CORE+"/vacio/ausente"
        os.environ["FONTCONFIG_FILE"]=CORE+"/etc/fonts/aviso.conf"
        os.environ["QT_PLUGIN_PATH"]=CORE+"/plugins"
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"]=CORE+"/plugins/platforms"
    comprobar(bool(os.environ.get("DISPLAY")),"PROTECCION")
    os.environ["QT_QPA_PLATFORM"]="xcb"
    comprobar(not B.solo_lectura())
    comprobar(not B.cerrar_privilegios())
    with cerrar(credencial):
        from interfaz import mostrar_interfaz
        mostrar_interfaz(sock,fallo,ajustes or {})

def servir(s_gui,control):
    """Attend the window until it closes or a new source needs new roles."""
    retorno_interrumpido=False
    try:
        atender(s_gui,control.resolver,lambda:control.relevo)
    except ConnectionError:
        # La interfaz puede terminar entre la recepción de una petición y
        # el envío de la respuesta. Cerrar todos los hijos también en ese caso.
        retorno_interrumpido=True
    finally:
        control.cerrar()
    return retorno_interrumpido

def mediador(sock,s_gui,escritor,analista,lectores,datos,auth,vigiladas):
    """Flatpak. The selector process for one source, with listing rights only."""
    comprobar(not B.solo_lectura())
    recinto.selector(vigiladas)
    vigencia()
    interrumpido=servir(s_gui,Control(escritor,analista,None,datos,auth,lectores,sock))
    enviar(sock,{"op":"fin","interrumpido":interrumpido})

def supervisar(s_gui,analista,datos,auth,ventanas,vigiladas):
    """Flatpak. Create every role again when the person picks another source.

    It never reads a file, a folder listing or a message from the window. It
    keeps the validated folders and hands each role the rules for its own one.
    """
    comprobar(not B.sin_conexiones())
    recinto.matriz(vigiladas)
    while True:
        escritor,p_esc=hijo(asignador)
        lectores,p_lectores=hijo(recinto.asignar_lectura)
        padre=p_control=None
        copias=[]
        relevo=interrumpido=False
        try:
            comprobar(inicio_hijo(lectores).get("aislado"))
            padre,p_control=hijo(mediador,s_gui,escritor,analista,lectores,datos,auth,vigiladas,
                                 conservar=(s_gui,escritor,analista,lectores))
            while True:
                q=recibir(padre)
                comprobar("_fd" not in q and "op" in q)
                if q["op"]=="fin":
                    interrumpido=q["interrumpido"]
                    break
                try:
                    if q["op"]=="catalogo":
                        recinto.preparar_catalogo()
                        antes=recinto.heredado()
                        if antes:
                            sub,pid=hijo(recinto.mudanza,antes,recinto.CARPETAS[1])
                            try:
                                # Un catálogo grande puede tardar. Un fallo no lo da por perdido.
                                comprobar(inicio_hijo(sub).get("hecho"),"CATALOGO")
                            finally:
                                terminar(sub,pid)
                        r={}
                    elif q["op"]=="ajustes":
                        recinto.guardar_ajustes(q["valores"])
                        r={}
                    elif q["op"]=="olvidar":
                        sub,pid=hijo(recinto.olvidar,q["contar"])
                        try:
                            r=inicio_hijo(sub)
                        finally:
                            terminar(sub,pid)
                    elif q["op"]=="mostrar":
                        with cerrar(recinto.carpeta_progreso()) as fd:
                            r=pedir(ventanas,"mostrar",fd=fd,ventana=q["ventana"])
                    elif q["op"]=="ordenar":
                        recinto.ordenable()
                        sub,pid=hijo(asignador,(0,))
                        copias.append(pid)
                        r={"_fd":sub.detach()}
                    elif q["op"]=="foto":
                        r=pedir(ventanas,"carpeta",i=1,ingles=q["ingles"],ventana=q["ventana"],inicio=recinto.partida())
                        if not r.get("cancelado"):
                            x=r["ruta"].rpartition(".")[2].lower()
                            r={"_fd":recinto.abrir_foto(r["ruta"]),"extension":x if x.isalnum() and len(x)<8 else ""}
                    else:
                        comprobar(q["op"]=="elegir" and q["i"] in (0,2),"SELECCION")
                        r=pedir(ventanas,"carpeta",i=q["i"],ingles=q["ingles"],ventana=q["ventana"],inicio=recinto.partida())
                        if not r.get("cancelado"):
                            recinto.conceder(q["i"],r["ruta"])
                            r={"ruta":recinto.CARPETAS[q["i"]]}
                            if q["i"]:
                                sub,pid=hijo(asignador,(2,))
                                copias.append(pid)
                                r["_fd"]=sub.detach()
                            else:
                                relevo=True
                except Exception as e:
                    detalle_prueba(e)
                    r={"error":codigo(e)}
                responder(padre,r)
        except (ConnectionError,Fallo) as e:
            detalle_prueba(e)
            relevo=False
            interrumpido=True
        finally:
            terminar(padre,p_control)
            terminar(lectores,p_lectores)
            terminar(escritor,p_esc)
            for pid in copias:
                terminar(None,pid)
        if not relevo or interrumpido:
            return interrumpido

def ejecutar():
    # Ninguna ruta personal entra en el selector hasta confirmar el sello.
    comprobar(not B.solo_ficheros_nss())
    if recinto.FLATPAK:
        try:
            recinto.preparacion()
            fallo=False
        except (Fallo,OSError,UnicodeError,ValueError):
            fallo=True
    else:
        fallo=B.espacio()
    hogar=os.environ.get("PFSORTER_USUARIO","")
    auth=os.environ.get("XAUTHORITY") or (hogar+"/.Xauthority" if hogar else "")
    if recinto.FLATPAK:
        auth=os.environ.get("XAUTHORITY","")
    if fallo:
        gui(None,auth,"FLATPAK" if recinto.FLATPAK else "NOMBRES")
        return
    basicas=[C.CDLL(n) for n in ("libresolv.so.2","librt.so.1","libpthread.so.0","libdl.so.2","libmvec.so.1","libutil.so.1")]
    datos=recursos()
    # Canales con los motores que creó el arranque. Solo los conserva el analista.
    motores=[socket.socket(fileno=200+i) for i in range(int(os.environ.pop("PFSORTER_GRAFICA","0")))]
    datos["grafica"]=bool(motores)
    datos["ajustes"]=recinto.leer_ajustes() if recinto.FLATPAK else {}
    datos["progreso"]=recinto.sitio_progreso() if recinto.FLATPAK else ""
    s_gui,p_gui=hijo(gui,auth,None,datos["ajustes"])
    ventanas=p_ventanas=None
    if recinto.FLATPAK:
        # The only role that ever talks to the desktop. No file access at all.
        ventanas,p_ventanas=hijo(portal.servidor)
        datos["ventanas"]=inicio_hijo(ventanas).get("disponible") is True
    else:
        escritor,p_esc=hijo(asignador)
    modelo=B.modelos_incluidos()
    with cerrar(modelo) as fd:
        analista,p_ia,estado=crear_analista(fd if fd>=0 else None,datos["swap"],motores)
    for s in motores:
        s.close()
    datos.update(estado)
    if recinto.FLATPAK:
        # Preserve *only* the kernel files needed to re-check already active
        # RAM-backed swap. A new device, lost grant or stale check fails closed.
        vigiladas=set()
        if not datos["swap"]:
            comprobar(not intercambio(vigiladas),"INTERCAMBIO")
        interrumpido=True
        try:
            interrumpido=supervisar(s_gui,analista,datos,auth,ventanas,vigiladas)
        finally:
            terminar(ventanas,p_ventanas)
            terminar(analista,p_ia)
            estado_gui=terminar(s_gui,p_gui)
    else:
        comprobar(not B.sin_conexiones() and not B.solo_lectura())
        control=Control(escritor,analista,p_ia,datos,auth)
        interrumpido=True
        try:
            interrumpido=servir(s_gui,control)
        finally:
            terminar(control.analista,control.pid_analista)
            terminar(escritor,p_esc)
            estado_gui=terminar(s_gui,p_gui)
    if estado_gui!=0 or interrumpido:
        # A dead UI also closes its channel. Propagate the unexpected exit
        # without writing a traceback, paths or media details to any output.
        raise SystemExit(107)
