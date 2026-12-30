#!/usr/bin/python3
"""Stage two private offline Flatpak bundles. No host configuration or installation."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
from debs import Archivos
from procedencia import base,sha
from icono import svg

ID="local.pfsorter.PenguinFrameSorter"
NOMBRE="local.pfsorter.Base"
RAMA="1.0-dev"
RUNTIME=NOMBRE+"/x86_64/"+RAMA
LIBC=("ld-linux-x86-64.so.2","libc.so.6","libm.so.6","libresolv.so.2",
      "libpthread.so.0","libdl.so.2","libmvec.so.1","libutil.so.1","librt.so.1")


def nuevo(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("x",encoding="utf-8") as f:
        f.write(s)


def entorno(d):
    oficial=Archivos()
    d.mkdir(mode=0o700)
    for k in ("files","export","usr/etc","usr/bin","usr/lib64","usr/lib/x86_64-linux-gnu","usr/share/doc/libc6",
              "usr/share/common-licenses"):
        (d/k).mkdir(parents=True)
    nuevo(d/"metadata",f"[Runtime]\nname={NOMBRE}\nruntime={RUNTIME}\nsdk={RUNTIME}\n")
    nuevo(d/"usr/etc/os-release",'NAME="Penguin Frame Sorter Base"\nID=pfsorter\nVERSION_ID=1.0-dev\n')
    lista=[]
    for n in LIBC:
        src="usr/lib/x86_64-linux-gnu/"+n
        destino="usr/lib64/"+n if n.startswith("ld-") else src
        lista.append(("libc6",src,destino))
    lista.append(("libc6","usr/share/doc/libc6/copyright","usr/share/doc/libc6/copyright"))
    for n in ("LGPL-2.1","GPL-2","GPL-3","LGPL-3"):
        src="usr/share/common-licenses/"+n
        lista.append(("base-files",src,src))
    registro=["package\tpath\tdeployed\tsha256\n"]
    for paquete,ruta,destino in lista:
        p=oficial.obtener(paquete,ruta)[0]
        q=d/destino
        shutil.copyfile(p,q)
        if sha(q)!=sha(p):
            raise ValueError("No corresponde el fichero de ejecución")
        q.chmod(0o755 if q.name.startswith("ld-") else 0o644)
        registro.append("\t".join((paquete,ruta,destino,sha(q)))+"\n")
    nuevo(d/"usr/share/doc/libc6/inventory.tsv","".join(registro))
    print("Flatpak runtime ·",len(LIBC),"objetos ELF de libc6, inventario y licencias verificados")


def aplicacion(d):
    binarios=d/"files/bin"
    if binarios.resolve()!=binarios or not (binarios/"PenguinFrameSorter").is_file():
        raise ValueError("Se necesita el ejecutable Flatpak")
    if (binarios/"nucleo/app/recinto.py").read_bytes()!=(base/"plataformas/flatpak/recinto.py").read_bytes():
        raise ValueError("Se necesita la variante Landlock")
    nuevo(d/"metadata",f"[Application]\nname={ID}\nruntime={RUNTIME}\nsdk={RUNTIME}\ncommand=PenguinFrameSorter\n")
    share=d/"files/share"
    icono=share/"icons/hicolor/scalable/apps"/(ID+".svg")
    nuevo(icono,svg())
    escritorio=share/"applications"/(ID+".desktop")
    nuevo(escritorio,f"""[Desktop Entry]
Type=Application
Name=Penguin Frame Sorter
Comment=Review photos and videos locally and export verified copies
Comment[es]=Revisa fotos y vídeos en local y exporta copias verificadas
Exec=PenguinFrameSorter
Icon={ID}
Terminal=false
Categories=Graphics;Photography;
StartupNotify=false
""")
    subprocess.run(["/usr/bin/desktop-file-validate",escritorio],check=True)
    print("Flatpak · metadatos, icono y entrada de menú revisados")


def main():
    p=argparse.ArgumentParser()
    p.add_argument("operacion",choices=("base","app"))
    p.add_argument("directorio",type=Path)
    a=p.parse_args()
    d=Path.cwd()/a.directorio
    if (os.getuid()==0 or Path.cwd()!=base or d.resolve()!=d
            or not d.is_relative_to(base/"build") or len(d.parts)<len(base.parts)+2):
        raise SystemExit("Trabaja en un subdirectorio nuevo del laboratorio")
    os.umask(0o077)
    (entorno if a.operacion=="base" else aplicacion)(d)


if __name__=="__main__":
    main()
