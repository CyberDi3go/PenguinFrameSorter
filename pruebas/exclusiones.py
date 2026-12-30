#!/usr/bin/python3
"""Exclusiones antes de la confirmación. Test only disposable, isolated fixtures."""
import argparse,os,select,time
from pathlib import Path
from ensayo import Laboratorio,no_acceso
from caso_b import foto,video_prueba

def ensayo(lanzador,op):
    with Laboratorio(lanzador) as l:
        o=l.fotos
        for ruta in ("A/Interior","A antigua","B/C/Fondo","Otra"):
            (o/ruta).mkdir(parents=True)
        (o/"normal.txt").write_bytes(b"synthetic")
        (o/"Alias").symlink_to("A",target_is_directory=True)
        for k in ("A/Interior","B/C/Fondo","Otra","A antigua"):
            (o/k/"control.jpg").write_bytes(foto("JPEG"))
        vigilar=[o/x for x in ("A/Interior","A/Interior/control.jpg","B/C","B/C/Fondo",
                    "B/C/Fondo/control.jpg","Otra/control.jpg","A antigua","A antigua/control.jpg")]
        with no_acceso(vigilar):
            p=l.lanzar(op)
            try:
                lineas=b""
                fin=time.monotonic()+120
                while b"EXCLUSIONES_ANTES_DEL_CAMBIO" not in lineas:
                    assert time.monotonic()<fin and select.select([p.stderr],[],[],80)[0]
                    s=os.read(p.stderr.fileno(),4096)
                    assert s and len(lineas)<4096
                    lineas+=s
                # Only this external verifier renames its own mock directories.
                (o/"A").rename(o/"Renombrada")
                (o/"Otra").rename(o/"A")
                with no_acceso([o/"Renombrada",o/"A"]):
                    (o/"Listo").mkdir()
                    datos=l.terminar(p)
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait()
            assert b"EXCLUSION_SUSTITUIDA_RECHAZADA" in datos
        assert (o/"Renombrada/Interior/control.jpg").read_bytes()==foto("JPEG")
        assert (o/"A/control.jpg").read_bytes()==foto("JPEG")
        assert not any(l.salida.iterdir())
        if op=="cambia_buscar":
            assert not any(l.trabajo.iterdir())
        print(op,"· sustitución detectada, sin recorrido ni apertura de las ramas vigiladas")

def cambio_activo(lanzador,op):
    with Laboratorio(lanzador) as l:
        o=l.fotos
        reserva=l.base/"siguiente"
        for k in ("A/Interior","B/C"):
            (o/k).mkdir(parents=True)
            (o/k/"control.jpg").write_bytes(foto("JPEG"))
        (o/"visible.jpg").write_bytes(video_prueba() if op=="cambia_muestra" else foto("PNG"))
        (reserva/"B/C").mkdir(parents=True)
        (reserva/"A").mkdir()
        (reserva/"otro.jpg").write_bytes(foto("JPEG"))
        vigilar=[o/x for x in ("A/Interior","A/Interior/control.jpg","B/C","B/C/control.jpg")]
        with no_acceso(vigilar):
            p=l.lanzar(op)
            try:
                lineas=b""
                fin=time.monotonic()+120
                while b"PERFIL_LISTO_PARA_CAMBIO" not in lineas:
                    assert time.monotonic()<fin and select.select([p.stderr],[],[],80)[0]
                    s=os.read(p.stderr.fileno(),4096)
                    assert s and len(lineas)<4096
                    lineas+=s
                if op in ("cambia_vista","cambia_muestra"):
                    assert b"DECODIFICACION_EN_CIERRE" in lineas
                if op=="cambia_raiz":
                    o.rename(l.base/"anterior")
                    reserva.rename(o)
                    ramas=[o,o/"B",o/"A",o/"otro.jpg"]
                else:
                    (o/"A").rename(o/"Renombrada")
                    (reserva/"A").rename(o/"A")
                    ramas=[o/"Renombrada",o/"A",o/"visible.jpg"]
                with no_acceso(ramas):
                    if op!="cambia_raiz":
                        (o/"Listo").mkdir()
                    datos=l.terminar(p)
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait()
            assert b"CAMBIO_EN_USO_OK" in datos
        assert not any(l.salida.iterdir())
        if op in ("cambia_raiz","cambia_frase","cambia_muestra"):
            assert not any(l.trabajo.iterdir())
        print(op,"· operación detenida, sin actividad en las ramas vigiladas ni copias nuevas",flush=True)

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el laboratorio aislado")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador",type=Path)
    ruta=parser.parse_args().lanzador.resolve()
    for nombre in ("cambia_buscar","cambia_herencia","cambia_catalogo"):
        ensayo(ruta,nombre)
    for nombre in ("cambia_raiz","cambia_frase","cambia_muestra","cambia_vista","cambia_detalle",
                   "cambia_salida","cambia_plan"):
        cambio_activo(ruta,nombre)
    print("EXCLUSIONES_OK · Rutas por lotes, nombres próximos, altas parciales denegadas y diez cambios de identidad.")
