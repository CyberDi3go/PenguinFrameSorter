"""Presentación local. El idioma nunca viaja a la base, al OCR ni a la exportación.

UI only. Translate program strings before adding user input. Do not look up a
file name, a personal name or a search in the translation dictionary. Never
format a user-supplied template. No plugins, network, settings files or cache.
"""
import re
from datetime import datetime,timedelta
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

MESES=("ene feb mar abr may jun jul ago sep oct nov dic","Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec")

def fecha_legible(s):
    """«2024-08-09T10:11:12» como 9 ago 2024, 10:11. Lo que no encaje se deja igual."""
    d=re.match(r"(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d:\d\d))?",s)
    if not d or not 1<=int(d[2])<=12:
        return s
    mes=MESES[en_ingles()].split()[int(d[2])-1]
    dia=f"{mes} {int(d[3])}, {d[1]}" if en_ingles() else f"{int(d[3])} {mes} {d[1]}"
    return dia+(f", {d[4]}" if d[4] else "")

def mes_legible(s):
    """«2024-08» como agosto de 2024. Un año suelto se queda igual."""
    d=re.fullmatch(r"(\d{4})-(\d\d)",s)
    if not d or not 1<=int(d[2])<=12:
        return s
    mes=_LARGOS[en_ingles()].split()[int(d[2])-1]
    return mes+(" " if en_ingles() else " de ")+d[1]

_LARGOS=("Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre Octubre Noviembre Diciembre",
         "January February March April May June July August September October November December")

def instante_legible(ns):
    """Nanosegundos Unix como fecha y hora UTC, sin perder ninguna cifra. Un −1 es que no consta."""
    if ns==-1:
        return tr("No consta")
    s,resto=divmod(ns,10**9)
    try:
        d=(datetime(1970,1,1)+timedelta(seconds=s)).isoformat()
    except OverflowError:
        return str(ns)
    return fecha_legible(d)+d[16:19]+decimal(f".{resto:09d}")

def porcentaje(n):
    return f"{n}%" if en_ingles() else f"{n} %"

def decimal(s):
    return s if en_ingles() else s.replace(".",",")
