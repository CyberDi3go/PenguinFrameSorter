#!/usr/bin/python3
"""Genera un kit de reconstrucción fuera de línea o un árbol de fuentes complementarias."""
from pathlib import Path
import argparse,os,re,shutil
from procedencia import sha,base,datos,repos

# SVG estáticos revisados. No admitir automáticamente imágenes de terceros.
# Reviewed static SVG only. Recheck markup and paths before updating a digest.
GRAFICOS={
    "assets/PenguinFrameSorter.svg":"6b6356e6d41429448e2a29422a524b3cfb3dce761145b5d5520858d9621cd8ba",
    "assets/precision.en.svg":"187c7e62b051294c9f75a702225748492e88cba94eb7405e2ee57f12d54bf247",
    "assets/precision.es.svg":"3e50a71db11e0b439e504dce02b559c7eaf38117bff10aa4db482692e6efa67d",
}
for _linea in (base/"terceros/papirus.sha256").read_text(encoding="ascii").splitlines():
    _huella,_ruta=_linea.split("  ")
    if not re.fullmatch(r"[0-9a-f]{64}",_huella) or not re.fullmatch(r"terceros/papirus/[a-z0-9-]+\.svg",_ruta):
        raise ValueError("Lista de iconos inesperada")
    GRAFICOS[_ruta]=_huella

# La capa de temas se ajustó para este proyecto. Es una tabla de números, no un
# programa. Cada edición admitida se fija aquí, la vigente en primer lugar.
TEMAS={
    "pfsorter/temas-preciso.f16":("5d5e87c85353f8a1e648aef72d82ef99c264b971ac043a6fc30a558c1fe8bdcb",
                  "acba1aa0c8239b4d96cbf982c02caa7176da61a310afcfcd2ba5f32e7aeb955d",
                  "4aaa0b220416ea1f5e3bfe0d0c83c47fbd65b5180c41b4f7fdaecea1833486ed",),
}

# Capturas de los README, hechas con las fotos CC0 de manual/CAPTURAS.md.
CAPTURAS={
    "assets/animales.en.webp":("55f23308b07cf371c4e6bbe745f68d3a5c5674d67323f5aa287f2b04a95bc503",
        "d75a8a8e38164d31c6d2608a4bf3b4dedf90155429e4b5d2f5f7b7369314ec24",),
    "assets/animales.es.webp":("789bda5030efb069e50d289d924441e9156ff5d68f2c19b627a6687b04e604f2",
        "682b0dd1d848bc0c8cf60218b8525b2497e19860c7940d2d33e380903ddb16bd",),
    "assets/asistente.en.webp":("e388d18840a8aaf2bad014e5fc19d83950a1ad5d2b864c2dde0b8cecaee4d667",
        "bc1a0955600424200cc84bdca9e6a00db5f1c49494097f7735dbd878aac83cea",),
    "assets/asistente.es.webp":("cefac3c76fdff4b2813d0723031cb8bdf667cba367535f0cd9cb2dca54da8b2b",
        "0ea37a2366d38b6b7a6d80f0395f80d96d2177fef2e5df9f8bad3281a5a39355",),
    "assets/carpetas.en.webp":("b981a561b29ffd22fad01b8dc3647ce0cb6533d2eb4aa84599e43b774f9655f7",
        "a7c9bda7359370317b9ece2d5ad852269c161656cab049332ff34bc863ff90b4",),
    "assets/carpetas.es.webp":("c58fe5165505d6edc1df82a41f2796a933990c4a32d3e4b2279894f38093a840",
        "e999d5bed17a17277f861e9462716409d925e54c75c846340f989f0ec7e2c78a",),
    "assets/claro.en.webp":("1f463194a1e3a21f6851bb9f82d467506545cbceeb0cf7b6feb9c8806c933d50",
        "ee3b7bcb3d216927ec5f51f52d872530b5230f78843dbce30f6fe00b60e57554",),
    "assets/claro.es.webp":("63f3c162c2c08611a9efa48d8e641c11f556e0ccf389c7d594921e34e2730a8b",
        "e60a612c5e9589e13ab2a6a983fcfca76f6b01595ac68b0733bede9771ec5c67",),
}
BINARIOS={**TEMAS,**CAPTURAS}

def copiar(p,d,h=None):
    if p.is_symlink() or not p.is_file():
        raise ValueError(p)
    d.parent.mkdir(parents=True,exist_ok=True)
    with p.open("rb") as f,d.open("xb") as salida:
        shutil.copyfileobj(f,salida,1<<20)
    if sha(d)!=(h or sha(p)):
        raise ValueError("No verificado "+p.name)
    d.chmod(0o700 if p.name in ("ffmpeg.sh","charla.sh") else 0o600)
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
                            "modelos/manifest.json",*BINARIOS) and not re.fullmatch(
                    r"(?:pfsorter|seguridad|util|licencias|manual|pruebas|plataformas/(?:windows|flatpak)|terceros(?:/(?:portable|laboratorio|historico))?)/"
                    r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*\.(?:py|sh|c|cpp|h|map|comp|txt|conf|md|tsv|lista|sha256|json|asc)",s):
                raise ValueError("Ruta de código inesperada")
            yield s

def archivos():
    for s in permitidas():
        p=base/s
        if p.resolve()!=p or not p.is_file() or p.stat().st_nlink!=1:
            raise ValueError("Solo se admiten archivos ordinarios independientes del proyecto "+s)
        if s.endswith(".svg") and sha(p)!=GRAFICOS.get(s):
            raise ValueError("Hay que revisar de nuevo el gráfico antes de incluirlo")
        if s in BINARIOS and sha(p)!=BINARIOS[s][0]:
            raise ValueError("Hay que revisar de nuevo la capa de temas o la captura antes de incluirla")
        yield p

def codigo(d,revision=False):
    for p in archivos():
        if revision and p.suffix in (".f16",".webp"):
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
    charla=Path("terceros/llama.cpp_1.1.0+dfsg.orig.tar.xz")
    copiar(base/charla,d/charla)
    deb=d/"build/debian"
    for r in repos:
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
