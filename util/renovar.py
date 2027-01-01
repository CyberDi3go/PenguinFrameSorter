#!/usr/bin/python3
"""Proponer las huellas de una edición nueva a partir de una anterior autenticada.

The previous payload must match its historical pins. The new payload may differ
only in the files named with --cambia, add only those named with --nuevo and drop only those
named with --retira. Print the new pins, never write them.
Imprime las tres huellas nuevas. No modifica referencias ni ninguna carga.
"""
import argparse
import os
from pathlib import Path
import re
import stat

from procedencia import sha

DERIVADOS={"PenguinFrameSorter","componentes.sha256"}
SELLOS=("PenguinFrameSorter","componentes.sha256","SHA256SUMS")


def exigir(ok,motivo):
    if not ok:
        raise SystemExit("ERROR: "+motivo)


def inventario(carga):
    """Leer SHA256SUMS y volver a calcular cada archivo del árbol."""
    exigir(carga.is_absolute() and carga.resolve()==carga,"Usa rutas absolutas sin enlaces")
    filas={}
    for s in (carga/"SHA256SUMS").read_text("utf-8").splitlines():
        exigir(re.fullmatch(r"[a-f0-9]{64}  [^\x00-\x1f]+",s) and s[66:] not in filas,"Inventario irregular")
        filas[s[66:]]=s[:64]
    reales=set()
    for p in carga.rglob("*"):
        t=p.lstat()
        if stat.S_ISDIR(t.st_mode):
            continue
        exigir(stat.S_ISREG(t.st_mode) and t.st_nlink==1,"Entrada irregular "+p.name)
        k=str(p.relative_to(carga))
        if k!="SHA256SUMS":
            exigir(filas.get(k)==sha(p),"No coincide "+k)
            reales.add(k)
    exigir(reales==filas.keys(),"Faltan archivos del inventario")
    return filas


def huellas(carga):
    return "".join(sha(carga/n)+"  "+n+"\n" for n in SELLOS)


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("previa",type=Path,help="Carga anterior: .../carga/app/files/bin")
    a.add_argument("sellos",type=Path,help="Huellas históricas de la carga anterior")
    a.add_argument("nueva",type=Path,help="Carga nueva: .../carga/app/files/bin")
    a.add_argument("--cambia",nargs="+",default=[],help="Archivos cuyo cambio se ha revisado en Git")
    a.add_argument("--nuevo",nargs="+",default=[],help="Archivos añadidos que se han revisado en Git")
    a.add_argument("--retira",nargs="+",default=[],help="Archivos retirados que se han revisado en Git")
    op=a.parse_args()
    op.previa,op.nueva=(Path.cwd()/p for p in (op.previa,op.nueva))
    exigir(__debug__ and os.getuid()!=0,"Usa una cuenta sin privilegios")
    exigir(op.sellos.read_text("ascii")==huellas(op.previa),"La carga anterior no es la publicada")
    x,y=inventario(op.previa),inventario(op.nueva)
    exigir(y.keys()-x.keys()==set(op.nuevo) and x.keys()-y.keys()==set(op.retira),
           "Archivos añadidos o retirados: "+" ".join(sorted(x.keys()^y.keys())))
    distintos={k for k in x.keys()&y.keys() if x[k]!=y[k]}
    exigir(distintos==set(op.cambia)|DERIVADOS,"Diferencias observadas: "+" ".join(sorted(distintos)))
    exigir(sha(op.nueva/"componentes.sha256").encode() in (op.nueva/"PenguinFrameSorter").read_bytes(),
           "El lanzador no lleva la suma del núcleo")
    print("# Coinciden",len(x.keys()&y.keys())-len(distintos),"de",len(x),"archivos. Cambian",*sorted(distintos),*(["· Nuevos",*sorted(op.nuevo)] if op.nuevo else []),*(["· Retirados",*sorted(op.retira)] if op.retira else []))
    print(huellas(op.nueva),end="")


if __name__=="__main__":
    main()
