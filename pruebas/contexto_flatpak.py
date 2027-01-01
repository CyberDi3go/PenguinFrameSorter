#!/usr/bin/python3
"""Flatpak 1.16 effective permissions, checked before any directory grant.
Pruebas del formato, complementarias al arranque del paquete en una máquina virtual.
"""
from pathlib import Path
import os,sys
if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path[:0]=["plataformas/flatpak","pfsorter"]
DIRECTORIO="/datos/prueba"
os.environ["PFSORTER_USUARIO"]=DIRECTORIO
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["PFSORTER_NATIVE"]=os.path.abspath("build")
import recinto
from base import Fallo

NORMAL="""[Application]
name=local.pfsorter.PenguinFrameSorter
runtime=runtime/org.freedesktop.Platform/x86_64/26.08
[Environment]
GI_TYPELIB_PATH=/app/lib/girepository-1.0
GST_PLUGIN_SYSTEM_PATH=/app/lib/gstreamer-1.0:/usr/lib/extensions/gstreamer-1.0:/usr/lib/x86_64-linux-gnu/codecs-extra/lib/gstreamer-1.0:/usr/lib/x86_64-linux-gnu/gstreamer-1.0
XDG_DATA_DIRS=/app/share:/usr/share:/usr/share/runtime/share:/run/host/user-share:/run/host/share
ALSA_CONFIG_DIR=/usr/share/alsa
ALSA_CONFIG_PATH=/usr/share/alsa/alsa-flatpak.conf
__EGL_EXTERNAL_PLATFORM_CONFIG_DIRS=/etc/egl/egl_external_platform.d:/usr/lib/x86_64-linux-gnu/GL/egl/egl_external_platform.d:/usr/share/egl/egl_external_platform.d
PYTHONUSERBASE=/var/data/python
[Instance]
arch=x86_64
branch=1.0
[Context]
sockets=x11;
filesystems=~/PenguinFrameSorter/Originales:ro;~/PenguinFrameSorter/Catalogos;~/PenguinFrameSorter/Copias;
"""

def abrir_carpeta():
    """La carpeta del progreso se enseña con un descriptor que el escritorio acepta: de lectura y abierto de verdad."""
    import fcntl,tempfile
    previos=recinto._DATOS,recinto.PROPIO
    with tempfile.TemporaryDirectory() as d:
        b=os.open(d,os.O_RDONLY)
        recinto._DATOS,recinto.PROPIO=(recinto.B.montaje(b) if hasattr(recinto,"B") else __import__("base").B.montaje(b),None),d+"/Catalogos"
        os.close(b)
        fd=recinto.carpeta_progreso()
        modo=fcntl.fcntl(fd,fcntl.F_GETFL)
        assert not modo&os.O_PATH and modo&os.O_ACCMODE==os.O_RDONLY and not modo&os.O_NOFOLLOW
        assert os.path.samestat(os.fstat(fd),os.stat(d+"/Catalogos"))
        os.close(fd)
    recinto._DATOS,recinto.PROPIO=previos

def probar():
    abrir_carpeta()
    assert recinto.FLATPAK and not recinto.ACTIVAS and recinto._VIRTUAL is None
    revisar=recinto.comprobar_contexto
    grupos=NORMAL.split("filesystems=")[0]
    def con(*rutas):
        return grupos+"filesystems="+";".join(rutas)+";\n"
    origen="~/Fotos de prueba:ro"
    catalogo="/mnt/local/Catalogos"
    destino="/run/media/prueba/volumen/salida/Copias"
    raiz=DIRECTORIO+"/Fotos de prueba"
    previstos=((grupos,("","","")),(grupos+"filesystems=\n",("","","")),
        (con(origen),(raiz,"","")),(con(raiz+":ro",catalogo),(raiz,catalogo,"")),
        (con(destino+":rw",catalogo,origen),(raiz,catalogo,destino)),
        (con("/media/usuario/volumen/Álbum de muestra:ro"),("/media/usuario/volumen/Álbum de muestra","","")),
        (NORMAL,tuple(DIRECTORIO+"/PenguinFrameSorter/"+k for k in ("Originales","Catalogos","Copias"))))
    # The only fixed grant of the package, alone or next to manual folders.
    propia="~/.penguinFrameSorter:create"
    previstos+=((con(propia),("","","")),(con(DIRECTORIO+propia[1:]),("","","")),
        (con(propia,origen),(raiz,"","")),(con(origen,propia,catalogo,destino),(raiz,catalogo,destino)),
        (con(origen,propia,destino),(raiz,"",destino)))
    for caso,esperado in previstos:
        assert revisar(caso)==esperado
        assert revisar(caso+"\n# sin red\nshared=!network;!ipc;\n")==esperado
        # La tarjeta gráfica es el único dispositivo admitido. Se puede quitar.
        for tarjeta in ("dri;","!dri;",""):
            assert revisar(caso+"\nshared=!network;!ipc;\ndevices="+tarjeta+"\n")==esperado
        assert not recinto.ACTIVAS and recinto._VIRTUAL is None

    extras=("shared=network;","shared=ipc;","features=devel;",*("devices="+d for d in ("all;","kvm;","input;","usb;","shm;","dri;kvm;","dri;all;","dri;input;","DRI;")),
            "persistent=.personal;","sockets=x11;","otra=extra","[Context]","[Application]",
            "[Session Bus Policy]\norg.example.Prueba=talk",
            "[System Bus Policy]\norg.example.Prueba=talk",
            "[Environment]\nESCENARIO=desechable","[USB Devices]\nenumerable-devices=all;",
            "[Unknown]\ncontrol=1"," \n","\0","x"*65537)
    cambios=(("sockets=x11;","sockets=x11;session-bus;"),("x11;","wayland;"),
             ("x11;","x11;pulseaudio;"),("x11;","x11;system-bus;"),("Originales:ro","Originales"),
             ("Catalogos;","Catalogos:ro;"),("Copias;","Copias;home;"),("Copias;","Copias;host;"),
             ("Copias;","Copias;~/Extra:ro;"),("runtime=","sdk="),("Platform/x86_64","Otra/x86_64"),
             ("PenguinFrameSorter\n","Otra\n"),("[Instance]","[Else]"),("[Context]","[Instance]"))
    for clave,linea in recinto.ENTORNO.items():
        valor=clave+"="+linea+"\n"
        assert NORMAL.count(valor)==1
        cambios+=((valor,""),(valor,valor+valor),(valor,clave+"=/tmp/otra\n"))
    cambios+=(("[Environment]","[Environment]\nEXTRA=1"),("/26.08","/25.08"))
    invalidas=[con(p) for p in ("/:ro","~:ro","~/:ro",DIRECTORIO+":ro","home","/etc:ro","/usr/bin:ro",
        "/mnt:ro","/mnt/unidad:ro","/media/user/drive:ro","/run/media/user/drive:ro","/tmp/Prueba:ro",
        "~/Documentos//dos:ro","~/Documentos/../otra:ro","~/./dos:ro","~/.config:ro","~/a/.oculta:ro",
        "~/a/b/:ro","~/a/ b:ro","~/a/b :ro","~/f\\s:ro","~/a:b:ro","~/a\n:ro",
        "xdg-pictures:ro","host:ro","!home","~/a:ro;","~/a:ro;foo","~/a:rw","~/a:create",
        "~/a","~/a\u202eotro:ro","~/"+"r"*256+":ro","~/"+"carpeta/"*300+"A:ro")]
    invalidas+=[con(*v) for v in [(origen,origen),(origen,raiz+":ro"),(origen,"~/Otra:ro"),(catalogo,),
        (destino,),(catalogo,destino),(origen,destino),(origen,catalogo,catalogo),(origen,catalogo,"~/Otra"),
        (origen,catalogo,destino,"~/Extra:ro"),(origen,raiz+"/Catalogos"),(origen,"~/fotos de prueba/Catalogos"),
        ("~/Fotos/Catalogos/otra:ro","~/Fotos/Catalogos"),(origen,catalogo,catalogo+"/Copias"),
        ("~/A\u0301lbum:ro","~/Álbum/Catalogos"),(origen,"~/Catalogos:create"),(origen,"~/Catalogos:rw:rw"),
        (propia,propia),(propia,destino),(propia,catalogo),(propia,catalogo,destino),(propia,DIRECTORIO+propia[1:]),("~/.penguinFrameSorter",),("~/.penguinFrameSorter:ro",),
        ("~/.penguinFrameSorter/Otra:create",),("~/.penguinframesorter:create",),("/mnt/.penguinFrameSorter:create",)]]
    for s in [NORMAL+x for x in extras]+[NORMAL.replace(x,y) for x,y in cambios]+invalidas:
        assert s!=NORMAL
        try:
            revisar(s)
        except Fallo as error:
            assert error.codigo=="PROTECCION"
            assert not recinto.ACTIVAS and recinto._VIRTUAL is None
        else:
            raise AssertionError("El perfil modificado debió rechazarse")
    assert not recinto.ACTIVAS and recinto.CARPETAS==("","","")
    for p in ("",raiz,catalogo,destino):
        try:
            recinto.comprobar_ruta(p,0)
        except Fallo as error:
            assert error.codigo=="PERMISO"
        else:
            raise AssertionError
    print("CONTEXTO_FLATPAK_OK ·",2*len(previstos),"perfiles previstos y",
          len(extras)+len(cambios)+len(invalidas),"rechazos previos al acceso.")
    print("Red, IPC, buses, dispositivos, rutas, persistencia, entorno y secciones no reconocidas.")

if __name__=="__main__":
    probar()
