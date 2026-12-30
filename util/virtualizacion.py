#!/usr/bin/python3
"""Materializa herramientas locales de ensayo. No instala nada ni usa la red."""
from pathlib import Path
import os,tarfile,subprocess,re,shutil,sys,tempfile
from procedencia import base,sha,indice,bloquear

datos=base/"build/maquina"
destino=datos/"herramientas"
def preparar():
    inventario=base/"terceros/virtualizacion.tsv"
    nombres={s.partition("\t")[0] for s in inventario.read_text().splitlines()[1:]}
    v=indice(False,nombres)
    with tempfile.TemporaryDirectory(dir=datos) as d:
        salida=Path(d)/"cotejo"
        bloquear([v[k] for k in sorted(nombres)],salida)
        if inventario.read_bytes()!=salida.read_bytes():
            raise ValueError("No corresponde a los índices firmados")
    destino.mkdir(mode=0o700)
    for k in sorted(nombres):
        h=v[k]["SHA256"]
        f=datos/(h+".deb")
        if not (f.is_file() and not f.is_symlink() and f.stat().st_size==int(v[k]["Size"]) and sha(f)==h):
            raise ValueError(k)
        with subprocess.Popen(["dpkg-deb","--fsys-tarfile",str(f)],stdout=subprocess.PIPE) as p:
            with tarfile.open(fileobj=p.stdout,mode="r|") as t:
                for m in t:
                    ruta=Path(m.name)
                    if not m.isfile() or not ruta.is_relative_to("usr") or ".." in ruta.parts:
                        continue
                    if not ruta.is_relative_to("usr/lib/x86_64-linux-gnu") and not any(
                         ruta.is_relative_to("usr/share/"+s) for s in ("seabios","qemu","X11/xkb")) and ruta.name not in (
                             "qemu-system-x86_64","mke2fs","Xvfb","xkbcomp","xauth","xwininfo"):
                        continue
                    d=destino/ruta
                    d.parent.mkdir(parents=True,exist_ok=True)
                    with t.extractfile(m) as a,d.open("xb") as s:
                        shutil.copyfileobj(a,s)
                    d.chmod(0o700 if m.mode&0o100 else 0o600)
            p.stdout.read()
            if p.wait():
                raise ValueError(k)
    lib=destino/"usr/lib/x86_64-linux-gnu"
    for p in list(lib.glob("*.so*")):
        v=subprocess.check_output(["readelf","-Wd",str(p)],text=True)
        for nombre in re.findall(r"\(SONAME\).*?\[(.+?)\]",v):
            if not re.fullmatch(r"lib[-+.a-zA-Z0-9_]+\.so(\.[0-9]+)*(?:t64)?",nombre):
                raise ValueError(nombre)
            if nombre!=p.name:
                (lib/nombre).symlink_to(p.name)
    print("Paquetes de prueba externos al producto, cotejados con las firmas de Debian",len(nombres))
if __name__=="__main__":
    if not __debug__ or os.getuid()==0:
        raise SystemExit(1)
    os.umask(0o077)
    preparar()
