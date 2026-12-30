#!/usr/bin/python3
"""Check both UI dictionaries statically, without importing Qt or the product.
Verifica plantillas y listas dinámicas sin importar Qt ni la aplicación.
"""
import ast
from pathlib import Path
from string import Formatter

def huecos(plantilla):
    vistos=[]
    for _,k,formato,conversion in Formatter().parse(plantilla):
        if k is None:
            continue
        assert k.isascii() and k.isdigit() and int(k)<32,plantilla
        assert not conversion and "{" not in formato and "}" not in formato
        vistos.append((int(k),formato))
    return sorted(vistos)

def constantes(nodo):
    if isinstance(nodo,ast.Constant) and isinstance(nodo.value,str):
        yield nodo.value
    if isinstance(nodo,ast.IfExp):
        yield from constantes(nodo.body)
        yield from constantes(nodo.orelse)

def comprobar():
    if not __debug__:
        raise SystemExit(1)
    raiz=Path(__file__).resolve().parents[1]/"pfsorter"
    modulos={f.stem:ast.parse(f.read_text()) for f in raiz.glob("*.py")}
    def asignacion(m,n):
        return next(v.value for v in modulos[m].body if isinstance(v,ast.Assign) and
                    any(getattr(k,"id",None)==n for k in v.targets))
    t=asignacion("ingles","INGLES")
    glosario=ast.literal_eval(t)
    assert len(glosario)==len(t.keys)>500
    for es,en in glosario.items():
        assert es and isinstance(en,str) and (en or es=="¿")
        assert huecos(es)==huecos(en),(es,en)
        assert en.count("\n")==es.count("\n"),(es,en)
    dinamicos=set()
    for m,n in (("base","ERRORES"),("conceptos","RAZONES"),("galeria","VISTAS"),("conceptos","CATEGORIAS")):
        v=ast.literal_eval(asignacion(m,n))
        dinamicos.update(v.values() if isinstance(v,dict) else v)
    dinamicos.update(ast.literal_eval(k) for k in asignacion("conceptos","PERFILES").keys)
    dinamicos.update(["En espera","Interrumpido","Cancelado","Finalizado","PENDIENTE","EN_CURSO",
                      "Interpretando la búsqueda","Ordenando por parecido","Buscando por tema",
                      "VERIFICADA","INCIDENCIA","RESERVADA","CAMBIO","COINCIDEN","NO_INTERPRETABLE",
                      "AUXILIAR","Principal","Adicional","Auxiliar","Alta","Media","Baja","Candidata",
                      "Oscuras","Borrosa","Resolución baja","MODO","NACIMIENTO","FECHAS","PERMISOS"])
    literales=set()
    for m,arbol in modulos.items():
        for n in ast.walk(arbol):
            if not isinstance(n,ast.Call):
                continue
            if getattr(n.func,"attr","")=="fase":
                dinamicos.update(constantes(n.args[0]))
            if getattr(n.func,"id","")!="tr":
                continue
            assert not n.keywords and n.args
            textos=list(constantes(n.args[0]))
            if not textos:
                # A nonliteral translation key must never be treated as a format string.
                assert len(n.args)==1 and not isinstance(n.args[0],ast.JoinedStr),(m,n.lineno)
            for s in textos:
                literales.add(s)
                assert {k for k,_ in huecos(s)}==set(range(len(n.args)-1)),(m,n.lineno)
    assert not (literales|dinamicos)-glosario.keys(),sorted((literales|dinamicos)-glosario.keys())
    print(len(glosario),"traducciones sin claves duplicadas. Plantillas y argumentos equivalentes.")
    print(len(literales),"textos literales y",len(dinamicos),"mensajes dinámicos comprobados.")
    print("0 claves ausentes en las listas comprobadas. La revisión de estilo y contexto es independiente.")

if __name__=="__main__":
    comprobar()
