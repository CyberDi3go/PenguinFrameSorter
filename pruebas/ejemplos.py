"""E e I con ejemplos de tres proyectos de distribución. Sin red ni ficheros del usuario.

Prefer the signed-index-checked companion source archive next to the build
kit. Use only a fixed set of upstream examples. Never extract a tree, print
media metadata or add a new photo to a repository or a distribution.
"""
from pathlib import Path
import collections, hashlib, os, re, stat, struct, sys, tarfile
from ensayo import Laboratorio,mapa

base=Path(__file__).resolve().parents[1]
imagenes=(
    ("libheif","libheif_1.23.7.orig.tar.gz","libheif-1.23.7/",
     ("examples/example.heic","examples/example.avif")),
    ("pillow","pillow_11.1.0.orig.tar.xz","pillow-11.1.0/Tests/images/",
     ("flower.jpg","flower.webp","flower2.jpg","flower2.webp","flower_thumbnail.png")),
    ("onnxruntime","onnxruntime_1.21.0+dfsg.orig.tar.xz","onnxruntime-1.21.0/",
     ("docs/python/examples/Sannosawa1.jpg","winml/test/collateral/images/fish.png",
      "winml/test/collateral/images/fish_720.png","winml/test/collateral/images/kitten_224.png",
      "winml/test/collateral/images/bm_fish_720.jpg"))
)


def medios():
    entradas=(base/"terceros/fuentes-kit.tsv").read_text().splitlines()[1:]
    tabla={p[3]:p for p in (l.split("\t") for l in entradas)}
    assert len(tabla)==len(entradas)
    for k,n,prefijo,nombres in imagenes:
        fila=tabla[n]
        assert fila[0]==k and fila[6].startswith("https://deb.debian.org/")
        entrada=base.parent/"Fuentes-PenguinFrameSorter"/k/n
        if not entrada.exists():
            entrada=base/"build/debian/fuentes"/k/n
        assert entrada.resolve()==entrada and entrada.is_file()
        buscados={prefijo+p for p in nombres}
        partes={}
        with os.fdopen(os.open(entrada,os.O_NOFOLLOW|os.O_RDONLY),"rb") as f:
            a=os.fstat(f.fileno())
            assert stat.S_ISREG(a.st_mode) and a.st_size==int(fila[4]) and a.st_size<=50<<20
            assert hashlib.file_digest(f,"sha256").hexdigest()==fila[5]
            f.seek(0)
            with tarfile.open(fileobj=f,mode="r|*") as g:
                for miembro in g:
                    if miembro.name not in buscados:
                        continue
                    assert miembro.isfile() and miembro.name not in partes and 16<=miembro.size<=2<<20
                    with g.extractfile(miembro) as z:
                        bloque=z.read(1+(2<<20))
                    assert len(bloque)==miembro.size
                    partes[miembro.name]=bloque
            assert a.st_ctime_ns==os.fstat(f.fileno()).st_ctime_ns and set(partes)==buscados
        for nombre in nombres:
            yield Path(nombre).suffix,partes[prefijo+nombre]


def validar_heic(b):
    """Comprobación independiente específica del ejemplo fijado, sin decodificar."""
    def cajas(c):
        i=0
        while i<len(c):
            n,tipo=struct.unpack_from(">I4s",c,i)
            assert 8<=n<=len(c)-i
            yield tipo,c[i+8:i+n]
            i+=n
    meta,=[c for k,c in cajas(b) if k==b"meta"]
    info,=[c for k,c in cajas(meta[4:]) if k==b"iinf"]
    refs,=[c for k,c in cajas(meta[4:]) if k==b"iref"]
    assert info[0]==1 and refs[0]==0 and int.from_bytes(info[4:8],"big")==4
    fotos=set()
    for k,c in cajas(info[8:]):
        assert k==b"infe" and c[0]==2 and c[8:12]==b"hvc1"
        fotos.add(int.from_bytes(c[4:6],"big"))
    miniaturas={}
    for k,c in cajas(refs[4:]):
        assert k==b"thmb"
        origen,cantidad,destino=struct.unpack(">HHH",c)
        assert cantidad==1 and origen not in miniaturas
        miniaturas[origen]=destino
    principales=fotos-miniaturas.keys()
    assert len(fotos)==4 and len(principales)==2 and principales==set(miniaturas.values())
    print("HEIC de ejemplo. Dos imágenes principales y dos miniaturas comprobadas externamente.")


def ensayo(lanzador):
    assert __debug__ and os.getuid()!=0 and os.getpid()==1 and Path.cwd()==base
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    originales=list(medios())
    assert len(originales)==len({b for _,b in originales})==12
    validar_heic(originales[0][1])
    print("Ejemplos de libheif, Pillow y ONNX Runtime. Tres paquetes fuente verificados.",flush=True)
    with Laboratorio(lanzador) as l:
        referencia={}
        for i,(ext,b) in enumerate(originales+[originales[i] for i in (0,2,10)]):
            # Algunas firmas difieren de la extensión. Las tres últimas
            # entradas son copias byte a byte con su propia marca temporal.
            ext={0:".mov",3:".jpeg",9:"",12:".heif",13:".jfif",14:".dat"}.get(i,ext)
            nombre=hashlib.sha256(("ejemplo"+str(i)).encode()).hexdigest()[:16]+ext
            p=l.fotos/nombre
            with p.open("xb") as f:
                assert f.write(b)==len(b)
            tiempos=(1370000000398172451+i,1450000000111222030+i)
            os.utime(p,ns=tiempos)
            referencia[nombre]=(b,tiempos)
        antes=mapa(l.fotos)
        print("12 contenidos, 3 copias con tiempos propios, 15 rutas opacas.",flush=True)
        s=l.hacer("ejemplos",limite=1920)
        lineas=s.decode("utf-8").splitlines()
        for linea in lineas:
            if re.fullmatch(r"\['(?:ejemplos|lector|integridad|heic privado)', [a-zA-Z0-9 ,'_-]{1,82}\]",linea):
                print(linea)
        assert any(z.startswith("['integridad', 'COMPLETO', 15,") for z in lineas)
        assert "['heic privado', 2, 'vistas sin permiso rechazadas', 2]" in lineas
        assert mapa(l.fotos)==antes
        archivos=[p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
        assert collections.Counter(p.name for p in archivos)==collections.Counter(referencia.keys())
        assert sum("Repetidas apartadas" in p.parts for p in archivos)==3
        multiples=[p for p in archivos if p.suffix in (".mov",".heif")]
        assert len(multiples)==2 and all("Privadas" in p.parts for p in multiples)
        for p in archivos:
            b,(acceso,modificacion)=referencia[p.name]
            t=p.lstat()
            assert stat.S_ISREG(t.st_mode) and t.st_nlink==1
            assert t.st_mtime_ns==modificacion and t.st_atime_ns==acceso
            with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME),"rb") as f:
                copia=f.read()
            assert copia==b and hashlib.sha256(copia).digest()==hashlib.sha256(b).digest()
        print("EJEMPLOS_OK · 15/15 nombres, bytes, SHA-256, atime y mtime ns. Fuente íntegra.")
        print("Ensayo de formatos sin evaluación semántica, sin afirmar compatibilidad con una cámara concreta.")


if __name__=="__main__":
    ensayo(sys.argv[1])
