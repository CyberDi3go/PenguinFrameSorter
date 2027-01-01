"""Prueba las dos redes faciales con dibujos generados, sin retratos reales."""
from ensayo import *
from arte import escena

def ejecutar(lanzador):
    with Laboratorio(lanzador) as l:
        for i in range(106,118):
            escena("grupo",i).save(l.fotos/f"{i}.png")
        antes=mapa(l.fotos)
        for linea in l.hacer("rostros_despues",limite=380).splitlines():
            if linea.startswith(b"['"):
                print(linea.decode("utf-8"),flush=True)
        assert antes==mapa(l.fotos)
    with Laboratorio(lanzador) as l:
        for i in range(106,118):
            escena("grupo",i).save(l.fotos/f"{i}.png")
        escena("privada",112).save(l.fotos/"control.png")
        antes=mapa(l.fotos)
        for k in ("rostros_inicio","rostros_apagados","rostros_reanudar"):
            s=l.hacer(k,limite=380)
            for linea in s.splitlines():
                if linea.startswith(b"['"):
                    print(linea.decode("ascii"),flush=True)
            assert antes==mapa(l.fotos)
        assert not list(l.trabajo.rglob("*.png"))
        print("Redes YuNet y SFace ejecutadas sobre dibujos. Sin recortes persistentes. Identidad de una persona real · No ejecutada.")
if __name__=="__main__":
    ejecutar(sys.argv[1])
