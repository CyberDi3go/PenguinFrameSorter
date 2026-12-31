"""Cierre forzado a mitad del análisis. Al reabrir se conserva lo ya guardado."""
import sys
from cien_mil import escena
from ensayo import Laboratorio,mapa

def ejecutar(lanzador):
    with Laboratorio(lanzador) as l:
        (l.fotos/"Excluir").mkdir()
        for i in range(120):
            (l.fotos/("foto-%03d.png"%i)).write_bytes(escena(i))
        antes=mapa(l.fotos)
        l.interrumpir("progreso_corte")
        assert antes==mapa(l.fotos)
        salida=l.hacer("progreso_sigue",limite=320)
        for linea in salida.splitlines():
            if linea.startswith(b"['progreso"):
                print(linea.decode("ascii"),flush=True)
        assert antes==mapa(l.fotos) and not list(l.salida.iterdir())
    print("PROGRESO_OK")

if __name__=="__main__":
    ejecutar(sys.argv[1])
