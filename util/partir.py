#!/usr/bin/python3
"""Reparte un modelo GGUF en varios archivos, con el formato de partes de llama.cpp.

ES · Un archivo de 7 GB no cabe en memoria al instalar el paquete, así que va en
partes de menos de 2 GB. Los números del modelo se copian byte a byte y cada parte
se vuelve a leer y se compara con el original. No se ejecuta nada del modelo y el
mismo archivo oficial produce siempre los mismos bytes.
EN · A 7 GB file does not fit in memory while installing the package, so it is
split into parts under 2 GB. The model's numbers are copied byte by byte, and each
part is read back and compared with the original. Nothing from the model is
executed, and the same official file always yields the same bytes.
"""
import hashlib
import os
from pathlib import Path
import struct
import sys

# Archivo oficial. La huella identifica la publicación de su autor.
OFICIAL = ("gemma-4-12b-it-qat-q4_0.gguf", "93567e57a8fe10b23569b9d9ec38cd005deedf71e29477c421a4b83f418a538b")
PARTES = [f"fuerte-{i + 1:05}-of-00004.gguf" for i in range(4)]
TOPE = 1_850_000_000
BLOQUE = 1 << 22
ANCHOS = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}


def leer(f, forma):
    return struct.unpack("<" + forma, f.read(struct.calcsize("<" + forma)))


def saltar(f, tipo):
    """Pasa por encima de un valor de la cabecera sin interpretarlo."""
    if tipo == 9:
        tipo, n = leer(f, "IQ")
    else:
        n = 1
    if tipo in ANCHOS:
        f.seek(ANCHOS[tipo] * n, 1)
    elif tipo == 8:
        for _ in range(n):
            f.seek(leer(f, "Q")[0], 1)
    else:
        raise ValueError("Valor no admitido")


def lleno(n):
    return (n + 31) // 32 * 32


def indice(f):
    """(cuántos datos, sus bytes sin tocar, [(nombre, forma, inicio, largo)])"""
    magia, version, n, kv = leer(f, "4sIQQ")
    if magia != b"GGUF" or version != 3:
        raise ValueError("No es un GGUF de la versión 3")
    desde, claves = f.tell(), set()
    for _ in range(kv):
        claves.add(f.read(leer(f, "Q")[0]))
        saltar(f, leer(f, "I")[0])
    hasta = f.tell()
    f.seek(desde)
    datos = f.read(hasta - desde)
    if b"general.alignment" in claves:
        raise ValueError("Alineación no admitida")
    fichas = []
    for _ in range(n):
        nombre = f.read(leer(f, "Q")[0])
        ejes, = leer(f, "I")
        fichas.append((nombre, struct.pack("<I", ejes) + f.read(8 * ejes + 4), leer(f, "Q")[0]))
    base = lleno(f.tell())
    fichas.sort(key=lambda x: x[2])
    fin = [x[2] for x in fichas[1:]] + [f.seek(0, 2) - base]
    return kv, datos, [(a, b, base + c, e - c) for (a, b, c), e in zip(fichas, fin)]


def copiar(f, inicio, largo, salida=None):
    f.seek(inicio)
    h = hashlib.sha256()
    while largo:
        b = f.read(min(BLOQUE, largo))
        if not b:
            raise ValueError("Archivo incompleto")
        h.update(b)
        if salida:
            salida.write(b)
        largo -= len(b)
    return h.digest()


def dato(clave, tipo, forma, valor):
    return struct.pack("<Q", len(clave)) + clave + struct.pack("<I" + forma, tipo, valor)


def partir(nombre_parte, original, destino):
    numero = PARTES.index(nombre_parte)
    with open(original, "rb") as f:
        kv, datos, fichas = indice(f)
        lotes, ocupa = [[]], 0
        for t in fichas:
            if ocupa + t[3] > TOPE:
                lotes.append([])
                ocupa = 0
            lotes[-1].append(t)
            ocupa += t[3]
        lote, sumas = lotes[numero], []
        with open(destino, "xb") as g:
            # La primera parte lleva todos los datos del modelo. Las demás, solo su número.
            g.write(struct.pack("<4sIQQ", b"GGUF", 3, len(lote), 3 + (0 if numero else kv)))
            g.write((b"" if numero else datos) + dato(b"split.no", 2, "H", numero)
                    + dato(b"split.count", 2, "H", len(lotes)) + dato(b"split.tensors.count", 5, "i", len(fichas)))
            sitio = 0
            for nombre, forma, _, largo in lote:
                g.write(struct.pack("<Q", len(nombre)) + nombre + forma + struct.pack("<Q", sitio))
                sitio += lleno(largo)
            g.write(bytes(-g.tell() % 32))
            for _, _, inicio, largo in lote:
                sumas.append(copiar(f, inicio, largo, g))
                g.write(bytes(-g.tell() % 32))
            g.flush()
            os.fsync(g.fileno())
    with open(destino, "rb") as g:
        _, _, escritas = indice(g)
        if ([t[:2] for t in escritas] != [t[:2] for t in lote]
                or [copiar(g, t[2], o[3]) for t, o in zip(escritas, lote)] != sumas):
            raise ValueError("La parte no es igual al original")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("util/partir.py original.gguf carpeta")
    for archivo in PARTES:
        partir(archivo, sys.argv[1], Path(sys.argv[2]) / archivo)
        print(archivo)
