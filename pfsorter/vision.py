"""Redes de imagen y de texto en ONNX Runtime y redes de OpenCV. Sin extensiones."""
import ctypes as C
import hashlib
import os
import stat
import struct

import numpy as np
from PIL import Image, ImageOps
from conceptos import CHARLA,FUERTE,REDES
from clasificador import aclarar
from base import recinto,SOLO,NA,RUTA,Fallo,comprobar,estable,huella,cerrar

MODELOS = {
    "charla-ojos.gguf":"30ba2c7dd3127a4561b6cba9d13d0f711c91bdb38742e2f56d73c8cb596bd06d",
    "charla.gguf":"66358cb18bb6b3b1b6675aa412c7a88ef01d228f481184d13668e5201c730a0a",
    "eng.traineddata":"7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
    "fuerte-00001-of-00004.gguf":"8958d34ca6b2da9b8c9171c473d9a36fe0073cc024251f1a54e1acf11e3820f4",
    "fuerte-00002-of-00004.gguf":"074f3fe3932a6f152b2f14a9a78b3b8fdb4bc89d47d5ad85dbec65975aab9b28",
    "fuerte-00003-of-00004.gguf":"193a5f21ebe93efedae30a31bbba94a00908ed45daeec226ebc15d26ce47ccc6",
    "fuerte-00004-of-00004.gguf":"8313125ae0884fbabcc478012658010a6e87fa72e4793c3c58f33a81f592d86b",
    "fuerte-ojos.gguf":"cb018338a7538a9814d994bfe54644c71eb7ed54e31eae2f721e45fd3c260da7",
    "preciso-fichas.q8":"f564fd75566fc2a6a74c8b756014e6729522b0405d9d5f70733ed188224fda7a",
    "preciso-palabras.model":"61a7b147390c64585d6c3543dd6fc636906c9af3865a5548f27f31aee1d4c8e2",
    "preciso-texto.onnx":"f2a60329e6f9439b0a111b9bbbbedb0953cdd5f94747bd2216de651870b3f567",
    "preciso.onnx":"0b8e040c9e6e30880075e68225ed333de922a3b2c4153d6f0a1608f9d7e005f3",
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
                      0<t.st_size<=(3000 if nombre in CHARLA else 1900)<<20,"MODELO")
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

def presente(nombre):
    try:
        t=os.stat(os.environ.get("PFSORTER_MODELOS","/modelos")+"/"+nombre,follow_symlinks=False)
        return stat.S_ISREG(t.st_mode) and not t.st_mode&0o022 and t.st_size>1<<20
    except OSError:
        return False

def catalogo_modelos():
    r={}
    for k in MODELOS:
        try:
            # La segunda IA y el asistente pesan mucho y no intervienen en el análisis.
            # Aquí solo consta que están. Se comprueban enteros cada vez que se abren.
            r[k]=presente(k) if k in (*CHARLA,*FUERTE) else archivo(k,False)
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
    """Palabras del modelo oficial, un BPE con puntuaciones. El archivo solo lleva
    datos y aquí se leen su texto, su puntuación y su clase. Une siempre la pareja
    mejor puntuada y lo desconocido va por bytes."""
    TOTAL,FIN=256000,1
    def __init__(self,datos,largo=64):
        self.largo=largo
        self.indice,self.puntos,self.octeto,self.suelta={},[],{},{}
        i=0
        def entero():
            nonlocal i
            r=s=0
            while True:
                c=datos[i]
                i+=1
                r|=(c&127)<<s
                s+=7
                if c<128:
                    return r
                comprobar(s<=63,"MODELO")
        while i<len(datos):
            clase=entero()
            comprobar(clase&7 in (0,2),"MODELO")
            n=entero()
            if clase&7==0:
                continue
            fin=i+n
            comprobar(fin<=len(datos),"MODELO")
            if clase>>3==1:
                pieza,valor,tipo=b"",0.,1
                while i<fin:
                    k=entero()
                    if k==10:
                        m=entero()
                        pieza=datos[i:i+m]
                        i+=m
                    elif k==21:
                        valor,=struct.unpack_from("<f",datos,i)
                        i+=4
                    else:
                        comprobar(k==24,"MODELO")
                        tipo=entero()
                texto=pieza.decode("utf-8")
                propia=len(self.puntos)
                self.puntos.append(valor)
                if tipo==1:
                    self.indice[texto]=propia
                elif tipo==4:
                    self.suelta[texto]=propia
                elif tipo==6:
                    self.octeto[int(texto[3:5],16)]=propia
            i=fin
        comprobar(len(self.puntos)==self.TOTAL and len(self.octeto)==256,"MODELO")
        self.mayor=max(map(len,self.suelta))

    def unir(self,t):
        t=list(t)
        while len(t)>1:
            mejor=max((((self.puntos[k],-i) for i in range(len(t)-1)
                        if (k:=self.indice.get(t[i]+t[i+1])) is not None)),default=None)
            if mejor is None:
                break
            i=-mejor[1]
            t[i:i+2]=[t[i]+t[i+1]]
        r=[]
        for p in t:
            r+=[self.indice[p]] if p in self.indice else [self.octeto[b] for b in p.encode("utf-8")]
        return r

    def tokens(self,s):
        comprobar(type(s) is str and 0<len(s)<=200 and s.isprintable(),"FRASE")
        t=s.lower().replace(" ","\u2581")
        r=[]
        a=i=0
        while i<len(t):
            k=next((n for n in range(min(self.mayor,len(t)-i),0,-1) if t[i:i+n] in self.suelta),0)
            if k:
                r+=self.unir(t[a:i])+[self.suelta[t[i:i+k]]]
                a=i=i+k
            else:
                i+=1
        r+=self.unir(t[a:])
        return (r[:self.largo-1]+[self.FIN]+[0]*self.largo)[:self.largo]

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
        return self.cuadrado(self.reducir(img))

    def reducir(self,img):
        comprobar(self.parte=="imagen","MODELO")
        lado=self.red["lado"]
        return aclarar(np.asarray(img.convert("RGB").resize((lado,lado),Image.Resampling.BILINEAR)))

    def cuadrado(self,pixeles):
        lado=self.red["lado"]
        a=(pixeles.astype("f")/255-.5)/.5
        return self.ejecutar(a.transpose(2,0,1),3,lado,lado)

class Frases:
    """Parte de texto de la red. Solo para la frase efímera de una búsqueda."""
    def __init__(self,modelo):
        self.red=Codificador(modelo,"texto")
        self.ancho=self.red.red["ancho"]
        datos=archivo(modelo+"-fichas.q8")
        n=Vocabulario.TOTAL
        comprobar(len(datos)==n*(4+self.ancho),"MODELO")
        self.escala=np.frombuffer(datos,dtype="<f4",count=n)
        self.fichas=np.frombuffer(datos,dtype="i1",offset=4*n).reshape(n,self.ancho)
        self.palabras=Vocabulario(archivo(modelo+"-palabras.model"),self.red.red["largo"])

    def vector(self,frase):
        k=self.palabras.tokens(frase)
        x=self.fichas[k].astype("f")*self.escala[k,None]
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
    return unicas[:12]

def describir(red,img,pts):
    """La cara se recorta de la foto, y no del lienzo de 640, donde queda pequeña."""
    referencia=np.array([[38.2946,51.6963],[73.5318,51.5014],[56.0252,71.7366],
                         [41.5493,92.3655],[70.7299,92.2041]],dtype="f")
    a=np.column_stack((referencia,np.ones(5,dtype="f")))
    escala=640/max(img.size)
    margen=[(640-round(x*escala))//2 for x in img.size]
    coef=np.linalg.lstsq(a,(pts-margen)/escala,rcond=None)[0].T
    # Una cara muy grande se reduce antes, para no saltarse píxeles.
    menos=max(1,int(np.hypot(*coef[:,0])))
    im=img.reduce(menos) if menos>1 else img
    coef=coef/menos
    cara=im.transform((112,112),Image.Transform.AFFINE,tuple(coef.flatten()),Image.Resampling.BILINEAR)
    return norma(next(iter(red.evaluar(np.asarray(cara)).values())))
