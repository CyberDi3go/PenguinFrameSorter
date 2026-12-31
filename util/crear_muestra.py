#!/usr/bin/python3
"""Material de laboratorio local con catálogo y destino vacíos, separado del programa."""
from pathlib import Path
import os,sys
from manuales import manuales
from procedencia import base,sha
sys.path.insert(0,str(base/"pruebas"))
from caso_b import preparar
from muestra import galeria

def crear(*,conjunto=False):
    if os.getuid()==0 or not __debug__:
        raise SystemExit(1)
    os.umask(0o077)
    raiz=base/("build/flatpak/individual/conjunto/PFS-Flatpak" if conjunto else "build/guiada")
    d=raiz/"Prueba PenguinFrameSorter"
    if d.resolve()!=d:
        raise ValueError("Se necesita una carpeta nueva en build")
    d.mkdir(parents=True)
    preparar(d/"1 Recuento")
    galeria(d/"2 Galería")
    for guia,contenido in manuales(base):
        (d/guia).write_text(contenido,encoding="utf-8")
    for n,total in (("1 Recuento",9),("2 Galería",33)):
        archivos=[p for p in (d/n/"origen").rglob("*") if p.is_file()]
        assert len(archivos)==total
        assert not list((d/n/"catalogo").iterdir()) and not list((d/n/"copias").iterdir())
        print(n,len(archivos),"archivos sintéticos y dos carpetas de salida vacías")
        for i,p in enumerate(sorted(archivos)):
            if n=="2 Galería" or p.suffix==".txt":
                ns=1672531200000000000+86400000000000*i+i
                os.utime(p,ns=(ns,ns))
    m="".join(sha(p)+"  "+str(p.relative_to(d))+"\n" for p in sorted(d.rglob("*")) if p.is_file())
    (d/"SHA256SUMS").write_text(m)
    for p in [d,*d.rglob("*")]:
        if p.is_dir() or p.parent==d:
            os.utime(p,(1796060900,1796060900))
if __name__=="__main__":
    crear()
