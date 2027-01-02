"""El asistente entiende una petición escrita y la convierte en una orden.

ES · El modelo de lenguaje solo propone. Su respuesta sale con una forma fija y
aquí se descarta todo lo que no esté de verdad en la petición: una carpeta, un
nombre, una fecha o un tipo que nadie ha escrito. Nada se aplica desde aquí.
EN · The language model only proposes. Its answer has a fixed shape and anything
that is not really in the request is dropped here: a folder, a name, a date or a
type nobody wrote. Nothing is applied from here.
"""
import calendar
import datetime
import difflib
import hashlib
import json
import math
import re
import unicodedata
from temas import ACEPTA,CARPETAS,DUDA,TEMAS

ORDENES=("ver","contar","mover","quitar","apartar","conservar","desmarcar","deshacer","mirar","parecidas",
         "misma_persona","llamar","copiar","hablar")
# Necesitan una o más fotos elegidas.
CON_FOTOS=("mirar","parecidas","misma_persona","llamar")
AMBITOS=("todas","estas","elegidas")
CALIDADES={"borrosa":"Borrosa","oscura":"Oscuras","pequeña":"Resolución baja","baja":"Baja calidad"}
TOPE=400
# Todos los campos de una orden y su valor cuando nadie dice nada.
VACIA=dict(orden="hablar",fotos="todas",busca="",sin="",texto="",carpeta="",destino="",persona="",tipo="",
           desde="",hasta="",calidad="",cuantas=0)

GUIA="""Eres el asistente de una aplicación que ordena fotos y vídeos en carpetas. Convierte la petición en una orden JSON. La persona puede escribir en español o en inglés, con faltas o de forma coloquial. Escribe solo los campos que la petición menciona.

"orden":
- ver: enseñar, abrir, buscar o encontrar fotos, o preguntar dónde están.
- contar: decir cuántas hay.
- mover: llevar fotos a una carpeta, corregir su carpeta o crear una carpeta con ellas.
- quitar: sacarlas de su carpeta o decir que no son de ahí, sin nombrar otra.
- apartar: borrar, eliminar, tirar o descartar.
- conservar: marcarlas como buenas o favoritas.
- desmarcar: quitar esa marca.
- deshacer: anular el último cambio, dejarlo como estaba, decir que ha sido un error.
- mirar: preguntar por lo que se ve en la foto elegida.
- parecidas: buscar otras fotos parecidas a la elegida, o con el mismo objeto o lugar.
- misma_persona: buscar más fotos de la persona que sale en la elegida.
- llamar: decir cómo se llama la persona de la foto elegida. El nombre va en "destino".
- copiar: ordenar de verdad los archivos en carpetas del disco, o exportar una copia ordenada a otro disco o carpeta del equipo.
- hablar: saludos, agradecimientos, preguntas sobre la aplicación o algo que no sea de fotos.

"fotos": todas (toda la colección, lo normal al buscar), estas (las que hay en pantalla: estas, esas, las de aquí, de estas solo…) o elegidas (las que ha elegido o adjuntado).
"busca": lo que se tiene que ver en la foto, con las palabras de la persona. Nunca fechas, nombres de personas, carpetas ni si es foto o vídeo.
"sin": lo que no debe verse.
"texto": palabras que están escritas dentro de la foto, cuando pide fotos o documentos donde ponga o diga algo.
"carpeta": carpeta en la que mirar, solo si la nombra. «En la playa» o «de noche» no son carpetas, van en "busca".
"destino": carpeta a la que van, con mover. Si no está en la lista, el nombre nuevo.
"persona": nombre de la persona que sale.
"tipo": video o foto, solo si pide uno de los dos en concreto.
"desde" y "hasta": AAAA-MM-DD, solo si dice una fecha.
"calidad": borrosa, oscura, pequeña (poca resolución) o baja (mala calidad, poco detalle, que se ven mal).
"cuantas": máximo de fotos, si dice un número."""

EJEMPLOS=(
 ("","busca gatos en el sofá",dict(orden="ver",fotos="todas",busca="gatos en el sofá")),
 ("","abre la carpeta de coches",dict(orden="ver",fotos="todas",carpeta="Coches")),
 ("","cuántos vídeos tengo de conciertos",dict(orden="contar",fotos="todas",busca="conciertos",tipo="video")),
 ("","fotos de julio de 2021 en la montaña",dict(orden="ver",fotos="todas",busca="montaña",desde="2021-07-01",hasta="2021-07-31")),
 ("","las fotos de Pablo con bici",dict(orden="ver",fotos="todas",busca="bici",persona="Pablo")),
 ("","pasa las fotos de martillos a Herramientas",dict(orden="mover",fotos="todas",busca="martillos",destino="Herramientas")),
 ("En pantalla hay 24 fotos.","de estas solo las que salga un árbol",dict(orden="ver",fotos="estas",busca="árbol")),
 ("En pantalla hay 24 fotos.","haz una carpeta nueva con ellas que se llame Viaje a Roma",dict(orden="mover",fotos="estas",destino="Viaje a Roma")),
 ("En pantalla hay 24 fotos. Ha elegido 1.","esta es de aviones",dict(orden="mover",fotos="elegidas",destino="Aviones")),
 ("En pantalla hay 24 fotos. Ha elegido 1.","esto no va aquí",dict(orden="quitar",fotos="elegidas")),
 ("En pantalla hay 24 fotos. Ha elegido 1.","de qué color es la puerta?",dict(orden="mirar",fotos="elegidas")),
 ("En pantalla hay 24 fotos. Ha elegido 1.","dónde más sale este señor",dict(orden="misma_persona",fotos="elegidas")),
 ("En pantalla hay 24 fotos. Ha elegido 1.","es mi primo Juan",dict(orden="llamar",fotos="elegidas",destino="Juan")),
 ("","sácame los vídeos del barco",dict(orden="ver",fotos="todas",busca="barco",tipo="video")),
 ("","ponme las de antes de 2012",dict(orden="ver",fotos="todas",hasta="2011-12-31")),
 ("","tira todas las que estén movidas",dict(orden="apartar",fotos="todas",calidad="borrosa")),
 ("","fotos de pájaros con poca calidad",dict(orden="ver",fotos="todas",busca="pájaros",calidad="baja")),
 ("","documentos donde ponga garantía",dict(orden="ver",fotos="todas",texto="garantía")),
 ("","un vídeo en el que se vea una bici roja",dict(orden="ver",fotos="todas",busca="bici roja",tipo="video")),
 ("","las que salgan sillas muévelas a una carpeta llamada Muebles",dict(orden="mover",fotos="todas",busca="sillas",destino="Muebles")),
 ("En pantalla hay 24 fotos. Ha elegido 1.","cuántos platos hay?",dict(orden="mirar",fotos="elegidas")),
 ("En pantalla hay 24 fotos. Ha elegido 1.","busca más de este jarrón",dict(orden="parecidas",fotos="elegidas")),
 ("En pantalla hay 24 fotos. Ha elegido 6.","de estas aparta las que estén borrosas",dict(orden="apartar",fotos="elegidas",calidad="borrosa")),
 ("","uy, no quería hacer eso",dict(orden="deshacer")),
 ("","buenas tardes",dict(orden="hablar")),
)

def simple(s):
    s="".join(c for c in unicodedata.normalize("NFD",s.casefold()) if not unicodedata.combining(c))
    return " ".join(re.findall(r"\w+",s))

def compacto(d):
    return json.dumps(d,ensure_ascii=False,separators=(",",":"))

def situacion(pantalla,elegidas):
    partes=[]
    if pantalla:
        partes.append("En pantalla hay "+str(pantalla)+(" foto." if pantalla==1 else " fotos."))
    if elegidas:
        partes.append("Ha elegido "+str(elegidas)+".")
    return " ".join(partes)

def _lista(valores):
    return " | ".join('"\\"'+v+'\\""' for v in valores)

def _admisible(nombre):
    """Un nombre con signos de la gramática no entra en ella. Se busca por palabras."""
    return bool(nombre) and not re.search(r'["\\\x00-\x1f\x7f]',nombre)

def gramatica(carpetas,gente):
    """La red no puede escribir otra cosa. Las carpetas y nombres salen de listas."""
    gente=[n for n in gente if _admisible(n)]
    campos=[("busca","texto"),("sin","texto"),("texto","texto"),("carpeta","carpeta"),("destino","texto")]
    if gente:
        campos.append(("persona","persona"))
    campos+=[("tipo","tipo"),("desde","fecha"),("hasta","fecha"),("calidad","calidad"),("cuantas","numero")]
    r=['root ::= "{\\"orden\\":" orden ( ",\\"fotos\\":" fotos )?'+
       "".join(' ( ",\\"'+k+'\\":" '+v+" )?" for k,v in campos)+' "}"']
    r.append("orden ::= "+_lista(ORDENES))
    r.append("fotos ::= "+_lista(AMBITOS))
    r.append("carpeta ::= "+_lista([n for n in carpetas if _admisible(n)]))
    if gente:
        r.append("persona ::= "+_lista(gente))
    r.append("tipo ::= "+_lista(("foto","video")))
    r.append("calidad ::= "+_lista(CALIDADES))
    r.append(r'''fecha ::= "\"" [12] [0-9] [0-9] [0-9] "-" [01] [0-9] "-" [0-3] [0-9] "\""
numero ::= [1-9] [0-9]{0,3}
texto ::= "\"" letra{1,80} "\""
letra ::= [^"\\\x00-\x1f\x7f]''')
    return "\n".join(r)+"\n"

# La respuesta libre, para describir una foto o conversar.
GRAMATICA_LIBRE=r'''root ::= primera letra{1,900}
primera ::= [^\x00-\x20\x7f{}"[`]
letra ::= [^\x00-\x1f\x7f{}`]
'''

# Cómo marca cada modelo las instrucciones y los turnos.
PLANTILLAS={
 "ligera":("<|im_start|>system\n","<|im_end|>\n","<|im_start|>user\n","<|im_end|>\n<|im_start|>assistant\n"),
 "fuerte":("<bos><|turn>system\n","<turn|>\n","<|turn>user\n","<turn|>\n<|turn>model\n<|channel>thought\n<channel|>"),
}

def instrucciones(carpetas,gente,hoy,modelo="ligera"):
    """Partes fijas de la conversación: [(texto, es_control)]."""
    lista=", ".join(n for n in carpetas if _admisible(n))
    texto=GUIA+"\n\nHoy es "+hoy+".\nCarpetas: "+lista+"."
    gente=[n for n in gente if _admisible(n)][:200]
    if gente:
        texto+="\nPersonas: "+", ".join(gente)+"."
    sistema,fin,_,_=PLANTILLAS[modelo]
    partes=[(sistema,True),(texto,False),(fin,True)]
    for caso,frase,orden in EJEMPLOS:
        partes+=turno(caso,frase,modelo)
        partes+=[(compacto(orden),False),(fin,True)]
    return partes

def turnos(antes,caso,frase,modelo="ligera"):
    """La petición nueva, con la anterior delante para entender «¿y de gatos?»."""
    r=[]
    for anterior,orden in antes[-1:]:
        r+=[*turno("",anterior,modelo),(compacto(orden),False),(PLANTILLAS[modelo][1],True)]
    return r+turno(caso,frase,modelo)

SOBRE="""Esta vez contesta con palabras, en {0}, con una o dos frases cortas y claras, sin JSON ni listas. \
No inventes: si no lo sabes, dilo. La aplicación se llama Penguin Frame Sorter. Ordena fotos y vídeos por temas en este \
ordenador, sin internet, y nunca borra ninguna foto. El botón Ordenar mueve cada foto a la carpeta de su tema, o crea copias \
ordenadas en otro sitio, siempre con un resumen antes y con vuelta atrás. Aquí se le puede pedir que busque, cuente, mueva \
de carpeta, aparte, encuentre fotos parecidas o de una persona, responda sobre una foto elegida, deshaga un cambio o \
prepare la copia ordenada. No sabe de otras cosas, como el tiempo o las noticias."""
MIRAR="""Mira la foto y contesta a la pregunta con palabras, en {0}, en una o dos frases, sin JSON. Di solo lo que se ve. \
Si no se distingue, dilo."""

def libre(frase,ingles,foto=None,modelo="ligera"):
    """Una respuesta con palabras. Con foto, sobre lo que se ve en ella."""
    texto=(MIRAR if foto else SOBRE).format("inglés" if ingles else "español")
    _,_,antes,luego=PLANTILLAS[modelo]
    r=[(antes,True)]
    if foto:
        r.append(foto)
    return r+[("\n"+texto+"\n\n"+frase,False),(luego,True)]

# Segunda mirada a una foto poco clara. Aquí la red no conversa, solo elige un tema.
REPASO="""Mira la foto y elige la carpeta a la que pertenece por lo que es lo principal en ella. \
Responde solo con el nombre de la carpeta. Si ninguna le va bien, responde Ninguna."""
_ACLARAN={4:"captura de pantalla de una aplicación, web, chat o escritorio",
 6:"imagen de un videojuego, aunque parezca real",
 7:"documento, carta, gráfico o página",
 273:"notas escritas a mano",
 272:"tique o factura",
 9:"imagen con texto de broma",
 271:"dibujo, pintura, ilustración o cartel",
 281:"ropa, muebles, juguetes y cosas que no están en otra",
 253:"electrodomésticos, cámaras, teléfonos y máquinas",
 282:"herramientas y material de taller",
 8:"campo, bosque, ríos, nieve",
 1:"una o pocas personas",
 211:"varias personas juntas o un evento",
 291:"no se distingue nada"}
ELEGIBLES={t[1]:k for k,t in TEMAS.items() if t[3] not in ("ref","priv")}

# Comprobar lo que encuentra una búsqueda. Ve la foto y contesta si sale lo buscado.
COTEJO="""Compruebas resultados de un buscador de fotos. Te dicen qué se busca y ves una foto. Responde Sí solo si eso se ve de \
verdad en la foto. Si es otra cosa parecida o no se ve, responde No."""
SI_NO='root ::= "Sí" | "No"\n'
# Entre las pocas carpetas que la primera IA ve posibles.
ENTRE="""Eres un archivero de fotos muy preciso. Ves una foto y unas pocas carpetas posibles. Fíjate en qué es lo principal \
de la foto, lo que alguien diría que enseña, y elige la carpeta que mejor le va. Responde solo con el nombre de la carpeta."""
# La más precisa ve todas las carpetas, con nombres que dicen sin rodeos qué va en cada una.
PRECISO="""Eres un archivero de fotos muy preciso. Miras una foto y decides en qué carpeta la buscaría su dueño. Fíjate primero en \
si es una foto, un videojuego, un dibujo, un papel o una captura de pantalla, y después en qué es lo principal. Una \
persona o un animal que se ve bien manda sobre el lugar donde está. No te dejes llevar por cosas pequeñas o del fondo. Si salió \
borrosa, movida u oscura pero se adivina qué es, decide por lo que se adivina."""
DIRECTA="Responde solo con el nombre de la carpeta."
# De un vídeo se enseñan varios momentos juntos.
VARIOS="La imagen junta varios momentos de un mismo vídeo. Decide por el vídeo entero, sin contar los títulos y créditos. "
ALGUNO="La imagen junta varios momentos de un mismo vídeo. Basta con que se vea en uno. "
# Si entre las dos no lo tienen claro, describe la foto antes de elegir. Así acierta más.
DESPACIO="""Escribe primero en una frase corta qué es lo principal de la foto. Después, en otra línea, solo el nombre de la \
carpeta."""
_LITERAL={
 12:("Perros",""),
 221:("Gatos",""),
 13:("Loros","loros, cacatúas y periquitos"),
 14:("Aves","cualquier otra ave que se vea bien"),
 229:("Animales","mamíferos, peces, corales, insectos, arañas y reptiles, también telarañas y nidos"),
 1:("Personas","una o pocas personas, de cerca o de cuerpo entero, aunque estén haciendo algo o llevando algo, también manos, pies, tatuajes y ropa puesta"),
 211:("Grupos y fiestas","mucha gente, conciertos, teatro, deporte, bodas, desfiles, fuegos artificiales"),
 232:("Montaña","montañas y volcanes como tema principal"),
 231:("Playa y mar","costa, playa, mar, islas"),
 234:("Cielo","cielo, nubes, puestas de sol, arcoíris, rayos"),
 233:("Plantas","plantas, flores, hojas, setas y árboles de cerca"),
 8:("Bosque, campo y nieve","campo, bosque, jardines, ríos, lagos, cascadas, cuevas, desierto, nieve"),
 235:("Astronomía","luna, estrellas, galaxias, cielo negro con puntos de luz"),
 236:("Cohetes","cohetes, naves espaciales, astronautas"),
 237:("Telescopios","telescopios, observatorios, radiotelescopios"),
 241:("Edificios, calles y puentes","edificios por fuera, ciudades, ruinas, puentes, monumentos, carreteras, paredes y puertas"),
 243:("Interiores","habitaciones y locales por dentro"),
 261:("Coches","coches, camiones, autobuses, tractores y sus partes, también por dentro"),
 262:("Motos y bicis","motos, bicicletas, patinetes"),
 263:("Aviones","aviones, helicópteros y globos, también por dentro"),
 264:("Barcos y trenes","barcos, kayaks, góndolas, trenes, tranvías, también por dentro, y vías de tren"),
 5:("Ordenadores y servidores","ordenadores, portátiles, monitores y servidores enteros"),
 251:("Teclados y audio","teclados, ratones, auriculares, micrófonos, altavoces"),
 255:("Chips y placas","placas, tarjetas, discos, chips sueltos"),
 254:("Cables y conectores","cables, enchufes, conexiones y postes eléctricos"),
 256:("Impresión 3D","piezas impresas en 3D, impresoras 3D, modelos en un programa 3D"),
 253:("Máquinas y aparatos","electrodomésticos, cámaras, teléfonos, televisores y máquinas, aunque su pantalla enseñe otra cosa"),
 6:("Videojuegos","imagen de dentro de un videojuego, aunque parezca una foto"),
 252:("Consolas y mandos","consolas, mandos, recreativas"),
 4:("Capturas","captura de pantalla de un móvil, tableta, ordenador o reloj, de una web, chat o videollamada"),
 9:("Memes","imagen con texto de broma"),
 271:("Dibujos","dibujos, pinturas, murales, grafitis, ilustraciones, logotipos. Una estatua o una escultura no"),
 7:("Documentos","documentos impresos, libros, revistas, folletos, carteles, portadas, gráficos, mapas"),
 273:("Apuntes","notas escritas a mano, pizarras"),
 272:("Recibos","tiques y facturas"),
 10:("Comida y bebida","platos, fruta, verdura, bebidas, mesas puestas para comer"),
 282:("Herramientas","herramientas, tornillos y material de taller"),
 283:("Cajas y paquetes","cajas y embalajes"),
 284:("Minerales y fósiles","piedras sueltas, minerales, meteoritos, fósiles, esqueletos de dinosaurio"),
 281:("Objetos","ropa, joyas, relojes, muebles, instrumentos, juguetes, peluches, estatuas y esculturas, señales, botellas, adornos y cualquier otra cosa"),
 291:("Hechas sin querer","solo si no se distingue nada: el bolsillo, un dedo delante, todo negro o blanco, un borrón sin forma")}
# Lo que se ve en una captura, si no se sabe que lo es.
DE_CAPTURA=(*(k for k,t in TEMAS.items() if t[0]=="documentos"),281)
# Cómo se juntan las dos IA. Cuenta lo que reparte cada mirada de la segunda y, al final, lo
# que reparte la primera, según las miradas que haya. Después se suma lo de cada grupo de
# carpetas: la segunda ve juegos, dibujos y animales de más, y edificios y objetos de menos.
# Ajustado con 3 147 fotos y vídeos públicos y comprobado una sola vez con otras 600.
# How both AIs are combined: a weight per look, the first AI last, plus an offset per group.
PESOS=((.73,.85),(.57,.17,.84),(.38,.13,.32,.76))
SUMAS=dict(animales=(-.79,-.77,-.83),personas=(-.39,-.43,-.61),paisajes=(.13,.12,.39),espacio=(-.7,-.68,-.49),
           ciudad=(1.92,1.86,1.75),vehiculos=(-.04,-.08,.11),tecnologia=(-.24,-.2,-.07),videojuegos=(-1.14,-1.04,-1.06),
           pantalla=(-.87,-.85,-.78),documentos=(-.48,-.49,-.56),comida=(-.02,-.03,-.01),objetos=(1.29,1.25,1.),
           sinquerer=(1.32,1.34,1.16))
# Cuatro momentos de un vídeo en una misma imagen le parecen un juego aunque no lo sean.
EN_VIDEO=dict(videojuegos=-2.)
# Con esta seguridad basta una mirada.
FIRME=.95
_TEMA_DE={n:k for k,(n,_) in _LITERAL.items()}

def _renglones(temas,aclaran=_ACLARAN):
    return "\n".join("- "+TEMAS[k][1]+(": "+aclaran[k] if k in aclaran else "") for k in temas)
def _forma(nombres):
    return "root ::= "+" | ".join('"'+n+'"' for n in nombres)+"\n"

def reparto(nombres,describe=False):
    """Los nombres entre los que la red reparte su respuesta. Con la primera línea vacía describe antes la foto."""
    return "\n"*describe+"\n".join(nombres)

def miradas(modelo="ligera"):
    """Lo que se le puede preguntar a la segunda IA sobre una foto, con sus instrucciones
    y la forma de la respuesta: el nombre de un tema o «Ninguna», uno de unos pocos, o sí o no.

    La más precisa reparte su respuesta entre todas las carpetas. «otra» se las enseña en el
    orden contrario, para que el orden no cuente."""
    a,b,_,_=PLANTILLAS[modelo]
    lista=["- "+": ".join(filter(None,_LITERAL[k])) for k in ELEGIBLES.values()]
    corta=REPASO+"\nCarpetas:\n"+_renglones(ELEGIBLES.values()),_forma((*ELEGIBLES,"Ninguna"))
    return {k:([(a,True),(texto,False),(b,True)],forma) for k,(texto,forma) in dict(
        elegir=(PRECISO+"\nCarpetas:\n"+"\n".join(lista),reparto(_TEMA_DE)) if modelo=="fuerte" else corta,
        otra=(PRECISO+"\nCarpetas:\n"+"\n".join(lista[::-1]),reparto(reversed(_TEMA_DE))) if modelo=="fuerte" else corta,
        entre=(ENTRE,_forma(ELEGIBLES)),
        cotejar=(COTEJO,SI_NO)).items()}

def entre(temas):
    """Pregunta y respuestas posibles con las carpetas que la primera IA ve más probables."""
    return "\nCarpetas posibles:\n"+_renglones(sorted(temas)),_forma(TEMAS[k][1] for k in temas)

def es_reparto(lista):
    """Si lo que llega de otro proceso son temas que existen, sin repetir, y la parte de cada uno."""
    return type(lista) is list and len(lista)<=len(ELEGIBLES) and \
        all(type(x) is list and len(x)==2 and type(x[0]) is int and x[0] in TEMAS and type(x[1]) in (int,float) and 0<=x[1]<=1.001 for x in lista) and \
        len({k for k,_ in lista})==len(lista)

def juntar(primera,vistas,menos=(),varios=False):
    """Tema que sale de juntar lo que reparte la primera IA y cada mirada de la segunda, y su seguridad.

    Cada reparto es una lista de (tema, parte). Gana un grupo de carpetas y, dentro de él, su
    mejor tema. Los de «menos» no cuentan, porque la persona ha dicho que ahí no va.
    Con «varios», lo que ha visto la segunda son momentos de un vídeo en una misma imagen."""
    partes=[dict(v) for v in (*vistas,primera)]
    # Lo que la primera deja fuera ya era casi nada, así que solo se igualan los de la segunda.
    todo=[sum(d.values()) or 1 for d in partes[:-1]]+[1]
    def puntos(temas):
        return sum(p*math.log(sum(d.get(k,0) for k in temas)/n+.003) for p,d,n in zip(PESOS[len(vistas)-1],partes,todo))
    grupos={}
    for k in ELEGIBLES.values():
        if k not in menos:
            grupos.setdefault(TEMAS[k][0],[]).append(k)
    z={g:puntos(temas)+SUMAS[g][len(vistas)-1]+(EN_VIDEO.get(g,0) if varios else 0) for g,temas in grupos.items()}
    mejor=max(z,key=z.get)
    return max(grupos[mejor],key=lambda k:puntos([k])),1/sum(math.exp(x-z[mejor]) for x in z.values())

def mirar(modelo,base,texto,forma,primera,varios,preguntar):
    """La respuesta de una segunda mirada, su seguridad y lo que ha repartido en cada pregunta.
    «preguntar(base,texto,forma)» la hace.

    La ligera acierta más con pocas carpetas. La más precisa reparte siempre entre todas, y si
    junto a «primera», lo que repartió la primera IA, no queda claro, describe la foto y
    reparte otra vez. Con «varios», la imagen junta momentos de un vídeo. La descripción no
    se guarda ni sale del proceso."""
    aviso=(ALGUNO if base=="cotejar" else VARIOS) if varios else ""
    if modelo!="fuerte" or base=="cotejar":
        return (*preguntar(base,aviso+texto,forma),[])
    def vista(base,pide,describe=False):
        nombres=_TEMA_DE if base=="elegir" else reversed(_TEMA_DE)
        _,parte=preguntar(base,"\n"+aviso+pide,reparto(nombres,describe))
        return [[_TEMA_DE[n],round(x,4)] for n,x in parte.items() if x>=.0005]
    if base=="otra":
        vistas=[vista("otra",DIRECTA)]
        k,seguro=juntar(primera,vistas,varios=varios)
    else:
        vistas=[vista("elegir",DIRECTA)]
        k,seguro=juntar(primera,vistas,varios=varios)
        if seguro<FIRME:
            vistas.append(vista("elegir",DESPACIO,True))
            k,seguro=juntar(primera,vistas,varios=varios)
    return TEMAS[k][1],seguro,vistas

def busca(frase):
    """Pregunta y respuestas posibles para comprobar si en la foto sale lo que se busca."""
    return "\nSe busca: "+frase,SI_NO

def decidir(probables,valor,tema,ia="ligera",pantalla=False):
    """Tema que se da por bueno tras la segunda mirada. Siempre hay uno.

    «probables» son los temas de la primera IA, del más al menos probable, y «valor»
    la seguridad del primero. La ligera solo decide entre los probables, y solo si la
    primera dudaba. Si la primera no veía nada, vale lo que diga la segunda. Con la más
    precisa, «tema» ya cuenta con las dos.
    Con «pantalla», el archivo mide lo que una pantalla. La segunda no lo sabe, así que un
    calendario o un reloj no sacan la foto de Capturas."""
    tema=tema or ELEGIBLES["Otros objetos"]
    if not probables:
        return tema
    if ia=="fuerte":
        return probables[0] if valor>=ACEPTA and pantalla and probables[0]==4 and tema in DE_CAPTURA else tema
    return tema if valor<DUDA or tema in probables and valor<ACEPTA else probables[0]

def turno(caso,frase,modelo="ligera"):
    _,_,antes,luego=PLANTILLAS[modelo]
    return [(antes,True),((caso+"\n" if caso else "")+frase,False),(luego,True)]

# Comprobaciones ------------------------------------------------------------
_MESES=("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
        "january february march april may june july august september october november december")
_TIEMPO=set((" ".join(_MESES)+""" setiembre ene feb mar abr jun jul ago sep sept oct nov dic hoy ayer anteayer semana
   mes ano anos verano invierno otono primavera navidad navidades today yesterday week month year years summer winter
   autumn fall spring christmas adelante onwards onward""").split())
_VIDEO=set("video videos clip clips pelicula peliculas grabacion grabaciones movie movies".split())
_ANTES=set("antes despues pasado pasada pasados pasadas anterior anteriores posterior posteriores ultimo ultima ultimos ultimas before after last past previous".split())
_FOTO=set("foto fotos fotografia fotografias imagen imagenes photo photos picture pictures pic pics image images".split())
_CALIDAD={"borrosa":"borros desenfoc movid nitid blur unsharp focus",
          "oscura":"oscur subexpues dark underexp","pequeña":"resolucion pixel low","baja":""}
_ESTAS=set("""estas estos esas esos ellas ellos las los aqui pantalla resultados encontradas todas todos these those
   them here results""".split())
_ESTA=set("esta este esto esa ese eso la lo elegida elegidas seleccionada seleccionadas adjunta this that it selected".split())
_RELLENO=set("""foto fotos fotografia fotografias imagen imagenes video videos la el las los de del en un una unos unas
   mi mis todas todos todo que con y photo photos picture pictures pic pics image images the of in my all a carpeta folder tema""".split())

def palabras(texto):
    """Palabras de un texto leído o pedido, sin acentos, plurales ni letras sueltas."""
    return {_singular(p) for p in simple(texto).split() if 2<=len(p)<=40}

def huellas(texto,clave):
    """Huellas de 32 bits de las palabras de un texto, sin repetir."""
    return {int.from_bytes(hashlib.blake2b(p.encode("utf-8"),digest_size=4,key=clave).digest(),"little")
            for p in palabras(texto)}

def esenciales(texto):
    """«Las facturas de la luz» sin «las», «de» ni «la», si queda algo."""
    return " ".join(p for p in simple(texto).split() if p not in _ARTICULOS) or texto

_ARTICULOS=set("el la los las lo un una unos unas de del al a en y o e u con por para que the an of in and or to for on with".split())

def _singular(p):
    if len(p)>4 and p.endswith("es") and p[-3] not in "aeiou":
        return p[:-2]
    if len(p)>3 and p.endswith("s"):
        p=p[:-1]
    # «Coche» y «coches», «juguete» y «juguetes» acaban igual.
    return p[:-1] if len(p)>3 and p.endswith("e") and p[-2] not in "aeiou" else p

_RELLENO|={_singular(p) for p in _RELLENO}

def _raices(s):
    return [_singular(p) for p in simple(s).split()]

def nombrada(frase,nombre):
    """El nombre está en la frase, también en singular o sin sus palabras cortas."""
    f=_raices(frase)
    n=_raices(nombre)
    if not n:
        return False
    if any(f[i:i+len(n)]==n for i in range(len(f)-len(n)+1)):
        return True
    largas=[p for p in n if len(p)>3 and p not in ("otro","otra","other")]
    return bool(largas) and largas[0] in f and not simple(nombre).startswith(("otro","otra","other"))

# «Capturas de pantalla» y «pantallazos» son las capturas.
_CAPTURAS=re.compile(r"^(?:las? |mis? )?(?:capturas?(?: de (?:la )?pantalla)?|pantallazos?)$")
def carpeta_de(texto,carpetas):
    """Carpeta cuyo nombre es justo este texto, sin artículos ni «fotos de»."""
    t=[_singular(p) for p in _CAPTURAS.sub("capturas",simple(texto)).split() if p not in _RELLENO]
    for n in carpetas:
        if t and t==[_singular(p) for p in simple(n).split() if p not in _RELLENO]:
            return n
    return ""

def carpeta_cerca(texto,carpetas):
    """Como la anterior, y también «playa» para «Playa y mar» si ninguna otra la nombra."""
    t=[_singular(p) for p in simple(texto).split() if p not in _RELLENO]
    suyas=[n for n in carpetas if t and t in [[_singular(p) for p in simple(x).split() if p not in _RELLENO] for x in re.split(r",| y | e | and ",n)]]
    return carpeta_de(texto,carpetas) or (suyas[0] if len(suyas)==1 else "")

# Palabras de uso común para cada tema. Las primeras nombran el tema entero y las
# segundas solo una parte, que además se tiene que ver en la foto.
_CONCEPTOS={
 5:("ordenador|computadora|computador|pc|servidor|computer|server|ordenador y servidor|equipo informatico",
    "portatil|laptop|notebook|torre|sobremesa|desktop|rack|macbook|servidor en rack"),
 255:("componente|componente de ordenador|componente de pc|componente informatico|pieza de ordenador|pieza de pc|hardware|component|computer component|computer part|pc part",
    "placa base|placa madre|motherboard|tarjeta grafica|grafica|gpu|graphic card|video card|procesador|cpu|processor|memoria ram|ram|disco duro|hard drive|ssd|fuente de alimentacion|power supply|ventilador|circuito|placa electronica|circuit board|chip"),
 254:("cable|conector|cable y conector|cableado|connector|wire|wiring","enchufe|regleta|plug|cable de red|cable usb|usb cable|ethernet|hdmi|latiguillo"),
 256:("impresion 3d|impresion y diseno 3d|diseno 3d|impreso en 3d|impresa en 3d|cosa impresa en 3d|3d print|3d printing|3d printed|3d printing and design|3d design",
    "impresora 3d|3d printer|pieza impresa|pieza impresa en 3d|modelo 3d|3d model|filamento|filament|render 3d|3d render"),
 251:("periferico|periferico y audio|peripheral","teclado|keyboard|raton|mouse|auricular|casco|headphone|headset|altavoz|speaker|microfono|microphone|webcam"),
 253:("aparato|aparato electronico|dispositivo electronico|electronica|gadget|device|electronic device|electronic",
    "movil|telefono|telefono movil|phone|smartphone|tablet|impresora|printer|television|televisor|tele|tv|camara|camera|reloj|watch|radio|router|microonda|microwave|nevera|lavadora"),
 6:("videojuego|juego|partida|videogame|video game|gameplay|game",""),
 252:("consola|mando|mando de consola|consola y mando|controller|gamepad|game controller|game console",
    "playstation|xbox|nintendo|game boy|joystick"),
 12:("perro|dog|puppy|cachorro|perrito",""),
 221:("gato|cat|kitten|gatito",""),
 13:("loro|parrot|guacamayo|macaw|periquito|cacatua|papagayo|cotorra","guacamayo azul|cacatua blanca"),
 14:("otra ave","aguila|eagle|gaviota|seagull|pato|duck|paloma|pigeon|buho|owl|gorrion|sparrow|flamenco|cisne|swan|gallina|chicken"),
 229:("otro animal","caballo|horse|vaca|cow|oveja|sheep|conejo|rabbit|tortuga|turtle|pez|fish|serpiente|snake|insecto|insect|mariposa|butterfly|elefante|elephant|leon|lion|tigre|tiger|mono|monkey|rana|frog|lagarto|lizard|ardilla|squirrel"),
 232:("montana|mountain|sierra","cumbre|pico|volcan|volcano"),
 231:("playa|mar|costa|playa y mar|beach|sea|coast|ocean|oceano","ola|wave|arena|sand"),
 234:("cielo|nube|nube y cielo|sky|cloud","atardecer|puesta de sol|sunset|amanecer|sunrise|arcoiris|rainbow|rayo|lightning|tormenta|storm"),
 233:("flor|planta|flor y planta|flower|plant","rosa|rose|girasol|sunflower|tulipan|tulip|cactu|seta|mushroom|arbol|tree"),
 8:("naturaleza|naturaleza y viaje|nature|paisaje|landscape","bosque|forest|cascada|waterfall|rio|river|lago|lake|campo|desierto|desert|nieve|snow"),
 235:("astrofotografia|espacio|astrophotography|space|astronomia|astronomy","galaxia|galaxy|nebulosa|nebula|estrella|star|via lactea|milky way|luna|moon|planeta|planet|eclipse|cometa"),
 236:("cohete|rocket|misil","lanzamiento|launch|transbordador|space shuttle"),
 237:("telescopio|telescope",""),
 241:("edificio|calle|calle y edificio|ciudad|building|street|city","rascacielo|skyscraper|iglesia|church|castillo|castle|puente|bridge|casa|house"),
 243:("interior|interiore|habitacion|interior de casa|room|indoor","dormitorio|bedroom|cocina|kitchen|salon|living room|bano|bathroom|oficina|office"),
 261:("coche|carro|auto|automovil|car","furgoneta|van|camion|truck|autobus|bus|taxi|todoterreno|deportivo|coche deportivo|sport car"),
 262:("moto|bici|motocicleta|bicicleta|moto y bici|motorcycle|motorbike|bicycle|bike",""),
 263:("avion|plane|airplane|aircraft|aeronave","helicoptero|helicopter|avioneta|dron|drone|globo aerostatico"),
 264:("barco y tren","barco|boat|ship|velero|sailboat|lancha|tren|train|metro|locomotora|locomotive"),
 4:("captura|captura de pantalla|pantallazo|screenshot|screen capture","chat|conversacion|conversation|conversacion de whatsapp|whatsapp|mensaje|message|telegram|escritorio|web|pagina web"),
 9:("meme",""),
 271:("dibujo|ilustracion|drawing|illustration|comic|caricatura|anime|cartoon","logo|logotipo|boceto|sketch|cuadro|pintura|painting"),
 7:("papel|documento impreso","contrato|contract|carta|letter|formulario|form|folleto|libro|book|periodico|newspaper|mapa|map|diploma|certificado"),
 273:("apunte|nota a mano|escrito a mano|letra a mano|handwriting|handwritten note|handwritten","pizarra|whiteboard|cuaderno|notebook escrito"),
 272:("recibo|ticket|tique|factura|receipt|invoice|bill",""),
 10:("comida|bebida|comida y bebida|food|drink|plato|meal","pizza|hamburguesa|burger|tarta|cake|cafe|coffee|cerveza|beer|vino|wine|fruta|fruit|pan|bread|paella|sushi|ensalada|salad|helado|ice cream|carne|pasta"),
 282:("herramienta|tool","martillo|hammer|destornillador|screwdriver|taladro|drill|alicate|plier|llave inglesa|wrench|sierra electrica"),
 284:("mineral y fosil|fosil y mineral|mineral and fossil|fossil and mineral",
    "mineral|fosil|roca|piedra|meteorito|cristal de cuarzo|cuarzo|geoda|amatista|trilobite|ammonite|amonite|esqueleto de dinosaurio|fossil|rock|stone|meteorite|quartz|geode|amethyst|dinosaur skeleton"),
 283:("caja|paquete|caja y paquete|caja de carton|box|package|parcel|cardboard box",""),
 291:("foto sin querer|foto hecha sin querer|foto hecha por error|foto accidental|accidental photo|photo taken by accident",""),
 211:("grupo|fiesta|grupo de gente|grupo y fiesta|group of people|party|crowd|multitud","boda|wedding|concierto|concert|cumpleano|birthday"),
 1:("cara|retrato|cara y retrato|selfie|portrait|face","bebe|baby|nino|autorretrato|nina|child|hombre|man|mujer|woman|anciano"),
}
# Palabras que abarcan varios temas. Las de un grupo entero salen de sus carpetas.
_VARIOS={"ave":(13,14),"pajaro":(13,14),"bird":(13,14),"animal":(12,221,13,14,229),"mascota":(12,221),"pet":(12,221),
 "persona":(1,211),"gente":(1,211),"people":(1,211),"person":(1,211),"documento":(7,272,273),"document":(7,272,273),
 "vehiculo":(261,262,263,264),"vehicle":(261,262,263,264),"tecnologia":(5,251,255,254,256,253),"technology":(5,251,255,254,256,253),
 "gaming":(6,252)}
_indice=None

def concepto(frase):
    """(temas, entero) de una frase que solo nombra una cosa conocida, o ((), False).

    With «entero» every accepted item of those topics is an answer. Otherwise
    the thing itself must also be seen in the picture."""
    global _indice
    if _indice is None:
        clave=lambda s:" ".join(_raiz(p) for p in simple(s).split() if p not in _ARTICULOS)
        _indice={clave(w):(k,True) for w,k in _VARIOS.items()}
        for n in (1,0):
            for k,listas in _CONCEPTOS.items():
                _indice.update({clave(w):((k,),n==0) for w in listas[n].split("|") if w})
    t=[_raiz(p) for p in simple(frase).split() if p not in _ARTICULOS]
    while t and t[0] in _FOTOS_DE:
        t.pop(0)
    entera=_indice.get(" ".join(t))
    if entera:
        return entera
    partes=[p for p in re.split(r"\s*,\s*(?:(?:y|e|o|u|and|or)\s+)?|\s+(?:y|e|o|u|and|or|&)\s+",frase.strip(" .")) if p]
    if 1<len(partes)<=6:
        # «Perros y gatos» son las de unos y las de otros. Cada foto está en un solo tema.
        cada=[concepto(p) for p in partes]
        if all(ks and entero for ks,entero in cada):
            return tuple(sorted({k for ks,_ in cada for k in ks})),True
        return (),False
    return (),False

_MALA=re.compile(r"""\s*(?:\b(?:con|de|y|que\s+tengan?|with|of|in|having)\s+)*\b(?:muy\s+|very\s+)?(?:
   (?:baja|mala|poca|menos|menor|peor|p[eé]sima|low|bad|poor|worst)\s+(?:calidad|definici[oó]n|nitidez|quality|definition)|
   (?:poco|menos|little|low|few)\s+details?\b|(?:poco|menos)\s+detalles?\b|poco\s+detallad[oa]s?|pixelad[oa]s?|pixelated|
   que\s+(?:se\s+ve[ai]?n?\s+(?:(?:muy\s+)?mal|fatal|horribles?|de\s+pena)|no\s+(?:se\s+ve[ai]?n?|salen?|salieron|han\s+salido|quedaron|est[aá]n?)\s+bien)|that\s+look\s+(?:bad|awful|terrible))\b""",re.I|re.X)

def mala_calidad(frase):
    """«Astrofotografía con poco detalle» busca astrofotografía y además pide mala calidad."""
    resto=" ".join(_MALA.sub(" ",frase).split())
    return resto,resto!=" ".join(frase.split())

def abre_carpeta(frase):
    """«La carpeta de coches» es esa carpeta. «Coches» es todo lo que enseñe uno."""
    return bool(re.search(r"\b(carpetas?|subcarpetas?|folders?|[aá]lbum(?:e?s)?|abre|abrir|open|qu[eé] hay en|what'?s in)\b",frase,re.I))

def busqueda(frase,carpetas=()):
    """Temas que acompañan a una frase buscada, en la forma de un pedido."""
    temas,entero=concepto(frase)
    if carpetas:
        temas,entero={*temas,*carpetas},True
    return dict(temas=sorted(temas)[:60],entero=entero) if temas else {}

def _raiz(p):
    """«Cable», «cables», «nube» y «nubes» acaban igual."""
    p=_singular(p)
    return p[:-1] if len(p)>3 and p.endswith("e") else p

_FOTOS_DE=set("foto fotografia imagen video photo picture image todo toda all".split())

_PEDIR=set("""busca buscar buscame muestra muestrame ensename ensena dame quiero ver encuentra encuentrame ponme saca
   sacame hay algun alguna find show search me for ahora now mucha muchas mucho muchos cuanta cuantas cuanto cuantos how many""".split())
# Palabras que cierran lo que se busca. Lo demás que rodea a la cosa la describe.
_CORTA=set("""a al hacia para y que pero sin salvo excepto cuando pasa pasalas pasalos mueve muevelas muevelos ponlas ponlos
   metelas metelos mete crea haz carpeta carpetas folder llamada llamado llame hay tengo tienes tenemos salen sale salga
   salgan estan esta estas este estos hice saque hicimos tome mayor to into and but without except when where move put
   create called named have do did i we you from del desde hasta entre durante taken""".split())

_SALIR=set("""donde haya hay salga salgan sale salen aparezca aparezcan aparece aparecen se vea vean ve ven tenga tengan
   cuales cual where there is are showing shows show having containing contain contains""".split())

_TENGO=set("tengo tienes tenemos tiene hice hicimos saque sacamos do did have i".split())

def sin_relleno(frase):
    """Lo que se busca, sin «fotos de», «enséñame», «tengo» ni signos."""
    t=re.findall(r"[\w'-]+",frase)
    while len(t)>1 and simple(t[-1]) in _TENGO:
        t.pop()
    while len(t)>1 and simple(t[0]) in _RELLENO|_PEDIR|_SALIR|_ESTAS|{"with","solo","solamente","unicamente","only","just"}|_TENGO-{"i"}:
        t.pop(0)
    while t and simple(t[-1]) in _RELLENO:
        t.pop()
    return " ".join(t)

def completar(frase,busca):
    """Recuperar los detalles que la red se deja: «coches» vuelve a ser «coches rojos»."""
    trozos=re.findall(r"[\w'-]+|[^\w\s]",frase)
    raices=[_singular(simple(p)) for p in trozos]
    pedidas=[r for r in _raices(busca) if r not in _RELLENO]
    lugares=[i for i,r in enumerate(raices) if r in pedidas]
    if not lugares:
        return ""
    a,b=lugares[0],lugares[-1]
    def sigue(i):
        p=simple(trozos[i]) if 0<=i<len(trozos) else ""
        return bool(p) and p not in _CORTA and p not in _TIEMPO and not p.isdigit()
    while sigue(b+1):
        b+=1
    while b>a and simple(trozos[b]) in _RELLENO|{"en","por","in","on","at","with"}:
        b-=1
    return " ".join(trozos[a:b+1])

def con_lo_de_antes(frase,palabra):
    """«Pantallas rotas» empieza en «pantallas», aunque lo que falte sea «rotas»."""
    t=re.findall(r"[\w'-]+",frase)
    a=t.index(palabra) if palabra in t else 0
    b=a
    while a and (p:=simple(t[a-1])) not in _RELLENO|_PEDIR|_SALIR|_CORTA|_ARTICULOS|_TIEMPO and _singular(p) not in _FOTOS_DE and not _VERBO.match(p) and not p.isdigit():
        a-=1
    return " ".join(t[a:b])

def corregida(frase,busca):
    """«Mi coxe azul» es un coche si la red lo lee así y la palabra escrita no existe para el programa."""
    dichas=_raices(frase)
    for p in re.findall(r"[^\W\d_]{4,}",busca):
        if _singular(simple(p)) in dichas or not concepto(p)[0]:
            continue
        for q in re.findall(r"[^\W\d_]{4,}",frase):
            a,b=simple(p),simple(q)
            if (a[0]==b[0] and b not in _RELLENO|_CORTESIA|_PEDIR|_CORTA and not _VERBO.match(b) and not concepto(q)[0] and
                    difflib.SequenceMatcher(None,a,b).ratio()>.65):
                frase=frase.replace(q,p)
                break
    return frase

_ULTIMA=lambda a,m:calendar.monthrange(a,m)[1]

def fechas(frase,hoy):
    """Las fechas que nombra la frase, sin pasar por la red. («», «») si no hay."""
    frase=re.sub(r"\b((?:19|20)\d\d)([/.-])(\d{1,2})\2(\d{1,2})\b",r"\4/\3/\1",frase)
    # «Del 5-10 de mayo» son varios días y «del 10-5», uno de mayo. «3-2», a secas, no es una fecha.
    frase=re.sub(r"(?<![\d/.-])(\d{1,2})\s?[-–]\s?(\d{1,2})(?= (?:de |of )?(?:"+"|".join(" ".join(_MESES).split())+r")\b)",r"\1 al \2",frase,flags=re.I)
    frase=re.sub(r"\b(del?l?|al|el|d[ií]a|on|the) (\d{1,2})[/-](\d{1,2})(?![\d/-]| al )",lambda x:x[1]+" "+x[2]+" "+_MESES[0].split()[int(x[3])-1] if x[1].lower()!="de" and 0<int(x[3])<13 and 0<int(x[2])<32 else x[0],frase,flags=re.I)
    s=" "+re.sub(r"\b(\d{1,2})(?:st|nd|rd|th|º|o|er)\b",r"\1",simple(frase))+" "
    # «Desde 2020 hasta hoy» no acaba nunca, y no es solo hoy.
    s,abierta=re.subn(r" (?:hasta|a|y|until|till|to|and) (?:hoy(?: en dia)?|ahora|el presente|la actualidad|today|now)(?= )","",s)
    a0,m0,d0=(int(x) for x in hoy.split("-"))
    dia=datetime.date(a0,m0,d0)
    mes={p:i%12+1 for nombres in _MESES for i,p in enumerate(nombres.split())}
    mes.update(setiembre=9,ene=1,feb=2,abr=4,jun=6,jul=7,ago=8,sep=9,sept=9,oct=10,nov=11,dic=12)
    texto=lambda a,b:(a.isoformat(),b.isoformat())
    # «Junio del año pasado» y «el verano del año pasado» son de ese año, y no el año entero.
    partes="|".join([*mes,"verano","summer","invierno","winter","primavera","spring","otono","autumn","navidad(?:es)?","christmas"])
    if re.search(r" (?:"+partes+r") ",s):
        for clave,a in (("(?:el )?ano pasado|last year",a0-1),("este ano|this year",a0)):
            s=re.sub(r" (?:(?:del|de|of|from) )?(?:"+clave+r") (?:(?:en|in) ("+partes+r") )?",lambda x:" "+(x[1]+" " if x[1] else "")+"de "+str(a)+" ",s)
    for clave,n in ((" anteayer ",2),(" ayer ",1),(" yesterday ",1),(" hoy ",0),(" today ",0)):
        if clave in s:
            x=dia-datetime.timedelta(days=n)
            return texto(x,x)
    for clave,ini,fin in ((" esta semana | this week ",dia-datetime.timedelta(days=dia.weekday()),dia),
            (" semana pasada | last week ",dia-datetime.timedelta(days=dia.weekday()+7),dia-datetime.timedelta(days=dia.weekday()+1)),
            (" este mes | this month ",dia.replace(day=1),dia),
            (" mes pasado | last month ",(dia.replace(day=1)-datetime.timedelta(days=1)).replace(day=1),dia.replace(day=1)-datetime.timedelta(days=1)),
            (" este ano | this year ",dia.replace(month=1,day=1),dia),
            (" ano pasado | last year ",datetime.date(a0-1,1,1),datetime.date(a0-1,12,31))):
        if re.search(clave,s):
            return texto(ini,fin)
    # Cada fecha de la frase, como un intervalo. «Del 3 al 10 de julio» lleva el mes en la segunda.
    nombres="|".join(sorted(mes,key=len,reverse=True))
    s=re.sub(r" (\d{1,2}) (al|a|y|o|to|and|or|through|hasta) (?:el |the )?(\d{1,2}) ((?:de |of )?(?:"+nombres+r")\b(?: (?:de |del )?(?:19|20)\d\d)?)",r" \1 \4 \2 \3 \4",s)
    s=re.sub(r" ("+nombres+r") (\d{1,2}) (to|and|or|through) (\d{1,2})(?= )(?! (?:"+nombres+r")\b)",r" \1 \2 \3 \1 \4",s)
    puntos=[]
    patron=(r"(?:(\d{1,2}) (?:de |of )?)?\b("+nombres+r")\b(?: (\d{1,2})(?: |$))?(?: ?(?:de |del |of )?((?:19|20)\d\d))?"
            r"|\b(\d{1,2}) (\d{1,2}) ((?:19|20)\d\d)\b|\b((?:19|20)\d\d)\b")
    for x in re.finditer(patron,s):
        d,n,d2,a,dd,mm,aa,solo=x.groups()
        try:
            if solo:
                puntos.append((datetime.date(int(solo),1,1),datetime.date(int(solo),12,31),True))
            elif dd:
                u=datetime.date(int(aa),int(mm),int(dd))
                puntos.append((u,u,True))
            else:
                if n in ("may","mar","sep","march") and not a and not d:
                    continue
                m=mes[n]
                v=int(a) if a else a0 if m<=m0 else a0-1
                d=d or d2
                puntos.append((datetime.date(v,m,int(d)),)*2+(bool(a),) if d else
                              (datetime.date(v,m,1),datetime.date(v,m,_ULTIMA(v,m)),bool(a)))
        except ValueError:
            return "",""
    if not puntos:
        for x,ini,fin in ((" verano | summer ",(6,21),(9,22)),(" invierno | winter ",(12,21),(3,20)),
                          (" primavera | spring ",(3,20),(6,21)),(" otono | autumn | fall ",(9,22),(12,21)),
                          (" navidad(es)? | christmas ",(12,20),(1,7))):
            if re.search(x,s) and re.search(" (pasad[oa]|ultim[oa]|est[ea]|last|this) ",s):
                v=a0-1 if datetime.date(a0,*ini)>dia else a0
                b=datetime.date(v+(ini>fin),*fin)
                return texto(datetime.date(v,*ini),b)
        return "",""
    a,b,con=puntos[0]
    if len(puntos)>1:
        fin=puntos[-1]
        # «Entre marzo y mayo de 2022»: el año del final vale para los dos.
        if not con and fin[2] and a.year!=fin[0].year:
            a=a.replace(year=fin[0].year-(a.month>fin[0].month),day=min(a.day,28) if a.month==2 else a.day)
        return texto(a,fin[1])
    for x,ini,fin in ((" verano | summer ",(6,21),(9,22)),(" primavera | spring ",(3,20),(6,21)),
                      (" otono | autumn ",(9,22),(12,21)),(" invierno | winter ",(12,21),(3,20)),
                      (" navidad(es)? | christmas ",(12,20),(1,7))):
        if re.search(x,s) and b-a>datetime.timedelta(days=300):
            return texto(datetime.date(a.year,*ini),datetime.date(a.year+(ini>fin),*fin))
    if re.search(" (antes|anterior(es)?|previas?|before|older|hasta|until) ",s):
        hasta=b if re.search(" (hasta|until) ",s) else a-datetime.timedelta(days=1)
        return "",hasta.isoformat()
    if abierta or re.search(" (despues|posterior(es)?|after|since|desde|partir|newer|adelante|onwards?) ",s):
        return (b+datetime.timedelta(days=1) if re.search(" (despues|posterior(es)?|after) ",s) else a).isoformat(),""
    return texto(a,b)

# Fiestas y estaciones. Solo son una fecha si la frase dice de qué año.
_EPOCAS=((r"nochevieja|noche vieja|fin de ano|new year ?s? eve|nye",(12,31),(1,1)),(r"nochebuena|noche buena|christmas eve",(12,24),(12,25)),
         (r"dia de ano nuevo|ano nuevo|new year ?s?(?: day)?",(1,1),(1,1)),(r"(?:dia de )?(?:los )?reyes(?: magos)?|epiphany",(1,5),(1,6)),
         (r"halloween",(10,31),(11,1)),(r"(?:dia de )?san valentin|valentine ?s?(?: day)?",(2,14),(2,14)),
         (r"semana santa|easter",-7,1),(r"carnaval(?:es)?|carnival",-52,-40),(r"navidad(?:es)?|christmas|xmas",(12,20),(1,7)),
         (r"verano|summer",(6,21),(9,22)),(r"invierno|winter",(12,21),(3,20)),(r"primavera|spring",(3,20),(6,21)),(r"otono|autumn|fall",(9,22),(12,21)))
_N=r"(\d{1,3}|una?|one|an?|dos|two|tres|three|cuatro|four|cinco|five|seis|six|siete|seven|ocho|eight|nueve|nine|diez|ten)"
_UNIDAD=r"(dias?|days?|semanas?|weeks?|mes(?:es)?|months?|anos?|years?)"
_DIAS="lunes martes miercoles jueves viernes sabado domingo monday tuesday wednesday thursday friday saturday sunday".split()
_ANTE=r"\b(?:(?:de|del|desde|en|durante|from|of|on|in|during|over) )?(?:(?:el|la|los|las|l|the) )?"

def _pascua(a):
    """Domingo de Pascua, con la cuenta de siempre para el calendario actual."""
    g,c=a%19,a//100
    h=(c-c//4-(8*c+13)//25+19*g+15)%30
    i=h-h//28*(1-29//(h+1)*((21-g)//11))
    m=i-(a+a//4+i+2-c+c//4)%7
    return datetime.date(a,3+(m+40)//44,1)+datetime.timedelta(days=m+28-31*((3+(m+40)//44)//4)-1)

def _menos_meses(dia,n):
    a,m=divmod(dia.year*12+dia.month-1-n,12)
    return datetime.date(a,m+1,min(dia.day,_ULTIMA(a,m+1)))

_CRIOS=set("ninos ninas bebes personas gente kids children people babies babys hombres mujeres perro gato".split())
def dicho_cuando(frase,hoy,nombres=(),gente=()):
    """(desde, hasta, la frase sin eso, las palabras quitadas) si dice el cuándo con otras palabras:
    «la nochevieja pasada», «hace dos semanas», «los últimos 3 meses», «el sábado» o «los años 90».

    «nombres» son los de las carpetas que dice la frase, que no cuentan como fecha."""
    nada="","",frase,set()
    dia=datetime.date(*map(int,hoy.split("-")))
    sueltas=frase.split()
    s,sitio="",[]
    for i,p in enumerate(sueltas):
        p=simple(p)
        sitio+=[i]*(len(p)+1)
        s+=p+" "
    for n in nombres:
        if simple(n):
            s=re.sub(r"\b"+re.escape(simple(n))+r"\b",lambda x:"·"*len(x[0]),s)
    def da(a,b,*trozos):
        # «Desde el verano de 2020» no acaba con el verano, y «antes de Navidad de 2022» no empieza.
        ini=min(t.start() for t in trozos if t)
        x=re.search(r"\b(?:(a partir del?|desde|since|from(?= the summer| summer))|(hasta|until|till|up to)|((?:de )?antes(?: del?)?|before)|((?:de )?despues(?: del?)?|after))(?: (?:el|la|las|los|the))* ?$",s[:ini]) or \
            re.match(r"(desde)\b",s[ini:])
        modo=x.lastindex if x else 0
        fuera={sitio[i] for t in trozos if t for i in range(t.start(),t.end()) if i<len(s) and s[i]!=" "}
        if x and x.re.pattern[:1]!="(":
            fuera|={sitio[i] for i in range(x.start(),ini) if s[i]!=" "}
        if modo==4:
            a=b+resta(days=1)
        elif modo==3:
            b=a-resta(days=1)
        a,b=min(a,dia).isoformat() if modo not in (2,3) else "",min(b,dia).isoformat() if modo not in (1,4) else ""
        return a,b," ".join(p for i,p in enumerate(sueltas) if i not in fuera) or "fotos",{q for i in fuera for q in simple(sueltas[i]).split()}
    num=lambda p:int(p) if p.isdigit() else 1 if p in ("a","an") else _NUMEROS.get(p,1)
    atras=lambda n,u:(dia-datetime.timedelta(days=n*(1 if u[0]=="d" else 7)) if u[0] in "dsw" else _menos_meses(dia,min(n,999)*(1 if u[0]=="m" else 12)))
    resta=datetime.timedelta
    # De qué año se habla.
    cual=re.search(_ANTE+r"(?:ano )?((?:19|20)\d\d)\b",s)
    hace=re.search(r"(?:de |desde |from )?(?:hace "+_N+" "+_UNIDAD+"|"+_N+" "+_UNIDAD+r" ago)\b",s)
    relativo=re.search(_ANTE+r"(?:(ano pasado|pasado ano|last year(?: s)?)|este (?:mismo )?ano|this year(?: s)?)\b",s)
    for nombre,ini,fin in _EPOCAS:
        x=re.search(r"(?:\b(?:de|en|durante|from|in|on|at|during) )?(?:\b(?:la|el|las|los|the|mis?|my) )?(\b(?:pasad[oa]s?|ultim[oa]s?|est[ea]s?|last|this) )?\b(?:"+nombre+r")\b( pasad[oa]s?\b)?",s)
        if not x:
            continue
        en=lambda a:(_pascua(a)+resta(days=ini),_pascua(a)+resta(days=fin)) if type(ini) is int else (datetime.date(a,*ini),datetime.date(a+(ini>fin),*fin))
        if cual and len(re.findall(r"\b(?:19|20)\d\d\b",s))==1:
            return da(*en(int(cual[1])),x,cual) if en(int(cual[1]))[0]<=dia else nada
        if relativo or hace and hace[0].split()[-1 if hace[1] else -2][:1] in "ay":
            a=dia.year-(num(hace[1] or hace[3]) if hace and not relativo else 1 if relativo[1] else 0)
            # A primeros de año, «las navidades de este año» son las que empezaron en el anterior.
            return da(*en(a if en(a)[0]<=dia else a-1),x,relativo or hace)
        if x[1] or x[2]:
            a=next(a for a in range(dia.year,dia.year-3,-1) if en(a)[0]<=dia)
            # «El verano pasado», dicho en verano, es el del año anterior.
            return da(*en(a-1 if (x[2] or "pasad" in (x[1] or "") or (x[1] or "")=="last ") and en(a)[1]>=dia and type(ini) is tuple and fin!=(1,1) and fin!=(1,7) else a),x)
        return nada
    parte=re.search(_ANTE+r"(?:a )?(principios?|comienzos?|inicios?|mediados?|finales?|early|mid|late|beginning|start|end|middle)(?: (?:de|del|of))?(?: (?:ano|the year))? ((?:19|20)\d\d)\b",s)
    if parte:
        a=int(parte[2])
        (m,d),(n,e)=((10,1),(12,31)) if parte[1][:3] in ("fin","lat","end") else ((5,1),(8,31)) if parte[1][:3]=="mid" or parte[1][:3]=="med" else ((1,1),(3,31))
        return da(datetime.date(a,m,d),datetime.date(a,n,e),parte)
    # «La primera semana de agosto de 2022», «a mediados de junio» y «el primer trimestre de 2023».
    meses={p:i%12+1 for nn in _MESES for i,p in enumerate(nn.split())}
    parte=re.search(_ANTE+r"(?:a )?(principios?|comienzos?|inicios?|mediados?|finales?|early|mid|late|(?:primera|segunda|tercera|cuarta|ultima) (?:semana|quincena)|(?:first|second|third|last) week)(?: (?:de|del|of|in))?(?: mes de)? ("+"|".join(meses)+r")\b(?: (?:de |del |of )?((?:19|20)\d\d))?",s)
    if parte:
        m=meses[parte[2]]
        a=int(parte[3]) if parte[3] else dia.year-(m>dia.month)
        fin,p=_ULTIMA(a,m),parte[1]
        d,e=((1,10) if p[:3] in ("pri","com","ini","ear") else (11,20) if p[:3]=="med" or p=="mid" else (21,fin)) if " " not in p else (
            (1,15) if p.startswith("primera q") else (16,fin) if "quincena" in p else {"pri":(1,7),"fir":(1,7),"seg":(8,14),"sec":(8,14),"ter":(15,21),"thi":(15,21),"cua":(22,28)}.get(p[:3],(fin-6,fin)))
        return da(datetime.date(a,m,d),datetime.date(a,m,e),parte)
    parte=re.search(_ANTE+r"(primer|segundo|tercer|cuarto|ultimo|first|second|third|fourth|last) (trimestre|semestre|quarter|half)(?: (?:de|del|of))?(?: ano)? ((?:19|20)\d\d)\b",s)
    if parte:
        a,n=int(parte[3]),{"pri":0,"fir":0,"seg":1,"sec":1,"ter":2,"thi":2,"cua":3,"fou":3}.get(parte[1][:3],-1)
        largo=3 if parte[2] in ("trimestre","quarter") else 6
        m=(n if n>=0 else 12//largo-1)*largo+1
        if m<=12:
            return da(datetime.date(a,m,1),datetime.date(a,m+largo-1,_ULTIMA(a,m+largo-1)),parte)
    x=re.search(r"(?:\b(?:de|en|durante|from|in|during) )?(?:\b(?:los|la|the) )?(?:(?:anos|decada de los|decada de) (?:19)?([2-9]0)s?\b|\b(?:19)?([2-9]0)s\b|\b(?:de|en) los ([5-9]0)(?= $))",s)
    if x:
        a=1900+int(x[1] or x[2] or x[3])
        return da(datetime.date(a,1,1),datetime.date(a+9,12,31),x)
    x=re.search(_ANTE+r"(?:ultim[oa]s|last|past) "+_N+" "+_UNIDAD+r"\b",s) or re.search(_ANTE+r"ultim[oa]()s? (semana|mes|ano)\b",s)
    if x:
        return da(atras(num(x[1] or "1"),x[2]),dia,x)
    x=re.search(r"(?:\bde )?\b(?:antes de ayer|anteayer|antier|the day before yesterday)\b",s)
    if x:
        return da(dia-resta(days=2),dia-resta(days=2),x)
    x=re.search(r"\b(?:del|el|on the) (?:dia )(\d\d?)\b(?! de\b)|\bdia (\d\d?)(?= $)",s)
    if x and 1<=(n:=int(x[1] or x[2]))<=31:
        # El último día 5 que ya ha pasado.
        for atras_ in range(13):
            m=_menos_meses(dia.replace(day=1),atras_)
            if n<=_ULTIMA(m.year,m.month) and m.replace(day=n)<=dia:
                return da(m.replace(day=n),m.replace(day=n),x)
    x=re.search(r"\b(?:de |desde )?hace (mas|menos) de "+_N+" "+_UNIDAD+r"\b|\b(?:that are |which are )?(older|newer|more recent) than "+_N+" "+_UNIDAD+r"\b(?: ago| old)?",s)
    if not x and (y:=re.search(r"\b(\w+) (?:de|con) (mas|menos) de "+_N+r" (semanas?|mes(?:es)?|anos?)\b",s)) and y[1] not in _GENTE|_CRIOS and y[1] not in {p for n in gente for p in simple(n).split()}:
        # «Vídeos de más de 2 años» habla de los vídeos. «Niños de más de 3 años», de los niños.
        x=re.search(r"(?<="+re.escape(y[1])+r" )(?:de|con) (mas|menos) de "+_N+" "+_UNIDAD+r"\b()()()",s)
    if x:
        vieja=(x[1] or x[4]) in ("mas","older")
        b=atras(num(x[2] or x[5]),x[3] or x[6])
        ini,fin,_,fuera_=da(b,b,x)
        return ("",fin,_,fuera_) if vieja else (ini,"",_,fuera_)
    if hace:
        n,u=num(hace[1] or hace[3]),hace[2] or hace[4]
        b=atras(n,u)
        if s[max(0,hace.start()-12):hace.start()].endswith(("mas de ","more than ")):
            return nada
        if hace[0].startswith("desde "):
            return da(b,dia,hace)
        if u[0] in "sw":
            a=b-resta(days=b.weekday())
            return da(a,a+resta(days=6),hace)
        return da(b,b,hace) if u[0]=="d" else da(b.replace(day=1),b.replace(day=_ULTIMA(b.year,b.month)),hace) if u[0]=="m" else da(datetime.date(b.year,1,1),datetime.date(b.year,12,31),hace)
    x=re.search(_ANTE+r"(?:(?:pasado|ultimo|este|last|this|past) )?(?:fin de semana|finde|weekend)\b( pasado| anterior)?",s)
    if x and (x[1] or re.search(r"\b(?:el|pasado|ultimo|este|last|this|past|the)\b",x[0])):
        # El último que ya ha empezado.
        a=dia-resta(days=(dia.weekday()-5)%7)
        return da(a,a+resta(days=1),x)
    x=re.search(r"(?:\b(?:de|del|from|of) )?\b(?:el|este|l|last|this|on|pasado) ("+"|".join(_DIAS)+r")\b(?: pasado)?",s) or re.search(r"\bdel ("+"|".join(_DIAS)+r")\b(?: pasado)?",s)
    if x:
        a=dia-resta(days=(dia.weekday()-_DIAS.index(x[1])%7-1)%7+1)
        return da(a,a,x)
    return nada

_GENTE=set("""persona personas chico chica tio tia tipo senor senora hombre mujer nino nina joven chaval chavala muchacho
   muchacha amigo amiga el ella ellos ellas cara rostro alguien hermano hermana primo prima padre madre abuelo abuela hijo
   hija novio novia pareja bebe yo salgo salimos him her he she person man woman boy girl guy face friend someone""".split())
def de_persona(frase):
    """«Esta persona», «mi hermana» o «búscalo a él», y no una cosa."""
    return bool(set(simple(frase).split())&_GENTE-{"el"} or re.search(r"\b(?:fotos?|videos?|mas|otras|photos?|more)\b.*\b(?:suy[oa]s?|his|hers)\b",simple(frase)) or re.search("\\b(él|a el|de el|con el)$",frase.strip(" ?!.").lower()))

def exacta(frase):
    """«Este ordenador exactamente» y no otro que se le parezca."""
    return bool(re.search(r"\b(exact\w*|mism[oa]s?|concret[oa]|very|same)\b",simple(frase)))

_PRONOMBRES=set("el ella ellos ellas him her them lo la este esta persona".split())
_NOMBRE=re.compile(r"(?:\bllamad[oa]s?|\bll[aá]mal[ao]s?|\bcall (?:it|them)|\bque se llamen?|\bcon (?:el )?nombre(?: de)?|\bde nombre|\bcalled|\bnamed)\s+(.+)$",re.I)
_COLETA=re.compile(r"\s*(?:,|\by\b|\band\b)\s+(?:m[eé]te|p[oó]n|mu[eé]ve|p[aá]sa|gu[aá]rda|ll[eé]va|ll[aá]m[ae]|put|move|call).*$",re.I)
_CON_ESTAS=re.compile(r"\s+(?:con|with)\s+(?:(?:todas|todos|estas|estos|ellas|ellos|all|these|them)\b|(?:l[ao]s|the|my|mis)\s+(?:[\w'-]+\s+){0,3}(?:fotos?|v[ií]deos?|im[aá]genes|capturas|photos?|videos?|pictures|pics|images)\b).*$",re.I)
_LLAMADA=re.compile(r"\s+(?:a|en|to|into|in)\s+(?:una?|otra|la|a|the|another)\s+(?:nueva\s+|new\s+)?(?:carpeta|folder)\b.*$",re.I)
_ORDENAR=re.compile(r"\s+(?:(?:p[aá]s|mu[eé]v|m[eé]t|gu[aá]rd|ll[eé]v|ap[aá]rt)[ae]l[ao]s?|p[oó]nl[ao]s?|(?:muev|met|pon|guard|pas|apart)[ae]?|move|put)\b.*$",re.I)
_DONDE=re.compile(r"\s+(?:en|in)\s+(?:un|una|el|la|alg[uú]n|alguna|a|the|some)\s+(?:documento|papel|cartel|texto|foto|captura|letrero|"
                  r"pantalla|document|paper|sign|photo|screenshot)s?\s*[.!?]*$",re.I)
_ESCRITO=re.compile(r"\b(?:ponga|pone|pongan|ponen|diga|dice|digan|dicen|(?:lean?|se leen?)(?!\s+(?:muy\s+)?(?:bien|mal)\b)|escrit[oa]s?|con (?:el|la) (?:texto|palabra|frase)|"
                    r"la palabra|el texto|says?|saying|(?:that|which) reads?|written|with the (?:text|words?))\b(?:\s+(?:algo de|algo como|que|the word|la palabra))?"
                    r"\s+(.+)$",re.I)
_HABLA=re.compile(r"\b(?:documentos?|papel(?:es)?|cartas?|apuntes|escaneos?|documents?|papers?|letters?|notes)\b.*?\b(?:hablen?|traten?|mencionen?|"
                  r"contengan?|talk(?:ing|s)?|mention(?:ing|s)?)\b(?:\s+(?:de|del|sobre|acerca|about|un|una|el|la|los|las|a|an|the))*\s+(.+)$",re.I)
_CON_LAS=re.compile(r"\b(?:con|with)\s+(?:tod[oa]s\s+|all\s+)?(?:l[ao]s\s+|the\s+)?(?:fotos?|v[ií]deos?|im[aá]genes|capturas|photos?|videos?|pictures?|images?)\s+"
                    r"(?:del?|donde|en (?:las|los) que|que|of|where|that)\s+(.+)$",re.I)
_CON_THE=re.compile(r"\bwith\s+(?:all\s+)?(?:the|my)\s+(.+?)\s+(?:photos?|videos?|pictures|pics|images)\s*[.!]*$",re.I)
# «Junta todo lo de mi moto en…» o «mete las de noche en…».
_LO_DE=re.compile(r"\b(?:lo|las|los|the\s+ones)(?:\s+(?:fotos?|v[ií]deos?|im[aá]genes|photos?|videos?|pictures|pics))?\s+(?:del?|con|of|with|from)\s+(.+?)\s+(?:en|a|in|to|into)\s+\S",re.I)
# «Mueve los faros a Faros»: el destino se llama igual que la cosa.
_COSA_A=re.compile(r"\b(?:muev[ae]n?|met[ae]|pon|pas[ae]|llev[ae]|guard[ae]|move|put)\s+(?:tod[oa]s\s+|all\s+)?(?:l[ao]s|mis|the|my)\s+(.+?)(?:\s+(?:photos?|pics|pictures|videos?|ones))?\s+(?:en|a|in|to|into)\s+\S",re.I)
_COMILLAS=re.compile(r"[«\"“'‘]([^«»\"“”'‘’]{2,80})[»\"”'’]")

# «La captura donde sale la contraseña del wifi». Eso no se ve, se lee.
_SE_LEE=re.compile(r"\b((?:contraseñas?|contrasenas?|clave(?=\s+(?:del?|para)\b)|passwords?|passcodes?|iban\b|(?:c[oó]digo|n[uú]mero)(?=\s+(?:de|del)\s+(?:cuenta|pedido|seguimiento|reserva|tel[eé]fono|cliente|activaci[oó]n|verificaci[oó]n|descuento)\b)|"
                   r"localizador(?=\s+de\b)|(?:tracking|order|account|phone|booking|discount)\s+(?:number|code)).*)$",re.I)

def nombre_nuevo(frase):
    """«…una carpeta que se llame X». Devuelve X tal como se ha escrito."""
    x=_NOMBRE.search(frase)
    if not x:
        return ""
    return _CON_ESTAS.sub("",_COLETA.sub("",x[1])).strip(" .,;:!¡?¿«»\"“”'")[:78]

def escrito(frase):
    """«…donde ponga X». Lo que está entre comillas gana."""
    x=_ESCRITO.search(frase) or _HABLA.search(frase) or _SE_LEE.search(frase)
    if not x:
        return ""
    y=_COMILLAS.search(frase)
    return (y[1] if y else _DONDE.sub("",_COLETA.sub("",_ORDENAR.sub("",_LLAMADA.sub("",x[1]))))).strip(" .,;:!¡?¿«»\"“”'")[:120]

def _sitio(frase,nombre):
    """«a» si la frase lleva cosas a esa carpeta y «en» si dice que están en ella."""
    f=simple(frase)
    n=re.escape(simple(nombre))
    if re.search(r"\b(?:a|al|hacia|to|into)(?: la| el| the)?(?: carpeta| folder)?(?: de)? "+n+r"\b",f):
        return "a"
    if re.search(r"\b(?:estan?|esten|hay|salen?|are|is)(?: en| in)(?: la| el| the)?(?: carpeta| folder)?(?: de)? "+n+r"\b"
                 r"|\b(?:de|en|from|in) (?:la |the )?(?:carpeta|folder)(?: de)? "+n+r"\b",f):
        return "en"
    if re.search(r"\b(?:pon|ponl[ao]s?|ponl[ao]|met[ae]l?[ao]?s?|mete|guard\w*|put)\b.* (?:en|in)(?: la| the)?(?: carpeta| folder)?(?: de)? "+n+r"$",f):
        return "a"
    return ""

_NADA=set("""verlas verlos verla verlo ver cuantas cuantos cuanto tengo hay total how many much do i have are there everything
   all see them it todo toda todos todas completa completo entera biblioteca library galeria gallery mias mios aqui here y en son ves salen""".split())

_ENLACES=set("""en de del a al la el los las carpeta que hay esta estan esten hacia to in into from the folder that are is""".split())

_LLAMAN={"llame","llamen","llamada","llamado","nombre","called","named"}
def sin_nombres(frase,nombres):
    """La frase sin «que están en Memes» ni «a Papeles»."""
    palabras=frase.split()
    for n in nombres:
        n=simple(n).split()
        s=[simple(p) for p in palabras]
        for i in range(len(s)-len(n),0,-1):
            if n and s[i:i+len(n)]==n and s[i-1] in _ENLACES|_LLAMAN:
                j=i
                while j>0 and s[j-1] in _ENLACES|_LLAMAN:
                    j-=1
                del palabras[j:i+len(n)]
                break
    return " ".join(palabras)

def lo_movido(frase,nombres,busca):
    """La parte que dice qué fotos, sin la que dice adónde: «los loros verdes y ponlos en…»."""
    t=sin_nombres(frase,nombres)
    for corte in (_COLETA,_LLAMADA):
        c=corte.sub("",t)
        if set(_raices(busca))&set(_raices(c)):
            t=c
    return t

def _fecha(s):
    try:
        a,m,d=map(int,s.split("-"))
        if not 1900<=a<=2100 or not 1<=m<=12:
            return ""
        return f"{a:04}-{m:02}-{min(max(d,1),calendar.monthrange(a,m)[1]):02}"
    except ValueError:
        return ""

# «Quiero que estén en Viajes» y «ponlas donde los perros» llevan ahí lo elegido.
_QUE_ESTEN=re.compile(r"^(?:quiero|quisiera|prefiero|necesito|i want|i'?d like)\s+(?:que\s+(?:est[aeo]s?\s+)?(?:est[eé]n?|vayan?|se\s+queden?)|(?:them|these|this|it)\s+to\s+(?:be|go))\s+(?:en|a|con|in|into|to)\s+(?:la\s+|el\s+|the\s+)?(?:carpeta\s+|folder\s+)?(?:de\s+)?(.+?)\s*[.!]*$",re.I)
_DONDE_LOS=re.compile(r"\b((?:p[oó]n|m[eé]te|mu[eé]ve|p[aá]sa|ll[eé]va|gu[aá]rda|d[eé]ja)(?:l[ao]s?)?)\s+donde\s+(?:est[aá]n\s+|van\s+)?(l[ao]s?|el)\s+",re.I)

_OTRA_VEZ=re.compile(r"^\s*(?:(?:[eé]cha(?:me|le|r)?\s+un\s+(?:vistazo|ojo)\s+a|(?:take|have)\s+a\s+look\s+at)|vu[eé]lve(?:me)?\s+a(?=\s+\w{5})|otra\s+vez|de\s+nuevo|again)\s+(?=\w)|\s+(?:otra\s+vez|de\s+nuevo|again)\s*[.!]*$",re.I)
_SOLO_FOTOS=re.compile(r"^\s*(?:(?:y|ahora|and|now)\s+)*(?:(?:dame|quiero|deja|ens[eé][nñ]ame|show\s+me)\s+)?(?:solo|sólo|solamente|only|just)\s+(?:las\s+|the\s+)?(?:fotos|im[aá]genes|photos|pictures)\s*[.!]*$",re.I)

# Peticiones tan claras que no dependen de lo que entienda la red.
_ORDENALO=re.compile(r"^(?:(?:por favor|oye|venga|vale|ahora|quiero que|necesito que|puedes|podrias|me|please|can you|now)\s+)*"
                     r"(?:(?:orden|organi[zc]|clasifi(?:c|qu)|reorgani[zc])(?:a|e|es|en|ar|as|ame|amelo|amela|amelas|amelos|alo|ala|alas|alos|arme|arlas|arlos|arlo)|organi[sz]e|sort|tidy(?: up)?)\b"
                     r"(?=.*\b(?:carpetas?|fotos?|videos?|imagenes|archivos|coleccion|biblioteca|galeria|todo|disco|folders?|photos?|pictures|files|library|everything)\b"
                     r"|[^ ]*$|.*(?:me|lo|la|las|los)$)(?!.*\bpor (?:fecha|tamano|nombre)\b)")
_SON_DE=re.compile(r"\b(?:son|es|va|van|deber[ií]an? (?:ir|estar)|tendr[ií]an? que (?:ir|estar)|belongs?|should (?:go|be)|are|is)\s+"
                   r"(?:de|del|a|en|to|in|from)\s+(?:la\s+|the\s+)?(?:carpeta\s+|folder\s+)?(?:de\s+)?(.+?)\s*(?:,|;|\bno\b|\by no\b|\bnot\b|[.!?]|$)",re.I)
_ULTIMO=re.compile(r"^(?:.*\s)?(?:en|a|al|in|into|to)\s+(?:la\s+|el\s+|the\s+)?(?:carpeta\s+|folder\s+)?(?:de\s+)?([^,;]+?)\s*[.!?]*$",re.I)
_ESTE=re.compile(r"\b(?:est[ea]|es[ea]|aquel(?:la)?|this|that)(?:\s+mism[oa])?\s+(\w+)",re.I)
_NO_COSA=set("""foto fotos imagen carpeta video verano invierno otono primavera ano mes semana dia fin noche manana tarde vez navidad modo
   photo picture image folder year month week day weekend morning night summer winter time en de que con is was""".split())
_MAS=re.compile(r"\b(?:busc\w*|encuentr\w*|otras?|mas|todas|donde|en que|cuales|find|other|more|all|where|every)\b")

# Lo que mide el archivo: «vídeos de más de 5 minutos», «fotos verticales» o «las que pesan más de 20 megas».
_MEDIDA=re.compile(r"\s*,?\s*\b(?:(?:que|that|which)\s+)?(?:(?:se\s+)?(?:duren?|duran|pesen?|pesan|ocupen?|ocupan|midan|last|are|weigh|take(?:\s+up)?)\s+)?(?:(?:de|con|with|of)\s+)?(?:(m[aá]s|menos|longer|shorter|more|less|over|under|bigger|larger|smaller)\s+(?:de\s+|than\s+)?)?"
    r"(\d+(?:[.,]\d+)?\s*|(?:un[ao]?|an?|one|medi[oa]|half an?|dos|two|tres|three|cuatro|four|cinco|five|diez|ten|veinte|twenty|treinta|thirty)\s+)(segundos?|seg|s|minutos?|min|horas?|h|seconds?|secs?|minutes?|mins?|hours?|kb|mb|gb|megas?|megabytes?|gigas?|gigabytes?)\b(?:\s+(?:de\s+duraci[oó]n|long))?(?:\s+(?:o|or)\s+(m[aá]s|menos|more|less|longer|shorter))?",re.I)
_UNIDADES=(("seg",1),("s",1),("sec",1),("min",60),("h",3600),("k",1<<10),("meg",1<<20),("mb",1<<20),("g",1<<30))
_DURA=re.compile(r"\b((?:v[ií]deos?|clips?|grabaciones|videos?))\s+(?:(?:que\s+sean\s+|m[aá]s\s+|muy\s+)?(larg|cort)[oa]s?)\b|\b(long|short|longer|shorter)\s+(videos?|clips?)\b",re.I)
_FORMA=re.compile(r"(\b(?:fotos?|v[ií]deos?|im[aá]genes|capturas|las|los|todas|todos|photos?|videos?|pictures?|ones)\b(?:\s+(?:que\s+(?:est[aá]n|sean)|that\s+are))?)\s+(?:(?:hech|tomad|grabad|sacad)[oa]s?\s+)?(?:en\s+|in\s+)?(vertical|horizontal|apaisad|panor[aá]mic|cuadrad|square|portrait(?=\s+(?:mode|orientation))|landscape(?=\s+(?:mode|orientation)))(?:es|[oa]s?)?\b(?:\s+(?:mode|orientation))?"
    r"|\b(vertical|horizontal|square|panoramic)\s+(photos?|videos?|pictures?|ones)\b",re.I)
def medidas(frase):
    """(lo que tienen que medir, la frase sin eso). Duración en segundos, peso en bytes y forma."""
    r={}
    x=_MEDIDA.search(frase)
    if x and (x[1] or x[4] or re.match(r"\W*(?:que|de|that|of)\b",x[0],re.I)):
        n=simple(x[2]).replace(" ",".")
        n=float(n) if n[:1].isdigit() else .5 if n.startswith(("medi","half")) else {"veinte":20,"twenty":20,"treinta":30,"thirty":30}.get(n,0) or _NUMEROS.get(n,1)
        u=simple(x[3])
        vale=next((v for p,v in sorted(_UNIDADES,key=lambda z:-len(z[0])) if u.startswith(p)),1)
        clave="peso" if u[0] in "kg" or u.startswith("m") and not u.startswith("min") else "duracion"
        modo=simple(x[1] or x[4] or "")
        menos=modo in ("menos","less","shorter","under","smaller")
        n=min(n*vale,1e13)
        # «De 5 minutos», a secas, es más o menos eso.
        r[clave]=[0,n] if menos else [n,0] if modo else [n*.75,n*1.25]
        frase=frase[:x.start()]+frase[x.end():]
    x=_DURA.search(frase)
    if x and "duracion" not in r:
        r["duracion"]=[180,0] if simple(x[2] or x[3]).startswith(("larg","long")) else [0,15]
        frase=frase[:x.start()]+(x[1] or x[4])+frase[x.end():]
    x=_FORMA.search(frase)
    if x:
        p=simple(x[2] or x[3])
        r["forma"]={"apaisad":"horizontal","landscape":"horizontal","portrait":"vertical","cuadrad":"cuadrada","square":"cuadrada","panoramic":"panoramica"}.get(p,p)
        frase=frase[:x.start()]+(x[1] or x[4])+frase[x.end():]
    return r," ".join(frase.split())

# Lo que no debe salir: «perros sin gente», «playas donde no haya nadie», «dogs but not puppies».
_SIN=re.compile(r"(?:\s*,)?\s*(?:\b(?:pero|y|but|and)\s+)?\b(?:(?:(?:en\s+)?(?:las?|los?)\s+|donde\s+|en\s+)?que\s+no\s+(?:se\s+)?(?:salgan?|aparezcan?|haya|hay|tengan?|sean?|vean?|lleven?|son|es|tienen?|salen?|aparecen?|ven?|llevan?)|"
                r"donde\s+no\s+(?:se\s+)?(?:salgan?|aparezcan?|haya|hay|vean?)|sin\s+que\s+(?:se\s+)?(?:salgan?|aparezcan?|haya|vean?)|sin|excepto|salvo|(?<!\bal )(?<!\blo )(?<!\bo )menos(?!\s+(?:de|mal|que)\b)|(?:that|which|who)\s+(?:(?:are|is|do|does)(?:\s+not|n['’]t)(?:\s+(?:have|show|contain))?)|(?:with|con)\s+no\b|ningun[oa]?\b|without|but\s+not?|pero\s+no(?!\s+(?:l[ao]s?|me|te|se|s[eé]|hay|tengo|tienes|quiero|pasa|en)\b)|except(?:\s+for)?)"
                r"\s+(?:(?:nada\s+de|ning[uú]n[ao]?s?|las?|los?|el|una?|de|any|the|a|an)\s+)*(?=\w)(.+)$",re.I)
# «Sin tema» o «sin falta» no describen la foto.
_SIN_MAS=re.compile(r"(?:bien|querer|nada(?! de)|tema|clasificar|carpeta|nombre|falta|prisa|duda|embargo|mas|problema|ordenar|topic|folder|name|doubt)\b")
def separar(frase):
    """La petición sin la parte que dice qué no debe salir, y esa parte."""
    x=_SIN.search(frase)
    if not x or _SIN_MAS.match(simple(x[1])):
        return frase,""
    if not _raices(frase[:x.start()]):
        # «Las que no tengan perros» son todas las demás. «Sin gente», a secas, sigue a lo que se ve.
        if not re.match(r"\s*(?:las?|los?)\s+que\s+no\b",frase,re.I):
            return frase,""
        frase="fotos "+frase
        x=_SIN.search(frase)
    fuera=x[1].strip(" .,;:!¡?¿«»\"“”'")
    # «Mueve los perros sin collar a Perros» y «perros sin gente de 2020»: lo demás sigue contando.
    resto=re.search(r"\s+(?:(?:a|en|to|into|in)\s+(?:la\s+|el\s+|una?\s+|the\s+|a\s+)?(?:nueva\s+|new\s+)?(?:carpeta\b|folder\b|[A-ZÁÉÍÓÚÑ])|(?:de|del|from|en|in)\s+(?:(?:el\s+)?(?:a[nñ]o\s+)?(?:19|20)\d\d\b|"+
                    "|".join(p for n in _MESES for p in n.split() if len(p)>3)+r")|(?:y|and)\s+(?:m[eé]t|p[oó]n|mu[eé]v|p[aá]s|gu[aá]rd|ll[eé]v|put|move)).*$",fuera)
    cola=resto[0] if resto else ""
    return " ".join((frase[:x.start()]+cola).split()),fuera[:len(fuera)-len(cola)] if cola else fuera

# «¿Y sin gente?» sigue con lo que hay en pantalla.
_Y_SIN=re.compile(r"^[¿¡\s]*(?:(?:y|pero|ahora|and|but|now)\s+)*(?=(?:sin|without|que\s+no|no\s+people)\b)",re.I)
# «Dame cinco fotos de gatos».
_TANTAS=re.compile(r"^((?:[\w¿¡]+\s+(?:me\s+)?)?)(?:unas\s+|otras\s+)?(\d{1,4}|\w+)\s+(?="+r"(?:fotos|v[ií]deos|im[aá]genes|capturas|photos|videos|pictures|pics)\b)",re.I)
_CREA=re.compile(r"\b(?i:crea\w*|haz\w*|hacer?|quiero|necesito|make|create|i want|i need)\s+(?i:una|otra|la|a|another)\s+(?i:nueva\s+|new\s+)?(?i:carpeta|folder|[aá]lbum)\s+(?i:nueva\s+)?([A-ZÁÉÍÓÚÑ0-9][^,;]*?)(?=\s+(?i:con|para|with|for|y|and)\b|\s*[.!]*$)")
_QUIERO_UNA=re.compile(r"\b(?:quiero|necesito|quisiera|want|need)\s+(?:una|otra|a|another)\s+(?:nueva\s+|new\s+)?(?:carpeta|folder)\b",re.I)
_CON_ESOS=re.compile(r"^(?:(?:p[oó]n|m[eé]te|j[uú]nta|p[aá]sa|ll[eé]va|put|move)(?:l[ao]s?|\s+them|\s+it)|(?:(?:est[ao]s?|es[ao]s?|these|this)\s+)?(?:va|van|ir[ií]an?|deber[ií]an? ir|goes?|belongs?))\s+(?:con|junto\s+a|with)\s+(?:l[ao]s\s+|el\s+|the\s+)?(?:dem[aá]s\s+|otr[ao]s\s+|other\s+)?(?:fotos\s+de\s+)?(?:l[ao]s\s+)?(.+?)\s*[.!]*$",re.I)
_CUENTA=re.compile(r"^(?:y\s+|and\s+|oye\s+|dime\s+|sabes\s+|tell me\s+)?(?:(?:en|de|con|in|of)\s+)?(?:cuant[ao]s|how many)\b")
_ATRAS=re.compile(r"\b(?:des?hac|des?haz|desac|undo|revert|revier|vuelv|volver|volvamos|regres|atras|back|antes|estaba|equivo|liado|confund|pedi|asked|no era|no eran|no queria|cancel|anul|restaur|recuper|arrep|oops|ups|mistake|wrong|devuelv|devolv)")
_LIBRARSE=re.compile(r"\b(?:deshaz(?:te|me|nos|erme|erse)?|deshacerme|deshacernos|librate|librame|get rid|dispose|lose)\s+(?:de|of)\b(?!\s+(?:l[oa]s?\s+)?(?:cambios?|ultimo|changes?))")
_DESHAZ=re.compile(r"(?:^|\b(?:me he (?:liado|equivocado|confundido)|no|espera|wait|oops|ups)\s+)(?:deshaz\w*(?! de\b)|deshacer|vuelve atras|(?:vuelve a |vuelvelo a |puedes )?(?:dejar|deja|poner|pon)l[ao]s? (?:todo )?como (?:antes|estaban?)|undo|put (?:it|them) back)\b")
_LLEVA=re.compile(r"^(?:(?:por favor|oye|venga|vale|ahora|y|please|can you|now|and)\s+)*(?:muev[ae]\w*|mover\w*|met[ae](?:l[ao]s?)?|pon(?:l[ao]s?)?|pas[ae](?:l[ao]s?)?|llev[ae](?:l[ao]s?)?|move|put)\b(?!\s+me\b)")
_FOTOS=r"(?:fotos?|v[ií]deos?|im[aá]genes|photos?|pictures?|pics?)"
# «Las 10 más recientes», «mis últimas fotos», «la foto más antigua» o «the first 5». «Coches más antiguos» habla de los coches.
_RECIENTES=re.compile(r"\b(?:(?:(?:las?|los|mis?|the|my)\s+)?(?P<a>[uú]ltim[ao]s?|primer[ao]s?|last|latest|newest|first|oldest)(?!\s+\w+\s+(?:d[ií]as?|semanas?|mes(?:es)?|a[ñn]os?|days?|weeks?|months?|years?)\b)(?:\s+(?P<n>\w+)\b(?:\s+"+_FOTOS+r")?|(?=\s*[?.!]*$))|"
                      r"(?:(?P<la>la|el|las|los|mis?|the|my)\s+)?(?:(?P<m>\w+)\s+)?(?:(?P<f>"+_FOTOS+r")\s+)?(?:(?P<b>m[aá]s\s+(?:recientes?|nuev[ao]s?|antigu[ao]s?|viej[ao]s?)|most\s+recent|latest|newest|oldest|(?<=\d\s)(?:[uú]ltim|primer)[ao]s))\b)",re.I)
_EN_ORDEN=re.compile(r"\s*,?\s*\b(?:(?:y\s+|and\s+)?(?:ord[eé]n|sort)\w*\s+(?:(?:them|these|estas|las\s+fotos|the\s+photos)\s+)?)?(?:(?:por|by|seg[uú]n(?:\s+la)?)\s+(?:fechas?|date|antig[uü]edad|orden\s+(?:de\s+fecha|cronol[oó]gico))|(?:en|in)\s+(?:orden\s+cronol[oó]gico|chronological\s+order))\b"
    r"|\s*,?\s*\b(?:primero\s+l[ao]s\s+|(?:the\s+)?)m[aá]s\s+(?:antigu|viej|nuev|recient)(?:[ao]s|es)(?:\s+primero)?(?=\s*[.!]*$)|\s*,?\s*\b(?:newest|latest|oldest|most\s+recent)\s+first\b",re.I)
def por_fecha(frase):
    """(1 recientes o -1 antiguas, cuántas o 0, la frase sin eso). (0, 0, frase) si no lo pide."""
    x=_EN_ORDEN.search(frase)
    if x and re.search(r"fecha|date|cronol|chron|antig[uü]edad|primer|first",x[0],re.I):
        # «Ordénalas por fecha» no dice el sentido. La biblioteca empieza por lo más reciente.
        return -1 if re.search(r"antigu[ao]|viej|oldest|cronol|chron",x[0]+frase[x.end():],re.I) else 1,0," ".join((frase[:x.start()]+" "+frase[x.end():]).split())
    x=re.search(r"\b("+_FOTOS+r"|las|los)\s+(?:m[aá]s\s+)?recientes\b|\brecent\s+("+_FOTOS+r")\b",frase,re.I)
    if x and not re.search(r"\d|m[aá]s",x[0]) and (x[2] or x[1]):
        return 1,0," ".join((frase[:x.start()]+(x[1] or x[2])+frase[x.end():]).split())
    x=re.search(r"\blo\s+(?:[uú]ltimo|m[aá]s\s+(?:reciente|nuevo))(?:\s+que\s+(?:he|hemos|hice|hicimos|saqu[eé]|grab[eé]|tom[eé]|sacamos|grabamos|tengo|hay)(?:\s+(?:hecho|sacado|grabado|tomado))?)?(?=\s*(?:[?.!]*$|de\b))",frase,re.I)
    if x:
        return 1,0," ".join((frase[:x.start()]+"fotos"+frase[x.end():]).split())
    x=_RECIENTES.search(frase)
    if x:
        n=simple(x["n"] or x["m"] or "")
        cuantas=int(n) if n.isdigit() and len(n)<5 else _NUMEROS.get(n,0)
        # En «la foto más nueva» la primera palabra es la foto misma.
        cosa=simple(x["f"] or x["n"] or x["m"] or "")
        propia=cosa in _FOTO|_VIDEO or n in ("","la","el","las","los","mi","mis","the","my")
        if cuantas or propia and (x["a"] or x["f"] or x["la"] or n):
            clave=simple(x["a"] or x["b"])
            antes=clave.startswith(("primer","first","oldest","mas antigu","mas viej"))
            # «La foto más antigua» y «my latest photo» son una sola.
            una=cosa in ("foto","video","imagen","photo","picture","pic") or not cosa and clave[-1:] in "aoe" and simple(x["la"] or n) in ("la","el")
            return -1 if antes else 1,cuantas or int(una)," ".join((frase[:x.start()]+" "+frase[x.end():]).split())
    return 0,0,frase

# «Las que salieron movidas», «vídeos muy oscuros» o «blurry photos»: dicho de las fotos, no de lo que enseñan.
_ESTADO=re.compile(r"\b(?:fotos?|videos?|imagenes|las|los|photos?|pictures|pics|the ones|ones)(?:\s+(?:que|that|which))?(?:\s+(?:me|se|te))?(?:\s+(?:estan?|esten|salieron|salen|salgan|han salido|quedaron|are|is|came out|look|turned out))?"
                   r"(?:\s+(?:muy|mas|demasiado|un poco|algo|very|too|a bit))?\s+(borros\w+|movid[oa]s?|desenfocad\w+|blurry|blurred|out of focus|oscur[oa]s?|dark)(?=\s*$|\s+(?:de|del|en|y|que|a|al|fuera|aparte|tambien|ya|no|todas|todos|tod[oa]|primero|(?:apart|borr|elimin|quit|tir|muev|sac|pas|pon|met|llev|delet|remov|mov|put|set)\w*|from|of|in|and|to|out|away|too|also|first)\b)"
                   r"|\b(blurry|blurred|dark)\s+(?:photos?|videos?|pictures?|pics?|ones|shots)\b")
# «De esas, las que tengan agua», «¿cuántas hay aquí?» o «ahora solo las de noche».
_DE_ESAS=re.compile(r"\b(?:de|entre|from|of|among)\s+(?:todas\s+|all\s+)?(?:estas|esas|estos|esos|ellas|ellos|these|those|them)(?=\s+(?:las|los|que|solo|cual\w*|cuantas|cuantos|the|which|only|show|ensen\w*|dame|quit\w*|apart\w*|muev\w*|pas\w*|pon\w*)\b|\s*$)"
                    r"|\b(?:hay|tengo|salen|ves|are|shown)\s+(?:aqui|ahi|en pantalla|here|on (?:the )?screen)\b|^(?:y\s+)?ahora\s+sol(?:o|amente)\b|^(?:now\s+)?only\b")
_ES_TAL=re.compile(r"^(?:(?:est[aeo]s?|es[aeo]s?|[eé]l|ella|ellos|ellas|this|that|these|those|he|she)(?:\s+(?:de la foto|de aqu[ií]|chic[oa]s?|niñ[oa]s?|señora?|hombre|mujer|persona|man|woman|boy|girl|person))?\s+)?"
                   r"(?:es|son|se llaman?|is|are|(?:his|her|their|my \w+'s) names? (?:is|are))\s+(?:(?:todas\s+)?(?:fotos|photos|pictures|pics)\s+(?:de|of)\s+)?(?:mi\s+\w+\s+|my\s+\w+\s+)?([A-ZÁÉÍÓÚÑ][\w'-]+(?:\s+[A-ZÁÉÍÓÚÑ][\w'-]+){0,3})\s*(?:,\s*(?:mi|my|el|la|the)\s+[\w\s]{3,30})?[.!]*$",re.I)

_JUNTOS={"junta","juntas","junto","juntos","ambos","ambas","together","both"}
def gente_en(frase,gente):
    """Las personas con nombre que dice la frase, en su orden. «María José» no es también «María»."""
    s,r=" ".join(simple(frase).split()),[]
    for n in sorted(gente,key=len,reverse=True):
        x=re.search(r"\b"+re.escape(" ".join(simple(n).split()))+r"\b",s) if simple(n) else None
        if x:
            r.append((x.start(),n))
            s=s[:x.start()]+"·"*(x.end()-x.start())+s[x.end():]
    return [n for _,n in sorted(r)]
def gente_pedida(frase,gente,destino=""):
    """Las anteriores, sin contar la que da nombre a la carpeta de destino."""
    frase=sin_gente(frase,gente)[0]
    return gente_en(sin_nombres(frase,(destino,)) if destino else frase,gente)
def cualquiera(frase,gente):
    """«Ana o Luis» vale con que salga uno. «Ana y Luis», los dos."""
    return len(gente)>1 and bool(re.search(r"\b"+re.escape(simple(gente[-2]))+r"\s+(?:o|u|or)\s+(?:de\s+|of\s+)?"+re.escape(simple(gente[-1]))+r"\b"," ".join(simple(frase).split())))

def sin_gente(frase,gente):
    """(la frase sin eso, las personas que no deben salir): «en la playa sin Ana ni el abuelo»."""
    x=_SIN.search(frase)
    fuera=gente_en(x[1],gente) if x else []
    if not fuera:
        return frase,[]
    suyas={p for n in fuera for p in simple(n).split()}
    t=x[1].split()
    i=next((i for i,p in enumerate(t) if not set(simple(p).split())<=suyas|{"y","ni","o","e","and","or","nor","el","la","mi","the","my","a","de"}),len(t))
    if not any(set(simple(p).split())&suyas for p in t[:i]):
        # «Sin gatos ni Ana»: lo demás sigue sin deber salir.
        return re.sub(r"\s+(?:y|ni|o|and|or|nor)(?:\s+(?:el|la|the))?$",""," ".join(p for p in frase.split() if not set(simple(p).split())<=suyas or not simple(p))),fuera
    resto=" ".join(t[i:])
    return " ".join((frase[:x.start()].strip(" ,")+" "+("sin "+resto if resto and simple(t[i-1]) in ("y","ni","o","e","and","or","nor") else resto)).split()) or "fotos",fuera
def sin_personas(texto,gente):
    """Lo que no debe salir, sin los nombres de las personas, que van aparte."""
    suyas={p for n in gente for p in simple(n).split()}
    t=[p for p in texto.split() if not set(simple(p).split())<=suyas]
    while t and simple(t[0]) in _ARTICULOS|{"ni"}: t.pop(0)
    while t and simple(t[-1]) in _ARTICULOS|{"ni"}: t.pop()
    return " ".join(t)
_A_SOLAS=re.compile(r"\s*,?\s*\b(?:(?:y|and)\s+)?(?:sin\s+(?:nadie|ningun[oa]|otra\s+gente|otras\s+personas|m[aá]s\s+gente)(?:\s+m[aá]s)?|(?:with\s+)?(?:no\s?body|no\s+one)\s+else|a\s+solas|alone|by\s+(?:him|her|them)sel(?:f|ves))\b",re.I)
def a_solas(frase,gente):
    """(la frase sin eso, si pide que no salga nadie más que las personas que nombra)."""
    if not gente_en(frase,gente):
        return frase,False
    x=_A_SOLAS.search(frase)
    if x:
        return " ".join((frase[:x.start()]+" "+frase[x.end():]).split()),True
    for n in gente_en(frase,gente):
        # «Ana sola en la playa».
        x=re.search(r"\b"+r"\W+".join(map(re.escape,n.split()))+r"(\s+sol(?:[oa]s?|it[oa]s?))\b",frase,re.I)
        if x:
            return " ".join((frase[:x.start(1)]+frase[x.end(1):]).split()),True
    return frase,False

# «No son gatos, son perros» corrige lo elegido.
_NO_ES=re.compile(r"^(?:no|not)\s+(?:es|son|is|are)\s+(?:una?s?\s+|a\s+)?[\w\s]{2,30}?\s*(?:,|\by\b|\bsino\b|\bbut\b)\s*(?:que\s+)?(?:es|son|is|are|it'?s|they'?re)?\s*(?:una?s?\s+|el\s+|l[ao]s?\s+|a\s+|the\s+)?([\w' -]{2,40}?)\s*[.!]*$",re.I)
# «Estas dos son de Ana» dice quién sale, si Ana ya tiene nombre.
_SON_SUYAS=re.compile(r"^(?!.*\b(?:no|nunca|tampoco|not|never)\b|.*n't\b)(?:(?:est[aeo]s?|es[aeo]s?|this|these|those)\b.*?\b)?(?:es|son|is|are|it'?s|they'?re)\s+(?:de\s+|of\s+)?(?:(?:el|la|los|las|una?|the|a)\s+)?(.+?)\s*[.!]*$",re.I)
_NO_SUYAS=re.compile(r"^(?:(?:est[aeo]s?|es[aeo]s?|[eé]l|ellas?|ellos|this|these|those|he|she)\b.*?\b)?(?:no\s+(?:es|son|sale|salen|est[aá]n?)|(?:is|are)(?:\s+not|n't)|not)\s+(?:de\s+|of\s+)?(?:(?:el|la|the)\s+)?(.+?)\s*[.!]*$",re.I)
# «Sin los vídeos» deja las fotos, y al revés.
_SIN_TIPO=re.compile(r"(?:\s*,)?\s*\b(?:(?:pero|y|but|and)\s+)?(?:sin|menos|excepto|salvo|que\s+no\s+sean|without|except(?:\s+for)?|but\s+not|not)\s+(?:las?\s+|los?\s+|the\s+)?(v[ií]deos?|videos?|clips?|fotos?|photos?|pictures)\s*[.!?]*$",re.I)
_PONLE=re.compile(r"^(?:por favor\s+|please\s+)?(?:p[oó]nl[ea]s?\s+(?:de|el|como)\s+nombre(?:\s+de)?|ll[aá]mal[aeo]s?|(?:name|call)\s+(?:her|him|them|this(?:\s+person)?))\s+(.+?)\s*[.!]*$",re.I)
_SOLO=re.compile(r"^(?:(?:dame|deja|dejame|quiero|ensename|muestrame|show me|keep)\s+(?:solo|solamente|only|just)\s+(?:l[ao]s|the)\s+(?!fotos|videos|photos)|(?:y\s+|pero\s+|ahora\s+|and\s+|now\s+)*(?:solo|solamente|only|just)\s+(?:l[ao]s\b|(?:fotos|videos)\b|the\b|photos\b|videos\b|en\b|de\b))|^(?:y\s+|and\s+)?(?:cuant[ao]s\s+(?:son|hay|ves|salen)|how many(?:\s+are (?:there|these|they))?)\s*$")

# «Que no estén borrosas», «sin las oscuras». Lo contrario de pedirlas.
_MAL=re.compile(r"(?:\s*,)?\s*\b(?:(?:pero|y|but|and)\s+)?(?:(?:(?:las?|los?)\s+)?que\s+no\s+(?:est[eé]n?|sean?|salgan?|se\s+vean?|est[aá]n?|son|sale[n]?)|(?:that|which)\s+(?:are\s+not|aren'?t|is\s+not|isn'?t)|sin|menos|excepto|salvo|no|without|except(?:\s+for)?|but\s+not|not)\s+"
                r"(?:las?\s+|los?\s+|the\s+)?(?:(?:fotos|photos)\s+)?(?:que\s+est[eé]n\s+)?(?:(?:muy|tan|too|very)\s+)?(borros|desenfoc|movid|oscur|negr|blurr|out of focus|dark)\w*(?:\s+(?:ones|photos))?",re.I)
def sin_malas(frase):
    """(«borrosa», la frase sin eso) si pide que no salgan las borrosas o las oscuras."""
    x=_MAL.search(frase)
    if x and not simple(x[1]).startswith(("borros","desenf","movid","blurr","out")) and re.search(r"\b(?:sean?|son|are|is|aren|isn)\b",simple(x[0])):
        # «Gatos que no sean negros» habla de los gatos. «Fotos que no sean oscuras», de las fotos.
        if not set((simple(frase[:x.start()]).split() or ["las"])[-1:])&(_FOTO|_VIDEO|{"las","los","estas","estos","esas","esos","ones","capturas","todas","todos"}):
            x=None
    return ("oscura" if simple(x[1]).startswith(("oscur","negr","dark")) else "borrosa"," ".join((frase[:x.start()]+frase[x.end():]).split())) if x and frase[:x.start()].strip() else ("",frase)

# «Está mal colocada, es un loro» es «es un loro».
_MAL_PUESTA=r"(?:(?:est[aeo]s?|es[aeo]s?|this|these|it)\s+)?(?:est[aá]n?|son|es|is|are|it['’]?s|they['’]?re)?\s*(?:muy\s+|very\s+)?(?:mal\s+(?:colocad|puest|clasificad|ordenad|guardad|etiquetad|metid|situad|archivad)\w*|equivocad[oa]s?|en\s+(?:la|una)\s+carpeta\s+(?:equivocada|que\s+no\s+es)|misplaced|misfiled|(?:in\s+the\s+)?wrong(?:ly)?(?:\s+(?:folder|place|sorted|filed|placed))?)"
_QUEJA=re.compile(r"^(?:no\s*,\s*)?"+_MAL_PUESTA+r"\s*(?:[,.;:]\s*|\s)(?:y\s+|pero\s+|and\s+|porque\s+)?(?=\w)|\s*[,.;:]\s*"+_MAL_PUESTA+r"\s*[.!]*$",re.I)
def sin_queja(frase):
    return _QUEJA.sub("",frase).strip() or frase

# «A la papelera» es apartar. La palabra no se busca.
_PAPELERA=re.compile(r"\s*\b(?:a|en|to|in|into)\s+(?:la|el|the)\s+(?:papelera|basura|trash|bin|garbage|rubbish)\b",re.I)
_PAPELERA_SOLA=re.compile(r"^\s*(?:(?:la|the)\s+)?(?:papelera|basura|trash|bin|garbage|rubbish)\s*$",re.I)

# Un álbum es una carpeta cuando se crea o se mete algo en él.
_ALBUM=re.compile(r"\b(?:(un|el|al|del|otro|nuevo|este|mi)|(an?|the|new|another|my))\s+((?:nuevo|new)\s+)?([aá]lbum)\b(\s+nuevo\b)?",re.I)
_CON_ALBUM=re.compile(r"\b(?:crea\w*|haz\w*|hacer?|quiero|necesito|monta\w*|make|create|want|need|met[aeo]\w*|p[oó]n\w*|mu[eé]v\w*|p[aá]s[ae]\w*|gu[aá]rd\w*|ll[eé]v\w*|junt\w*|a[ñn]ad\w*|move|put|add|abre|abrir|open)\b",re.I)
def carpeta_dicha(frase):
    """«Crea un álbum Navidad» es «crea una carpeta Navidad»."""
    def una(x):
        if x[2]:
            return ("a" if simple(x[2])=="an" else x[2])+" "+(x[3] or "")+"folder"
        p={"un":"una","el":"la","al":"a la","del":"de la","otro":"otra","nuevo":"nueva","este":"esta"}.get(simple(x[1]),x[1])
        return p+(" nueva" if x[3] or x[5] else "")+" carpeta"
    return _ALBUM.sub(una,frase) if _CON_ALBUM.search(frase) else frase

# «Mete en Motos las fotos de motos» es «mete las fotos de motos en Motos».
_LUEGO=r"((?:tod[oa]s\s+|all\s+)?(?:l[ao]s|mis|the|my|lo|todo)\s+(?:fotos?|v[ií]deos?|im[aá]genes|capturas|photos?|videos?|pictures|de|que|donde)\b.+?)\s*[.!]*$"
_DELANTE=re.compile(r"^((?:por favor\s+)?(?:met|p[oó]n|pas|llev|muev|guard|junt|agrup|put|move)\w*)\s+((?:en|a|al|into|to|in)\s+(?:la\s+|el\s+|una\s+|the\s+|a\s+)?(?:carpeta\s+|folder\s+)?[^,;]+?)\s+"+_LUEGO,re.I)
_DELANTE_DE_TODO=re.compile(r"^((?:en|a|into|to|in)\s+(?:la\s+|el\s+|the\s+)?(?:carpeta\s+|folder\s+)?[^,;]+?),?\s+((?:met|p[oó]n|pas|llev|muev|guard|junt|put|move)\w*)\s+"+_LUEGO,re.I)
def del_derecho(frase):
    x=_DELANTE.match(frase)
    if x:
        return f"{x[1]} {x[3]} {x[2]}"
    x=_DELANTE_DE_TODO.match(frase)
    return f"{x[2]} {x[3]} {x[1]}" if x else frase

def tantas(frase):
    """(5, «dame fotos de gatos») si pide cinco. (0, frase) si no dice cuántas."""
    x=_TANTAS.match(frase)
    n=simple(x[2]) if x else ""
    n=int(n) if n.isdigit() else _NUMEROS.get(n,0)
    return (n,frase[:x.end(1)]+frase[x.end():]) if 1<n<1900 and (not x[1] or simple(x[1]).split()[0] in _PEDIR|{"give","give me","pon","muestra","coge"}) else (0,frase)

# «Estas cuatro son de mi abuela» le pone ese nombre a quien sale.
_PARIENTE=re.compile(r"^(?:(?:est[aeo]s?|es[aeo]s?|[eé]l|ella|this|that|these|those|he|she)\b(?:\s+(?:\w+|de la foto|de aqu[ií]))?\s+)?(?:es|son|is|are)\s+(?:(?:de\s+|of\s+)?(?:mi|my)|(?:de\s+la|del|el|la)(?=\s+(?:abuel|madre|mam|padre|pap|t[ií][oa]\b|prim)))\s+"
    r"(abuel[oa]|madre|mam[aá]|padre|pap[aá]|herman[oa]|hij[oa]|t[ií][oa]|prim[oa]|sobrin[oa]|niet[oa]|suegr[oa]|cuñad[oa]|novi[oa]|mujer|marido|pareja|"
    r"grandma|grandpa|grandmother|grandfather|mother|mom|mum|father|dad|brother|sister|son|daughter|uncle|aunt|cousin|wife|husband|girlfriend|boyfriend|partner)\s*[.!]*$",re.I)
# «No, esas no» rechaza lo que se ve. No es una búsqueda.
_ESAS_NO=re.compile(r"^no\b[\s,.]*(?:(?:est[aeo]s?|es[aeo]s?)\s+no|(?:(?:quiero|son|eran?|es|me\s+(?:valen?|sirven?|gustan?))\s+)(?:est[aeo]s?|es[aeo]s?)|not\s+(?:those|these|that|this)(?:\s+ones?)?)\s*[.!]*$",re.I)

def rescatar(frase,r,carpetas,elegidas,gente=(),pantalla=0):
    """Arreglar los descuidos de la red cuando la frase no deja dudas."""
    s=simple(frase)
    if _ESAS_NO.match(frase) and r["orden"] not in ("quitar","deshacer"):
        r.update(VACIA)
        return True
    if r["orden"]=="deshacer" and not _ATRAS.search(s):
        # Deshacer solo si se dice. «Lo último que he hecho» son fotos.
        r["orden"]="ver"
    if r["orden"]=="deshacer" and _LIBRARSE.search(s):
        # «Deshazte de los tickets viejos» no deshace nada.
        r["orden"]="apartar"
    if r["orden"] in ("hablar","llamar","mirar","ver") and "?" not in frase:
        # Un nombre a secas: el de una persona enseña sus fotos, y el de una carpeta la abre.
        solo=sin_relleno(frase)
        suyo=next((n for n in gente if simple(n)==simple(solo)),"")
        if suyo and not elegidas:
            r.update(VACIA,orden="ver",persona=suyo)
        elif r["orden"]=="hablar" and not elegidas and carpeta_de(solo,carpetas):
            r.update(VACIA,orden="ver",carpeta=carpeta_de(solo,carpetas))
        elif r["orden"]=="hablar" and solo and len(s.split())<5 and all(p in _CORTESIA or concepto(p)[0] for p in _raices(solo)) and any(concepto(p)[0] and p not in _CORTESIA for p in _raices(solo)):
            # «Algún mapa» nombra algo que se ve.
            r.update(VACIA,orden="ver",busca=solo)
    if elegidas and re.match(r"(?:(?:y|oye|dime|sabes|and|tell me) )*(?:quien(?:es)? (?:es|son|sale|salen|esta|estan|sera)|who(?: is| are| s)|cual(?:es)? (?:es|son) (?:su|el) nombre|como se llama)\b(?!.*\b(?:busc|encuentr|localiz|ensen|find|search|show|mas fotos|otras fotos|more photos))",s):
        # «¿Quién es?» pregunta. No pone nombre.
        r.update(VACIA,orden="mirar",fotos="elegidas")
        return True
    x=_PARIENTE.match(frase) if elegidas else None
    if x:
        r.update(VACIA,orden="llamar",fotos="elegidas",destino=next((n for n in gente if simple(n)==simple(x[1])),x[1].capitalize()))
        return True
    if r["orden"] not in ("copiar","mover","deshacer") and _ORDENALO.search(s):
        r["orden"]="copiar"
    if r["orden"] in ("ver","hablar"):
        # El verbo con el que empieza, cuando no admite otra lectura. Un cambio se confirma siempre.
        x=_ULTIMO.match(frase) if _LLEVA.search(s) and "?" not in frase else None
        nombre=x[1].strip(" «»\"'") if x else ""
        if _DESHAZ.search(s):
            r["orden"]="deshacer"
        elif _CUENTA.search(s) and not (elegidas==1 and not pantalla):
            r["orden"]="contar"
        elif nombre and len(nombre)<=78 and (carpeta_de(nombre,carpetas) or nombre[:1].isupper()):
            r["orden"]="mover"
    if r["orden"] in ("quitar","mirar","hablar","ver","mover") and not r["destino"]:
        x=_SON_DE.search(frase)
        x=x if x and not re.search(r"\b(?:no|not|tampoco)\s+$",frase[:x.start()],re.I) else None
        nombre=x[1].strip(" «»\"'") if x else ""
        suya=carpeta_de(nombre,carpetas)
        if nombre and (suya or nombre[:1].isupper()) and re.match(r"(?:est[aeo]s?|es[aeo]s?|ell[ao]s|no|these|those|this|that|they"+("|son|es|van?|deber\\w+|are|is" if elegidas else "")+r")\b",s) and "?" not in frase:
            r["orden"],r["destino"]="mover",suya or nombre
            if elegidas and not re.search(r"\b(?:todas|all)\b",s):
                r["fotos"]="elegidas"
    if r["orden"]=="mover" and not r["destino"] and not nombre_nuevo(frase):
        x=_CREA.search(frase)
        suya=carpeta_cerca(y[1],carpetas) if (y:=_CON_ESOS.match(frase)) else ""
        r["destino"]=x[1].strip(" «»\"'")[:78] if x else suya
        if suya:
            r["fotos"]="elegidas" if elegidas else "estas" if pantalla else r["fotos"]
    if r["orden"]=="mover" and not r["destino"] and not nombre_nuevo(frase):
        # «Mete los vídeos de juegos en Gameplays».
        x=_ULTIMO.match(frase)
        nombre=x[1].strip(" «»\"'") if x else ""
        cerca=(carpeta_de if nombre[:1].isupper() else carpeta_cerca)(nombre,carpetas)
        if nombre and (cerca or nombre[:1].isupper()) and len(nombre)<=78:
            r["destino"]=cerca or nombre
            r["busca"]=sin_nombres(r["busca"],(nombre,))
    if elegidas and r["orden"] in ("ver","mirar","hablar","quitar") or r["orden"]=="llamar" and not r["destino"]:
        # «Este es Marcos» le pone nombre. En minúscula, solo si ya se conoce.
        x=_ES_TAL.match(frase)
        if x and not carpeta_cerca(x[1],carpetas) and not set(simple(x[1]).split())&_TIEMPO and (x[1][:1].isupper() or simple(x[1]) in map(simple,gente)):
            r["orden"],r["destino"]="llamar",x[1]
        x=_SON_SUYAS.match(frase) if r["orden"]!="llamar" or not r["destino"] else None
        suya=next((n for n in gente if x and simple(n)==simple(x[1])),"")
        if suya and "?" not in frase and "¿" not in frase:
            r["orden"],r["destino"]="llamar",suya
    x=_SON_SUYAS.match(frase) if elegidas and r["orden"] in ("ver","mirar","hablar","quitar","mover","copiar") and not r["destino"] and "?" not in frase and "¿" not in frase else None
    if x and carpeta_cerca(x[1],carpetas):
        # «Son capturas» o «esto es la playa» dicen dónde van las elegidas.
        r.update(VACIA,orden="mover",fotos="elegidas",destino=carpeta_cerca(x[1],carpetas))
        return True
    if r["orden"] in ("ver","hablar") and _CREA.search(frase) and _CON_LAS.search(frase):
        r["orden"],r["destino"]="mover",_CREA.search(frase)[1].strip(" «»\"'")[:78]
    x=_NO_SUYAS.match(frase) if elegidas and "?" not in frase and "¿" not in frase else None
    suya=next((n for n in gente if x and simple(n)==simple(x[1])),"")
    if suya:
        # «Estas no son de Ana» las separa de ella.
        r.update(VACIA,orden="quitar",fotos="elegidas",persona=suya)
        return True
    x=_NO_ES.match(frase) if elegidas and "?" not in frase else None
    suya=next((n for n in gente if x and simple(n)==simple(x[1])),"")
    if suya:
        r.update(VACIA,orden="llamar",fotos="elegidas",destino=suya)
        return True
    if x and carpeta_cerca(x[1],carpetas):
        r.update(VACIA,orden="mover",fotos="elegidas",destino=carpeta_cerca(x[1],carpetas))
        return True
    x=_PONLE.match(frase) if elegidas else None
    if x:
        r.update(orden="llamar",destino=x[1])
    if r["orden"] in ("ver","contar") and not r["carpeta"]:
        # «Cuántas hay en Perros». Si es el nombre justo de una carpeta, es ella.
        x=re.search(r"\b(?:hay|tengo|est[aá]n?|there|have|i have|are)\s+(?:en|in)\s+(?:la\s+|the\s+)?(.+?)\s*[?.!]*$",frase,re.I)
        r["carpeta"]=carpeta_de(x[1],carpetas) if x else ""
    if r["orden"] in ("ver","contar","mover","apartar","conservar"):
        r["cuantas"]=por_fecha(frase)[1] or r["cuantas"] or (tantas(frase)[0] if r["orden"]=="ver" else 0)
        x=_ESTADO.search(s)
        if x and not r["calidad"]:
            r["calidad"]="oscura" if (x[1] or x[2]).startswith(("oscur","dark")) else "borrosa"
        elif not r["calidad"] and re.search(r"\b(?!fondo|cielo|cristal|background)\w{4,}\s+(?:borros|desenfocad)[oa]s?\b",s):
            # «Capturas borrosas». Un fondo borroso no es una foto mala.
            r["calidad"]="borrosa"
    if pantalla and r["orden"] in ("ver","contar") and r["fotos"]=="todas" and (_DE_ESAS.search(s) or _SOLO.search(s)):
        r["fotos"]="elegidas" if elegidas>1 else "estas"
    if elegidas and r["orden"] in ("ver","contar","parecidas","misma_persona","hablar"):
        x=_ESTE.search(frase)
        cosa=simple(x[1]) if x else ""
        if cosa and cosa not in _NO_COSA and _MAS.search(s):
            r["orden"]="misma_persona" if de_persona(x[0]) else "parecidas"

def asentar(frase,datos,carpetas,gente,elegidas=0,pantalla=0,hoy="2027-01-01"):
    """Dejar solo lo que la frase dice. Devuelve siempre todos los campos."""
    r=dict(VACIA)
    if type(datos) is not dict or datos.get("orden") not in ORDENES:
        return r
    r.update({k:v for k,v in datos.items() if k in r and type(v) is type(r[k])})
    if r["calidad"] not in CALIDADES:
        r["calidad"]=""
    frase=re.sub(r"^\s*(?:todas|todos|all)\s+(?:of\s+)?(?=(?:est[ao]s|es[ao]s|these|those)\b)","",frase,flags=re.I)
    if r["orden"] in ("apartar","quitar"):
        frase=_FUERA.sub("",frase)
    # «En pantalla» son las que se ven, y no la carpeta Pantalla.
    frase=re.sub(r"\b(?:en|on)\s+(?:pantalla|screen|the\s+screen)\b(?=\s*[?.!]*$|\s+(?:a|en|to|into|in|que|y|and)\b)|(?<=hay )en la pantalla\b|(?<=están )en la pantalla\b","aquí",frase,flags=re.I)
    x=_NADA_SE_VE.search(frase) if r["orden"] in ("ver","contar","mover","apartar","conservar") and not escrito(frase) else None
    suya=next((n for c in CARPETAS if c[0]=="sinquerer" for n in c[1:3] if n in carpetas),"") if x else ""
    if suya:
        # Las que no enseñan nada tienen su carpeta.
        frase,r["busca"],r["sin"],r["calidad"]=" ".join((frase[:x.start()]+" "+suya+" "+frase[x.end():]).split()),"","",""
        r["carpeta"]=suya
    de_aqui=False
    if not elegidas and r["orden"] in ("ver","contar","mover","apartar","conservar"):
        # «Los perros que hay aquí» son los perros, de entre las que se ven.
        resto=" ".join(_AQUI.sub(" ",frase).split())
        sobran=_NADA|_RELLENO|_ESTAS|_PEDIR|_SALIR|_ARTICULOS|_PRONOMBRES|set(simple(r["destino"]).split())
        if resto!=" ".join(frase.split()) and any(p not in sobran and _singular(p) not in _CORTESIA and not _VERBO.match(p) for p in simple(resto).split()):
            frase,r["busca"],de_aqui=resto," ".join(_AQUI.sub(" ",r["busca"]).split()),pantalla>0
    frase=_DONDE_LOS.sub(r"\1 en ",del_derecho(carpeta_dicha(frase)))
    x=_QUE_ESTEN.match(frase) if elegidas or pantalla else None
    if x and r["orden"] not in ("hablar","deshacer"):
        r.update(VACIA,orden="mover",destino=x[1])
        frase=("muévelas a " if frase[:1].lower() in "qpn" else "move them to ")+x[1]
    if elegidas:
        frase=sin_queja(frase)
    if r["orden"]=="apartar":
        frase,r["busca"]=_PAPELERA.sub("",frase).strip() or "estas",_PAPELERA_SOLA.sub("",r["busca"])
    desde,hasta,frase,dichas_cuando=dicho_cuando(frase,hoy,(nombre_nuevo(frase),r["destino"],r["carpeta"],*((x[1],) if (x:=_CREA.search(frase)) else ()),*((x[1],) if r["orden"]=="mover" and (x:=_ULTIMO.search(frase)) and x[1][:1].isupper() else ()),*(n for n in carpetas if len(simple(n).split())>1)),gente)
    if dichas_cuando:
        r["busca"]=" ".join(p for p in r["busca"].split() if not set(simple(p).split())<=dichas_cuando)
        r["cuantas"]=0
    fuera_de_foto,miden,en_orden=[],{},False
    frase=_OTRA_VEZ.sub("",frase).strip() or frase
    if _SOLO_FOTOS.match(frase) and r["orden"] in ("ver","contar"):
        # «Solo fotos» quita los vídeos de lo que se ve.
        r.update(VACIA,orden=r["orden"],tipo="foto",fotos="estas" if pantalla else "todas")
        return r
    if r["orden"] in ("ver","contar","mover","apartar","conservar"):
        miden,frase=medidas(frase)
        if miden:
            r["busca"],r["cuantas"]=medidas(r["busca"])[1],0
        frase,fuera_de_foto=sin_gente(frase,gente)
        frase=a_solas(frase,gente)[0]
        r["sin"]=sin_personas(a_solas(r["sin"]+" "+" ".join(gente[:1]),gente)[0],[*fuera_de_foto,*gente[:1]]) if r["sin"] else ""
    entera=frase
    if sin_malas(frase)[0] and r["orden"] in ("ver","contar","mover","apartar","conservar"):
        frase,r["busca"],r["sin"],r["calidad"]=sin_malas(frase)[1],sin_malas(r["busca"])[1],"",""
    x=_SIN_TIPO.search(frase) if r["orden"] in ("ver","contar","mover","apartar","conservar") else None
    if x and (x.start() or pantalla):
        r["tipo"]="foto" if simple(x[1]).startswith(("video","clip")) else "video"
        frase,r["busca"],r["sin"]=frase[:x.start()] or "estas",_SIN_TIPO.sub("",r["busca"]),""
        if not x.start():
            r["fotos"]="elegidas" if elegidas>1 else "estas"
    else:
        x=None
    otro_tipo=r["tipo"] if x else ""
    if r["orden"]=="apartar":
        frase=re.sub(r"\s+(?:aparte|a un lado|aside|apart)\s*[.!]*$","",frase,flags=re.I)
    if rescatar(frase,r,carpetas,elegidas,gente,pantalla):
        return r
    if (r["orden"] in ("ver","contar","mover","apartar","conservar") or r["orden"]=="quitar" and not elegidas and re.search(r"\bque\s+no\b",frase,re.I)) and not escrito(frase):
        sigue=_Y_SIN.match(frase) if pantalla else None
        frase,sobra=separar("estas "+frase[sigue.end():] if sigue else frase)
        if sobra:
            r["fotos"]=("elegidas" if elegidas>1 else "estas") if sigue else r["fotos"]
            # Manda lo que dice la frase. La red a veces lo repite en otro idioma.
            r["sin"]=r["sin"] if set(_raices(r["sin"]))&set(_raices(sobra)) else sobra
            r["busca"]=separar(r["busca"])[0]
        # «Las 10 más recientes de mi perro» ya ha dicho cuáles y cuántas.
        sentido,_,frase=por_fecha(frase)
        if sentido:
            r["busca"]=por_fecha(r["busca"])[2]
            # «Más antiguas primero» cambia el orden de lo que se ve.
            en_orden=pantalla and not _ and not simple(frase)
        if r["orden"]=="ver":
            frase,r["busca"]=tantas(frase)[1],tantas(r["busca"])[1]
    frase=corregida(frase,r["busca"])
    palabras=simple(entera).split()
    juntas=set(palabras)
    if r["fotos"] not in AMBITOS:
        r["fotos"]="todas"
    # Una persona con nombre va por su nombre, también si la red la puso como texto.
    dichas=gente_pedida(entera,gente,nombre_nuevo(entera) or (r["destino"] if r["orden"]=="mover" else ""))
    r["persona"]=dichas[0] if dichas and r["orden"]!="llamar" else ""
    suyas={p for n in dichas for p in simple(n).split()}|(_JUNTOS|{"y","and","o","or"} if len(dichas)>1 else set())
    if r["persona"]:
        r["busca"]=" ".join(p for p in r["busca"].split() if simple(p) not in suyas)
    # «Fotos» a secas es cualquier cosa. Si nombra los vídeos, los dos se distinguen.
    if not juntas&_VIDEO:
        r["tipo"]=""
    elif r["tipo"] not in ("foto","video") or not juntas&_FOTO:
        r["tipo"]="" if juntas&_FOTO else "video"
    r["tipo"]=otro_tipo or r["tipo"]
    # «Una carpeta Londres 2019» es un nombre, no una fecha.
    fuera=nombre_nuevo(frase) or (r["destino"] if r["orden"]=="mover" else "")
    sin_destino=sin_nombres(frase,(fuera,)) if fuera else frase
    seguras=fechas(sin_destino,hoy)
    if dichas_cuando:
        r["desde"],r["hasta"]=desde,hasta
    elif any(seguras):
        r["desde"],r["hasta"]=seguras
    elif not any(p.isdigit() for p in simple(sin_destino).split()) and not set(simple(sin_destino).split())&_TIEMPO:
        r["desde"]=r["hasta"]=""
    r["desde"],r["hasta"]=_fecha(r["desde"]),_fecha(r["hasta"])
    if r["desde"] and r["hasta"] and r["desde"]>r["hasta"]:
        r["desde"],r["hasta"]=r["hasta"],r["desde"]
    if mala_calidad(frase)[1]:
        r["calidad"]="baja"
        r["busca"]=mala_calidad(r["busca"])[0]
        frase=mala_calidad(frase)[0]
    elif r["calidad"]=="baja":
        r["calidad"]=""
    if r["calidad"] not in ("","baja") and not (any(p.startswith(tuple(_CALIDAD[r["calidad"]].split())) for p in palabras)):
        r["calidad"]=""
    if r["cuantas"] and r["cuantas"]!=por_fecha(entera)[1] and str(r["cuantas"]) not in palabras and r["cuantas"] not in [_NUMEROS.get(p) for p in palabras]:
        r["cuantas"]=0
    if r["carpeta"] not in carpetas or not nombrada(frase,r["carpeta"]):
        r["carpeta"]=""
    # Pedir que las enseñe no es moverlas, aunque empiece por «sácame».
    mueve=any(p.startswith(("muev","muevel","mover","pasa","pon","met","llev","cambi","guard","crea","haz","junt","agrup",
                            "move","put","create","make")) for p in palabras) or bool(_CREA.search(frase) or _QUIERO_UNA.search(frase))
    if r["orden"] in ("mover","quitar") and palabras and palabras[0] in _PEDIR and not mueve:
        r["orden"]="ver"
    nueva=re.search(r"\b(?:carpeta nueva|nueva carpeta|new folder)\b",simple(frase))
    if r["orden"] not in ("llamar","hablar","deshacer","mirar") and nombre_nuevo(frase) and (mueve or nueva):
        r["orden"],r["destino"]="mover",nombre_nuevo(frase)
    if r["orden"]=="copiar" and (x:=_CREA.search(frase)) and not re.search(r"\b(?:disco|usb|pendrive|copias?|backup|copy|copies|drive|fuera|otro sitio)\b",simple(frase)):
        # «Crea una carpeta Navidad con todo esto» no saca copias.
        r["orden"],r["destino"]="mover",x[1].strip()
    if r["orden"]=="mover":
        # Las carpetas que nombra, por el sitio que ocupan: «de Memes a Papeles».
        for n in carpetas:
            if nombrada(frase,n) and _sitio(frase,n)=="a" and not (r["destino"] and nombre_nuevo(frase)):
                r["destino"]=n
            elif nombrada(frase,n) and _sitio(frase,n)=="en" and n!=r["destino"] and not r["carpeta"]:
                r["carpeta"]=n
    # El destino no es también el sitio donde mirar.
    if r["destino"]:
        r["destino"]=r["destino"].strip(" .«»\"'")
        # «Una carpeta llamada Mis papeles» es nueva, aunque exista «Papeles».
        nuevo=nombre_nuevo(frase)
        r["destino"]=(next((n for n in carpetas if simple(n)==simple(nuevo)),nuevo) if nuevo else
                      (carpeta_de if r["destino"][:1].isupper() else carpeta_cerca)(r["destino"],carpetas) or r["destino"])
        if r["carpeta"]==r["destino"]:
            r["carpeta"]=""
    if r["orden"]=="conservar" and r["destino"] and _sitio(frase,r["destino"])=="a":
        # «Guarda los mapas en Mapas» los lleva allí. No es marcarlos.
        r["orden"]="mover"
    if r["orden"] not in ("mover","llamar"):
        r["destino"]=""
    # Lo buscado sin las palabras que ya dicen los otros campos.
    escrita=escrito(frase) if r["orden"] in ("ver","contar","mover","apartar","conservar") else ""
    if escrita:
        r["texto"]=sin_nombres(escrita,(r["carpeta"],r["destino"]))
        r["busca"]=""
    elif r["texto"]:
        r["busca"]=r["busca"] or r["texto"]
        r["texto"]=""
    # Lo buscado viene de la petición y sin lo que ya dicen los otros campos.
    dichas=set(_raices(frase))
    if r["busca"] and not any(p in dichas for p in _raices(r["busca"])):
        # La red tradujo o cambió las palabras. Valen las de la persona.
        # En un cambio se respeta su traducción, porque la lista se ve antes de confirmar.
        if r["orden"] in ("ver","contar"):
            r["busca"]=sin_relleno(frase) if not any(r[k] for k in ("carpeta","persona")) else ""
    if r["busca"]:
        r["busca"]=completar(lo_movido(frase,(r["carpeta"],r["destino"]),r["busca"]) if r["orden"]=="mover" else frase,r["busca"]) or r["busca"]
        visto=set(_raices(r["busca"]))
        # «Un coche oscuro» describe el coche. No pide fotos oscuras.
        if r["calidad"] in ("oscura","pequeña") and len(visto-_RELLENO)>1 and any(
                p.startswith(tuple(_CALIDAD[r["calidad"]].split())) for p in visto):
            r["calidad"]=""
        # «Perros en la playa» busca eso. No se limita a la carpeta de la playa.
        if r["carpeta"] and len(visto-_RELLENO)>1 and set(_raices(r["carpeta"]))&visto:
            r["carpeta"]=""
        # «Nieve y montañas» pide las dos cosas a la vez, no nieve en esa carpeta.
        if r["carpeta"] and r["orden"] in ("ver","contar") and not abre_carpeta(frase):
            p=simple(frase).split()
            i=next((i for i,x in enumerate(p) if i and set(_raices(x))&set(_raices(r["carpeta"])) and
                    {"y","and","con","with"}&set(p[max(0,i-2):i])),0)
            if i and set(_raices(" ".join(p[:i])))&visto:
                r["busca"],r["carpeta"]=sin_relleno(frase),""
    gastadas=lambda p:(r["tipo"] and p in _VIDEO or (r["desde"] or r["hasta"]) and (p in _TIEMPO or p.isdigit()) or
        r["calidad"] and p.startswith(tuple(_CALIDAD[r["calidad"]].split())) or r["persona"] and p in simple(r["persona"]).split())
    limpia=[p for p in r["busca"].split() if not gastadas(simple(p))]
    while limpia and simple(limpia[-1]) in _RELLENO:
        limpia.pop()
    while limpia and (simple(limpia[0]) in _RELLENO or simple(limpia[0]) in _ARTICULOS|{"from","about","sobre","desde"} and len(limpia)>1):
        limpia.pop(0)
    r["busca"]=" ".join(limpia)
    if r["sin"] and not any(p in _raices(entera) for p in _raices(r["sin"])):
        r["sin"]=""
    if simple(r["sin"]) in ("nadie","nobody","no one","anyone","anybody"):
        r["sin"]="gente" if simple(r["sin"])=="nadie" else "people"
    if elegidas>1 and r["orden"] not in CON_FOTOS and any(r[c] for c in ("busca","texto","carpeta","persona","tipo","desde","hasta","calidad")) and r["fotos"]!="elegidas" and re.search(
            r"\b(?:de|entre|from|of|among) (?:las? |the |todas )?(?:estas|estos|esas|esos|ellas|ellos|elegidas|seleccionadas|marcadas|these|those|them|selected)\b",
            simple(frase)):
        # Con varias elegidas, «de estas» son ellas y no todo lo que hay en pantalla.
        r["fotos"]="elegidas"
    if r["orden"] in ("ver","contar","mover","apartar","conservar") and (r["busca"] or r["texto"] or r["carpeta"]) and not senala(frase):
        r["fotos"]="todas"
    igual=carpeta_de(r["busca"],carpetas)
    if igual and igual!=r["destino"] and not r["sin"] and r["fotos"]=="todas" and r["carpeta"] in ("",igual):
        r["carpeta"],r["busca"]=igual,""
    if r["carpeta"] and carpeta_de(r["busca"],[r["carpeta"]]):
        r["busca"]=""
    if r["orden"]=="llamar" and set(simple(r["destino"]).split())<=_GENTE|_RELLENO and r["destino"] not in gente:
        # «¿Quién es esta mujer?» no dice ningún nombre.
        r["orden"]="misma_persona" if any(p.startswith(("busc","encuentr","mas","otras","find","more","other")) for p in palabras) else "mirar"
        r["destino"]=""
    if r["orden"] in ("parecidas","misma_persona"):
        r["orden"]="misma_persona" if de_persona(frase) else "parecidas"
    elif elegidas and r["orden"]=="ver" and set(_raices(r["busca"]))<={_singular(p) for p in _PRONOMBRES} and r["busca"]:
        r["orden"]="misma_persona"
    elif elegidas==1 and (r["orden"]=="contar" or r["orden"]=="ver" and r["fotos"]=="elegidas") and re.search("(en|in) (la|esta|this|the) (foto|imagen|photo|picture)",simple(frase)):
        r["orden"]="mirar"
    elif r["orden"]=="desmarcar" and not any(p.startswith(("marc","desmarc","favorit","conserv","mark","unmark")) for p in palabras):
        r["orden"]="quitar"
    if r["orden"]=="quitar" and not elegidas and not any(r[k] for k in ("busca","carpeta","persona","calidad","tipo")) and not senala(frase) and any(concepto(p)[0] for p in sin_atender(frase,r)):
        r["orden"]="apartar"
    if r["orden"]=="quitar" and r["fotos"]=="todas" and r["carpeta"] and not r["busca"] and not elegidas and not re.search(
            r"\b(?:de|from|out of)\s+(?:la\s+|the\s+)?(?:carpeta\s+|folder\s+)?(?:de\s+)?"+re.escape(simple(r["carpeta"]))+r"\b",simple(frase)):
        # «Quita todas las capturas» no quiere ninguna. «Quítalas de Capturas» las saca de ahí.
        r["orden"]="apartar"
    if r["orden"]=="quitar" and r["fotos"]=="todas" and not r["carpeta"] and (r["busca"] or r["calidad"] or r["tipo"]):
        r["orden"]="apartar"
    if r["orden"] in CON_FOTOS or r["orden"] in ("hablar","deshacer","copiar"):
        for k in ("busca","sin","texto","carpeta","persona","tipo","desde","hasta","calidad"):
            r[k]=""
        r["cuantas"]=0
    if r["orden"]=="mover" and not any(r[k] for k in ("busca","texto","carpeta","persona","tipo","desde","hasta","calidad")):
        # «Crea Viajes con las fotos de trenes» dice cuáles, aunque la red lo olvide.
        x=_CON_LAS.search(frase) or _CON_THE.search(frase) or _LO_DE.search(frase) or _COSA_A.search(frase)
        cosa=sin_relleno(_COLETA.sub("",x[1])) if x else ""
        if cosa and not set(simple(cosa).split())<=_NADA|_RELLENO|_ESTAS:
            r["busca"]=cosa
            r["fotos"]="estas" if pantalla and senala(frase) else "todas"
            igual=carpeta_de(cosa,carpetas)
            if igual and igual!=r["destino"]:
                r["carpeta"],r["busca"]=igual,""
        if r["busca"] and all(p in _NADA|_RELLENO|_ESTAS or _singular(p) in _CORTESIA for p in simple(r["busca"]).split()):
            r["busca"]=""
    if r["orden"] in ("ver","contar") and not any(r[k] for k in ("busca","texto","carpeta","persona","tipo","desde","hasta","calidad")):
        # La red dejó fuera lo que se pide. Se busca con las palabras de la persona.
        r["busca"]=sin_relleno(frase)
        if all(p in _NADA|_RELLENO|_FOTO|_VIDEO|_PEDIR|_ESTAS or _VERBO.match(p) and not re.search(r"\b(?:de|con|of|with) "+p+r"\b",simple(frase)) for p in simple(r["busca"]).split()):
            r["busca"]=""
    elif r["orden"] in ("ver","contar") and not any(r[k] for k in ("busca","texto","carpeta")):
        # «Vídeos donde salgan delfines» no son todos los vídeos, ni «Ana en la playa» todas las de Ana.
        faltan=[p for p in sin_atender(frase,r) if simple(p) not in suyas and simple(p) not in _GENTE]
        if faltan:
            cosa=completar(frase," ".join(faltan)) or " ".join(faltan)
            r["busca"]=sin_relleno(" ".join(p for p in cosa.split() if not gastadas(simple(p))))
    if r["fotos"]=="todas" and r["orden"] in ("ver","contar","mover","apartar","conservar") and not (r["texto"] or r["sin"] or r["persona"]):
        # «Memes de gatos» no es la carpeta de gatos. Si la red suelta algo que se puede ver, vuelve.
        faltan=[p for p in sin_atender(frase,r) if concepto(p)[0]]
        if faltan:
            resto=lo_movido(frase,(r["destino"],)," ".join((r["busca"],r["carpeta"],*faltan))) if r["destino"] else frase
            # «Los documentos que estén en Memes» son solo los de esa carpeta.
            dentro=r["carpeta"] if r["orden"]=="mover" and r["carpeta"] and _sitio(frase,r["carpeta"])=="en" else ""
            entera=completar(sin_nombres(resto,(dentro,)) if dentro else resto," ".join((r["busca"] or "" if dentro else r["busca"] or r["carpeta"],*faltan)))
            entera=" ".join(p for p in entera.split() if not gastadas(simple(p)))
            if entera:
                r["busca"],r["carpeta"]=sin_relleno(entera),dentro
                igual=carpeta_de(r["busca"],carpetas)
                if igual and igual!=r["destino"] and not dentro:
                    r["carpeta"],r["busca"]=igual,""
    if r["orden"] in ("ver","contar","mover","apartar","conservar") and r["busca"] and not r["desde"] and not r["hasta"]:
        # «De noche con estrellas» describe la foto. No es una fecha.
        momento=[p for p in sin_atender(frase,r) if simple(p) in ("noche","night","madrugada","dia","day")]
        if momento:
            r["busca"]=completar(lo_movido(frase,(r["destino"],),r["busca"]) if r["destino"] else frase,momento[0]+" "+r["busca"]) or r["busca"]
    partes=("busca","texto","carpeta","persona","tipo","desde","hasta","calidad")
    if r["orden"] in ("ver","contar","mover","apartar","conservar") and not senala(frase):
        # «Mueve las consolas» son todas las consolas, aunque en pantalla haya gatos.
        faltan=sin_atender(frase,r) if r["orden"] not in ("ver","contar") and not any(r[k] for k in partes) else []
        if faltan:
            resto=lo_movido(frase,(r["destino"],)," ".join(faltan)) if r["destino"] else frase
            r["busca"]=sin_relleno(completar(resto,con_lo_de_antes(resto,faltan[0])+" "+" ".join(faltan)) or " ".join(faltan))
            igual=carpeta_de(r["busca"],carpetas)
            if igual and igual!=r["destino"]:
                r["carpeta"],r["busca"]=igual,""
        # «Aparta los vídeos» no nombra un tema. Puede ser de lo que se ve.
        if any(r[k] for k in partes[:4]):
            r["fotos"]="todas"
    igual=carpeta_de(r["busca"],carpetas) if r["fotos"]=="todas" and not r["sin"] and not r["carpeta"] and _CAPTURAS.match(simple(r["busca"])) else ""
    if igual and igual!=r["destino"]:
        r["carpeta"],r["busca"]=igual,""
    concreta=any(r[k] for k in partes) or bool(miden) or bool(fuera_de_foto)
    if r["orden"] in CON_FOTOS:
        r["fotos"]="elegidas"
    elif r["orden"]=="ver" and not concreta and not r["sin"]:
        r["fotos"]="estas" if en_orden else "todas"
    elif r["orden"] not in ("ver","contar","copiar","deshacer","hablar") and not concreta:
        # Sin nada que buscar, un cambio solo puede ser sobre lo que se ve o lo elegido.
        # Con fotos elegidas son ellas, que son menos, salvo que pida todas.
        enteras=re.search(r"\b(?:todas|todos|todo|pantalla|all|everything|screen)\b",simple(frase)) and r["fotos"]=="estas"
        r["fotos"]="elegidas" if elegidas and not enteras else "estas"
        faltan=sin_atender(frase,r) if not elegidas and _LAS_QUE.search(simple(frase)) else []
        if r["orden"]=="quitar" and not re.search(r"\bque no\b",simple(frase)) and any(concepto(p)[0] or simple(p) in _GENTE for p in faltan):
            # «Quita las que salga gente» no las quita todas.
            r["busca"]=" ".join(faltan)
        elif faltan or not elegidas and re.search(r"\bque no\b",simple(frase)) and _LAS_QUE.search(simple(frase)):
            # «Las que no sirvan» no dice cuáles. Se pregunta, en vez de tomar todas las que se ven.
            r["fotos"]="todas"
    if r["fotos"]=="estas" and not pantalla and concreta:
        # No hay ninguna a la vista, así que son todas las que cumplen.
        r["fotos"]="todas"
    if r["fotos"]=="elegidas" and not elegidas and r["orden"] not in CON_FOTOS and pantalla:
        r["fotos"]="estas"
    if de_aqui and r["fotos"]=="todas":
        r["fotos"]="estas"
    if fuera_de_foto and r["orden"] in ("ver","contar","mover","apartar","conservar"):
        r["sin"]=", ".join([*fuera_de_foto,*([r["sin"]] if r["sin"] else [])])
    return r

_AQUI=re.compile(r"\b(?:(?:(?:que|that)\s+)?(?:hay|est[aá]n?|se\s+ven?|salen?|tengo|aparecen?|are|is)\s+|(?:de|from|of)\s+(?=aqu|ah|here))?(?:aqu[ií]|ah[ií]|(?:en|de)\s+esta\s+(?:carpeta|vista|pantalla)|(?:on|in|from)\s+this\s+(?:folder|screen|view)|here)(?!\w)",re.I)
_NADA_SE_VE=re.compile(r"(?:\b(?:en|donde|que|las|los|fotos|v[ií]deos|photos|pictures|videos|ones|where|that)\s+)*\b(?:no\s+se\s+(?:ve|vea|ven|distingue|distinga|aprecia|entiende)\s+(?:absolutamente\s+)?nada|(?:you\s+)?can(?:['’]?t|not)\s+see\s+anything|nothing\s+(?:is\s+visible|can\s+be\s+seen)|(?:hech|sacad|tomad)[ao]s\s+(?:sin\s+querer|por\s+(?:error|accidente))|taken\s+by\s+(?:accident|mistake)|accidental(?:\s+(?:photos|pictures))?)\b",re.I)
_LAS_QUE=re.compile(r"\b(?:las|los|aquellas|aquellos|ones|those|photos|pictures|videos) (?:que|that|which)\b")
# «Los memes fuera» es apartarlos. «Por fuera» no.
_FUERA=re.compile(r"(?<!\bpor)[\s,]+(?:fuera|a la (?:basura|papelera)|out|away|in the (?:bin|trash))\s*[.!]*\s*$",re.I)
# Señalar lo que se ve o lo elegido: «estas», «muévelas», «de ahí», «solo las de noche», «las borrosas».
_SENALA=re.compile(r"\b(?:est[aeo]s?|es[aeo]s?|aquel(?:la|los|las)?|ell[ao]s?|pantalla|vista|aqui|ahi|alli|elegid\w+|seleccionad\w+|marcad\w+|resultados?|solo|solamente|todas|todos|"
                   r"this|these|that|those|them|it|here|screen|shown|selected|only|ones?|results?|all)\b|^(?:no\s+|not\s+)?(?:es|son|is|are)\b|^(?:y|and) (?:en|con|sin|in|on|with|without)\b|"
                   r"\b(?:las|los|the)\s+(?:de|del|que|borros|oscur|movid|pequen|mal|peor|mejor|pixelad|desenfocad|blurry|dark|bad)")
_ESTAR=re.compile(r"\best(?:á|án|é|én)\b",re.I)
_ENCLITICO=re.compile(r"\w+(?:a|e|o|ar|er|ir|an|en|ad)(?:me|se)?l[ao]s?$")

_TODOS_LOS=re.compile(r"\b(?:tod[oa]s (?:l[oa]s|mis)|all (?:of )?(?:the|my)) (?!(?:que|de|del|con|sin|en|demas|otr[oa]s|fotos?|videos?|imagenes|photos?|videos?|pictures?|pics|ones|that|from|with|\w+[ai]d[oa]s)\b)(?=\w)")
def senala(frase):
    """Verdadero si la frase se refiere a fotos que ya se ven o están elegidas."""
    # «Todos los gatos» son todos, y no solo los que se ven.
    s=_TODOS_LOS.sub(" ",simple(_ESTAR.sub(" ",frase)))
    return bool(_SENALA.search(s) or _SOLO.search(s)) or any(_ENCLITICO.match(p) and _VERBO.match(p) for p in s.split())

# Palabras que acompañan a una petición sin pedir nada más.
_NUMEROS={p:n for n,ps in enumerate(("","un una uno one","dos two","tres three","cuatro four","cinco five","seis six","siete seven","ocho eight","nueve nine","diez ten"))
          for p in ps.split()}
_CORTESIA={_singular(p) for p in """por favor porfa gracias oye vale venga bueno pues ahora luego despues solo solamente tambien ademas ya si no me te se le les nos
   lo la los las eso esto esa ese esos esas este esta estos estas aquel aquella ellas ellos ella suyo suya mi mis tu tus nuestro nuestra
   quiero quisiera querria necesito puedes podrias puede gustaria haz hazme hacer crea crear nueva nuevo carpeta tema sitio lugar album llame llama llamada llamado llamar
   nombre ver verlas mira mostrar muestrame muestra muestras ensena ensename ensenar ensenas dame sacame saca sacalas sacar busca buscame buscar encuentra encuentrame
   encontrar localiza filtra lista ponme pon ponlas ponlos ponla poner pone ponga mete metelas metelos metela meter mueve muevelas muevelos muevela mover pasa pasalas
   pasalos pasala pasame pasar lleva llevalas llevate llevar coge guarda guardalas guardar junta agrupa cambia cambialas separa aparta apartalas apartar quita quitalas
   quitame quitar elimina borra borralas borrar tira marca marcar conserva cuenta cuentame contar cuantas cuantos cuanto cuales cual que quien donde cuando como cada
   hay haya habia tengo tenga tengan tienen tiene tienes tenia ten salga salgan sale salen salir salia aparece aparezca aparecen aparezcan vea vean ve ven son sea sean es
   esta estan esten hice hicimos hizo saque tome tomadas hechas hecho sacadas guardadas todo todos toda todas entero entera mas otra otro otras otros alguna algun algunas
   algo cosa foto fotografia imagen video archivo elegida elegido seleccionada seleccionado marcada marcado pantalla biblioteca coleccion galeria disco ahi aqui alli dentro
   fuera vista junto total basura hacia entre sobre para pero sin salvo excepto menos cuya cuyo bien mal muy tan tal
   please thanks just only also then now i me my we our you your it its this that these those them they can could would want need like show give find search look get make
   create new folder topic place called named move put take place group set aside remove delete trash keep count how many much which what who where when are is be was were
   there have has had do does all any every some more other another photo picture image video clip file selected screen library collection appear appears showing contain
   containing taken here out back up so if not but except without he has ha siempre nada pinta pintan encanta encantan gusta gustan one ones
   selecciona seleccioname escoge elige select pick mucho medio buena bueno buenas buenos good quedo quedarme quedamos qiero kiero keep
   rid forever nothing love like likes perder perderla perderlas nunca jamas lose never salieron quedaron""".split()}

_VERBO=re.compile(r"(?:abr|elimin|borr|quit|sac|muev|mov|pas|pon|met|llev|guard|junt|agrup|apart|separ|cambi|desh|busc|encuentr|ensen|mostr|muestr|conserv|"
                  r"marc|desmarc|recog|cog|trae|cre|cont|cuent|filtr|list|ve|mir|dej|traslad|coloc|descart|recuper|tir|ocult|escond|archiv|vuelv|volv|mand|envi|ech|retir|coloqu|pong|clasific|orden|regres|devuelv|junt|suelt|traslad)(?:[aeiouy]r?|emos|amos)?n?(?:me|te|se|nos)?(?:l[aoe]s?)?$"
                  r"|open(?:s|ed)?$|sav(?:e|ing)$|display$|list$")
_DE_TEXTO=re.compile(r"(?:documento|papel|carta|cartel|texto|palabra|frase|letrero|captur|screenshot|habl|trat|mencion|pon|dig|dic|lea|leer|escrit|document|paper|letter|sign|say|word|text|writt|about|talk|mention|note)")

_ESAS_TANTAS=re.compile(r"\b(?:estas|estos|esas|esos|las|los|these|those|the)\s+(\w+)(?:\s+(?:fotos?|videos?|imagenes|photos?|videos?|elegidas|seleccionadas|selected|de)\b|\s*$|\s+(?:a|en|no|son|to|into|in|not|are|do)\b)")

def cuantas(frase):
    """Cuántas dice la persona que ha elegido: «estas tres» es 3. Cero si no lo dice."""
    x=_ESAS_TANTAS.search(simple(frase))
    return 0 if not x else int(x[1]) if x[1].isdigit() and len(x[1])<7 else _NUMEROS.get(x[1],0)

_sabidas=None
def conocidas():
    """Las palabras que el asistente entiende. A ellas se acercan las mal escritas."""
    global _sabidas
    if _sabidas is None:
        import frases
        textos=[*frases._PALABRAS,*frases._PALABRAS.values(),*frases._EQUIVALENCIAS,*frases._EQUIVALENCIAS.values(),*frases._FOTOS,*frases._VIDEOS,
                *_CORTESIA,*_TIEMPO,*_ANTES,*_FOTO,*_VIDEO,*_RELLENO,*_PEDIR,*_CORTA,*_SALIR,*_GENTE,*_VARIOS,*(x for t in TEMAS.values() for x in t[1:3]),
                *(x for c in CARPETAS for x in c[1:3]),*(w.replace("|"," ") for listas in _CONCEPTOS.values() for w in listas),
                "repetida repetidas duplicada duplicadas parecida parecidas similares iguales borrosa borrosas oscura oscuras ordena ordenalas ordenar deshaz "
                "nochevieja nochebuena carnaval carnavales halloween reyes valentin finde principios finales mediados weekend valentine "
                +" ".join(_DIAS)+" deshacer muestramelas ensenamelas muevelas documento documentos carpetas personas quienes duplicates similar blurry dark organize sort undo folders people"]
        s={p for t in textos for p in simple(t).split() if len(p)>3 and p.isalpha()}-{"qiero","kiero"}
        # Enteras, y no como quedan al quitarles el plural.
        s=(s-{"nombr","pued","siempr","solament","hazm"})|{"nombre","puede","siempre","solamente","hazme"}
        # También su plural, para no tomar «telescopios» por una falta.
        _sabidas=frozenset(s|{p+("s" if p[-1] in "aeiou" else "es") for p in s-_CORTESIA-_CORTA-_RELLENO if p[-1]!="s"}|{"fotos","carpetas","videos","imagenes"})
    return _sabidas

def sin_atender(frase,r):
    """Palabras con sentido que la orden no recoge. Se avisan en vez de callarlas."""
    dichas={p for k in ("busca","sin","texto","carpeta","destino","persona") for p in _raices(r[k])}
    if r["calidad"]:
        frase=mala_calidad(frase)[0]
    for es,en in (*((t[1],t[2]) for t in TEMAS.values()),*((c[1],c[2]) for c in CARPETAS)):
        # La carpeta se puede decir en el otro idioma.
        if {es,en}&{r["carpeta"],r["destino"]}:
            dichas.update(_raices(es)+_raices(en))
    frase=corregida(frase,r["busca"])
    if r["orden"]=="quitar":
        # «Estas no son gatos» explica por qué. Lo que se pide es quitarlas.
        frase=re.sub(r"\b(?:no son|no es|no sean|are not|aren'?t|is not|isn'?t) .*","",frase,flags=re.I)
    de_calidad=tuple((_CALIDAD[r["calidad"]]+" calidad definicion quality poca peque small fea").split()) if r["calidad"] else ()
    faltan=[]
    for p in re.findall(r"[\w'-]+",frase):
        q=" ".join(_raices(p))
        if (not q or len(q)<3 and not q.isdigit() or r["orden"] in ("conservar","desmarcar") and simple(p).startswith("favorit") or _VERBO.match(simple(p)) or r["texto"] and _DE_TEXTO.match(simple(p)) or q in dichas or q in _CORTESIA or q in _RELLENO or simple(p) in _ARTICULOS|_PEDIR|_SALIR|_CORTA|_PRONOMBRES or
                r["tipo"] and simple(p) in _VIDEO|_FOTO or (r["desde"] or r["hasta"]) and (simple(p) in _TIEMPO|_ANTES or any(c.isdigit() for c in p)) or
                r["cuantas"] and (p.isdigit() or simple(p) in _NUMEROS) or cuantas(frase) and (p.isdigit() or simple(p) in _NUMEROS) or de_calidad and simple(p).startswith(de_calidad)):
            continue
        faltan.append(p)
    return faltan

def es_nombre(frase):
    """Respuesta corta a «¿a qué carpeta?»: «a Viajes» o «Viajes 2019». Si no lo parece, vacía."""
    if nombre_nuevo(frase):
        return nombre_nuevo(frase)
    p=re.sub(r"^\s*(?:(?:a|en|to|into|in)\s+)?(?:(?:la|el|una|the|a)\s+)?(?:(?:nueva|new)\s+)?(?:(?:carpeta|folder)\s+)?(?:(?:de|called|llamada)\s+)?","",frase,flags=re.I).strip(" .,;:!«»\"'")
    t=simple(p).split()
    if not t or len(t)>5 or "?" in frase or any(x in _PEDIR or x in ("no","nada","cancela","cancelar","deja","dejalo","cancel","nothing","olvidalo") or
            x.startswith(("mueve","pasa","aparta","deshaz","ordena","move","undo","organi")) for x in t):
        return ""
    return p[:78]

def de_cuantas(frase):
    """«¿Cuántas carpetas hay?» pregunta por ellas y no por fotos. «carpetas», «personas» o vacía."""
    x=re.match(r"(?:(?:y|oye|dime|sabes|and|tell me) )*(?:cuant[ao]s|how many) (?:(carpetas?|temas?|folders?|topics?)|(personas?|gente|people|persons?))(?: (?:distint[ao]s|diferentes|different|en total|tengo|hay|has (?:hecho|creado|encontrado|reconocido)|conoces|reconoces|aparecen|salen|are there|do i have|do you know|did you find|have you found|in total))*$",simple(frase))
    return "" if not x else "carpetas" if x[1] else "personas"

def de_mi(frase,gente=()):
    """«Donde salgo yo». El programa no sabe quién habla, salvo que alguien se llame «Yo»."""
    if {"yo","me"}&{simple(n) for n in gente}:
        return False
    return bool(re.search(r"\b(?:salgo|salga yo|aparezco|aparezca yo|estoy yo|este yo|fotos? mi[ao]s?|videos? mi[oa]s?|(?:de|con|sin) mi(?= *$| y )|(?:photos?|pictures?|pics?|videos?) (?:of|with|without) me|(?:where|that) i(?:'m| am)? (?:in|appear)|i appear)\b",simple(frase)))

def de_repetidas(frase,orden):
    """«Borra las repetidas». Las copias exactas ya se apartan solas al ordenar."""
    return orden["orden"] in ("apartar","quitar") and orden["fotos"]!="elegidas" and lugar(frase,dict(orden,orden="ver"))=="Repetidas"

# Sitios de la aplicación que no son carpetas de tema.
_LUGARES=((r"repetid[oa]s?|duplicad[oa]s?|duplicates?|duplicated","Repetidas"),
          (r"sin (?:tema|clasificar|carpeta)|no tienen? (?:tema|carpeta)|unsorted|without (?:a )?(?:topic|folder)|por revisar|dudos[oa]s?|to review|unsure|doubtful","Dudas"),
          (r"apartad[oa]s?|set aside","Apartadas"),
          (r"conservad[oa]s?|favorit[oa]s?|favou?rites?|kept","Conservadas"),
          (r"(?:no se (?:pudieron|han podido|pueden|abrieron)|no abren|broken|corrupt)[a-z ]*","No se pudo analizar"))

def lugar(frase,orden):
    """«Enséñame las repetidas» es un sitio de la aplicación y no algo que se vea."""
    if orden["orden"] not in ("ver","contar","mover"):
        return ""
    f=simple(frase)
    for patron,vista in _LUGARES:
        x=re.search(r"\b(?:"+patron+r")\b",f)
        if x and (not orden["busca"] or set(_raices(orden["busca"]))<=set(_raices(x[0]))):
            return vista
    return ""
