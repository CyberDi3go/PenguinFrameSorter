"""H, B e I. Un vídeo corto con caja MP4 libre de tamaño extendido, superior a 4 GiB."""
import os,hashlib,time,sys,stat,struct,subprocess
from pathlib import Path
from pistas import video
from ensayo import Laboratorio,metadatos,no_acceso

TAM=(1<<32)+1234567
LECTURA=os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME

def preparar(p):
    datos=video("mp4",seg=2,mas=("-movflags","faststart"))
    n=TAM-len(datos)
    assert n>1<<32 and datos[4:8]==b"ftyp"
    with p.open("xb") as f:
        f.write(datos)
        f.write(struct.pack(">I4sQ",1,b"free",n))
        f.truncate(TAM)
        for i in ((1<<31)-5,(1<<32)-4,TAM-32):
            f.seek(i)
            f.write(hashlib.sha256(str(i).encode("ascii")).digest())
    assert p.stat().st_size==TAM and p.stat().st_blocks*512<4<<20
    # El propio verificador crea el medio, sin URL o referencias externas.
    t=subprocess.check_output(["/usr/bin/ffprobe","-v","error","-protocol_whitelist","file",
       "-select_streams","v:0","-show_entries","stream=codec_name,duration","-of","csv=p=0",p],timeout=45)
    assert t.startswith(b"h264,2.")
    os.utime(p,ns=(1234567890123456789,1434567890987654321))
    with os.fdopen(os.open(p,LECTURA),"rb") as f:
        return metadatos(p),hashlib.file_digest(f,"sha256").digest()

def contrastar(a,b,antes):
    assert metadatos(a)==antes[0]
    x,y=a.stat(),b.stat()
    assert x.st_ino!=y.st_ino and y.st_nlink==1 and stat.S_ISREG(y.st_mode)
    assert x.st_size==y.st_size==TAM and x.st_atime_ns==y.st_atime_ns and x.st_mtime_ns==y.st_mtime_ns
    h1,h2=hashlib.sha256(),hashlib.sha256()
    n=0
    with os.fdopen(os.open(a,LECTURA),"rb") as f,os.fdopen(os.open(b,LECTURA),"rb") as g:
        while datos:=f.read(3<<20):
            copia=g.read(3<<20)
            assert datos==copia
            h1.update(datos)
            h2.update(copia)
            n+=len(datos)
        assert not g.read(1)
    assert n==TAM and h1.digest()==h2.digest()==antes[1] and metadatos(a)==antes[0]

def ensayo(lanzador):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Trabaja en un recinto de pruebas aislado.")
    mem={r.split()[0]:int(r.split()[1])*1024 for r in Path("/proc/meminfo").read_text().splitlines() if r.startswith("MemAvailable:")}
    if mem["MemAvailable:"]<8<<30 or len(Path("/proc/swaps").read_text().splitlines())>1:
        raise SystemExit("Se necesita un banco sin intercambio y al menos 8 GiB de RAM disponible.")
    maximo=Path("/sys/fs/cgroup/memory.max")
    if maximo.exists() and (valor:=maximo.read_text().strip())!="max":
        estado={r.split()[0]:int(r.split()[1]) for r in maximo.with_name("memory.stat").read_text().splitlines()}
        if int(valor)-sum(estado[n] for n in ("anon","shmem","kernel"))<8<<30:
            raise SystemExit("Cuota insuficiente para el ensayo de un vídeo grande.")
    with Laboratorio(lanzador) as l:
        v=os.statvfs(l.base)
        if v.f_bavail*v.f_frsize<6<<30:
            raise SystemExit("El tmpfs de pruebas necesita 6 GiB libres.")
        p=l.fotos/"grande.Mp4"
        antes=preparar(p)
        d=l.fotos/"Fuera"
        d.mkdir()
        (d/"bloqueada.jpg").write_bytes(b"solo control")
        print("MP4 sintético H.264 de dos segundos, con caja free dispersa.",TAM,"bytes.",flush=True)
        a=time.monotonic()
        with no_acceso([d,d/"bloqueada.jpg"]):
            s=l.hacer("grande",limite=2820)
        assert b"GRANDE_OK" in s
        print(s.decode().strip())
        print("Análisis y exportación s",round(time.monotonic()-a,3),flush=True)
        lista=[q for q in l.salida.rglob("*") if q.is_file() and q.suffix!=".jsonl"]
        assert len(lista)==1 and lista[0].name==p.name and "Privadas" in lista[0].parts
        contrastar(p,lista[0],antes)
        print("Nombre, tamaño, acceso y modificación en ns, SHA-256 y todos los bytes coinciden.")
        print("Marcadores en los límites de 2 y 4 GiB y al final del archivo conservados. Origen intacto.")
        print("La longitud de los fotogramas es breve. Vídeo de varias horas · No ejecutada.")

if __name__=="__main__":
    ensayo(sys.argv[1])
