"""Verify the explicit source and text package allowlists in a disposable tree."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import hashlib, os, sys, tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"util"))
import kit


def run():
    if not __debug__ or os.getuid()==0:
        raise RuntimeError("Usa una cuenta sin privilegios con las comprobaciones activas")
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="pfsorter-kit-") as temporal:
        base=Path(temporal).resolve()
        with patch.object(kit,"base",base):
            for d in ("manual","pruebas/evidencia","build","util","terceros/papirus","modelos","assets"):
                (base/d).mkdir(parents=True)
            for nombre in kit.GRAFICOS:
                # Changing even a single byte requires a new manual review.
                origen=Path(__file__).resolve().parents[1]/nombre
                assert hashlib.sha256(origen.read_bytes()).hexdigest()==kit.GRAFICOS[nombre]
                (base/nombre).write_bytes(origen.read_bytes()+b"\n")
            (base/"assets/extra.svg").write_bytes(b"<svg/>")
            codigo=base/"manual/codigo.lista"
            evidencia=base/"manual/evidencias.lista"
            evidencia.write_text("ensayo.txt\n")
            incluido=base/"pruebas/evidencia/ensayo.txt"
            incluido.write_text("Resultado de prueba\n")
            programa=base/"util/ffmpeg.sh"
            programa.write_text("# Solo un ejemplo sintético\n")
            programa.chmod(0o700)
            otro=base/"manual/privado.md"
            otro.write_text("Material fuera de la lista\n")
            (base/"pruebas/evidencia/personal.txt").write_text("Sin autorización\n")
            (base/"modelos/ejemplo.onnx").write_bytes(b"synthetic")
            validos=["manual/codigo.lista","manual/evidencias.lista","terceros/control.tsv","util/ffmpeg.sh"]
            (base/"terceros/control.tsv").write_text("Control\n")
            codigo.write_text("\n".join(validos)+"\n")
            assert set(p.relative_to(base).as_posix() for p in kit.archivos())==set(validos)|{
                "pruebas/evidencia/ensayo.txt"}
            salida=base/"build/Revision"
            with redirect_stdout(StringIO()):
                kit.crear(salida,False,True)
            ficheros=[p for p in salida.rglob("*") if p.is_file()]
            assert len(ficheros)==6 and all(not p.stat().st_mode&0o111 for p in ficheros)
            sumas=(salida/"SHA256SUMS").read_text().splitlines()
            assert len(sumas)==5
            for fila in sumas:
                h,n=fila.split("  ",1)
                assert n in set(validos)|{"pruebas/evidencia/ensayo.txt"}
                assert hashlib.sha256((salida/n).read_bytes()).hexdigest()==h
            f=(base/"util/resumen.py")
            f.symlink_to(otro)
            os.link(otro,base/"util/segunda.py")
            casos=["../personal.txt","/tmp/privado.txt","manual/../personal.txt","build/temporal.txt",
                   ".env","pruebas/evidencia/personal.txt","modelos/ejemplo.onnx","manual/foto.heic",
                   *kit.GRAFICOS,*kit.BINARIOS,"assets/extra.svg","assets/extra.webp","terceros/control.sig",
                   "util/resumen.py","util/segunda.py","util/inexistente.py","manual",
                   "util/ffmpeg.sh\nutil/ffmpeg.sh","util/ffmpeg.sh\nmanual/codigo.lista",""]
            for intento in casos:
                codigo.write_text(intento+"\n")
                try:
                    list(kit.archivos())
                except ValueError:
                    pass
                else:
                    raise AssertionError("Falta un rechazo en la lista de fuentes")
            codigo.write_text("util/ffmpeg.sh\n")
            for intento in ("../personal.txt","doble.ext.txt","privado.log","foto.png",""):
                evidencia.write_text(intento+"\n")
                try:
                    list(kit.archivos())
                except ValueError:
                    pass
                else:
                    raise AssertionError("Falta un rechazo en la lista de evidencias")
            evidencia.write_text("ensayo.txt\n")
            for i,datos in enumerate((b"control\0",b"\xff")):
                incluido.write_bytes(datos)
                try:
                    kit.crear(base/"build"/("no-valido-"+str(i)),False,True)
                except ValueError:
                    pass
                else:
                    raise AssertionError("La revisión debe limitarse a texto")
            assert otro.read_text()=="Material fuera de la lista\n"
    print("KIT_LOCAL_OK ·",len(casos)+7,"rechazos. Cinco textos autorizados y sus sumas, ninguno ejecutable.")


if __name__=="__main__":
    run()
