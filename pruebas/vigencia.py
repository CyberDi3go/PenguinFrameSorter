"""F. Revisión externa del inventario y los auxiliares al confirmar las copias.

Only the test driver writes to the original synthetic fixture. The app always
sees its read-only view. No service, external IPC or real media is involved.
"""
from pathlib import Path
import hashlib,os,select,sys,time,json
from ensayo import Laboratorio,mapa,no_acceso,metadatos
from pistas import jpeg,xmp

def esperar(p,marca,limite):
    fin=time.monotonic()+limite
    while time.monotonic()<fin:
        if not select.select([p.stderr],[],[],max(.1,fin-time.monotonic()))[0]:
            break
        s=p.stderr.readline()
        if not s:
            break
        if marca in s:
            return
    raise RuntimeError("Sin señal del cliente de prueba")

def run(lanzador):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Trabaja en un laboratorio aislado")
    with Laboratorio(lanzador) as l:
        o=l.fotos
        original=jpeg()
        principal=o/"pieza.jpg"
        principal.write_bytes(original)
        (o/"otra.jpg").write_bytes(original)
        oculta=o/"Fuera"
        oculta.mkdir()
        (oculta/"nunca.jpg").write_bytes(original)
        ajeno=l.salida/"preexistente"
        ajeno.write_bytes(b"intocable")
        seguro=mapa(l.salida)
        detalle=metadatos(principal)
        rama=mapa(oculta)
        # 1. A previously unseen sidecar appears after the preview.
        with no_acceso([oculta,oculta/"nunca.jpg"]):
            p=l.lanzar("vigencia")
            try:
                esperar(p,b"ALTA_AUXILIAR",480)
                assert mapa(l.salida)==seguro
                (o/"pieza.jpg.xmp").write_bytes(xmp())
                (o/"Paso1").mkdir()
                esperar(p,b"CAMBIO_POSTERIOR",480)
                assert mapa(l.salida)==seguro
                # 2. A second producer replaces the bytes of a photo, leaving
                # its original length and mtime unchanged. ctime must win.
                q=o/"otra.jpg"
                t=q.stat()
                nuevo=original[:-2]+b"\x00\x01"
                q.write_bytes(nuevo)
                os.utime(q,ns=(t.st_atime_ns,t.st_mtime_ns))
                assert q.stat().st_ctime_ns!=t.st_ctime_ns
                (o/"Paso2").mkdir()
                esperar(p,b"LISTO_PARA_COTEJO",480)
                assert mapa(l.salida)==seguro
                # 3. Restoring the second file does not resurrect an old plan.
                q.write_bytes(original)
                (o/"Paso3").mkdir()
                salida=l.terminar(p,limite=540)
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait()
            assert b"VIGENCIA_OK" in salida
        assert mapa(oculta)==rama and metadatos(principal)==detalle
        assert metadatos(ajeno)==seguro[ajeno.name][:-1]
        assert hashlib.sha256(ajeno.read_bytes()).digest()==seguro[ajeno.name][-1]
        publicados=[f for f in l.salida.rglob("*") if f.is_file() and f!=ajeno and f.suffix!=".jsonl"]
        assert len(publicados)==3 and len(list(l.salida.glob("PenguinFrameSorter-*")))==1
        for f in publicados:
            assert f.read_bytes()==(o/f.name).read_bytes() and f.stat().st_ino!=(o/f.name).stat().st_ino
        filas=[json.loads(s) for s in next(l.salida.rglob("*.jsonl")).read_bytes().splitlines()]
        assert sorted(x["rol"] for x in filas)==[0,1,2]
        print("Simulación invalidada ante un auxiliar nuevo y ante una modificación de igual tamaño y mtime.")
        print("Dos rechazos sin crear salidas. Tras reanalizar, 2/2 medios y 1/1 auxiliar idénticos.")
        print("Carpeta excluida sin sucesos. Archivo de destino preexistente intacto. VIGENCIA_OK")

if __name__=="__main__":
    run(sys.argv[1])
