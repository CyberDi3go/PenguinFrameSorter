#!/usr/bin/python3
"""Verificar el Flatpak único y el entorno de sistema en el perfil de ensayos.

Verify only a marked test installation. No Flatpak command, user home, real
user profile, session bus or application is needed for this comparison.
"""
from pathlib import Path
import hashlib,os,re,stat,sys

if not __debug__:
    raise SystemExit("Ejecuta sin optimización")

base=Path(__file__).resolve().parents[1]
laboratorio=base/"build/flatpak/actualizacion/verificacion"
plataforma=base/"build/flatpak/plataforma"
nombres=("org.freedesktop.Platform","local.pfsorter.PenguinFrameSorter")
FDO="55c0997eecae4eeeb6701b6f95c830388eee17280bb4d9e48f5e50368200188b"
ARBOL="7104f97d206c599f8d862649c0bb87e50b3d9c654f8151d404931e7f5059215c"
rama="x86_64/1.0"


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
    ruta=raiz/tipo/n/(rama if tipo=="app" else "x86_64/26.08")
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


def arbol_plataforma(d):
    """Fingerprint a throwaway Freedesktop deployment, including all link
    targets but without following them or reading outside the runtime.
    """
    import json
    flujo=hashlib.sha256()
    cuenta=[0,0,0]
    def visitar(p):
        t=p.lstat()
        assert t.st_uid==os.getuid()
        if stat.S_ISLNK(t.st_mode):
            contenido=os.readlink(p)
            cuenta[2]+=1
        else:
            assert not t.st_mode&0o6022,(p.name,oct(t.st_mode))
            if stat.S_ISDIR(t.st_mode):
                contenido=None
                cuenta[0]+=1
            else:
                assert stat.S_ISREG(t.st_mode)
                with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as f:
                    assert os.path.samestat(t,os.fstat(f.fileno()))
                    contenido=hashlib.file_digest(f,"sha256").hexdigest()
                cuenta[1]+=1
        fila=[str(p.relative_to(d)),t.st_mode,contenido]
        flujo.update((json.dumps(fila,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii"))
        if stat.S_ISDIR(t.st_mode):
            for hijo in sorted(p.iterdir()):
                visitar(hijo)
    visitar(d/"metadata")
    visitar(d/"files")
    return flujo.hexdigest(),tuple(cuenta)


def verificar_plataforma(raiz,*,previa=False):
    assert __debug__ and os.getuid()==os.geteuid()!=0 and raiz.resolve()==raiz
    normal(raiz,True)
    if previa:
        assert raiz==plataforma/"data/flatpak"
        assert not os.path.lexists(raiz/"app")
        marca=plataforma/".ensayo-local"
        normal(marca,False)
        assert marca.read_text()=="Freedesktop-26.08-PenguinFrameSorter\n"
    normal(raiz/"runtime",True)
    assert {p.name for p in (raiz/"runtime").iterdir()}=={nombres[0]}
    d=activo(raiz,"runtime",nombres[0])
    assert d.name==FDO
    h,cuenta=arbol_plataforma(d)
    assert h==ARBOL and cuenta==(1949,13797,2520)
    print("Freedesktop 26.08 · 13797 archivos con metadatos, 1949 directorios, 2520 enlaces sin seguir",flush=True)


def cotejar(raiz):
    verificar_plataforma(raiz)
    n=nombres[1]
    normal(raiz/"app",True)
    assert {p.name for p in (raiz/"app").iterdir()}=={n}
    d=activo(raiz,"app",n)
    registro=base/"terceros/menu-flatpak.sha256"
    items={s[66:]:s[:64] for s in registro.read_text("ascii").splitlines()}
    assert len(items)==3 and "metadata" in items
    # First validate the manifest against an independent pinned hash.
    p=d/"files/bin"
    normal(p,True)
    f=base/"terceros/publicacion-2.0.sha256"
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
    # Los dos motores de la tarjeta gráfica son programas aparte.
    ejecutables={"files/bin/PenguinFrameSorter","files/bin/nucleo/bin/pfsorter-core","files/bin/nucleo/grafica/motor","files/bin/nucleo/grafica/repaso"}
    assert archivo(d/"metadata")==items.pop("metadata")
    vacios={"files/.ref"}
    comprobados=0
    for p in (d/"files").rglob("*"):
        clave=str(p.relative_to(d))
        assert not p.is_symlink()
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
    assert not (vacios or items)
    print(n,comprobados,"archivos y metadatos de instalación cotejados",flush=True)


def lugar():
    assert __debug__ and os.getuid()!=0 and Path.cwd()==base and laboratorio.resolve()==laboratorio
    sello=laboratorio/".ensayo-local"
    normal(sello,False)
    assert sello.read_bytes()==b"PenguinFrameSorter-1.0\n"
    return laboratorio/"data/flatpak"


if __name__=="__main__":
    if sys.argv[1:]==["--plataforma"]:
        verificar_plataforma(plataforma/"data/flatpak",previa=True)
    else:
        assert not sys.argv[1:]
        cotejar(lugar())
    print("DESPLIEGUE_OK")
