#!/usr/bin/python3
"""Tablas de escala reproducibles, sin ejecutar PenguinFrameSorter ni abrir catálogos.

Rebuild the release tables from specific, bounded aggregate records. No file
paths, variable user labels, arbitrary literals or wordy log entries are used.
"""
from pathlib import Path
import math
import re
import sys


def numero(n,k=0):
    assert math.isfinite(float(n)) and 0<=float(n)<10**15
    if k==0:
        assert int(n)==float(n)
        return f"{int(n):,}".replace(",",".")
    return f"{float(n):,.{k}f}".translate(str.maketrans(",.",".,"))


def par(t,patron):
    filas=re.findall("^"+patron+"$",t,re.M)
    assert len(filas)==2,patron
    return filas


def medidas(t,modos):
    r=par(t,r"([a-z]+) s ([0-9]+(?:\.[0-9]+)?) Suma máxima RSS KiB ([0-9]+)")
    assert tuple(x[0] for x in r)==modos
    return [(numero(tiempo,3)+" s",numero(memoria)+" KiB") for _,tiempo,memoria in r]


# Un campo por #. Los registros del banco imprimen listas de escalares.
def campos(t,plantilla):
    p=re.escape(plantilla).replace(r"\#",r"([0-9]+(?:\.[0-9]+)?)")
    return par(t,p)


def tabla_gui(t):
    assert t.count("ESCALA_OK")==2
    ciclos=medidas(t,("inventario","reanudacion"))
    cab="| Operación | Tiempo del proceso | Máx. suma RSS | Página | Búsqueda | Búsqueda y página |"
    filas=[cab,"|---|---:|---:|---:|---:|---:|"]
    columnas=[campos(t,"['"+x+"', #]") for x in ("pagina","busqueda","busqueda_pagina")]
    for i,op in enumerate(("Primera apertura y análisis","Revalidación y reanudación")):
        filas.append("| "+" | ".join([op,*ciclos[i],*(numero(c[i],4)+" s" for c in columnas)])+" |")
    memoria=campos(t,"['contenidos', 8, 'rutas', 200000, 'reutilizados', #, 'catalogo', #]")
    assert [r[0] for r in memoria]==["0","8"]
    return "\n".join(filas),[numero(r[1]) for r in memoria]


def tabla_archivos(t,n,mixto=False):
    """Una tabla por dos aperturas del mismo inventario con archivos independientes."""
    assert "ESCALA_FICHEROS_OK" in t and t.count("Árbol íntegro, exclusión sin sucesos y destino vacío.")==2
    ciclos=medidas(t,("primera","segunda"))
    rutas=campos(t,"['rutas', #, 'principales', #, 'adicionales', #, 'enlaces', 0, 'bytes por inodo', #, 'pendientes', 0]")
    assert rutas[0]==rutas[1] and tuple(map(int,rutas[0][:3]))==(n*100,n,n*99)
    etapas=campos(t,"['analizadas', #, 'reutilizadas', #, 'motor', 'CPU', 'seg lectura', #, 'seg visual', #, 'seg total', #, 'bytes catalogo', #]")
    filas=["| Resultado | Primer proceso | Reapertura |","|---|---:|---:|"]
    def anotar(nombre,datos,c,k=0,unidad=""):
        valores=(d[c] if c is not None else d for d in datos)
        filas.append("| "+nombre+" | "+" | ".join(numero(v,k)+unidad for v in valores)+" |")
    filas.append("| Tiempo de pared del proceso | "+" | ".join(y[0] for y in ciclos)+" |")
    anotar("Fase de lectura",etapas,2,3," s")
    anotar("Fase de análisis visual",etapas,3,3," s")
    filas.append("| Suma máxima de RSS observada | "+" | ".join(y[1] for y in ciclos)+" |")
    videos=n//20 if mixto else 0
    assert [int(r[0]) for r in etapas]==[n-videos,0]
    assert [int(r[1]) for r in etapas]==[0,n]
    anotar("Fotos analizadas en CPU" if mixto else "Contenidos analizados en CPU",etapas,0)
    vistas=["Biblioteca","Repetidas","Todas las rutas"]
    if mixto:
        datos=campos(t,"['videos', #, 'fotogramas', #, 'seg foto', #, 'seg video', #]")
        assert [int(r[0]) for r in datos]==[videos,0] and int(datos[0][1])>=videos and int(datos[1][1])==0
        anotar("Vídeos analizados en CPU",datos,0)
        anotar("Fotogramas analizados",datos,1)
        anotar("Tiempo acumulado de fotos",datos,2,3," s")
        anotar("Tiempo acumulado de vídeos",datos,3,3," s")
        vistas+=["Todas las rutas fotos","Todas las rutas vídeos"]
    anotar("Resultados reutilizados",etapas,1)
    anotar("Rutas adicionales",rutas,2)
    filas.append("| Rutas sin justificar | 0 | 0 |")
    anotar("Tamaño del catálogo",etapas,5,0," B")
    for nombre in vistas:
        pagina=campos(t,"['"+nombre+"', 'ultima pagina', #, 'seg', #]")
        assert tuple(int(r[0]) for r in pagina)==(min(n,60) if nombre=="Biblioteca" else 60,)*2
        anotar("Última página de "+nombre,pagina,1,4," s")
    prep,=re.findall(r"^Archivos incluidos "+str(n*100)+r" más uno excluido\. Preparación y referencia s ([0-9.]+)$",t,re.M)
    return "\n".join(filas),numero(prep,3)+" s",numero(rutas[0][3])+" bytes"


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=1:
        raise SystemExit("Ejecuta sin argumentos y sin -O")
    carpeta=Path(__file__).resolve().parent/"evidencia"
    for nombre in ("escala-conservacion","cien-mil","mixto-grande"):
        p=carpeta/(nombre+".txt")
        assert p.is_file() and not p.is_symlink() and p.stat().st_size<=512*1024
        texto=p.read_text("utf-8")
        if nombre=="escala-conservacion":
            tabla,mb=tabla_gui(texto)
            datos=[v+" B" for v in mb]
        else:
            mixto=nombre=="mixto-grande"
            tabla,*datos=tabla_archivos(texto,2000 if mixto else 1000,mixto)
        print(nombre,*datos,sep=" · ")
        print(tabla+"\n")

def en_ingles(tabla):
    """Render the same measured rows and units in the English manual."""
    terminos={
        "Operación":"Operation","Tiempo del proceso":"Process time","Máx. suma RSS":"Peak summed RSS",
        "Página":"Page","Búsqueda":"Search","Búsqueda y página":"Search and page",
        "Primera apertura y análisis":"First scan","Revalidación y reanudación":"Revalidate and resume",
        "Resultado":"Measurement","Primer proceso":"First run","Reapertura":"Reopen",
        "Tiempo de pared del proceso":"Process wall time","Fase de lectura":"Read phase",
        "Fase de análisis visual":"Visual analysis","Suma máxima de RSS observada":"Peak summed RSS",
        "Contenidos analizados en CPU":"Contents analyzed on CPU",
        "Fotos analizadas en CPU":"Photos analyzed on CPU","Vídeos analizados en CPU":"Videos analyzed on CPU",
        "Fotogramas analizados":"Frames analyzed","Tiempo acumulado de fotos":"Cumulative photo time",
        "Tiempo acumulado de vídeos":"Cumulative video time","Resultados reutilizados":"Reused results",
        "Rutas adicionales":"Additional paths","Rutas sin justificar":"Unaccounted paths",
        "Tamaño del catálogo":"Catalogue size","Última página de Biblioteca":"Last page of Library",
        "Última página de Repetidas":"Last page of Duplicates",
        "Última página de Todas las rutas":"Last page of All paths",
        "Última página de Todas las rutas fotos":"Last page of All paths, photos",
        "Última página de Todas las rutas vídeos":"Last page of All paths, videos",
    }
    def celda(v):
        if v in terminos:
            return terminos[v]
        assert re.fullmatch(r"[0-9.,]+(?: s| KiB| B)?",v),v
        return v.translate(str.maketrans(",.",".,"))
    filas=[]
    for linea in tabla.splitlines():
        if linea.startswith("|---"):
            filas.append(linea)
        else:
            assert linea.startswith("| ") and linea.endswith(" |")
            filas.append("| "+" | ".join(celda(v) for v in linea[2:-2].split(" | "))+" |")
    return "\n".join(filas)
