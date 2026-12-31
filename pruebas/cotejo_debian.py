#!/usr/bin/python3
"""Compare reviewed package pins with separately obtained signed Debian indices.

Comprobación de mantenimiento local. No instala nada, no actualiza la aplicación
y no envía el inventario a ningún servicio. Las entradas nuevas no sustituyen
las huellas de la compilación. No usar con descargas a medio escribir.
"""
from collections import Counter
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
import os,re,sys

base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"util"))
import procedencia as deb

def fecha(f):
    r,=re.findall(r"^Date: (.+)$",f.read_text("utf-8"),re.M)
    return parsedate_to_datetime(r).astimezone(timezone.utc)

def cotejar(actuales,filas):
    lotes=Counter()
    for paquete in filas:
        nombre=paquete[0]
        if nombre not in actuales:
            raise ValueError(f"{nombre} · falta la referencia")
        z=actuales[nombre]
        if deb.lineas(z)!=paquete[:5]:
            raise ValueError(f"{nombre} · cambio de versión, arquitectura o fuente")
        if z["SHA256"]!=paquete[6]:
            raise ValueError(f"{nombre} · cambió la suma del paquete")
        lotes[z["rama"]]+=1
    return lotes

def comprobar():
    if not __debug__ or os.getuid()==0 or Path.cwd()!=base:
        raise SystemExit("Trabaja en el laboratorio sin privilegios")
    os.umask(0o077)
    f=base/"terceros/portable/componentes.tsv"
    lineas=[s.split("\t") for s in f.read_text("utf-8").splitlines()[1:]]
    nombres={s[0] for s in lineas}
    assert len(lineas)==len(nombres)==125 and all(len(s)==8 for s in lineas)
    d=base/"build/indices-actuales"
    assert d.resolve()==d and d.is_dir() and d.stat().st_uid==os.getuid()
    ficheros=[rama+s for rama in deb.repos for s in (".InRelease",".Packages.xz")]
    def inventario():
        r={}
        for nombre in ficheros:
            p=d/nombre
            assert p.is_file() and p.resolve()==p and 0<p.stat().st_size<=32<<20
            r[nombre]=deb.sha(p)
        return r
    antes=inventario()
    inicial=deb.datos
    try:
        # indice() checks InRelease with sqv, verifies the codename, expiry,
        # size and SHA-256, then selects the greatest Debian package version.
        deb.datos=d
        actuales=deb.indice(True,nombres)
    finally:
        deb.datos=inicial
    for rama in deb.repos:
        s=rama+".InRelease"
        h=fecha(d/s)
        if h>datetime.now(timezone.utc) or h<fecha(inicial/s):
            raise ValueError("Fecha futura o anterior al índice de construcción")
        print(rama,h.strftime("%Y-%m-%dT%H:%M:%SZ"),antes[s],antes[rama+".Packages.xz"])
    assert antes==inventario()
    lotes=cotejar(actuales,lineas)
    print("Paquetes contrastados",lotes.total())
    for rama in deb.repos:
        print(rama,lotes[rama])
    # Negative in-memory fixtures. Keep every input file unchanged.
    k=lineas[0][0]
    for cambio in (None,{"Version":"0"},{"Source":"test"},{"Architecture":"test"},{"SHA256":"0"*64}):
        temp=actuales.copy()
        if cambio is None:
            del temp[k]
        else:
            temp[k]={**temp[k],**cambio}
        try:
            cotejar(temp,lineas)
        except ValueError:
            continue
        raise AssertionError("El control aceptó una discrepancia")
    print("Índices firmados · versiones, arquitectura, fuentes y SHA-256 coincidentes · 5 discrepancias de control rechazadas")
    print("COTEJO_DEBIAN_OK")

if __name__=="__main__":
    comprobar()
