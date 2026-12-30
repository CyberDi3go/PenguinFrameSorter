"""Reempaquetado determinista de los tensores oficiales. Jamás importa torch o pickle."""
from pathlib import Path
import hashlib
import zipfile
import sys

oficial = "40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af"

def extraer(ruta, destino):
    with open(ruta, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != oficial:
            raise ValueError("El archivo de OpenAI no coincide")
        # Solo se extraen los miembros numéricos de esta versión exacta.
        with zipfile.ZipFile(f) as z, open(destino, "xb") as w:
            for n in range(305):
                w.write(z.read(f"ViT-B-32/data/{n}"))
    with open(destino, "rb") as f:
        print(hashlib.file_digest(f, "sha256").hexdigest(), destino)

if __name__ == "__main__":
    extraer(Path(sys.argv[1]), Path("modelos/clip.f16"))
