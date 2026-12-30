"""200 000 entradas de sistema de archivos. Solo ocho contenidos únicos."""
from pathlib import Path
import tempfile,sys,os,time,subprocess
from PIL import Image,ImageDraw
from caso_b import foto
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
    with tempfile.TemporaryDirectory(prefix="pfsorter-qa-gui_escala",dir="/dev/shm") as d:
        base=Path(d)
        for k in ["origen","origen/Familia","origen/Privado","catalogo","copias"]:
            (base/k).mkdir()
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
        for caso in ("inventario","reanudacion"):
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
if __name__=="__main__":
    run()
