"""Ensayo I. La aplicación no recibe el código de este verificador."""
from ensayo import Laboratorio,mapa
from pistas import fijas,CAPTURA,CAMARA,UUID
from PIL import Image,ImageCms
from PIL.IptcImagePlugin import getiptcinfo
from pathlib import Path
import os,json,sys,stat,subprocess,io,hashlib,struct

def info(k,b):
    if k.lower().endswith(".mov"):
        r=json.loads(subprocess.check_output(["ffprobe","-v","error","-protocol_whitelist","pipe",
              "-show_entries","format_tags:stream=codec_name,width,height","-of","json","pipe:0"],input=b))
        a=r["format"]["tags"]
        assert a["com.apple.quicktime.content.identifier"]==UUID
        assert a["com.apple.quicktime.creationdate"]==CAPTURA
        assert a["com.apple.quicktime.model"]==CAMARA
        return r
    if k.lower().endswith(".dng"):
        assert b[:4]==b"II*\x00"
        n=struct.unpack_from("<H",b,8)[0]
        tags={k:(t,m,p) for k,t,m,p in struct.iter_unpack("<HHII",b[10:10+n*12])}
        assert tags[50706][2]==0x0401 and tags[262][2]==32803
        assert all(k in tags for k in (36867,36881,37521,50721,50728))
        return tags
    if k.endswith(".xmp"):
        assert b"<rdf:RDF" in b
        return b
    with Image.open(io.BytesIO(b)) as im:
        ex=im.getexif()
        gps=ex.get_ifd(34853)
        assert tuple(gps[2])==(45,12,7) and tuple(gps[4])==(42,2,1) and ex[274]==6
        assert ex[272]==CAMARA and ex.get_ifd(34665)[36881]=="+02:30"
        assert ex.get_ifd(34665)[37521]=="12345" and ex.get_ifd(34665)[37500]
        iptc=getiptcinfo(im)
        assert iptc[(2,5)]==b"Sintesis"
        assert im.info["xmp"]
        assert ImageCms.getProfileName(ImageCms.ImageCmsProfile(io.BytesIO(im.info["icc_profile"]))).strip()
        return (hashlib.sha256(im.tobytes()).digest(),im.info["exif"],iptc,im.info["xmp"],im.info["icc_profile"])

def run(lanzador):
    with Laboratorio(lanzador) as l:
        casos=fijas()
        antes={k:info(k,b) for k,b in casos.items()}
        assert antes["a.jpg"][0]==antes["otro-exif.jpg"][0] and antes["a.jpg"][1]!=antes["otro-exif.jpg"][1]
        assert casos["a.jpg"]==casos["b.JpEg"]
        for i,(k,b) in enumerate(casos.items()):
            p=l.fotos/k
            p.write_bytes(b)
            p.chmod(0o751 if k=="a.jpg" else 0o600)
            os.setxattr(p,"user.laboratorio",b"atributo"+bytes([i]))
            os.utime(p,ns=(1082020202123456789+i,1525353535987654321+i))
        a=mapa(l.fotos)
        print(l.hacer("metadatos").decode(),end="")
        assert a==mapa(l.fotos)
        salidas={p.name:p for p in l.salida.rglob("*") if p.is_file() and p.suffix!=".jsonl"}
        assert set(salidas)==set(casos)
        assert salidas["prueba.xmp"].parent==salidas["prueba.DNG"].parent==salidas["prueba.jpeg"].parent
        assert sum("Repetidas apartadas" in p.parts for p in salidas.values())==1
        for k,p in salidas.items():
            v=p.stat()
            u=(l.fotos/k).stat()
            assert u.st_mtime_ns==v.st_mtime_ns and u.st_atime_ns==v.st_atime_ns
            assert not v.st_mode&0o7177 and v.st_nlink==1 and v.st_ino!=u.st_ino
            assert os.getxattr(p,"user.laboratorio")==os.getxattr(l.fotos/k,"user.laboratorio")
            with os.fdopen(os.open(p,os.O_NOATIME|os.O_RDONLY),"rb") as f:
                de=f.read()
            assert de==casos[k] and hashlib.sha256(de).digest()==hashlib.sha256(casos[k]).digest()
            assert antes[k]==info(k,de)
        print("I · 7/7 bytes, SHA-256, metadatos, mtime y atime ns y xattr comprobados externamente.")
        print("JPEG con los mismos píxeles y EXIF diferente separado. DNG, JPEG y XMP juntos.")
        print("Solo se recortan permisos no seguros. Creación y ctime verificados como diferencias.")
if __name__=="__main__":
    run(sys.argv[1])
