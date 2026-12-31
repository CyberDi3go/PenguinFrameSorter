"""Control de los tres perfiles y copia de rutas conflictivas en material sintético."""
from ensayo import *
from arte import escena
from pistas import video
from PIL.PngImagePlugin import PngInfo
import json

def identidad(p):
    t=p.lstat()
    with os.fdopen(os.open(p,os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY),"rb") as f:
        return os.fsencode(p.name),hashlib.file_digest(f,"sha256").digest(),t.st_mtime_ns

def ejecutar(lanzador):
    with Laboratorio(lanzador) as l:
        # Dos PNG de idénticos píxeles y nombres, con distintos metadatos.
        a=escena("paisaje",100)
        archivo='−<grupo> "á"\n.png'
        segunda=Path("B",*["repetición-"+"s"*162]*7,os.fsdecode(b"caja-\xfc-\x01")+"\u202e")
        for i,k in enumerate(("A",segunda)):
            (l.fotos/k).mkdir(parents=True)
            meta=PngInfo()
            meta.add_text("Version",str(i))
            a.save(l.fotos/k/archivo,pnginfo=meta)
        os.setxattr(l.fotos/"A"/archivo,"user.xdg.trusted",b"true")
        (l.fotos/"A"/archivo).chmod(0o755)
        os.link(l.fotos/"A"/archivo,l.fotos/os.fsdecode(b"dato-\xff.\xfe"))
        (l.fotos/"diferente.mov").write_bytes(video(rate=10,seg=4))
        originales=[p for p in l.fotos.rglob("*") if p.is_file()]
        assert len(originales)==4
        omitido=l.fotos/segunda/"sin-abrir.txt"
        omitido.write_text("omitir")
        ref=mapa(l.fotos)
        with no_acceso([omitido]):
            r=l.hacer("perfiles",limite=1400)
        for k in r.splitlines():
            if k.startswith(b"['"):
                print(k.decode(),flush=True)
        assert ref==mapa(l.fotos)
        completas=0
        salidas=list(l.salida.iterdir())
        assert len(salidas)==4
        for d in salidas:
            medios=[p for p in d.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
            assert len(medios) in (3,4)
            assert all(p.stat().st_nlink==1 and p.stat().st_mode&0o7177==0 for p in medios)
            assert all("user.xdg.trusted" not in os.listxattr(p) for p in medios)
            completos=len(medios)==4
            completas+=completos
            cubiertos=[p for p in originales if completos or p.suffix!=".mov"]
            assert sorted(map(identidad,cubiertos))==sorted(map(identidad,medios))
            assert sum(p.name==archivo for p in medios)==2
            assert sum("Repetidas apartadas" in p.parts for p in medios)==1
            assert sum("Privadas" in p.parts for p in medios)==int(completos)
            informes=list(d.glob("*.jsonl"))
            assert len(informes)==1
            v=informes[0].read_bytes()
            assert b"Extra de laboratorio" not in v and b"grupo>" not in v and b"diferente.mov" not in v
            filas=[json.loads(linea) for linea in v.splitlines()]
            assert len(filas)==len(medios) and sum(15 in x["categorias"] for x in filas)==3
        assert completas==3
        print("Tres exportaciones completas, una sin vídeo privado. 15/15 rutas verificadas por fuera del programa.")
        print("Conservados nombres en bytes, incluidos salto de línea, comillas y UTF-8 no válido. Sin modos ejecutables ni marca de confianza heredada.")
if __name__=="__main__":
    ejecutar(sys.argv[1])
