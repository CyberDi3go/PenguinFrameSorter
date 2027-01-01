"""Guía de uso que acompaña a la aplicación instalada.

The rest of the documentation stays in the repository. One guide, in Spanish
and English, ships with the app.
"""
GUIA="USO.md"


def manuales(base):
    ruta=base/"manual"/GUIA
    if ruta.resolve()!=ruta or not ruta.is_file() or not 1<=ruta.stat().st_size<=65536:
        raise ValueError("Guía de uso irregular")
    yield "GUIA.md",ruta.read_text("utf-8")
