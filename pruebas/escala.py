"""200 000 entradas de sistema de archivos. Solo ocho contenidos únicos."""
from pathlib import Path
import tempfile,sys,os,time,subprocess
from PIL import Image
from ensayo import foto,mapa,no_acceso
def recursos(pid):
    total=0
    # Solo se leen contadores de nuestro grupo de procesos desechable.
    for entrada in os.listdir("/proc"):
        if not entrada.isdecimal():
            continue
        try:
            if os.getpgid(int(entrada))!=pid:
                continue
            d=Path("/proc")/entrada
            for s in (d/"status").read_text().splitlines():
                if s.startswith("VmRSS:"):
                    total+=int(s.split()[1])
        except OSError:
            pass
    return total
def run():
    if not (__debug__ and os.getuid()==os.geteuid()!=0 and os.getpid()==1 and
            Path("/proc/self/uid_map").read_text().split()==[str(os.getuid()),str(os.getuid()),"1"] and
            len(Path("/proc/net/dev").read_text().splitlines())==3):
        raise SystemExit("Requiere el laboratorio aislado")
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="pfsorter-qa-gui_escala",dir="/dev/shm") as d:
        base=Path(d)
        for k in ["origen","origen/Lote","origen/Reserva","catalogo","copias"]:
            (base/k).mkdir()
        # Both canaries have images. An open followed by an immediate close
        # is still an access. Install the watches outside the application.
        vigilar=[]
        for nombre in ("Lote","Reserva"):
            rama=base/"origen"/nombre
            fondo=rama/"Fondo"
            fondo.mkdir()
            imagen=fondo/"testigo.png"
            imagen.write_bytes(foto("PNG"))
            vigilar.extend((rama,fondo,imagen))
        for i in range(8):
            im=Image.new("RGB",(96,96),(20*i,80,252))
            im.save(base/("dato-%d.png"%i))
        inicio=time.monotonic()
        for i in range(200):
            p=base/"origen"/("zona%03d"%i)
            p.mkdir()
            for j in range(1000):
                os.link(base/("dato-%d.png"%(j%8)),p/("foto-%04d.png"%j))
        print("preparacion",round(time.monotonic()-inicio,3),flush=True)
        antes=mapa(base/"origen")
        assert len(antes)==200207 and not list((base/"copias").iterdir())
        for caso in ("inventario","reanudacion"):
            with no_acceso(vigilar):
                inicio=time.monotonic()
                con=os.environ.copy()
                con["PFSORTER_QA"]=base.name.split("pfsorter-qa-")[1]
                p=subprocess.Popen([sys.argv[1]],env=con,stderr=subprocess.PIPE,stdout=subprocess.PIPE,start_new_session=True)
                os.set_blocking(p.stderr.fileno(),False)
                salida=b""
                memoria=0
                log=0
                while p.poll() is None:
                    if time.monotonic()-inicio>3900:
                        p.kill()
                        raise TimeoutError("Tiempo de escala agotado")
                    memoria=max(memoria,recursos(p.pid))
                    pieza=p.stderr.read()
                    if pieza:
                        salida+=pieza
                        print(pieza.decode(),end="",flush=True)
                    time.sleep(.25)
                    if time.monotonic()-inicio>log+60:
                        log+=60
                        print(caso,"en curso",log,"s",flush=True)
                pieza=p.stderr.read() or b""
                print(pieza.decode(),flush=True)
                salida+=pieza
                assert b"ESCALA_OK" in salida and p.returncode==0 and memoria>0
                print(caso,"s",round(time.monotonic()-inicio,3),"Suma máxima RSS KiB",memoria,flush=True)
            assert mapa(base/"origen")==antes and not list((base/"copias").iterdir())
            print("Árbol íntegro, dos exclusiones sin sucesos y destino vacío.",flush=True)
        print("ESCALA_INTEGRIDAD_OK",flush=True)
if __name__=="__main__":
    run()
