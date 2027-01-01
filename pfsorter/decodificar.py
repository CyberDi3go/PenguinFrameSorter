"""Se ejecuta en un hijo desechable por elemento. No recibe rutas ni acceso al catálogo."""
import ctypes as C
import io
import os
import re
import warnings
import math
import _strptime
import time
from PIL import Image,ImageOps,ImageCms,ImageFile
from base import cerrar,huella,estable,comprobar,enviar,limitar_mb,Fallo,vigencia,codigo,detalle_prueba
from formatos import rasgos,UUID,rango_movimiento

Image.MAX_IMAGE_PIXELS=120_000_000
ImageFile.LOAD_TRUNCATED_IMAGES=False
warnings.simplefilter("ignore")
P,I,Z,S=C.c_void_p,C.c_int,C.c_size_t,C.c_char_p
D=C.c_double
U=C.c_uint32

def firma(lib,nombre,out,*args):
    f=getattr(lib,nombre)
    f.argtypes=list(args)
    f.restype=out
    return f

class Ficha(C.Structure):
    _fields_=[(s,I) for s in ("w","h","sw","sh","rotacion","hdr")]+[
        ("duracion",D),("instante",D),("fps",D),("fecha",C.c_char*80),
        ("modelo",C.c_char*128),("codigo",C.c_char*80),("vinculo",C.c_char*96),
        ("decodificador",C.c_char*80)]

vlib=C.CDLL(os.environ.get("PFSORTER_NATIVE","/lib")+"/video.so")
_v=firma(vlib,"pf_fotograma_v2",I,I,D,I,P,Z,P,Z,C.c_int64,C.c_int64)

def dimensiones(w,h):
    comprobar(0<w<=64000 and 0<h<=64000 and w*h<=Image.MAX_IMAGE_PIXELS,"LIMITE")

def limpio(v,n=120):
    if isinstance(v,bytes):
        v=v.decode("utf-8","replace")
    if not isinstance(v,str):
        return ""
    return "".join(c for c in v if c.isprintable()).strip()[:n]

def fecha(v):
    s=limpio(v,70)
    m=re.fullmatch(r"((?:18|19|20|21)\d\d)[:-](\d\d)[:-](\d\d)[T ](\d\d:\d\d:\d\d)([.,]\d{1,15})?(Z|[+-]\d\d:?\d\d)?",s)
    if not m:
        return ""
    zona=m[6]
    if zona and zona!="Z":
        hh,mm=int(zona[1:3]),int(zona[-2:])
        if hh>14 or mm>=60 or (hh==14 and mm):
            return ""
    r="-".join((m[1],m[2],m[3]))+"T"+m[4]
    try:
        time.strptime(r,"%Y-%m-%dT%H:%M:%S")
    except (ValueError,OverflowError):
        return ""
    return r+(m[5] or "")+(m[6] or "")

def video(fd,t,lado,rango=(0,0)):
    comprobar(type(lado) is int and 32<=lado<=3072 and math.isfinite(t),"LIMITE")
    f=Ficha()
    buf=C.create_string_buffer(3*lado*lado+128) if t>=0 else None
    capacidad=C.sizeof(buf) if buf is not None else 0
    comprobar(_v(fd,float(t),lado,buf,capacidad,C.byref(f),C.sizeof(f),*rango)==0,"ANALISIS")
    dimensiones(f.w,f.h)
    vinculo=f.vinculo.decode("ascii","ignore").lower() if UUID.fullmatch(f.vinculo) else None
    meta=dict(w=f.w,h=f.h,duracion=round(f.duracion,4),instante=round(f.instante,4),
              fps=round(f.fps,3),orientacion=f.rotacion,hdr=bool(f.hdr),codec=limpio(f.codigo),
              decodificador=limpio(f.decodificador),
              fecha=fecha(f.fecha),dispositivo=limpio(f.modelo),vinculo=vinculo,lector="FFmpeg")
    if t<0:
        return None,meta
    comprobar(0<f.sw<=lado and 0<f.sh<=lado,"LIMITE")
    img=Image.frombytes("RGB",(f.sw,f.sh),buf[:f.sw*f.sh*3])
    if f.rotacion%360:
        img=img.rotate(f.rotacion,expand=True)
    return img,meta

def extraer_exif(ex):
    try:
        sub=ex.get_ifd(34665) if 34665 in ex else {}
        obtener=lambda k:sub.get(k,ex.get(k))
        f=limpio(obtener(36867) or obtener(36868))
        fraccion=limpio(obtener(37521) if obtener(36867) else obtener(37522),16)
        if fraccion.isdigit():
            f+="."+fraccion
        f+=limpio((obtener(36881) if obtener(36867) else obtener(36882)) or obtener(36880),8)
        orientacion=int(ex.get(274,1))
        disp=limpio(ex.get(272)) or limpio(ex.get(271))
        return dict(fecha=fecha(f),dispositivo=disp,orientacion=orientacion,
                    gps=34853 in ex,exif=bool(ex))
    except Exception:
        return {}

def metaimagen(im):
    r=dict(w=im.width,h=im.height,lector="Pillow",exacto=im.format=="PNG",icc=bool(im.info.get("icc_profile")),
           xmp=bool(im.info.get("xmp")),iptc=bool(getattr(im,"applist",None) and
                                           any(s=="APP13" for s,_ in im.applist)))
    r.update(extraer_exif(im.getexif()))
    return r

def reducir(im,lado):
    dimensiones(*im.size)
    im.thumbnail((lado,lado),Image.Resampling.LANCZOS,reducing_gap=2.0)
    perfil=im.info.get("icc_profile")
    if perfil and len(perfil)<(4<<20):
        try:
            return ImageCms.profileToProfile(im,io.BytesIO(perfil),ImageCms.createProfile("sRGB"),outputMode="RGB")
        except Exception:
            pass
    if "A" in im.getbands():
        fondo=Image.new("RGB",im.size,(238,238,238))
        fondo.paste(im,mask=im.getchannel("A"))
        return fondo
    return im.convert("RGB")

def tiempos_bitmap(im,n):
    """Fin acumulado de cada cuadro en segundos. Solo vive en este decodificador."""
    variables=im.format in ("GIF","WEBP","PNG")
    if not variables or n>2048 or n*im.width*im.height>160_000_000:
        # Los documentos de varias páginas no declaran una velocidad de reproducción.
        return [(i+1)/10 for i in range(n)],True
    tiempos=[]
    ms=0.
    aproximada=False
    for i in range(n):
        im.seek(i)
        if im.format=="WEBP":
            # El plugin conoce la duración tras decodificar este fotograma.
            im.load()
        intervalo=float(im.info.get("duration") or 0)
        if not math.isfinite(intervalo) or intervalo<=0 or intervalo>86_400_000:
            intervalo=100.
            aproximada=True
        ms+=intervalo
        tiempos.append(ms/1000)
    comprobar(0<ms<=8_640_000_000,"LIMITE")
    im.seek(0)
    return tiempos,aproximada

def leer_bitmap(fd,formato,lado,t,solo_meta=False,cache=None):
    with os.fdopen(os.dup(fd),"rb") as f:
        f.seek(0)
        with Image.open(f,formats=("JPEG","PNG","GIF","BMP","TIFF","WEBP","MPO")) as im:
            dimensiones(*im.size)
            m=metaimagen(im)
            # No depender de la extensión o de que acTL esté en los primeros 8 KiB.
            n=int(getattr(im,"n_frames",1))
            comprobar(1<=n<=20000,"LIMITE")
            if n==1 and formato=="jpeg" and "mp" in im.info:
                # The JPEG plugin may expose just the primary picture of an
                # MPF file, e.g. an HDR photo with a separate gain map.
                m["solo_previa"]=True
            if n>1:
                if cache is None:
                    cache={}
                if "tiempos" not in cache:
                    cache["tiempos"]=tiempos_bitmap(im,n)
                tiempos,aprox=cache["tiempos"]
                comprobar(len(tiempos)==n,"CAMBIO")
                ind=next((i for i,hasta in enumerate(tiempos) if t<hasta),n-1)
                m.update(cuadros=n,duracion=round(tiempos[-1],6),tiempo_estimado=aprox,
                         instante=round(tiempos[ind-1] if ind else 0.,6))
                try:
                    im.seek(ind)
                except (ValueError,EOFError,SyntaxError) as fallo:
                    # An edited MPO can retain an MP index pointing beyond
                    # the file. Only a *later* missing picture can be skipped.
                    # Never synthesize one, follow a reference or edit the file.
                    if ind==0 or im.format!="MPO":
                        raise
                    raise Fallo("ANALISIS") from fallo
            if solo_meta:
                return None,m
            if formato=="jpeg" and n==1:
                im.draft("RGB",(lado,lado))
            im.load()
            return reducir(ImageOps.exif_transpose(im),lado),m

def bloque_fd(fd):
    n=os.fstat(fd).st_size
    comprobar(0<n<=384*1024*1024,"LIMITE")
    b=os.pread(fd,n,0)
    comprobar(len(b)==n,"CAMBIO")
    return b

class HeifError(C.Structure):
    _fields_=[("code",I),("subcode",I),("message",S)]

def heif(fd,lado,solo_meta):
    lib=C.CDLL("libheif.so.1")
    def h(k,s,*a):
        return firma(lib,"heif_"+k,s,*a)
    b=bloque_fd(fd)
    ctx=h("context_alloc",P)()
    comprobar(ctx,"ANALISIS")
    img=P()
    handle=P()
    try:
        h("context_set_maximum_image_size_limit",None,P,I)(ctx,64000)
        err=h("context_read_from_memory_without_copy",HeifError,P,P,Z,P)(ctx,b,len(b),None)
        comprobar(not err.code,"ANALISIS")
        comprobar(h("context_get_primary_image_handle",HeifError,P,P)(ctx,C.byref(handle)).code==0,"ANALISIS")
        w=h("image_handle_get_width",I,P)(handle)
        y=h("image_handle_get_height",I,P)(handle)
        dimensiones(w,y)
        n_icc=h("image_handle_get_raw_color_profile_size",Z,P)(handle)
        m=dict(w=w,h=y,lector="libheif",icc=bool(n_icc),
               secuencia=bool(h("context_has_sequence",I,P)(ctx)),
               xmp=h("image_handle_get_number_of_metadata_blocks",I,P,S)(handle,b"mime")>0,
               solo_previa=h("context_get_number_of_top_level_images",I,P)(ctx)>1)
        numero=U()
        if h("image_handle_get_list_of_metadata_block_IDs",I,P,S,P,I)(handle,b"Exif",C.byref(numero),1)>0:
            talla=h("image_handle_get_metadata_size",Z,P,U)(handle,numero)
            if 10<talla<8<<20:
                b2=C.create_string_buffer(talla)
                if not h("image_handle_get_metadata",HeifError,P,U,P)(handle,numero,b2).code:
                    ex=Image.Exif()
                    try:
                        ex.load(b2.raw[4+int.from_bytes(b2[:4],"big"):])
                        m.update(extraer_exif(ex))
                    except Exception:
                        pass
        if solo_meta:
            return None,m
        # heif_colorspace_RGB=1, heif_chroma_interleaved_RGB=10, canal intercalado=10
        comprobar(h("decode_image",HeifError,P,P,I,I,P)(handle,C.byref(img),1,10,None).code==0,"ANALISIS")
        stride=I()
        plane=h("image_get_plane_readonly",P,P,I,P)(img,10,C.byref(stride))
        comprobar(plane and w*3<=stride.value<=w*3+65536 and stride.value*y<480000000,"ANALISIS")
        ancho=h("image_get_width",I,P,I)(img,10)
        alto=h("image_get_height",I,P,I)(img,10)
        comprobar(ancho==w and alto==y,"ANALISIS")
        im=Image.frombytes("RGB",(w,y),C.string_at(plane,stride.value*y),"raw","RGB",stride.value)
        if 0<n_icc<4<<20:
            perfil=C.create_string_buffer(n_icc)
            if not h("image_handle_get_raw_color_profile",HeifError,P,P)(handle,perfil).code:
                im.info["icc_profile"]=perfil.raw
        return reducir(im,lado),m
    finally:
        if img:
            h("image_release",None,P)(img)
        if handle:
            h("image_handle_release",None,P)(handle)
        h("context_free",None,P)(ctx)

class RawImagen(C.Structure):
    _fields_=[("tipo",I),("h",C.c_uint16),("w",C.c_uint16),("canales",C.c_uint16),
              ("bits",C.c_uint16),("tam",U),("inicio",C.c_ubyte)]

def raw(fd,lado,solo_meta):
    lib=C.CDLL("libraw.so.23")
    def r(k,s,*a):
        return firma(lib,"libraw_"+k,s,*a)
    b=bloque_fd(fd)
    ctx=r("init",P,U)(0)
    comprobar(ctx,"ANALISIS")
    p=None
    try:
        comprobar(r("open_buffer",I,P,P,Z)(ctx,b,len(b))==0,"ANALISIS")
        w=r("get_raw_width",I,P)(ctx)
        y=r("get_raw_height",I,P)(ctx)
        dimensiones(w,y)
        m=dict(w=w,h=y,lector="LibRaw")
        try:
            if b[:4] in (b"II*\x00",b"MM\x00*"):
                ex=Image.Exif()
                ex.load(b)
                m.update(extraer_exif(ex))
            else:
                with Image.open(io.BytesIO(b),formats=("TIFF","JPEG")) as img:
                    m.update(extraer_exif(img.getexif()))
        except Exception:
            pass
        if solo_meta:
            return None,m
        err=I()
        if r("unpack",I,P)(ctx)==0 and r("dcraw_process",I,P)(ctx)==0:
            p=r("dcraw_make_mem_image",P,P,P)(ctx,C.byref(err))
        if not p:
            comprobar(r("unpack_thumb",I,P)(ctx)==0,"ANALISIS")
            p=r("dcraw_make_mem_thumb",P,P,P)(ctx,C.byref(err))
            m["solo_previa"]=True
        comprobar(p,"ANALISIS")
        info=RawImagen.from_address(p)
        comprobar(0<info.tam<=512<<20,"LIMITE")
        datos=C.string_at(p+RawImagen.inicio.offset,info.tam)
        if info.tipo==1:
            im=Image.open(io.BytesIO(datos),formats=("JPEG",))
            im=ImageOps.exif_transpose(im)
        else:
            dimensiones(info.w,info.h)
            comprobar(info.bits==8 and info.canales==3 and len(datos)==3*info.w*info.h,"ANALISIS")
            im=Image.frombytes("RGB",(info.w,info.h),datos)
        return reducir(im,lado),m
    finally:
        if p:
            r("dcraw_clear_mem",None,P)(p)
        r("close",None,P)(ctx)

class DatosJxl(C.Structure):
    _fields_=[("w",U),("h",U),("animacion",U),("profundidad",U),("talla",Z),
              ("perfil",Z),("rgb",P),("icc",P),("cuadros",U),("indice",U),
              ("duracion",D),("instante",D),("finales",D*18)]

def jpegxl(fd,lado,solo,t=0,cache=None):
    lib=C.CDLL(os.environ.get("PFSORTER_NATIVE","/lib")+"/jxl.so")
    b=bloque_fd(fd)
    m=DatosJxl()
    comprobar(firma(lib,"abrir_jxl",I,P,Z,I,D,P)(b,len(b),int(solo),float(t),C.byref(m))==0,"ANALISIS")
    try:
        dimensiones(m.w,m.h)
        meta=dict(w=m.w,h=m.h,lector="libjxl",secuencia=bool(m.animacion),
                  perfil_salida=bool(m.perfil),bits=m.profundidad)
        if m.animacion:
            meta.update(cuadros=m.cuadros,duracion=round(m.duracion,6),instante=round(m.instante,6))
            if cache is not None and m.cuadros<=18:
                cache["tiempos"]=(list(m.finales[:m.cuadros]),False)
        if solo:
            return None,meta
        im=Image.frombytes("RGB",(m.w,m.h),C.string_at(m.rgb,m.talla))
        if m.perfil:
            im.info["icc_profile"]=C.string_at(m.icc,m.perfil)
        return reducir(im,lado),meta
    finally:
        firma(lib,"devolver_jxl",None,P)(C.byref(m))

def obtener(fd,q,t,solo=False):
    formato=q["formato"]
    lado=q["lado"]
    if q["tipo"]=="video":
        return video(fd,-1 if solo else t,lado)
    if formato in ("heic","avif"):
        serie=os.pread(fd,4,8) in (b"avis",b"msf1",b"hevc",b"hevx",b"hevm",b"hevs")
        try:
            im,m=heif(fd,lado,solo)
        except (Fallo,OSError):
            if not serie:
                raise
            im,m=None,{}
        if not serie and not m.get("secuencia"):
            return im,m
        # Una pista temporal requiere otro lector, incluso con una imagen primaria.
        try:
            cuadro,datos=video(fd,-1 if solo else t,lado)
            comprobar(datos["duracion"]>0,"ANALISIS")
            for k,v in m.items():
                if k not in datos or not datos[k]:
                    datos[k]=v
            datos["secuencia"]=True
            return cuadro,datos
        except (Fallo,OSError):
            if not m or t>0:
                raise
            m.update(secuencia=True,solo_previa=True)
            return im,m
    if formato=="raw":
        return raw(fd,lado,solo)
    if formato=="jxl":
        return jpegxl(fd,lado,solo,t,q.setdefault("_cache",{}))
    return leer_bitmap(fd,formato,lado,t,solo,q.setdefault("_cache",{}))

def fotogramas(fd,q):
    verificar=huella(os.fstat(fd))
    op=q["accion"]
    t=float(q.get("t",0))
    im,meta=obtener(fd,q,t,op=="meta")
    rango=None
    if q["tipo"]=="foto":
        meta.update(rasgos(fd))
        if meta["movimiento"]:
            rango=rango_movimiento(fd)
            if rango:
                try:
                    fotograma,datos=video(fd,t if op=="vista" and t>0 else -1,q["lado"],rango)
                    if fotograma is not None:
                        im=fotograma
                    meta.update(duracion=datos["duracion"],video_integrado=datos["codec"])
                except (Fallo,OSError):
                    rango=None
                    meta["movimiento_pendiente"]=True
            else:
                meta["movimiento_pendiente"]=True
    estable(fd,verificar)
    yield im,meta
    if op not in ("analizar","buscar"):
        return
    duracion=meta.get("duracion",0)
    if not duracion or (duracion<=.12 and not (meta.get("cuadros",1)>1 or meta.get("secuencia"))):
        return
    n=q["muestras"]
    # Para secuencias breves, cubrir todas las posiciones de presentación
    # disponibles dentro del presupuesto, aunque un cuadro sea muy corto.
    finales=q.get("_cache",{}).get("tiempos",([],False))[0]
    if not rango and 1<len(finales)<=n+q["refinar"]:
        for inicio,fin in zip(finales,finales[1:]):
            try:
                yield obtener(fd,q,(inicio+fin)/2)
            except (Fallo,OSError):
                yield None,{"fallo":True}
        estable(fd,verificar)
        return
    anterior=im.convert("L").resize((16,16)).tobytes() if im is not None else None
    cambios=[]
    tiempos=[duracion*(j+.45)/n for j in range(1,n)]
    for instante in tiempos:
        try:
            im,d=video(fd,instante,q["lado"],rango) if rango else obtener(fd,q,instante)
            d["instante"]=d.get("instante",instante)
            pequeno=im.convert("L").resize((16,16)).tobytes()
            if anterior:
                delta=sum(abs(a-b) for a,b in zip(anterior,pequeno))/256
                cambios.append((delta,max(0.,instante-duracion/(2*n))))
            anterior=pequeno
            yield im,d
        except (Fallo,OSError):
            yield None,{"fallo":True}
    for _,instante in sorted(cambios,reverse=True)[:q["refinar"]]:
        try:
            im,d=video(fd,instante,q["lado"],rango) if rango else obtener(fd,q,instante)
            d["instante"]=d.get("instante",instante)
            yield im,d
        except (Fallo,OSError):
            yield None,{"fallo":True}
    estable(fd,verificar)

def ejecutar(sock,fd,q,heredado=0):
    """«heredado» son los MiB de la red que este hijo recibe ya ocupados y no usa.
    Se suman para que el margen del lector sea el mismo con cualquier modelo."""
    vigencia()
    tope=q["mb"]+heredado
    # The wall clock includes the time spent waiting for OCR and inference.
    # Match the consumer. The CPU and memory limits stay the same.
    if q["accion"] in ("analizar","buscar"):
        limitar_mb(tope,75,300)
    else:
        limitar_mb(tope,28)
    comprobar(64<=q["lado"]<=2400 and 0<=q.get("t",0)<=8640000,"LIMITE")
    try:
        for im,m in fotogramas(fd,q):
            if im is None:
                enviar(sock,{"meta":m})
            else:
                enviar(sock,{"meta":m,"w":im.width,"h":im.height},bloque=im.tobytes())
        enviar(sock,{"fin":True})
    except BaseException as e:
        detalle_prueba(e)
        enviar(sock,{"error":codigo(e) if isinstance(e,Fallo) else "ANALISIS"})
