#!/usr/bin/python3
"""Check every local phrase and individual input without images or models."""
import ast,os,re,sys
from pathlib import Path

if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
import frases as f

def comprobar():
    # No overwritten phrases or unreachable spelling variants.
    tree=ast.parse(Path("pfsorter/frases.py").read_text("utf-8"))
    expresiones,=[s.value for s in tree.body if isinstance(s,ast.Assign)
                  and any(isinstance(n,ast.Name) and n.id=="_EQUIVALENCIAS" for n in s.targets)]
    assert isinstance(expresiones,ast.Dict)
    assert len(expresiones.keys)==len(f._EQUIVALENCIAS)
    assert not (f._PALABRAS.keys() & (f._FOTOS|f._VIDEOS|f._UNIONES))
    for k,v in f._PALABRAS.items():
        assert f.terminos(k)[1]==[k]
        assert re.fullmatch(r"[a-zA-Z0-9 ]+",v)
        assert f.interpretar("dog "+k+" tree")==("dog "+v+" tree","")
    for k,v in f._EQUIVALENCIAS.items():
        assert f.interpretar(k)==(v,"")
        assert f.interpretar("FOTOS DE "+k.upper())==(v,"foto")
        assert f.interpretar("vídeos de "+k)==(v,"video")
    controles=[
        ("fotografías de equipos informáticos","computer equipment","foto"),
        ("vídeos de mi ordenador portátil","laptop","video"),
        ("Paisajes urbanos","cityscapes",""),
        ("Vídeos de una reunión familiar","family gathering","video"),
        ("aparatos electrónicos","electronic devices",""),
        ("FOTOS y vídeos de videojuegos","video game",""),
        ("video game screenshot","video game screenshot",""),
        ("capturas de pantalla","screenshots",""),
        ("recortes de pantalla","cropped screenshots",""),
        ("cables de red","ethernet cables",""),
        ("Comida y bebida","food and drinks",""),
        ("foto de pantalla","screen","foto"),
        ("images of electronic devices","electronic devices","foto"),
        ("videos of computer equipment","computer equipment","video"),
        ("bar chart","bar chart",""),
        ("Can of soda","can of soda",""),
        ("incógnita al atardecer","incógnita at sunset",""),
    ]
    for q,esperada,tipo in controles:
        assert f.interpretar(q)==(esperada,tipo)
    print("VOCABULARIO_OK ·",len(f._PALABRAS),"formas y",len(f._EQUIVALENCIAS),
          "expresiones cotejadas. Casos bilingües y de tipo",len(controles))
    print("Se comprueba el texto que recibe el modelo, sin medir la calidad de sus predicciones.")

if __name__=="__main__":
    comprobar()
