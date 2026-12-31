#!/usr/bin/python3
"""Escenas públicas, sin descargas ni acceso a colecciones personales.

Public evaluation only. Pin the source page, allowed licence, byte count and
digest for each *unmodified* original. Do not fetch anything or redistribute
the pictures. See the page for individual authorship, source and terms at
https://commons.wikimedia.org/?curid=PAGE_ID before using local test inputs.
"""
from pathlib import Path
import argparse,hashlib,os,re,stat
from aves import medir
from programas import controles,imagenes

base=Path(__file__).resolve().parents[1]
SELECCIONES={
    "equipos-fotos":("19c16a58d7b8461740bdc406bb79d6fe1f3638cd395054b6efdea0bef0144437",
                     {"ajuste":["pantalla"]*14+["equipo"]*16,
                      "reserva":["pantalla"]*13+["equipo"]*15}),
}


def fotos(archivo,grupo):
    raiz=base/"build/commons"
    assert raiz.resolve()==raiz and raiz.is_dir() and raiz.stat().st_uid==os.getuid()
    vistas=set()
    ids=set()
    for nombre,(sello,orden) in SELECCIONES.items():
        p=base/"terceros"/(nombre+".tsv")
        assert p.resolve()==p and p.stat().st_size<65536
        b=p.read_bytes()
        assert hashlib.sha256(b).hexdigest()==sello
        filas=b.decode("ascii").splitlines()
        assert filas[0]=="grupo\tmotivo\tcommons\tlicencia\tsha256\tbytes"
        marcas=[(g,k) for g,lista in orden.items() for k in lista]
        for linea,(previsto,tema) in zip(filas[1:],marcas,strict=True):
            g,k,id,lic,h,t=linea.split("\t")
            assert (g,k)==(previsto,tema) and lic in ("cc0","pd","cc-by-4.0","cc-by-sa-4.0")
            assert re.fullmatch(r"[1-9][0-9]{2,12}",id) and id not in ids
            assert re.fullmatch(r"[0-9a-f]{64}",h) and h not in vistas and 19000<int(t)<=4850000
            ids.add(id)
            vistas.add(h)
            if nombre!=archivo or g!=grupo:
                continue
            with os.fdopen(os.open(raiz/(id+".jpg"),os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY),"rb") as f:
                a=os.fstat(f.fileno())
                assert stat.S_ISREG(a.st_mode) and a.st_size==int(t)
                datos=f.read(int(t)+1)
            assert len(datos)==int(t) and hashlib.sha256(datos).hexdigest()==h
            assert datos.startswith(b"\xff\xd8\xff") and datos.endswith(b"\xff\xd9")
            yield datos


def equipos(grupo):
    lote=list(fotos("equipos-fotos",grupo))
    n=len(lote)
    lote+=imagenes(grupo)+controles(grupo)
    assert len(set(lote))==len(lote)==(76 if grupo=="ajuste" else 81)
    return lote,n


def juegos_reserva():
    # Fixed order shared by both methods. No new development images here.
    lote=list(fotos("equipos-fotos","reserva"))
    assert len(lote)==28
    lote+=imagenes("reserva",True)+controles("reserva")
    assert len(set(lote))==len(lote)==70
    return lote


def ensayo():
    if (not __debug__ or os.getuid()==0 or os.getpid()!=1
            or len(Path("/proc/net/dev").read_text().splitlines())!=3):
        raise SystemExit("Requiere el banco aislado, sin red")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador")
    grupo=parser.add_mutually_exclusive_group()
    grupo.add_argument("--ajuste",action="store_true")
    grupo.add_argument("--juegos",action="store_true")
    args=parser.parse_args()
    if args.juegos:
        print("Clasificación en las mismas 70 imágenes de buscar-juegos. 30 capturas de programas y 40 controles.",flush=True)
        medir(args.lanzador,juegos_reserva(),"juegos_reserva",(4,5,6))
        return
    grupo="ajuste" if args.ajuste else "reserva"
    lote,n=equipos(grupo)
    print("Escenas de",grupo,"·",n,"fotos de aparatos físicos y",len(lote)-n,
          "controles compartidos con programas. No se suman los lotes.",flush=True)
    medir(args.lanzador,lote,"monitores_"+grupo,(4,5,6))


if __name__=="__main__":
    ensayo()
