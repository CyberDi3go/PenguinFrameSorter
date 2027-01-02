"""La segunda IA decide las menos claras dentro del programa, con las dos redes reales.

Synthetic drawings only. A doubt is settled only when both networks agree.
"""
import sys
from arte import escena,TEMAS
from ensayo import Laboratorio,mapa

def run(lanzador):
    with Laboratorio(lanzador) as l:
        for i,t in enumerate(TEMAS):
            escena(t,100+i).save(l.fotos/f"{i:02}-{t}.png")
        previo=mapa(l.fotos)
        s=l.hacer("repaso",limite=1700)
        for k in s.splitlines():
            if k.startswith(b"['"):
                print(k.decode("utf-8"),flush=True)
        assert b"REPASO_BIEN" in s and previo==mapa(l.fotos)
        print("REPASO_OK")

if __name__=="__main__":
    run(sys.argv[1])
