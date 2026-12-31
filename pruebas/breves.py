#!/usr/bin/python3
"""Cobertura de una escena de medio segundo. No mide precisión general.

Two profiles, the same twelve synthetic clips. The in-app test client has no
reference labels. This separate verifier checks displayed frame changes
against the fixed edit list. The code only reads pinned public test images.
"""
import argparse,ast,os,re
from pathlib import Path
from cortes_fauna import ffmpeg
from ensayo import Laboratorio,mapa,no_acceso
from fauna import casos,esperadas

# Backgrounds 41..52, dogs 33..40, other birds 22..25. Each source used once.
# Stagger positives across the clip, controls at four intermediate positions.
ENTRADAS=(1,7,13,19,25,31,37,43,4,16,28,40)
INSERTOS=tuple(range(33,41))+tuple(range(22,26))


def fotograma(imagen):
    raw=ffmpeg(imagen,["-f","image2pipe","-c:v","mjpeg","-i","pipe:0","-vf",
                       "scale=320:240:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                       "pad=320:240:(ow-iw)/2:(oh-ih)/2:color=0x808080",
                       "-frames:v","1","-pix_fmt","rgb24","-f","rawvideo"])
    assert len(raw)==320*240*3
    return raw


def pelicula(fondo,imagen,k):
    a,b=fotograma(fondo),fotograma(imagen)
    assert 0<k<=44 and a!=b
    salida=ffmpeg(a*k+b*4+a*(44-k),["-f","rawvideo","-pix_fmt","rgb24","-s:v","320x240",
                     "-r","8","-i","pipe:0","-c:v","libx264","-preset","veryfast","-crf","18",
                     "-g","8","-bf","0","-pix_fmt","yuv420p","-f","mp4",
                     "-movflags","frag_keyframe+empty_moov"])
    assert salida[4:8]==b"ftyp" and 1000<len(salida)<2000000
    return salida


def resumen(s,positivos):
    assert "INSTANTES_OK" in s.splitlines()
    (n,m),=re.findall(r"^\['cercanos', ([0-9]{1,2}), ([0-9]{1,3})\]$",s,re.M)
    n,m=int(n),int(m)
    assert 0<=n<=12 and 12<=m<=168
    orden=[]
    vistos=set()
    elegidos=set()
    total=0
    for linea in s.splitlines():
        if not linea.startswith("['vistas',"):
            continue
        assert len(linea)<200 and re.fullmatch(r"\['vistas', \d{1,2}, \d{1,2}, \[[0-9, ]+\], \[[01, ]+\]\]",linea)
        _,i,mejor,cuadros,cambios=ast.literal_eval(linea)
        assert i in range(12) and i not in orden and 0<=mejor<len(cuadros)<=14
        assert cuadros==sorted(set(cuadros)) and cuadros[0]==0 and cuadros[-1]<48
        orden.append(i)
        total+=len(cuadros)
        inicio=ENTRADAS[i]
        insertado=[int(inicio<=j<inicio+4) for j in cuadros]
        # Independent edit timing and actual changes in displayed pixels agree.
        assert cambios==insertado,(i,cuadros,cambios,insertado)
        if any(cambios):
            vistos.add(i)
        if cambios[mejor]:
            elegidos.add(i)
    assert sorted(orden)==list(range(12)) and 12<=total<=m
    cerca=set(orden[:n])
    vp=cerca&positivos
    print("Muestras analizadas",m,"· instantes únicos comprobados",total)
    print("Perros · presentes",len(positivos),"· muestreados",len(positivos&vistos),
          "· mejor instante correcto",len(positivos&elegidos))
    print("Cercanos · aciertos",len(vp),"· con escena visible al abrir",len(vp&elegidos),
          "· falsos positivos",len(cerca-positivos),"· omitidos",len(positivos-vp),flush=True)


def ensayo():
    if (not __debug__ or os.getuid()==0 or os.getpid()!=1
            or len(Path("/proc/net/dev").read_text().splitlines())!=3):
        raise SystemExit("Requiere el laboratorio aislado")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador",type=Path)
    fotos=casos("reserva")
    referencia=esperadas["reserva"]
    assert len(set(INSERTOS)|set(range(41,53)))==24 and not any(referencia[41:53])
    positivos={i for i,n in enumerate(INSERTOS) if referencia[n]==12}
    assert positivos==set(range(8))
    with Laboratorio(parser.parse_args().lanzador.resolve()) as l:
        for i,(n,k) in enumerate(zip(INSERTOS,ENTRADAS,strict=True)):
            (l.fotos/f"{i:03}.dat").write_bytes(pelicula(fotos[41+i],fotos[n],k))
        fuera=l.fotos/"Excluida"
        fuera.mkdir()
        (fuera/"control.jpg").write_bytes(fotos[33])
        antes=mapa(l.base)
        print("12 vídeos sintéticos H.264, 6 s a 8 fps. Escena de 4 fotogramas. Misma reserva de fauna.",flush=True)
        for op in ("breves_base","breves_maximo"):
            with no_acceso([fuera,fuera/"control.jpg",l.trabajo,l.salida]):
                s=l.hacer(op,limite=2400).decode()
            assert mapa(l.base)==antes
            resumen(s,positivos)
    print("BREVES_OK · Exclusión sin actividad, originales intactos, sin catálogo ni copias.")


if __name__=="__main__":
    ensayo()
