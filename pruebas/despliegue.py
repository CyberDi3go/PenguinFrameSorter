#!/usr/bin/python3
"""Cotejar los dos Flatpak instalados en el usuario desechable del constructor.

Verify only a marked test installation. No Flatpak command, user home, real
user profile, session bus or application is needed for this comparison.
"""
from pathlib import Path
import hashlib,os,re,stat

if not __debug__:
    raise SystemExit("Ejecuta sin optimización")

base=Path(__file__).resolve().parents[1]
laboratorio=base/"build/flatpak/verificacion"
nombres=("local.pfsorter.Base","local.pfsorter.PenguinFrameSorter")
rama="x86_64/1.0-dev"


def normal(p,carpeta):
    t=p.lstat()
    assert t.st_uid==os.getuid() and not (t.st_mode&0o7022)
    assert (stat.S_ISDIR if carpeta else stat.S_ISREG)(t.st_mode)
    return t


def archivo(p):
    normal(p,False)
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def activo(raiz,tipo,n):
    ruta=raiz/tipo/n/rama
    assert ruta.resolve()==ruta
    normal(ruta,True)
    h=str((ruta/"active").readlink())
    assert re.fullmatch("[a-f0-9]{64}",h)
    d=ruta/h
    normal(d,True)
    normal(d/"files",True)
    if tipo=="app":
        assert str((raiz/tipo/n/"current").readlink())==rama
    return d


def cotejar(raiz):
    assert __debug__ and os.getuid()==os.geteuid()!=0 and raiz.resolve()==raiz
    normal(raiz,True)
    for k,tipo in enumerate(("runtime","app")):
        n=nombres[k]
        assert {p.name for p in (raiz/tipo).iterdir()}=={n}
        d=activo(raiz,tipo,n)
        registro=base/"terceros"/("base-flatpak.sha256" if k==0 else "menu-flatpak.sha256")
        items={s[66:]:s[:64] for s in registro.read_text("ascii").splitlines()}
        assert len(items)==(17 if k==0 else 3) and "metadata" in items
        ejecutables={"files/lib64/ld-linux-x86-64.so.2"}
        if k:
            # First validate the manifest against an independent pinned hash.
            p=d/"files/bin"
            normal(p,True)
            f=base/"terceros/publicacion-flatpak.sha256"
            filas=f.read_text("ascii").splitlines()
            assert [s[66:] for s in filas]==["PenguinFrameSorter","componentes.sha256","SHA256SUMS"]
            for s in filas:
                assert archivo(p/s[66:])==s[:64]
            items["files/bin/SHA256SUMS"]=filas[-1][:64]
            for s in (p/"SHA256SUMS").read_text().splitlines():
                assert re.fullmatch(r"[a-f0-9]{64}  [^\x00-\x1f]+",s)
                clave="files/bin/"+s[66:]
                assert clave not in items and ".." not in Path(clave).parts
                items[clave]=s[:64]
            ejecutables={"files/bin/PenguinFrameSorter","files/bin/nucleo/bin/pfsorter-core"}
        assert archivo(d/"metadata")==items.pop("metadata")
        # Flatpak creates the lock and four runtime placeholders at deploy
        # time. Never follow the resolver link, including on an offline host.
        vacios={"files/.ref"}
        if not k:
            vacios.update("files/etc/"+s for s in ("group","machine-id","passwd"))
        enlace=not k
        comprobados=0
        for p in (d/"files").rglob("*"):
            clave=str(p.relative_to(d))
            if p.is_symlink():
                assert enlace and clave=="files/etc/resolv.conf"
                assert str(p.readlink())=="/run/host/monitor/resolv.conf"
                enlace=False
                continue
            if p.is_dir():
                normal(p,True)
                continue
            t=normal(p,False)
            assert bool(t.st_mode&0o111)==(clave in ejecutables)
            if clave in vacios:
                assert t.st_size==0
                vacios.remove(clave)
                continue
            assert clave in items and archivo(p)==items.pop(clave)
            comprobados+=1
        assert not (vacios or enlace or items)
        print(n,comprobados,"archivos y metadatos de instalación cotejados",flush=True)


def lugar():
    assert __debug__ and os.getuid()!=0 and Path.cwd()==base and laboratorio.resolve()==laboratorio
    sello=laboratorio/".ensayo-local"
    normal(sello,False)
    assert sello.read_bytes()==b"PenguinFrameSorter-1.0-dev\n"
    return laboratorio/"data/flatpak"


if __name__=="__main__":
    cotejar(lugar())
    print("DESPLIEGUE_OK")
