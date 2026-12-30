#!/usr/bin/python3
"""Cortes de vídeo a partir de escenas CC0 del grupo de reserva.

Use an isolated, unprivileged lab with the existing offline fixture cache.
These are synthetic video variants of held-out photos. They do not measure
real-world video accuracy. The program and the source kit ship no footage.
"""
from pathlib import Path
import argparse,hashlib,os,re,subprocess
from ensayo import Laboratorio,mapa
from fauna import casos,esperadas

# Each source photo is used once. Fixed before measuring, anonymous paths.
# Las tres escenas duran dos segundos cada una. El último vídeo es un control.
TRIOS=((41,0,42),(43,44,1),(2,45,46),(47,33,48),
       (49,50,34),(35,51,52),(53,10,11),(12,13,24),
       (14,15,3),(16,4,17),(18,19,36),(20,37,21),
       (5,22,38),(39,23,6),(7,40,8),(55,56,54))
VERDAD={12:{3,4,5,10,11,12,13,14},13:{0,1,2,8,9,12,13,14},
        14:{6,7,8,9,10,11,12,13}}

def ffmpeg(entrada,opciones):
    orden=["/usr/bin/ffmpeg","-v","error","-nostdin","-filter_threads","1",
           "-threads","1","-protocol_whitelist","pipe",*opciones,
           "-an","-map_metadata","-1","-threads","1","pipe:1"]
    return subprocess.run(orden,input=entrada,env=dict(PATH="/usr/bin",LC_ALL="C",HOME="/inexistente"),
                          capture_output=True,check=True,timeout=60).stdout

def clip(fotos,indices,w,h):
    cuadros=[]
    for i in indices:
        # Keep aspect ratio and use a neutral matte outside the source.
        ajuste=(f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x808080")
        raw=ffmpeg(fotos[i],["-f","image2pipe","-c:v","mjpeg","-i","pipe:0","-vf",ajuste,
                            "-frames:v","1","-pix_fmt","rgb24","-f","rawvideo"])
        assert len(raw)==w*h*3
        cuadros.append(raw*8)
    salida=ffmpeg(b"".join(cuadros),["-f","rawvideo","-pix_fmt","rgb24","-s:v",f"{w}x{h}",
                      "-r","4","-i","pipe:0","-c:v","libx264","-preset","veryfast","-crf","23",
                      "-g","8","-bf","0","-pix_fmt","yuv420p","-f","mp4",
                      "-movflags","frag_keyframe+empty_moov"])
    assert salida[4:8]==b"ftyp" and 1000<len(salida)<2000000
    return salida

def ensayo(lanzador):
    fotos=casos("reserva")
    assert len({i for trio in TRIOS for i in trio})==48
    for k,esperadas_k in VERDAD.items():
        assert esperadas_k=={i for i,t in enumerate(TRIOS) if k in [esperadas["reserva"][j] for j in t]}
    with Laboratorio(lanzador) as l:
        for i,trio in enumerate(TRIOS):
            w,h=((176,144),(320,240),(640,360),(360,640))[i%4]
            datos=clip(fotos,trio,w,h)
            n=hashlib.sha256(("foto"+str(i)).encode()).hexdigest()[:16]
            with (l.fotos/n).open("xb") as f:
                assert f.write(datos)==len(datos)
        antes=mapa(l.fotos)
        texto=l.hacer("cortes_fauna",limite=1440).decode()
        assert "ESCENAS_MEDIDAS" in texto.splitlines()
        assert mapa(l.fotos)==antes and not list(l.salida.iterdir())
        assert "['escenas', 16, 'privadas', 16, 'identidades', 0]" in texto.splitlines()
        print("16 vídeos de seis segundos a partir de 48 fotos CC0 ya reservadas.")
        print("H.264 sin audio · 176×144, 320×240, 640×360 y 360×640 · cuatro de cada tamaño.")
        print("16 protegidos. Sin identidades ni exportación.")
        m,=re.findall(r"^\['muestras', ([0-9]{2,3}), 'tramos', 48\]$",texto,re.M)
        assert 48<=int(m)<=16*32
        print("Fotogramas evaluados",m,"· 48/48 tramos muestreados")
        (a,b),=re.findall(r"^\['accesos', 16, 'con_muestra', (\d{1,2}), 'desde_segunda_escena', (\d{1,2})\]$",texto,re.M)
        assert 0<int(b)<=int(a)<=16
        print("16/16 vistas idénticas a la consulta por tiempo. Con muestra del tema",a,"· desde la segunda escena",b)
        print("16 solicitudes sin revelar y 64 selecciones inválidas rechazadas.")
        for etiqueta in ("clase","filtro"):
            for k in VERDAD:
                fila,=[s for s in texto.splitlines()
                       if re.fullmatch(r"\['"+etiqueta+"', "+str(k)+r"(?:, [0-9]{1,2}){5}\]",s)]
                print(fila)
        print("CORTES_FAUNA_OK · 16/16 orígenes intactos. Variantes sintéticas, sin extrapolar a vídeos reales.")

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el laboratorio aislado")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lanzador",type=Path)
    ensayo(parser.parse_args().lanzador)
