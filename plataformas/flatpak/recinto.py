"""Flatpak only. Closed set of dedicated Linux mounts and distinct Landlock domains.

ES · Sustituye el módulo de compilación de escritorio en el paquete Flatpak
únicamente. No existe un selector por argumento, variable o preferencia.
EN · This backend is selected by the trusted builder. The app cannot switch
to it as a fallback. No code talks to the host bus or requests portal access.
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
ARCHIVO,LECTURA,CATALOGO,COPIAS,NAVEGAR=range(5)
ACTIVAS={}
_VIRTUAL=None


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
    Order in the metadata is immaterial. Disallow ambiguous or duplicate
    grants, writable media, path expansion, host/home aliases and :create.
    """
    from base import comprobar
    from rutas import cruza
    import unicodedata
    comprobar(HOGAR.startswith("/") and HOGAR.count("/")>=2 and
              all(k and k not in (".","..") for k in HOGAR[1:].split("/")))
    listado=valor.removesuffix(";").split(";") if valor else []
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
    comprobar(all(elegidas[:len(listado)]))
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
    comprobar(not any(habilitado(k) for k in ("shared","devices","features")))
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


def aprovisionar(solicitadas,tabla,anclar):
    try:
        for i,ruta in enumerate(solicitadas):
            if ruta:
                n,=[n for n,d in tabla.items() if d[0]==ruta]
                ACTIVAS[ruta]=(n,tabla[n])
                verificar_anclaje(i,ruta,n,tabla,anclar)
    except BaseException:
        ACTIVAS.clear()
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
    return ACTIVAS.get(sitio)==(n,datos)


def comprobar_ruta(p,i):
    from base import comprobar
    comprobar(type(i) is int and i in (0,1,2) and type(p) is str and
              p==CARPETAS[i] and p in ACTIVAS,"PERMISO")


def limitar(elementos):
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
    finally:
        for fd in abiertos:
            os.close(fd)


def asignador():
    from base import CORE
    os.chdir(CORE+"/vacio")
    limitar([(r,i+1) for i,r in enumerate(CARPETAS) if i and r in ACTIVAS])


def selector(vigiladas=()):
    from base import comprobar
    rutas=[(CARPETAS[0],NAVEGAR)] if CARPETAS[0] in ACTIVAS else []
    rutas.extend((p,ARCHIVO) for p in ("/proc/self/mountinfo","/proc/swaps"))
    for p in vigiladas:
        comprobar(re.fullmatch(r"/sys/block/zram[0-9]{1,10}/backing_dev",p))
        rutas.append((p,ARCHIVO))
    limitar(rutas)


def solo_origen():
    raiz=CARPETAS[0]
    limitar([(raiz,LECTURA)] if raiz in ACTIVAS else [])


def verificar_modelos(disponibles):
    from base import comprobar
    exigidos={"clip.f16","bpe.gz","spa.traineddata","eng.traineddata","sface.onnx","yunet.onnx"}
    comprobar(type(disponibles) is dict and disponibles.keys()==exigidos and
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
            comprobar(i<4096 and (nombre in ("Catalogo PenguinFrameSorter","Informes PenguinFrameSorter") if modo==CATALOGO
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
    # Forked after the no-network and read-only filters. Landlock is inherited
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
        comprobar(os.fstatvfs(fd).f_flag&os.ST_RDONLY,"PERMISO")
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
        comprobar(os.fstatvfs(fd).f_flag&os.ST_RDONLY,"PERMISO")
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
