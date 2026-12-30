"""Matriz sintética. Contenedores y fallos de lectura bajo el lanzador de laboratorio."""
import sys,os,io,hashlib,subprocess,collections,stat,time,re,json
from pathlib import Path
from ensayo import Laboratorio,mapa,no_acceso
from pistas import *

def crear():
    he=heic()
    mov=video("mov","libx264")
    otro=video("mov","libx265","smptebars")
    foto_mov=jpeg(mov=True,anexo=b"MotionPhoto_Data"+video("mp4"))
    f={
        "live A/toma.HEIC":he,"live A/toma.MOV":mov,"live A/toma.AAE":b"<plist>1</plist>",
        "live B/azar.HEIF":he,"live B/azar.MOV":otro,"live B/azar.HEIF.json":b'{"photoTakenTime":{"timestamp":"1272161531"}}',
        "Movimiento/movimiento.JPG":foto_mov,"Movimiento/movimiento.JPG.xmp":xmp(),
        "RAW/conjunto.DNG":dng(),"RAW/conjunto.jpeg":jpeg(),"RAW/conjunto.XMP":xmp(),
        "Cosecha/igual.png":imagen("PNG"),"Otra/igual.png":foto("PNG"),
        "Cosecha/recorte.JFIF":foto("JPEG",True),
        "sin_extension":foto("JPEG"),"al_azar.0c7a6":imagen("TIFF"),"extensión.FaLsA":imagen("BMP"),
        "vuelta.HEIC":imagen("WEBP"),"imagen.apng":imagen("PNG",True),"animada.gif":imagen("GIF",True),
        "animada.webp":imagen("WEBP",True),"dibujo.tif":imagen("TIFF"),
        "foto.avif":ffmpeg(["-f","lavfi","-i","testsrc2=size=480x320:rate=1","-frames:v","1","-c:v","libaom-av1","-cpu-used","8","-still-picture","1"],"avif"),
        "juego.jxl":ffmpeg(["-f","lavfi","-i","testsrc2=size=480x320:rate=1","-frames:v","1","-c:v","libjxl"],"jxl"),
        "vertical.mp4":video("mp4",tam="300x520"),"vídeo_rebautizado.jpg":video("mp4","mpeg4"),
        "series.m4v":video("m4v"),"series.mkv":video("mkv","ffv1"),
        "series.avi":video("avi","mjpeg"),"series.webm":video("webm","libvpx-vp9"),
        "series.3gp":video("3gp","mpeg4",tam="352x288"),
        "series.mpeg":video("mpeg","mpeg2video",rate=25),
        "series.mpg":video("mpg","mpeg1video",rate=25),
        "series.mts":video("mts",mas=("-f","mpegts")),
        "series.m2ts":video("m2ts","libx264",mas=("-f","mpegts","-mpegts_m2ts_mode","1")),
        "variable.mp4":video("mp4",rate=18,mas=("-vf","select=not(mod(n\\,2))+not(mod(n\\,5))","-fps_mode","vfr")),
        "alto_rango.mp4":video("mp4","libx265",tam="384x216",rate=6,seg=1,
                 mas=("-pix_fmt","yuv420p10le","-color_primaries","bt2020","-colorspace","bt2020nc","-color_trc","smpte2084","-tag:v","hvc1",
                      "-x265-params","pools=none:frame-threads=1:log-level=error:colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc")),
        "alta_resolucion.mp4":video("mp4","libx264","smptebars",tam="3840x2160",rate=4,seg=1,mas=("-preset","ultrafast")),
        "av1.mkv":video("mkv","libaom-av1",tam="240x128",rate=4,seg=1,mas=("-cpu-used","8")),
        "incompleta.jpg":foto("JPEG")[:90],"ausente.mov":mov[:57],"no_compatible.ARW":b"no-raw",
        "sin permiso.JPG":foto("JPEG"),"sin bytes.png":b"","ignorar.odt":b"trabajo","sin formato.zzz":b"otro",
        "mensaje.aae":b"<plist>auxiliar dudoso</plist>"}
    # Nombre aleatorio y otro con signos de shell, ambos se tratan como texto literal.
    f[secrets.token_hex(14)]=imagen("PNG")
    f["$(no ejecutar) 🍀.jpg"]=foto("JPEG",True)
    recorte=Image.open(io.BytesIO(f["sin_extension"])).crop((174,62,326,221))
    s=io.BytesIO()
    recorte.save(s,"JPEG")
    f["recorte de verdad.jpg"]=s.getvalue()
    return f

def run(lanzador):
    with Laboratorio(lanzador) as l:
        f=crear()
        for i,(k,b) in enumerate(f.items()):
            p=l.fotos/k
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(b)
            os.utime(p,ns=(1070000000000000600+i,1340000000123456789+i))
        (l.fotos/"sin permiso.JPG").chmod(0)
        (l.fotos/"enlace.jpg").symlink_to("ignorar.odt")
        (l.fotos/"enlace externo").symlink_to(l.trabajo,target_is_directory=True)
        os.mkfifo(l.fotos/"especial.png")
        hdr=subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=color_transfer,color_primaries",
                    "-of","json","pipe:0"],input=f["alto_rango.mp4"])
        assert b"smpte2084" in hdr and b"bt2020" in hdr
        print("E · entradas generadas",len(f)+3,"· PQ y BT.2020 confirmados externamente",flush=True)
        inicial=mapa(l.fotos)
        with no_acceso([l.fotos/"ignorar.odt"]):
            control=l.hacer("formatos",limite=950)
        print(control.decode())
        assert mapa(l.fotos)==inicial
        assert ("'inventariadas', "+str(len(f)+3)+",") in control.decode()
        salidas=[p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
        esperados=[(Path(k).name,hashlib.sha256(b).digest()) for k,b in f.items()
                   if k not in ("ignorar.odt","sin permiso.JPG","sin bytes.png","sin formato.zzz")]
        salieron=[(p.name,hashlib.sha256(p.read_bytes()).digest()) for p in salidas]
        assert collections.Counter(esperados)==collections.Counter(salieron)
        assert len({p.parent for p in salidas if p.name.startswith("conjunto.")})==1
        assert len({p.parent for p in salidas if p.name.startswith("movimiento.")})==1
        assert not any(p.name.endswith(".parcial") for p in l.salida.rglob("*"))
        manifiesto=next(l.salida.rglob("*.jsonl"))
        lineas=[json.loads(linea) for linea in manifiesto.read_bytes().splitlines()]
        assert len(lineas)==len(salidas)
        assert all(r["estado"]=="VERIFICADA" and r["verificacion"]=="IDENTICA" for r in lineas)
        assert sum(r["rol"]==2 for r in lineas)==5
        print("Comparación independiente. Copias de medios y auxiliares con nombres y SHA-256 correctos",len(salidas))
        print("Incidencias conservadas. Originales sin cambios. No se abrió el documento de prueba.",flush=True)
if __name__=="__main__":
    run(sys.argv[1])
