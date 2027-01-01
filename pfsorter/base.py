"""Primitivas compartidas. El IPC usa tramas acotadas sin deserializar objetos."""
from __future__ import annotations
import array
import ctypes as C
import recinto
import errno
import fcntl
import json
import math
import os
import resource
import signal
import socket
import stat
import struct
import sys
import time
from contextlib import contextmanager

ROOT = os.environ.get("PFSORTER_BASE", os.getcwd())
CORE = ROOT + "/nucleo"
B = C.CDLL(os.environ.get("PFSORTER_LIB", CORE + "/lib/barrera.so"), use_errno=True)
B.montaje.restype = C.c_int64
B.nacimiento.restype = C.c_int64
MAX_JSON = 5 << 20
MAX_BIN = 36 << 20
BLOQUE = 1024 * 1024
SOLO = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK | os.O_NOCTTY
RUTA = os.O_PATH | os.O_NOFOLLOW | os.O_CLOEXEC
DIR = SOLO | os.O_DIRECTORY
NA = os.O_NOATIME
ERRORES = {
    "FLATPAK": "Comprueba los permisos de Flatpak y la disponibilidad de Landlock en Linux. El acceso sigue cerrado.",
    "PROTECCION": "No se han podido activar todas las protecciones. Acceso bloqueado.",
    "NOMBRES": "El núcleo ha bloqueado los espacios de nombres o los montajes privados.",
    "LOCAL": "Esa ubicación no se ha podido validar como almacenamiento local.",
    "DESTINO_LOCAL": "Para crear archivos privados elige un destino local con permisos de Linux, por ejemplo ext4, XFS o Btrfs.",
    "SOLAPA": "Elige carpetas independientes. Hay un solapamiento o un alias.",
    "CAMBIO": "La ruta, el disco o el archivo ha cambiado. Revisa la selección y reanuda.",
    "ENLACE": "Enlace o ruta ambigua. No se ha seguido.",
    "MONTAJE": "Hay un montaje anidado. Selecciona una rama sin submontajes.",
    "EXCLUIDA": "La carpeta está excluida. Revisa el perfil.",
    "REVISAR_RAICES": "Hay exclusiones que han cambiado o ya no existen. Selecciona las marcadas para revisar. Puedes cerrar y restaurar esas carpetas en el disco antes de volver a abrir el catálogo.",
    "EXCLUSION_CAMBIADA": "El origen o una carpeta excluida cambió desde la selección. Se ha bloqueado la operación. Vuelve a elegir el origen y revisa las exclusiones.",
    "RUTA_EXCLUSION": "No se añadió ninguna carpeta. Comprueba que cada ruta sea una carpeta local existente dentro del origen, sin enlaces ni montajes anidados.",
    "TOPE_EXCLUSIONES": "La lista supera el límite de 4.096 exclusiones o su tamaño máximo. Selecciona un origen más pequeño o agrupa las ramas.",
    "YA_EXCLUIDA": "Todas esas rutas ya están excluidas, directamente o por una carpeta superior.",
    "PERFIL": "El perfil ha cambiado. Vuelve a confirmar el origen y las exclusiones.",
    "CERRADO": "El proceso se detuvo. Se conserva lo ya verificado.",
    "PERMISO": "No se puede leer con seguridad o faltan permisos.",
    "CLAVE": "No se pudo desbloquear el catálogo con esta contraseña.",
    "CATALOGO": "El catálogo no es válido, no es privado o pertenece a otro origen.",
    "OCUPADO": "El catálogo o la exportación están en uso.",
    "DISCO": "Disco ausente o error de lectura o escritura.",
    "ESPACIO": "Espacio disponible insuficiente. Se conservan las copias anteriores.",
    "COLISION": "Ya existe esa salida. No se ha sobrescrito.",
    "INTEGRIDAD": "La comprobación de contenido ha fallado. Copia sin validar.",
    "ORIGEN": "Elige un origen y una carpeta de catálogo independientes.",
    "SIN_PLAN": "Genera y confirma una simulación vigente.",
    "PRIVADO": "Es necesaria una autorización separada para el contenido privado.",
    "ANALISIS": "No se pudo analizar este medio dentro de los límites.",
    "MODELO": "No se pudo verificar o iniciar el modelo local. Operación detenida.",
    "VINCULO": "Archivo con varios enlaces. Se ha omitido para respetar los límites del origen.",
    "ESPACIO_PROPIO": "Esa carpeta ya contiene otros archivos. Elige una vacía o una que solo tenga copias de esta aplicación.",
    "ORDEN_SITIO": "Esta carpeta tiene permiso solo de lectura. Vuelve a elegirla con el botón Elegir y podrás ordenarla.",
    "SITIO": "Elige una carpeta concreta de tu carpeta personal o de un disco. No sirven la carpeta personal completa, las ocultas ni las del sistema.",
    "VENTANA": "No se pudo abrir la ventana de carpetas del escritorio. Comprueba que xdg-desktop-portal está instalado y vuelve a intentarlo.",
    "DESCONOCIDO": "Formato sin identificar.",
    "LIMITE": "Límite de seguridad alcanzado.",
    "SIN_PARECIDO": "Esta no tiene huella visual y no se puede comparar.",
    "ADJUNTA": "No se puede usar ese archivo. Elige una foto en un formato habitual.",
    "SIN_CARA": "No se ve una cara clara en esta foto. La búsqueda por cara necesita «Agrupar rostros» en las opciones avanzadas.",
    "SIN_COMUN": "No encuentro a una misma persona en todas las fotos elegidas.",
    "CHARLA": "No he podido responder a eso. Prueba con otras palabras.",
    "SELECCION": "Comprueba la selección y los valores introducidos.",
    "INSTALAR": "No se pudo verificar el acceso del menú de aplicaciones.",
    "REVISION": "Calcula primero el inventario completo de este perfil.",
    "PENDIENTE": "Esta operación todavía está en curso.",
    "INTERNO": "La operación se ha detenido por un error interno.",
    "VACIO": "Archivo vacío.",
    "ESPECIAL": "Archivo especial omitido.",
    "DOCUMENTO": "Documento omitido, sin abrir.",
    "AUX_DUDA": "Auxiliar sin asociación inequívoca.",
    "NO_MEDIO": "Firma desconocida, pendiente de revisar.",
    "FALLO_IA": "No se pudo comprobar el contenido visual.",
    "SIN_OCR": "OCR desactivado o no disponible. Revisión privada.",
    "INTERCAMBIO": "Ha cambiado la memoria de intercambio. Se ha detenido la sesión. Cierra Penguin Frame Sorter y vuelve a abrirlo para comprobar si se puede usar el OCR.",
    "SOLO_RAM": "Esta sesión usa un catálogo en memoria. Al cerrarla se pierden las decisiones y el perfil. No se pueden crear copias.",
    "RAM_NO_SEGURA": "No se puede descartar el intercambio de memoria a disco. La sesión sin guardar no está disponible.",
    "TOPE_RAM": "El modo en memoria admite hasta 5.000 entradas y 128 MiB de catálogo. Prueba con una carpeta más pequeña.",
    "FRASE": "Escribe un tema breve, por ejemplo «costa al atardecer». Prueba con menos palabras si no cabe.",
    "BUSQUEDA_LLENA": "La búsqueda alcanzó su límite de memoria. Elige una carpeta más pequeña o excluye más ramas.",
    "NUEVA_BUSQUEDA": "Ha cambiado la búsqueda. Vuelve a abrir la página actual de resultados.",
}

class Fallo(Exception):
    def __init__(self, codigo):
        self.codigo = codigo if codigo in ERRORES else "INTERNO"
        super().__init__(self.codigo)

def comprobar(estado, codigo="PROTECCION"):
    if not estado:
        raise Fallo(codigo)

def codigo(e):
    if isinstance(e, Fallo):
        return e.codigo
    if isinstance(e, OSError):
        return {errno.EACCES:"PERMISO", errno.EPERM:"PERMISO", errno.EROFS:"PERMISO",
                errno.EEXIST:"COLISION", errno.ENOSPC:"ESPACIO", errno.EDQUOT:"ESPACIO",
                errno.ENODEV:"DISCO", errno.EIO:"DISCO", errno.ENOENT:"CAMBIO",
                errno.ELOOP:"ENLACE", errno.ENOTDIR:"CAMBIO", errno.ESTALE:"CAMBIO",
                errno.EPIPE:"CERRADO", errno.ECONNRESET:"CERRADO",
                errno.EAGAIN:"OCUPADO"}.get(e.errno, "DISCO")
    return "INTERNO"

def serializar(obj):
    return json.dumps(obj, ensure_ascii=True, separators=(",",":"), allow_nan=False).encode("ascii")

@contextmanager
def cerrar(fd):
    try:
        yield fd
    finally:
        if fd is not None and fd >= 0:
            os.close(fd)

def canal():
    return socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM | socket.SOCK_CLOEXEC)

def enviar(sock, datos, fd=None, bloque=b""):
    datos = serializar(datos)
    comprobar(len(datos) <= MAX_JSON and len(bloque) <= MAX_BIN,"LIMITE")
    control = [(socket.SOL_SOCKET,socket.SCM_RIGHTS,array.array("i",[fd]))] if fd is not None else []
    h = struct.pack("!II",len(datos),len(bloque))
    n = sock.sendmsg([h],control)
    if n < len(h):
        sock.sendall(h[n:])
    sock.sendall(datos)
    if bloque:
        sock.sendall(bloque)

def _exacto(sock, n):
    buf = bytearray(n)
    v = memoryview(buf)
    while v:
        k = sock.recv_into(v)
        comprobar(k > 0, "CERRADO")
        v = v[k:]
    return buf

def _constante_invalida(_):
    raise Fallo("PROTECCION")

def _decimal(s):
    v=float(s)
    comprobar(math.isfinite(v))
    return v

def _campos(pares):
    objeto=dict(pares)
    comprobar(len(objeto)==len(pares))
    return objeto

_mensaje=json.JSONDecoder(parse_constant=_constante_invalida,parse_float=_decimal,
                          object_pairs_hook=_campos)

def recibir(sock):
    h,extra,flags,_ = sock.recvmsg(8,socket.CMSG_SPACE(4),socket.MSG_CMSG_CLOEXEC)
    # recvmsg instala los descriptores antes de que hayamos validado la
    # cabecera. La alineación de CMSG_SPACE puede alojar más de uno, incluso
    # si el resto del mensaje está truncado. Asumir su custodia de inmediato.
    adjuntos=()
    if extra:
        adjuntos=tuple(fd for t,s,r in extra
                       if t==socket.SOL_SOCKET and s==socket.SCM_RIGHTS
                       for (fd,) in struct.iter_unpack("i",r[:len(r)//4*4]))
    try:
        comprobar(h and not flags & socket.MSG_CTRUNC, "CERRADO")
        comprobar(not extra or len(extra)==len(adjuntos)==1 and len(extra[0][2])==4)
        if len(h) != 8:
            h += _exacto(sock,8-len(h))
        n,b = struct.unpack("!II",h)
        comprobar(0 < n <= MAX_JSON and b <= MAX_BIN,"LIMITE")
        try:
            # serializar ya representa todo Unicode con escapes ASCII.
            d = _mensaje.decode(_exacto(sock,n).decode("ascii"))
        except (ValueError,RecursionError):
            raise Fallo("PROTECCION") from None
        comprobar(type(d) is dict and "_fd" not in d and "_bin" not in d)
        if b:
            d["_bin"] = _exacto(sock,b)
        if adjuntos:
            d["_fd"] = adjuntos[0]
        return d
    except BaseException:
        for fd in adjuntos:
            os.close(fd)
        raise

def responder(s, d):
    fd = d.pop("_fd",None)
    with cerrar(fd):
        enviar(s,d,fd,d.pop("_bin",b""))

def pedir(s, op, fd=None, bloque=b"", **kw):
    enviar(s,dict(kw,op=op),fd,bloque)
    r = recibir(s)
    if r.get("error"):
        if "_fd" in r:
            os.close(r["_fd"])
        raise Fallo(r["error"])
    return r

def detalle_prueba(e):
    # En la aplicación se descartan el objeto y la traza de toda excepción.
    return None

def atender(s, funcion, relevo=None):
    while True:
        try:
            q = recibir(s)
        except (OSError,Fallo):
            return
        try:
            r = funcion(q) or {}
        except Exception as e:
            detalle_prueba(e)
            r = {"error":codigo(e)}
        finally:
            if "_fd" in q:
                os.close(q.pop("_fd"))
        responder(s,r)
        if q.get("op","fin")=="fin" or relevo is not None and relevo():
            return

def limitar_mb(mb, segundos=0, espera=None):
    techo=mb<<20
    resource.setrlimit(resource.RLIMIT_AS,(techo,techo))
    if segundos:
        resource.setrlimit(resource.RLIMIT_CPU,(segundos,segundos+1))
        signal.signal(signal.SIGALRM,signal.SIG_DFL)
        signal.alarm(espera or segundos*2+2)

def desvincular(salvar):
    # Se ejecuta justo después de fork. No deja sockets, raíces ni entradas heredadas.
    keep=sorted(set(x if type(x)==int else x.fileno() for x in salvar if x is not None))
    inicio=3
    for fd in keep:
        if fd>=3:
            os.closerange(inicio,fd)
            inicio=fd+1
    os.closerange(inicio,1<<22)

def hijo(funcion,*args,conservar=()):
    a,b=canal()
    padre=os.getpid()
    pid=os.fork()
    if pid:
        b.close()
        return a,pid
    a.close()
    try:
        desvincular([b,*conservar])
        comprobar(not B.vigilar(padre))
        funcion(b,*args)
        os._exit(0)
    except BaseException as e:
        detalle_prueba(e)
        try:
            enviar(b,{"error":codigo(e)})
        except BaseException:
            pass
        os._exit(71)

def terminar(sock,pid):
    if sock is not None:
        sock.close()
    if pid:
        try:
            return os.waitstatus_to_exitcode(os.waitpid(pid,0)[1])
        except ChildProcessError:
            pass

def vigencia():
    comprobar(B.sellado()==1)

def proteger(lectura=True, conexiones=True):
    if lectura:
        comprobar(not B.solo_lectura())
    if conexiones:
        comprobar(not B.sin_conexiones())
    comprobar(not B.cerrar_privilegios())
    vigencia()

def encerrar(raiz):
    if type(raiz)==int:
        os.fchdir(raiz)
        os.close(raiz)
    else:
        os.chdir(raiz)
    os.chroot(".")
    os.chdir("/")
    comprobar(os.stat("/").st_ino==os.stat("..").st_ino)

def ipc(d):
    return socket.socket(fileno=d.pop("_fd"))

# Número fijo para el montaje de carpetas elegidas en Flatpak. Vacío en el resto.
UNIDADES={}

def identidad(t):
    return [UNIDADES.get(t.st_dev,t.st_dev),t.st_ino]

def huella(t):
    return [UNIDADES.get(t.st_dev,t.st_dev),t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode,t.st_nlink]

def estable(fd, esperado):
    comprobar(huella(os.fstat(fd)) == esperado,"CAMBIO")

def mostrar(s):
    # Solo para texto plano. La ruta original se conserva como bytes en el catálogo.
    return "".join(c if c.isprintable() else "�" for c in str(s))[:1024]

def ruta_visible(s,ancho=1024):
    """Escapar de forma inequívoca bytes no UTF-8 y separadores visuales.
    Esta representación nunca se utiliza como nombre para abrir o copiar.
    """
    def letra(c):
        if c=="\\":
            return "\\\\"
        if c.isprintable():
            return c
        if c in ("\n","\r","\t"):
            return {"\n":"\\n","\r":"\\r","\t":"\\t"}[c]
        n=ord(c)
        if 0xdc80<=n<=0xdcff:
            return "\\x%02x"%(n-0xdc00)
        return ("\\u%04x" if n<=0xffff else "\\U%08x")%n
    r="".join(map(letra,s))
    if ancho and len(r)>ancho:
        return r[:ancho//2-2]+" … "+r[-ancho//2+1:]
    return r

def limite(valor, a, b):
    return max(a,min(b,int(valor)))
