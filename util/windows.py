#!/usr/bin/python3
"""Herramientas de pruebas cruzadas a partir de paquetes firmados.

Build the Windows lab toolchain from local Debian archives. No installation,
maintainer scripts, network, or Windows binaries executed on the build host.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
from procedencia import base,bloquear,indice,sha

dest=base/"build/windows"
prefijo="x86_64-w64-mingw32"
usr=dest/"herramientas/usr"
seleccion=("usr/bin","usr/lib/gcc/"+prefijo,"usr/share/mingw-w64/include","usr/"+prefijo)

def preparar():
    if not __debug__ or os.getuid()==0 or dest.resolve()!=dest or not dest.is_dir():
        raise SystemExit("Trabaja dentro del constructor desechable y sin permisos elevados.")
    os.umask(0o077)
    tabla=base/"terceros/windows.tsv"
    nombres=sorted({x.partition("\t")[0] for x in tabla.read_text().splitlines()[1:]})
    v=indice(False,set(nombres))
    with tempfile.TemporaryDirectory(dir=dest) as d:
        salida=Path(d)/"cotejo"
        bloquear([v[k] for k in nombres],salida)
        if len(nombres)!=6 or salida.read_bytes()!=tabla.read_bytes():
            raise ValueError("El inventario no corresponde a los índices firmados")
    raiz=usr.parent
    raiz.mkdir()
    enlaces=[]
    for k in nombres:
        f=dest/(v[k]["SHA256"]+".deb")
        if f.is_symlink() or not f.is_file() or f.stat().st_size!=int(v[k]["Size"]) or sha(f)!=v[k]["SHA256"]:
            raise ValueError(k)
        with subprocess.Popen(["dpkg-deb","--fsys-tarfile",f],stdout=subprocess.PIPE) as p:
            with tarfile.open(fileobj=p.stdout,mode="r|") as t:
                for m in t:
                    ruta=Path(m.name)
                    if ".." in ruta.parts or not any(ruta.is_relative_to(r) for r in seleccion):
                        continue
                    a=raiz/ruta
                    a.parent.mkdir(parents=True,exist_ok=True)
                    if m.isfile():
                        with t.extractfile(m) as s,a.open("xb") as h:
                            shutil.copyfileobj(s,h)
                        a.chmod(0o700 if m.mode&0o100 else 0o600)
                    elif m.issym():
                        enlaces.append((a,Path(m.linkname)))
            p.stdout.read()
            if p.wait():
                raise ValueError(k)
    for a,nombre in enlaces:
        if nombre.is_absolute() or not (a.parent/nombre).resolve().is_relative_to(usr):
            raise ValueError("Enlace externo no permitido")
        a.symlink_to(nombre)
    # No alternatives configured on the host. Keep GCC's tools inside this tree.
    for nombre in ("gcc","objdump","as","ld"):
        p=usr/"bin"/(prefijo+"-"+nombre+("-14-posix" if nombre=="gcc" else ""))
        if p.resolve()!=p or not p.is_file():
            raise ValueError(nombre)
    print("Cotejadas firmas de Debian, tamaños, sumas y versiones de seis paquetes de MinGW-w64.")

if __name__=="__main__":
    preparar()
