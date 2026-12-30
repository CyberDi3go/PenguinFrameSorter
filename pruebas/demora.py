"""D · La validación inicial de una inferencia se queda sin respuesta."""
from ensayo import Laboratorio,mapa,foto
from pathlib import Path
import os,sys,time

def observar(lanzador):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Ejecuta esta prueba en el banco aislado")
    with Laboratorio(lanzador) as l:
        (l.fotos/"sintetica.jpg").write_bytes(foto("JPEG"))
        antes=mapa(l.fotos)
        inicio=time.monotonic()
        r=l.hacer("demora",limite=260)
        assert r.count(b"CONTROL_INICIADO")==1 and b"EXPIRACION_FALLIDA" not in r
        assert b"EXPIRACION_SEGURA" in r and time.monotonic()-inicio>=60
        assert antes==mapa(l.fotos) and not list(l.salida.iterdir())
        print("Tiempo límite real del control de CPU. Hijo sin respuesta detenido y función visual inactiva.")
        print("Una imagen intacta y protegida, una pendiente, cero copias. Cierre limpio.")

if __name__=="__main__":
    observar(sys.argv[1])
