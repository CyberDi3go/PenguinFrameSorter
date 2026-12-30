"""Rechazo de tipos y montajes inesperados durante el cotejo del núcleo portable."""
from pathlib import Path
import tempfile,subprocess,sys,os,shutil,ctypes
from ensayo import no_acceso

def verificar(ejecutable):
    assert os.getpid()==1 and os.getuid()!=0 and len(Path("/proc/net/dev").read_text().splitlines())==3
    assert Path("/proc/self/uid_map").read_text().split()==[str(os.getuid())]*2+["1"]
    assert not any("shared:" in s for s in Path("/proc/self/mountinfo").read_text().splitlines())
    with tempfile.TemporaryDirectory(prefix="cierres-",dir="build") as sitio:
        ensayo=Path(sitio)
        d=ensayo/"Zona del ensayo"
        shutil.copytree(Path(ejecutable).resolve().parent,d,ignore=shutil.ignore_patterns("modelos"))
        (d/"nucleo/modelos").mkdir()
        f=d/"nucleo/app/conceptos.py"
        entrada=d/"nucleo/bin/pfsorter-core"
        assert not (d/"nucleo/bin/python3.13").exists()
        biblioteca=d/"nucleo/lib/libpython3.13.so.1.0"
        guion=ensayo/"ignorar.py"
        guion.write_text("raise SystemExit(75)\n")
        for extra in ([],["-c","raise SystemExit(75)"],[str(guion)]):
            with no_acceso([guion,biblioteca]):
                r=subprocess.run([str(entrada),*extra],capture_output=True,timeout=10,
                                 cwd=d,env={"PYTHONSTARTUP":str(guion)})
            assert r.returncode==108 and not r.stdout and not r.stderr
        print("Tres invocaciones directas rechazadas antes de cargar Python o leer el guion.",flush=True)
        def traza():
            # Solo rutas del ensayo. La salida completa de strace se mantiene en RAM.
            cmd=["/usr/bin/strace","-qq","-e","trace=execve,newfstatat,openat2,openat",
                 str(d/"PenguinFrameSorter")]
            r=subprocess.run(cmd,capture_output=True,timeout=90,env={})
            assert r.returncode==105 and not r.stdout
            lineas=r.stderr.splitlines()
            assert sum(b"execve(" in s for s in lineas)==1
            return lineas
        def solo_ficha(nombre):
            accesos=[s for s in traza() if b'"'+nombre+b'"' in s]
            assert accesos and all(b"openat2(" in s and b"O_PATH" in s and b"RESOLVE_NO_XDEV" in s
                                  for s in accesos)
        guardado=ensayo/"fuera"
        f.rename(guardado)
        os.mkfifo(f,0o600)
        with no_acceso([f]):
            solo_ficha(b"app/conceptos.py")
        f.unlink()
        guardado.rename(f)
        print("Tubería donde se esperaba un módulo. Solo O_PATH. Sin apertura de contenido.",flush=True)
        a=d/"componentes.sha256"
        a.rename(guardado)
        os.mkfifo(a,0o600)
        with no_acceso([a]):
            solo_ficha(b"componentes.sha256")
        a.unlink()
        guardado.rename(a)
        print("Tubería en lugar de la lista de sumas. Solo O_PATH. Sin apertura de contenido.",flush=True)
        falsa=ensayo/"ajena"
        fresca=d/"nucleo/sobrepuesta"
        falsa.mkdir()
        fresca.mkdir()
        interno=falsa/"dato"
        interno.write_bytes(b"solo control del ensayo")
        lib=ctypes.CDLL(None,use_errno=True)
        assert lib.mount(os.fsencode(falsa),os.fsencode(fresca),None,4096,None)==0
        try:
            with no_acceso([falsa,interno]):
                acceso=[x for x in traza() if b'"sobrepuesta"' in x]
            assert len(acceso)==1 and b"openat2(" in acceso[0] and b"O_PATH" in acceso[0]
            assert b"RESOLVE_NO_XDEV" in acceso[0] and b"EXDEV" in acceso[0]
            print("Submontaje sintético. Rechazo EXDEV antes de consultar su contenido o sus atributos.",flush=True)
        finally:
            assert lib.umount(os.fsencode(fresca))==0
        print("Tres cierres con código 105 antes del intérprete.",flush=True)

if __name__=="__main__":
    if not __debug__:
        raise SystemExit(1)
    verificar(sys.argv[1])
