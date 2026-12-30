"""G · Clasificación de ejemplos fotográficos de distribuciones conocidas.

Offline fixture source verification. No face grouping, subject identification,
reference images, model adjustments or exports. Do not copy upstream images
or fetched archives to Git, the app or the release. See manual/COMPILAR.md.
"""
from pathlib import Path
import hashlib,io,os,re,stat,sys,tarfile,tempfile
from ensayo import Laboratorio,mapa

base=Path(__file__).resolve().parents[1]
insumos=base/"build/imagenes-publicas"
aguila="928f1bbe7403b533265f56db3a6b07c835dfa8e2513f5c5075ca2f1960f6179e"
url="https://gitlab.com/scikit-image/data/-/raw/1e4f62ac31ba4553d176d4473a5967ad1b076d62/eagle.png"
# Conservar el orden fijado antes del ensayo en Cliente.escenas_publicas().
imagenes={
    "pytorch-vision":("vision-0.21.0/gallery/assets/",("dog1.jpg","dog2.jpg")),
    "skimage":("scikit-image-0.25.2/skimage/data/",
               ("camera.png","astronaut.png","coffee.png","chelsea.png","clock_motion.png",
                "brick.png","grass.png","gravel.png","text.png")),
}


def archivos():
    sys.path.insert(0,str(base/"util"))
    from fuentes import fuentes
    tabla=[s.split("\t") for s in (base/"terceros/escenas.tsv").read_text().splitlines()[1:]]
    assert insumos.resolve()==insumos and insumos.is_dir()
    assert len(tabla)==4 and [f[0] for f in tabla]==["pytorch-vision"]*2+["skimage"]*2
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        registro=Path(d)/"fotos.tsv"
        with registro.open("x") as f:
            print("Paquete\t.\t.\tOriginal\tVersión\tRama",file=f)
            for k,ver,rama,n,t,h,web in tabla:
                assert rama=="trixie" and web.startswith("https://deb.debian.org/debian/pool/main/")
                print(k,"","",k,ver,rama,sep="\t",file=f)
        filas=[list(map(str,f)) for f in fuentes(registro) if f[3].endswith((".orig.tar.gz",".debian.tar.xz"))]
        assert filas==tabla
    return tabla


def fijado(nombre,tam,suma):
    assert Path(nombre).name==nombre and 0<tam<=24<<20
    # Usar exactamente los bytes comprobados. Ni extraer el árbol ni ejecutar
    # scripts o importaciones de las distribuciones externas.
    with os.fdopen(os.open(insumos/nombre,os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY),"rb") as f:
        n=os.fstat(f.fileno())
        assert stat.S_ISREG(n.st_mode) and n.st_size==tam
        b=f.read(tam+1)
    assert len(b)==tam and hashlib.sha256(b).hexdigest()==suma
    return b


def miembros(b,busca):
    d={}
    with tarfile.open(fileobj=io.BytesIO(b),mode="r|*") as t:
        for m in t:
            if m.name in busca:
                assert m.name not in d and m.isfile() and not m.issparse() and 0<m.size<4<<20
                with t.extractfile(m) as fp:
                    d[m.name]=fp.read(m.size+1)
                assert len(d[m.name])==m.size
    assert d.keys()==busca
    return d


def muestra():
    fotos=[]
    for k,_,_,n,t,h,_ in archivos():
        b=fijado(n,int(t),h)
        if n.endswith(".debian.tar.xz"):
            derechos=miembros(b,{"debian/copyright"})["debian/copyright"]
            assert b"Files: *" in derechos and b"License: BSD-3-Clause" in derechos
            continue
        prefijo,fijos=imagenes[k]
        busca={prefijo+f for f in fijos}
        if k=="skimage":
            busca.update({prefijo+"_registry.py",prefijo+"_fetchers.py"})
        d=miembros(b,busca)
        if k=="skimage":
            registro=d[prefijo+"_registry.py"]
            for v in (aguila,url):
                assert ('"data/eagle.png": "'+v+'"').encode() in registro
            notas=d[prefijo+"_fetchers.py"]
            for funcion in ("camera","astronaut","coffee","chelsea","clock","brick","grass","gravel","text","eagle"):
                fragmento=notas.split(b"def "+funcion.encode()+b"(",1)[1].split(b"\ndef ",1)[0].lower()
                assert b"cc0" in fragmento or b"public domain" in fragmento
        fotos.extend(d[prefijo+f] for f in fijos)
    fotos.append(fijado("eagle.png",1511050,aguila))
    assert len(fotos)==len(set(fotos))==12
    return fotos


def ensayo(lanzador):
    if (not __debug__ or os.getuid()==0 or os.getpid()!=1
            or len(Path("/proc/net/dev").read_text().splitlines())!=3):
        raise SystemExit("Requiere el banco aislado, sin red")
    fotos=muestra()
    print("Suministro verificado. Dos proyectos, cuatro archivos de Debian y un ejemplo CC0 fijado en su registro.",flush=True)
    with Laboratorio(lanzador) as l:
        for i,b in enumerate(fotos):
            nombre=hashlib.sha256(("foto"+str(i)).encode()).hexdigest()[:16]
            with (l.fotos/nombre).open("xb") as f:
                assert f.write(b)==len(b)
        antes=mapa(l.fotos)
        s=l.hacer("escenas",limite=1440)
        filas=s.decode().splitlines()
        assert "ESCENAS_MEDIDAS" in filas
        medidas=[x for x in filas if re.fullmatch(r"\['clase'(?:, [0-9]{1,2}){6}\]",x)]
        resumen,=[x for x in filas if re.fullmatch(r"\['escenas', 12, 'privadas', [0-9]{1,2}, 'identidades', 0\]",x)]
        assert len(medidas)==6
        print(resumen)
        personas,=[x for x in filas if re.fullmatch(r"\['personas'(?:, [0-9]{1,2}){3}\]",x)]
        factores=re.findall(r"^FACTORES ([01]{11})$",s.decode(),re.M)
        assert len(factores)==12
        print("Factores. Sin OCR, sensible o código, legible, extenso, marca privada, documento, pantalla, geometría, movimiento, previsualización, protección inicial.")
        print("Totales",*(sum(int(x) for x in z) for z in zip(*factores,strict=True)))
        print("Búsqueda, positivos encontrados y positivos presentes en Por revisar")
        print(personas)
        print("Categoría, positivos de referencia, VP, FP, FN, pendientes")
        print(*medidas,sep="\n")
        filtros=[x for x in filas if re.fullmatch(r"\['filtro'(?:, [0-9]{1,2}){6}\]",x)]
        assert len(filtros)==len(medidas)
        print("Categoría, resultados del filtro, VP automáticos, positivos en duda, negativos en duda, positivos sin localizar")
        print(*filtros,sep="\n")
        assert mapa(l.fotos)==antes
        assert not list(l.salida.iterdir())
        print("ESCENAS_OK · 12/12 orígenes intactos, seis categorías contrastadas, sin agrupación facial ni exportación.")


if __name__=="__main__":
    ensayo(sys.argv[1])
