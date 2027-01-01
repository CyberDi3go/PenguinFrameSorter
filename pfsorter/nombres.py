"""Un nombre mal escrito que se parece mucho a otro ya puesto es ese otro.

Small typing slips are corrected to the name that already exists. When what was
typed is a common name in its own right, such as Mario next to María, nothing is
decided here and the person is asked.
"""
import re
import unicodedata

# Nombres corrientes. Solo sirven para no dar por errata un nombre de verdad.
CORRIENTES=frozenset("""
aaron abel abigail abraham ada adam adan adela adolfo adrian adriana agustin aida aina ainhoa aitana aitor alan alba albert
alberta alberto alejandra alejandro alex alexa alexander alexandra alexia alexis alfonso alfred alfredo alice alicia alma alonso alvaro
amalia amanda amaya amelia amy ana anabel andrea andreas andres andrew andy angel angela angeles angelica anita ann anna anne
annie antonia antonio ariadna ariel armando arturo ashley asier astrid asuncion aurora barbara beatriz begona belen ben benito benjamin
berta blanca borja brad brandon brenda brian bruno camila camilo candela carla carlo carlos carlota carmela carmelo carmen carol
carolina caroline catalina catherine cecilia celia cesar charles charlie charlotte chris christian christina clara claudia claudio clemente
concepcion consuelo cristian cristina cristobal cynthia dafne dan dani daniel daniela danna dario dave david dean debora deborah delia
denis denise diana diego dolores domingo dylan eddie edgar eduardo elena elia elias elisa elisabeth eliseo elizabeth ella ellen elsa
elvira emilia emiliano emilio emily emma enrique eric erica erik erika ernesto esperanza esteban estefania estela esther eugenia eugenio
eva evan fabian fabio fatima federico felipe felix fernanda fernando fidel florencia fran francesca francesco francis francisca francisco
frank gabriel gabriela gael gary gema gemma george gerard gerardo german gina gloria gonzalo grace graciela greta gregorio guillermo
gustavo hannah harry hector helen helena henry hugo ian ignacio iker ines ingrid inma irene iria iris isaac isabel isabella ismael
israel ivan jack jacob jaime james jane janet jason javier jean jennifer jenny jeremy jerry jesica jessica jesus jimena jimmy
joan joana joaquin joe joel john johnny jon jonas jonathan jordan jordi jorge jose josefa josefina joseph joshua juan juana juanjo
judit judith julen julia julian juliana julie julieta julio justin karen karim karina karl karla kate katherine kathy katia kelly
ken kevin kim kyle laia lara larry laura lauren lautaro lea leire leo leon leonardo leonor leticia lia lidia lila lily lina linda
lisa lola lorena lorenzo lourdes luca lucas lucia luciana luciano lucy luis luisa luka lukas luna luz lydia macarena magdalena maia
maite malena manolo manuel manuela mar marc marcela marcelo marco marcos margaret margarita maria mariam mariana mariano marie marina
mario marion marisa marisol mark marlene marta martha marti martin martina mary mateo matias matilde matt matthew mauricio mauro max
maya mercedes mia michael michel michelle miguel mikel mila milagros miranda miren miriam mohamed moises monica montserrat nadia naia
nancy naomi natalia natalie nathan nayara nell nerea nestor nick nicolas nicole nieves nil nina noa noah noel noelia noemi nora
norma nuria oihane oliver olivia olga omar oscar pablo paco paloma pamela patricia patricio patrick paul paula paulina paulo pedro
penelope pepa pepe peter petra pilar pol quique rafa rafael ramiro ramon raquel raul rebeca rebecca regina reina rene ricardo rita
robert roberta roberto robin rocio rodrigo roger rogelio roman romeo rosa rosalia rosana rosario rose ruben rut ruth ryan sabina
salma salvador samanta samantha samuel sandra santiago santos sara sarah saul sean sebastian selena sergi sergio silvia simon sofia
sol sole soledad sonia sophia sophie stella stephen steve steven susan susana tamara tania tatiana teo teodoro teresa thiago thomas
tim tina tom tomas tony trinidad tristan unai valentin valentina valeria valerie vanesa vera veronica vicente victor victoria vincent
violeta virginia viviana walter will william xavi xavier ximena yago yaiza yasmin yolanda zoe
papa mama abuelo abuela tio tia primo prima hermano hermana hijo hija padre madre novio novia amigo amiga vecino vecina
""".split())

def simple(s):
    s="".join(c for c in unicodedata.normalize("NFD",s.casefold()) if not unicodedata.combining(c))
    return re.findall(r"\w+",s)

def distancia(a,b,tope=2):
    """Letras de más, de menos, cambiadas o con el orden cruzado. Hasta tope+1."""
    if abs(len(a)-len(b))>tope:
        return tope+1
    antes,fila=None,list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nueva=[i]
        for j,y in enumerate(b,1):
            v=min(fila[j]+1,nueva[j-1]+1,fila[j-1]+(x!=y))
            if i>1 and j>1 and x==b[j-2] and a[i-2]==y:
                v=min(v,antes[j-2]+1)
            nueva.append(v)
        antes,fila=fila,nueva
    return min(fila[-1],tope+1)

def errata(escrita,buena):
    """Cuántas letras bailan si puede ser la misma palabra mal escrita, o -1."""
    if escrita==buena:
        return 0
    corta=min(len(escrita),len(buena))
    d=distancia(escrita,buena)
    return d if corta>=3 and d<=(1 if corta<7 else 2) else -1

def arreglar(nombre,puestos):
    """(nombre que ya existe o "", seguro). Sin seguridad hay que preguntarlo."""
    a=simple(nombre)
    if not a:
        return "",True
    candidatos=[]
    for n in puestos:
        b=simple(n)
        if a==b:
            return n,True
        if len(a)==len(b):
            ds=[errata(x,y) for x,y in zip(a,b)]
            if min(ds)>=0:
                # Un número distinto no es una errata: «Ana 1» y «Ana 2».
                if any(x!=y and (x.isdigit() or y.isdigit()) for x,y in zip(a,b)):
                    continue
                duda=any(d and (x in CORRIENTES or min(len(x),len(y))<4) for d,x,y in zip(ds,a,b))
                candidatos.append((sum(ds),n,not duda))
    if not candidatos:
        return "",True
    candidatos.sort(key=lambda c:c[0])
    empate=len(candidatos)>1 and candidatos[1][0]==candidatos[0][0]
    return candidatos[0][1],candidatos[0][2] and not empate
