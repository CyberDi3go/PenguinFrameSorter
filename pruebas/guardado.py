"""Abrir una colección ya analizada sin volver a leer las fotos, y releer solo lo que cambia."""
from ensayo import Laboratorio,mapa
from pistas import video,jpeg
import sys

def run(lanzador):
    with Laboratorio(lanzador) as l:
        foto=jpeg()
        for k,b in {"uno.jpg":foto,"copia.jpg":foto,"clip.mp4":video("mp4",seg=1.5)}.items():
            (l.fotos/k).write_bytes(b)
        previo=mapa(l.fotos)
        assert b"GUARDADO_ANALIZADO" in l.hacer("guardado_primera",limite=440)
        # Ni un byte de las fotos se vuelve a leer, tampoco de las repetidas.
        assert b"GUARDADO_ABIERTO" in l.hacer("guardado_abrir",limite=440)
        assert previo==mapa(l.fotos)
        # Una foto nueva y una distinta con el mismo nombre. Solo se leen esas dos.
        (l.fotos/"nueva.jpg").write_bytes(foto+b"\0"*64)
        (l.fotos/"copia.jpg").unlink()
        (l.fotos/"copia.jpg").write_bytes(foto+b"\0"*32)
        previo=mapa(l.fotos)
        assert b"GUARDADO_NUEVAS" in l.hacer("guardado_nuevas",limite=440)
        # Si no queda ninguna como estaba, no se enseña lo de antes. Se analiza.
        for p in sorted(l.fotos.iterdir()):
            b=p.read_bytes()
            p.unlink()
            p.write_bytes(b+b"\0")
        previo=mapa(l.fotos)
        assert b"GUARDADO_DISTINTO" in l.hacer("guardado_distinto",limite=440)
        assert previo==mapa(l.fotos)
        print("Apertura directa sin releer, fotos nuevas y colección cambiada.")
        print("GUARDADO_OK")
if __name__=="__main__":
    run(sys.argv[1])
