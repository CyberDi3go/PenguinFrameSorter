"""Mueve archivos dentro de la carpeta elegida. Nunca borra, escribe ni sustituye.

It runs only while the person sorts that folder in place. Landlock gives it
that folder alone, without reading or writing files. Seccomp removes every call
that deletes, truncates or replaces. What is left is creating a folder and
giving a file another place, when that place is free.
"""
from base import *
from rutas import partes,excluida

class Mudanza:
    def __init__(self,raiz,exclusiones):
        self.raiz=raiz
        self.bloqueadas=set(exclusiones)
        self.vetadas={tuple(d[:2]) for d in exclusiones.values()}

    def bajar(self,nombres,crear):
        """Carpeta a carpeta, sin seguir enlaces ni salir del mismo montaje."""
        d=os.dup(self.raiz)
        try:
            for k in nombres:
                if crear:
                    try:
                        os.mkdir(k,0o755,dir_fd=d)
                    except FileExistsError:
                        pass
                n=os.open(k,RUTA|os.O_DIRECTORY,dir_fd=d)
                os.close(d)
                d=n
                comprobar(B.montaje(d)==B.montaje(self.raiz),"MONTAJE")
                comprobar(tuple(identidad(os.fstat(d))) not in self.vetadas,"EXCLUIDA")
            return d
        except BaseException:
            os.close(d)
            raise

    def mover(self,q):
        comprobar(set(q)=={"op","de","a","huella"},"SELECCION")
        de,a=partes(q["de"]),partes(q["a"])
        comprobar(de and a and de!=a,"SELECCION")
        comprobar(not excluida(q["de"],self.bloqueadas) and not excluida(q["a"],self.bloqueadas),"EXCLUIDA")
        with cerrar(self.bajar(de[:-1],False)) as o, cerrar(os.open(de[-1],RUTA,dir_fd=o)) as f:
            t=os.fstat(f)
            comprobar(stat.S_ISREG(t.st_mode) and B.montaje(f)==B.montaje(self.raiz),"ENLACE")
            comprobar(huella(t)==q["huella"],"CAMBIO")
            with cerrar(self.bajar(a[:-1],True)) as d:
                self.nombrar(o,de[-1],d,a[-1])
                n=os.stat(a[-1],dir_fd=d,follow_symlinks=False)
                if identidad(n)!=identidad(t) or (n.st_size,n.st_mtime_ns)!=(t.st_size,t.st_mtime_ns):
                    # Otro programa cambió ese nombre en el último instante. Vuelve a su sitio.
                    self.nombrar(d,a[-1],o,de[-1])
                    raise Fallo("CAMBIO")
                return {"huella":huella(n)}

    def nombrar(self,o,antes,d,despues):
        if B.mover_sin_reemplazar(o,os.fsencode(antes),d,os.fsencode(despues)):
            e=C.get_errno()
            raise OSError(e,os.strerror(e))

    def resolver(self,q):
        vigencia()
        if q["op"]=="fin":
            return {}
        comprobar(q["op"]=="mover","SELECCION")
        return self.mover(q)

def servidor(sock,fd,exclusiones):
    if recinto.FLATPAK:
        recinto.datos(fd,recinto.ORDENAR)
    else:
        encerrar(fd)
    raiz=os.open(".",RUTA|os.O_DIRECTORY)
    proteger(lectura=False)
    comprobar(not B.solo_mover())
    m=Mudanza(raiz,exclusiones)
    enviar(sock,{"listo":True})
    atender(sock,m.resolver)
