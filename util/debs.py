#!/usr/bin/python3
"""Selecciona solo archivos ordinarios de paquetes autenticados. Sin instalación, enlaces ni scripts."""
import csv,os,re,sys,subprocess,tarfile,shutil,hashlib
from pathlib import Path
from procedencia import sha,indice,archivo,comprobar,lineas,datos,bloquear

dest=datos/"extraido"
registro=datos/"origen.tsv"
def preparar(historico=False):
    inventario=(datos/"verificables.tsv").read_text().splitlines()[1:]
    nombres={s.partition("\t")[0] for s in inventario}
    versiones=indice(not historico,nombres)
    dest.mkdir(parents=True,exist_ok=True)
    total=0
    with registro.open("w") as f:
        for k in sorted(nombres):
            p=versiones[k]
            if not comprobar(p):
                raise ValueError("No verificado "+k)
            with subprocess.Popen(["dpkg-deb","--fsys-tarfile",str(archivo(p))],stdout=subprocess.PIPE) as extractor:
                with tarfile.open(fileobj=extractor.stdout,mode="r|") as contenido:
                    for m in contenido:
                        if not m.isfile():
                            continue
                        rel=Path(m.name)
                        if not rel.is_relative_to("usr") or ".." in rel.parts or "\t" in m.name or "\n" in m.name:
                            continue
                        if not (rel.is_relative_to("usr/lib") or rel.is_relative_to("usr/bin") or
                                rel.is_relative_to("usr/include") or rel.is_relative_to("usr/share/fonts") or
                                rel.is_relative_to("usr/share/vulkan") or rel.is_relative_to("usr/share/common-licenses") or
                                k=="cmake-data" and str(rel).startswith("usr/share/cmake-") or
                                rel.name=="copyright"):
                            continue
                        d=dest/rel
                        if not d.resolve().is_relative_to(dest):
                            raise ValueError("Ruta de extracción inválida")
                        d.parent.mkdir(parents=True,exist_ok=True)
                        h=hashlib.sha256()
                        with contenido.extractfile(m) as a, d.open("wb") as w:
                            while b:=a.read(1<<20):
                                w.write(b)
                                h.update(b)
                        d.chmod(0o600)
                        print(k,rel,h.hexdigest(),sep="\t",file=f)
                        total+=1
                extractor.stdout.read()
                if extractor.wait():
                    raise ValueError("No se pudo extraer "+k)
    bloquear([versiones[k] for k in sorted(nombres)],datos/"versiones.tsv")
    print("Cotejados y extraídos",len(nombres),"paquetes y",total,"archivos ordinarios en build/debian",flush=True)

class Archivos:
    def __init__(self):
        self.contenido={}
        for linea in registro.read_text().splitlines():
            p,ruta,h=linea.split("\t")
            self.contenido[p,Path(ruta)]=h
        self.versiones={s.partition("\t")[0]:s for s in (datos/"versiones.tsv").read_text().splitlines()[1:]}
    def obtener(self,p,origen,soname=""):
        rel=Path(str(origen).lstrip("/"))
        if (p,rel) not in self.contenido and soname and ".so." in soname:
            alternativas=[r for k,r in self.contenido if k==p and r.parent==rel.parent and
                          (r.name==soname or r.name.startswith(soname+"."))]
            if len(alternativas)==1:
                rel=alternativas[0]
        if (p,rel) not in self.contenido:
            raise ValueError("No consta en el .deb verificado "+p+" "+str(rel))
        d=dest/rel
        if d.is_symlink() or not d.resolve().is_relative_to(dest) or self.contenido[p,rel]!=sha(d):
            raise ValueError("Componente modificado "+p)
        return d,"/"+str(rel)
    def fijar(self,out,paquetes):
        cab=(datos/"versiones.tsv").read_text().splitlines()[0]
        (out/"componentes.tsv").write_text(cab+"\n"+"".join(self.versiones[p]+"\n" for p in sorted(paquetes)))

if __name__=="__main__":
    os.umask(0o077)
    preparar(sys.argv[1:]==["--historico"])
