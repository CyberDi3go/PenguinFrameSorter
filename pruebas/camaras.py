"""E e I · Muestras de compatibilidad de Exiv2 y ExifTool, solo en el laboratorio.

Only fixed upstream fixtures from two separately authenticated source archives.
Do not install packages, unpack the tree, run upstream scripts, collect extra
pictures or put any of the test media in a release or Git history.
"""
from pathlib import Path
import ast,collections,datetime,hashlib,os,re,stat,struct,sys,tarfile,tempfile
from ensayo import Laboratorio,mapa

base=Path(__file__).resolve().parents[1]
conjuntos={
    "exiv2":("exiv2-0.28.5/test/data/",
             ("2021-02-13-1929.heic","IMG_3578.heic","heic.heic","Stonehenge.heic",
              "avif.avif","avif_exif_xmp.avif","avif_metadata2.avif",
              "sample_640x360.mov","small_video.mp4","IMG_1361.dng")),
    "libimage-exiftool-perl":("Image-ExifTool-13.25/t/images/",
              ("DNG.dng","FujiFilm.raf","Panasonic.rw2","Nikon.nef","CanonRaw.cr2","CanonRaw.cr3",
               "Minolta.mrw","KyoceraRaw.raw","QuickTime.mov","QuickTime.heic","M2TS.mts")),
}
directorio=base/"build/camaras"

def referencias():
    sys.path.insert(0,str(base/"util"))
    from fuentes import fuentes
    tabla=[s.split("\t") for s in (base/"terceros/camaras.tsv").read_text().splitlines()[1:]]
    assert len(tabla)==len(conjuntos) and [r[0] for r in tabla]==list(conjuntos)
    assert directorio.resolve()==directorio and directorio.is_dir()
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        registro=Path(d)/"registro.tsv"
        with registro.open("x") as f:
            print("Paquete\t.\t.\tOriginal\tVersión\tRama",file=f)
            for k,ver,rama,n,t,h,url in tabla:
                assert rama=="trixie" and url.startswith("https://deb.debian.org/debian/pool/main/")
                print(k,"","",k,ver,rama,sep="\t",file=f)
        filas=[list(map(str,f)) for f in fuentes(registro) if f[3].endswith(".orig.tar.xz")]
        assert filas==tabla
    return tabla

def originales():
    for k,_,_,n,t,h,_ in referencias():
        prefijo,nombres=conjuntos[k]
        busca={prefijo+f for f in nombres}
        partes={}
        assert Path(n).name==n and n.startswith(k+"_")
        p=directorio/n
        with os.fdopen(os.open(p,os.O_NOFOLLOW|os.O_RDONLY|os.O_NONBLOCK),"rb") as f:
            a=os.fstat(f.fileno())
            assert stat.S_ISREG(a.st_mode) and a.st_size==int(t) and a.st_size<=40<<20
            assert hashlib.file_digest(f,"sha256").hexdigest()==h
            f.seek(0)
            with tarfile.open(fileobj=f,mode="r|*") as t:
                for m in t:
                    if m.name not in busca:
                        continue
                    assert m.name not in partes and m.isfile() and 0<m.size<2<<20 and not m.issparse()
                    with t.extractfile(m) as fp:
                        partes[m.name]=fp.read(m.size+1)
                    assert len(partes[m.name])==m.size
        assert partes.keys()==busca
        for nombre in nombres:
            yield Path(nombre).suffix.lower(),partes[prefijo+nombre]

def campos(b):
    # Independent TIFF directory walk for the known EXIF-bearing HEIF samples.
    # No image library. Only collect required fields. Do not retain coordinates.
    posiciones=[m.end() for m in re.finditer(rb'Exif\x00\x00(?=II\x2a\x00|MM\x00\x2a)',b)]
    if not posiciones:
        posiciones=[m.start() for m in re.finditer(rb'(?<=\x00\x00\x00\x00)(?:II\x2a\x00|MM\x00\x2a)',b)]
    if len(posiciones)!=1:
        return
    datos=memoryview(b)[posiciones[0]:]
    orden="<" if datos[0]==73 else ">"
    def u32(p):
        return struct.unpack_from(orden+"I",datos,p)[0]
    def u16(p):
        return struct.unpack_from(orden+"H",datos,p)[0]
    def directorio_tiff(p):
        n=u16(p)
        assert 0<n<=512 and p+2+n*12<=len(datos)
        return {u16(i):i for i in range(p+2,p+2+n*12,12)}
    principal=directorio_tiff(u32(4))
    if 34665 not in principal:
        return
    camara=directorio_tiff(u32(principal[34665]+8))
    def ascii_exif(k):
        i=camara.get(k,principal.get(k))
        if i is None or u16(i+2)!=2:
            return ""
        n=u32(i+4)
        assert n<=256
        p=u32(i+8) if n>4 else i+8
        assert p+n<=len(datos)
        return bytes(datos[p:p+n]).rstrip(b"\0").decode("ascii").strip()
    clave=36867 if ascii_exif(36867) else 36868
    original=ascii_exif(clave)
    if not original:
        return
    hora=datetime.datetime.strptime(original,"%Y:%m:%d %H:%M:%S").isoformat()
    fraccion=ascii_exif(37521 if clave==36867 else 37522)
    if fraccion.isdigit():
        hora+="."+fraccion
    hora+=ascii_exif(36881 if clave==36867 else 36882) or ascii_exif(36880)
    orientacion=u16(principal[274]+8) if 274 in principal else 1
    modelo=ascii_exif(272) or ascii_exif(271)
    return (hora,orientacion,modelo,34853 in principal)

def preparar():
    originales_ejemplo=list(originales())
    assert len(originales_ejemplo)==21 and len(set(b for _,b in originales_ejemplo))==21
    referencias_meta={}
    for i,(_,b) in enumerate(originales_ejemplo[:7]):
        referencia=campos(b)
        if referencia:
            referencias_meta[i]=referencia
    print("Referencias EXIF con modelo o fabricante",sum(bool(r[2]) for r in referencias_meta.values()),
          "sin autenticar la cámara ni publicar identificadores.")
    print("Paquetes y muestras verificados",2,len(originales_ejemplo),
          "referencias EXIF independientes",len(referencias_meta),flush=True)
    # A disposable salted check in tmpfs lets the UI client verify metadata
    # without receiving another input capability. The value is never logged.
    entradas={}
    for i,j in enumerate([*range(21),1,7,14]):
        ext,b=originales_ejemplo[j]
        if i>=21:
            ext=(".jpg",".png",".cr2")[i-21]
        clave=os.urandom(16)
        sello="0"
        if j in referencias_meta:
            sello=hashlib.sha256(clave+repr(referencias_meta[j]).encode()).hexdigest()
        nombre=f"{i:02d}-{clave.hex()}-{sello}"+ext
        entradas[nombre]=(b,(1110000000100000000+i,1230000000100000000+i))
    return entradas,len(referencias_meta)+int(1 in referencias_meta)

def prueba(lanzador):
    if not __debug__:
        raise SystemExit("Active las comprobaciones")
    entradas,nmeta=preparar()
    assert nmeta>=4 and len(entradas)==24
    with Laboratorio(lanzador) as l:
        for nombre,(b,tiempos) in entradas.items():
            p=l.fotos/nombre
            with p.open("xb") as f:
                assert f.write(b)==len(b)
            os.utime(p,ns=tiempos)
        antes=mapa(l.fotos)
        print("21 contenidos y tres repeticiones. 24 nombres opacos. Sin conservar imágenes de ensayo.",flush=True)
        salida=l.hacer("camaras",limite=1850)
        registros=[]
        for linea in salida.decode("utf-8").splitlines():
            if re.fullmatch(r"\['(?:camaras|lector|campos|copia|raw)', [a-zA-Z0-9 ,'_-]{1,124}\]",linea):
                registros.append(ast.literal_eval(linea))
                print(linea)
        assert [x[1:] for x in registros if x[0]=="campos"]==[[nmeta,0]]
        assert sum(x[-1] for x in registros if x[0]=="raw")==10
        assert sum(x[-1] for x in registros if x[0]=="lector")==24
        assert any(x[:3]==["copia","COMPLETO",24] for x in registros)
        assert mapa(l.fotos)==antes
        archivos=[p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
        assert collections.Counter(p.name for p in archivos)==collections.Counter(entradas.keys())
        assert sum("Repetidas apartadas" in p.parts for p in archivos)==3
        assert sum("Privadas" in p.parts for p in archivos)==next(x[4] for x in registros if x[0]=="camaras")
        for p in archivos:
            b,(acceso,modificacion)=entradas[p.name]
            t=p.lstat()
            assert stat.S_ISREG(t.st_mode) and t.st_nlink==1 and (t.st_mode&0o177)==0
            assert t.st_mtime_ns==modificacion and t.st_atime_ns==acceso
            with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME),"rb") as f:
                copia=f.read()
            assert copia==b and hashlib.sha256(copia).digest()==hashlib.sha256(b).digest()
        print("CAMARAS_OK · 24/24 rutas, nombres, bytes, SHA-256, atime y mtime ns. Fuente íntegra.")
        print("Incluye pequeñas muestras de metadatos. No acredita revelado de RAW completos ni compatibilidad general.")

if __name__=="__main__":
    prueba(sys.argv[1])
