"""Control I de precisión inferior. Solo en el invitado sintético de pruebas."""
import os,sys,stat,hashlib,io
from pathlib import Path

if not (__debug__ and os.getuid()==1000 and os.getppid()==1 and os.uname().release=="7.3.11-arch1-2"
        and Path("/ensayo/pfsorter-solo-vm").is_file() and Path("/ensayo/con-exif.JPG").is_file()
        and Path("/proc/1/comm").read_text().strip()=="init"
        and len(Path("/proc/net/dev").read_text().splitlines())==3):
    raise SystemExit("Exclusivo de la máquina virtual de prueba")

app="/PenguinFrameSorter 1.0-dev"
sys.path[:0]=[app+"/nucleo/app",app+"/nucleo/lib/python3.13/site-packages"]
os.environ["PFSORTER_BASE"]=app
from base import B,huella,pedir,recibir,enviar,hijo,terminar,SOLO,NA
from rutas import lector,anclar,separar,montajes
import exportar
from PIL import Image

base=Path("/dev/shm/material")
destino=Path("/datos/copias")
assert not list(destino.iterdir()) and not list(Path("/dev/shm").iterdir())
base.mkdir(mode=0o700)
muestra=Path("/ensayo/con-exif.JPG").read_bytes()
for i,nombre in enumerate(("foto.JPG","repetida.JPEG")):
    p=base/nombre
    with p.open("xb") as f:
        f.write(muestra)
    os.utime(p,ns=(1000000000123456789+i,1410000000987654321-i*1000001000))

def datos(p):
    with os.fdopen(os.open(p,SOLO|NA),"rb") as f:
        t=os.fstat(f.fileno())
        assert stat.S_ISREG(t.st_mode) and t.st_nlink==1
        b=f.read()
    with Image.open(io.BytesIO(b)) as im:
        e=im.getexif()
        assert (e[36867],e[37521],e[36881])==("2011:10:08 17:21:55","8453","+02:00")
    return (t.st_atime_ns,t.st_mtime_ns,t.st_ctime_ns,t.st_mode,t.st_ino,t.st_dev,
            hashlib.sha256(b).hexdigest(),b)
antes={p.name:datos(p) for p in base.iterdir()}
assert len(antes)==2
print("I · Arch Linux · usuario",os.getuid(),"· fuente tmpfs con nanosegundos · destino ext4 de segundos")

def ensayo():
    assert not B.espacio()
    ids=separar([str(base),str(destino)],[app],montajes())
    assert len(ids)==2
    d=anclar(str(destino))
    writer,w=hijo(exportar.servidor,d,conservar=(d,))
    os.close(d)
    assert recibir(writer).get("disco")
    assert B.solo_lectura()==B.sin_conexiones()==0
    d=anclar(str(base))
    reader,r=hijo(lector,d,app+"/nucleo/ranura",{},conservar=(d,))
    os.close(d)
    assert recibir(reader).get("ro")
    pedir(reader,"inicio")
    items=pedir(reader,"lote")["datos"]
    assert len(items)==2
    pedir(writer,"iniciar",id="3"*24)
    for n,h,cod in items:
        assert n in antes and not cod
        fd=pedir(reader,"abrir",ruta=n,huella=h)["_fd"]
        assert os.fstatvfs(fd).f_flag & os.ST_RDONLY and huella(os.fstat(fd))==h
        rel=("Organizadas/Prueba/" if n=="foto.JPG" else "Repetidas/Grupo/")+n
        token=pedir(writer,"preparar",rel=rel)["token"]
        enviar(writer,dict(op="copiar",firma=h,sha=antes[n][-2],token=token),fd)
        while True:
            x=recibir(writer)
            if "avance" not in x:
                break
            enviar(writer,{"seguir":True})
        if "error" in x:
            raise RuntimeError(x["error"])
        assert x["integridad"]=="IDENTICA" and {"ATIME","MTIME"}<=set(x["diferencias"])
        for j,k in enumerate(("atime","mtime")):
            assert antes[n][j]==x["origen"][k]
            assert x["copia"][k]==antes[n][j]//10**9*10**9
        os.close(x["_fd"])
        os.close(fd)
    terminar(reader,r)
    terminar(writer,w)
    print("El lector operativo comprobó el montaje de solo lectura y el exportador informó ATIME y MTIME en ambas rutas.")

p=os.fork()
if not p:
    try:
        ensayo()
    except Exception as e:
        print("Error de verificación",type(e).__name__,str(e)[:64])
        import traceback
        traceback.print_exc()
        os._exit(1)
    os._exit(0)
assert os.waitpid(p,0)[1]==0
despues={p.name:datos(p) for p in base.iterdir()}
assert despues==antes
salidas={p.name:datos(p) for p in destino.rglob("*") if p.is_file()}
assert set(salidas)==set(antes) and len({z[1] for z in salidas.values()})==2
for n,x in salidas.items():
    a=antes[n]
    assert x[-2:]==a[-2:] and (x[4],x[5])!=(a[4],a[5])
    assert x[:2]==tuple(t//10**9*10**9 for t in a[:2]) and x[1]!=a[1]
print("PRECISION_VM_OK · 2/2 nombres, bytes, SHA-256, EXIF de captura con zona y fracción intactos.")
print("2/2 accesos y modificaciones reducidos a segundos. Fuentes intactas y tiempos propios de cada copia.")
