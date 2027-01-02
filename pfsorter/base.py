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
    "FLATPAK": "Falta algún permiso de Flatpak, o tu Linux no tiene Landlock. No se ha abierto nada.",
    "PROTECCION": "No se han podido activar todas las protecciones, así que no se ha abierto nada.",
    "NOMBRES": "Tu Linux no permite el aislamiento que necesita la aplicación.",
    "LOCAL": "No se puede confirmar que esa carpeta esté en un disco de este equipo.",
    "DESTINO_LOCAL": "Elige un disco del equipo con formato de Linux, por ejemplo ext4, XFS o Btrfs.",
    "SOLAPA": "Son la misma carpeta o una está dentro de la otra. Elige dos separadas.",
    "CAMBIO": "Una carpeta, un disco o un archivo ha cambiado mientras tanto. Compruébalo e inténtalo otra vez.",
    "ENLACE": "Es un enlace a otro sitio. No se ha seguido.",
    "MONTAJE": "Dentro hay otro disco. Elige una carpeta que no tenga otros discos dentro.",
    "EXCLUIDA": "Esa carpeta es una de las que dejaste fuera.",
    "REVISAR_RAICES": "Alguna carpeta que dejaste fuera ha cambiado o ya no está. Elige las que pone «Revisar». También puedes cerrar, devolverlas a su sitio y volver a abrir la aplicación.",
    "EXCLUSION_CAMBIADA": "La carpeta de fotos o una de las que dejaste fuera ha cambiado, así que no se ha seguido. Elígela otra vez y revisa lo que queda fuera.",
    "RUTA_EXCLUSION": "No se ha añadido ninguna. Cada carpeta tiene que existir dentro de la de fotos, y no puede ser un enlace ni otro disco.",
    "TOPE_EXCLUSIONES": "Son demasiadas. Se pueden dejar fuera hasta 4.096 carpetas. Deja fuera la que las contiene o elige una carpeta de fotos más pequeña.",
    "YA_EXCLUIDA": "Todas esas ya estaban fuera.",
    "PERFIL": "Ha cambiado lo que elegiste. Vuelve a confirmar la carpeta de fotos y lo que queda fuera.",
    "CERRADO": "Se ha parado. Lo que ya estaba comprobado se conserva.",
    "PERMISO": "No hay permiso para leer o escribir ahí, o no se puede hacer con seguridad.",
    "CLAVE": "No se ha podido abrir el progreso guardado con esa contraseña.",
    "CATALOGO": "El progreso guardado no vale. Está dañado, es de otra carpeta de fotos o lo pueden abrir otros usuarios.",
    "OCUPADO": "El progreso guardado o las copias ya se están usando.",
    "DISCO": "El disco no está, o no se puede leer o escribir en él.",
    "ESPACIO": "No hay espacio suficiente. Las copias anteriores se conservan.",
    "COLISION": "Ya hay algo con ese nombre. No se ha tocado.",
    "INTEGRIDAD": "Lo escrito no es igual que el original, así que no se da por bueno.",
    "ORIGEN": "Elige una carpeta de fotos y otra distinta para el progreso.",
    "SIN_PLAN": "Ese resumen ya no vale. Prepáralo otra vez.",
    "PRIVADO": "Hay contenido sensible y falta tu permiso para incluirlo.",
    "ANALISIS": "No se ha podido mirar. Puede estar dañado o ser demasiado grande.",
    "MODELO": "No se ha podido comprobar o arrancar la inteligencia artificial.",
    "VINCULO": "Tiene más de un nombre en el disco y otro puede estar fuera de la carpeta. No se ha abierto.",
    "ESPACIO_PROPIO": "Esa carpeta ya contiene otros archivos. Elige una vacía o una que solo tenga copias de esta aplicación.",
    "ORDEN_SITIO": "Esta carpeta se abrió solo para leer. Elígela otra vez con el botón Elegir y podrás ordenarla.",
    "SITIO": "Elige una carpeta concreta de tu carpeta personal o de un disco. No sirven la carpeta personal completa, las ocultas ni las del sistema.",
    "VENTANA": "No se pudo abrir la ventana de carpetas del escritorio. Comprueba que xdg-desktop-portal está instalado y vuelve a intentarlo.",
    "DESCONOCIDO": "No se reconoce el formato.",
    "LIMITE": "Se ha llegado a un límite de seguridad.",
    "SIN_PARECIDO": "Esta no se puede comparar, porque no se pudo analizar.",
    "ADJUNTA": "No se puede usar ese archivo. Elige una foto en un formato habitual.",
    "SIN_CARA": "No se ve una cara clara en esta foto. Prueba con otra en la que se vea de frente.",
    "SIN_COMUN": "No encuentro a una misma persona en todas las fotos elegidas.",
    "CHARLA": "No he podido responder a eso. Prueba con otras palabras.",
    "SELECCION": "Algo de lo que has puesto no vale. Compruébalo.",
    "INSTALAR": "No se ha podido comprobar el acceso del menú de aplicaciones.",
    "REVISION": "Primero hay que analizar la carpeta entera.",
    "PENDIENTE": "Esto todavía está en marcha. Espera a que termine.",
    "INTERNO": "Se ha parado por un error de la aplicación.",
    "VACIO": "El archivo está vacío.",
    "ESPECIAL": "No es un archivo normal. No se ha abierto.",
    "DOCUMENTO": "Es un documento. No se ha abierto.",
    "AUX_DUDA": "No está claro a qué foto acompaña.",
    "NO_MEDIO": "No parece una foto ni un vídeo.",
    "FALLO_IA": "La inteligencia artificial no ha podido mirarlo.",
    "SIN_OCR": "No se ha leído el texto de esta foto. Se trata como contenido sensible.",
    "INTERCAMBIO": "La memoria de intercambio ha cambiado y la sesión se ha parado. Cierra Penguin Frame Sorter y vuelve a abrirlo.",
    "SOLO_RAM": "En esta sesión no se guarda nada. Todo se pierde al cerrar y no se pueden crear copias.",
    "RAM_NO_SEGURA": "El sistema puede pasar la memoria al disco, así que en este equipo no se puede trabajar sin guardar.",
    "TOPE_RAM": "Sin guardar nada caben hasta 5.000 archivos. Prueba con una carpeta más pequeña.",
    "FRASE": "Escribe algo corto, por ejemplo «costa al atardecer».",
    "BUSQUEDA_LLENA": "No caben más resultados en la memoria. Elige una carpeta más pequeña o deja más carpetas fuera.",
    "NUEVA_BUSQUEDA": "La búsqueda ha cambiado. Vuelve a abrir los resultados.",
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
