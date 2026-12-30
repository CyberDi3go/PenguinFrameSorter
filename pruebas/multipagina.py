#!/usr/bin/python3
"""Complete MPO, readable primary picture with absent second frame, late exit.

Solo casos sintéticos y desechables. Se exige conservar el contenedor exacto
también cuando solo pueda examinarse su imagen principal.
"""
from pathlib import Path
import hashlib,io,os,sys
from PIL import Image
from caso_b import foto
from ensayo import Laboratorio,mapa,no_acceso


def pruebas():
    a=Image.new("RGB",(196,132),(213,28,44))
    b=Image.new("RGB",(196,132),(25,40,238))
    f=io.BytesIO()
    a.save(f,format="MPO",save_all=True,append_images=[b],quality=96)
    completo=f.getvalue()
    fin=completo.index(b"\xff\xd9")+2
    assert b"MPF\0" in completo[:fin] and completo[fin:].startswith(b"\xff\xd8\xff")
    for bloque in (completo,completo[:fin]):
        with Image.open(io.BytesIO(bloque),formats=("JPEG","MPO")) as m:
            assert m.format=="MPO" and m.n_frames==2
            m.load()
            assert m.getpixel((1,1))[0]>180
    return {"doble.mpo":completo,"principal.jpg":completo[:fin]}


def ensayo(lanzador):
    with Laboratorio(lanzador) as l:
        (l.fotos/"control.jpg").write_bytes(foto("JPEG"))
        antes=mapa(l.fotos)
        with no_acceso([l.salida]):
            datos=l.hacer("cierre_medio",limite=360).decode()
        assert "FALLO_DESPUES_DE_FIN" in datos.splitlines()
        assert "CIERRE_DECODIFICADOR_OK" in datos.splitlines() and mapa(l.fotos)==antes
        print("Fallo posterior a la última imagen y al mensaje final rechazado. Sin exportación.",flush=True)
    with Laboratorio(lanzador) as l:
        resultados=pruebas()
        for nombre,b in resultados.items():
            (l.fotos/nombre).write_bytes(b)
        zona=l.fotos/"Fuera"
        zona.mkdir()
        (zona/"otro.mpo").write_bytes(resultados["doble.mpo"])
        antes=mapa(l.fotos)
        with no_acceso([zona,zona/"otro.mpo"]):
            datos=l.hacer("multipagina",limite=800).decode()
        assert "MULTIPAGINA_OK" in datos.splitlines() and mapa(l.fotos)==antes
        copias=[p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
        assert len(copias)==2 and {p.name for p in copias}==resultados.keys()
        for p in copias:
            assert "Privadas" in p.parts
            copia=p.read_bytes()
            assert copia==resultados[p.name]
            assert hashlib.sha256(copia).digest()==hashlib.sha256(resultados[p.name]).digest()
        print("Dos imágenes en el MPO completo. Solo la primera al faltar la segunda.")
        print("Reapertura con dos resultados reutilizados. Acceso privado y lectura parcial señalada.")
        print("Búsqueda en RAM, tres muestras válidas, sin inventar el fotograma ausente.")
        print("MULTIPAGINA_OK · 2/2 copias privadas, bytes, SHA-256 y nombres. Exclusión sin actividad.")


if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Trabaja en un laboratorio aislado")
    ensayo(Path(sys.argv[1]).resolve())
