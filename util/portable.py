#!/usr/bin/python3
"""Empaquetado sin red. La fuente de cada biblioteca es un paquete autenticado de Debian."""
from pathlib import Path
import os
import hashlib
import shutil
import subprocess as sp
import json
import argparse
from icono import svg
from manuales import manuales
from debs import Archivos,dest as extraido

BASE=Path(__file__).resolve().parents[1]
os.chdir(BASE)
arg=argparse.ArgumentParser()
arg.add_argument("directorio",type=Path)
arg.add_argument("--laboratorio",action="store_true")
arg.add_argument("--rapido",action="store_true")
arg.add_argument("--flatpak",action="store_true")
a=arg.parse_args()
if a.flatpak and (a.laboratorio or a.rapido):
    raise SystemExit("La instalación de Flatpak solo admite un paquete nuevo sin sondas")
if a.rapido and not a.laboratorio:
    raise SystemExit("Solo se actualizan de forma incremental los ensayos")
oficial=Archivos()
out=a.directorio.resolve()
if not out.is_relative_to(BASE/"build") and not out.is_relative_to(BASE/"dist"):
    raise SystemExit("Destino de empaquetado fuera del proyecto")
if out.exists() and not (a.laboratorio and a.rapido):
    raise SystemExit("Usa una carpeta nueva para la entrega")
core=out/"nucleo"
lib=core/"lib"
os.umask(0o077)

def suma(p):
    with open(p,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def copiar(p,d):
    d.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(p,d)
    d.chmod(0o600)

def escribir(d,t):
    d.parent.mkdir(parents=True,exist_ok=True)
    d.write_text(t,encoding="utf-8")
    d.chmod(0o600)

def replicar():
    directorio=BASE/"terceros"/("laboratorio" if a.laboratorio else "portable")
    for nombre,raiz in (("archivos",core),("textos",out/"licencias")):
        archivo=directorio/(nombre+".tsv")
        for linea in archivo.read_text().splitlines()[1:]:
            ruta,origen,paquete,resumen=linea.split("\t")
            if Path(ruta).is_absolute() or ".." in Path(ruta).parts:
                raise ValueError("Nombre de componente no permitido")
            p,_=oficial.obtener(paquete,origen)
            if suma(p)!=resumen:
                raise ValueError("Revisa la versión de "+paquete)
            copiar(p,raiz/ruta)
        copiar(archivo,out/archivo.name)
    comprobante=directorio/"componentes.tsv"
    oficial.fijar(out,[s.partition("\t")[0] for s in comprobante.read_text().splitlines()[1:]])
    if suma(comprobante)!=suma(out/comprobante.name):
        raise ValueError("El constructor no tiene las versiones fijadas")

def poblacion():
    for k in ("dev","sys","modelos","ranura","vacio","tmp/.X11-unix","etc/fonts","app","lib","bin","fuentes"):
        (core/k).mkdir(parents=True,exist_ok=True)
    escribir(core/"autoridad","")
    escribir(core/"etc/fonts/fonts.conf",
             '<?xml version="1.0"?><fontconfig><dir>/fuentes</dir><cachedir>/inexistente</cachedir>'
             '<alias><family>sans-serif</family><prefer><family>Inter</family><family>DejaVu Sans</family></prefer></alias></fontconfig>')
    escribir(core/"bin/qt.conf","[Paths]\nPrefix=..\nPlugins=plugins\n")
    replicar()

core.mkdir(parents=True,exist_ok=True)
(core/"etc/fonts").mkdir(parents=True,exist_ok=True)
escribir(core/"etc/fonts/aviso.conf",
         '<?xml version="1.0"?><fontconfig><dir prefix="relative">../../fuentes</dir>'
         '<cachedir prefix="relative">../../vacio</cachedir>'
         '<alias><family>sans-serif</family><prefer><family>Inter</family><family>DejaVu Sans</family></prefer></alias></fontconfig>')
for nombre in ("barrera","video","redes","jxl","charla"):
    copiar(BASE/"build"/(nombre+".so"),lib/(nombre+".so"))
if not a.rapido:
    poblacion()
    modelos=json.loads((BASE/"modelos/manifest.json").read_text())
    for nombre in sorted(modelos):
        copiar(BASE/"modelos"/nombre,out/"modelos"/nombre)
        if suma(out/"modelos"/nombre)!=modelos[nombre]["sha256"]:
            raise ValueError("Modelo distinto al inventario")
    copiar(BASE/"modelos/manifest.json",out/"modelos.json")
for nombre in ("libtesseract.so.5","libzbar.so.0"):
    copiar(BASE/"build"/nombre,lib/nombre)
for p in (BASE/"pfsorter").glob("*.py"):
    copiar(p,core/"app"/p.name)
if a.flatpak:
    copiar(BASE/"plataformas/flatpak/recinto.py",core/"app/recinto.py")
    sp.run(["gcc","-std=gnu17","-O3","-Wall","-Wextra","-Werror","-fPIC","-fstack-protector-strong",
            "-D_FORTIFY_SOURCE=3","-shared","-Wl,-z,now,-z,relro,-z,noexecstack,-z,defs",
            "seguridad/barrera.c","plataformas/flatpak/reglas.c","-o",str(lib/"barrera.so")],check=True)
    (lib/"barrera.so").chmod(0o600)
    # Los dos únicos programas que pueden usar la tarjeta gráfica, en su propia carpeta.
    # Usan las bibliotecas y el controlador del tiempo de ejecución oficial.
    carpeta=core/"grafica"
    copiar(lib/"charla.so",carpeta/"charla.so")
    for nombre,fuente,puente in (("motor","grafica.c",[]),("repaso","repaso.c",["-l:charla.so"])):
        sp.run(["gcc","-std=gnu17","-O2","-Wall","-Wextra","-Werror","-Wno-deprecated-declarations","-fPIE","-pie",
                "-fstack-protector-strong","-D_FORTIFY_SOURCE=3","-s","-Wl,-z,now,-z,relro,-z,noexecstack",
                "-I"+str(extraido/"usr/include/x86_64-linux-gnu"),"-I"+str(extraido/"usr/include"),
                "seguridad/"+fuente,str(oficial.obtener("libssl-dev","usr/lib/x86_64-linux-gnu/libcrypto.a")[0]),
                "-L"+str(carpeta),*puente,"-l:libggml.so.1","-l:libggml-base.so.1","-lm",
                "-Wl,-rpath,$ORIGIN,--allow-shlib-undefined","-o",str(carpeta/nombre)],check=True)
        (carpeta/nombre).chmod(0o700)
if a.laboratorio:
    for nom in ("inspector.py","integracion.py","interfaz_qa.py","cliente_qa.py"):
        if (BASE/"pruebas"/nom).is_file():
            copiar(BASE/"pruebas"/nom,core/"app"/nom)
    sp.run(["/usr/bin/python3","-I","-B",str(BASE/"pruebas/instrumentar.py"),str(core/"app")],check=True)
else:
    for p in (core/"app").glob("*.py"):
        if any(s in p.read_text() for s in ("PFSORTER_QA","import inspector","import integracion","import interfaz_qa")):
            raise ValueError("Instrumentación inesperada en la distribución")
    for prefijo in ("libcurl","libarchive","libv4l","libQt5Network","libavdevice","libvulkan","libLLVM","libdrm"):
        if list(lib.glob(prefijo+"*")):
            raise ValueError("Componente no utilizado en la distribución "+prefijo)
for p in (*(BASE/"pfsorter").glob("temas-*.f16"),*(BASE/"pfsorter").glob("temas-*.i8")):
    copiar(p,core/"app"/p.name)
escribir(core/"PenguinFrameSorter.svg",svg())
for p in (BASE/"licencias").glob("*.txt"):
    copiar(p,out/"licencias"/p.name)
copiar(BASE/"COPYING",out/"licencias/PenguinFrameSorter.txt")
copiar(BASE/"build/ffmpeg-8.1.4/COPYING.LGPLv2.1",out/"licencias/FFmpeg.txt")
copiar(BASE/"build/charla/LICENSE",out/"licencias/llama.cpp.txt")
for nombre,contenido in manuales(BASE):
    escribir(out/nombre,contenido)
entrada=core/"bin/pfsorter-core"
sp.run(["gcc","-O2","-std=gnu17","-fPIE","-pie","-fstack-protector-strong",
        "-D_FORTIFY_SOURCE=3","-Wall","-Wextra","-Werror","-s",
        "-Wl,-z,noexecstack,-z,now,-z,relro","seguridad/entrada.c","-ldl","-o",str(entrada)],check=True)
entrada.chmod(0o700)
inventario=out/"componentes.sha256"
escribir(inventario,"".join(suma(p)+"  "+str(p.relative_to(core))+"\n" for p in sorted(core.rglob("*")) if p.is_file()))
def objeto(nombre):
    gcc=nombre.startswith(("crtbegin","crtend","libgcc"))
    paquete="libgcc-14-dev" if gcc else "libc6-dev"
    ruta="usr/lib/gcc/x86_64-linux-gnu/14/" if gcc else "usr/lib/x86_64-linux-gnu/"
    return str(oficial.obtener(paquete,ruta+nombre)[0])
cmd=["gcc","-O2","-nostdlib","-static-pie","-std=gnu17","-fstack-protector-strong","-Wall","-Wextra","-Werror",
     "-Wno-deprecated-declarations","-D_FORTIFY_SOURCE=3","-Wl,-z,noexecstack,-z,now,-z,relro","-s",
     "-I"+str(extraido/"usr/include/x86_64-linux-gnu"),"-I"+str(extraido/"usr/include"),
     '-DFIRMA="'+suma(inventario)+'"',objeto("rcrt1.o"),objeto("crti.o"),objeto("crtbeginS.o"),
     "seguridad/lanzar.c",str(oficial.obtener("libssl-dev","usr/lib/x86_64-linux-gnu/libcrypto.a")[0]),
     "-Wl,--start-group",objeto("libgcc.a"),objeto("libgcc_eh.a"),objeto("libc.a"),"-Wl,--end-group",
     objeto("crtendS.o"),objeto("crtn.o"),"-o",str(out/"PenguinFrameSorter")]
if a.laboratorio:
    cmd.insert(1,"-DLABORATORIO")
if a.flatpak:
    cmd.insert(1,"-DDISTRIBUCION_FLATPAK")
sp.run(cmd,check=True)
(out/"PenguinFrameSorter").chmod(0o700)
escribir(out/"SHA256SUMS","".join(suma(p)+"  "+str(p.relative_to(out))+"\n" for p in sorted(out.rglob("*"))
                 if p.is_file() and p!=out/"SHA256SUMS"))
print("Preparado",out)
