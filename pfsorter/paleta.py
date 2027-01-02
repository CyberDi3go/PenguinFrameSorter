"""Colores de la interfaz por función, en oscuro, claro y negro puro.

Opaque values follow the public GNOME palette. A few were moved to keep a text
contrast of at least 4.5:1 on every surface, which pruebas/contraste.py checks.
Overlays are painted over any surface.
"""
import re

OSCURO,CLARO,NEGRO=TEMAS=("oscuro","claro","negro")
_tema=OSCURO

TONOS={
    # Superficies
    "ventana":("#222226","#fafafb"), "vista":("#1d1d20","#ffffff"),
    "lateral":("#2e2e32","#ebebed"), "dialogo":("#36363a","#fafafb"),
    "emergente":("#36363a","#ffffff"), "tarjeta":("#343437","#ffffff"),
    "tarjeta_dialogo":("#46464a","#ffffff"), "miniatura":("#39393d","#e4e4e7"),
    "tramo":("#6a6a6e","#ffffff"), "burbuja":("#505053","#3d3d42"), "visor":("#101012","#1d1d20"),
    # Texto
    "texto":("#ffffff","#2f2f34"), "tenue":("#c8c8ca","#56565a"), "inactivo":("#919193","#8a8a8e"),
    "sobre_color":("#ffffff","#ffffff"),
    # Color con significado
    "acento":("#81d0ff","#0458ac"), "peligro":("#ffa59f","#b91022"),
    "exito":("#78e9ab","#006637"), "aviso":("#ffc252","#7c4b00"),
    # Fondos con texto blanco
    "acento_fondo":("#1c71d8","#1c71d8"), "acento_encima":("#1a68c6","#1a68c6"), "acento_pulsado":("#1a5fb4","#1a5fb4"),
    "peligro_fondo":("#c01c28","#c01c28"), "peligro_encima":("#b01c2a","#b01c2a"),
    # Líneas y foco
    "borde":("#434346","#dadadc"), "borde_control":("#9a9a9c","#7a7a7e"), "foco":("#62a0ea","#1c71d8"),
    # Bandas
    "banda_info":("#20385a","#d9e6f8"), "banda_aviso":("#4a3a1d","#fbeccb"),
    # Dibujo de carpeta
    }

# Rojo, verde, azul y opacidad de cada capa.
CAPAS={
    "encima":((255,255,255,.07),(0,0,6,.056)), "elegido":((255,255,255,.10),(0,0,6,.08)),
    "elegido_encima":((255,255,255,.13),(0,0,6,.104)), "pulsado":((255,255,255,.16),(0,0,6,.128)),
    "control":((255,255,255,.10),(0,0,6,.08)), "control_encima":((255,255,255,.15),(0,0,6,.12)),
    "control_pulsado":((255,255,255,.25),(0,0,6,.20)), "carril":((255,255,255,.15),(0,0,6,.12)),
    "marcado":((53,132,228,.30),(53,132,228,.22)),
    "asa":((255,255,255,.34),(0,0,6,.30)), "asa_encima":((255,255,255,.58),(0,0,6,.52)),
    "sobre_burbuja":((255,255,255,.16),(255,255,255,.18)), "sobre_burbuja_encima":((255,255,255,.26),(255,255,255,.28)),
}

# El tema negro apaga los píxeles del fondo. Lo demás es igual que el oscuro.
SOLO_NEGRO={"ventana":"#000000","vista":"#000000","lateral":"#0a0a0b","dialogo":"#121214","emergente":"#19191c",
            "tarjeta":"#141416","tarjeta_dialogo":"#202024","miniatura":"#1c1c1f","visor":"#000000","borde":"#2c2c30"}

def tema():
    return _tema

def tema_claro():
    return _tema==CLARO

def color(nombre):
    """Argumentos para QColor. An unknown name is a programming error."""
    if _tema==NEGRO and nombre in SOLO_NEGRO:
        return (SOLO_NEGRO[nombre],)
    if nombre in TONOS:
        return (TONOS[nombre][tema_claro()],)
    r,g,b,a=CAPAS[nombre][tema_claro()]
    return r,g,b,round(a*255)

def hoja(estilo,nuevo):
    """Replace every @token once, for the chosen theme."""
    global _tema
    if nuevo not in TEMAS:
        raise ValueError(nuevo)
    _tema=nuevo
    def valor(m):
        c=color(m[1])
        return c[0] if len(c)==1 else "rgba(%d,%d,%d,%d)"%c
    return re.sub(r"@([a-z_]+)",valor,estilo)
