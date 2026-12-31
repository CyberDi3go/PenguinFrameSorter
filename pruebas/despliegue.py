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
    f=base/"terceros/publicacion-1.0.1.sha256"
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


def paridad(raiz):
    """Cotejo independiente de archivos en dos destinos fijos de prueba.

    Cross-check each pinned manifest and read the payloads without starting
    either executable. The two launchers and isolation backends are distinct.
    """
    a=base/"dist/PenguinFrameSorter 1.0-dev"
    b=activo(raiz,"app",nombres[1])/"files/bin"
    def ver(d,h):
        assert d.resolve()==d
        normal(d,True)
        sello=(base/"terceros"/h).read_text("ascii").splitlines()
        assert len(sello)==3 and sello[-1][64:]=="  SHA256SUMS"
        assert archivo(d/"SHA256SUMS")==sello[-1][:64]
        esperado={}
        for linea in (d/"SHA256SUMS").read_text("utf-8").splitlines():
            assert re.fullmatch(r"[a-f0-9]{64}  [^\x00-\x1f]+",linea)
            k=linea[66:]
            assert k not in esperado and not k.startswith("/") and ".." not in Path(k).parts
            if k.startswith(("nucleo/","modelos/")):
                esperado[k]=linea[:64]
        real={}
        for rama_local in ("nucleo","modelos"):
            normal(d/rama_local,True)
            for p in (d/rama_local).rglob("*"):
                assert not p.is_symlink()
                if p.is_dir():
                    normal(p,True)
                    continue
                k=str(p.relative_to(d))
                t=normal(p,False)
                assert k in esperado and archivo(p)==esperado[k]
                assert bool(t.st_mode&0o111)==(k=="nucleo/bin/pfsorter-core")
                real[k]=(esperado[k],t.st_size)
        assert real.keys()==esperado.keys()
        return real
    x=ver(a,"publicacion.sha256")
    y=ver(b,"publicacion-1.0.1.sha256")
    assert len(x)==784 and len(y)==786 and x.keys() < y.keys()
    assert y.keys()-x.keys()=={"nucleo/app/estadisticas.py","nucleo/app/guardar_txt.py"}
    distintos={k for k in x if x[k]!=y[k]}
    # Compare against the archived pre-release portable. Exact allowed
    # differences are pinned in both manifests. No changes to native media
    # readers, inference code or any model may sneak into this comparison.
    cambios={"almacen","base","control","explorar","exportar","ingles","interfaz",
             "inventario","planes","recinto","rutas","seleccion","busqueda","motor"}
    assert distintos=={"nucleo/app/"+k+".py" for k in cambios}|{"nucleo/lib/barrera.so"}
    modelos={k.split("/")[1] for k in x if k.startswith("modelos/")}
    assert modelos=={"bpe.gz","clip.f16","eng.traineddata","sface.onnx","spa.traineddata","yunet.onnx"}
    print("Portable y Flatpak · 784 y 786 archivos contrastados con sus manifiestos fijados")
    print("Tipo, SHA-256, longitud y permiso de ejecución coincidentes en 763 de 778 componentes y 6 de 6 datos de modelos")
    for nombre in sorted(modelos):
        digest,n=x["modelos/"+nombre]
        print(nombre,n,digest)
    print("Cambios de la edición 1.0.1 frente al portable de desarrollo",*sorted(distintos))
    print("PARIDAD_OK")


def lugar():
    assert __debug__ and os.getuid()!=0 and Path.cwd()==base and laboratorio.resolve()==laboratorio
    sello=laboratorio/".ensayo-local"
    normal(sello,False)
    assert sello.read_bytes()==b"PenguinFrameSorter-1.0.1\n"
    return laboratorio/"data/flatpak"


if __name__=="__main__":
    if sys.argv[1:]==["--plataforma"]:
        verificar_plataforma(plataforma/"data/flatpak",previa=True)
    else:
        assert sys.argv[1:] in ([],["--comparar"])
        raiz=lugar()
        cotejar(raiz)
        if sys.argv[1:]==["--comparar"]:
            paridad(raiz)
    print("DESPLIEGUE_OK")
