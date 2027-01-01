"""Juntar las caras de una misma persona, mirando todas a la vez.

Cada cara empieza sola. Se unen los dos grupos que más se parecen entre sí, y
solo si cada uno es el mejor del otro. El parecido de dos grupos es la media de
todas sus caras, así que una cara dudosa no encadena a dos personas distintas.
"""
import collections
import numpy as np

UMBRAL,MARGEN=.44,.12     # Con caras sueltas se pide hasta MARGEN más de parecido.
LADO_CARAS=1280          # Tamaño de la foto de la que se recorta cada cara.
MEMORIA=8<<20             # Números por bloque. Acota la RAM con colecciones enormes.

class Caras:
    def __init__(self,vectores,fotos,fijas=()):
        """fotos: de qué foto sale cada cara. fijas: cara → grupo que ya decidió la persona."""
        n=len(vectores)
        V=np.asarray(vectores,dtype="f").reshape(n,-1)
        self.fotos=list(fotos)
        self.grupo=[[i] for i in range(n)]
        self.fija=[None]*n
        primera={}
        for i,p in dict(fijas).items():
            self.fija[i]=p
            if p in primera:
                self.grupo[primera[p]].append(i)
                self.grupo[i]=[]
            else:
                primera[p]=i
        # Lo que la persona separó no se vuelve a juntar.
        self.quieto=np.array([p is not None for p in self.fija],dtype=bool)
        self.veto=collections.defaultdict(set)
        self.S=np.zeros_like(V)
        self.N=np.zeros(n,dtype="f")
        for k,g in enumerate(self.grupo):
            if g:
                self.S[k]=V[g].sum(0)
                self.N[k]=len(g)
        self.en={k:{self.fotos[i] for i in g} for k,g in enumerate(self.grupo)}
    def vetar(self,a,b):
        self.veto[a].add(b)
        self.veto[b].add(a)
    def parecidos(self,filas,contra):
        """Parecido medio de cada fila con los grupos de «contra», ya con su margen."""
        n=self.N[contra]
        x=self.S[filas]@self.S[contra].T
        x/=self.N[filas,None]*n[None]
        x-=MARGEN/np.maximum(self.N[filas,None],n[None])
        x[np.ix_(self.quieto[filas],self.quieto[contra])]=-2
        sitio={k:j for j,k in enumerate(contra.tolist())}
        for i,f in enumerate(filas.tolist()):
            for k in (f,*self.veto.get(f,())):
                if k in sitio:
                    x[i,sitio[k]]=-2
        return x
    def bloques(self,filas,contra):
        paso=max(1,MEMORIA//max(1,len(contra)))
        for i in range(0,len(filas),paso):
            b=filas[i:i+paso]
            yield b,self.parecidos(b,contra)
    def juntar(self):
        """Va cediendo el turno. Al acabar, self.grupo tiene las caras de cada persona."""
        n=len(self.N)
        mejor=np.full(n,-1,dtype="i8")
        valor=np.full(n,-2,dtype="f")
        faltan=np.flatnonzero(self.N)
        while True:
            vivos=np.flatnonzero(self.N)
            if len(vivos)<2:
                return
            for b,x in self.bloques(faltan,vivos):
                mejor[b]=vivos[x.argmax(1)]
                valor[b]=x.max(1)
                yield
            a=vivos[(valor[vivos]>=UMBRAL)&(mejor[mejor[vivos]]==vivos)&(vivos<mejor[vivos])]
            if not len(a):
                return
            unidos,borrados,rotos=[],set(),[]
            for i in a.tolist():
                j=int(mejor[i])
                if self.en[i]&self.en[j]:
                    # Dos caras de una misma foto son de dos personas.
                    self.vetar(i,j)
                    rotos+=[i,j]
                    continue
                if self.fija[i] is None:
                    self.fija[i]=self.fija[j]
                    self.quieto[i]=self.quieto[j]
                self.grupo[i]+=self.grupo[j]
                self.en[i]|=self.en.pop(j)
                self.S[i]+=self.S[j]
                self.N[i]+=self.N[j]
                self.N[j]=0
                for k in self.veto.pop(j,()):
                    self.veto[k].discard(j)
                    self.vetar(i,k)
                self.grupo[j]=[]
                unidos.append(i)
                borrados.add(j)
            vivos=np.flatnonzero(self.N)
            unidos=np.array(unidos,dtype="i8")
            # Solo se recalcula lo que ha cambiado. El resto compara con los grupos nuevos.
            tocados=borrados|set(unidos.tolist())
            sueltos=np.array([k for k in vivos.tolist() if k not in tocados],dtype="i8")
            rehacer=[k for k in sueltos.tolist() if int(mejor[k]) in tocados]
            if len(unidos) and len(sueltos):
                for b,x in self.bloques(sueltos,unidos):
                    q=x.argmax(1)
                    v=x[np.arange(len(b)),q]
                    gana=v>valor[b]
                    mejor[b[gana]]=unidos[q[gana]]
                    valor[b[gana]]=v[gana]
                    yield
            faltan=np.array(sorted({*rehacer,*unidos.tolist(),*rotos}),dtype="i8")
