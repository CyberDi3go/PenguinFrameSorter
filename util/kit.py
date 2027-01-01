#!/usr/bin/python3
"""Genera un kit de reconstrucción fuera de línea o un árbol de fuentes complementarias."""
from pathlib import Path
import argparse,os,re,shutil
from procedencia import sha,base,datos,repos

# SVG estáticos revisados. No admitir automáticamente imágenes de terceros.
# Reviewed static SVG only. Recheck markup and paths before updating a digest.
GRAFICOS={
    "assets/PenguinFrameSorter.svg":"6b6356e6d41429448e2a29422a524b3cfb3dce761145b5d5520858d9621cd8ba",
}
for _linea in (base/"terceros/papirus.sha256").read_text(encoding="ascii").splitlines():
    _huella,_ruta=_linea.split("  ")
    if not re.fullmatch(r"[0-9a-f]{64}",_huella) or not re.fullmatch(r"terceros/papirus/[a-z0-9-]+\.svg",_ruta):
        raise ValueError("Lista de iconos inesperada")
    GRAFICOS[_ruta]=_huella

# La capa de temas se ajustó para este proyecto. Es una tabla de números, no un
# programa. Cada edición admitida se fija aquí, la vigente en primer lugar.
TEMAS={
    "pfsorter/temas-preciso.f16":("b7cdda8fbec9fe3d059013c41af8cbe061ad1f6d0e726c3604c1651d09a3dc2d",
                  "4aaa0b220416ea1f5e3bfe0d0c83c47fbd65b5180c41b4f7fdaecea1833486ed",),
}

# Capturas de los README, hechas con los dibujos de pruebas/arte.py.
CAPTURAS={
    "assets/animales.en.webp":("6782e1c8e7aad0492a840a92858541e4e2e7caa533b8d3fa5257c8273fb6571d",
        "8105ea5794f8e400d4aebac72adec215aa004dc9c6814cd8db0fc2732da12a85",),
    "assets/animales.es.webp":("24d16712517322c30dbc1d859143a0843728da4d2726683a99014881cccba0a8",
        "b403c85dca983f46b49f5ae9d1ac488fc568dabc8106c2800dbf5cdd0c0fa9a1",),
    "assets/carpetas.en.webp":("70d3d4788ba7889e9ff0fd23f83a0fb799bf5fd4cf5d726703d0a1c7704ab51a",
        "6f8095e2a05ad350b623d6cfeae8d436f2fc45106f6a43060edda3bb84c209bd",),
    "assets/carpetas.es.webp":("4fe6f7231a425b6a1b905ddfe44fb79d2a0f31059c5e77c940ccef815433282c",
        "2b6ede3742f14281aa10b1a5bb05a2f35436d5300b8bd8011d63222ff48cca13",),
    "assets/claro.en.webp":("424fb34fa41a1d97ddf05389b4c2f4daa2efcaf0e8d373651de6eeb5fcaaa4b6",
        "97571ad3c761da36fdedf628768e343f05cdad293827114dfffd909bab80a32c",),
    "assets/claro.es.webp":("c9377f458a8d1843b8bdb95b8e7600931d2a7a617990ef7191232728b4130541",
        "be22ba8e279044675eacbcb181b934ebbce43390a151998a6c84c0a4e5d6bcc4",),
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
