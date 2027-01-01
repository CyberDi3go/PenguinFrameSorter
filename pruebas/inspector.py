"""Diagnóstico exclusivo del banco de pruebas, nunca rutas ni valores."""
import os
import sys
import ctypes
def incidencia(e):
    valores=[]
    b=e.__traceback__
    while b:
        valores.append(f"{b.tb_frame.f_code.co_name}.{b.tb_lineno}")
        b=b.tb_next
    linea=type(e).__name__+" "+str(getattr(e,"errno",ctypes.get_errno()))+" "+" ".join(valores)
    os.write(3 if os.environ.get("PFSORTER_QA") else 2,(linea+"\n").encode())

def sonda(rol,descriptor=None):
    """Pruebas negativas. Nunca se llama con datos personales."""
    modo=os.environ["PFSORTER_QA"]
    if not (modo.startswith("politica__") or modo.startswith("gui_sonda_")
            or (rol=="catalogo-ram" and modo.startswith("ram_sonda__"))
            or (modo.startswith("busqueda__") and rol in
                ("consulta-visual","catalogo-ram","decodificador","clasificador","ocr"))):
        return
    import socket,fcntl,errno,stat
    from base import B
    assert B.sellado()==1
    # Verificar la política del ABI nativo sin apuntar a ningún objeto.
    # Los descriptores no válidos evitan efectos aun si fallase el filtro.
    api=ctypes.CDLL(None,use_errno=True)
    for nr in (463,466,469,500):
        assert api.syscall(nr,-1,0,0,0,0,0)==-1 and ctypes.get_errno()==errno.ENOSYS
    # Una orden de sistema de archivos y otra de la familia gráfica DRM.
    for orden in (0x40086602,0xc0406400):
        assert api.ioctl(-1,orden,0)==-1 and ctypes.get_errno()==errno.EPERM
    def denegado(fn,codigos=(errno.EPERM,)):
        try:
            fn()
        except OSError as e:
            assert e.errno in codigos
            return
        raise AssertionError("Barrera inactiva")
    if rol=="catalogo-ram":
        assert not os.listdir("/")
        denegado(lambda:os.open("/",os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600))
        denegado(lambda:os.mkdir("/"))
    for familia,tipo in ((socket.AF_INET,socket.SOCK_DGRAM),(socket.AF_INET,socket.SOCK_STREAM),
         (socket.AF_INET6,socket.SOCK_STREAM),(socket.AF_INET6,socket.SOCK_DGRAM),
         (socket.AF_PACKET,socket.SOCK_RAW),(socket.AF_NETLINK,socket.SOCK_RAW),(socket.AF_UNIX,socket.SOCK_STREAM)):
        denegado(lambda:socket.socket(familia,tipo))
    denegado(lambda:socket.socketpair(socket.AF_UNIX,socket.SOCK_DGRAM))
    denegado(lambda:socket.socketpair(socket.AF_UNIX,socket.SOCK_SEQPACKET))
    a,b=socket.socketpair()
    with a,b:
        denegado(lambda:a.listen(1))
        denegado(lambda:a.bind(b"\0prueba-pfsorter"))
        denegado(lambda:a.connect(b"\0prueba-pfsorter"))
    # El conductor Qt recibe el nombre completo del directorio. Un sufijo
    # aleatorio de tempfile también puede empezar con «_» o contener «__».
    nombre=modo if modo.startswith("gui_") else modo.split("__",1)[1]
    destino="/dev/shm/pfsorter-qa-"+nombre+"/origen/sonda.txt"
    if rol in ("lector","navegacion"):
        destino="/sonda.txt"
        assert os.statvfs("/").f_flag & os.ST_RDONLY and os.path.isfile(destino)
    if rol=="selector":
        assert os.path.isfile(destino)
    denegado(lambda:os.open(destino,os.O_WRONLY|os.O_NOFOLLOW),(errno.EPERM,errno.ENOENT,errno.EROFS,errno.EACCES))
    if descriptor is not None:
        assert fcntl.fcntl(descriptor,fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDONLY
        denegado(lambda:os.pwrite(descriptor,b"",0),(errno.EPERM,errno.EBADF,errno.EROFS))
        if rol in ("catalogo-fd","exportador-fd"):
            # These two also write. The filter alone must protect an original.
            denegado(lambda:os.fchmod(descriptor,0o600))
            denegado(lambda:os.utime(descriptor))
            denegado(lambda:os.setxattr(descriptor,"user.prueba",b"x"))
    os.write(3,("SONDA "+rol+" OK\n").encode())

def reconocido(s):
    """Solo coincidencia en RAM. Jamás se emite el texto ni se escribe su resumen."""
    modo=os.environ["PFSORTER_QA"].split("__")[0]
    if not modo.startswith("texto_"):
        return
    import hashlib,re
    piezas=modo.split("_")
    claves=piezas[2:]
    normal="".join(re.findall("[A-Z]",s.upper()))
    for i,esperado in enumerate(claves):
        if any(hashlib.sha256(normal[j:j+14].encode("ascii")).hexdigest()==esperado for j in range(max(0,len(normal)-13))):
            os.write(3,("LECTURA "+str(i)+"\n").encode())
    if piezas[1]=="fallo":
        raise RuntimeError()

def interrumpir(clave):
    if os.environ.get("PFSORTER_QA","").startswith((clave+"__",clave+"_en__")):
        import time
        os.write(3,b"LISTO_PARA_INTERRUMPIR\n")
        time.sleep(95)
        raise AssertionError("El verificador no interrumpió el proceso")
