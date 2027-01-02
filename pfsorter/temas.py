"""Temas de fábrica, sus carpetas y las frases que los describen.

Fixed table. Nothing here comes from the collection, from OCR or from what a
person types. Numbers never change meaning: 1-14 existed before 2.0, 15-128
belong to the topics a person creates and new built-in ones start at 201.
"""
import re

VERSION_TEMAS=4

# (clave, nombre ES, nombre EN). El orden es el de la pantalla a igualdad de fotos.
CARPETAS=(
 ("animales","Animales","Animals"),
 ("personas","Personas","People"),
 ("paisajes","Paisajes","Landscapes"),
 ("espacio","Espacio","Space"),
 ("ciudad","Ciudad e interiores","City and indoors"),
 ("vehiculos","Vehículos","Vehicles"),
 ("tecnologia","Tecnología","Technology"),
 ("videojuegos","Videojuegos","Video games"),
 ("pantalla","Pantalla","Screen"),
 ("documentos","Documentos","Documents"),
 ("comida","Comida y bebida","Food and drink"),
 ("objetos","Objetos","Objects"),
 ("sinquerer","Hechas sin querer","Accidental photos"),
)

# número: (carpeta, nombre ES, nombre EN, papel)
# papel: "" normal | "resto" el amplio de su carpeta | "ref" solo a mano | "priv" solo protegido
#        "nada" donde no se distingue nada. La primera IA no lo propone, lo decide la segunda
TEMAS={
 12:("animales","Perros","Dogs",""),
 221:("animales","Gatos","Cats",""),
 13:("animales","Loros","Parrots",""),
 14:("animales","Otras aves","Other birds",""),
 229:("animales","Otros animales","Other animals","resto"),
 2:("animales","Aves de referencia","Reference birds","ref"),
 3:("animales","Perro de referencia","Reference dog","ref"),
 1:("personas","Caras y retratos","Faces and portraits","resto"),
 211:("personas","Grupos y fiestas","Groups and parties",""),
 232:("paisajes","Montaña","Mountains",""),
 231:("paisajes","Playa y mar","Beach and sea",""),
 234:("paisajes","Nubes y cielo","Clouds and sky",""),
 233:("paisajes","Flores y plantas","Flowers and plants",""),
 8:("paisajes","Naturaleza y viajes","Nature and travel","resto"),
 235:("espacio","Astrofotografía","Astrophotography","resto"),
 236:("espacio","Cohetes","Rockets",""),
 237:("espacio","Telescopios","Telescopes",""),
 241:("ciudad","Calles y edificios","Streets and buildings","resto"),
 243:("ciudad","Interiores","Indoors",""),
 261:("vehiculos","Coches","Cars","resto"),
 262:("vehiculos","Motos y bicis","Motorbikes and bikes",""),
 263:("vehiculos","Aviones","Planes",""),
 264:("vehiculos","Barcos y trenes","Boats and trains",""),
 5:("tecnologia","Ordenadores y servidores","Computers and servers",""),
 251:("tecnologia","Periféricos y audio","Peripherals and audio",""),
 255:("tecnologia","Componentes","Components",""),
 254:("tecnologia","Cables y conectores","Cables and connectors",""),
 256:("tecnologia","Impresión y diseño 3D","3D printing and design",""),
 253:("tecnologia","Aparatos","Devices","resto"),
 6:("videojuegos","Juegos","Games","resto"),
 252:("videojuegos","Consolas y mandos","Consoles and controllers",""),
 4:("pantalla","Capturas","Screenshots","resto"),
 9:("pantalla","Memes","Memes",""),
 271:("pantalla","Dibujos","Drawings",""),
 7:("documentos","Papeles","Papers","resto"),
 273:("documentos","Apuntes","Notes",""),
 272:("documentos","Recibos","Receipts",""),
 10:("comida","Comida y bebida","Food and drink",""),
 282:("objetos","Herramientas","Tools",""),
 283:("objetos","Cajas y paquetes","Boxes and parcels",""),
 284:("objetos","Minerales y fósiles","Minerals and fossils",""),
 281:("objetos","Otros objetos","Other objects","resto"),
 291:("sinquerer","Hechas sin querer","Accidental photos","nada"),
 11:("documentos","Documentos sensibles","Sensitive documents","priv"),
}

# Marcar a mano uno de estos temas protege el contenido y todo lo relacionado.
DOCUMENTOS=(7,272,273)
PROTEGEN=(*DOCUMENTOS,11)

# Seguridad de la primera IA. Desde ACEPTA acierta casi siempre y por debajo de DUDA no reconoce nada.
ACEPTA,DUDA=.68,.35

# Nombres de fábrica de la 1.0. Solo se renombran si nadie los cambió.
ANTERIORES={1:"Personas y retratos",2:"Aves de referencia",3:"Perro de referencia",4:"Capturas y recortes",
 5:"Tecnología y equipos",6:"Ocio interactivo",7:"Documentos y apuntes",8:"Paisajes y viajes",
 9:"Memes e imágenes de Internet",10:"Comida y bebida",11:"Documentos sensibles y privados",
 12:"Perro",13:"Loro",14:"Otras aves"}

HOJAS={c:tuple(k for k,t in TEMAS.items() if t[0]==c and t[3] not in ("ref","priv")) for c,_,_ in CARPETAS}

def carpeta_de(k):
    """Folder key of a built-in topic. Empty for one created by a person."""
    return TEMAS[k][0] if k in TEMAS else ""

def propia(nombre,k,en=False):
    """Nombre de carpeta que ha escrito la persona, válido en cualquier disco."""
    n=re.sub(r'[\x00-\x1f\x7f/\\:*?"<>|]+'," ",nombre or "")
    n=" ".join(n.split()).strip(". ")
    while len(n.encode("utf-8","ignore"))>120:
        n=n[:-1].rstrip(". ")
    return n.encode("utf-8","ignore").decode() or (f"Category {k}" if en else f"Categoría {k}")

def ruta_copia(k,en=False,juntas=False,nombre=""):
    """Stable disk components. Built-in topics never use an edited name, OCR or
    the desktop locale. A folder the person created keeps the name they wrote. A change here must also change
    the plan fingerprint in planes.py."""
    if k not in TEMAS:
        return propia(nombre,k,en)
    clave,es,ingles,papel=TEMAS[k]
    nombre=ingles if en else es
    if papel=="priv":
        # Lo sensible no se separa. Son papeles y van con los papeles.
        return ruta_copia(7,en,juntas)
    carpeta=next(c[2 if en else 1] for c in CARPETAS if c[0]==clave)
    return carpeta if juntas or len(HOJAS[clave])==1 else carpeta+"/"+nombre

# Palabras de búsqueda en los dos idiomas. «animales» abre la carpeta entera.
PALABRAS={
 12:"perro perros perra perras perrito perritos can cachorro dog dogs puppy puppies",
 221:"gato gatos gata gatas gatito gatitos cat cats kitten kittens",
 13:"loro loros cotorra cotorras periquito periquitos cacatua cacatuas agapornis ninfa parrot parrots macaw macaws budgie cockatiel",
 14:"ave aves pajaro pajaros pajarito pajaritos bird birds",
 229:"caballo caballos vaca vacas oveja ovejas conejo conejos insecto insectos pez peces fish horse horses cow cows sheep rabbit rabbits insect insects",
 1:"cara caras retrato retratos selfie selfies face faces portrait portraits",
 211:"grupo grupos fiesta fiestas cumpleanos boda concierto deporte group groups party parties birthday wedding concert sport sports",
 232:"montana montanas monte montes mountain mountains",
 231:"playa playas mar oceano costa beach beaches sea ocean coast",
 234:"nube nubes cielo atardecer atardeceres amanecer cloud clouds sky sunset sunsets sunrise",
 233:"flor flores planta plantas jardin flower flowers plant plants garden",
 8:"naturaleza bosque bosques viaje viajes campo nieve nature forest forests travel trip trips snow countryside",
 235:"astrofotografia astronomia luna estrella estrellas galaxia nebulosa planeta astrophotography astronomy moon star stars galaxy nebula planet",
 236:"cohete cohetes lanzamiento nave rocket rockets launch spacecraft",
 237:"telescopio telescopios montura ocular telescope telescopes eyepiece observatory",
 241:"calle calles edificio edificios monumento monumentos castillo iglesia street streets building buildings monument monuments castle church town",
 243:"interior interiores habitacion salon cocina dormitorio indoor indoors room rooms kitchen bedroom",
 261:"coche coches carro carros camion camiones furgoneta car cars truck trucks van",
 262:"moto motos motocicleta bici bicis bicicleta bicicletas motorbike motorbikes motorcycle bike bikes bicycle bicycles",
 263:"avion aviones helicoptero plane planes airplane airplanes aircraft helicopter",
 264:"barco barcos tren trenes boat boats ship ships train trains",
 5:"ordenador ordenadores computadora pc portatil portatiles monitor monitores servidor servidores rack setup computer computers laptop laptops monitors desktop server servers",
 251:"periferico perifericos teclado teclados raton ratones microfono microfonos auricular auriculares cascos altavoz altavoces webcam keyboard keyboards mouse microphone microphones headphones headset speaker speakers",
 255:"componente componentes grafica graficas disco discos ssd placa procesador ventilador component components gpu motherboard processor",
 256:"impresion3d 3d filamento pieza piezas modelado printing filament render cad",
 253:"aparato aparatos dispositivo dispositivos electronica movil telefono camara impresora television aire acondicionado electrodomestico device devices electronics phone camera printer appliance",
 254:"cable cables conector conectores enchufe cargador router wire wires connector connectors plug charger",
 6:"juego juegos videojuego videojuegos partida partidas ocio game games gaming gameplay videogame videogames",
 252:"consola consolas mando mandos console consoles controller controllers gamepad joystick",
 4:"captura capturas recorte recortes pantallazo screenshot screenshots screengrab snip snips",
 9:"meme memes",
 271:"dibujo dibujos ilustracion ilustraciones pintura drawing drawings illustration illustrations painting cartoon",
 7:"papel papeles impreso formulario paper papers printed form",
 273:"apunte apuntes nota notas manuscrito pizarra note notes handwriting handwritten whiteboard",
 272:"recibo recibos ticket tickets factura facturas receipt receipts invoice invoices",
 10:"comida comidas bebida bebidas plato platos postre cafe food meal meals drink drinks dish dishes coffee",
 281:"objeto objetos ropa zapatos juguete juguetes object objects clothes shoes toy toys",
 284:"mineral minerales fosil fosiles roca rocas piedra piedras meteorito meteoritos cristal cristales cuarzo geoda minerals fossil fossils rock rocks stone stones meteorite meteorites crystal crystals quartz geode",
 282:"herramienta herramientas tornillo tornillos destornillador taladro martillo tool tools screw screws screwdriver drill hammer",
 291:"accidental accidentales accidentally",
 283:"caja cajas paquete paquetes embalaje box boxes parcel parcels package packages",
 11:"privado privados sensible sensibles dni pasaporte private sensitive passport confidential",
}
PALABRAS_CARPETA={
 "animales":"animal animales mascota mascotas fauna animals pet pets wildlife",
 "personas":"persona personas gente familia people person family",
 "paisajes":"paisaje paisajes landscape landscapes scenery",
 "espacio":"espacio space",
 "ciudad":"ciudad ciudades city cities",
 "vehiculos":"vehiculo vehiculos transporte vehicle vehicles",
 "tecnologia":"tecnologia informatica technology hardware",
 "pantalla":"pantalla screen",
 "documentos":"documento documentos document documents",
}
