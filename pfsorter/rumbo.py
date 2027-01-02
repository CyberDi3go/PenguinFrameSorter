"""Cuánto lleva y cuánto le queda al trabajo entero. Solo cuentas, sin rutas ni nombres."""
import os

# Partes de un análisis y segundos por elemento mientras este equipo no da los suyos.
RITMOS=dict(leer=.02,aux=.01,mirar=.6,juntar=.002,parecer=.002,caras=.15,reunir=.001,cotejar=.0005,dudar=max(1.5,24/max(1,os.cpu_count()/2)))
# Las que la segunda IA mira otra vez, y lo que tarda con ellas frente a la primera vez.
OTRA,RITMO_OTRA=.17,.85
RITMOS["otra"]=RITMOS["dudar"]*RITMO_OTRA
PARTES={"Firmas, SHA-256 y bytes":"leer","Auxiliares":"aux","Clasificando por temas":"mirar","Muestra visual":"mirar",
        "Relacionando archivos que van juntos":"juntar","Buscando caras":"caras","Juntando las caras iguales":"reunir","Similares y personas":"parecer",
        "Comprobando el inventario de origen":"cotejar","La segunda IA repasa las fotos":"dudar",
        "La segunda IA mira otra vez las más difíciles":"otra"}
# Comienzo y anchura de cada fase en las demás tareas.
TRAMOS={"exportacion":{"Comprobando el inventario de origen":(0,.08),"Copias y verificación":(.08,.8),"Comprobación final de las rutas":(.88,.12)},
        "agrupar":{"Buscando caras":(0,.95),"Juntando las caras iguales":(.95,.05)},
        "prever_orden":{"Comprobando el inventario de origen":(0,.5),"Decidiendo el sitio de cada archivo":(.5,.5)},
        "simulacion":{"Simulación de copias":(0,1)},
        "aplicar_orden":{"Moviendo cada archivo a su carpeta":(0,1)},"deshacer_orden":{"Devolviendo cada archivo a su sitio":(0,1)}}

class Rumbo:
    """Cuánto lleva y cuánto le queda al trabajo entero, y no solo a la fase en curso.

    Each part costs its items times the seconds per item measured here. Until
    a part has run, a saved or a rough pace stands in for it. The bar never
    goes back, and no time is given before the classifier has a real pace."""
    def __init__(self,operacion,ritmos,caras=False,conocidas=0,otra=False):
        self.operacion=operacion
        self.medidos=set(ritmos)&set(RITMOS)
        self.ritmos={**RITMOS,**{k:float(ritmos[k]) for k in self.medidos}}
        self.partes=["dudar",*["otra"]*otra] if operacion=="repaso" else ["leer","aux","mirar","juntar",*["caras","reunir"]*caras,"parecer","cotejar"]
        self.n={}
        self.conocidas=conocidas
        self.parte=""
        self.fraccion=0.

    def fase(self,nombre,total):
        k=PARTES.get(nombre)
        # Que no haya difíciles también cuenta: ya no falta nada.
        if k in self.partes and (total or k=="otra"):
            self.parte=k
            self.n[k]=total

    def faltan(self,k,a):
        """Elementos que aún hay que procesar de verdad en una parte."""
        total=self.cuantos(k,a)
        if self.parte==k and PARTES.get(a["fase"])!=k:
            return 0
        if self.parte==k:
            quedan=total-a["hechos"]
            return max(0,min(quedan,self.nuevas(total)-a["hechos"]+a["reusados"])) if k=="mirar" else max(0,quedan)
        if self.partes.index(k)<self.partes.index(self.parte):
            return 0
        return self.nuevas(total) if k=="mirar" else total

    def nuevas(self,total):
        return max(0,total-self.conocidas)

    def cuantos(self,k,a):
        if k=="otra":
            # Hasta que se sabe, las que suelen ser.
            return self.n.get(k,round(OTRA*self.n.get("dudar",0)))
        fotos=self.n.get("mirar",self.n.get("leer",0))
        return self.n.get(k,self.n.get("leer",0) if k=="cotejar" else fotos if k in ("mirar","juntar","caras","parecer") else 0)

    def medir(self,a,dt):
        """Devuelve la fracción hecha y los segundos que faltan, o None si aún no se saben."""
        if self.operacion not in ("analisis","repaso"):
            tramo=TRAMOS.get(self.operacion,{}).get(a["fase"])
            if not tramo or not a["total"]:
                return self.fraccion,None
            hecho=min(1,a["hechos"]/a["total"])
            atras=sum(tramo)<=self.fraccion
            self.fraccion=max(self.fraccion,tramo[0]+tramo[1]*hecho)
            if dt<6 or a["hechos"]<8:
                return self.fraccion,None
            fase=dt/hecho
            return self.fraccion,int(fase*(1-hecho)+(0 if atras else fase*(1-sum(tramo))/tramo[1]))
        if not self.parte:
            return self.fraccion,None
        k=self.parte
        reales=a["hechos"]-(a["reusados"] if k=="mirar" else 0)
        if PARTES.get(a["fase"])==k and dt>6 and reales>=8:
            self.ritmos[k]=dt/reales
            self.medidos.add(k)
            if k=="dudar" and "otra" not in self.medidos:
                self.ritmos["otra"]=self.ritmos[k]*RITMO_OTRA
        queda=sum(self.faltan(p,a)*self.ritmos[p] for p in self.partes)
        todo=sum(self.cuantos(p,a)*self.ritmos[p] for p in self.partes)
        if todo:
            self.fraccion=max(self.fraccion,1-queda/max(todo,queda))
        seguro=bool(self.medidos&{k,"dudar"}) if k in ("dudar","otra") else "mirar" in self.medidos or not self.faltan("mirar",a)
        return self.fraccion,int(queda) if seguro else None
