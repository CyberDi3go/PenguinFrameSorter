"""Escritor de un solo uso, sin acceso al origen ni a la base del catálogo.

A separate Landlock domain is narrowed to the reports directory before
publishing. The child only receives bounded report indices, never a path,
an arbitrary string, a log, a media handle or a database connection.
"""
import fcntl
import os
import re
import stat
from base import B,DIR,NA,recinto,comprobar,cerrar,identidad,enviar,proteger
from estadisticas import texto
from exportar import escribir,publicar,comprobar_actual

CARPETA="Informes PenguinFrameSorter"

def nombre(numero):
    comprobar(type(numero) is int and 1<=numero<=999,"SELECCION")
    return f"PenguinFrameSorter-{numero:03d}.txt"

def verificar(fd,datos):
    t=os.fstat(fd)
    comprobar(stat.S_ISREG(t.st_mode) and t.st_uid==os.getuid() and t.st_nlink==1 and
              stat.S_IMODE(t.st_mode)==0o600 and t.st_size==len(datos) and
              os.pread(fd,len(datos)+1,0)==datos,"INTEGRIDAD")

def guardar(d,indices,ingles):
    datos=texto(indices,ingles).encode("utf-8")
    comprobar(0<len(datos)<4096,"LIMITE")
    t=os.fstat(d)
    comprobar(stat.S_ISDIR(t.st_mode) and stat.S_IMODE(t.st_mode)==0o700 and
              t.st_uid==os.getuid(),"ESPACIO_PROPIO")
    fcntl.flock(d,fcntl.LOCK_EX|fcntl.LOCK_NB)
    usados=set()
    with os.scandir(d) as lista:
        for i,k in enumerate(lista):
            comprobar(i<1024 and re.fullmatch(
                r"PenguinFrameSorter-[0-9]{3}\.txt|\.incompleto-[0-9a-f]{24}",k.name),"ESPACIO_PROPIO")
            t=k.stat(follow_symlinks=False)
            comprobar(stat.S_ISREG(t.st_mode) and t.st_uid==os.getuid() and t.st_nlink==1
                      and stat.S_IMODE(t.st_mode)==0o600,"ESPACIO_PROPIO")
            usados.add(k.name)
    numero=next((i for i in range(1,1000) if nombre(i) not in usados),None)
    comprobar(numero is not None,"LIMITE")
    final=nombre(numero)
    temporal=".incompleto-"+os.urandom(12).hex()
    flags=os.O_RDWR|os.O_NOFOLLOW|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC
    with cerrar(os.open(temporal,flags,0o600,dir_fd=d)) as fd:
        escribir(fd,datos)
        os.fsync(fd)
        verificar(fd,datos)
        comprobar_actual(d,temporal,fd)
        publicar(d,temporal,final)
        comprobar_actual(d,final,fd)
        verificar(fd,datos)
    return numero

def servidor(sock,fd,indices,ingles):
    comprobar(recinto.FLATPAK)
    texto(indices,ingles)
    # The copy-writer rules do not allow truncation. No unlink, symlink,
    # hard link, plain rename, or write-open of any existing file.
    recinto.datos(fd,recinto.COPIAS)
    comprobar(not B.crear_exclusivo())
    with cerrar(os.open(".",DIR|NA)) as raiz:
        recinto.espacio_propio(recinto.CATALOGO,raiz)
        try:
            os.mkdir(CARPETA,0o700,dir_fd=raiz)
            os.fsync(raiz)
        except FileExistsError:
            pass
        with cerrar(os.open(CARPETA,DIR|NA,dir_fd=raiz)) as d:
            comprobar(B.montaje(d)==B.montaje(raiz)>0,"MONTAJE")
            recinto.datos(os.dup(d),recinto.COPIAS)
            proteger(lectura=False)
            numero=guardar(d,indices,ingles)
            comprobar(identidad(os.stat(CARPETA,dir_fd=raiz,follow_symlinks=False))==
                      identidad(os.fstat(d)),"CAMBIO")
    enviar(sock,{"numero":numero})
