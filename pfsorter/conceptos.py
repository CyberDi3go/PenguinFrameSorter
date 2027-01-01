"""Perfiles de análisis, límites de procesos y versión de los resultados."""
def ramas_copias(en):
    return ("Private","Organized","Duplicates set aside") if en else ("Privadas","Organizadas","Repetidas apartadas")


def muestra_tema(momentos,tema,duracion):
    """First matching video sample in time order, including refined seeks.

    El refinamiento puede añadir un instante anterior al final de la lista.
    No se infieren instantes para categorías manuales o sin evidencia.
    """
    if not tema or not duracion:
        return None
    candidatos=((t,i) for i,(t,clases) in enumerate(momentos) if tema in clases and 0<=t<duracion)
    return min(candidatos,default=(None,None))[1]


# Redes de imagen. «mb» es lo que ocupan los pesos en memoria, que comparten
# todos los procesos. «largo» y «ancho» son de la red de texto de la búsqueda.
REDES={
 "rapido":dict(lado=224,dim=1024,mb=380,ancho=1024,largo=32),
 "preciso":dict(lado=384,dim=1152,mb=1800),
}
# La búsqueda por frase usa siempre la red rápida.
BUSQUEDA=("rapido.onnx","rapido-texto.onnx","rapido-fichas.f16","bpe.gz")
ARCHIVOS_MODELOS=(*(k+".onnx" for k in REDES),*BUSQUEDA[1:],"spa.traineddata","eng.traineddata","sface.onnx","yunet.onnx")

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

def tope_procesos(cpu,disponible,perfil,modelo="rapido"):
    """Procesos simultáneos según los hilos y la RAM libre. Reserva 3000 MiB
    para el catálogo, el índice visual, la interfaz y el escritorio, además
    de los pesos de la red, que son comunes."""
    p=PERFILES[perfil]
    ram=max(1,((disponible>>20)-3000-REDES[modelo]["mb"])//p["mb"])
    return max(1,min(cpu-1,p["procesos"],ram))

RAZONES = {1:"Coincidencia visual",2:"Detector de caras",3:"Indicios de texto o documento",
           5:"Ejemplos locales",6:"Corrección manual",
           7:"Protección preventiva",8:"Coincidencia probable con referencias"}
VERSION="pfsorter-r20-pe.b16-siglip2.so400m-temas.1-yunet.202303-sface.202112-ocr.spa.6f2e04d0.eng.7d4322bd"
