"""Verificador externo al ejecutable y lector independientes."""
from pathlib import Path
from PIL import Image,ImageDraw
import os,sys,stat,secrets,hashlib,subprocess,tempfile,shutil,collections,time
def foto(formato,mod=False):
    from io import BytesIO
    im=Image.new("RGB",(640,400),"#54769a" if formato=="JPEG" else "#eedd22")
    d=ImageDraw.Draw(im)
    d.ellipse((180,50,350,230),fill="#ffe872")
    d.polygon([(0,392),(132,201),(319,287),(490,220),(640,370),(630,399),(0,399)],fill="#54946a")
    if mod:
        d.rectangle((19,153,95,241),fill="#bf5442")
    out=BytesIO()
    im.save(out,formato,quality=95)
    return out.getvalue()

def video_prueba():
    return subprocess.check_output(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=480x320:rate=15","-t","2","-c:v","libx264","-threads","1","-metadata","creation_time=2016-05-04T07:08:09Z","-f","mov","-movflags","frag_keyframe+empty_moov","pipe:1"])

def preparar(base):
    for k in ["origen","origen/Familia/Fondo/A","origen/Privado","origen/Familia antigua","catalogo","copias"]:
        (base/k).mkdir(parents=True,exist_ok=True)
    mov=video_prueba()
    a=foto("JPEG")
    for j,(k,d) in enumerate([("a.jpeg",a),("z.JpG",a),("Familia antigua/ü 3",a),
      ("edicion.png",foto("JPEG",True)),("a.mov",mov),("Familia antigua/b.mov",mov),
      ("sol.png",foto("PNG")),("Familia/Fondo/A/oculta.JPG",a)]):
        p=base/"origen"/k
        p.write_bytes(d)
        os.utime(p,ns=(1000000000000000003,1410000000123456789+j))
    (base/"origen/notas.txt").write_bytes(b"synthetic")
def datos(p):
    t=p.stat()
    if stat.S_ISDIR(t.st_mode):
        return (t.st_mode,t.st_atime_ns,t.st_ctime_ns,t.st_mtime_ns,t.st_ino)
    fd=os.open(p,os.O_RDONLY|os.O_NOATIME)
    with os.fdopen(fd,"rb") as f:
        h=hashlib.file_digest(f,"sha256").hexdigest()
    return (t.st_mode,t.st_atime_ns,t.st_ctime_ns,t.st_mtime_ns,t.st_ino,t.st_size,h)
def mapa(base):
    r={}
    def visitar(d):
        r[str(d.relative_to(base))]=datos(d)
        fd=os.open(d,os.O_DIRECTORY|os.O_NOATIME|os.O_RDONLY)
        for k in os.listdir(fd):
            p=d/k
            if p.is_dir():
                visitar(p)
            else:
                r[str(p.relative_to(base))]=datos(p)
        os.close(fd)
    visitar(base)
    return r
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pfsorter-qa-",dir="/dev/shm") as d:
        base=Path(d)
        preparar(base)
        antes=mapa(base/"origen")
        from ensayo import no_acceso
        with no_acceso([base/"origen"/k for k in ("Familia","Familia/Fondo","Familia/Fondo/A","Familia/Fondo/A/oculta.JPG","Privado")]):
            c=subprocess.run([sys.argv[1]],env={"PFSORTER_QA":base.name.split("pfsorter-qa-")[1]},capture_output=True,timeout=160)
        print("INOTIFY_OK · cero eventos de apertura, lectura o cambio en exclusiones",flush=True)
        print(c.stderr.decode(),flush=True)
        assert c.returncode==0,c.returncode
        despues=mapa(base/"origen")
        assert antes==despues
        assert b"INTEGRACION_OK" in c.stderr
        destino=list((base/"copias").rglob("*"))
        salidas=[p for p in destino if p.is_file() and p.suffix!=".jsonl"]
        assert len(salidas)==7 and sum("Repetidas" in p.parts for p in salidas)==3
        # Check each path, including duplicates. Bytes and dates must belong
        # to that path even when another representative has identical bytes.
        originales={Path(k).name:v for k,v in antes.items() if len(v)>5
                    and not k.startswith("Familia/") and not k.endswith(".txt")}
        assert len(originales)==7 and set(originales)=={p.name for p in salidas}
        inodos={v[4] for v in originales.values()}
        diferencias=collections.Counter()
        for p in salidas:
            assert not p.is_symlink() and p.stat().st_nlink==1
            a,b=originales[p.name],datos(p)
            assert stat.S_ISREG(b[0]) and not b[0]&0o7177
            assert b[4] not in inodos
            inodos.add(b[4])
            assert (a[1],a[3],a[5],a[6])==(b[1],b[3],b[5],b[6])
            diferencias["CTIME"]+=int(a[2]!=b[2])
            diferencias["MODO"]+=int(a[0]!=b[0])
        assert not any(p.name.endswith(".parcial") for p in destino)
        print("7/7 nombres, tamaños, SHA-256, atime y mtime ns exactos. Copias privadas e independientes.")
        print("Diferencias externas",dict(diferencias))
        print("INDEPENDIENTE_OK")
