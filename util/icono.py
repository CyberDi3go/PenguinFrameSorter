"""Static, offline desktop artwork. Read constant geometry without importing application code."""
from pathlib import Path
import ast
import re


def trazos():
    texto=(Path(__file__).resolve().parents[1]/"pfsorter/emblema.py").read_text(encoding="utf-8")
    a=ast.parse(texto).body
    if (len(a)!=2 or not isinstance(a[1],ast.Assign) or len(a[1].targets)!=1
            or not isinstance(a[1].targets[0],ast.Name) or a[1].targets[0].id!="TRAZOS"):
        raise ValueError("Se esperaba un dibujo constante")
    datos=ast.literal_eval(a[1].value)
    if type(datos)!=tuple or not 1<=len(datos)<=32:
        raise ValueError("Capas del icono")
    for color,contorno in datos:
        if not re.fullmatch(r"#[0-9A-F]{6}",color) or not 3<=len(contorno)<=24:
            raise ValueError("Color o tamaño del icono")
        for i,(op,*args) in enumerate(contorno):
            if (op not in (("L","C") if i else ("M",)) or len(args)!=(6 if op=="C" else 2)
                    or not all(type(x)==int and 0<=x<=128 for x in args)):
                raise ValueError("Geometría inesperada")
    return datos


def svg():
    partes=['<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 128 128">']
    for color,contorno in trazos():
        linea=" ".join(" ".join(map(str,segmento)) for segmento in contorno)
        partes.append(f'  <path fill="{color}" d="{linea} Z"/>')
    return "\n".join(partes+["</svg>",""])


if __name__=="__main__":
    print(svg(),end="")
