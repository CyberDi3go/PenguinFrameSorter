"""Presentación local. El idioma nunca viaja a la base, al OCR ni a la exportación.

UI only. Translate program strings before adding user input. Do not look up a
file name, a personal name or a search in the translation dictionary. Never
format a user-supplied template. No plugins, network, settings files or cache.
"""
from conceptos import CATEGORIAS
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
    if 1<=k<=len(CATEGORIAS) and nombre==CATEGORIAS[k-1]:
        return tr(CATEGORIAS[k-1])
    return nombre

def decimal(s):
    return s if en_ingles() else s.replace(".",",")
