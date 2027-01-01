"""De un vector de imagen a un tema y una confianza. Solo numpy y una matriz fija.

Each row of the matrix is one phrase group of clases.GRUPOS: a direction plus
a bias. The best group gives the topic its score and a softmax turns the
scores into shares that add up to one, with a few «none of these» groups
taking their part. The confidence of a folder is the sum of its topics.
Nothing is learnt here and nothing from the collection is kept.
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

def dibujo_prueba():
    """Dibujo fijo con el que se comprueba el cálculo en cada equipo."""
    a=np.zeros((224,224,3),dtype=np.uint8)
    a[:,:,0]=np.arange(224)
    a[56:168,56:168,1]=200
    return a

class Clasificador:
    """Filas: los grupos, el fondo de las búsquedas con el umbral en su última
    casilla y el vector esperado del dibujo de prueba."""
    def __init__(self,datos,dim):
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
        return p[:len(CLAVES)],sensible/(1+sensible+papeles)

    def decidir(self,p):
        """(tema, confianza 0-0,98). La carpeta manda y dentro gana su mejor tema."""
        carpetas=_CARPETA@p
        c=int(carpetas.argmax())
        k=CLAVES[int((p*_CARPETA[c]).argmax())]
        x,u=float(carpetas[c]),self.umbral
        valor=ACEPTA*x/u if x<u else ACEPTA+.30*(x-u)/(1-u)
        return k,round(min(.98,max(0.,valor)),3)

def parte(p,*claves):
    return float(sum(p[CLAVES.index(k)] for k in claves))
