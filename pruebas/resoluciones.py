#!/usr/bin/python3
"""Sensibilidad al tamaño y a la compresión con material de evaluación.

Paired comparison with fixed public inputs. Only the ephemeral test tree
gets derived files. No user paths, media, model updates or web requests.
"""
import argparse
import hashlib
import io
import os
from pathlib import Path
from PIL import Image,ImageOps
from aves import medir
from busqueda_calidad import ensayo
from cotidianas import juegos_reserva

PERFILES=(("png320",320,False),("jpeg320",320,True),("png128",128,False))

def lote(fotos,lado,jpeg):
    assert len(set(fotos))==len(fotos)==70
    reducidas=[]
    tamaños=[]
    for i,b in enumerate(fotos):
        if i==2:
            # Leave the incomplete multipicture source intact. The instrumented
            # clients require this item to remain partial in every single pass.
            assert b"MPF\x00" in b
            reducidas.append(b)
            continue
        with Image.open(io.BytesIO(b),formats=["JPEG","PNG"]) as original:
            assert original.width*original.height<=64_000_000 and getattr(original,"n_frames",1)==1
            # Compare RGB only, without carrying transparency, profiles or
            # metadata across encoders. Make alpha handling explicit for
            # indexed PNGs so conversion does not emit a Pillow path.
            im=ImageOps.exif_transpose(original)
            if im.mode=="P" and "transparency" in im.info:
                im=im.convert("RGBA")
            im=im.convert("RGB")
        largo=max(im.size)
        im.thumbnail((lado,lado),Image.Resampling.LANCZOS,reducing_gap=None)
        assert max(im.size)==min(largo,lado)
        tamaños.append((largo,max(im.size)))
        im.info.clear()
        buf=io.BytesIO()
        if jpeg:
            im.save(buf,format="JPEG",quality=45,subsampling=2)
        else:
            im.save(buf,format="PNG",compress_level=4)
        buf.seek(0)
        with Image.open(buf) as control:
            assert control.format==("JPEG" if jpeg else "PNG")
            assert control.size==im.size and not control.getexif()
            control.load()
            if not jpeg:
                assert control.tobytes()==im.tobytes()
        reducidas.append(buf.getvalue())
    assert len(set(reducidas))==len(reducidas)==70 and len(tamaños)==69
    assert reducidas[2]==fotos[2]
    h=hashlib.sha256()
    for b in reducidas:
        h.update(hashlib.sha256(b).digest())
    print("Lote",h.hexdigest(),flush=True)
    print("Reducidas",sum(a>b for a,b in tamaños),"de 69 · máximo",max(b for _,b in tamaños),
          "· control MPF intacto 1",flush=True)
    return reducidas

def main():
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el laboratorio aislado")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador",type=Path)
    parser.add_argument("--etiquetas",action="store_true")
    args=parser.parse_args()
    fotos=juegos_reserva()
    for nombre,lado,jpeg in PERFILES:
        print("Perfil",nombre,flush=True)
        actuales=lote(fotos,lado,jpeg)
        if args.etiquetas:
            medir(args.lanzador.resolve(),actuales,"juegos_reserva",(4,5,6))
        else:
            ensayo(args.lanzador.resolve(),False,False,True,lote_juegos=actuales)
        print("Fin",nombre,flush=True)
    print("RESOLUCIONES_OK")

if __name__=="__main__":
    main()
