"""Redes de imagen y de texto en ONNX Runtime y redes de OpenCV. Sin extensiones."""
import ctypes as C
import gzip
import hashlib
import os
import re
import stat

import numpy as np
from PIL import Image, ImageOps
from conceptos import REDES
from base import recinto,SOLO,NA,RUTA,Fallo,comprobar,estable,huella,cerrar

MODELOS = {
    "bpe.gz":"924691ac288e54409236115652ad4aa250f48203de50a9e4722a6ecd48d6804a",
    "eng.traineddata":"7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
    "preciso.onnx":"64b05e5b8e39aac5e365ec0701dbfff8da2c2ea89d76bd0c98353fb74868e5a7",
    "rapido-fichas.f16":"a9c785daacb64cbd7db71781f1e6b9a2141e48d976a27902d3b483daee9c84ab",
    "rapido-texto.onnx":"7e70197e213b914c02e884fd0a801c0f1c5a871ac2c256df720785697c74bf95",
    "rapido.onnx":"7802b1ac5d1dfff97872444ab22e919c7471b1fd6ef9c423bec7be75398eb45d",
    "sface.onnx":"2b0e941e6f16cc048c20aee0c8e31f569118f65d702914540f7bfdc14048d78a",
    "spa.traineddata":"6f2e04d02774a18f01bed44b1111f2cd7f3ba7ac9dc4373cd3f898a40ea6b464",
    "yunet.onnx":"8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"
}
def archivo(nombre,leer=True):
    """Modelo verificado, entero en memoria o solo cotejado por bloques."""
    comprobar(nombre in MODELOS,"MODELO")
    ruta=os.environ.get("PFSORTER_MODELOS","/modelos")+"/"+nombre
    try:
        with cerrar(os.open(ruta,RUTA)) as ficha:
            t=os.fstat(ficha)
            comprobar(stat.S_ISREG(t.st_mode) and not t.st_mode&0o022 and
                      0<t.st_size<=1900<<20,"MODELO")
            if recinto.FLATPAK:
                # The read-only OSTree deployment may hardlink identical objects.
                comprobar(t.st_nlink>=1 and os.fstatvfs(ficha).f_flag&os.ST_RDONLY,"MODELO")
            else:
                comprobar(t.st_nlink==1,"MODELO")
            with cerrar(os.open(ruta,SOLO if recinto.FLATPAK else SOLO|NA)) as fd:
                estable(fd,huella(t))
                with os.fdopen(os.dup(fd),"rb") as f:
                    if leer:
                        d=f.read(t.st_size)
                        suma=hashlib.sha256(d).hexdigest()
                    else:
                        d=True
                        suma=hashlib.file_digest(f,"sha256").hexdigest()
                estable(fd,huella(t))
            comprobar(suma==MODELOS[nombre],"MODELO")
            return d
    except OSError:
        raise Fallo("MODELO") from None

def catalogo_modelos():
    r={}
    for k in MODELOS:
        try:
            r[k]=archivo(k,False)
        except (Fallo,MemoryError):
            r[k]=False
    return r

P=C.c_void_p
I=C.c_int
Z=C.c_size_t

def nativa(nombre):
    return C.CDLL(os.environ.get("PFSORTER_NATIVE","/lib")+"/"+nombre+".so")

def norma(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)

class Vocabulario:
    """BPE de OpenAI. Solo recibe los conceptos fijos o consultas efímeras del usuario."""
    def __init__(self,largo=32):
        self.largo=largo
        b=list(range(33,127))+list(range(161,173))+list(range(174,256))
        u=list(b)
        for i in range(256):
            if i not in b:
                b.append(i)
                u.append(256+len(b)-189)
        self.bytes=dict(zip(b,map(chr,u)))
        v=list(self.bytes.values())
        v.extend([s+"</w>" for s in v])
        pares=gzip.decompress(archivo("bpe.gz")).decode().splitlines()[1:48895]
        self.pares={tuple(s.split()):i for i,s in enumerate(pares)}
        v.extend("".join(p) for p in self.pares)
        self.indice={s:i for i,s in enumerate(v)}
        comprobar(len(v)==49406,"MODELO")

    def tokens(self,s):
        r=[49406]
        for palabra in re.findall(r"[^\W\d_]+|\d|[^\s\w]+",s.lower()[:200]):
            a=[self.bytes[c] for c in palabra.encode()]
            a[-1]+="</w>"
            while len(a)>1:
                pares=list(zip(a,a[1:]))
                mejor=min(pares,key=lambda p:self.pares.get(p,10000000))
                if mejor not in self.pares:
                    break
                i=0
                nueva=[]
                while i<len(a):
                    if i+1<len(a) and pares[i]==mejor:
                        nueva.append("".join(mejor))
                        i+=2
                    else:
                        nueva.append(a[i])
                        i+=1
                a=nueva
            r.extend(self.indice[p] for p in a)
        comprobar(len(r)<self.largo and len(s)<=200,"FRASE")
        return r+[49407]

redes=nativa("redes")
redes.cargar.argtypes=[P,Z]
redes.cargar.restype=P
redes.soltar.argtypes=[P]
redes.soltar.restype=None
redes.nombre.argtypes=[P,I]
redes.nombre.restype=C.c_char_p
redes.pf_inferir_v2.argtypes=[P,P,Z,I,P,Z,P,Z]
redes.pf_cargar_codificador.argtypes=[P,Z]
redes.pf_cargar_codificador.restype=P
redes.pf_codificar.argtypes=[P,P,Z,I,I,I,P,Z,I]

class Codificador:
    """Red de imagen o de texto en ONNX Runtime. Un hilo y un solo vector de salida."""
    def __init__(self,modelo,parte="imagen"):
        comprobar(modelo in REDES and parte in ("imagen","texto"),"MODELO")
        self.r=None
        self.red=REDES[modelo]
        self.dim=self.red["dim"]
        self.parte=parte
        datos=archivo(modelo+("" if parte=="imagen" else "-texto")+".onnx")
        self.r=redes.pf_cargar_codificador(datos,len(datos))
        comprobar(self.r,"MODELO")

    def __del__(self):
        if getattr(self,"r",None):
            redes.soltar(self.r)

    def ejecutar(self,x,a,b,c):
        x=np.require(x,dtype="f",requirements=("C","A"))
        y=np.empty(self.dim,dtype="f")
        comprobar(redes.pf_codificar(self.r,x.ctypes.data,x.nbytes,a,b,c,
                                    y.ctypes.data,y.nbytes,self.dim)==0,"MODELO")
        comprobar(np.all(np.isfinite(y)) and abs(float(y@y)-1)<1.e-2,"MODELO")
        return norma(y)

    def imagen(self,img):
        """La foto entera, llevada al cuadrado que espera la red, sin recortes."""
        comprobar(self.parte=="imagen","MODELO")
        lado=self.red["lado"]
        img=img.resize((lado,lado),Image.Resampling.BILINEAR)
        a=(np.asarray(img,dtype="f")/255-.5)/.5
        return self.ejecutar(a.transpose(2,0,1),3,lado,lado)

class Frases:
    """Red de texto de un modelo. Solo para la frase efímera de una búsqueda."""
    def __init__(self,modelo):
        self.red=Codificador(modelo,"texto")
        self.ancho=self.red.red["ancho"]
        self.fichas=np.frombuffer(archivo(modelo+"-fichas.f16"),dtype="<f2").reshape(-1,self.ancho)
        self.bpe=Vocabulario(self.red.red["largo"])
        comprobar(len(self.fichas)==49408,"MODELO")

    def vector(self,frase):
        x=self.fichas[self.bpe.tokens(frase)].astype("f")
        return self.red.ejecutar(x[None],0,len(x),self.ancho)

class Red:
    def __init__(self,modelo):
        comprobar(modelo in ("yunet.onnx","sface.onnx"),"MODELO")
        self.lado=640 if modelo=="yunet.onnx" else 112
        datos=archivo(modelo)
        self.r=redes.cargar(datos,len(datos))
        comprobar(self.r,"MODELO")

    def __del__(self):
        if getattr(self,"r",None):
            redes.soltar(self.r)

    def evaluar(self,imagen):
        comprobar(imagen.shape==(self.lado,self.lado,3),"MODELO")
        x=np.require(imagen.transpose(2,0,1),dtype="f",requirements=("C","A"))
        y=np.empty(200000,dtype="f")
        ns=np.zeros(16,dtype=np.int32)
        n=redes.pf_inferir_v2(self.r,x.ctypes.data,x.nbytes,self.lado,
                               y.ctypes.data,y.nbytes,ns.ctypes.data,ns.nbytes)
        comprobar(1<=n<=len(ns) and (ns[:n]>0).all() and int(ns[:n].sum())<=len(y),"MODELO")
        res={}
        pos=0
        for i in range(n):
            nombre=redes.nombre(self.r,i).decode("ascii")
            res[nombre]=y[pos:pos+ns[i]]
            pos+=ns[i]
        return res

def detectar(red,img,umbral=.78):
    lado=640
    a=ImageOps.pad(img,(lado,lado),Image.Resampling.BILINEAR)
    mapas=red.evaluar(np.asarray(a)[:,:,::-1])
    cajas=[]
    for paso in (8,16,32):
        c=str(paso)
        punt=np.sqrt(np.clip(mapas["cls_"+c],0,1)*np.clip(mapas["obj_"+c],0,1))
        for k in np.flatnonzero(punt>=umbral)[:64]:
            dx,dy,dw,dh=mapas["bbox_"+c][4*k:4*k+4]
            cx,cy=k%(lado//paso),k//(lado//paso)
            u,v=(cx+dx)*paso,(cy+dy)*paso
            w,h=np.exp(np.clip([dw,dh],-5,5))*paso
            ojo=mapas["kps_"+c][10*k:10*k+10].reshape(5,2)
            cajas.append((float(punt[k]),(u-w/2,v-h/2,w,h),(ojo+[cx,cy])*paso))
    unicas=[]
    for p,(x,y,w,h),pts in sorted(cajas,key=lambda c:-c[0]):
        for _,(a1,b1,w1,h1),_ in unicas:
            inter=max(0,min(x+w,a1+w1)-max(x,a1))*max(0,min(y+h,b1+h1)-max(y,b1))
            if inter/(w*h+w1*h1-inter+.001)>.32:
                break
        else:
            unicas.append((p,(x,y,w,h),pts))
    return a,unicas[:12]

def describir(red,im,pts):
    referencia=np.array([[38.2946,51.6963],[73.5318,51.5014],[56.0252,71.7366],
                         [41.5493,92.3655],[70.7299,92.2041]],dtype="f")
    a=np.column_stack((referencia,np.ones(5,dtype="f")))
    coef=np.linalg.lstsq(a,pts,rcond=None)[0].T
    cara=im.transform((112,112),Image.Transform.AFFINE,tuple(coef.flatten()),Image.Resampling.BILINEAR)
    return norma(next(iter(red.evaluar(np.asarray(cara)).values())))
