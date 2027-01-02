"""De un vector de imagen a un tema y una confianza. Solo numpy y una matriz fija.

Each row of the matrix is one phrase group of clases.GRUPOS: a direction plus
a bias. The best group gives the topic its score and a softmax turns the
scores into shares that add up to one, with a few «none of these» groups
taking their part. The confidence of a folder is the sum of its topics.

A second opinion comes from examples. Each photo is also compared with some
fifteen thousand public images whose topic is known, reduced to 256 bytes
each, and the topics of the closest ones are mixed in. That table is fixed
too. Nothing is learnt here and nothing from the collection is kept.
"""
import numpy as np
from base import comprobar
from clases import GRUPOS
from temas import TEMAS,CARPETAS

CLAVES=tuple(dict.fromkeys(k for k,_ in GRUPOS if k and k!=11))
SENSIBLE=tuple(i for i,(k,_) in enumerate(GRUPOS) if k==11)
AJENOS=tuple(i for i,(k,_) in enumerate(GRUPOS) if k==0)
_MIEMBROS=tuple(tuple(i for i,(k,_) in enumerate(GRUPOS) if k==c) for c in CLAVES)
_CARPETA=np.array([[TEMAS[k][0]==c for k in CLAVES] for c,_,_ in CARPETAS],dtype="f")
_PAPELES=tuple(i for i,(k,_) in enumerate(GRUPOS) if k in (7,272,273))
# Confianza con la que un tema se acepta en la interfaz. Cada matriz trae su
# propio umbral medido y aquí se lleva a esta escala común.
ACEPTA=.68

# Ejemplos públicos. Bytes por ejemplo, cuántos se miran, cuánto pesa la
# cercanía y qué parte de la decisión les toca. Medido al ajustar la matriz.
LADO,VECINOS,CERCANIA,PARTE=256,15,16.,.45

# Medidas de pantallas de ordenador, móvil y tableta, lado corto y lado largo.
# 1536 × 2048 no está porque también es la de muchas cámaras.
_PANTALLAS=frozenset({(768,1366),(800,1280),(900,1440),(900,1600),(1050,1680),(1080,1920),(1200,1920),(1440,2560),(1600,2560),
    (1080,2560),(1440,3440),(1600,3840),(2160,3840),(1800,2880),(1964,3024),(2234,3456),(1440,5120),(2880,5120),(1504,2256),
    (1920,2880),(640,1136),(750,1334),(828,1792),(1125,2436),(1242,2208),(1242,2688),(1170,2532),(1284,2778),(1179,2556),
    (1290,2796),(1206,2622),(1320,2868),(1620,2160),(1640,2360),(1668,2224),(1668,2388),(2048,2732),
    *((720,h) for h in (1280,1440,1480,1520,1544,1560,1600,1612)),
    *((1080,h) for h in (2160,2220,2240,2280,2310,2316,2340,2376,2400,2408,2412,2460,2520)),
    *((1440,h) for h in (2880,2960,3040,3088,3120,3168,3200,3216))})
_DE_PANTALLA=np.array([TEMAS[k][1] in ("Juegos","Capturas") for k in CLAVES])

def indicio(meta,exacto):
    """Cuánto apoya el propio archivo que sea una captura y no una foto.

    A camera writes its model, a screenshot has the exact size of a screen.
    Only tips the balance between two readings the network already finds
    possible. It never decides alone."""
    justa=tuple(sorted((int(meta.get("w",0)),int(meta.get("h",0))))) in _PANTALLAS
    if meta.get("dispositivo"):
        # Algunos móviles también firman sus capturas. Esas miden lo que su pantalla.
        return 1. if justa else .1
    if meta.get("exif") or not justa:
        return 1.
    return 24. if exacto else 8.

def dibujo_prueba():
    """Dibujo fijo con el que se comprueba el cálculo en cada equipo."""
    a=np.zeros((224,224,3),dtype=np.uint8)
    a[:,:,0]=np.arange(224)
    a[56:168,56:168,1]=200
    return a

class Ejemplos:
    """Una media, una base de LADO direcciones y una fila por ejemplo, con sus
    LADO bytes y los temas que le valen, un bit por cada uno de CLAVES."""
    def __init__(self,datos,dim):
        cabeza,fila=2*dim*(LADO+1),LADO+8
        n,resto=divmod(len(datos)-cabeza,fila)
        comprobar(VECINOS<=n<=60000 and not resto,"MODELO")
        a=np.frombuffer(datos[:cabeza],dtype="<f2").reshape(LADO+1,dim).astype("f")
        comprobar(np.all(np.isfinite(a)),"MODELO")
        self.media,self.base=a[0].copy(),a[1:].copy()
        t=np.frombuffer(datos[cabeza:],dtype=np.dtype([("v","i1",(LADO,)),("t","<u8")]))
        v=t["v"].astype("f")
        largo=np.linalg.norm(v,axis=1,keepdims=True)
        comprobar(largo.min()>0 and not (t["t"]>>np.uint64(len(CLAVES))).any(),"MODELO")
        self.v=v/largo
        self.t=((t["t"][:,None]>>np.arange(len(CLAVES),dtype=np.uint64))&np.uint64(1)).astype("f")
        self.t/=np.maximum(1,self.t.sum(1,keepdims=True))

    def reparto(self,v):
        """Los temas de los ejemplos más parecidos. Lo que falta hasta uno no es de ninguno."""
        q=self.base@(v-self.media)
        s=self.v@(q/max(1e-9,float(np.linalg.norm(q))))
        i=np.argsort(-s,kind="stable")[:VECINOS]
        e=np.exp((s[i]-s[i[0]])*CERCANIA)
        return (e/e.sum())@self.t[i]

class Clasificador:
    """Filas: los grupos, el fondo de las búsquedas con el umbral en su última
    casilla y el vector esperado del dibujo de prueba."""
    def __init__(self,datos,dim,ejemplos):
        n=len(GRUPOS)
        comprobar(len(datos)==2*(n+2)*(dim+1),"MODELO")
        a=np.frombuffer(datos,dtype="<f2").reshape(-1,dim+1).astype("f")
        comprobar(np.all(np.isfinite(a)),"MODELO")
        self.dim=dim
        self.w=a[:n,:-1].copy()
        self.b=a[:n,-1].copy()
        self.fondo=a[n,:-1].copy()
        self.umbral=float(a[n,-1])
        self.patron=a[n+1,:-1].copy()
        comprobar(.3<=self.umbral<=.97,"MODELO")
        self.ejemplos=Ejemplos(ejemplos,dim)

    def reparto(self,v):
        """Parte de cada tema y parte de documento sensible."""
        comprobar(v.shape==(self.dim,),"ANALISIS")
        z=self.w@v+self.b
        temas=np.array([z[list(m)].max() for m in _MIEMBROS],dtype="f")
        todo=np.r_[temas,z[list(AJENOS)]]
        mayor=todo.max()
        e=np.exp(todo-mayor)
        p=e/e.sum()
        comprobar(np.all(np.isfinite(p)),"ANALISIS")
        # Los documentos sensibles no tienen ejemplos de ajuste. Se comparan
        # solo con otros papeles y se llevan su parte de esa carpeta.
        sensible=float(np.exp(z[list(SENSIBLE)].max()-mayor))
        papeles=float(np.exp(z[list(_PAPELES)].max()-mayor))
        p=(1-PARTE)*p[:len(CLAVES)]+PARTE*self.ejemplos.reparto(v)
        return p.astype("f"),sensible/(1+sensible+papeles)

    def apoyar(self,p,peso):
        """El reparto después de contar con el indicio del archivo."""
        if peso==1:
            return p
        q=np.where(_DE_PANTALLA,p*peso,p)
        return (q/max(1e-9,float(q.sum()+max(0.,1-float(p.sum()))))).astype("f")

    def decidir(self,p):
        """(tema, confianza 0-0,98). La carpeta manda y dentro gana su mejor tema."""
        carpetas=_CARPETA@p
        c=int(carpetas.argmax())
        k=CLAVES[int((p*_CARPETA[c]).argmax())]
        x,u=float(carpetas[c]),self.umbral
        valor=ACEPTA*x/u if x<u else ACEPTA+.30*(x-u)/(1-u)
        return k,round(min(.98,max(0.,valor)),3)

    @staticmethod
    def cerca(p,k):
        """El tema elegido y los otros dos más probables, para la segunda mirada."""
        orden=[CLAVES[i] for i in np.argsort(-p,kind="stable")[:3] if p[i]>=.002]
        return [k,*(x for x in orden if x!=k)][:3]

def parte(p,*claves):
    return float(sum(p[CLAVES.index(k)] for k in claves))
