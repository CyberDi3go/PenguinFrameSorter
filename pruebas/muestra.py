"""Material sintético desechable para la guía. Solo se crea en una carpeta nueva."""
import os,sys,stat
from pathlib import Path
from arte import escena,guacamayo
from reserva import escena_prueba
from caso_b import preparar
from pistas import video,heic,dng,xmp

def galeria(base):
    for k in ("origen","catalogo","copias","origen/Lote/Fondo","origen/Reserva",
              "origen/Lote adicional","origen/Viajes","origen/Naturaleza","origen/Pantallas","origen/Series"):
        (base/k).mkdir(parents=True,exist_ok=True,mode=0o700)
    origen=base/"origen"
    for nombre,contenido in [
            ("Lote/Fondo/No incluir.png",escena("mascota",108)),
            ("Reserva/No incluir.png",escena("paisaje",103)),
            ("Lote adicional/Una tarde.png",escena("grupo",106)),
            ("Pantallas/Captura del menú.png",escena("pantalla",107)),
            ("Pantallas/Interfaz.png",escena("monitor",110)),
            ("Pantallas/Apuntes.png",escena("apuntes",111)),
            ("Pantallas/Ejemplo médico ficticio.png",escena("privada",112)),
            ("Series/Al amanecer.png",escena("paisaje",97)),
            ("Series/El lago.png",escena("paisaje",100)),
            ("Series/La cima.png",escena("paisaje",99)),
            ("Viajes/Una cafetería.png",escena_prueba(2)),
            ("Viajes/El paseo.png",escena_prueba(1)),
            ("Viajes/En la pizzería.png",escena("comida",114)),
            ("Viajes/La ciudad.png",escena_prueba(0)),
            ("Viajes/Luz dorada.png",escena("paisaje",91)),
            ("Viajes/Lago en verano.png",escena("paisaje",89)),
            ("Naturaleza/Figura A.png",escena("mascota",104)),
            ("Naturaleza/Alas de limón.png",guacamayo(0)),
            ("Naturaleza/Visita.png",escena("ave",104)),
            ("Naturaleza/Cielo.png",guacamayo(1)),
            ("Naturaleza/Figura B.png",escena("perro",103)),
            ("Naturaleza/Figura C.png",escena("mascota",109)),
            ("Naturaleza/Sombra.png",guacamayo(2)),
            ("Naturaleza/Compañía.png",escena("grupo",108))]:
        contenido.save(origen/nombre)
    (origen/"Series/Al amanecer 2.png").write_bytes((origen/"Series/Al amanecer.png").read_bytes())
    (origen/"Viajes/Vista adicional.png").write_bytes((origen/"Naturaleza/Figura A.png").read_bytes())
    (origen/"Pantallas/Puerto.mp4").write_bytes(video("mp4",seg=2))
    (origen/"Pantallas/Cuaderno.txt").write_text("Documento de prueba. PenguinFrameSorter no necesita abrirlo.\n")
    (origen/"Series/Doble.HEIC").write_bytes(heic())
    (origen/"Series/Doble.MOV").write_bytes(video("mov",seg=2))
    (origen/"Series/Sensor.DNG").write_bytes(dng())
    (origen/"Series/Sensor.xmp").write_bytes(xmp())
    (origen/"Series/El lago.png.xmp").write_bytes(xmp())

if __name__=="__main__":
    os.umask(0o077)
    base=Path(sys.argv[1])
    base.mkdir(mode=0o700)
    preparar(base/"1 Recuento")
    galeria(base/"2 Galería")
    print("B",len([p for p in (base/"1 Recuento/origen").rglob("*") if p.is_file()]))
    print("Galería",len([p for p in (base/"2 Galería/origen").rglob("*") if p.is_file()]))
