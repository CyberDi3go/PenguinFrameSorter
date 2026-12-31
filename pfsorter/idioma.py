"""Presentación local. El idioma nunca viaja a la base, al OCR ni a la exportación.

UI only. Translate program strings before adding user input. Do not look up a
file name, a personal name or a search in the translation dictionary. Never
format a user-supplied template. No plugins, network, settings files or cache.
"""
from temas import TEMAS,CARPETAS
from ingles import INGLES

_idioma="es"

def elegir_idioma(codigo):
    global _idioma
    if codigo not in ("es","en"):
        raise ValueError()
    _idioma=codigo

def en_ingles():
    return _idioma=="en"

def tr(mensaje,*datos):
    version=INGLES.get(mensaje,mensaje) if en_ingles() else mensaje
    # Los únicos parámetros son posiciones literales de una plantilla interna.
    return version.format(*datos) if datos else version

def nombre_categoria(k,nombre):
    if k in TEMAS and nombre==TEMAS[k][1]:
        return TEMAS[k][2 if en_ingles() else 1]
    return nombre

def nombre_carpeta(clave):
    return next(c[2 if en_ingles() else 1] for c in CARPETAS if c[0]==clave)

def decimal(s):
    return s if en_ingles() else s.replace(".",",")
