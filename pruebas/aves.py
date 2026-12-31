"""G · Dos reservas externas. No se conectan a ningún servicio.

Offline test only, on fixed content. Neither the photographs nor source
archives are redistributed. See manual/COMPILAR.md for the two sources.
"""
from pathlib import Path
import argparse,hashlib,os,re,stat,subprocess,sys,tarfile,tempfile
from ensayo import Laboratorio,mapa

base=Path(__file__).resolve().parents[1]
ordenes=("Psittaciformes",)*20+("Passeriformes",)*2+("Columbiformes",)*2
pantallas=("ej-with-pc-lr.jpg","RCtransient-screen.png","ac-dc-screen.png")


def aves():
    # Keep taxa, identifiers and checksums, never observer data or locations.
    raiz=base/"build/aves"
    assert raiz.resolve()==raiz
    datos=(base/"terceros/aves.tsv").read_bytes()
    assert hashlib.sha256(datos).hexdigest()=="6c5490b9f27a7d81650191227a8a362c0842bb68555602921479192a4bbebb1d"
    filas=datos.decode("ascii").splitlines()
    assert filas[0]=="order\tgbif\tiNaturalist\tsha256\tbytes"
    vistos=set()
    fotos=[]
    for real,s in zip(ordenes,filas[1:],strict=True):
        especie,gbif,foto,h,t=s.split("\t")
        assert especie==real and re.fullmatch(r"[1-9][0-9]{4,14}",gbif)
        assert re.fullmatch(r"[1-9][0-9]{4,14}",foto) and re.fullmatch("[a-f0-9]{64}",h)
        assert gbif not in vistos and foto not in vistos and 1000<int(t)<=1250000
        vistos.update((gbif,foto))
        with os.fdopen(os.open(raiz/(h+".jpg"),os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY),"rb") as f:
            a=os.fstat(f.fileno())
            assert stat.S_ISREG(a.st_mode) and a.st_size==int(t)
            b=f.read(int(t)+1)
        assert len(b)==int(t) and hashlib.sha256(b).hexdigest()==h
        assert b.startswith(b"\xff\xd8\xff") and b.endswith(b"\xff\xd9")
        fotos.append(b)
    assert len(set(fotos))==len(fotos)==24
    return fotos


def equipos():
    sys.path.insert(0,str(base/"util"))
    from procedencia import indice,bloquear,comprobar,archivo
    p=indice(False,{"expeyes"})["expeyes"]
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        ruta=Path(d)/"cotejo.tsv"
        bloquear([p],ruta)
        assert (base/"terceros/equipos.tsv").read_bytes()==ruta.read_bytes()
    assert comprobar(p) and archivo(p).resolve()==archivo(p)
    fotos={}
    with subprocess.Popen(["dpkg-deb","--fsys-tarfile",archivo(p)],stdout=subprocess.PIPE) as pr:
        with tarfile.open(fileobj=pr.stdout,mode="r|") as t:
            for m in t:
                a=Path(m.name)
                if a.parent==Path("usr/share/eyesj/helpFiles/pics") and a.name in pantallas:
                    assert m.isfile() and a.name not in fotos and not m.issparse() and 0<m.size<5000000
                    with t.extractfile(m) as f:
                        fotos[a.name]=f.read(m.size+1)
                    assert len(fotos[a.name])==m.size
        pr.stdout.read()
        assert pr.wait()==0
    assert len(set(fotos.values()))==len(fotos)==3
    return [fotos[n] for n in pantallas]


def ensayo():
    if (not __debug__ or os.getuid()==0 or os.getpid()!=1
            or len(Path("/proc/net/dev").read_text().splitlines())!=3):
        raise SystemExit("Requiere el banco aislado, sin red")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador")
    reserva=parser.add_mutually_exclusive_group()
    reserva.add_argument("--equipos",action="store_true")
    reserva.add_argument("--visibles",action="store_true")
    args=parser.parse_args()
    caso="equipos" if args.equipos else "visibles" if args.visibles else "aves"
    fotos=equipos() if args.equipos else aves()
    if args.visibles:
        # Manual screen of the photos without model output. Rows are 0-based.
        # 0 and 6 show a single feather, 7 may include more than one species,
        # 14 is a landscape without a clearly distinguishable subject.
        fotos=[b for i,b in enumerate(fotos) if i not in (0,6,7,14)]
        assert len(fotos)==20
    print("Reserva sin ajustes ni referencias, sin agrupar rostros y sin exportar.")
    if args.equipos:
        print("Debian. Un portátil físico y dos capturas de software.",flush=True)
    elif args.visibles:
        print("Subconjunto del registro. Dieciséis registros de loros y cuatro de otras aves.",flush=True)
    else:
        print("GBIF e iNaturalist. Veinte registros de loros y cuatro de otras aves.",flush=True)
    medir(args.lanzador,fotos,caso,(4,5) if args.equipos else (13,14))


def medir(lanzador,fotos,caso,clases):
    with Laboratorio(lanzador) as l:
        for i,b in enumerate(fotos):
            nombre=hashlib.sha256(("foto"+str(i)).encode()).hexdigest()[:16]
            with (l.fotos/nombre).open("xb") as f:
                assert f.write(b)==len(b)
        antes=mapa(l.fotos)
        texto=l.hacer(caso,limite=1440).decode()
        filas=texto.splitlines()
        assert "ESCENAS_MEDIDAS" in filas
        resumen,=[x for x in filas if re.fullmatch(r"\['escenas', "+str(len(fotos))+
                   r", 'privadas', [0-9]{1,2}, 'identidades', 0\]",x)]
        assert mapa(l.fotos)==antes and not list(l.salida.iterdir())
        medidas=[x for x in filas if re.fullmatch(r"\['clase'(?:, [0-9]{1,2}){6}\]",x)]
        assert len(medidas)==len(clases) and all(any(x.startswith("['clase', "+str(k)+", ") for x in medidas) for k in clases)
        factores=re.findall(r"^FACTORES ([01]{11})$",texto,re.M)
        assert len(factores)==len(fotos)
        print(resumen)
        print("Factores. Sin OCR, sensible o código, legible, extenso, marca privada, documento, pantalla, geometría, movimiento, previsualización, protección inicial.")
        print("Totales",*(sum(int(x) for x in z) for z in zip(*factores,strict=True)))
        print("Categoría, positivos de referencia, VP, FP, FN, pendientes")
        print(*medidas,sep="\n")
        filtros=[x for x in filas if re.fullmatch(r"\['filtro'(?:, [0-9]{1,2}){6}\]",x)]
        assert len(filtros)==len(clases)
        print("Categoría, resultados del filtro, VP automáticos, positivos en duda, negativos en duda, positivos sin localizar")
        print(*filtros,sep="\n")
        if caso=="juegos_reserva":
            assert "PRINCIPAL_PROTEGIDA_OK" in filas
            print("Una imagen con lectura parcial, protegida y mantenida en el lote.")
            print("Grupo, N y pares de etiquetas automáticas y pendientes para capturas, equipos y juegos.")
            for nombre in ("fisicos","juegos","otras_apps","fauna"):
                fila,=[s for s in filas if re.fullmatch(r"\['"+nombre+r"'(?:, [0-9]{1,2}){7}\]",s)]
                print(fila)
        if caso in ("monitores_ajuste","monitores_reserva"):
            fisicas=[x for x in filas if re.fullmatch(r"\['(?:pantallas|aparatos)'(?:, [0-9]{1,2}){7}\]",x)]
            assert len(fisicas)==2 and "PRINCIPAL_PROTEGIDA_OK" in filas
            print("Una imagen con lectura parcial, protegida y mantenida en el lote.")
            print("Solo fotos nuevas. N, equipos VP y dudas, capturas FP y dudas, juegos FP y dudas")
            print(*fisicas,sep="\n")
        print(caso.upper()+"_OK · Integridad de los orígenes comprobada.")


if __name__=="__main__":
    ensayo()
