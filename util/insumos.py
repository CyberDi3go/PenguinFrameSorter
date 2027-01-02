#!/usr/bin/python3
"""Preparar un clon desde una caché local. Ver manual/RECONSTRUIR.md.
Prepare a fresh checkout from a local cache. No network or package installs.
"""
import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

import partir
import pesos
from procedencia import base, repos, sha

# El plan es público. SHA-256 cubre también el orden, los tamaños y las URL.
# Debian snapshot IDs are locators only. Package verification uses SHA-256
# and the signed indices checked again by reconstruir.py.
PLAN = "32ae7525e05498219ebb91b0a04b5b9a8b6a0410b62ba71051d35d38b4b0ea7b"
TABLA = "4ab133d0d92506f994a203c83d5258d47f619427f7bf39c400b7147e761a992a"
FFMPEG = "8155bdaf6640bfcec206d543a152832d1737a225eb64edf7d9e4f912f0f04bac"
LLAMA = "87cb77fd756841d039532370ff466dba10261c6968fccc00f2a8f037ee42c90e"
CANTIDAD = 159

# Un archivo oficial da lugar a varios de la aplicación, siempre con los mismos bytes.
DERIVADOS = {**{k: ("util/pesos.py", pesos.OFICIAL, pesos.convertir) for k in pesos.RECETAS},
             **{k: ("util/partir.py", partir.OFICIAL, partir.partir) for k in partir.PARTES}}


@dataclass(frozen=True)
class Insumo:
    nombre: str
    destino: Path
    cantidad: int
    original: str
    final: str
    url: str
    alternativa: str


def exigir(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def archivo(p):
    t = p.lstat()
    exigir(p.resolve() == p and stat.S_ISREG(t.st_mode) and t.st_nlink == 1
           and t.st_uid == os.getuid() and not t.st_mode & 0o7133,
           "Archivo irregular / Unsafe input: " + p.name)
    return t


def directorio(p):
    t = p.lstat()
    exigir(p.resolve() == p and stat.S_ISDIR(t.st_mode) and t.st_uid == os.getuid()
           and not t.st_mode & 0o7022, "Directorio inseguro / Unsafe directory: " + p.name)


def filas(ruta):
    archivo(ruta)
    for s in ruta.read_text("utf-8").splitlines()[1:]:
        yield s.split("\t")


def plan():
    tabla = base / "terceros/insumos-2.0.tsv"
    archivo(tabla)
    exigir(sha(tabla) == TABLA, "Inventario modificado / Inventory changed")
    aprobados = {k: (int(n), h, ref) for k, n, h, ref in filas(tabla)}
    entradas, usados = {}, set()
    deb = Path("build/debian")

    def agregar(k, destino, url, esperado=None, final=None, indice=False):
        n, h, ref = aprobados.pop(k)
        exigir(esperado is None or h == esperado, k)
        exigir(re.fullmatch(r"[a-f0-9]{64}", h) and 0 < n <= 8 << 30, k)
        exigir(not destino.is_absolute() and ".." not in destino.parts, k)
        segunda = "-"
        if destino.is_relative_to(deb):
            exigir(re.fullmatch(r"[a-f0-9]{40}", ref), k)
            segunda = "https://snapshot.debian.org/file/" + ref
            if indice:
                url, segunda = segunda, url
        entradas[k] = Insumo(k, destino, n, h, final or h, url, segunda)

    def red(nombre, info):
        programa, (k, h), _ = DERIVADOS[nombre]
        n, anotada, _ = aprobados[k]
        exigir(info["sha256_original"] == h == anotada and info["conversion"] == programa, nombre)
        exigir(re.fullmatch(r"https://huggingface\.co/[\w./-]+", info["origen"]), nombre)
        usados.add(k)
        entradas[nombre] = Insumo(nombre, Path("modelos") / nombre, n, h, info["sha256"], info["origen"], "-")

    for rama, repo in repos.items():
        for ext, sufijo in (("InRelease", "InRelease"),
                            ("Packages.xz", "main/binary-amd64/Packages.xz"),
                            ("Sources.xz", "main/source/Sources.xz")):
            k = rama + "." + ext
            agregar(k, deb / k, f"https://deb.debian.org/{repo}/dists/{rama}/{sufijo}", indice=True)
    for k, _, _, _, _, _, h, url in filas(base / "terceros/kit.tsv"):
        agregar(k + ".deb", deb / "debs" / (h + ".deb"), url, h)
    for k, _, _, nombre, n, h, url in filas(base / "terceros/fuentes-kit.tsv"):
        if k in ("zbar", "tesseract"):
            agregar(nombre, deb / "fuentes" / k / nombre, url, h)
            exigir(entradas[nombre].cantidad == int(n), nombre)
    ff = "ffmpeg-8.1.4.tar.xz"
    agregar(ff, Path("terceros") / ff, "https://ffmpeg.org/releases/" + ff, FFMPEG)
    # Debian retira las versiones viejas de su archivo y snapshot las conserva.
    agregar("llama.cpp_1.1.0+dfsg.orig.tar.xz", Path("terceros/llama.cpp_1.1.0+dfsg.orig.tar.xz"),
            "https://snapshot.debian.org/file/3a1a208234f7120e497def811dc1cf1a5ec315c8", LLAMA)
    m = base / "modelos/manifest.json"
    archivo(m)
    modelos = json.loads(m.read_text("utf-8"))
    exigir(set(modelos) == {*DERIVADOS, "preciso-palabras.model", "charla.gguf", "charla-ojos.gguf", "fuerte-ojos.gguf",
                            "yunet.onnx", "sface.onnx",
                            "spa.traineddata", "eng.traineddata"}, "Modelos / Models")
    for nombre, info in modelos.items():
        if nombre in DERIVADOS:
            red(nombre, info)
        else:
            agregar(nombre, Path("modelos") / nombre, info["origen"], info["sha256"])
    for k in usados:
        del aprobados[k]

    todo = [entradas[k] for k in sorted(entradas)]
    exigir(not aprobados and len(todo) == len({p.destino for p in todo}) == CANTIDAD, "Plan incompleto / Incomplete plan")
    lineas = dict.fromkeys(f"{p.original}\t{p.cantidad}\t{p.url}\t{p.alternativa}\n" for p in todo)
    texto = "".join(lineas)
    suma = hashlib.sha256(texto.encode("ascii")).hexdigest()
    exigir(suma == PLAN, "Plan modificado / Plan changed " + suma)
    return todo, texto


def revisar(ruta, h, n=None):
    t = archivo(ruta)
    exigir((n is None or t.st_size == n) and sha(ruta) == h,
           "No coincide / Mismatch: " + ruta.name)


def comprobar(raiz, entradas):
    for p in entradas:
        ruta = raiz / p.destino
        exigir(ruta.resolve() == ruta, p.nombre)
        revisar(ruta, p.final)


def preparar(raiz, entradas):
    # First check every input and destination. Publish only verified files,
    # atomically and without replacing existing paths. A retry rechecks them.
    cache = raiz / "build/insumos"
    for d in (raiz, raiz / "build", cache):
        directorio(d)
    directorios = set()
    pendientes = []
    for p in entradas:
        revisar(cache / p.original, p.original, p.cantidad)
        destino = raiz / p.destino
        padre = raiz
        for parte in p.destino.parts[:-1]:
            padre = padre / parte
            if os.path.lexists(padre):
                directorio(padre)
            else:
                directorios.add(padre)
        if os.path.lexists(destino):
            revisar(destino, p.final)
        else:
            pendientes.append(p)
    for d in sorted(directorios):
        d.mkdir(mode=0o700)
    for p in pendientes:
        destino = raiz / p.destino
        original = cache / p.original
        directorio(destino.parent)
        with tempfile.TemporaryDirectory(dir=destino.parent, prefix=".pfs-") as carpeta:
            tmp = Path(carpeta) / "dato"
            if p.nombre in DERIVADOS:
                DERIVADOS[p.nombre][2](p.nombre, original, tmp)
            else:
                with original.open("rb") as src, tmp.open("xb") as dst:
                    shutil.copyfileobj(src, dst, 1 << 20)
            revisar(tmp, p.final)
            os.link(tmp, destino, follow_symlinks=False)
    comprobar(raiz, entradas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operacion", choices=("plan", "preparar", "comprobar"))
    op = parser.parse_args().operacion
    exigir(__debug__ and sys.platform == "linux" and os.getuid() == os.geteuid() != 0
           and Path.cwd() == base, "Usa la raíz del clon con usuario normal / Run unprivileged from the repository root")
    os.umask(0o077)
    entradas, texto = plan()
    if op == "plan":
        sys.stdout.buffer.write(texto.encode("ascii"))
        return
    if op == "preparar":
        preparar(base, entradas)
    else:
        comprobar(base, entradas)
    print("INSUMOS_OK", len(entradas), sum(p.cantidad for p in entradas), "bytes")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError) as err:
        raise SystemExit(f"ERROR: {err}") from None
