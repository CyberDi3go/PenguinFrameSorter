#!/usr/bin/python3
"""Cotejar y abrir el paquete de prueba con herramientas del Arch firmado."""
import os,subprocess,tempfile,shutil,sys,ctypes as C
from pathlib import Path

def herramientas(base,so,p):
    lib=C.CDLL(None,use_errno=True)
    muro=C.CDLL(str(base/"build/barrera.so"),use_errno=True)
    def arch(programa,*args,sub="",locale="C.UTF-8"):
        def aislar():
            os.unshare(os.CLONE_NEWNS)
            fd=os.open(so,os.O_PATH|os.O_DIRECTORY|os.O_NOFOLLOW)
            assert muro.enlazar_ro(fd,os.fsencode(so),2)==0
            os.close(fd)
            assert lib.mount(os.fsencode(p),os.fsencode(so/"tmp"),None,4096,None)==0
            os.chdir(so)
            os.chroot(".")
            os.chdir("/tmp/"+sub)
            assert os.geteuid()!=0 and lib.prctl(38,1,0,0,0)==0
        assert programa in ("bsdtar","sha256sum")
        r=subprocess.run(["/usr/bin/"+programa,*args],preexec_fn=aislar,stdin=subprocess.DEVNULL,
              env={"HOME":"/inexistente","LC_ALL":locale,"PATH":"/usr/bin","TZ":"UTC"},
              capture_output=True,timeout=240)
        if r.returncode:
            raise RuntimeError(programa,r.returncode,r.stderr[-400:],r.stdout[-300:])
        return r.stdout.decode("utf8")
    return arch


def datos_muestra(base,arbol):
    from manuales import manuales
    from procedencia import sha
    salida={}
    for f in arbol.rglob("*"):
        assert not f.is_symlink() and (f.is_file() or f.is_dir())
        salida[f.relative_to(arbol)]=(sha(f),f.stat().st_mtime_ns) if f.is_file() else None
    guias=dict(manuales(base))
    assert len(guias)==16 and sum(v is not None for v in salida.values())==9+33+len(guias)+1
    for nombre,contenido in guias.items():
        assert (arbol/nombre).read_bytes()==contenido.encode("utf-8")
    for carpeta in ("1 Recuento","2 Galería"):
        for nombre in ("catalogo","copias"):
            assert not list((arbol/carpeta/nombre).iterdir())
    return salida


def preparar_paquetes(base,so,raiz,carpeta):
    assert __debug__ and os.getuid()!=0 and os.getpid()==1
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    assert raiz.resolve()==raiz and os.path.ismount(raiz) and not list(raiz.iterdir())
    sys.path.insert(0,str(base/"util"))
    from procedencia import sha
    from auditar import verificar
    carpeta=carpeta.resolve(strict=True)
    empaquetado=carpeta.parent/"PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst"
    muestra=base/"dist/Muestra-PenguinFrameSorter.tar.zst"
    with tempfile.TemporaryDirectory(dir=raiz) as d:
        p=Path(d)
        sumas=""
        for f in (empaquetado,muestra):
            assert f.is_file() and f.resolve()==f and f.is_relative_to(base) and f.stat().st_nlink==1
            sumas+=sha(f)+"  "+f.name+"\n"
            shutil.copyfile(f,p/f.name)
        (p/"ENTREGA.sha256").write_text(sumas)
        print(sumas,end="",flush=True)
        arch=herramientas(base,so,p)
        for programa in ("bsdtar","sha256sum"):
            print(arch(programa,"--version").splitlines()[0],flush=True)
        print(arch("sha256sum","--check","ENTREGA.sha256"),end="",flush=True)
        for f,nombre in ((empaquetado,carpeta.name),(muestra,"Prueba PenguinFrameSorter")):
            arch("bsdtar","-xf",f.name)
            arch("sha256sum","--check","--quiet","SHA256SUMS",sub=nombre)
            assert all(not x.is_symlink() and (x.is_dir() or x.is_file()) for x in (p/nombre).rglob("*"))
            print("Inventario interior de",nombre,"correcto",flush=True)
        arch("sha256sum","--check","--quiet","../componentes.sha256",sub=carpeta.name+"/nucleo")
        assert sha(p/carpeta.name/"SHA256SUMS")==sha(carpeta/"SHA256SUMS")
        # Segunda extracción desechable. Archivos cortos UTF-8 y ns con
        # independencia de la configuración regional del gestor de archivos.
        (p/"regional").mkdir(mode=0o700)
        arch("bsdtar","-xf","../"+muestra.name,sub="regional",locale="C")
        mapa=datos_muestra(base,p/"Prueba PenguinFrameSorter")
        assert mapa==datos_muestra(base,p/"regional/Prueba PenguinFrameSorter")
        assert any("ü" in str(k) for k in mapa)
        assert mapa[Path("1 Recuento/origen/a.jpeg")][1]==1410000000123456789
        print("Muestra en C y C.UTF-8 · 59 ficheros con 16 guías verificadas, UTF-8, carpetas vacías, SHA-256 y mtime ns correctos",flush=True)
        verificar(p/carpeta.name)
        for nombre in (carpeta.name,"Prueba PenguinFrameSorter"):
            (p/nombre).rename(raiz/nombre)
    print("Paquete y muestra extraídos con las herramientas de Arch Linux",flush=True)
    return raiz/"Prueba PenguinFrameSorter/1 Recuento"


def medir_recuento(carpeta):
    """Known demo tree only. Cross-check the seven inputs with the reader's guide."""
    from procedencia import sha
    origen=carpeta/"1 Recuento/origen"
    grupos=(("a.jpeg","z.JpG","Familia antigua/ü 3"),("a.mov","Familia antigua/b.mov"),
            ("edicion.png",),("sol.png",))
    sellos=set()
    resumen=[]
    for grupo in grupos:
        datos=set()
        for nombre in grupo:
            f=origen/nombre
            assert f.is_file() and f.resolve()==f and f.stat().st_nlink==1
            datos.add((f.stat().st_size,sha(f)))
        (cantidad,sello),=datos
        sellos.add(sello)
        resumen.append(f"Muestra B · {len(grupo)} × {cantidad} · {sello}")
    assert len(sellos)==4
    return resumen


def probar_conjunto():
    """Extraer la descarga Flatpak en Arch aislado, sin instalar ni abrir la aplicación."""
    assert __debug__ and sys.argv[1:]==["--conjunto"] and os.getuid()==os.geteuid()!=0
    assert os.getpid()==1 and len(Path("/proc/net/dev").read_text().splitlines())==3
    assert Path("/proc/self/uid_map").read_text().split()==[str(os.getuid())]*2+["1"]
    from arch_grafico import base,so,raiz,tmp
    sys.path.insert(0,str(base/"util"))
    from paquetes import FICHEROS, SALIDA, RAIZ, archivo
    from distribuir import crear
    paquete=base/"dist/PenguinFrameSorter-1.0-dev-flatpak-x86_64.tar.zst"
    construido=RAIZ/"conjunto/PFS-Flatpak"
    crear(construido,paquete,True,solo=True)
    assert raiz.resolve()==raiz and not os.path.ismount(raiz)
    raiz.mkdir(exist_ok=True)
    tmp(raiz,"1600M")
    assert os.path.ismount(raiz) and not list(raiz.iterdir())
    with tempfile.TemporaryDirectory(dir=raiz) as d:
        p=Path(d)
        arch=herramientas(base,so,p)
        shutil.copyfile(paquete,p/paquete.name)
        assert archivo(p/paquete.name)==archivo(paquete)
        origen=datos_muestra(base,construido/"Prueba PenguinFrameSorter")
        assert origen==datos_muestra(base,base/"build/guiada/Prueba PenguinFrameSorter")
        resumen=medir_recuento(base/"build/guiada/Prueba PenguinFrameSorter")
        print(*resumen,sep="\n",flush=True)
        for programa in ("bsdtar","sha256sum"):
            print(arch(programa,"--version").splitlines()[0].rstrip(),flush=True)
        for idioma in ("C","C.UTF-8"):
            with tempfile.TemporaryDirectory(dir=p) as s:
                destino=Path(s)
                arch("bsdtar","-xf","../"+paquete.name,sub=destino.name,locale=idioma)
                assert [f.name for f in destino.iterdir()]==["PFS-Flatpak"]
                a=destino/"PFS-Flatpak"
                assert not a.is_symlink() and {f.name for f in a.iterdir()}=={
                    *FICHEROS,"Prueba PenguinFrameSorter","LEEME.txt","SHA256SUMS"}
                for n in ("LEEME.txt","SHA256SUMS"):
                    assert archivo(a/n)==archivo(construido/n)
                for n in FICHEROS:
                    assert archivo(a/n)==archivo(SALIDA/n)
                assert datos_muestra(base,a/"Prueba PenguinFrameSorter")==origen
                assert medir_recuento(a/"Prueba PenguinFrameSorter")==resumen
                arch("sha256sum","--check","--quiet","SHA256SUMS",sub=str(a.relative_to(p)),locale=idioma)
                assert not any(f.stat().st_mode&0o111 for f in a.rglob("*") if f.is_file())
                print(idioma,"· ambos Flatpak idénticos, muestra sin cambios, cero ficheros ejecutables",flush=True)
    print("CONJUNTO_ARCH_OK",flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit(1)
    probar_conjunto()
