#!/usr/bin/python3
"""Reproduce the bilingual tables from reviewed, aggregate evidence only.

ES · Coteja por separado el clasificador, la cola de revisión y las omisiones
del filtro. Los clips, recortes y controles repetidos no son nuevas escenas.
EN · An unconfirmed suggestion is not an automatic true positive. Never add
overlapping sets together or infer personal accuracy from these examples.
"""
from pathlib import Path
import re

base=Path(__file__).resolve().parents[1]
# Counts fixed by the manifests before running each benchmark.
GRUPOS={
    "fauna":(57,{12:8,13:22,14:11},"FAUNA_RESERVA_OK"),
    "programas":(53,{4:32,5:9,6:4},"PROGRAMAS_RESERVA_OK"),
    "monitores":(81,{4:32,5:37,6:4},"MONITORES_RESERVA_OK"),
    "monitores-ajuste":(76,{4:26,5:38,6:3},"MONITORES_AJUSTE_OK"),
    "cortes-fauna":(16,{12:8,13:12,14:3},"CORTES_FAUNA_OK"),
    "aves":(24,{13:20,14:4},"AVES_OK"),
    "visibles":(20,{13:16,14:4},"VISIBLES_OK"),
    "equipos":(3,{4:2,5:1},"EQUIPOS_OK"),
    "fauna-ajuste":(54,{12:9,13:20,14:9},"FAUNA_AJUSTE_OK"),
    "programas-ajuste":(46,{4:26,5:8,6:3},"PROGRAMAS_AJUSTE_OK"),
}
TEMAS={4:("Capturas","Screenshots"),5:("Equipos","Hardware"),6:("Juegos","Games"),
       12:("Perros","Dogs"),13:("Loros","Parrots"),14:("Otras aves","Other birds")}
PRINCIPALES=("fauna","programas")
ADICIONALES=("cortes-fauna","aves","visibles","equipos","monitores")
AJUSTE=("fauna-ajuste","programas-ajuste","monitores-ajuste")


def filas(texto,nombre):
    n,esperados,cierre=GRUPOS[nombre]
    assert cierre+" ·" in texto and "Traceback" not in texto
    if nombre=="cortes-fauna":
        assert "16 protegidos." in texto and "48/48 tramos muestreados" in texto
    else:
        privadas=re.findall(r"^\['escenas', "+str(n)+r", 'privadas', (\d{1,2}), 'identidades', 0\]$",texto,re.M)
        assert len(privadas)==1 and int(privadas[0])<=n
    def obtener(k):
        patron=r"^\['"+k+r"', "+", ".join([r"([0-9]{1,2})"]*6)+r"\]$"
        registros=re.findall(patron,texto,re.M)
        assert len(registros)==len(esperados)==texto.count("['"+k+"', ")
        res={int(tema):tuple(map(int,lista)) for tema,*lista in registros}
        assert set(res)==set(esperados)
        return res
    clases=obtener("clase")
    filtros=obtener("filtro")
    for tema,positivos in esperados.items():
        p,v,f,o,d=clases[tema]
        encontrados,correctas,recuperables,descartables,ausentes=filtros[tema]
        assert p==positivos==v+o and v==correctas and d==recuperables+descartables
        assert v+f+d==encontrados<=n and o==recuperables+ausentes
        assert f+descartables<=n-p
        yield tema,p,v,f,o,d,recuperables,ausentes


def tabla(datos,nombres=PRINCIPALES,english=False):
    def tasa(v,n):
        if not n:
            return "—"
        t=f"{100*v/n:.1f}".removesuffix(".0")
        return (t if english else t.replace(".",","))+" %"
    titulos=("Set","Topic","TP","FP","FN","Precision","Recall","Pending","Pending %","True pending","Missed by filter") if english else (
            "Lote","Tema","VP","FP","FN","Precisión","Exhaustividad","Dudas","Dudas %","Positivas en duda","Fuera del filtro")
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    lineas=[fila(titulos),fila(["---","---"]+["---:"]*(len(titulos)-2))]
    for nombre in nombres:
        n=GRUPOS[nombre][0]
        for k,pos,v,f,o,d,t,m in filas(datos[nombre],nombre):
            lineas.append(fila((nombre+" · "+str(n),TEMAS[k][int(english)],v,f,o,tasa(v,v+f),
                           tasa(v,pos),d,tasa(d,n),t,m)))
    return "\n".join(lineas)


def portada(datos,english=False):
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    titulos=("Topic","Correct automatic tags","False positives","Further matches to confirm","Review queue") if english else (
             "Tema","Aciertos automáticos","Falsos positivos","Aciertos posibles al revisar","Dudas totales")
    lineas=[fila(titulos),fila(["---","---:","---:","---:","---:"])]
    for n in ("monitores",):
        for k,pos,v,f,o,d,t,m in filas(datos[n],n):
            lineas.append(fila((TEMAS[k][int(english)],f"{v}/{pos}",f,t,d)))
    return "\n".join(lineas)


def componentes(datos,english=False):
    """Check that the shared controls have not been counted as extra hits."""
    titulos=("Split","Physical subject","N","Hardware TP","Pending","Screenshot FP","Pending","Game FP","Pending") if english else (
            "Lote","Motivo físico","N","Equipos VP","Dudas","Capturas FP","Dudas","Juegos FP","Dudas")
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    lineas=[fila(titulos),fila(["---","---"]+["---:"]*7)]
    for sufijo,numeros in (("-ajuste",(14,16)),("",(13,15))):
        grupo="monitores"+sufijo
        control="programas"+sufijo
        registros={}
        for sujeto,n in zip(("pantallas","aparatos"),numeros,strict=True):
            patron=r"^\['"+sujeto+r"', "+", ".join([r"([0-9]{1,2})"]*7)+r"\]$"
            valores,=re.findall(patron,datos[grupo],re.M)
            total,*v=map(int,valores)
            assert total==n and all(v[k]+v[k+1]<=n for k in (0,2,4))
            registros[sujeto]=v
            nombre=("Development" if english else "Ajuste") if sufijo else ("Held out" if english else "Reserva")
            tema={"pantallas":("Monitores","Displays"),"aparatos":("Otros equipos","Other devices")}[sujeto][int(english)]
            lineas.append(fila((nombre,tema,n,*v)))
        suma=[a+b for a,b in zip(*registros.values(),strict=True)]
        def desglose(lote):
            return {k:(vp,fp,d) for k,_,vp,fp,_,d,_,_ in filas(datos[lote],lote)}
        completo=desglose(grupo)
        compartido=desglose(control)
        assert GRUPOS[grupo][0]-GRUPOS[control][0]==sum(numeros)
        for k,pos in ((5,0),(4,2),(6,4)):
            delta=tuple(a-b for a,b in zip(completo[k],compartido[k],strict=True))
            assert delta==(suma[pos] if k==5 else 0,0 if k==5 else suma[pos],suma[pos+1])
    return "\n".join(lineas)


def comprobar(datos):
    for english,sufijo,manual in [(False,"","RESULTADOS"),(True,".en","RESULTS")]:
        texto=(base/("README"+sufijo+".md")).read_text("utf-8")
        assert texto.count(portada(datos,english))==1
        doc=(base/"manual"/(manual+".md")).read_text("utf-8")
        for grupo in (PRINCIPALES,ADICIONALES,AJUSTE):
            assert doc.count(tabla(datos,grupo,english))==1
        assert doc.count(componentes(datos,english))==1
    print("G · Clasificación y cola de revisión cotejadas en dos idiomas. Lotes sin sumar variantes.",len(GRUPOS))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Ejecuta sin -O")
    valores={k:(base/"pruebas/evidencia"/(k+".txt")).read_text("utf-8") for k in GRUPOS}
    for en in (False,True):
        print(portada(valores,en),end="\n\n")
        print(componentes(valores,en),end="\n\n")
        for grupo in (PRINCIPALES,ADICIONALES,AJUSTE):
            print(tabla(valores,grupo,en),end="\n\n")
