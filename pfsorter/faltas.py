"""Corrige las faltas de una petición antes de buscar nada.

ES · Solo cambia una palabra que el programa no conoce por otra que sí, cuando la
diferencia es un resbalón corriente: una letra de más, de menos, cruzada, vecina en
el teclado o que suena igual. Lo escrito entre comillas, los nombres y las palabras
de verdad que se parecen a otra, como «plata» y «planta», no se tocan.
EN · Changes an unknown word to a known one only for an ordinary slip: an extra,
missing, swapped, neighbouring or same-sounding letter. Quoted text, names and real
words that resemble another one are left alone.
"""
import re
import unicodedata
from functools import lru_cache
from nombres import arreglar
from reales import REALES

_TECLAS={c:frozenset(v) for c,v in (x.split("=") for x in """q=wa w=qeas e=wrsd r=etdf t=ryfg y=tugh u=yihj i=uojk o=ipkl p=ol
    a=qwsz s=awedzx d=serfxc f=drtgcv g=ftyhvb h=gyujbn j=huiknm k=jiolm l=kop z=asx x=zsdc c=xdfv v=cfgb b=vghn n=bhjm m=njk""".split())}
_SUENAN=tuple((re.compile(a),b) for a,b in (("h(?!o?t)",""),("qu(?=[ei])|c(?![eih])|q","k"),("c(?=[ei])|z|x","s"),("v","b"),("g(?=[ei])","j"),
                                            ("ll","y"),(r"(.)\1",r"\1"),("w","u")))
# Lo que va detrás de estas palabras se busca tal cual.
_LITERAL=re.compile(r"""[«"“'‘][^«»"“”'‘’]*[»"”'’]|\b(?:ponga|pone|pongan|ponen|diga|dice|digan|dicen|lea|escrit[oa]s?|llamad[oa]s?|se\s+llamen?|
    l[aeo]\s+llam\w+|con\s+(?:el\s+)?(?:nombre|texto|palabra)|says?|saying|called|named|written|the\s+word)\b.*""",re.I|re.X)
_PALABRA=re.compile(r"[^\W\d_]+")

def plana(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.casefold()) if not unicodedata.combining(c))

@lru_cache(20000)
def suena(p):
    for a,b in _SUENAN:
        p=a.sub(b,p)
    return p

def resbalon(mal,bien):
    """Cuánto se aleja una errata de la palabra buena. 0 si no lo parece."""
    a,b=len(mal),len(bien)
    if mal==bien or abs(a-b)>1 or min(a,b)<4:
        return 0
    i=0
    while i<min(a,b) and mal[i]==bien[i]:
        i+=1
    if a==b:
        if mal[i:i+2]==bien[i:i+2][::-1] and mal[i+2:]==bien[i+2:]:
            return 1
        if mal[i+1:]==bien[i+1:] and i and bien[i] in _TECLAS.get(mal[i],""):
            return 3
    elif a>b and mal[i+1:]==bien[i:]:
        return 1 if i and mal[i]==mal[i-1] else 2
    elif b>a and bien[i+1:]==mal[i:]:
        return 1 if i and bien[i]==bien[i-1] else 2
    return 2 if suena(mal)==suena(bien) else 0

def parecidas(mal,conocidas):
    """La única palabra conocida que puede ser esa, o nada si hay dos igual de cerca."""
    r=sorted((d,b) for b in conocidas if (d:=resbalon(mal,b)))
    # «Coches» y «coche» son la misma: gana la que acaba igual.
    if not r or len(r)>1 and r[0][0]==r[1][0] and r[0][1].rstrip("s")!=r[1][1].rstrip("s"):
        return ""
    return next((b for d,b in r if d==r[0][0] and b[-1]==mal[-1]),r[0][1])

def sin_faltas(frase,conocidas,nombres=(),gente=()):
    """La misma frase con las palabras conocidas y los nombres de la gente bien escritos."""
    sueltos=[p for n in gente for p in _PALABRA.findall(n)]
    guardadas={p for n in (*nombres,*gente) for p in _PALABRA.findall(plana(n))}
    fuera=[m.span() for m in _LITERAL.finditer(frase)]
    def una(m):
        p=plana(m[0])
        if not m[0].isupper() and any(c.isupper() for c in m[0][1:]):
            # Las marcas se escriben así: iPhone, GoPro, YouTube.
            return m[0]
        # Una mayúscula en medio de la frase suele ser un nombre.
        if len(p)<4 or p in conocidas or p.rstrip("s") in conocidas or p in guardadas or p in REALES or any(a<=m.start()<b for a,b in fuera):
            return m[0]
        if m.start() and m[0][0].isupper() and not frase.isupper():
            bueno,seguro=arreglar(m[0],sueltos)
            return bueno if bueno and seguro else m[0]
        return parecidas(p,conocidas) or m[0]
    return _PALABRA.sub(una,frase)
