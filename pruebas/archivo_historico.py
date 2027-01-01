"""E/G/I. Resoluciones y generaciones de cámara simuladas. Sin material personal.

Exercise small, rotated-format, tall and wide fixtures plus a real 108 MP
JPEG and an over-limit file. This is a decoder/export test, not a measure
of recognition accuracy or compatibility with a specific handset.
"""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import hashlib,io,json,os,stat,subprocess,sys,tempfile
from PIL import Image,ImageDraw
from ensayo import Laboratorio,mapa,no_acceso
from pistas import video

FOTOS=[
    (2009,128,96,"JPEG"),(2010,640,480,"JPEG"),(2011,240,400,"PNG"),
    (2012,2048,1536,"JPEG"),(2014,3264,2448,"JPEG"),(2016,256,5120,"PNG"),
    (2017,12000,768,"JPEG"),(2019,3024,4032,"JPEG"),(2020,1440,3200,"WEBP"),
    (2022,12000,9000,"JPEG"),(2024,6048,8064,"JPEG"),(2026,12100,10020,"JPEG"),
]
CLIPS=[
    (2009,"3gp","h263",176,144,12),(2010,"avi","mjpeg",320,240,15),
    (2011,"3gp","mpeg4",352,288,10),(2013,"mov","libx264",640,480,24),
    (2015,"mp4","libx264",1280,720,30),(2018,"mov","libx264",720,1280,24),
    (2021,"mp4","libx265",1080,1920,12),(2023,"webm","libvpx-vp9",240,320,15),
    (2025,"mov","libx265",2160,3840,4),(2026,"mp4","libx264",3840,2160,4),
]

def foto(anio,w,h,fmt):
    # A full-size greyscale pattern limits RAM for the large test images.
    blanco=w*h>40_000_000
    with Image.new("L" if blanco else "RGB",(w,h),95 if blanco else (68,112,185)) as im:
        d=ImageDraw.Draw(im)
        for k in range(10):
            x=w*k//10
            d.rectangle((x,0,x+w//25,h*(k+1)//11),fill=(21*k if blanco else (44,23*k,181)))
        args={}
        if fmt=="JPEG":
            ex=Image.Exif()
            ex[271]="Cámara de ensayo"
            ex[272]="PF-"+str(w)
            ex[306]=f"{anio}:02:14 09:17:42"
            args["exif"]=ex
        b=io.BytesIO()
        im.save(b,fmt,**args)
        return b.getvalue()

def crear():
    for i,(y,w,h,f) in enumerate(FOTOS):
        yield "foto-%02d."%i+dict(JPEG="JpG",PNG="pNg",WEBP="WeBp")[f],y,foto(y,w,h,f)
    for i,(y,env,codec,w,h,fps) in enumerate(CLIPS):
        ad=["-metadata",f"creation_time={y}-06-01T10:20:30Z"]
        if codec=="libx264":
            ad+=["-preset","ultrafast"]
        if codec=="libx265":
            ad+=["-tag:v","hvc1"]
        # One self-contained clip per directory so camera identifiers in our
        # artificial QuickTime headers never serve as cross-folder evidence.
        b=video(env,codec,tam=f"{w}x{h}",rate=fps,seg=1.5,mas=ad,tiempo=300)
        # Older 3GP and QuickTime containers may have their index at EOF.
        with tempfile.TemporaryFile(dir="/dev/shm") as f:
            f.write(b)
            f.seek(0)
            prueba=json.loads(subprocess.check_output(["/usr/bin/ffprobe","-v","error","-select_streams","v:0",
                "-show_entries","stream=width,height,codec_name","-of","json","-protocol_whitelist","file",
                "/proc/self/fd/0"],stdin=f,timeout=30))
        m=prueba["streams"][0]
        assert (m["width"],m["height"])==(w,h)
        assert m["codec_name"]=={"libx264":"h264","libx265":"hevc","libvpx-vp9":"vp9"}.get(codec,codec)
        yield "clip-%02d."%i+env,y,b

def run(lanzador):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Ejecuta esta prueba en el laboratorio aislado")
    with Laboratorio(lanzador) as l:
        piezas=list(crear())
        assert len(piezas)==22 and len(set(b for _,_,b in piezas))==22
        piezas.append(("adicional.3GP",2026,piezas[len(FOTOS)][2]))
        vetada=l.fotos/"Al margen"
        vetada.mkdir()
        (vetada/"prohibida.3gp").write_bytes(piezas[-1][2])
        for i,(k,y,b) in enumerate(piezas):
            p=l.fotos/("lote-%02d"%i)/k
            p.parent.mkdir()
            p.write_bytes(b)
            ns=int(datetime(y,8,7,tzinfo=timezone.utc).timestamp())*10**9+123456789+i
            os.utime(p,ns=(ns-86399*10**9,ns))
        print("12 imágenes, 10 vídeos, 1 repetida y 1 exclusión. Años simulados de 2009 a 2026.",flush=True)
        antes=mapa(l.fotos)
        with no_acceso([vetada,vetada/"prohibida.3gp"]):
            control=l.hacer("historico",limite=1550)
        print(control.decode(),flush=True)
        assert antes==mapa(l.fotos)
        assert b"HISTORICO_OK" in control
        def resumen(p):
            t=p.stat(follow_symlinks=False)
            assert stat.S_ISREG(t.st_mode) and t.st_nlink==1
            with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME),"rb") as f:
                huella=hashlib.file_digest(f,"sha256").digest()
            return p.name,t.st_size,t.st_mtime_ns,t.st_atime_ns,huella
        origen=[l.fotos/("lote-%02d"%i)/n for i,(n,_,_) in enumerate(piezas)]
        publicados=[p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
        assert Counter(map(resumen,publicados))==Counter(map(resumen,origen))
        assert not {p.stat().st_ino for p in publicados}&{p.stat().st_ino for p in origen}
        for p in publicados:
            partes=p.relative_to(l.salida).parts[1:-1]
            assert not any(s.isdecimal() or s=="Fecha desconocida" for s in partes)
            if p.name.startswith("clip-") or p.name=="adicional.3GP":
                # Lo sensible va con los demás. No hay carpeta aparte.
                if partes[0]!="Repetidas apartadas":
                    assert partes==("Organizadas","Videojuegos","Juegos")
            if p.name.startswith("foto-11."):
                assert partes==("Organizadas","No se pudo analizar")
        assert sum("Repetidas apartadas" in p.parts for p in publicados)==1
        manifiestos=list(l.salida.rglob("*.jsonl"))
        assert len(manifiestos)==1
        filas=[json.loads(s) for s in manifiestos[0].read_bytes().splitlines()]
        assert len(filas)==len(piezas) and all(f["verificacion"]=="IDENTICA" for f in filas)
        assert sum(f["rol"]==1 for f in filas)==1
        assert not any(n.encode() in manifiestos[0].read_bytes() for n,_,_ in piezas)
        print("23/23 copias independientes. Nombres, tamaños, atime, mtime y SHA-256 correctos.")
        print("Temas privados por elección, adicionales aparte. Cero eventos en la rama excluida.")
        print("ARCHIVO_HISTORICO_OK")

if __name__=="__main__":
    run(sys.argv[1])
