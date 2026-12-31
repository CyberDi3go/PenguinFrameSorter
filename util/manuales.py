"""Material de lectura local para las dos variantes de Linux.

The build kit keeps all technical reports. Installed copies ship user guides
and turn links to repository-only files into inert, explicit source paths.
Reading a guide must not encourage navigation out of its directory.
"""
from pathlib import Path
import re

GUIAS=(
    "EMPEZAR","START","BUSCAR","APRENDER",  # common operations
    "FORMATOS","FORMATS","SEGURIDAD","SAFETY","COMPROBAR","VERIFY",
    "FLATPAK","ESTADO","STATUS","AVISOS","PROCEDENCIA","PROVENANCE",
)
ENLACE=re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)")


def manuales(base,flatpak=False):
    directorio=base/"manual"
    if flatpak:
        # Keep the older validation notes in the source kit. Only the guide
        # matching the installed release may advise on grants or installation.
        ruta=directorio/"USO.md"
        if ruta.resolve()!=ruta or not ruta.is_file() or not 1<=ruta.stat().st_size<=65536:
            raise ValueError("Guía de la edición Flatpak irregular")
        yield "FLATPAK.md",ruta.read_text("utf-8")
        return
    nombres={n+".md" for n in GUIAS}
    if (len(nombres)!=len(GUIAS) or directorio.resolve()!=directorio or not directorio.is_dir()):
        raise ValueError("Entradas de documentación incorrectas")
    def resolver(m):
        texto,ruta=m.groups()
        destino=ruta.split("#",1)[0]
        if not destino or destino in nombres or destino.startswith("https://"):
            return m[0]
        # Never resolve an arbitrary path derived from Markdown against disk.
        if destino.startswith("../"):
            ref=destino[3:]
        else:
            ref="manual/"+destino
        if not re.fullmatch(r"[a-zA-Z0-9._/-]+",ref) or any(t in ("",".","..") for t in ref.split("/")):
            raise ValueError("Enlace de guía no reconocido")
        return texto+" (`"+ref+"`)"
    for nombre in sorted(nombres):
        archivo=directorio/nombre
        if archivo.resolve()!=archivo or not archivo.is_file() or archivo.stat().st_size>512*1024:
            raise ValueError("Guía de referencia irregular")
        original=archivo.read_text("utf-8")
        contenido=ENLACE.sub(resolver,original)
        if contenido!=original:
            aviso=("> Las rutas de código y pruebas corresponden al kit de fuentes. "
                   "Los informes completos están en `manual/RESULTADOS.md` y `manual/RESULTS.md`.\n>\n"
                   "> Code and test paths refer to the source kit. See `manual/RESULTS.md` "
                   "and `manual/RESULTADOS.md` for the full reports.")
            titulo,resto=contenido.split("\n",1)
            contenido=titulo+"\n\n"+aviso+"\n"+resto
        yield nombre,contenido
