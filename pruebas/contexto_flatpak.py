#!/usr/bin/python3
"""Flatpak 1.16 effective permissions, checked before any directory grant.
Pruebas del formato, complementarias al arranque del paquete en una máquina virtual.
"""
from pathlib import Path
import os,sys
if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path[:0]=["plataformas/flatpak","pfsorter"]
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["PFSORTER_NATIVE"]=os.path.abspath("build")
import recinto
from base import Fallo

NORMAL="""[Application]
name=local.pfsorter.PenguinFrameSorter
runtime=runtime/local.pfsorter.Base/x86_64/1.0-dev
[Instance]
arch=x86_64
branch=1.0-dev
[Context]
sockets=x11;
filesystems=~/PenguinFrameSorter/Originales:ro;~/PenguinFrameSorter/Catalogos;~/PenguinFrameSorter/Copias;
"""

def probar():
    assert recinto.FLATPAK and not recinto.ACTIVAS and recinto._VIRTUAL is None
    revisar=recinto.comprobar_contexto
    revisar(NORMAL)
    revisar(NORMAL+"\n# sin red\nshared=!network;!ipc;\n")
    extras=("shared=network;","shared=ipc;","features=devel;","devices=dri;",
            "persistent=.personal;","sockets=x11;","otra=extra","[Context]","[Application]",
            "[Session Bus Policy]\norg.example.Prueba=talk",
            "[System Bus Policy]\norg.example.Prueba=talk",
            "[Environment]\nESCENARIO=desechable","[USB Devices]\nenumerable-devices=all;",
            "[Unknown]\ncontrol=1"," \n","\0","x"*65537)
    cambios=(("sockets=x11;","sockets=x11;session-bus;"),("x11;","wayland;"),
             ("x11;","x11;pulseaudio;"),("x11;","x11;system-bus;"),("Originales:ro","Originales"),
             ("Catalogos;","Catalogos:ro;"),("Copias;","Copias;home;"),("Copias;","Copias;host;"),
             ("Copias;","Copias;~/Extra:ro;"),("runtime=","sdk="),("Base/x86_64","Otra/x86_64"),
             ("PenguinFrameSorter\n","Otra\n"),("[Instance]","[Else]"),("[Context]","[Instance]"))
    for s in [NORMAL+x for x in extras]+[NORMAL.replace(x,y) for x,y in cambios]:
        assert s!=NORMAL
        try:
            revisar(s)
        except Fallo as error:
            assert error.codigo=="PROTECCION"
            assert not recinto.ACTIVAS and recinto._VIRTUAL is None
        else:
            raise AssertionError("El perfil modificado debió rechazarse")
    print("CONTEXTO_FLATPAK_OK · 2 perfiles previstos y",len(extras)+len(cambios),"rechazos previos al acceso.")
    print("Red, IPC, buses, dispositivos, rutas, persistencia, entorno y secciones no reconocidas.")

if __name__=="__main__":
    probar()
