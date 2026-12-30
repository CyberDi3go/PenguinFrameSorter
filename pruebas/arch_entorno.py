#!/usr/bin/python3
"""Ejecuta la prueba en la raíz oficial de Arch, en un espacio de montajes privado.
No instala paquetes, no cambia el anfitrión y solo admite el directorio desechable de construcción.
"""
from pathlib import Path
import os,sys,ctypes as C
assert os.getcwd().endswith("/PenguinFrameSorter")
raiz=Path("build/arch/root.x86_64").resolve()
assert raiz.is_relative_to(Path.cwd()) and (raiz/"usr/lib/os-release").read_text().startswith('NAME="Arch Linux"')
lib=C.CDLL(None,use_errno=True)
b=C.CDLL("./build/barrera.so",use_errno=True)
def exigir(x):
    if x:
        raise OSError(C.get_errno(),os.strerror(C.get_errno()))
def vincular(a,b):
    exigir(lib.mount(os.fsencode(a),os.fsencode(b),None,4096,None))
exigir(b.espacio())
vincular(raiz,raiz)
for p in ("proc","dev/shm","dev/null","dev/zero","dev/urandom","dev/random"):
    vincular("/"+p,raiz/p)
carpeta=Path("build/Ensayo").resolve()
assert carpeta.is_relative_to(Path.cwd()) and (carpeta/"nucleo/app/inspector.py").is_file()
vincular(carpeta,raiz/"Aplicacion")
os.chdir(raiz)
exigir(lib.syscall(155,b".",b"antes"))
os.chdir("/")
exigir(lib.umount2(b"/antes",2))
assert os.geteuid()!=0
modo=os.environ.get("PFSORTER_QA","")
if modo:
    os.execve("/Aplicacion/PenguinFrameSorter",["/Aplicacion/PenguinFrameSorter"],{"PFSORTER_QA":modo})
os.execve("/usr/bin/bash",["bash","--noprofile","--norc","-c","head -n3 /usr/lib/os-release; /usr/lib/libc.so.6 | head -n1; id -u"],{"PATH":"/usr/bin","LC_ALL":"C"})
