#!/usr/bin/python3
"""Genera un kit de reconstrucción fuera de línea o un árbol de fuentes complementarias."""
from pathlib import Path
import argparse,os,re,shutil
from procedencia import sha,base,datos

# SVG estáticos revisados. No admitir automáticamente imágenes de terceros.
# Reviewed static SVG only. Recheck markup and paths before updating a digest.
GRAFICOS={
    "assets/PenguinFrameSorter.svg":"3371fdf985566f3ae807e524deb9726d2a597547bfd3a801092d4a5ca20be89c",
    "assets/workflow.en.svg":"1c9ae10be36b3449a4f34f1368470e41401a673d2d0a8f2cc6bd6a8488ebc364",
    "assets/workflow.es.svg":"87bb57aaf20a46339076ef48a9b56887accc54765e0e1e726feffaf05a3645e3",
}

def copiar(p,d,h=None):
    if p.is_symlink() or not p.is_file():
        raise ValueError(p)
    d.parent.mkdir(parents=True,exist_ok=True)
    with p.open("rb") as f,d.open("xb") as salida:
        shutil.copyfileobj(f,salida,1<<20)
    if sha(d)!=(h or sha(p)):
        raise ValueError("No verificado "+p.name)
    d.chmod(0o700 if p.name in ("ffmpeg.sh","arch_entorno.py") else 0o600)
def entradas(nombre):
    for s in (base/"terceros"/nombre).read_text().splitlines()[1:]:
        yield s.split("\t")

def fuentes(d,todas):
    for k,_,_,n,t,h,url in entradas("fuentes-kit.tsv"):
        if todas or k in ("zbar","tesseract"):
            assert n.startswith(k+"_") and "/" not in n+k and url.startswith("https://deb.debian.org/")
            p=datos/"fuentes"/k/n
            assert p.stat().st_size==int(t)
            copiar(p,d/k/n,h)
def permitidas():
    # No recoger recursivamente el directorio de trabajo. Podría contener
    # medios de las pruebas, otros informes o datos locales del desarrollador.
    for fichero in ("codigo","evidencias"):
        lista=base/"manual"/(fichero+".lista")
        if lista.resolve()!=lista or not lista.is_file():
            raise ValueError("Falta la lista de distribución")
        filas=lista.read_text(encoding="ascii").splitlines()
        if not filas or sorted(set(filas))!=filas:
            raise ValueError("Lista vacía, repetida o desordenada")
        for s in filas:
            if fichero=="evidencias":
                if not re.fullmatch(r"[a-z0-9_-]+\.txt",s):
                    raise ValueError("Nombre de evidencia inesperado")
                s="pruebas/evidencia/"+s
            elif s not in (".gitignore",".gitattributes","AGENTS.md","CONTINUAR.md","COPYING","Makefile",
                            "NOTICE.md","README.md","README.en.md","SECURITY.md",*GRAFICOS,
                            "modelos/manifest.json") and not re.fullmatch(
                    r"(?:pfsorter|seguridad|util|licencias|manual|pruebas|plataformas/(?:windows|flatpak)|terceros(?:/(?:portable|laboratorio|historico))?)/"
                    r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*\.(?:py|sh|c|h|map|comp|txt|conf|md|tsv|lista|sha256|json|sig|asc)",s):
                raise ValueError("Ruta de código inesperada")
            yield s

def archivos():
    for s in permitidas():
        p=base/s
        if p.resolve()!=p or not p.is_file() or p.stat().st_nlink!=1:
            raise ValueError("Solo se admiten archivos ordinarios independientes del proyecto "+s)
        if s.endswith(".svg") and sha(p)!=GRAFICOS.get(s):
            raise ValueError("Hay que revisar de nuevo el gráfico antes de incluirlo")
        yield p

def codigo(d,revision=False):
    for p in archivos():
        if revision and p.suffix==".sig":
            continue
        copiar(p,d/p.relative_to(base))
    (d/"pruebas/campo").mkdir(exist_ok=True)
    if revision:
        # Esta variante se entrega para abrir como texto. No hay un solo
        # programa compilado, modelo o paquete externo y todos los ficheros
        # se guardan sin el bit de ejecución.
        n=0
        for p in d.rglob("*"):
            if p.is_file():
                t=p.read_bytes().decode("utf-8")
                if "\0" in t:
                    raise ValueError(p)
                p.chmod(0o600)
                n+=1
        print("Solo texto UTF-8 sin permisos de ejecución",n)
        return
    ffmpeg=Path("terceros/ffmpeg-8.1.4.tar.xz")
    copiar(base/ffmpeg,d/ffmpeg)
    deb=d/"build/debian"
    for r in ("trixie","trixie-updates","trixie-security"):
        for t in ("InRelease","Packages.xz","Sources.xz"):
            n=r+"."+t
            copiar(datos/n,deb/n)
    for fila in entradas("kit.tsv"):
        h=fila[6]
        assert len(h)==64 and h.isalnum()
        p=datos/"debs"/(h+".deb")
        copiar(p,deb/"debs"/p.name,h)
    fuentes(deb/"fuentes",False)
    (d/"dist").mkdir()
def crear(destino,completo,revision=False):
    os.umask(0o077)
    d=destino.resolve()
    if not any(d.is_relative_to(base/x) for x in ("build","dist")):
        raise ValueError("Elige build o dist")
    d.mkdir(parents=True)
    if completo:
        fuentes(d,True)
        copiar(base/"terceros/fuentes-kit.tsv",d/"fuentes-kit.tsv")
        for p in (base/"manual"/"PROCEDENCIA.md",base/"manual"/"PROVENANCE.md"):
            copiar(p,d/p.name)
    else:
        codigo(d,revision)
    m="".join(sha(p)+"  "+str(p.relative_to(d))+"\n" for p in sorted(d.rglob("*")) if p.is_file())
    (d/"SHA256SUMS").write_text(m)
    print("Preparada",d,len(m.splitlines()),"sumas locales")
if __name__=="__main__":
    if not __debug__ or os.getuid()==0:
        raise SystemExit(1)
    p=argparse.ArgumentParser()
    p.add_argument("destino",type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument("--terceros",action="store_true")
    g.add_argument("--revision",action="store_true")
    a=p.parse_args()
    crear(a.destino,a.terceros,a.revision)
