#!/usr/bin/python3
"""Stage one application bundle for a standard Freedesktop runtime. No host configuration or installation."""
from pathlib import Path
import argparse
import os
import subprocess
from procedencia import base
from icono import svg

ID="local.pfsorter.PenguinFrameSorter"
RAMA="1.0"
RUNTIME="org.freedesktop.Platform/x86_64/26.08"
SDK="org.freedesktop.Sdk/x86_64/26.08"


def nuevo(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("x",encoding="utf-8") as f:
        f.write(s)


def aplicacion(d):
    binarios=d/"files/bin"
    if binarios.resolve()!=binarios or not (binarios/"PenguinFrameSorter").is_file():
        raise ValueError("Se necesita el ejecutable Flatpak")
    if (binarios/"nucleo/app/recinto.py").read_bytes()!=(base/"plataformas/flatpak/recinto.py").read_bytes():
        raise ValueError("Se necesita la variante Landlock")
    nuevo(d/"metadata",f"[Application]\nname={ID}\nruntime={RUNTIME}\nsdk={SDK}\ncommand=PenguinFrameSorter\n")
    share=d/"files/share"
    icono=share/"icons/hicolor/scalable/apps"/(ID+".svg")
    nuevo(icono,svg())
    escritorio=share/"applications"/(ID+".desktop")
    nuevo(escritorio,f"""[Desktop Entry]
Type=Application
Name=Penguin Frame Sorter
Comment=Sort your photos and videos into folders by topic, offline
Comment[es]=Ordena tus fotos y vídeos en carpetas por temas, sin conexión
Keywords=photos;videos;sort;organize;duplicates;
Keywords[es]=fotos;vídeos;ordenar;organizar;repetidas;
Exec=PenguinFrameSorter
Icon={ID}
Terminal=false
Categories=Graphics;Photography;
StartupNotify=false
StartupWMClass={ID}
""")
    subprocess.run(["/usr/bin/desktop-file-validate",escritorio],check=True)
    print("Flatpak · metadatos, icono y entrada de menú revisados")


def main():
    p=argparse.ArgumentParser()
    p.add_argument("operacion",choices=("app",))
    p.add_argument("directorio",type=Path)
    a=p.parse_args()
    d=Path.cwd()/a.directorio
    if (os.getuid()==0 or Path.cwd()!=base or d.resolve()!=d
            or not d.is_relative_to(base/"build") or len(d.parts)<len(base.parts)+2):
        raise SystemExit("Trabaja en un subdirectorio nuevo del laboratorio")
    os.umask(0o077)
    aplicacion(d)


if __name__=="__main__":
    main()
