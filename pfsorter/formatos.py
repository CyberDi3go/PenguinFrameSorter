"""Detección acotada de contenedores. Una firma nunca equivale a una decodificación."""
import os
import re

IMAGENES=set("jpg jpeg jpe jfif mpo png apng heic heif hif avif webp gif bmp tif tiff jxl".split())
RAW=set("raw dng cr2 cr3 nef nrw arw raf orf rw2 pef srw x3f sr2 srf mef mrw rwl".split())
VIDEOS=set("mov mp4 m4v mkv avi webm 3gp 3g2 mpeg mpg mpe mts m2ts ts hevc h264 h265 flv ogv asf wmv".split())
AUX={"aae","xmp","json"}
DOCUMENTOS=set(("doc docx odt odf pdf txt rtf xls xlsx ods csv ppt pptx odp zip tar rar gz bz2 "
    "7z odg html htm css xml psd svg eps sql db sqlite sqlite3 log pem key kdbx exe "
    "sh py js tsx cpp c h tex md epub epub3 ini conf cfg iso img apk deb rpm torrent "
    "mp3 flac aac m4a ogg wav opus wma srt ass vtt bak part desktop").split())

def extension(p):
    return p.rsplit("/",1)[-1].rpartition(".")[2].lower() if "." in p.rsplit("/",1)[-1] else ""

def detectar(fd,p):
    x=extension(p)
    a=os.pread(fd,8192,0)
    if not a:
        return "error","vacio","VACIO"
    if a.startswith(b"\xff\xd8\xff"):
        return "foto","jpeg",""
    if a.startswith(b"\x89PNG\r\n\x1a\n"):
        return "foto","apng" if b"acTL" in a else "png",""
    if a[:6] in (b"GIF87a",b"GIF89a"):
        return "foto","gif",""
    if a[:4]==b"RIFF":
        if a[8:12]==b"WEBP":
            return "foto","webp",""
        if a[8:12]==b"AVI ":
            return "video","avi",""
    if a.startswith(b"BM") and len(a)>=26:
        return "foto","bmp",""
    if a.startswith((b"\xff\x0a", b"\0\0\0\x0cJXL \r\n\x87\n")):
        return "foto","jxl",""
    if a.startswith((b"FUJIFILMCCD-RAW",b"IIRO",b"IIRS",b"MMOR",b"IIU\0",b"FOVb")):
        return "foto","raw",""
    if a[:4] in (b"II*\0",b"MM\0*",b"II+\0",b"MM\0+"):
        if x in RAW or a[8:10]==b"CR" or _dng(a):
            return "foto","raw",""
        return "foto","tiff",""
    if a[4:8]==b"ftyp":
        marcas=a[8:max(12,min(96,int.from_bytes(a[:4],"big")))]
        if marcas[:4]==b"crx ":
            return "foto","raw",""
        if marcas[:4] in (b"avif",b"avis"):
            return "foto","avif",""
        if marcas[:4] in (b"heif",b"heic",b"heix",b"hevc",b"hevx",b"mif1",b"msf1",b"heim",b"heis"):
            return "foto","heic",""
        if marcas[:4] not in (b"M4A ",b"M4B "):
            return "video","mov" if marcas[:4]==b"qt  " else "mp4",""
    if a[:4]==b"\x1aE\xdf\xa3":
        return "video","webm" if b"webm" in a[:96] else "mkv",""
    if a[4:8] in (b"moov",b"wide",b"mdat",b"free") or a[:4] in (b"\0\0\1\xba",b"\0\0\1\xb3") or a[:3]==b"FLV":
        return "video","video",""
    if len(a)>420 and (a[0]==a[188]==a[376]==71 or a[4]==a[196]==a[388]==71):
        return "video","ts",""
    if x in IMAGENES|RAW|VIDEOS:
        return "foto" if x not in VIDEOS else "video", "raw" if x in RAW else "incierto","DESCONOCIDO"
    return "omitido","otro","NO_MEDIO"

def _dng(a):
    orden="little" if a[:2]==b"II" else "big"
    inicio=int.from_bytes(a[4:8],orden)
    if inicio<8 or inicio>len(a)-2:
        return False
    n=min(int.from_bytes(a[inicio:inicio+2],orden),512)
    return any(int.from_bytes(a[i:i+2],orden)==50706 for i in range(inicio+2,inicio+2+12*n,12))

UUID=re.compile(rb"(?i)\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b")
def rasgos(fd):
    cab=os.pread(fd,2<<20,0)
    # No se confunde cualquier UUID del archivo con el identificador de Apple.
    mov=any(f in cab for f in (b'GCamera:MotionPhoto="1"',b'GCamera:MicroVideo="1"',b'Camera:MotionPhoto="1"'))
    if not mov:
        tam=os.fstat(fd).st_size
        mov=b"MotionPhoto_Data" in os.pread(fd,min(tam,4<<20),max(0,tam-(4<<20)))
    u=None
    for marca in (b"Apple iOS\x00",b"apple-fi:ContentIdentifier",b"ContentIdentifier="):
        i=cab.find(marca)
        if i>=0:
            encontrado=UUID.search(cab[i:i+(16000 if marca.startswith(b"Apple") else 100)])
            if encontrado:
                u=encontrado.group().decode("ascii").lower()
                break
    return {"movimiento":mov,"vinculo":u}


def rango_movimiento(fd):
    """Desplazamiento dentro del MISMO archivo. No resuelve URIs ni crea derivados."""
    tam=os.fstat(fd).st_size
    if tam<48:
        return None
    cab=os.pread(fd,min(tam,2<<20),0)
    # MicroVideoOffset y Container:Item indican bytes contados desde el final.
    candidatos=[]
    for pat in (rb'(?:GCamera|Camera):MicroVideoOffset\s*=\s*["\x27](\d{1,15})',
                rb'Item:Length\s*=\s*["\x27](\d{1,15})'):
        for m in re.finditer(pat,cab):
            if len(candidatos)>=16:
                break
            b=int(m[1])
            if 32<=b<tam:
                candidatos.append((tam-b,b))
    # SEF de Samsung o JPEG con MP4 directamente después de EOI.
    ventana=min(tam,32<<20)
    cola=os.pread(fd,ventana,tam-ventana)
    for m in re.finditer(b"MotionPhoto_Data|\xff\xd9",cola):
        p=m.end()
        if cola[p+4:p+8]==b"ftyp":
            candidatos.append((tam-ventana+p,0))
            break
    for p,n in candidatos:
        marca=os.pread(fd,16,p)
        if (len(marca)==16 and marca[4:8]==b"ftyp" and 16<=int.from_bytes(marca[:4],"big")<=4096
            and marca[8:12] in (b"isom",b"iso2",b"mp41",b"mp42",b"avc1",b"qt  ",b"3gp4",b"hevc")):
            return (p,n)
    return None
