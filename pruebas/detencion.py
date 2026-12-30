"""A/C. Cancelación con dos códecs activos, exclusión y reanudación."""
from ensayo import *
from pistas import video
def probar(lanzador):
    with Laboratorio(lanzador) as l:
        o=l.fotos/"Videos"
        o.mkdir()
        (o/"primero.mov").write_bytes(video(rate=7,seg=4))
        (o/"segundo.mov").write_bytes(video(rate=10,seg=3))
        entradas=[o,*o.iterdir()]
        antes=mapa(l.fotos)
        p=l.lanzar("detencion")
        salida=b""
        try:
            while b"PERFIL_ACTUALIZADO\n" not in salida:
                assert select.select([p.stderr],[],[],120)[0]
                b=os.read(p.stderr.fileno(),4096)
                assert b,"La prueba no completó la parada"
                salida+=b
            with no_acceso(entradas):
                l.terminar(p,160)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
        previo,cierre=salida.split(b"SOLICITUD_DE_PARADA\n")
        mientras,final=cierre.split(b"PARADA_CONFIRMADA\n")
        assert previo.count(b"LECTOR_ACTIVO\n")==2 and b"LECTOR_FINALIZADO\n" not in previo
        assert mientras.count(b"LECTOR_FINALIZADO\n")==2 and b"LECTOR_" not in final
        assert antes==mapa(l.fotos) and not list(l.salida.iterdir())
        print("Dos vídeos distintos. Dos lectores activos al cancelar y dos terminados antes de confirmar.")
        print("Tras excluir y reanudar, cero lecturas en la rama, cero medios visibles, origen intacto y ninguna copia.")
if __name__=="__main__":
    probar(sys.argv[1])
