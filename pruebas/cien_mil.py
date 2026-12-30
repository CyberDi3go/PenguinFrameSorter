"""H · Imágenes sintéticas repetidas en archivos independientes, sin enlaces físicos."""
from pathlib import Path
import os,hashlib,time,sys,io,stat,subprocess
from PIL import Image,ImageDraw
from ensayo import Laboratorio,no_acceso
from escala import recursos

def escena(i,ext="png"):
    a=Image.new("RGB",(176,128),((i*5)%191,(i*7)%213,46+i%193))
    d=ImageDraw.Draw(a)
    d.ellipse((i%120,i%38,35+i%120,35+i%38),fill=(255,217,96))
    d.polygon([(0,110),(72,45+i%64),(102,100),(150,82),(176,95),(176,128),(0,128)],
              fill=(30,i%256,100+i//256))
    d.line([(0,118),(176,118)],fill=(238,246,236),width=2)
    if ext=="mov":
        # Eight frames. In each video the subject follows a distinct path.
        cuadros=[]
        for j in range(8):
            imagen=a.copy()
            x,y=16+j*18,16+((i+7*j)%78)
            ImageDraw.Draw(imagen).ellipse((x,y,x+13,y+13),fill="#ffe6cb")
            cuadros.append(imagen.tobytes())
        return subprocess.check_output(["/usr/bin/ffmpeg","-v","error","-nostdin",
            "-f","rawvideo","-pix_fmt","rgb24","-s","176x128","-r","4","-i","pipe:0",
            "-c:v","libx264","-pix_fmt","yuv420p","-threads","1","-g","4",
            "-f","mov","-movflags","frag_keyframe+empty_moov","pipe:1"],
            input=b"".join(cuadros),timeout=30)
    b=io.BytesIO()
    if ext=="png":
        a.save(b,format="PNG")
    else:
        a.save(b,format={"jpg":"JPEG","webp":"WEBP"}[ext],quality=90)
    return b.getvalue()

def huella_externa(raiz):
    # El oráculo abre solo el árbol que acaba de construir y usa O_NOATIME.
    h=hashlib.sha256()
    archivos=0
    volumen=0
    def visita(p):
        nonlocal archivos,volumen
        t=p.lstat()
        datos=(str(p.relative_to(raiz)),t.st_uid,t.st_gid,t.st_dev,t.st_ino,t.st_mode,t.st_nlink,
               t.st_size,t.st_atime_ns,t.st_mtime_ns,t.st_ctime_ns)
        h.update(repr(datos).encode("ascii"))
        f=os.open(p,os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY)
        try:
            if stat.S_ISDIR(t.st_mode):
                for k in sorted(os.listdir(f)):
                    visita(p/k)
            else:
                assert stat.S_ISREG(t.st_mode) and t.st_nlink==1
                with os.fdopen(f,"rb",closefd=False) as g:
                    h.update(hashlib.file_digest(g,"sha256").digest())
                archivos+=1
                volumen+=t.st_size
        finally:
            os.close(f)
    visita(raiz)
    return h.digest(),archivos,volumen

def ejecutar(lanzador,corto,mixto=False):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el banco aislado")
    n=(10 if corto else 1000)*(2 if mixto else 1)
    with Laboratorio(lanzador) as l:
        v=os.statvfs(l.base)
        assert v.f_bavail*v.f_frsize>(4 if mixto and not corto else 2)<<30 and v.f_favail>n*100+5000
        ini=time.monotonic()
        formatos=(["jpg"]*10+["png"]*5+["webp"]*4+["mov"]) if mixto else ["png"]
        extensiones=[formatos[i%len(formatos)] for i in range(n)]
        originales=[escena(i,e) for i,e in enumerate(extensiones)]
        assert len(set(originales))==n
        if mixto:
            print("Material sintético",n,"contenidos, 100 archivos independientes por contenido.",flush=True)
            print("Medios distintos por tipo",[(e,extensiones.count(e)) for e in sorted(set(formatos))],flush=True)
        else:
            print("Material sintético",n,"PNG distintos, 100 ficheros independientes por imagen.",flush=True)
        rama=l.fotos/"Excluir"
        rama.mkdir()
        (rama/"fuera.png").write_bytes(originales[0])
        for j in range(100):
            d=l.fotos/("zona-%03d"%j)
            d.mkdir()
            for i,b in enumerate(originales):
                nombre=hashlib.sha256(f"{i}/{j}".encode("ascii")).hexdigest()[:16]
                p=d/(nombre+"."+extensiones[i])
                with p.open("xb") as f:
                    f.write(b)
                marca=1450000000000000000+100*j+i*1000001000
                os.utime(p,ns=(marca,marca))
        antes=huella_externa(l.fotos)
        assert antes[1]==n*100+1 and antes[2]==sum(map(len,originales))*100+len(originales[0])
        print("Archivos incluidos",n*100,"más uno excluido. Preparación y referencia s",round(time.monotonic()-ini,3),flush=True)
        for paso in ("primera","segunda"):
            inicio=time.monotonic()
            with no_acceso([rama,rama/"fuera.png"]):
                prefijo=(("mixtocorto_" if corto else "mixtogrande_") if mixto else
                         ("mildatos_" if corto else "cienmil_"))
                proceso=l.lanzar(prefijo+paso)
                memoria=0
                log=0
                try:
                    while proceso.poll() is None:
                        memoria=max(memoria,recursos(proceso.pid))
                        dur=time.monotonic()-inicio
                        if dur>(15000 if mixto and not corto else 7200):
                            raise TimeoutError("Tiempo del banco de archivos independientes")
                        if dur>log+120:
                            log+=120
                            print(paso,"en curso",log,"s",flush=True)
                        time.sleep(.25)
                    salida=l.terminar(proceso,limite=30)
                finally:
                    if proceso.poll() is None:
                        proceso.kill()
                        proceso.wait(timeout=10)
            assert b"ESCALA_FICHEROS_OK" in salida and memoria>0
            for s in salida.splitlines():
                if s.startswith(b"['"):
                    print(s.decode(),flush=True)
            print(paso,"s",round(time.monotonic()-inicio,3),"Suma máxima RSS KiB",memoria,flush=True)
            assert huella_externa(l.fotos)==antes and not list(l.salida.iterdir())
            print("Árbol íntegro, exclusión sin sucesos y destino vacío.",flush=True)
        print("ESCALA_FICHEROS_OK",flush=True)

if __name__=="__main__":
    ejecutar(sys.argv[1],"--corto" in sys.argv,"--mixto" in sys.argv)
