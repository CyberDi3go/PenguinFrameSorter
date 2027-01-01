#!/usr/bin/python3
"""Convierte los pesos oficiales al formato ONNX que lee la aplicación.

ES · Solo biblioteca estándar y NumPy. No importa torch, onnx ni safetensors y
nunca ejecuta lo que traiga un archivo de pesos: del formato de PyTorch se
admiten cuatro nombres fijos y lo demás se rechaza. El mismo archivo oficial
produce siempre los mismos bytes.
EN · Standard library and NumPy only. It never runs code found in a weight
file. Four fixed names are accepted from the PyTorch format and anything else
is refused. The same official file always yields the same bytes.
"""
import argparse
import collections
import hashlib
import io
import json
import math
from pathlib import Path
import pickle
import struct
import zipfile

import numpy as np

# Archivos oficiales. La huella identifica la publicación de cada autor.
OFICIALES = {
    "pe-b": ("PE-Core-B16-224.pt", "0a5c220aa083488e0fc9221f766dced8a576b7074662d9b9da923da1e8844fce"),
    "pe-l": ("PE-Core-L14-336.pt", "0cdab5b338cbaa1e7a5dcd1b2fb4c9f4d5df1abd289564658edbab64a650e7e8"),
    "sig-so": ("siglip2-so400m-patch14-384.safetensors", "9f4f4a49f908ef0c979bce8ff5a5c0e88882dc6c5dc4304387cbbd152558e2c2"),
}
FORMA = {
    "pe-b": dict(ancho=768, capas=12, cab=12, cabp=8, par=16, lado=224, tancho=1024, tcapas=24, tcab=16),
    "pe-l": dict(ancho=1024, capas=24, cab=16, cabp=8, par=14, lado=336),
    "sig-so": dict(ancho=1152, capas=27, cab=16, cabp=16, par=14, lado=384),
}
# Archivo de la aplicación: pesos de partida, parte de la red y precisión.
RECETAS = {
    "rapido.onnx": ("pe-b", "imagen", "f16"),
    "rapido-texto.onnx": ("pe-b", "texto", "q8"),
    "rapido-fichas.f16": ("pe-b", "fichas", "f16"),
}
NUMEROS = {"<f4": 1, "|i1": 3, "<i8": 7, "<f2": 10}


def huella(ruta):
    with open(ruta, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


# Lectura -------------------------------------------------------------------
class Lector(pickle.Unpickler):
    """Descripción de tensores de PyTorch. Ningún otro nombre se resuelve."""

    def __init__(self, f, z, raiz):
        super().__init__(f)
        self.z, self.raiz = z, raiz

    def find_class(self, modulo, nombre):
        admitidos = {("collections", "OrderedDict"): collections.OrderedDict,
                     ("torch._utils", "_rebuild_tensor_v2"): self.tensor,
                     ("torch", "FloatStorage"): "<f4", ("torch", "HalfStorage"): "<f2"}
        if (modulo, nombre) not in admitidos:
            raise ValueError("Contenido no admitido en los pesos")
        return admitidos[modulo, nombre]

    def persistent_load(self, ficha):
        clase, tipo, clave, _, n = ficha
        if clase != "storage" or tipo not in ("<f4", "<f2") or not str(clave).isdigit():
            raise ValueError("Almacén no admitido en los pesos")
        return tipo, str(clave), int(n)

    def tensor(self, almacen, salto, medidas, pasos, *_):
        tipo, clave, n = almacen
        seguidos, paso = [], 1
        for m in reversed(medidas):
            seguidos.insert(0, paso)
            paso *= m
        if any(m != 1 and p != s for m, p, s in zip(medidas, pasos, seguidos)) or salto + paso > n:
            raise ValueError("Tensor no contiguo en los pesos")
        return tipo, clave, salto, tuple(medidas)


def abrir(ruta):
    """Devuelve una función que entrega cada matriz oficial en 32 bits."""
    if ruta.suffix == ".safetensors":
        with open(ruta, "rb") as f:
            n, = struct.unpack("<Q", f.read(8))
            if not 2 <= n <= 1 << 24:
                raise ValueError("Cabecera inesperada")
            indice = json.loads(f.read(n))
        datos = np.memmap(ruta, dtype="u1", mode="r", offset=8 + n)

        def leer(k):
            t = indice[k]
            a, b = t["data_offsets"]
            tipo = {"F32": "<f4", "F16": "<f2"}[t["dtype"]]
            return np.frombuffer(datos[a:b].tobytes(), dtype=tipo).reshape(t["shape"]).astype("<f4")
        return leer
    z = zipfile.ZipFile(ruta)
    raiz, = {k.partition("/")[0] for k in z.namelist()}
    indice = Lector(io.BytesIO(z.read(raiz + "/data.pkl")), z, raiz).load()

    def leer(k):
        tipo, clave, salto, medidas = indice[k]
        a = np.frombuffer(z.read(f"{raiz}/data/{clave}"), dtype=tipo)
        return a[salto:salto + math.prod(medidas)].reshape(medidas).astype("<f4")
    return leer


# Escritura -----------------------------------------------------------------
def entero(n):
    n &= (1 << 64) - 1
    s = bytearray()
    while n > 127:
        s.append(n & 127 | 128)
        n >>= 7
    return bytes(s + bytes([n]))


def campo(k, v):
    if isinstance(v, int):
        return entero(k << 3) + entero(v)
    if isinstance(v, str):
        v = v.encode("ascii")
    return entero(k << 3 | 2) + entero(len(v)) + v


def atributo(k, v):
    s = campo(1, k)
    if isinstance(v, float):
        return s + entero(2 << 3 | 5) + struct.pack("<f", v) + campo(20, 1)
    if isinstance(v, int):
        return s + campo(3, v) + campo(20, 2)
    if isinstance(v, str):
        return s + campo(4, v) + campo(20, 3)
    return s + b"".join(campo(8, x) for x in v) + campo(20, 7)


def puerto(nombre, medidas):
    forma = b"".join(campo(1, b"" if m is None else campo(2, m) if isinstance(m, str) else campo(1, m))
                     for m in medidas)
    return campo(1, nombre) + campo(2, campo(1, campo(1, 1) + campo(2, forma)))


class Grafo:
    def __init__(self, tipo):
        self.nodos, self.datos, self.vistos, self.k, self.tipo = [], [], {}, 0, tipo

    def op(self, t, *e, sal=1, fin=None, **a):
        r = [fin] if fin else [f"{t}_{self.k}_{j}" for j in range(sal)]
        nodo = b"".join([*(campo(1, x) for x in e), *(campo(2, x) for x in r),
                         campo(3, f"{t}_{self.k}_0"), campo(4, t),
                         *(campo(5, atributo(k, a[k])) for k in sorted(a))])
        self.nodos.append(nodo)
        self.k += 1
        return r[0] if sal == 1 else r

    def crudo(self, a):
        a = np.ascontiguousarray(a).reshape(np.shape(a))
        tipo = a.dtype.newbyteorder("<").str
        datos = a.astype(tipo).tobytes()
        clave = tipo, a.shape, hashlib.sha256(datos).digest()
        if clave not in self.vistos:
            self.vistos[clave] = nombre = f"p{len(self.datos)}"
            self.datos.append(b"".join(campo(1, int(m)) for m in a.shape)
                              + campo(2, NUMEROS[tipo]) + campo(8, nombre) + campo(9, datos))
        return self.vistos[clave]

    def peso(self, a):
        a = np.asarray(a, "<f4")
        if a.size <= 4096:
            return self.crudo(a)
        if self.tipo == "q8" and a.ndim == 2:
            # Ocho bits por columna. Al abrir la red se pasan una vez a 32 bits.
            e = np.maximum(np.abs(a).max(0), np.float32(1e-9)) / np.float32(127)
            q = np.clip(np.rint(a / e), -127, 127).astype("i1")
            return self.op("Mul", self.op("Cast", self.crudo(q), to=1), self.crudo(e))
        if np.abs(a).max() >= 65000:
            raise ValueError("Peso fuera de intervalo")
        return self.op("Cast", self.crudo(a.astype("<f2")), to=1)

    def ent(self, *v):
        return self.crudo(np.array(v, "<i8"))

    def lineal(self, x, w, b=None):
        """w tiene la forma [entrada, salida]."""
        y = self.op("MatMul", x, self.peso(w))
        return y if b is None else self.op("Add", y, self.peso(b))

    def norma(self, x, w, b):
        return self.op("LayerNormalization", x, self.peso(w), self.peso(b), axis=-1, epsilon=self.eps)

    def atencion(self, q, k, v, d, cab, mas=None):
        a = self.op("MatMul", self.op("Mul", q, self.crudo(np.float32((d // cab) ** -.5))), k)
        if mas is not None:
            a = self.op("Add", a, mas)
        y = self.op("Transpose", self.op("MatMul", self.op("Softmax", a, axis=-1), v), perm=[0, 2, 1, 3])
        return self.op("Reshape", y, self.ent(0, -1, d))

    def propia(self, x, w, b, wo, bo, d, cab, giro=None, mas=None):
        h, w = d // cab, w.T
        wq, wk, wv = w[:, :d], w[:, d:2 * d], w[:, 2 * d:]
        bq, bk, bv = b[:d], b[d:2 * d], b[2 * d:]
        if giro is not None:
            # Las parejas del giro quedan juntas y no hay que reordenar después.
            o = np.concatenate([np.r_[np.arange(0, h, 2), np.arange(1, h, 2)] + i * h for i in range(cab)])
            wq, wk, bq, bk = wq[:, o], wk[:, o], bq[o], bk[o]
        y = self.lineal(x, np.concatenate([wq, wk, wv], 1), np.concatenate([bq, bk, bv]))
        y = self.op("Transpose", self.op("Reshape", y, self.ent(0, -1, 3 * cab, h)), perm=[0, 2, 1, 3])
        q, k, v = self.op("Split", y, self.ent(cab, cab, cab), sal=3, axis=1)
        if giro is not None:
            c, z = giro

            def girar(u):
                a, e = self.op("Split", u, self.ent(h // 2, h // 2), sal=2, axis=-1)
                return self.op("Concat", self.op("Sub", self.op("Mul", a, c), self.op("Mul", e, z)),
                               self.op("Add", self.op("Mul", e, c), self.op("Mul", a, z)), axis=-1)
            q, k = girar(q), girar(k)
        return self.lineal(self.atencion(q, self.op("Transpose", k, perm=[0, 1, 3, 2]), v, d, cab, mas), wo.T, bo)

    def denso(self, x, w1, b1, w2, b2):
        return self.lineal(self.op("Gelu", self.lineal(x, w1.T, b1), approximate=self.curva), w2.T, b2)

    def capa(self, y, p, d, cab, **k):
        y = self.op("Add", y, self.propia(self.norma(y, *p["n1"]), *p["at"], d, cab, **k))
        return self.op("Add", y, self.denso(self.norma(y, *p["n2"]), *p["mlp"]))

    def sonda(self, x, d, cab, g, pre, atencion, salida, norma, mlp):
        """Una consulta aprendida resume todas las teselas de la imagen."""
        h = d // cab
        w, b = g(pre + atencion + "in_proj_weight").T, g(pre + atencion + "in_proj_bias")
        # Suma exacta. El redondeo de una multiplicación de matrices depende del procesador.
        p = g(pre + "probe").reshape(d).astype("f8").tolist()
        q = np.array([math.fsum([*(x * z for x, z in zip(p, col)), e])
                      for col, e in zip(w[:, :d].T.astype("f8").tolist(), b[:d].tolist())], "<f4")
        q = q.reshape(1, cab, 1, h)
        y = self.lineal(x, w[:, d:], b[d:])
        y = self.op("Transpose", self.op("Reshape", y, self.ent(0, -1, 2 * cab, h)), perm=[0, 2, 1, 3])
        k, v = self.op("Split", y, self.ent(cab, cab), sal=2, axis=1)
        y = self.lineal(self.atencion(self.peso(q), self.op("Transpose", k, perm=[0, 1, 3, 2]), v, d, cab),
                        g(pre + atencion + "out_proj.weight").T, g(pre + atencion + "out_proj.bias"))
        n = self.norma(y, g(pre + norma + ".weight"), g(pre + norma + ".bias"))
        z = self.denso(n, *[g(pre + "mlp." + m + "." + t) for m in mlp for t in ("weight", "bias")])
        return self.op("Squeeze", self.op("Add", y, z), self.ent(1))

    def cerrar(self, y, medidas, nota):
        self.op("LpNormalization", y, fin="v", axis=-1, p=2)
        g = b"".join([*(campo(1, n) for n in self.nodos), campo(2, "pfsorter"),
                      *(campo(5, t) for t in self.datos), campo(10, nota),
                      campo(11, puerto("x", medidas)), campo(12, puerto("v", ("n", None)))])
        return (campo(1, 9) + campo(2, "pfsorter") + campo(3, "2") + campo(7, g)
                + campo(8, campo(1, "") + campo(2, 20)))


PAR = ("weight", "bias")


def capa_pe(g, t):
    return dict(n1=[g(t + "ln_1." + k) for k in PAR], n2=[g(t + "ln_2." + k) for k in PAR],
                at=[g(t + "attn." + k) for k in ("in_proj_weight", "in_proj_bias", "out_proj.weight", "out_proj.bias")],
                mlp=[g(t + "mlp." + k) for k in ("c_fc.weight", "c_fc.bias", "c_proj.weight", "c_proj.bias")])


def capa_sig(g, t):
    a = t + "self_attn."
    return dict(n1=[g(t + "layer_norm1." + k) for k in PAR], n2=[g(t + "layer_norm2." + k) for k in PAR],
                at=[*(np.concatenate([g(f"{a}{q}_proj.{k}") for q in "qkv"]) for k in PAR),
                    g(a + "out_proj.weight"), g(a + "out_proj.bias")],
                mlp=[g(t + "mlp." + k) for k in ("fc1.weight", "fc1.bias", "fc2.weight", "fc2.bias")])


def giros(lado, q):
    """Senos y cosenos en doble precisión, iguales en cualquier procesador."""
    f = [1e4 ** -(i / q) for i in range(0, q, 2)]
    filas = [[0.] * q] + [[x * k for k in f] + [y * k for k in f]
                          for y in range(1, lado + 1) for x in range(1, lado + 1)]
    return [np.array([[fn(v) for v in fila] for fila in filas], "<f4")[None, None] for fn in (math.cos, math.sin)]


def imagen(modelo, g, tipo):
    c, s = FORMA[modelo], Grafo(tipo)
    d, lado, par, r = c["ancho"], c["lado"], [c["par"]] * 2, c["lado"] // c["par"]
    pe = modelo.startswith("pe")
    s.eps, s.curva = (1e-5, "none") if pe else (1e-6, "tanh")
    v = "visual." if pe else "vision_model."
    if pe:
        y = s.op("Conv", "x", s.peso(g(v + "conv1.weight")), kernel_shape=par, strides=par)
    else:
        y = s.op("Conv", "x", *[s.peso(g(v + "embeddings.patch_embedding." + k)) for k in PAR],
                 kernel_shape=par, strides=par)
    y = s.op("Transpose", s.op("Reshape", y, s.ent(0, d, -1)), perm=[0, 2, 1])
    giro = None
    if pe:
        # La ficha de clase entra como una columna más, sin depender del lote.
        lote = s.op("Concat", s.op("Shape", "x", start=0, end=1), s.ent(1, d), axis=0)
        y = s.op("Concat", s.op("Expand", s.peso(g(v + "class_embedding").reshape(1, 1, d)), lote), y, axis=1)
        p = g(v + "positional_embedding")
        giro = tuple(s.crudo(a) for a in giros(r, d // c["cab"] // 2))
    else:
        p = g(v + "embeddings.position_embedding.weight")
    if len(p) != r * r + pe:
        raise ValueError("Tamaño de imagen distinto del oficial")
    y = s.op("Add", y, s.peso(p[None]))
    if pe:
        y = s.norma(y, g(v + "ln_pre.weight"), g(v + "ln_pre.bias"))
    for i in range(c["capas"]):
        capa = capa_pe(g, f"{v}transformer.resblocks.{i}.") if pe else capa_sig(g, f"{v}encoder.layers.{i}.")
        y = s.capa(y, capa, d, c["cab"], giro=giro)
    fin = "ln_post" if pe else "post_layernorm"
    y = s.norma(y, g(v + fin + ".weight"), g(v + fin + ".bias"))
    if pe:
        y = s.sonda(y, d, c["cabp"], g, v + "attn_pool.", "attn.", "proj", "layernorm", ("c_fc", "c_proj"))
        y = s.lineal(y, g(v + "proj"))
    else:
        y = s.sonda(y, d, c["cabp"], g, v + "head.", "attention.", "", "layernorm", ("fc1", "fc2"))
    return s.cerrar(y, ("n", 3, lado, lado), f"{OFICIALES[modelo][0]} {lado} {tipo}")


def texto(modelo, g, tipo):
    """La aplicación busca cada palabra en la tabla de fichas y entrega sus filas."""
    c, s, n = FORMA[modelo], Grafo(tipo), 32
    d = c["tancho"]
    s.eps, s.curva = 1e-5, "none"
    t = s.op("Shape", "x", start=1, end=2)
    y = s.op("Add", "x", s.op("Slice", s.crudo(g("positional_embedding")), s.ent(0), t, s.ent(0)))
    mascara = s.crudo(np.triu(np.full((n, n), -1e9, "<f4"), 1))
    mas = s.op("Slice", mascara, s.ent(0, 0), s.op("Concat", t, t, axis=0), s.ent(0, 1))
    for i in range(c["tcapas"]):
        y = s.capa(y, capa_pe(g, f"transformer.resblocks.{i}."), d, c["tcab"], mas=mas)
    y = s.op("Gather", y, s.crudo(np.int64(-1)), axis=1)
    y = s.lineal(s.norma(y, g("ln_final.weight"), g("ln_final.bias")), g("text_projection"))
    return s.cerrar(y, ("n", "t", d), f"{OFICIALES[modelo][0]} texto {tipo}")


def convertir(nombre, ruta, destino):
    """Crea un archivo de la aplicación desde los pesos oficiales ya cotejados."""
    modelo, parte, tipo = RECETAS[nombre]
    if huella(ruta) != OFICIALES[modelo][1]:
        raise ValueError("El archivo oficial no coincide")
    g = abrir(ruta)
    if parte == "fichas":
        datos = g("token_embedding.weight").astype("<f2").tobytes()
    else:
        datos = {"imagen": imagen, "texto": texto}[parte](modelo, g, tipo)
    with open(destino, "xb") as w:
        w.write(datos)
    return hashlib.sha256(datos).hexdigest()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Convertir pesos oficiales / Convert official weights")
    cli.add_argument("nombre", choices=RECETAS)
    cli.add_argument("oficial", type=Path)
    cli.add_argument("destino", type=Path)
    a = cli.parse_args()
    print(convertir(a.nombre, a.oficial, a.destino), a.destino)
