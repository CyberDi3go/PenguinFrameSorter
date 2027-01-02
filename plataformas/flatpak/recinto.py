"""Flatpak only. Closed set of dedicated Linux mounts and distinct Landlock domains.

ES · Sustituye el módulo de compilación de escritorio en el paquete Flatpak
únicamente. No existe un selector por argumento, variable o preferencia.
La carpeta elegida en la ventana del escritorio llega por el portal de documentos.
Landlock y seccomp la mantienen en solo lectura en cada proceso que la abre.
EN · This backend is selected by the trusted builder. The app cannot switch
to it as a fallback. Only portal.py talks to the desktop, to show its folder
window. This module validates the answer and confines every role to it.
"""
import ctypes as C
import os
import re
import stat

FLATPAK=True
ID="local.pfsorter.PenguinFrameSorter"
# The runtime injects these exact values. The static launcher clears them
# before loading any interpreter or shared library. Unknown, changed or
# missing values invalidate the launch, including per-user overrides.
PLATAFORMA="runtime/org.freedesktop.Platform/x86_64/26.08"
ENTORNO={
    "ALSA_CONFIG_DIR":"/usr/share/alsa",
    "ALSA_CONFIG_PATH":"/usr/share/alsa/alsa-flatpak.conf",
    "GI_TYPELIB_PATH":"/app/lib/girepository-1.0",
    "GST_PLUGIN_SYSTEM_PATH":"/app/lib/gstreamer-1.0:/usr/lib/extensions/gstreamer-1.0:/usr/lib/x86_64-linux-gnu/codecs-extra/lib/gstreamer-1.0:/usr/lib/x86_64-linux-gnu/gstreamer-1.0",
    "PYTHONUSERBASE":"/var/data/python",
    "XDG_DATA_DIRS":"/app/share:/usr/share:/usr/share/runtime/share:/run/host/user-share:/run/host/share",
    "__EGL_EXTERNAL_PLATFORM_CONFIG_DIRS":"/etc/egl/egl_external_platform.d:/usr/lib/x86_64-linux-gnu/GL/egl/egl_external_platform.d:/usr/share/egl/egl_external_platform.d",
}
# No media, catalog or export mount is part of the installed app. A user
# must supply individual grants through Flatpak. Do not infer siblings.
HOGAR=os.environ.get("PFSORTER_USUARIO","")
CARPETAS=("","","")
ARCHIVO,LECTURA,CATALOGO,COPIAS,NAVEGAR,RAIZ_PORTAL,ORDENAR=range(7)
ACTIVAS={}
_VIRTUAL=None
# Carpeta elegida en la ventana del escritorio y carpeta privada de la aplicación.
DOCUMENTOS="/run/flatpak/doc"
PRIVADA="/var/data"
# Permiso fijo del paquete. Una sola carpeta oculta, creada para el progreso.
OCULTA="/.penguinFrameSorter"
DATOS=PRIVADA
PROPIO=DATOS+"/Catalogos"
AJUSTES="ajustes.json"
UNIDAD=0x7066
_PORTAL=_DATOS=_ANTERIOR=None
_declarada=False
FIJAS={}
HUESPED={}


def sufijo(ruta):
    """Match the full path within home or within an explicitly named volume.

    Reject top-level mount points and system paths. No filesystem operation
    before every grant has been parsed and cross-checked. The kernel mount
    table is checked separately, including the actual read-only flag.
    """
    from base import comprobar
    prefijos=((HOGAR+"/",0),("/run/media/",2),("/media/",2),("/mnt/",1))
    for prefijo,omitir in prefijos:
        if ruta.startswith(prefijo):
            partes=ruta[len(prefijo):].split("/")
            comprobar(len(partes)>omitir and len(partes)<=248)
            comprobar(all(k and k==k.strip() and not k.startswith(".") and
                          len(os.fsencode(k))<=255 for k in partes))
            return "/"+"/".join(partes[omitir:])
    comprobar(False)


def autorizadas(valor):
    """Parse effective grants without interpreting unknown GKeyFile escapes.

    The only supported profiles are no paths, one read-only tree, that
    tree with a dedicated catalog, and optionally a separate copy target.
    With the fixed progress folder, the copy target needs no catalog grant.
    Order in the metadata is immaterial. Disallow ambiguous or duplicate
    grants, writable media, path expansion, host/home aliases and :create.
    The single exception is the fixed progress folder declared by the package.
    """
    from base import comprobar
    from rutas import cruza
    import unicodedata
    comprobar(HOGAR.startswith("/") and HOGAR.count("/")>=2 and
              all(k and k not in (".","..") for k in HOGAR[1:].split("/")))
    listado=valor.removesuffix(";").split(";") if valor else []
    global _declarada
    propias=[r for r in listado if r in ("~"+OCULTA+":create",HOGAR+OCULTA+":create")]
    comprobar(len(propias)<=1)
    _declarada=bool(propias)
    listado=[r for r in listado if r not in propias]
    comprobar(len(listado)<=3)
    elegidas=["","",""]
    canon=[]
    for regla in listado:
        lectura=regla.endswith(":ro")
        p=regla.removesuffix(":ro") if lectura else regla.removesuffix(":rw")
        if p.startswith("~/"):
            p=HOGAR+p[1:]
        comprobar(p.isprintable() and len(os.fsencode(p))<4096 and
                  not any(x in p for x in (":",";","\\","//")))
        sufijo(p)
        k=0 if lectura else {"Catalogos":1,"Copias":2}.get(p.rpartition("/")[2])
        comprobar(k is not None and not elegidas[k])
        plegada=unicodedata.normalize("NFC",p.casefold())
        comprobar(not any(cruza(plegada,t) for t in canon))
        canon.append(plegada)
        elegidas[k]=p
    # The package's own progress folder stands in for a dedicated catalog.
    previas=(elegidas[0],elegidas[1] or _declarada,elegidas[2])
    comprobar(all(previas[:max((i+1 for i,r in enumerate(elegidas) if r),default=0)]))
    return tuple(elegidas)


def comprobar_contexto(texto):
    """Only accept the known installed app and its exact access profile.

    Policies outside Context, including D-Bus rules, are separate GKeyFile
    sections. A request to persist a path is a separate Context key. Reject
    both before looking at any collection, catalog or export mount.
    """
    from base import comprobar
    comprobar(0<len(texto)<=65536 and "\0" not in texto)
    seccion=""
    esperadas={"[Environment]":set(ENTORNO),"[Application]":{"name","runtime"},"[Instance]":set(),
               "[Context]":{"shared","sockets","features","devices","filesystems"}}
    vistas=set()
    claves={}
    for linea in texto.splitlines():
        if not linea or linea.startswith("#"):
            continue
        if linea.startswith("["):
            comprobar(linea in esperadas and linea not in vistas)
            seccion=linea
            vistas.add(linea)
            continue
        comprobar(seccion and "=" in linea)
        if seccion=="[Instance]":
            continue
        k,_,v=linea.partition("=")
        comprobar(k in esperadas[seccion] and k not in claves)
        claves[k]=v
    comprobar(vistas==esperadas.keys())
    comprobar(claves.get("name")==ID and claves.get("runtime")==PLATAFORMA)
    comprobar(all(claves.get(k)==v for k,v in ENTORNO.items()))
    def habilitado(k):
        return {s for s in claves.get(k,"").split(";") if s and not s.startswith("!")}
    comprobar(not any(habilitado(k) for k in ("shared","features")))
    # The graphics card and no other device. Only the engine started by the
    # launcher can use it. Every role here has already lost that right.
    comprobar(habilitado("devices")<={"dri"})
    comprobar(habilitado("sockets")=={"x11"})
    return autorizadas(claves.get("filesystems",""))


def preparacion():
    """Only trust a read-only installation with the declared offline context."""
    from base import ROOT,CORE,B,comprobar
    from rutas import montajes,anclar,cruza,LOCALES
    global CARPETAS
    comprobar(ROOT=="/app/bin" and CARPETAS==("","",""))
    comprobar(B.pf_preparar()==0,"NOMBRES")
    comprobar(not ACTIVAS)
    with open("/.flatpak-info",encoding="utf-8") as f:
        solicitadas=comprobar_contexto(f.read(65537))
    with open("/proc/net/dev",encoding="ascii") as f:
        interfaces=[s.split(":",1)[0].strip() for s in list(f)[2:] if s.strip()]
    comprobar(interfaces==["lo"])
    global _VIRTUAL
    tabla=montajes()
    # Bubblewrap pivots into its own tmpfs. The kernel reports this root as
    # /newroot on current Flatpak, not a bind mount of the user's home.
    virtual=[(n,t) for n,t in tabla.items() if t[0]=="/"]
    comprobar(len(virtual)==1 and _VIRTUAL is None,"MONTAJE")
    n,t=virtual[0]
    comprobar(t[1]=="tmpfs" and t[3] in ("/","/newroot") and t[4]=="tmpfs","LOCAL")
    comprobar({"nodev","nosuid"}<=set(t[5].split(",")),"LOCAL")
    _VIRTUAL=(n,t)
    for sitio in ("/app","/usr"):
        t=[x for x in tabla.values() if x[0]==sitio]
        comprobar(len(t)==1 and t[0][1] in LOCALES and os.statvfs(sitio).f_flag&os.ST_RDONLY,"LOCAL")
    comprobar(os.statvfs(CORE).f_flag&os.ST_RDONLY)
    # Validate mount identity, underlying subpath, read-only status and
    # collisions before granting the selector, writer or a reader access.
    for i,ruta in enumerate(solicitadas):
        if not ruta:
            continue
        puntos=[n for n,d in tabla.items() if d[0]==ruta]
        comprobar(len(puntos)==1,"MONTAJE")
        n=puntos[0]
        _,fs,dev,raiz,dispositivo,opciones=tabla[n]
        comprobar(fs in LOCALES and raiz.endswith(sufijo(ruta)),"LOCAL")
        comprobar((opciones.split(",",1)[0]=="ro")== (i==0),"PERMISO")
        for otro,(_,tipo,unidad,real,origen,_) in tabla.items():
            # Inspect the kernel table only. Opening even a read-only alias
            # to ask about it could activate an unrelated mount.
            misma=unidad==dev or (fs==tipo=="btrfs" and dispositivo==origen)
            comprobar(otro==n or not misma or not cruza(real,raiz),"SOLAPA")
        # No nested mount inside the grant, even on a different device.
        comprobar(not any(d[0].startswith(ruta+"/") for d in tabla.values()),"MONTAJE")
    # Publish grants only when the complete set of mount identities is valid.
    aprovisionar(solicitadas,tabla,anclar)
    CARPETAS=solicitadas
    reconocer(tabla)
    asignar_catalogo()


def reconocer(tabla):
    """The document mount, the private data folder and the progress folder.

    The document mount only contains folders the person chose for this app in
    the desktop window. The first two need no permission. The progress folder
    is a fixed grant for that exact name. Without it the private one is used.
    """
    from base import B,UNIDADES,DIR,comprobar
    from rutas import LOCALES
    global _PORTAL,_DATOS,_ANTERIOR,DATOS,PROPIO
    comprobar(_PORTAL is None and _DATOS is None)
    casa=HOGAR+OCULTA if _declarada else ""
    for sitio in (DOCUMENTOS,PRIVADA,*([casa] if casa else [])):
        puntos=[(n,d) for n,d in tabla.items() if d[0]==sitio]
        if len(puntos)!=1:
            continue
        n,d=puntos[0]
        opciones=set(d[5].split(","))
        if not {"rw","nodev","nosuid"}<=opciones:
            continue
        fd=os.open(sitio,DIR)
        try:
            t=os.fstat(fd)
            if B.montaje(fd)!=n or t.st_uid!=os.getuid() or t.st_mode&0o022:
                continue
        finally:
            os.close(fd)
        if sitio==DOCUMENTOS and d[1]=="fuse.portal" and d[3]=="/by-app/"+ID:
            _PORTAL=(n,d)
            # The kernel numbers this mount anew at each login. Files keep a
            # stable signature so that a saved analysis can be resumed.
            UNIDADES[t.st_dev]=UNIDAD
        elif sitio==PRIVADA and d[1] in LOCALES and d[3].endswith("/.var/app/"+ID+"/data"):
            _DATOS=(n,d)
        elif sitio==casa and d[1] in LOCALES and d[3].endswith(OCULTA) and \
                not any(x[0].startswith(casa+"/") for x in tabla.values()):
            _ANTERIOR,_DATOS=_DATOS,(n,d)
            DATOS=casa
            PROPIO=casa+"/Catalogos"


def elegible():
    return _PORTAL is not None


def es_portal(n,datos):
    return _PORTAL is not None and _PORTAL==(n,datos)


def entregada(p,n,datos):
    """A path inside a folder chosen in the desktop window in this session."""
    from rutas import debajo
    return es_portal(n,datos) and any(debajo(p,r) for r in HUESPED if r.startswith(DOCUMENTOS+"/"))


def protegida(fd):
    """Read-only at mount level, or a chosen folder for a Landlock-bound role."""
    from base import B
    return bool(os.fstatvfs(fd).f_flag&os.ST_RDONLY) or (_PORTAL is not None and B.montaje(fd)==_PORTAL[0])


def visible(p):
    """The path as the person knows it. Never used to open anything."""
    from rutas import debajo
    for r,h in HUESPED.items():
        if debajo(p,r):
            return h+p[len(r):]
    return p


def partida():
    """Where the desktop window starts: next to the chosen photos, or at home.

    Only a folder known to exist. A name the desktop remembers may be gone.
    """
    p=CARPETAS[0]
    if p in ACTIVAS and os.path.isdir(p):
        cerca=visible(p).rpartition("/")[0]
        if sitio_valido(cerca):
            return cerca
    return HOGAR if HOGAR.startswith("/") else "/"


def interna(p):
    from rutas import debajo
    if type(p) is str:
        for r,h in HUESPED.items():
            if debajo(p,h):
                return r+p[len(h):]
    return p


def asignar_catalogo():
    """Use the private app folder unless a Catalogos folder was granted.

    One catalog per source. The directory is only created when a session
    needs it, so a memory-only session leaves nothing behind.
    """
    import hashlib
    global CARPETAS
    actual=CARPETAS[1]
    if actual and not actual.startswith(PROPIO+"/"):
        return
    if actual:
        ACTIVAS.pop(actual)
        HUESPED.pop(actual)
    nueva=""
    if _DATOS and CARPETAS[0]:
        # The same folder has another identity when it arrives through the portal.
        via="portal" if CARPETAS[0] in HUESPED else "permiso"
        clave=hashlib.sha256(os.fsencode(via+"\0"+visible(CARPETAS[0]))).hexdigest()[:24]
        nueva=PROPIO+"/"+clave
        ACTIVAS[nueva]=_DATOS
        HUESPED[nueva]=(nueva if DATOS!=PRIVADA else HOGAR+"/.var/app/"+ID+"/data/Catalogos/"+clave)
    CARPETAS=(CARPETAS[0],nueva,CARPETAS[2])


def preparar_catalogo():
    """Create the catalog folder in the private app data. Never elsewhere."""
    from base import B,RUTA,comprobar
    p=CARPETAS[1]
    if not p.startswith(PROPIO+"/"):
        return
    fd=os.open(DATOS,RUTA|os.O_DIRECTORY)
    try:
        for nombre in p[len(DATOS)+1:].split("/"):
            try:
                os.mkdir(nombre,0o700,dir_fd=fd)
            except FileExistsError:
                pass
            sig=os.open(nombre,RUTA|os.O_DIRECTORY,dir_fd=fd)
            os.close(fd)
            fd=sig
            t=os.fstat(fd)
            comprobar(t.st_uid==os.getuid() and not t.st_mode&0o077 and B.montaje(fd)==_DATOS[0],"CATALOGO")
    finally:
        os.close(fd)


LIBRO="Catalogo PenguinFrameSorter"
# Copias a medio hacer de un catálogo anterior. «.traslado» es la de la primera 2.0.
RESTOS=(".traslado-base",".traslado-diario")
RESTO_ANTIGUO=".traslado"


def heredado():
    """A catalog of 1.0.1 for this source that has not been brought here yet."""
    p=CARPETAS[1]
    if _ANTERIOR is None or not p.startswith(PROPIO+"/"):
        return ""
    antes=PRIVADA+"/Catalogos/"+p[len(PROPIO)+1:]+"/"+LIBRO
    return antes if os.path.isfile(antes+"/memoria.sqlite") and not os.path.lexists(p+"/"+LIBRO+"/memoria.sqlite") else ""


def mudanza(sock,antes,nuevo):
    """Copy one closed catalog. A role with these two folders and nothing else.

    The old one stays as it was. The rules of this role cannot rename a folder,
    so each file is copied under a temporary name and renamed in its own folder.
    The database goes last. Until it is there, the whole copy is done again.
    """
    import fcntl
    from base import B,DIR,RUTA,comprobar,cerrar,enviar,proteger
    limitar([(antes,LECTURA),(nuevo,CATALOGO)])
    proteger(lectura=False)
    with cerrar(os.open(antes,DIR)) as a,cerrar(os.open(nuevo,RUTA|os.O_DIRECTORY)) as b:
        fcntl.flock(a,fcntl.LOCK_EX|fcntl.LOCK_NB)
        base,diario="memoria.sqlite","memoria.sqlite-journal"
        nombres=set(os.listdir(a))
        comprobar(base in nombres and nombres<={base,diario},"CATALOGO")
        try:
            os.mkdir(LIBRO,0o700,dir_fd=b)
        except FileExistsError:
            pass
        with cerrar(os.open(LIBRO,DIR,dir_fd=b)) as t:
            comprobar(os.fstat(t).st_uid==os.getuid() and set(os.listdir(t))<={diario,*RESTOS},"CATALOGO")
            for n in os.listdir(t):
                os.unlink(n,dir_fd=t)
            for n,temporal in zip((base,diario),RESTOS):
                if n not in nombres:
                    continue
                with cerrar(os.open(n,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=a)) as x, \
                     cerrar(os.open(temporal,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=t)) as y:
                    comprobar(stat.S_ISREG(os.fstat(x).st_mode) and os.fstat(x).st_uid==os.getuid(),"CATALOGO")
                    while bloque:=os.read(x,1<<20):
                        while bloque:
                            bloque=bloque[os.write(y,bloque):]
                    os.fsync(y)
                    comprobar(os.fstat(x).st_size==os.fstat(y).st_size,"CATALOGO")
            if diario in nombres:
                os.rename(RESTOS[1],diario,src_dir_fd=t,dst_dir_fd=t)
                os.fsync(t)
            os.rename(RESTOS[0],base,src_dir_fd=t,dst_dir_fd=t)
            os.fsync(t)
    enviar(sock,{"hecho":True})


GUARDADOS=("memoria.sqlite-journal","memoria.sqlite",*RESTOS)


def olvidar(sock,contar):
    """Delete the saved progress of every source, or only count it.

    It is a role with our own folder and nothing else, so it cannot reach a photo.
    Only the fixed file names of a catalog are removed. A catalog in use, or a
    folder with anything else inside, is left as it is and counted apart."""
    import fcntl
    from base import B,DIR,Fallo,cerrar,comprobar,enviar,proteger
    limitar([(DATOS,CATALOGO)])
    proteger(lectura=False)
    r=dict(carpetas=0,bytes=0,fuera=0)
    try:
        raiz=os.open(PROPIO,DIR|os.O_NOFOLLOW)
    except FileNotFoundError:
        enviar(sock,r)
        return
    with cerrar(raiz):
        comprobar(B.montaje(raiz)==_DATOS[0],"CATALOGO")
        for clave in sorted(os.listdir(raiz)):
            if not re.fullmatch("[0-9a-f]{24}",clave):
                continue
            try:
                with cerrar(os.open(clave,DIR|os.O_NOFOLLOW,dir_fd=raiz)) as a,cerrar(os.open(LIBRO,DIR|os.O_NOFOLLOW,dir_fd=a)) as b:
                    fcntl.flock(b,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    comprobar(os.fstat(b).st_uid==os.getuid() and B.montaje(b)==_DATOS[0],"CATALOGO")
                    nombres=os.listdir(b)
                    comprobar(set(nombres)<=set(GUARDADOS),"CATALOGO")
                    fichas=[os.stat(n,dir_fd=b,follow_symlinks=False) for n in nombres]
                    comprobar(all(stat.S_ISREG(t.st_mode) and t.st_uid==os.getuid() for t in fichas),"CATALOGO")
                    if not nombres:
                        continue
                    if not contar:
                        for n in GUARDADOS:
                            if n in nombres:
                                os.unlink(n,dir_fd=b)
                        os.fsync(b)
                    r["carpetas"]+=1
                    r["bytes"]+=sum(t.st_size for t in fichas)
            except FileNotFoundError:
                continue
            except (OSError,Fallo):
                r["fuera"]+=1
    enviar(sock,r)


def vaciar_resto(raiz):
    """Empty the unfinished copy left by the first 2.0. It is our own duplicate.

    The folder itself stays, since no role here may remove one.
    """
    from base import DIR,cerrar,comprobar
    try:
        fd=os.open(RESTO_ANTIGUO,DIR|os.O_NOFOLLOW,dir_fd=raiz)
    except FileNotFoundError:
        return
    with cerrar(fd):
        nombres=os.listdir(fd)
        comprobar(set(nombres)<={"memoria.sqlite","memoria.sqlite-journal"},"ESPACIO_PROPIO")
        for n in nombres:
            os.unlink(n,dir_fd=fd)


VALORES={"tema":("oscuro","claro","negro"),"idioma":("es","en"),"zoom":(0,100,125,150,175,200,250,300),
         "aumento":(50,65,80,90,100,110,125,150,175,200),"calculo":("auto","cpu"),
         "potencia":("auto","maxima","ligera"),
         "ocultar":(False,True),"subcarpetas":(False,True),"asistente":(False,True),"repaso":(False,True),
         "paginas":(False,True),"barra":(False,True)}

def leer_ajustes():
    """Interface choices only. Anything unexpected is ignored as a whole."""
    import json
    from base import cerrar
    if not _DATOS:
        return {}
    try:
        with cerrar(os.open(DATOS+"/"+AJUSTES,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)) as fd:
            t=os.fstat(fd)
            if not stat.S_ISREG(t.st_mode) or t.st_uid!=os.getuid() or not 0<t.st_size<=1024:
                return {}
            d=json.loads(os.read(fd,1025).decode("ascii"))
        return d if type(d) is dict and all(k in VALORES and any(type(v) is type(x) and v==x for x in VALORES[k])
                                            for k,v in d.items()) else {}
    except (OSError,ValueError,RecursionError):
        return {}


def guardar_ajustes(d):
    """Atomic replacement of the small settings file. No paths and no names."""
    import json
    from base import cerrar,comprobar
    comprobar(_DATOS and type(d) is dict and all(k in VALORES and any(type(v) is type(x) and v==x for x in VALORES[k])
                                                 for k,v in d.items()),"SELECCION")
    with cerrar(os.open(DATOS,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)) as b:
        with cerrar(os.open("."+AJUSTES,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=b)) as y:
            os.write(y,json.dumps(d,sort_keys=True).encode("ascii"))
            os.fsync(y)
        os.rename("."+AJUSTES,AJUSTES,src_dir_fd=b,dst_dir_fd=b)


def sitio_progreso():
    """The folder as the person knows it. Empty when progress cannot be saved."""
    return "" if not _DATOS else DATOS if DATOS!=PRIVADA else HOGAR+"/.var/app/"+ID+"/data"


def carpeta_progreso():
    """One fixed descriptor inside our own folder, for the file manager."""
    from base import comprobar,B
    comprobar(_DATOS,"VENTANA")
    try:
        os.mkdir(PROPIO,0o700)
    except FileExistsError:
        pass
    # The desktop refuses a descriptor opened without following links, and also one
    # that could write. A plain O_PATH descriptor of a writable folder counts as such.
    comprobar(stat.S_ISDIR(os.lstat(PROPIO).st_mode),"VENTANA")
    fd=os.open(PROPIO,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    comprobar(B.montaje(fd)==_DATOS[0],"VENTANA")
    return fd


def sitio_valido(h):
    """Accept a specific folder. Refuse a whole home, system or hidden path."""
    from rutas import debajo
    if not (h.startswith("/") and h.isprintable() and len(os.fsencode(h))<4096):
        return False
    partes=h[1:].split("/")
    if not all(k and k==k.strip() and not k.startswith(".") and "\\" not in k for k in partes):
        return False
    if debajo(HOGAR,h):
        return False
    for medio in ("/run/media","/media","/mnt"):
        if debajo(h,medio):
            return len(partes)>={"/run/media":4,"/media":2,"/mnt":1}[medio]
    return partes[0] not in ("bin","boot","dev","efi","etc","lib","lib32","lib64","opt","proc","root",
                             "run","sbin","sys","tmp","usr","var")


def conceder(i,ruta,resuelta=False):
    """Validate one folder chosen by the person and make it the active one.

    The supervisor holds the only copy of this state. Roles are created later
    with rules for this exact folder. A refused folder leaves all unchanged.
    """
    from base import comprobar
    comprobar(i in (0,2) and type(ruta) is str)
    previas=(CARPETAS,dict(ACTIVAS),dict(HUESPED))
    if ruta==CARPETAS[i] and ruta in ACTIVAS:
        return
    comprobar(elegible(),"VENTANA")
    fija=FIJAS.get(i)
    if fija and fija[0]==ruta:
        # The desktop returns the plain path of a folder granted at launch.
        return activar(i,ruta,ruta,fija[1],previas)
    comprobar(re.fullmatch(re.escape(DOCUMENTOS)+r"/[0-9a-zA-Z_-]{1,64}/[^/\0]+",
              ruta.replace("/run/user/%d/doc/"%os.getuid(),DOCUMENTOS+"/",1)),"SITIO")
    ruta=ruta.replace("/run/user/%d/doc/"%os.getuid(),DOCUMENTOS+"/",1)
    if not resuelta:
        # The window may return a link name. The portal holds one real folder.
        # The selector process receives the resolved path and cannot list it.
        try:
            base=ruta.rpartition("/")[0]
            nombre,=os.listdir(base)
            ruta=base+"/"+nombre
        except (OSError,ValueError):
            comprobar(False,"VENTANA")
    try:
        h=os.fsdecode(os.getxattr(ruta,"user.document-portal.host-path",follow_symlinks=False).rstrip(b"\0"))
    except OSError:
        comprobar(False,"VENTANA")
    comprobar(sitio_valido(h),"SITIO")
    activar(i,ruta,h,_PORTAL,previas)


def abrir_foto(ruta):
    """One photo the person picked in the desktop window, opened read-only.

    Only its descriptor travels on. Nobody else learns its path and no role
    gains a rule for it, so closing the descriptor ends the access.
    """
    from base import comprobar
    comprobar(type(ruta) is str and elegible(),"VENTANA")
    ruta=ruta.replace("/run/user/%d/doc/"%os.getuid(),DOCUMENTOS+"/",1)
    comprobar(re.fullmatch(re.escape(DOCUMENTOS)+r"/[0-9a-zA-Z_-]{1,64}/[^/\0]+",ruta),"VENTANA")
    try:
        fd=os.open(ruta,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC|os.O_NOATIME)
    except OSError:
        comprobar(False,"ADJUNTA")
    t=os.fstat(fd)
    if not stat.S_ISREG(t.st_mode) or not 0<t.st_size<=512<<20:
        os.close(fd)
        comprobar(False,"ADJUNTA")
    return fd


def activar(i,ruta,h,entrada,previas):
    from base import comprobar,cerrar,identidad
    from rutas import montajes,anclar,cruza
    import unicodedata
    global CARPETAS
    plegar=lambda p:unicodedata.normalize("NFC",p.casefold())
    if i==0:
        # A new source drops the previous one before anything else is checked,
        # and the copies folder chosen for it. Copies are chosen when exporting.
        HUESPED.pop(CARPETAS[0],None)
        ACTIVAS.pop(CARPETAS[0],None)
        if CARPETAS[2] in HUESPED:
            HUESPED.pop(CARPETAS[2])
            ACTIVAS.pop(CARPETAS[2],None)
            CARPETAS=(CARPETAS[0],CARPETAS[1],"")
    elif CARPETAS[2]:
        HUESPED.pop(CARPETAS[2],None)
        ACTIVAS.pop(CARPETAS[2],None)
    otra=CARPETAS[2-i]
    try:
        comprobar(ruta!=otra and not (otra and cruza(plegar(h),plegar(visible(otra)))),"SOLAPA")
        if entrada==_PORTAL:
            HUESPED[ruta]=h
        ACTIVAS[ruta]=entrada
        tabla=montajes()
        comprobar(tabla.get(entrada[0])==entrada[1],"CAMBIO")
        with cerrar(anclar(ruta,tabla)) as fd:
            t=os.fstat(fd)
            comprobar(identidad(t)==identidad(os.stat(ruta,follow_symlinks=False)),"CAMBIO")
            if i:
                comprobar(t.st_uid==os.getuid() and not t.st_mode&0o022,"DESTINO_LOCAL")
        CARPETAS=(ruta if not i else CARPETAS[0],CARPETAS[1],ruta if i else CARPETAS[2])
        if not i:
            asignar_catalogo()
    except BaseException:
        CARPETAS=previas[0]
        for actual,previo in ((ACTIVAS,previas[1]),(HUESPED,previas[2])):
            actual.clear()
            actual.update(previo)
        raise


def independientes(rutas):
    """Compare real locations. One portal mount hides where folders live."""
    from base import comprobar
    from rutas import cruza
    import unicodedata
    reales=[unicodedata.normalize("NFC",visible(p).casefold()) for p in rutas]
    comprobar(not any(cruza(a,b) for k,a in enumerate(reales) for b in reales[:k]),"SOLAPA")


def matriz(vigiladas=()):
    """The supervisor that starts the roles. Folders only, never the rest.

    Each role intersects these rules with its own single folder and mode.
    """
    from base import CORE
    reglas=[(CORE,LECTURA),("/proc",LECTURA)]+[(p,ARCHIVO) for p in vigiladas]
    for i,p in enumerate(CARPETAS):
        if p in ACTIVAS and p not in HUESPED:
            reglas.append((p,CATALOGO if i else LECTURA))
    if _PORTAL:
        reglas.append((DOCUMENTOS,RAIZ_PORTAL))
    if _DATOS:
        reglas.append((DATOS,CATALOGO))
    if _ANTERIOR:
        reglas.append((PRIVADA,CATALOGO))
    limitar(reglas)


def aprovisionar(solicitadas,tabla,anclar):
    try:
        for i,ruta in enumerate(solicitadas):
            if ruta:
                n,=[n for n,d in tabla.items() if d[0]==ruta]
                ACTIVAS[ruta]=(n,tabla[n])
                verificar_anclaje(i,ruta,n,tabla,anclar)
                FIJAS[i]=(ruta,ACTIVAS[ruta])
    except BaseException:
        ACTIVAS.clear()
        FIJAS.clear()
        raise


def verificar_anclaje(i,ruta,n,tabla,anclar):
    from base import B,comprobar
    fd=anclar(ruta,tabla)
    try:
        t=os.fstat(fd)
        comprobar(B.montaje(fd)==n and (bool(os.fstatvfs(fd).f_flag&os.ST_RDONLY)==(i==0)),"PERMISO")
        if i:
            comprobar(t.st_uid==os.getuid() and not t.st_mode&0o022,"DESTINO_LOCAL")
    finally:
        os.close(fd)


def concedido(sitio,n,datos):
    if sitio=="/":
        return _VIRTUAL==(n,datos)
    return ACTIVAS.get(sitio)==(n,datos) or (sitio==DATOS and _DATOS==(n,datos))


def comprobar_ruta(p,i):
    from base import comprobar
    comprobar(type(i) is int and i in (0,1,2) and type(p) is str and
              p==CARPETAS[i] and p in ACTIVAS,"PERMISO")


SUJETOS=[]


def limitar(elementos,sujetos=None):
    """Apply the rules. Files in /proc get a new inode once the kernel drops

    them from its cache, and the rule would no longer match. `sujetos` keeps
    their path descriptors open, which cannot read anything by themselves.
    """
    from base import B,comprobar,RUTA
    abiertos=[]
    fds=[]
    tipos=[]
    try:
        for raiz,modo in elementos:
            if type(raiz)==int:
                fd=raiz
            else:
                fd=os.open(raiz,RUTA)
                abiertos.append(fd)
            fds.append(fd)
            tipos.append(modo)
        n=len(fds)
        vector=C.c_int*n
        comprobar(not B.pf_restringir(n,vector(*fds),vector(*tipos)))
        if sujetos is not None:
            sujetos.extend(abiertos)
            abiertos=[]
    finally:
        for fd in abiertos:
            os.close(fd)


def asignador(indices=(1,2)):
    from base import CORE
    os.chdir(CORE+"/vacio")
    limitar([(DATOS if CARPETAS[i].startswith(PROPIO+"/") else CARPETAS[i],(ORDENAR,CATALOGO,COPIAS)[i])
             for i in indices if CARPETAS[i] in ACTIVAS])


def selector(vigiladas=()):
    from base import comprobar
    rutas=[(CARPETAS[0],NAVEGAR)] if CARPETAS[0] in ACTIVAS else []
    rutas.extend((p,ARCHIVO) for p in ("/proc/self/mountinfo","/proc/swaps"))
    for p in vigiladas:
        comprobar(re.fullmatch(r"/sys/block/zram[0-9]{1,10}/backing_dev",p))
        rutas.append((p,ARCHIVO))
    limitar(rutas,SUJETOS)


def ordenable():
    """Only a folder picked in the desktop window can be sorted in place.

    One granted at launch stays read-only, as its own permission says.
    """
    from base import comprobar
    comprobar(CARPETAS[0] in HUESPED and CARPETAS[0] in ACTIVAS,"ORDEN_SITIO")


def solo_origen():
    raiz=CARPETAS[0]
    limitar([(raiz,LECTURA)] if raiz in ACTIVAS else [])


def verificar_modelos(disponibles):
    from base import comprobar
    from conceptos import ARCHIVOS_MODELOS
    comprobar(type(disponibles) is dict and disponibles.keys()==set(ARCHIVOS_MODELOS) and
              all(v is True for v in disponibles.values()),"MODELO")


def espacio_propio(modo,fd):
    """Check only the top level, after confinement to the selected workspace.

    No opening pre-existing entries, following links or inferring ownership
    from a directory name alone. Resume still requires a matching identity.
    """
    from base import DIR,NA,comprobar,cerrar,huella
    comprobar(modo in (CATALOGO,COPIAS))
    with cerrar(os.open(".",DIR|NA,dir_fd=fd)) as raiz, os.scandir(raiz) as lista:
        inicial=huella(os.fstat(raiz))
        for i,entrada in enumerate(lista):
            nombre=entrada.name
            comprobar(i<4096 and (nombre in (LIBRO,"Informes PenguinFrameSorter",RESTO_ANTIGUO) if modo==CATALOGO
                      else re.fullmatch("PenguinFrameSorter-[0-9a-f]{24}",nombre)),"ESPACIO_PROPIO")
            t=entrada.stat(follow_symlinks=False)
            comprobar(stat.S_ISDIR(t.st_mode) and t.st_uid==os.getuid() and
                      not t.st_mode&0o7077,"ESPACIO_PROPIO")
        comprobar(huella(os.fstat(raiz))==inicial,"CAMBIO")


def comprobar_lector():
    """Positive and negative controls using only our own public module."""
    import errno
    from base import CORE,SOLO,cerrar,comprobar
    testigo=CORE+"/app/base.py"
    with cerrar(os.open(testigo,SOLO)) as fd:
        comprobar(stat.S_ISREG(os.fstat(fd).st_mode))
    solo_origen()
    try:
        fd=os.open(testigo,SOLO)
    except PermissionError as e:
        comprobar(e.errno==errno.EACCES)
    else:
        os.close(fd)
        comprobar(False)


def asignar_lectura(sock):
    """Only the source side can spawn readers. No path, model or output access via IPC."""
    from base import B,atender,comprobar,enviar,hijo,terminar,vigencia
    from rutas import lector
    comprobar(not B.solo_lectura())
    # Forked after the no-network filter and its own read-only filter. Landlock is inherited
    # by each child, which intersects it with the selected directory descriptor.
    comprobar_lector()
    vigencia()
    pid=None
    def cerrar():
        nonlocal pid
        if pid is not None:
            terminar(None,pid)
            pid=None
    def atender_lector(q):
        nonlocal pid
        vigencia()
        if q["op"] in ("fin","liberar"):
            cerrar()
            return {}
        comprobar(pid is None and set(q)=={"op","_fd","perfil"} and q["op"]=="lector")
        comprobar(type(q["perfil"]) is dict and CARPETAS[0] in ACTIVAS)
        fd=q["_fd"]
        comprobar(stat.S_ISDIR(os.fstat(fd).st_mode) and B.montaje(fd)==ACTIVAS[CARPETAS[0]][0])
        comprobar(protegida(fd),"PERMISO")
        canal,pid=hijo(lector,fd,None,q["perfil"],conservar=(fd,))
        return {"_fd":canal.detach()}
    enviar(sock,{"aislado":True})
    try:
        atender(sock,atender_lector)
    finally:
        cerrar()


def datos(fd,modo):
    from base import comprobar
    t=os.fstat(fd)
    comprobar(stat.S_ISDIR(t.st_mode))
    if modo==LECTURA:
        comprobar(protegida(fd),"PERMISO")
    os.fchdir(fd)
    limitar([(fd,modo)])
    os.close(fd)


def modelos(fd):
    from base import CORE,ROOT,B,comprobar,identidad
    comprobar(fd is not None,"MODELO")
    comprobar(identidad(os.stat(ROOT+"/modelos",follow_symlinks=False))==identidad(os.fstat(fd)))
    comprobar(os.fstatvfs(fd).f_flag&os.ST_RDONLY)
    os.chdir(CORE)
    limitar([(CORE,LECTURA),("/usr",LECTURA),(fd,LECTURA)])
    os.close(fd)
    os.environ["LIBHEIF_PLUGIN_PATH"]=CORE+"/lib/heif"
    os.environ["PFSORTER_MODELOS"]=ROOT+"/modelos"


def interfaz(autoridad,fallo):
    from base import CORE,Fallo,comprobar
    reglas=[(CORE,LECTURA),("/usr",LECTURA)]
    if autoridad:
        comprobar(autoridad=="/run/flatpak/Xauthority")
        reglas.append((autoridad,ARCHIVO))
    os.chdir(CORE)
    try:
        limitar(reglas)
    except Fallo:
        # Older kernels may not implement the required Landlock ABI. The
        # blocked-start dialog is the only UI with no channel to any service.
        if not fallo:
            raise
    os.environ["XAUTHORITY"]=autoridad or "/dev/null"
    os.environ["FONTCONFIG_FILE"]=CORE+"/etc/fonts/aviso.conf"
    os.environ["QT_PLUGIN_PATH"]=CORE+"/plugins"
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"]=CORE+"/plugins/platforms"
