"""Tema claro y oscuro en memoria. Session-only color mapping for Qt and delegates."""
import re

_claro=False

# Each source color has a fixed role in the dark stylesheet. Translate each
# token once, never cascading a replacement into a second color substitution.
_CLAROS={
    "#11171c":"#f2f6f7", "#101519":"#f2f6f7", "#ebf1f3":"#18363a",
    "#e6edee":"#1c3238", "#f1f6f7":"#0b2a2e", "#a7b5be":"#415b64",
    "#99aab5":"#4e646e", "#7ce3c2":"#096853", "#f4bf83":"#874503",
    "#879ca9":"#49616b", "#ecf7f6":"#162d32", "#19372f":"#dcf7ed",
    "#285046":"#a8d7c6", "#8ee8cd":"#075c49", "#30291f":"#fff3df",
    "#554531":"#e7cda2", "#f4cb97":"#774109", "#0d1216":"#edf3f2",
    "#263038":"#cfdfdf", "#151d23":"#ffffff", "#29343b":"#d4e0e3",
    "#192229":"#ffffff", "#2b3842":"#d3dfe2", "#141d23":"#f8fbfb",
    "#2c3941":"#d7e3e3", "#29353d":"#d3e0e0", "#25313a":"#f4f8f8",
    "#354550":"#bbcccf", "#e7f0f3":"#19353c", "#30404a":"#e2f1ed",
    "#52706f":"#7aa69e", "#182528":"#c2e8de", "#1b2228":"#eff3f3",
    "#252e34":"#dbe4e6", "#657781":"#70818a", "#79dfbd":"#08674f",
    "#082b23":"#ffffff", "#83e2c6":"#095e4b", "#9defd2":"#07513e",
    "#283d3a":"#d6e8e3", "#73948b":"#506f66", "#324841":"#c4ddd6",
    "#80dabe":"#076451", "#bdffe9":"#014e3e", "#aab8c0":"#39525c",
    "#657582":"#647983", "#19242c":"#dfebe8", "#ebf6f5":"#16353a",
    "#16362f":"#cbebdf", "#8eeace":"#055543", "#ffc892":"#884205",
    "#392e22":"#fff5e5", "#615038":"#ddb97f", "#71c5af":"#0a8269",
    "#0f171c":"#ffffff", "#34444f":"#aebfc2", "#336858":"#166a57",
    "#73848e":"#5f757e", "#29373f":"#cbdadd", "#11191e":"#ffffff",
    "#172128":"#f4f8f8", "#235046":"#1a6758", "#effffb":"#ffffff",
    "#283640":"#d6e2e2", "#222d35":"#e7f0f0", "#b9c9d1":"#2e5056",
    "#5a727f":"#7c9499", "#76dfbc":"#08775b", "#7ddfca":"#06674f",
    "#7decc7":"#168270", "#33434d":"#c4d2d3", "#1b272d":"#e9efef",
    "#0b141a":"#d6e3e5", "#78daba":"#167a63", "#394e57":"#c9dada",
    "#75d8bb":"#0b8064", "#a1f2d5":"#096f57", "#1b292e":"#244449",
    "#37504f":"#46615c", "#aec5ce":"#425f68", "#123c30":"#ffffff",
    "#7d919e":"#6d8287", "#1a3b33":"#d9f5eb", "#19232a":"#ffffff",
    "#2b3841":"#d2dee1", "#222e36":"#e7eef0", "#1c2a31":"#e6f1ef",
    "#90a9ac":"#426567", "#81939b":"#607780", "#deebef":"#183739",
    "#97b2bc":"#476268", "#ecc08b":"#834405", "#9aadb8":"#4d6770",
}

def tema_claro():
    return _claro

def color(c):
    return _CLAROS.get(c,c) if _claro else c

def hoja(oscura,claro):
    global _claro
    _claro=bool(claro)
    if not _claro:
        return oscura
    return re.sub(r"#[a-fA-F0-9]{6}\b",lambda x:color(x[0]),oscura)
