"""A y D. Coteja desde fuera del proceso los rechazos del catálogo y la recuperación normal."""
import os,sys,contextlib,sqlite3
from pathlib import Path
from ensayo import Laboratorio,mapa,no_acceso

def datos(p):
    # La hora de acceso del propio catálogo puede cambiar al inspeccionar su cabecera.
    return {k:v[:7]+v[8:] for k,v in mapa(p).items()}

def caso(lanzador,tipo):
    with Laboratorio(lanzador) as l:
        raiz=l.trabajo/"Catalogo PenguinFrameSorter"
        db=raiz/"memoria.sqlite"
        resguardo=l.base/"control"
        resguardo.write_bytes(b"ficticio")
        (l.fotos/"ninguno.jpg").write_bytes(b"no se lee")
        antes=mapa(l.fotos)
        with no_acceso([l.fotos,l.fotos/"ninguno.jpg"]):
            if tipo in ("vacio","diario","otro","parcial","invalido","enlace","alias","tuberia","ajeno"):
                raiz.mkdir(mode=0o700)
                if tipo=="diario":
                    (raiz/"memoria.sqlite-journal").write_bytes(b"diario no reconocido")
                elif tipo=="otro":
                    (raiz/"datos.txt").write_bytes(b"ficticio")
                elif tipo=="enlace":
                    db.symlink_to(resguardo)
                elif tipo=="alias":
                    os.link(resguardo,db)
                elif tipo=="tuberia":
                    os.mkfifo(db,0o600)
                elif tipo=="ajeno":
                    with contextlib.closing(sqlite3.connect(db)) as d:
                        d.execute("CREATE TABLE ejemplo(id INTEGER)")
                else:
                    cab=b"SQLite format 3\x00"+bytes(52)+b"LCR1"
                    db.write_bytes({"vacio":b"","parcial":cab,"invalido":cab+bytes(154)}[tipo])
            else:
                l.hacer("catalogo_nuevo")
                if tipo=="normal":
                    l.hacer("catalogo_nuevo")
                    print("Reapertura cifrada correcta con la estructura esperada.",flush=True)
                    assert not list(l.salida.iterdir())
                    return
                if tipo=="permisos":
                    db.chmod(0o644)
                else:
                    with contextlib.closing(sqlite3.connect(db)) as d:
                        d.execute({"vista":"CREATE VIEW prueba AS SELECT 1",
                           "disparador":"CREATE TRIGGER prueba AFTER INSERT ON config BEGIN SELECT 1; END",
                           "tabla":"CREATE TABLE auxiliar(x INTEGER)",
                           "esquema":"DROP INDEX g_prim"}[tipo])
                        d.commit()
            entrada=datos(raiz)
            externo=datos(resguardo)
            l.hacer("catalogo_rechazo")
            assert entrada==datos(raiz) and externo==datos(resguardo)
        assert antes==mapa(l.fotos) and not list(l.salida.iterdir())
        print(tipo,"· rechazo previo al lector y sin sustituciones",flush=True)

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el recinto de laboratorio.")
    os.umask(0o077)
    for k in ("normal","vacio","diario","otro","parcial","invalido","enlace","alias","tuberia",
              "ajeno","permisos","vista","disparador","tabla","esquema"):
        caso(sys.argv[1],k)
    print("CATORCE_RECHAZOS_OK")
