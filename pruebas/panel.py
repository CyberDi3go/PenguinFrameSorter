"""El panel del asistente, de la orden a la galería, sin redes ni catálogo.

The engine and the gallery are stand-ins. Checks what the panel asks for, that a
change waits for the second AI and for the person, and that a new request stops it.
"""
import os,sys
from pathlib import Path
from types import SimpleNamespace as N
BASE=Path.cwd()
os.environ["PFSORTER_LIB"]=str(BASE/"build/barrera.so")
sys.path.insert(0,str(BASE/"pfsorter"))
from PyQt5.QtWidgets import QApplication,QPushButton
app=QApplication(["panel","-platform","offscreen"])
import asistente
from estilo import aplicar_tema
from galeria import Galeria
from conversacion import Conversacion
from temas import TEMAS
aplicar_tema("oscuro")

class Falsa:
    """Lo que el panel usa de la galería."""
    sitio,temas_de=Galeria.sitio,Galeria.temas_de
    decir_quien,nombre_bueno,separar,persona=Galeria.decir_quien,Galeria.nombre_bueno,Galeria.separar,Galeria.persona
    def __init__(self):
        self.nombres={k:t[1] for k,t in TEMAS.items()}
        self.res=dict(personas=[["p1","Marcos",9],["p2","",4],["p3","Ana",5]],caras=True)
        self.filas,self.filtros,self.k,self.total,self.revision=[],{},0,0,1
        self.lugar=self.sitio()
        self.interior=N(currentIndex=lambda:1)
        self.marcado=False
        self.todos=N(isChecked=lambda:self.marcado,setChecked=lambda v:setattr(self,"marcado",v))
        self.lista=N(selectAll=lambda:setattr(self,"elegidas",list(range(len(self.filas)))))
        self.elegidas=[]
        self.crecidas=0
    def indices(self):
        return self.elegidas
    def filtro(self):
        return dict(self.filtros,lugar=self.lugar)
    def ir_a_resultado(self,lugar):
        self.lugar,self.filtros=lugar,dict(lugar[5])
        self.total=dueno.hay
        self.filas=[dict(gid=f"g{i}",u=f"u{i}",ruta=f"{i}.png") for i in range(min(48,self.total))]
        self.revision+=1
        self.ultimo_filtro=self.filtro()
        self.elegidas,self.marcado=[],False
    def crecer(self):
        self.crecidas+=1
    def quitar_seleccion(self):
        self.elegidas=[]

class Dueno:
    """La ventana y el motor. Apunta cada petición y contesta lo que se le prepara."""
    def __init__(self):
        self.galeria=Falsa()
        self.stack=N(currentIndex=lambda:2)
        self.bcharla=N(setChecked=lambda v:None)
        self.bus=N(pedir=self.pedir)
        self.info,self.disponible,self.trabajando,self.memoria,self.ocultar={},True,False,False,False
        self.tarjeta,self.hay,self.pasos,self.hechas=True,0,[],[]
        self.siguientes=[]
        self.galeria.owner=self
        self.salen=["p2"]
    def __getattr__(self,n):
        if n in ("plegar","marcar_seccion","pagina_actual","resultados","burbuja","recordar","exportar","ejecutar"):
            return lambda *a,**k:None
        raise AttributeError(n)
    def hay_segunda(self):
        return True
    def usar_grafica(self):
        return self.tarjeta
    def calcular_con(self):
        return dict(grafica=self.tarjeta,potencia="auto")
    def potencia(self):
        return "auto"
    def pedir(self,op,hecho,**q):
        self.hechas.append((op,q))
        if op=="cotejo_estado":
            hecho(self.siguientes.pop(0))
    def peticion(self,op,**q):
        self.hechas.append((op,q))
        if op=="cotejar":
            return dict(total=self.por_mirar,hechos=0,nuevas=0,acabado=not self.por_mirar)
        return {"consulta":dict(total=self.hay),"categoria":dict(k=900),"accion":dict(cambios=1),
                "cara":dict(hechas=1,caras=[],dudosas=0,persona="p3") if q.get("accion")=="asignar" else {},
                "detalle":dict(personas=self.salen)}[op]

dueno=Dueno()
c=Conversacion(dueno)
textos=lambda:[w.text() for w in (c.cuerpo.layout().itemAt(i).widget() for i in range(1,c.cuerpo.layout().count())) if hasattr(w,"text")]
botones=lambda:{b.text():b for b in c.acciones.findChildren(QPushButton)} if c.acciones is not None else {}
def pide(frase,hay,mirar,siguientes=(),**orden):
    """Una petición ya entendida. Devuelve lo que se le ha pedido al motor."""
    dueno.hay,dueno.por_mirar,dueno.siguientes,dueno.hechas=hay,mirar,list(siguientes),[]
    c.ofrecer([])
    c.frase=frase
    c.cumplir(frase,dict(asistente.VACIA,**orden))
    return [op for op,_ in dueno.hechas]
def paso():
    c.mirar_cotejo()
def dato(op):
    return next(q for o,q in reversed(dueno.hechas) if o==op)

# Buscar. La comprobación recibe el filtro entero, también que solo son vídeos.
assert pide("vídeos donde salgan delfines",0,3,[dict(total=3,hechos=1,nuevas=1,acabado=False),dict(total=3,hechos=3,nuevas=1,acabado=True)],
            orden="ver",fotos="todas",tipo="video",busca="delfines")==["consulta","cotejar"]
f=dato("cotejar")["filtro"]
assert f["tipo"]=="video" and f["pedidos"]==[dict(frase="delfines",cotejo=2)] and f==dato("consulta")["filtro"]
assert textos()[-1].startswith("Miro una a una 3") and dueno.galeria.lugar==dueno.galeria.sitio()
dueno.hay=1
paso()
assert dueno.galeria.lugar!=dueno.galeria.sitio()
paso()
assert c.cotejo is None and textos()[-1]=="Comprobado. Aquí tienes 1 vídeo de «delfines»."
# Lo que no debe salir también se comprueba, aunque solo se nombre una carpeta.
pide("perros sin gente",7,0,orden="ver",fotos="todas",carpeta="Perros",sin="gente")
f=dato("cotejar")["filtro"]
assert f["k"]==12 and f["pedidos"]==[dict(sin="gente",cotejo=2)] and textos()[-1]=="Aquí tienes 7 fotos y vídeos sin «gente» en «Perros»."
# Dos personas a la vez.
assert pide("fotos de Marcos y Ana",4,0,orden="ver",fotos="todas",persona="Marcos")==["consulta"]
f=dato("consulta")["filtro"]
assert (f["persona"],f["junto"],f.get("alguien"))==("p1",["p3"],None) and textos()[-1]=="Aquí tienes 4 fotos y vídeos con Marcos y Ana.",textos()[-1]
# «Que no estén borrosas» quita las borrosas. Antes las buscaba.
pide("perros que no estén borrosos",4,0,orden="ver",fotos="todas",carpeta="Perros")
f=dato("consulta")["filtro"]
assert (f["sin_calidad"],f.get("calidad"))==("Borrosa",None) and textos()[-1]=="Aquí tienes 4 fotos y vídeos en «Perros», sin las borrosas.",(f,textos()[-1])
# Lo que mide el archivo, y las personas que no deben salir.
pide("borra los vídeos de más de 5 minutos",3,0,orden="apartar",fotos="todas",tipo="video")
f=dato("consulta")["filtro"]
assert f["medidas"]==dict(duracion=[300,0]) and textos()[-1].startswith("Voy a apartar 3 vídeos de más de 5 min."),(f,textos()[-1])
pide("fotos verticales de más de 20 megas",3,0,orden="ver",fotos="todas")
assert dato("consulta")["filtro"]["medidas"]==dict(forma="vertical",peso=[20<<20,0]) and textos()[-1]=="Aquí tienes 3 fotos y vídeos en vertical de más de 20 MB.",textos()[-1]
pide("perros sin Ana",3,0,orden="ver",fotos="todas",carpeta="Perros",sin="Ana")
f=dato("consulta")["filtro"]
assert f["fuera"]==["p3"] and not any("sin" in p for p in f.get("pedidos",[])) and textos()[-1]=="Aquí tienes 3 fotos y vídeos sin «Ana» en «Perros».",(f,textos()[-1])
pide("Ana y Marcos sin nadie más",3,0,orden="ver",fotos="todas",persona="Ana")
f=dato("consulta")["filtro"]
assert (f["persona"],f["junto"],f["solos"])==("p3",["p1"],True) and textos()[-1]=="Aquí tienes 3 fotos y vídeos con Ana y Marcos, sin nadie más.",(f,textos()[-1])
# Lo que no va de fotos se contesta sin buscar nada.
dueno.galeria.datos=dict(carpetas=[dict(n=9),dict(n=0),dict(n=2)],propias=[dict(n=4)])
assert pide("¿cuántas carpetas hay?",0,0,orden="contar",fotos="todas")==[] and textos()[-1]=="Hay 3 carpetas con fotos.",textos()[-1]
assert pide("cuántas personas hay",0,0,orden="contar",fotos="todas")==[] and textos()[-1]=="Hay 3 personas, 2 con nombre.",textos()[-1]
assert pide("fotos en las que salgo yo",0,0,orden="ver",fotos="todas",busca="salgo yo")==[] and textos()[-1].startswith("No sé quién eres tú."),textos()[-1]
assert pide("borra las que no sirvan",9,9,orden="apartar",fotos="todas")==[] and textos()[-1].startswith("Dime cuáles."),textos()[-1]
# «Las más recientes» son por fecha. Con una cantidad no se sigue buscando.
assert pide("las 3 fotos más recientes de gatos",3,0,orden="ver",fotos="todas",busca="gatos",cuantas=3)==["consulta"]
assert {k:dato("consulta")["filtro"]["pedidos"][0][k] for k in ("tope","fecha")}==dict(tope=3,fecha=1) and "primero las más recientes" in textos()[-1]
# Con el procesador se comprueba al buscar, pero no se hace esperar para un cambio.
dueno.tarjeta=False
pide("un faro",2,0,orden="ver",fotos="todas",busca="un faro")
assert dato("cotejar")["filtro"]["pedidos"][0]["cotejo"]==1
assert "cotejar" not in pide("mueve los faros a Faros",2,9,orden="mover",fotos="todas",busca="un faro",destino="Faros") and "Mover" in botones()
# Con la tarjeta, antes de mover se miran todas. Nada cambia hasta que se confirma.
dueno.tarjeta=True
mudanza=dict(orden="mover",fotos="todas",busca="un faro",destino="Faros")
assert pide("mueve los faros a Faros",5,4,[dict(total=4,hechos=2,nuevas=1,acabado=False),dict(total=4,hechos=4,nuevas=2,acabado=True)],**mudanza)==["cotejar"]
assert textos()[-1]=="Antes miro una a una 4 que podrían serlo…" and not botones()
paso()
assert not botones()
paso()
assert textos()[-2:]==["Comprobado.","Voy a mover 5 fotos y vídeos de «un faro» a la carpeta nueva «Faros». Son las que están elegidas. Suelta las que no quieras."]
assert len(dueno.galeria.elegidas)==5 and "accion" not in [o for o,_ in dueno.hechas]
botones()["Mover"].click()
q=dato("accion")
assert q["accion"]=="mover" and q["k"]==900 and q["grupos"]==["g0","g1","g2","g3","g4"] and "Hecho. 5" in textos()[-1]
# Otra petición a mitad de la comprobación la para, y no se ofrece mover nada.
pide("mueve los faros a Faros",5,4,[dict(total=4,hechos=4,nuevas=4,acabado=True)],**mudanza)
c.enviar("fotos de gatos")
paso()
assert c.cotejo is None and "cotejo_fin" in [o for o,_ in dueno.hechas] and "cotejo_estado" not in [o for o,_ in dueno.hechas] and not botones()
c.terminar()
# Si la segunda IA deja de contestar, solo se propone lo que ya estaba claro.
pide("mueve los faros a Faros",2,4,[dict(total=4,hechos=1,nuevas=0,acabado=True)],**mudanza)
paso()
assert "Voy a mover 2" in textos()[-1]
# Si no queda ninguna, no se propone nada.
pide("mueve los faros a Faros",0,1,[dict(total=1,hechos=1,nuevas=0,acabado=True)],**mudanza)
assert textos()[-1]=="Antes miro otra que podría serlo…"
paso()
assert "No he cambiado nada" in textos()[-1] and not botones()
# Un nombre casi igual a otro que ya existe es ese otro.
for dicho,puesto in (("Marcso","Marcos"),("Marta","Marta")):
    dueno.galeria.elegidas=[0]
    dueno.galeria.filas=[dict(gid="g0",u="u0",ruta="0.png")]
    pide("este es "+dicho,1,0,orden="llamar",fotos="elegidas",destino=dicho)
    assert dato("cara")==dict(persona="p2",accion="nombrar",nombre=puesto),dato("cara")
# Si la cara ya era de otra persona, cambia solo esa foto y no el nombre de todas las demás.
for salen in (["p1"],["p1","p2"]):
    dueno.salen,dueno.galeria.elegidas=salen,[0]
    pide("esta es Ana",1,0,orden="llamar",fotos="elegidas",destino="Ana")
    assert dato("cara")==dict(accion="asignar",persona="",grupos=["g0"],nombre="Ana"),dato("cara")
# «No es Ana» separa esas fotos de ella, sin moverlas de carpeta.
dueno.galeria.elegidas=[0]
assert pide("esta no es Ana",1,0,orden="quitar",fotos="elegidas",persona="Ana")==["cara"]
assert dato("cara")==dict(accion="separar",persona="p3",grupos=["g0"]) and textos()[-1]=="Hecho. Ya no están con Ana."
print("PANEL_OK")
