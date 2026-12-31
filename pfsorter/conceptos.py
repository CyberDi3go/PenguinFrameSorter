"""Conceptos revisables de la interfaz y anclas de CLIP, nunca textos de la colección."""
CATEGORIAS = [
    "Personas y retratos", "Aves de referencia", "Perro de referencia", "Capturas y recortes",
    "Tecnología y equipos", "Ocio interactivo", "Documentos y apuntes", "Paisajes y viajes",
    "Memes e imágenes de Internet", "Comida y bebida", "Documentos sensibles y privados",
    "Perro", "Loro", "Otras aves",
]

# Stable disk components for NEW copies. These never come from the UI
# dictionary, user edits, OCR or the current desktop locale. A change to the
# layout must also change the plan fingerprint and its compatibility tests.
CATEGORIAS_EN=(
    "People and portraits", "Reference birds", "Reference dog", "Screenshots and clips",
    "Computers and devices", "Interactive entertainment", "Documents and notes", "Landscapes and travel",
    "Memes and web images", "Food and drink", "Sensitive and private documents",
    "Dog", "Parrot", "Other birds",
)


def ramas_copias(en):
    return ("Private","Organized","Duplicates") if en else ("Privadas","Organizadas","Repetidas")


def muestra_tema(momentos,tema,duracion):
    """First matching video sample in time order, including refined seeks.

    El refinamiento puede añadir un instante anterior al final de la lista.
    No se infieren instantes para categorías manuales o sin evidencia.
    """
    if not tema or not duracion:
        return None
    candidatos=((t,i) for i,(t,clases) in enumerate(momentos) if tema in clases and 0<=t<duracion)
    return min(candidatos,default=(None,None))[1]


# Conceptos en inglés para el codificador original. No se asigna parentesco ni identidad.
ANCLAS = {
 1: ["a photograph of a person", "a family photo of people together", "a portrait selfie of a human face", "a photo of a group of people", "a portrait of a man on a plain background", "a person smiling together with their pet"],
 13:["a photo of a parrot", "a small colorful pet parrot", "a parrot sitting on a perch"],
 14:["a photo of a wild bird outdoors", "a photo of a pigeon", "a photo of a songbird", "a photo of a sparrow"],
 12:["a photo of a pet dog", "a photo of a puppy", "a photograph of a dog with a person"],
 4: ["a screenshot of a computer desktop", "a cropped mobile phone app screenshot", "a screenshot of a web page", "a screenshot of a chat app", "a screenshot of code in a terminal", "a smartphone screen shot of the user interface of an application", "a screenshot of a desktop app showing a graph and menu"],
 5: ["a photograph of a physical computer desk with a monitor and keyboard", "a photograph of electronic devices", "a photograph of computer cables and a router", "a photo of computer hardware and peripherals", "a real photo of a gaming setup with computer screens", "a picture of a desktop computer with a keyboard and a display", "a physical monitor with a video game on the screen, on a desk", "a photo of a desktop PC tower with RGB fans"],
 6: ["a screenshot of a video game", "video game gameplay with a heads up display", "a photo of a monitor showing a video game", "a video game menu", "a screenshot of video game gameplay"],
 7: ["a photograph of a printed document on paper", "a handwritten notebook page", "a receipt with text", "a whiteboard full of notes", "a photo of the handwritten notes of a student"],
 8: ["a landscape photo of mountains", "a photograph of the beach and the sea", "a travel photo of a city street", "a landscape photo of trees and nature", "a photo of a landscape at sunset"],
 9: ["an internet meme with big captions", "a cartoon illustration", "a funny meme with text", "a meme of an animal with a joke in bold white letters"],
 10:["a photo of food on a plate", "a photograph of a meal", "a photograph of a drink"],
 11:["a photo of an identity card with a portrait", "a photo of a passport", "a photo of a credit card", "a screenshot of online banking", "a screenshot of a private text message conversation", "a medical prescription on paper", "a photo of a signed contract", "a screenshot of a password manager"],
 0: ["a photo of an object", "a photograph of a room", "a solid background color", "a photo of a cat", "a blurry dark picture", "a photograph of a car", "an abstract pattern", "a photograph of a flower"],
}

# Contraste por fotograma. Las frases auxiliares quedan fuera del cálculo
# de fondo de los demás temas y de la protección de documentos y pantallas.
FAUNA = (
 (13, ("a parrot", "a small parrot", "a colorful pet parrot", "a long tailed parrot")),
 (13, ("a green and yellow parrot", "a yellow parrot", "a small green parrot")),
 (13, ("a small white parrot", "a blue and white parrot", "a small blue parrot")),
 (13, ("a pet parrot at home", "a parrot in a cage", "two pet parrots")),
 (13, ("a cockatiel", "a cockatiel parrot")),
 (13, ("a lovebird", "a peach-faced lovebird")),
 (13, ("a rosella parrot", "a crimson rosella")),
 (13, ("a rose-ringed parrot", "an Indian ringneck parrot")),
 (13, ("a large parrot", "a colorful macaw", "a cockatoo")),
 (13, ("a lorikeet", "a rainbow lorikeet")),
 (14, ("a pigeon", "a dove")),
 (14, ("a blackbird", "a crow", "a magpie")),
 (14, ("a house sparrow", "a songbird", "a finch")),
 (14, ("a seagull", "a duck", "a goose", "a swan")),
 (14, ("a hawk", "an eagle", "an owl")),
 (14, ("a chicken", "a rooster")),
 (14, ("a hummingbird", "a woodpecker")),
 (14, ("a canary", "a zebra finch")),
 (14, ("a wild bird in a tree", "a small wild bird", "a bird in the sky")),
 (12, ("a dog", "a pet dog", "a domestic dog")),
 (12, ("a pet puppy", "a puppy", "a small dog at home")),
 (12, ("a little dog", "a dog in a garden", "a dog sitting down")),
 (12, ("a dog on a leash", "a dog playing outside", "a dog running")),
 (12, ("a black dog", "a brown dog", "a white dog")),
 (0, ("a cat", "a pet cat", "a kitten")),
 (0, ("a squirrel", "a rodent", "a rabbit")),
 (0, ("a butterfly", "an insect", "a bee")),
 (0, ("a tree", "a flowering plant", "a flower")),
 (0, ("a mammal", "a wild animal")),
 (0, ("a painting", "a cartoon", "a toy")),
 (0, ("an electronic device", "a computer display")),
 (0, ("a blue sky", "a picture of tree branches")),
)

# A second, independent comparison of digital interfaces, physical hardware
# and game imagery. No filenames or text recovered from the collection.
INTERFACES = (
 (4, ("a computer screenshot", "a desktop screenshot", "a screenshot of a computer program", "a screen grab of a software application")),
 (4, ("a screenshot of a graphical user interface", "a software dialog window with tabs and buttons", "a screenshot of settings and options", "the user interface of a desktop application")),
 (4, ("a screenshot of a software menu", "a screenshot of a file manager", "a screenshot of the settings panel with sliders", "a screenshot of a text editor with a toolbar")),
 (4, ("a cropped screenshot of a mobile phone app", "an Android screenshot", "a screenshot of a mobile app", "a smartphone app user interface")),
 (4, ("a software screenshot of an engineering program", "a screenshot of a software window with a chart", "a screenshot of scientific software")),
 (4, ("a screenshot of a spreadsheet", "a screenshot of an email inbox", "a screenshot of a website in a browser")),
 (5, ("a photograph of a desk with computer equipment", "a photo of a monitor and a keyboard", "a photo of computer screens on a desk")),
 (5, ("a photo of a desktop PC tower", "a photo of the inside of a computer", "a photograph of computer parts and components", "a photo of a graphics card")),
 (5, ("a photo of a printed circuit board", "a photo of a motherboard", "a photograph of an electronic circuit board", "a close-up of a computer motherboard")),
 (5, ("a photo of a single board computer", "a photo of a computer board with USB and ethernet ports", "a photo of a small development board with connectors")),
 (5, ("a photo of a laptop computer", "a photograph of a notebook computer with its screen and keyboard", "a photograph of a computer monitor")),
 (5, ("a photo of a network router", "a photo of a network switch with cables", "a photograph of an internet modem", "a photo of a mini PC with ethernet ports")),
 (5, ("a photo of a computer mouse and keyboard", "a photo of a computer keyboard", "a photo of a computer mouse", "a photo of computer accessories")),
 (5, ("a photograph of a USB cable", "a photo of an ethernet cable", "a photo of a power cable", "a photo of wires and plugs")),
 (5, ("a photo of a video game console and a controller", "a photograph of a gamepad", "a close-up photo of a game controller")),
 (6, ("an in-game screenshot", "a screenshot from a video game", "a screenshot of a computer game", "a still frame from a video game")),
 (6, ("a screenshot of a 3D game", "gameplay footage from a first person video game", "a screenshot of an open world video game", "a screenshot of a 3D game with a HUD")),
 (6, ("a screenshot of a strategy game", "a screenshot of a puzzle game", "a screenshot of a computer board game", "a screenshot of a 2D game")),
 (6, ("a game screenshot with inventory slots", "a screenshot of a game with a health bar", "a video game screenshot with a minimap", "a video game level screenshot")),
 (0, ("a photograph of a sheet of paper with writing on it", "a photo of a book", "a photograph of a printed page", "a picture of a piece of paper")),
 (0, ("a photo of a person", "a photo of an animal", "a photograph of a landscape", "a photograph of a house")),
 (0, ("a cartoon", "a vector illustration", "a drawing", "a piece of digital art")),
 (0, ("a technical diagram", "a wiring schematic", "a line drawing of an electronic circuit", "a diagram of a computer network")),
 (0, ("a photograph of a television", "a photo of a television in a living room", "a TV set seen from a couch")),
)

# Hardware-specific prompts come last. They must not compete with screen
# evidence used by the privacy guard. Keep the two blocks distinct.
DISPOSITIVOS = (
 (5, ("a physical mobile phone with buttons", "a cell phone with a numeric keypad", "a close-up of a mobile telephone on a table", "a photo of an old mobile phone")),
 (5, ("a photograph of a computer screen in a room", "a desktop monitor on a table", "a computer display with the edges of the monitor visible", "a physical computer monitor with a stand")),
 (5, ("a photograph of electronic equipment in a lab", "a workbench with electronics and cables", "a desktop computer connected to other equipment", "a photograph of a computer and a 3D printer")),
)
PANTALLAS = INTERFACES + DISPOSITIVOS

def indice_mb(disponible,perfil):
    """Cap a growing, in-memory index. Never preallocate or spill to a file."""
    if type(disponible) is int:
        if perfil=="Máxima precisión" and disponible>=12<<30:
            return 768
        if perfil in ("Equilibrado","Máxima precisión") and disponible>=8<<30:
            return 512
    return 256

# Cada medio usa procesos propios, aislados y con límites de tiempo y memoria.
# El supervisor deja libre un hilo y ajusta la cifra a la RAM disponible.
MAX_PROCESOS=16
# Errores de lectura seguidos que ya no se atribuyen a archivos sueltos.
ERRORES_SEGUIDOS=8
PERFILES = {
 "Ahorro":dict(lado=672,muestras=3,refinar=1,mb=1152,procesos=1,pausa=.055),
 "Equilibrado":dict(lado=1024,muestras=5,refinar=2,mb=1664,procesos=MAX_PROCESOS,pausa=0),
 "Máxima precisión":dict(lado=1536,muestras=9,refinar=5,mb=2304,procesos=MAX_PROCESOS,pausa=0),
}

def tope_procesos(cpu,disponible,perfil):
    """Procesos simultáneos según los hilos y la RAM libre. Reserva 3000 MiB
    para el catálogo, el índice visual, la interfaz y el escritorio."""
    p=PERFILES[perfil]
    ram=max(1,((disponible>>20)-3000)//p["mb"])
    return max(1,min(cpu-1,p["procesos"],ram))

RAZONES = {1:"Coincidencia visual",2:"Detector de caras",3:"Indicios de texto o documento",
           4:"Imagen de pantalla",5:"Ejemplos locales",6:"Corrección manual",
           7:"Protección preventiva",8:"Coincidencia probable con referencias",
           9:"Controles de interfaz alineados",10:"Comparación visual entre animales",
           11:"Comparación de interfaces y dispositivos"}
VERSION="pfsorter-r14-clip.b32.0615a2ec-yunet.202303-sface.202112-ocr.spa.6f2e04d0.eng.7d4322bd"
