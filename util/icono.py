"""Static, offline desktop artwork. Read constant geometry without importing application code."""
from pathlib import Path
import ast
import re


COLOR=re.compile(r"#[0-9A-F]{6}(?:[0-9A-F]{2})?")


def trazos():
    texto=(Path(__file__).resolve().parents[1]/"pfsorter/emblema.py").read_text(encoding="utf-8")
    a=ast.parse(texto).body
    if (len(a)!=2 or not isinstance(a[1],ast.Assign) or len(a[1].targets)!=1
            or not isinstance(a[1].targets[0],ast.Name) or a[1].targets[0].id!="TRAZOS"):
        raise ValueError("Se esperaba un dibujo constante")
    datos=ast.literal_eval(a[1].value)
    if type(datos)!=tuple or not 1<=len(datos)<=48:
        raise ValueError("Capas del icono")
    for color,contorno in datos:
        colores=(color,) if type(color)==str else color
        if (type(colores)!=tuple or len(colores) not in (1,2) or not all(COLOR.fullmatch(c) for c in colores)
                or not 3<=len(contorno)<=24):
            raise ValueError("Color o tamaño del icono")
        for i,(op,*args) in enumerate(contorno):
            if (op not in (("L","C") if i else ("M",)) or len(args)!=(6 if op=="C" else 2)
                    or not all(type(x)==int and 0<=x<=512 for x in args)):
                raise ValueError("Geometría inesperada")
    return datos


def tono(color,clase):
    opacidad=f' {clase}-opacity="{int(color[7:],16)/255:.3f}"' if color[7:] else ""
    return f'"{color[:7]}"{opacidad}'


def svg():
    degradados,partes=[],[]
    for i,(color,contorno) in enumerate(trazos()):
        linea=" ".join(" ".join(map(str,segmento)) for segmento in contorno)
        if type(color)==tuple:
            pasos="".join(f'<stop offset="{n}" stop-color={tono(c,"stop")}/>' for n,c in enumerate(color))
            degradados.append(f'    <linearGradient id="c{i}" x1="0" y1="0" x2="0" y2="1">{pasos}</linearGradient>')
            relleno=f'"url(#c{i})"'
        else:
            relleno=tono(color,"fill")
        partes.append(f'  <path fill={relleno} d="{linea} Z"/>')
    return "\n".join(['<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">',
                      "  <defs>",*degradados,"  </defs>",*partes,"</svg>",""])


if __name__=="__main__":
    print(svg(),end="")
