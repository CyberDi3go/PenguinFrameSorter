#!/usr/bin/python3
"""Capturas, juegos y aparatos electrónicos de paquetes oficiales de Debian.

No installation, external inputs, screen capture, network or file extraction.
Validate both the signed package index and each fixed member. Pictures stay
outside the source history. The held-out group cannot influence development.
"""
from pathlib import Path
import argparse,hashlib,os,re,subprocess,sys,tarfile,tempfile
from aves import medir
from fauna import casos,esperadas

base=Path(__file__).resolve().parents[1]
sello="3ce6fc8400061d1d95350a9572b312335d94bb795e4266b13d53e9b09081cf5b"
orden={"ajuste":[4]*23+[6]*3+[5]*8,"reserva":[4]*28+[6]*4+[5]*9}


def controles(grupo):
    # Keep the original three groups of controls by index even if the
    # taxonomy changes. These six birds, three dogs and three distractors
    # were fixed in the first software benchmark.
    fotos=casos(grupo)
    indices={"ajuste":(0,1,2,9,10,11,29,30,31,38,39,40),
             "reserva":(0,1,2,10,11,12,33,34,35,41,42,43)}[grupo]
    assert [esperadas[grupo][i] for i in indices]==[13]*6+[12]*3+[0]*3
    return [fotos[i] for i in indices]


def imagenes(grupo,juegos=False):
    if juegos:
        tabla="juegos"
        esperado="0f1b05954de55eaa82a0b225159401c013db2b50c9a2330e1265449ffff132ef"
        grupos={g:[6]*20+[4]*10 for g in orden}
        cantidad=60
    else:
        tabla,esperado,grupos,cantidad="pantallas",sello,orden,13
    sys.path.insert(0,str(base/"util"))
    from procedencia import indice,bloquear,comprobar,archivo
    fichas=(base/"terceros"/(tabla+".tsv")).read_bytes()
    assert hashlib.sha256(fichas).hexdigest()==esperado
    filas=fichas.decode("ascii").splitlines()
    assert filas[0]=="grupo\tclase\tpaquete\tsha256\tbytes\truta"
    paquetes=set()
    etiquetas={k:[] for k in orden}
    referencias={}
    vistas=set()
    lista=[]
    for linea in filas[1:]:
        g,c,k,h,t,ruta=linea.split("\t")
        assert h not in vistas and re.fullmatch("[a-f0-9]{64}",h) and 9000<=int(t)<=4200000
        assert not Path(ruta).is_absolute() and ".." not in Path(ruta).parts
        vistas.add(h)
        paquetes.add(k)
        etiquetas[g].append(int(c))
        if g==grupo:
            ref=referencias.setdefault(k,{})
            assert ruta not in ref
            ref[ruta]=(h,int(t))
            lista.append(h)
    assert etiquetas==grupos and len(paquetes)==cantidad
    origenes=indice(False,paquetes)
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        ruta=Path(d)/"cotejo.tsv"
        bloquear([origenes[k] for k in sorted(paquetes)],ruta)
        assert ruta.read_bytes()==(base/"terceros"/(tabla+"-debian.tsv")).read_bytes()
    if juegos:
        assert len({p.get("Source",k).split()[0] for k,p in origenes.items()})==60
    datos={}
    for k,busca in sorted(referencias.items()):
        p=origenes[k]
        assert archivo(p).resolve()==archivo(p) and comprobar(p)
        with subprocess.Popen(["dpkg-deb","--fsys-tarfile",archivo(p)],stdout=subprocess.PIPE) as pr:
            with tarfile.open(fileobj=pr.stdout,mode="r|") as t:
                for m in t:
                    n=str(Path(m.name))
                    if n not in busca:
                        continue
                    h,tamano=busca[n]
                    assert m.isfile() and not m.issparse() and m.size==tamano and h not in datos
                    with t.extractfile(m) as f:
                        b=f.read(tamano+1)
                    assert len(b)==tamano and hashlib.sha256(b).hexdigest()==h
                    assert b.startswith((b"\x89PNG\r\n\x1a\n",b"\xff\xd8\xff"))
                    datos[h]=b
            pr.stdout.read()
            assert pr.wait()==0
    assert set(datos)==set(lista)
    return [datos[h] for h in lista]


def ensayo():
    if (not __debug__ or os.getuid()==0 or os.getpid()!=1
            or len(Path("/proc/net/dev").read_text().splitlines())!=3):
        raise SystemExit("Requiere el banco aislado, sin red")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador")
    parser.add_argument("--ajuste",action="store_true")
    args=parser.parse_args()
    grupo="ajuste" if args.ajuste else "reserva"
    medios=imagenes(grupo)+controles(grupo)
    assert len(set(medios))==len(medios)==len(orden[grupo])+12
    print("Ejercicio de",grupo,"·",len(orden[grupo]),"imágenes de Debian y doce controles de fauna.",flush=True)
    medir(args.lanzador,medios,"programas_"+grupo,(4,5,6))


if __name__=="__main__":
    ensayo()
