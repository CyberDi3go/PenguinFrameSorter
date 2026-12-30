#!/usr/bin/python3
"""Preparador sin red del banco gráfico adicional. No se instala ningún paquete."""
from pathlib import Path
import os,tarfile,subprocess,re,shutil,tempfile
from procedencia import base,sha,indice,bloquear

datos=base/"build/wayland"
destino=datos/"herramientas"
prefijo="usr/lib/x86_64-linux-gnu/"
admitidos={
    "usr/bin/Xwayland":"Xwayland",
    "usr/bin/weston":"weston",
    prefijo+"libseat.so.1":"libseat.so.1",
    prefijo+"libweston-14.so.0.0.2":"libweston-14.so.0",
    prefijo+"libweston-14/headless-backend.so":"headless-backend.so",
    prefijo+"weston/kiosk-shell.so":"kiosk-shell.so",
    prefijo+"weston/libexec_weston.so.0.0.0":"libexec_weston.so.0",
}
def principal():
    if not __debug__ or os.getuid()==0 or datos.resolve()!=datos or Path.cwd()!=base:
        raise SystemExit(1)
    os.umask(0o077)
    inventario=base/"terceros/pantalla.tsv"
    nombres={s.partition("\t")[0] for s in inventario.read_text().splitlines()[1:]}
    v=indice(False,nombres)
    assert nombres==set(v)=={"libweston-14-0","weston","xwayland","libseat1"}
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
        print(k,v[k]["Version"],"SHA-256 cotejado con el índice firmado",flush=True)
        with subprocess.Popen(["dpkg-deb","--fsys-tarfile",str(f)],stdout=subprocess.PIPE) as p:
            with tarfile.open(fileobj=p.stdout,mode="r|") as t:
                for m in t:
                    ruta=Path(m.name).as_posix()
                    if not m.isfile() or ruta not in admitidos:
                        continue
                    d=destino/admitidos[ruta]
                    with t.extractfile(m) as a,d.open("xb") as s:
                        shutil.copyfileobj(a,s)
                    d.chmod(0o700 if ruta.startswith("usr/bin/") else 0o600)
            p.stdout.read()
            if p.wait():
                raise ValueError(k)
    assert set(p.name for p in destino.iterdir())==set(admitidos.values())
    (destino/"SHA256SUMS").write_text("".join(sha(destino/p)+"  "+p+"\n" for p in sorted(admitidos.values())))
    print("Preparada pantalla ficticia en",len(admitidos),"archivos sin instalación.",flush=True)
if __name__=="__main__":
    principal()
