#!/usr/bin/python3
"""E / I · Un negativo completo y tres AVI libres de audio. Solo datos del banco.

English · Verify the three Debian packages with the signed index, then check
the four fixed members independently. No arbitrary paths, package installation,
upstream code, sample redistribution or biometric identification. Only counts
and public codec/format information may reach the evidence file.
"""
from pathlib import Path
import ast,hashlib,os,re,stat,subprocess,sys,tarfile,tempfile
from ensayo import Laboratorio,mapa,no_acceso

base=Path(__file__).resolve().parents[1]
sello="2c7bbd7be369075dfd0a454ff2ca2eb00bfe5c1373a66b3dc669149945b999b9"
orden=("mrpt-common","opencv-doc","opencv-doc","rawtran-doc")
video=(("ffv1",320,240,2,10),("cinepak",320,240,29.600148,68),("msmpeg4v3",768,576,79.5,795))


def archivos():
    sys.path.insert(0,str(base/"util"))
    from procedencia import indice,bloquear,comprobar,archivo
    fichas=(base/"terceros/movimiento.tsv").read_bytes()
    assert hashlib.sha256(fichas).hexdigest()==sello
    filas=[s.split("\t") for s in fichas.decode("ascii").splitlines()[1:]]
    assert tuple(k for k,_,_,_ in filas)==orden and len({h for _,h,_,_ in filas})==4
    paquetes=indice(False,set(orden))
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        tabla=Path(d)/"indice.tsv"
        bloquear([paquetes[k] for k in sorted(paquetes)],tabla)
        assert tabla.read_bytes()==(base/"terceros/movimiento-debian.tsv").read_bytes()
    material={}
    for k,p in sorted(paquetes.items()):
        assert archivo(p)==archivo(p).resolve() and comprobar(p)
        busca={n:(h,int(t)) for clave,h,t,n in filas if clave==k}
        with subprocess.Popen(["dpkg-deb","--fsys-tarfile",archivo(p)],stdout=subprocess.PIPE) as pr:
            with tarfile.open(fileobj=pr.stdout,mode="r|") as t:
                for m in t:
                    n=str(Path(m.name))
                    if n not in busca:
                        continue
                    h,tam=busca[n]
                    assert m.isfile() and not m.issparse() and m.size==tam<=10<<20 and h not in material
                    with t.extractfile(m) as f:
                        b=f.read(tam+1)
                    assert len(b)==tam and hashlib.sha256(b).hexdigest()==h
                    material[h]=b
            pr.stdout.read()
            assert pr.wait()==0
    assert len(material)==4
    return [material[h] for _,h,_,_ in filas]


def independiente(medios):
    # The independent decoder receives one pipe. No filename or network
    # protocol is enabled. Discard its diagnostic stream and all tag strings.
    for b,(codec,w,h,d,n) in zip(medios[:3],video,strict=True):
        assert b[:4]==b"RIFF" and b[8:12]==b"AVI " and b"auds" not in b[:4096]
        r=subprocess.run(["/usr/bin/ffprobe","-loglevel","error","-count_frames","-show_entries",
                          "stream=width,height,duration,codec_name,nb_read_frames","-of","csv=p=0",
                          "-protocol_whitelist","pipe","pipe:0"],input=b,
                         env={"HOME":"/inexistente","LC_ALL":"C"},stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL,timeout=90,check=True)
        s=r.stdout.decode("ascii").strip()
        assert re.fullmatch(r"[a-z0-9]+,[0-9]+,[0-9]+,[.0-9]+,[0-9]+",s)
        assert s==f"{codec},{w},{h},{d:.6f},{n}"
        r=subprocess.run(["/usr/bin/ffmpeg","-v","error","-nostdin","-threads","1",
                          "-protocol_whitelist","pipe","-i","pipe:0","-map","0:v:0","-an","-sn","-dn",
                          "-f","framehash","-hash","sha256","pipe:1"],input=b,
                         env={"HOME":"/inexistente","LC_ALL":"C"},stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL,timeout=140,check=True)
        hashes=[v.rsplit(b",",1)[-1].strip() for v in r.stdout.splitlines() if v and not v.startswith(b"#")]
        assert len(hashes)==n and all(re.fullmatch(b"[a-f0-9]{64}",v) for v in hashes)
        # One upstream AVI deliberately repeats exactly the same picture.
        assert len(set(hashes))==(1 if codec=="ffv1" else n)
        print("ffprobe",codec,w,h,n,"fotogramas",len(set(hashes)),"distintos",flush=True)
    b=medios[3]
    assert b[:4]==b"II*\0" and b[8:10]==b"CR"
    from PIL import Image
    ex=Image.Exif()
    ex.load(b)
    assert ex.get(272) and ex.get(306) and ex.get(274)==1
    assert ex[256]==1728 and ex[257]==1152


def verificar(l,entradas,antes):
    assert mapa(l.fotos)==antes
    archivos=[p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
    assert len(archivos)==6 and set(entradas)=={p.name for p in archivos}
    assert sum("Repetidas apartadas" in p.parts for p in archivos)==2
    assert all("Privadas" in p.parts for p in archivos if p.name[0] in "0124")
    identidades={(r[4],r[3]) for r in antes.values()}
    for p in archivos:
        b,tiempos=entradas[p.name]
        t=p.lstat()
        assert stat.S_ISREG(t.st_mode) and not t.st_mode&0o7177 and t.st_nlink==1
        assert (t.st_dev,t.st_ino) not in identidades
        identidades.add((t.st_dev,t.st_ino))
        assert (t.st_atime_ns,t.st_mtime_ns)==tiempos and t.st_size==len(b)
        with os.fdopen(os.open(p,os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY),"rb") as f:
            copia=f.read(len(b)+1)
        assert copia==b and hashlib.sha256(copia).digest()==hashlib.sha256(b).digest()


def prueba(lanzador):
    if (not __debug__ or os.getuid()==0 or os.getpid()!=1
            or len(Path("/proc/net/dev").read_text().splitlines())!=3):
        raise SystemExit("Requiere el banco aislado, sin red")
    medios=archivos()
    independiente(medios)
    with Laboratorio(lanzador) as l:
        excluida=l.fotos/"Fuera"
        excluida.mkdir()
        (excluida/"negativo.CR2").write_bytes(medios[3])
        entradas={}
        for i,(j,ext) in enumerate(((0,".AvI"),(1,".avi"),(2,".AVI"),(3,".cR2"),(2,".jpg"),(3,""))):
            p=l.fotos/(str(i)+"-"+os.urandom(8).hex()+ext)
            b=medios[j]
            tiempos=(1220000000000000011+i,1250000000000000022+i)
            entradas[p.name]=(b,tiempos)
            with p.open("xb") as f:
                assert f.write(b)==len(b)
            os.utime(p,ns=tiempos)
        antes=mapa(l.fotos)
        with no_acceso([excluida]):
            salida=l.hacer("movimiento",limite=1800)
        registros=[]
        for linea in salida.decode("utf-8").splitlines():
            if re.fullmatch(r"\['(?:avi|negativo|comprobadas)', [a-zA-Z0-9 ,'_-]{1,95}\]",linea):
                registros.append(ast.literal_eval(linea))
        for r in sorted(registros):
            print(*r)
        assert len(registros)==5 and ["comprobadas",6,4,2,0] in registros
        verificar(l,entradas,antes)
        print("MOVIMIENTO_OK · RAW completo, tres AVI, dos repeticiones y una exclusión.")
        print("6/6 nombres, tamaños, bytes, SHA-256, atime y mtime ns. Orígenes intactos.")


if __name__=="__main__":
    prueba(sys.argv[1])
