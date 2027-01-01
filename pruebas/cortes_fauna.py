#!/usr/bin/python3
"""Vídeos sintéticos a partir de fotos públicas CC0, solo en el laboratorio."""
import subprocess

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
