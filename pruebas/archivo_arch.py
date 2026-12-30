#!/usr/bin/python3
"""Cotejar y abrir el paquete de prueba con herramientas del Arch firmado."""
import os,subprocess,tempfile,shutil,sys,ctypes as C
from pathlib import Path

def preparar_paquetes(base,so,raiz,carpeta):
    assert __debug__ and os.getuid()!=0 and os.getpid()==1
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    assert raiz.resolve()==raiz and os.path.ismount(raiz) and not list(raiz.iterdir())
    sys.path.insert(0,str(base/"util"))
    from procedencia import sha
    from auditar import verificar
    from manuales import manuales
    carpeta=carpeta.resolve(strict=True)
    empaquetado=carpeta.parent/"PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst"
    muestra=base/"dist/Muestra-PenguinFrameSorter.tar.zst"
    lib=C.CDLL(None,use_errno=True)
    muro=C.CDLL(str(base/"build/barrera.so"),use_errno=True)
    with tempfile.TemporaryDirectory(dir=raiz) as d:
        p=Path(d)
        sumas=""
        for f in (empaquetado,muestra):
            assert f.is_file() and f.resolve()==f and f.is_relative_to(base) and f.stat().st_nlink==1
            sumas+=sha(f)+"  "+f.name+"\n"
            shutil.copyfile(f,p/f.name)
        (p/"ENTREGA.sha256").write_text(sumas)
        print(sumas,end="",flush=True)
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
        def muestra_extraida(arbol):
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
        mapa=muestra_extraida(p/"Prueba PenguinFrameSorter")
        assert mapa==muestra_extraida(p/"regional/Prueba PenguinFrameSorter")
        assert any("ü" in str(k) for k in mapa)
        assert mapa[Path("1 Recuento/origen/a.jpeg")][1]==1410000000123456789
        print("Muestra en C y C.UTF-8 · 59 ficheros con 16 guías verificadas, UTF-8, carpetas vacías, SHA-256 y mtime ns correctos",flush=True)
        verificar(p/carpeta.name)
        for nombre in (carpeta.name,"Prueba PenguinFrameSorter"):
            (p/nombre).rename(raiz/nombre)
    print("Paquete y muestra extraídos con las herramientas de Arch Linux",flush=True)
    return raiz/"Prueba PenguinFrameSorter/1 Recuento"
