"""Ordenar la propia carpeta elegida. Mueve de verdad y no pierde, cambia ni pisa nada.

Synthetic images only. Every file is identified by its bytes, inode and dates
before and after, from outside the program.
"""
import hashlib,os,sys
from arte import escena,guacamayo
from ensayo import Laboratorio

def fichas(base):
    r={}
    for p in sorted(base.rglob("*")):
        if p.is_file():
            t=p.stat()
            r[str(p.relative_to(base))]=(hashlib.sha256(p.read_bytes()).hexdigest(),t.st_ino,t.st_size,t.st_mtime_ns,t.st_mode)
    return r

def run(lanzador):
    with Laboratorio(lanzador) as l:
        f=l.fotos
        carpetas=["Sueltas","Móvil/2019","Móvil/Cámara","Familia/Privado"]
        for c in carpetas:
            (f/c).mkdir(parents=True)
        for i in range(2):
            guacamayo(i).save(f/carpetas[i]/"IMG_1.png")
        escena("monitor",110).save(f/"monitor.png")
        escena("paisaje",97).resize((240,180)).save(f/"Móvil/2019/vista.png")
        (f/"Sueltas/IMG_1.png.xmp").write_text('<x:xmpmeta xmlns:x="adobe:ns:meta/"></x:xmpmeta>')
        # Muchas iguales y con el mismo nombre, en carpetas distintas.
        datos=(f/"Móvil/2019/vista.png").read_bytes()
        for i in range(1500):
            d=f/f"Copias/{i:03}"
            d.mkdir(parents=True)
            (d/"vista.png").write_bytes(datos)
        (f/"notas.txt").write_text("No es una foto")
        (f/"Familia/Privado/foto.png").write_bytes(datos+b"0")
        antes=fichas(f)
        valores=lambda m:sorted(m.values())
        assert b"ORDEN_PREVISTO" in l.hacer("orden_previo",limite=600)
        assert fichas(f)==antes
        # Un archivo que nadie ha analizado ocupa ya uno de los sitios.
        assert b"ORDEN_CORTADO" in l.hacer("orden_cortar",limite=300)
        medio=fichas(f)
        movidos=len(medio.keys()-antes.keys())
        assert valores(medio)==valores(antes) and 0<movidos<1500,movidos
        assert b"ORDEN_HECHO" in l.hacer("orden_aplicar",limite=300)
        despues=fichas(f)
        assert valores(despues)==valores(antes)
        for fijo in ("notas.txt","Familia/Privado/foto.png"):
            assert despues[fijo]==antes[fijo]
        nombres=sorted(despues)
        print([n for n in nombres if "vista" not in n],sum(n.startswith("Repetidas apartadas/vista") for n in nombres))
        assert sum(n.startswith("Repetidas apartadas/vista") for n in nombres)==1500
        # La foto y su archivo auxiliar siguen juntos y con el mismo nombre.
        aux=next(n for n in nombres if n.endswith(".xmp"))
        assert aux[:-4] in despues and despues[aux[:-4]]==antes["Sueltas/IMG_1.png"]
        # Las carpetas vacías no se borran.
        assert all((f/c).is_dir() for c in carpetas) and (f/"Copias/003").is_dir()
        assert b"ORDEN_PERSONAL" in l.hacer("orden_persona",limite=300)
        assert fichas(f)["Londres 2019 viaje/monitor.png"]==antes["monitor.png"]
        assert b"ORDEN_DESHECHO" in l.hacer("orden_volver",limite=300)
        assert fichas(f)==antes
        print("ORDENAR_OK")

if __name__=="__main__":
    run(sys.argv[1])
