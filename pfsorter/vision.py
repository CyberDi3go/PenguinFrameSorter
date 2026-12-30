"""CLIP ViT-B/32 de OpenAI y redes de OpenCV. Sin cargador de objetos o extensiones."""
import ctypes as C
import gzip
import hashlib
import io
import math
import os
import re
import stat
from functools import lru_cache

import numpy as np
from PIL import Image, ImageOps
from base import recinto,SOLO,NA,RUTA,Fallo,comprobar,estable,huella,cerrar

MODELOS = {
    "clip.f16":"0615a2ecc7d967e4e95103f10bb0a7a984c64ab47766153ca5f2786a70301c8e",
    "bpe.gz":"924691ac288e54409236115652ad4aa250f48203de50a9e4722a6ecd48d6804a",
    "yunet.onnx":"8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4",
    "sface.onnx":"2b0e941e6f16cc048c20aee0c8e31f569118f65d702914540f7bfdc14048d78a",
    "spa.traineddata":"6f2e04d02774a18f01bed44b1111f2cd7f3ba7ac9dc4373cd3f898a40ea6b464",
    "eng.traineddata":"7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2"
}
def archivo(nombre):
    comprobar(nombre in MODELOS,"MODELO")
    ruta=os.environ.get("PFSORTER_MODELOS","/modelos")+"/"+nombre
    try:
        with cerrar(os.open(ruta,RUTA)) as ficha:
            t=os.fstat(ficha)
            comprobar(stat.S_ISREG(t.st_mode) and not t.st_mode&0o022 and
                      0<t.st_size<=355000000,"MODELO")
            if recinto.FLATPAK:
                # The read-only OSTree deployment may hardlink identical objects.
                comprobar(t.st_nlink>=1 and os.fstatvfs(ficha).f_flag&os.ST_RDONLY,"MODELO")
            else:
                comprobar(t.st_nlink==1,"MODELO")
            with cerrar(os.open(ruta,SOLO if recinto.FLATPAK else SOLO|NA)) as fd:
                estable(fd,huella(t))
                with os.fdopen(os.dup(fd),"rb") as f:
                    d=f.read(t.st_size)
                estable(fd,huella(t))
            comprobar(hashlib.sha256(d).hexdigest()==MODELOS[nombre],"MODELO")
            return d
    except OSError:
        raise Fallo("MODELO") from None

def catalogo_modelos():
    r={}
    for k in MODELOS:
        try:
            archivo(k)
            r[k]=True
        except (Fallo,MemoryError):
            r[k]=False
    return r

P=C.c_void_p
I=C.c_int
Z=C.c_size_t

def nativa(nombre):
    return C.CDLL(os.environ.get("PFSORTER_NATIVE","/lib")+"/"+nombre+".so")

calculo=nativa("calculo")
calculo.pf_producto_v2.argtypes=[P,Z,P,Z,P,Z,I,I,I,I]
calculo.admite_bloques.argtypes=[]

def cpu(x,w):
    comprobar(x.ndim==2 and 1<=x.shape[0]<=1024 and 1<=x.shape[1]<=4096 and
              w.ndim in (2,3) and w.dtype==np.float32 and w.flags.c_contiguous and
              w.flags.aligned,"MODELO")
    x=np.require(x,dtype="f",requirements=("C","A"))
    # En AVX2, 16 columnas contiguas de todos los pesos se preparan una sola vez.
    if w.ndim==3:
        n,k,w16=w.shape
        comprobar(w16==16 and calculo.admite_bloques(),"MODELO")
        n*=16
    else:
        k,n=w.shape
        comprobar(n%16!=0 or not calculo.admite_bloques(),"MODELO")
    comprobar(x.shape[1]==k and 1<=n<=4096,"MODELO")
    y=np.empty((x.shape[0],n),dtype="f")
    estado=calculo.pf_producto_v2(x.ctypes.data,x.nbytes,w.ctypes.data,w.nbytes,
                                   y.ctypes.data,y.nbytes,*x.shape,n,int(w.ndim==3))
    comprobar(estado==0,"MODELO")
    return y

def norma(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)

def capa(x,w,b):
    v=x-x.mean(axis=-1,keepdims=True)
    return v*(1./np.sqrt((v*v).mean(axis=-1,keepdims=True)+1.e-5))*w+b

class Vocabulario:
    """BPE de OpenAI. Solo recibe los conceptos fijos o consultas efímeras del usuario."""
    def __init__(self):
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

    def tokens(self,s,estricto=False):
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
        comprobar(not estricto or len(r)<=76 and len(s)<=200,"FRASE")
        return r[:76]+[49407]

class Clip:
    def __init__(self,visual=True,idioma=False,multiplicar=cpu):
        self.mult=multiplicar
        self.visual=visual
        datos=archivo("clip.f16")
        pos=0
        self.w={}
        def tomar(i,tipo,dim,tras=False,usar=True):
            nonlocal pos
            tam=math.prod(dim)
            if usar:
                a=np.frombuffer(datos,dtype=tipo,count=tam,offset=pos).reshape(dim)
                if i==9:
                    a=a.reshape((768,-1))
                if tras:
                    a=a.T
                    if multiplicar is cpu and calculo.admite_bloques() and a.shape[1]%16==0:
                        a=a.reshape(a.shape[0],-1,16).transpose(1,0,2)
                self.w[i]=np.array(a,dtype="f",order="C",copy=True)
            pos+=tam*np.dtype(tipo).itemsize
        tomar(0,"f",(77,512),usar=idioma)
        tomar(1,"e",(512,512),usar=idioma)
        pos+=28
        tomar(6,"f",(768,),usar=visual)
        tomar(7,"f",(50,768),usar=visual)
        tomar(8,"e",(768,512),usar=visual)
        tomar(9,"e",(768,3,32,32),True,visual)
        tomar(10,"f",(768,),usar=visual)
        tomar(11,"f",(768,),usar=visual)
        for ini,d,usar in ((12,768,visual),(158,512,idioma)):
            for i in range(ini,ini+144,12):
                dims=[(3*d,d),(3*d,),(d,d),(d,),(d,),(d,),(4*d,d),(4*d,),(d,4*d),(d,),(d,),(d,)]
                for j,dim in enumerate(dims):
                    tomar(i+j,"f" if j in (4,5,10,11) else "e",dim,len(dim)==2,usar)
            if ini==12:
                tomar(156,"f",(768,),usar=visual)
                tomar(157,"f",(768,),usar=visual)
        tomar(302,"f",(49408,512),usar=idioma)
        tomar(303,"f",(512,),usar=idioma)
        tomar(304,"f",(512,),usar=idioma)
        comprobar(pos==len(datos),"MODELO")
        if idioma:
            self.bpe=Vocabulario()

    def transformar(self,x,ini):
        w=self.w
        n,d=x.shape
        mask=np.triu(np.full((n,n),-1.e9,dtype="f"),1) if ini==158 else None
        for i in range(ini,ini+144,12):
            qkv=self.mult(capa(x,w[i+4],w[i+5]),w[i])+w[i+1]
            q,k,v=qkv.reshape(n,3,d//64,64).transpose(1,2,0,3)
            z=(q @ k.transpose(0,2,1))*0.125
            if mask is not None:
                z+=mask
            a=np.exp(z-z.max(axis=-1,keepdims=True))
            a/=a.sum(axis=-1,keepdims=True)
            z=(a@v).transpose(1,0,2).reshape(n,d)
            x=x+self.mult(z,w[i+2])+w[i+3]
            y=self.mult(capa(x,w[i+10],w[i+11]),w[i+6])+w[i+7]
            y=y/(1+np.exp(np.clip(-1.702*y,-80,80)))
            x=x+self.mult(y,w[i+8])+w[i+9]
        return x

    def imagen(self,img):
        w=self.w
        img=ImageOps.fit(img,(224,224),Image.Resampling.BICUBIC)
        a=np.asarray(img,dtype="f")/255
        a-=np.array([.48145466,.4578275,.40821073],dtype="f")
        a/=np.array([.26862954,.26130258,.27577711],dtype="f")
        a=a.reshape(7,32,7,32,3).transpose(0,2,4,1,3).reshape(49,3072)
        x=np.vstack((w[6],self.mult(a,w[9])))+w[7]
        z=self.transformar(capa(x,w[10],w[11]),12)
        return norma(capa(z[:1],w[156],w[157])@w[8])[0]

    def texto(self,palabras,estricto=False):
        w=self.w
        tokens=self.bpe.tokens(palabras,estricto)
        x=w[302][tokens]+w[0][:len(tokens)]
        z=self.transformar(x,158)
        return norma(capa(z[-1:],w[303],w[304])@w[1])[0]

redes=nativa("redes")
redes.cargar.argtypes=[P,Z]
redes.cargar.restype=P
redes.soltar.argtypes=[P]
redes.soltar.restype=None
redes.nombre.argtypes=[P,I]
redes.nombre.restype=C.c_char_p
redes.pf_inferir_v2.argtypes=[P,P,Z,I,P,Z,P,Z]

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
