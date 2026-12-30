"""Crea contenedores sintéticos de prueba, sin acceso a fotos o vídeos ajenos."""
from pathlib import Path
import tempfile,hashlib,struct,io,os,subprocess,sys,stat,secrets,math
from PIL import Image,ImageDraw,ImageCms,TiffImagePlugin
from caso_b import foto
UUID="462d3759-4376-4603-bb41-700378688911"
EPOCA="2007:08:09 10:11:12"
CAPTURA="2007-08-09T10:11:12.12345+02:30"
CAMARA="Camara de laboratorio"
def ffmpeg(args,formato,tiempo=60):
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        p=Path(d)/("sintetico."+formato)
        subprocess.run(["ffmpeg","-v","error","-nostdin","-filter_threads","1"]+list(args)+["-threads","1",str(p)],check=True,timeout=tiempo)
        return p.read_bytes()
def video(formato="mov",codec="libx264",filtro="testsrc2",tam="384x256",rate=12,seg=1.5,mas=(),tiempo=60):
    args=["-f","lavfi","-i",filtro+"=size="+tam+":rate="+str(rate),"-t",str(seg),"-an","-c:v",codec]
    if codec=="libx265":
        args+=["-x265-params","pools=none:frame-threads=1:log-level=error","-preset","ultrafast"]
    if codec in ("libx264","libx265","mpeg4"):
        args+=["-pix_fmt","yuv420p"]
    if formato=="mov":
        args+=["-movflags","use_metadata_tags","-metadata","creation_time=2007-08-09T07:41:12Z",
             "-metadata","com.apple.quicktime.content.identifier="+UUID,
             "-metadata","com.apple.quicktime.model="+CAMARA,
             "-metadata","com.apple.quicktime.creationdate="+CAPTURA]
    args+=list(mas)
    return ffmpeg(args,formato,tiempo)
def a32(x):
    return struct.pack(">I",x)
def a16(x):
    return struct.pack(">H",x)
def caja(k,*contenido):
    b=b"".join(contenido)
    return a32(8+len(b))+k.encode("ascii")+b
def box(k,*contenido,ver=0):
    return caja(k,a32(ver<<24),*contenido)
def contenedor(data,k):
    n=data.index(k)-4
    tam=int.from_bytes(data[n:n+4],"big")
    assert n>=0 and 8<=tam<=len(data)-n
    return data[n:n+tam]
def xmp(dato=""):
    return ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
       '<rdf:Description xmlns:apple-fi="http://ns.apple.com/faceinterfaces/1.0/" xmlns:GCamera="http://ns.google.com/photos/1.0/camera/" '+
       dato+'/></rdf:RDF></x:xmpmeta>').encode()
def heic():
    # ISO BMFF de dos ítems. Imagen HEVC individual e identificador XMP vinculado.
    v=video("mp4","libx265",tam="320x240",rate=1,seg=1,mas=("-tag:v","hvc1","-frames:v","1"))
    datos=contenedor(v,b"mdat")[8:]
    hvcc=contenedor(v,b"hvcC")
    x=xmp('apple-fi:ContentIdentifier="'+UUID+'"')
    ft=caja("ftyp",b"heic",a32(0),b"mif1heic")
    h=box("hdlr",a32(0),b"pict",a32(0)*3,b"PenguinFrameSorter\x00")
    pitm=box("pitm",a16(1))
    iinf=box("iinf",a16(2),box("infe",a16(1),a16(0),b"hvc1\x00",ver=2),
             box("infe",a16(2),a16(0),b"mime\x00application/rdf+xml\x00\x00",ver=2))
    ipco=caja("ipco",box("ispe",a32(320),a32(240)),hvcc,box("pixi",b"\x03\x08\x08\x08"))
    ipma=box("ipma",a32(1),a16(1),b"\x03\x01\x82\x03")
    iprp=caja("iprp",ipco,ipma)
    iref=box("iref",caja("cdsc",a16(2),a16(1),a16(1)))
    def meta(inicio):
        pos=box("iloc",b"\x44\x00",a16(2),
           a16(1),a16(0),a16(1),a32(inicio),a32(len(datos)),
           a16(2),a16(0),a16(1),a32(inicio+len(datos)),a32(len(x)))
        return box("meta",h,pitm,pos,iinf,iref,iprp)
    return ft+meta(len(ft)+len(meta(0))+8)+caja("mdat",datos,x)
def bloque_jpeg(n,d):
    return bytes([255,n])+a16(2+len(d))+d
def jpeg(fecha=EPOCA,mov=False,anexo=b""):
    im=Image.open(io.BytesIO(foto("JPEG")))
    ex=Image.Exif()
    ex[271]="Prueba"
    ex[272]=CAMARA
    ex[274]=6
    ex[34665]={36867:fecha,36881:"+02:30",37521:"12345",37500:b"notas internas ficticias"}
    R=TiffImagePlugin.IFDRational
    ex[34853]={1:"N",2:(R(45),R(12),R(7)),3:"W",4:(R(42),R(2),R(1))}
    icc=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    f=io.BytesIO()
    im.save(f,"JPEG",quality=95,exif=ex,icc_profile=icc)
    b=f.getvalue()
    xml=b"http://ns.adobe.com/xap/1.0/\x00"+xmp('GCamera:MotionPhoto="1"' if mov else "")
    iptc=b"\x1c\x02\x05"+a16(8)+b"Sintesis"
    app13=b"Photoshop 3.0\x008BIM\x04\x04\x00\x00"+a32(len(iptc))+iptc+b"\x00"
    return b[:2]+bloque_jpeg(225,xml)+bloque_jpeg(237,app13)+b[2:]+anexo

def dng():
    """DNG sin compresión, matriz de Bayer RGGB, 16 bits, etiquetas TIFF escritas de forma explícita."""
    w,h=384,256
    bruto=bytearray()
    for y in range(h):
        for x in range(w):
            valor=[(.14+.8*x/w),(.12+.72*y/h),(.11+.68*(w-x)/w)][x%2+y%2]
            bruto.extend(struct.pack("<H",int(valor*61000)))
    etiquetas={}
    def poner(n,t,datos):
        if t==2:
            b=datos.encode("ascii")+b"\0"
            cant=len(b)
        else:
            if not isinstance(datos,(list,tuple)):
                datos=[datos]
            fmt={1:"B",3:"H",4:"I",5:"I",10:"i"}[t]
            b=struct.pack("<"+fmt*len(datos),*datos)
            cant=len(datos)//(2 if t in (5,10) else 1)
        etiquetas[n]=(t,cant,b)
    for n,t,v in [
        (254,4,0),(256,4,w),(257,4,h),(258,3,16),(259,3,1),(262,3,32803),(271,2,"Prueba"),
        (272,2,CAMARA),(273,4,0),(274,3,1),(277,3,1),(278,4,h),(279,4,len(bruto)),(284,3,1),
        (306,2,EPOCA),(33421,3,[2,2]),(33422,1,[0,1,1,2]),(36867,2,EPOCA),(36881,2,"+02:30"),(37521,2,"12345"),
        (50706,1,[1,4,0,0]),(50707,1,[1,1,0,0]),(50708,2,CAMARA),(50710,1,[0,1,2]),(50711,3,1),
        (50713,3,[1,1]),(50714,3,0),(50717,4,65535),(50718,5,[1,1,1,1]),(50719,4,[0,0]),(50720,4,[w,h]),
        (50721,10,[10000,10000,0,1,0,1,0,1,10000,10000,0,1,0,1,0,1,10000,10000]),
        (50728,5,[1,1,1,1,1,1]),(50778,3,21),(50829,4,[0,0,h,w])]:
        poner(n,t,v)
    def catalogo():
        inicio=b"II*\x00\x08\x00\x00\x00"+struct.pack("<H",len(etiquetas))
        pos=len(inicio)+len(etiquetas)*12+4
        tabla=b""
        extra=b""
        for k,(tipo,n,b) in sorted(etiquetas.items()):
            tabla+=struct.pack("<HHI",k,tipo,n)
            if len(b)<=4:
                tabla+=b.ljust(4,b"\x00")
            else:
                tabla+=struct.pack("<I",pos+len(extra))
                extra+=b+b"\x00"*(len(b)%2)
        return inicio+tabla+b"\x00"*4+extra
    poner(273,4,len(catalogo()))
    return catalogo()+bruto

def imagen(formato,animada=False):
    im=Image.open(io.BytesIO(foto("JPEG")))
    b=io.BytesIO()
    otros={}
    if animada:
        f=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        otros=dict(save_all=True,append_images=[f,im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)],duration=210)
    im.save(b,formato,**otros)
    return b.getvalue()

def fijas():
    p=jpeg()
    return {"a.jpg":p,"b.JpEg":p,"otro-exif.jpg":p.replace(EPOCA.encode(),b"2012:01:03 05:06:07"),"prueba.DNG":dng(),
      "prueba.xmp":xmp(),"prueba.jpeg":p[:2]+bloque_jpeg(254,b"Derivada")+p[2:],"película.MOV":video()}
def prueba():
    from formatos import detectar
    import decodificar as dec
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        for nombre,f in [("prueba.heic",heic),("prueba.dng",dng),("foto.jpeg",jpeg),
              ("juego.jxl",lambda:ffmpeg(["-f","lavfi","-i","testsrc2=size=480x320:rate=1","-frames:v","1","-c:v","libjxl"],"jxl")),
              ("video.mov",video)]:
            p=Path(d)/nombre
            p.write_bytes(f())
            with p.open("rb") as stream:
                fd=stream.fileno()
                tipo,fmt,_=detectar(fd,nombre)
                try:
                    im,m=next(dec.fotogramas(fd,dict(formato=fmt,tipo=tipo,lado=384,accion="vista")))
                    print(fmt,im.size,{k:v for k,v in m.items() if k not in ("dispositivo","vinculo","fecha")},
                          "Fecha exacta",m.get("fecha")==CAPTURA,"Vínculo",m.get("vinculo")==UUID,flush=True)
                except BaseException as e:
                    import inspector
                    inspector.incidencia(e)
if __name__=="__main__":
    prueba()
