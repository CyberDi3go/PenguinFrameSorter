#!/usr/bin/python3
"""Una descarga de ensayo. Build a single offline test archive without a host installer."""
import os
from pathlib import Path
import sys

import crear_muestra
import distribuir
from kit import copiar
from paquetes import BASE, ENSAYO, FICHEROS, RAIZ, SALIDA, archivo, carpeta, exigir

sys.path.insert(0,str(BASE/"pruebas"))
from despliegue import cotejar, lugar


def conjunto():
    exigir(__debug__ and sys.platform=="linux" and os.getuid()==os.geteuid()!=0 and BASE==Path.cwd())
    os.umask(0o077)
    for p in (BASE/"build",RAIZ,SALIDA,ENSAYO,BASE/"dist"):
        carpeta(p)
    destino=BASE/"dist/PenguinFrameSorter-1.0-dev-flatpak-x86_64.tar.zst"
    raiz=RAIZ/"conjunto"
    exigir(not os.path.lexists(raiz) and not os.path.lexists(destino))
    # Check the disposable deployment against source pins and the two bundles
    # against the local export receipt. Neither check authenticates a publisher.
    cotejar(lugar())
    archivos={n:archivo(SALIDA/n) for n in FICHEROS}
    sumas="".join(h+"  "+n+"\n" for n,h in archivos.items())
    recibo=SALIDA/"SHA256SUMS"
    exigir(recibo.lstat().st_size==len(sumas))
    archivo(recibo)
    exigir(recibo.read_text("ascii")==sumas)

    # Solo se incluyen los dos paquetes exactos, una guía, una muestra creada
    # de cero y las sumas. No se recorre el directorio de trabajo del usuario.
    raiz.mkdir(mode=0o700)
    arbol=raiz/"PFS-Flatpak"
    arbol.mkdir(mode=0o700)
    for n,h in archivos.items():
        copiar(SALIDA/n,arbol/n,h)
    copiar(BASE/"manual/LEEME-FLATPAK.txt",arbol/"LEEME.txt")
    crear_muestra.crear(conjunto=True)
    muestra=arbol/"Prueba PenguinFrameSorter"
    muestra_ok=distribuir.comprobar(muestra)
    exigir(len(muestra_ok)==59 and len(list(muestra.rglob("*")))==80)
    exigir({p.name for p in arbol.iterdir()}=={*FICHEROS,"LEEME.txt",muestra.name})
    lista="".join(archivo(p)+"  "+str(p.relative_to(arbol))+"\n"
                  for p in sorted(arbol.rglob("*")) if p.is_file())
    with (arbol/"SHA256SUMS").open("x",encoding="utf-8") as f:
        f.write(lista)
    for p in (arbol,*arbol.iterdir()):
        os.utime(p,(1796060900,1796060900))
    distribuir.crear(arbol,destino,True)


if __name__=="__main__":
    exigir(len(sys.argv)==1)
    conjunto()
