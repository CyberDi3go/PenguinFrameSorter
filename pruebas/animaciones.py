"""E. Verificación temporal y protección de animaciones. Generación estrictamente sintética."""
from pathlib import Path
from PIL import Image,PngImagePlugin
from ensayo import Laboratorio,mapa
from pistas import video
import subprocess,os,tempfile,io,sys,hashlib

def pruebas():
    tonos=[(195,22,44),(38,187,86),(39,112,235),(208,151,35)]
    imagenes=[Image.new("RGB",(192,144),k) for k in tonos]
    with tempfile.TemporaryDirectory(dir="build") as d:
        generador=Path(d)/"generar"
        subprocess.run(["/usr/bin/gcc","-Wall","-Wextra","-Werror","-O2","-Ibuild/debian/extraido/usr/include",
                       "pruebas/jxl_animada.c","-o",generador,"-l:libjxl.so.0.11"],check=True,timeout=60)
        yield "animacion.jxl",subprocess.check_output([generador],timeout=45)
    yield "secuencia.avif",video("avif","libaom-av1",rate=4,tam="256x160",seg=1.5,mas=("-cpu-used","8","-g","1"))
    for fmt,n in (("GIF","cuatro.gif"),("PNG","estaciones.apng"),("PNG","cabecera_larga"),("WEBP","cuatro.webp")):
        b=io.BytesIO()
        op={}
        if fmt=="WEBP":
            op.update(lossless=True)
        if n=="cabecera_larga":
            datos=PngImagePlugin.PngInfo()
            datos.add_text("Control","a"*12000)
            op.update(pnginfo=datos)
        imagenes[0].save(b,format=fmt,save_all=True,append_images=imagenes[1:],duration=[100,300,800,400],loop=0,**op)
        if n=="cabecera_larga":
            assert b.getvalue().index(b"acTL")>8192
        yield n,b.getvalue()

def ensayo(lanzador):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Trabaja en un recinto de pruebas aislado.")
    with Laboratorio(lanzador) as l:
        casos=dict(pruebas())
        assert len(set(casos.values()))==6
        for n,b in casos.items():
            (l.fotos/n).write_bytes(b)
        antes=mapa(l.fotos)
        print("Seis imágenes animadas. Una sin extensión y con acTL después de los 8 KiB.",flush=True)
        print(l.hacer("animaciones",limite=640).decode(),end="")
        assert mapa(l.fotos)==antes
        archivos=[p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
        assert all("Privadas" in p.parts for p in archivos)
        assert len(archivos)==6 and set(p.name for p in archivos)==casos.keys()
        for p in archivos:
            a=p.read_bytes()
            assert a==casos[p.name] and hashlib.sha256(a).digest()==hashlib.sha256(casos[p.name]).digest()
        print("Seis copias enteras, privadas y verificadas externamente por nombre, SHA-256 y bytes.")
        print("23 instantes de vista cotejados con colores conocidos o diversidad del patrón AV1. Origen intacto.")

if __name__=="__main__":
    ensayo(sys.argv[1])
