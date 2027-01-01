"""Consultas efímeras ES/EN para el codificador de texto local. Sin historial.

Small, deterministic Spanish vocabulary for the image model. Unrecognised
words remain part of the prompt. No external translator, OCR or file input.
"""
import re
import unicodedata
from base import comprobar

# English prompts and common Spanish forms. Keep a plain dictionary
# with no user-generated rules or regular expressions.
_GRUPOS = """
dog perro perra perrito
dogs perros perras perritos
puppy cachorro cachorra cachorros cachorrito cachorrita
cat gato gata gatito gatita
cats gatos gatas gatitos gatitas
macaw guacamayo guacamayos
cockatoo cacatua cacatuas
lovebird agapornis inseparable
parrot loro loros cotorra cotorras
bird pajaro pajara pajarito ave
birds pajaros pajaritos aves
canary canario canarios
penguin pinguino pinguinos
horse caballo caballos yegua
fish pez peces
duck pato patos
rabbit conejo conejos
hamster hamster
turtle tortuga tortugas
butterfly mariposa mariposas
pet mascota mascotas
animal animal animales
cage jaula jaulas
family familia familiar familiares
people gente personas
person persona
child nino nina peque
children ninos ninas
baby bebe bebes
woman mujer chica
man hombre chico
mother madre mama
father padre papa
parents padres
grandparents abuelos
grandmother abuela
grandfather abuelo
brother hermano
sister hermana
friends amigos amigas
couple pareja
group grupo grupos
face cara rostro caras rostros
portrait retrato retratos
smiling sonriendo sonrisa
hugging abrazo abrazando
birthday cumple cumpleanos
anniversary aniversario aniversarios
reunion reunion reuniones
relatives parientes
selfie selfi autofoto
selfies selfis autofotos
crowd multitud
perched posado posados posada posadas
feathers pluma plumas
nest nido nidos
leash correa correas
collar collar collares
cake pastel pasteles tarta tartas
wedding boda bodas
celebration celebracion celebraciones
party fiesta fiestas festejo festejos
christmas navidad navidades
concert concierto conciertos
stage escenario
music musica
guitar guitarra guitarras
computer ordenador ordenadores computadora computadoras informatica informatico informaticos
peripherals periferico
rack bastidor bastidores
connector conector conectores
adapter adaptador adaptadores
circuit circuito circuitos
charger cargador cargadores
memory memoria memorias
processor procesador procesadores
fan ventilador ventiladores
battery bateria baterias
graphics graficos
electronic electronicos electronicas electronico
laptop portatil portatiles
monitor monitores
screen pantalla pantallas
desk escritorio escritorios
table mesa mesas
keyboard teclado teclados
mouse raton ratones
headphones cascos auriculares
printer impresora impresoras
speakers altavoces
server servidor servidores
hardware componentes perifericos
electronics aparato aparatos dispositivo dispositivos electronica
wires cables
board placa placas
camera camara camaras videocamara videocamaras
phone movil moviles telefono telefonos
console consola consolas videoconsola videoconsolas
controller mando mandos
screenshot captura capturas pantallazo pantallazos recorte recortes
gameplay partida partidas jugando jugabilidad
video_game juego juegos videojuego videojuegos
menu menu menus
software programa programas
application aplicacion aplicaciones
website pagina webapp paginas
chat conversacion conversaciones charla charlas
messages mensajes
code codigo programacion
drawing dibujo dibujos
cartoon caricatura caricaturas
illustration ilustracion ilustraciones
painting pintura pinturas cuadro cuadros
comic comic comics
advertisement anuncio anuncios
poster cartel carteles
wallpaper fondo fondos
documents documentos papeleo
scanned escaneado escaneada escaneados escaneadas
scan escaneo escaneos
contract contrato contratos
identification identificacion identificaciones
signature firma firmas
label etiqueta etiquetas
calendar calendario calendarios
slide diapositiva diapositivas
presentation presentacion presentaciones
math matematicas
library biblioteca bibliotecas
school escuela colegio
diagrams esquemas diagramas
notebook cuaderno cuadernos libreta libretas
document documento
paper papel papeles folio folios
notes apuntes notas
book libro libros
newspaper periodico prensa
blackboard pizarra
handwriting manuscrito manuscrita
receipt recibo recibos ticket tickets
invoice factura facturas
passport pasaporte pasaportes
card tarjeta tarjetas
map mapa mapas
landscape paisaje paisajes panoramica panoramicas
nature naturaleza campo
beach playa playas
coast costa costas litoral
sea mar
ocean oceano
waves olas
river rio rios
lake lago lagos
waterfall cascada cascadas
forest bosque bosques
mountains montana montanas sierra
snow nieve nevado nevada nevadas nevados
desert desierto
island isla islas
sand arena
cliffs acantilado acantilados
valley valle valles
field campos prado prados
countryside campina
path sendero senderos
hiking senderismo
camping acampada campamento
mountain montanoso montanosa
scenery vistas
horizon horizonte
fog niebla
storm tormenta tormentas
reflection reflejo reflejos
autumnal otonal
sun sol
sunset atardecer atardeceres anochecer
sunrise amanecer amaneceres
moon luna
sky cielo cielos
clouds nubes nublado
stars estrellas
night noche nocturno nocturna
day dia
rain lluvia lloviendo
rainbow arcoiris
light luz luces
tree arbol arboles
flower flor flores
rose rosal rosas
garden jardin jardines
plant planta plantas
grass cesped hierba
water agua
fire fuego
city ciudad ciudades
village pueblo pueblos
building edificio edificios
street calle calles
house casa casas hogar
bridge puente puentes
tower torre torres
castle castillo castillos
church iglesia iglesias
park parque parques
museum museo museos
road carretera carreteras camino
pool piscina piscinas
holiday vacaciones
travel viaje viajes excursion excursiones
summer verano
winter invierno
autumn otono
spring primavera
boat barco barcos lancha
plane avion aviones
airport aeropuerto aeropuertos
train tren trenes
car coche coches auto autos vehiculo vehiculos carro carros
truck camion camiones
motorcycle moto motos motocicleta motocicletas
bicycle bici bicis bicicleta bicicletas
football futbol
ball pelota balon
sports deporte deportes
running corriendo
walking paseando caminando
flying volando
swimming nadando
sleeping durmiendo dormido dormida
sitting sentado sentada
jumping saltando
eating comiendo
food comida comidas alimentos alimento
meal cena almuerzo cenas
breakfast desayuno desayunos
kitchen cocina
dish plato platos
seafood pescado pescados
rice arroz
soup sopa sopas
pizza pizzas
vegetables verdura verduras
cheese queso quesos
chocolate chocolate
sweets dulces
cookies galleta galletas
juice zumo zumos jugo jugos
tea infusiones infusion
restaurant restaurante restaurantes
bar bares
cafe cafeteria cafeterias
drink bebida bebidas
coffee cafe cafes
cup taza tazas
glass vaso vasos copa copas
bottle botella botellas
beer cerveza cervezas
wine vino
bread pan
salad ensalada ensaladas
fruit fruta frutas
apple manzana manzanas
orange naranja naranjas
meat carne
chicken pollo
hamburger hamburguesa hamburguesas
sandwich bocadillo bocadillos
dessert postre postres
ice_cream helado helados
chair silla sillas
sofa sillon
bed cama camas
window ventana ventanas
door puerta puertas
room habitacion habitaciones cuarto
office oficina oficinas despacho despachos
toys juguetes
shoes zapatos zapatillas
clothes ropa
hat gorra sombrero
glasses gafas
red rojo roja rojos rojas
blue azul azules
yellow amarillo amarilla amarillos amarillas
green verde verdes
black negro negra negros negras
white blanco blanca blancos blancas
brown marron marrones
grey gris grises
pink rosa
purple morado morada violeta
golden dorado dorada
dark oscuro oscura oscuros oscuras
bright luminoso luminosa
large grande grandes
small pequeno pequena pequenos pequenas
old antiguo antigua antiguos antiguas viejo vieja
new nuevo nueva
two dos
three tres
four cuatro
many muchos muchas
in en dentro
with con
and y e
or o
beside junto cerca lado
under debajo bajo
above sobre encima
behind detras
outside fuera
"""
_PALABRAS={}
for _linea in _GRUPOS.splitlines():
    if _linea:
        _termino,*_formas=_linea.split()
        for _forma in _formas:
            if _forma in _PALABRAS:
                raise ValueError("VOCABULARIO")
            _PALABRAS[_forma]=_termino.replace("_"," ")

_EQUIVALENCIAS={
    "puesta de sol":"sunset", "puestas de sol":"sunset", "puesta del sol":"sunset",
    "fuegos artificiales":"fireworks", "captura de pantalla":"screenshot",
    "capturas de pantalla":"screenshots", "pantallazo de ordenador":"computer screenshot",
    "torre de ordenador":"computer case", "caja del ordenador":"computer case",
    "blanco y negro":"black and white", "primer plano":"close up",
    "tarjeta grafica":"graphics card", "placa base":"motherboard",
    "disco duro":"hard drive", "campo de futbol":"soccer field",
    "mesa de trabajo":"desk", "ordenador portatil":"laptop",
    "frente a":"in front of", "delante de":"in front of",
    "al lado de":"next to", "al lado del":"next to", "junto a":"next to",
    "junto al":"next to", "cerca de":"near", "cerca del":"near",
    "de noche":"at night", "de dia":"in daylight", "al aire libre":"outdoors",
    "en casa":"at home", "en la playa":"on the beach", "en el mar":"at sea",
    "atardecer en":"sunset at", "al atardecer":"at sunset", "al amanecer":"at sunrise",
    "en una jaula":"in a cage", "en la jaula":"in a cage",
    "pantalla de juego":"video game screen", "telefono movil":"mobile phone",
    "mesa de escritorio":"desk", "equipo informatico":"computer equipment",
    "juegos de ordenador":"computer games", "juegos de consola":"console games",
    "equipos informaticos":"computer equipment", "informatica y setup":"computer equipment",
    "aparatos electronicos":"electronic devices", "dispositivos electronicos":"electronic devices",
    "aparato electronico":"electronic device", "dispositivo electronico":"electronic device",
    "movil con teclado":"mobile phone with a keypad", "telefonos moviles":"mobile phones",
    "pantalla de ordenador":"computer monitor", "monitor de ordenador":"computer monitor",
    "monitor del ordenador":"computer monitor", "monitores de ordenador":"computer monitors",
    "monitor del pc":"computer monitor", "pantalla del ordenador":"computer monitor",
    "monitor con teclado":"monitor with keyboard", "pantalla de movil":"phone screen",
    "pantalla del movil":"phone screen", "escritorio de windows":"windows desktop",
    "escritorio del ordenador":"computer desktop", "cable de red":"ethernet cable",
    "cables de red":"ethernet cables", "sala de servidores":"server room",
    "torre del ordenador":"computer case", "interior del ordenador":"inside a computer",
    "placas base":"motherboards", "tarjetas graficas":"graphics cards",
    "procesador del ordenador":"computer processor", "discos duros":"hard drives",
    "memoria ram":"RAM memory", "pendrive usb":"USB flash drive",
    "mando de consola":"game controller", "mandos de consola":"game controllers",
    "menu de juego":"video game menu", "recorte de pantalla":"cropped screenshot",
    "recortes de pantalla":"cropped screenshots", "conversacion de chat":"chat messages",
    "pagina web":"web page", "paginas web":"web pages", "fondo de pantalla":"wallpaper",
    "fondos de pantalla":"wallpapers", "tarjeta de credito":"credit card",
    "tarjeta de identidad":"identity card", "documento de identidad":"identity document",
    "apuntes a mano":"handwritten notes", "hoja de papel":"sheet of paper",
    "fiesta de cumpleanos":"birthday party", "tarta de cumpleanos":"birthday cake",
    "reunion familiar":"family gathering", "comida familiar":"family meal",
    "paisaje urbano":"cityscape", "paisajes urbanos":"cityscapes",
    "vista aerea":"aerial view",
    "montanas nevadas":"snowy mountains", "mar de fondo":"sea in the background",
    "cielo estrellado":"starry sky", "comida y bebida":"food and drinks",
    "comidas y bebidas":"food and drinks", "taza de cafe":"cup of coffee",
    "vaso de agua":"glass of water", "taza de te":"cup of tea",
    "al fondo":"in the background",
}
_FOTOS=frozenset("foto fotos fotografia fotografias imagen imagenes photo photos photograph photographs picture pictures image images".split())
_VIDEOS=frozenset("video videos grabacion grabaciones clip clips movie movies recording recordings footage".split())
_UNIONES=frozenset("de del la las los el mi mis nuestro nuestra nuestros nuestras al un una unos unas por a me muestra muestrame busca buscar quiero ver".split())
_VACIAS=_UNIONES|frozenset("an the my our of with in find me show and or on en con y e o".split())
_MAX=120

def terminos(texto):
    comprobar(type(texto) is str and 0<len(texto)<=_MAX and texto.isprintable(),"FRASE")
    limpio=unicodedata.normalize("NFC",texto.strip().casefold())
    comprobar(len(limpio)<=_MAX,"FRASE")
    palabras=re.findall(r"[^\W_]+",limpio)
    comprobar(0<len(palabras)<=32 and all(len(p)<=42 for p in palabras),"FRASE")
    return palabras,["".join(c for c in unicodedata.normalize("NFD",p)
                 if not unicodedata.combining(c)) for p in palabras]

def interpretar(texto):
    """Media words are filter hints. A phrase like 'video game' is visual."""
    originales,palabras=terminos(texto)
    rasgos=[]
    medios=set()
    i=0
    while i<len(palabras):
        w=palabras[i]
        if w in ("video","videos") and palabras[i+1:i+2] in (["game"],["games"],["juegos"],["juego"]):
            rasgos.append("video game")
            i+=2
            continue
        if w in _FOTOS or w in _VIDEOS:
            medios.add("foto" if w in _FOTOS else "video")
            i+=1
            continue
        for n in (3,2):
            frase=" ".join(palabras[i:i+n])
            if i+n<=len(palabras) and frase in _EQUIVALENCIAS:
                rasgos.append(_EQUIVALENCIAS[frase])
                i+=n
                break
        else:
            if w not in _UNIONES:
                rasgos.append(_PALABRAS.get(w,originales[i]))
            i+=1
    while rasgos and rasgos[0] in _VACIAS:
        rasgos.pop(0)
    while rasgos and rasgos[-1] in _VACIAS:
        rasgos.pop()
    concepto=" ".join(rasgos)
    comprobar(concepto and len(concepto)<=160,"FRASE")
    return concepto,next(iter(medios)) if len(medios)==1 else ""

# Con una idea suelta y conocida se buscan a la vez sus dos nombres. Así da igual
# el idioma y, medido con imágenes públicas, salen más aciertos y antes.
_TILDES=dict(p.split("=") for p in """arbol=árbol avion=avión bebe=bebé cafe=café cafeteria=cafetería
 camara=cámara camion=camión campina=campiña cesped=césped codigo=código comic=cómic conversacion=conversación
 cumpleanos=cumpleaños electronico=electrónico electronicos=electrónicos futbol=fútbol grafica=gráfica
 graficas=gráficas habitacion=habitación hamster=hámster ilustracion=ilustración identificacion=identificación
 informatico=informático informaticos=informáticos jardin=jardín matematicas=matemáticas montanas=montañas menu=menú
 movil=móvil moviles=móviles musica=música nino=niño ninos=niños otono=otoño oceano=océano pajaro=pájaro pajaros=pájaros
 pagina=página paginas=páginas periodico=periódico pinguino=pingüino portatil=portátil presentacion=presentación
 reunion=reunión rio=río sillon=sillón telefono=teléfono telefonos=teléfonos arcoiris=arcoíris aerea=aérea
 credito=crédito te=té cacatua=cacatúa""".split())
# Nombres con otro significado en uno de los dos idiomas, cualidades y palabras de enlace.
_AMBIGUAS=frozenset("""headphones fan mouse board notes card wallpaper rack slide field rose memory hardware software graphics
 electronic circuit server day light mountain cup glass dish orange speakers tower party match base stage
 red blue yellow green black white brown grey pink purple golden dark bright large small old new two three four many
 in with and or beside under above behind outside""".split())
_NOMBRES={}
for _linea in _GRUPOS.splitlines():
    if _linea:
        _termino,_forma=_linea.split()[:2]
        if _termino not in _AMBIGUAS:
            _NOMBRES.setdefault(_termino.replace("_"," "),_forma)
for _forma,_termino in _EQUIVALENCIAS.items():
    _NOMBRES.setdefault(_termino,_forma)

def pareja(texto):
    """Nombre español e inglés de lo que se pide, y si se ha dicho tal cual.

    Nothing for a phrase with details, such as a color or a place. Those are
    read exactly as written."""
    concepto=interpretar(texto)[0]
    es=_NOMBRES.get(concepto)
    if es is None:
        return None
    def util(palabras):
        return [p for p in palabras if p not in _VACIAS and p not in _FOTOS and p not in _VIDEOS]
    dicho=util(terminos(texto)[1])
    return (" ".join(_TILDES.get(p,p) for p in es.split()),concepto,
            dicho in (util(es.split()),util(concepto.split())))
