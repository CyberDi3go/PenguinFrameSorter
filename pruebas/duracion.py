#!/usr/bin/python3
"""Vídeo H.264 sintético de tres horas, sin audio ni datos personales.

Each of the three colors is a repeated synthetic clip. Real frame count and
duration exercise seeking and full copies, not representative visual diversity.
"""
import json,os,subprocess,sys,tempfile
from pathlib import Path
from ensayo import Laboratorio,mapa

def generar(carpeta):
    with tempfile.TemporaryDirectory(dir=carpeta) as td:
        tmp=Path(td)
        def ff(*args):
            subprocess.run(["/usr/bin/ffmpeg","-v","error","-nostdin","-n",*args],
                cwd=tmp,stdin=subprocess.DEVNULL,timeout=240,check=True)
        for i,k in enumerate(("red","lime","blue")):
            ff("-f","lavfi","-i",f"color={k}:size=1920x1080:rate=25:duration=4","-an",
               "-c:v","libx264","-threads","1","-preset","ultrafast","-pix_fmt","yuv420p",
               "-g","25","-bf","0",str(i)+".mp4")
            ff("-protocol_whitelist","file","-stream_loop","899","-i",str(i)+".mp4",
               "-map","0:v:0","-c","copy","h"+str(i)+".mp4")
        (tmp/"lista.txt").write_text("file h0.mp4\nfile h1.mp4\nfile h2.mp4\n")
        ff("-protocol_whitelist","file","-f","concat","-safe","1","-i","lista.txt",
           "-map","0:v:0","-c","copy","-metadata","creation_time=2021-08-03T22:15:29Z",
           "-movflags","+faststart","horas.MP4")
        f=carpeta/"horas.MP4"
        (tmp/"horas.MP4").rename(f)
    z=json.loads(subprocess.check_output(["/usr/bin/ffprobe","-v","error","-protocol_whitelist","file",
      "-show_entries","stream=codec_name,duration,width,height,nb_frames,avg_frame_rate","-of","json",f],timeout=45))
    a,=z["streams"]
    assert a["codec_name"]=="h264" and a["width"]==1920 and a["height"]==1080
    assert a["avg_frame_rate"]=="25/1" and int(a["nb_frames"])==270000 and float(a["duration"])==10800
    print("H.264, 1920 × 1080, 25 fps, 270.000 cuadros, 10.800 s y",f.stat().st_size,"bytes.",flush=True)
    os.utime(f,ns=(1234567890987654321,1534567890123456789))
    return f

def ensayo(lanzador):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Trabaja en un recinto de pruebas aislado.")
    with Laboratorio(lanzador) as l:
        v=os.statvfs(l.base)
        assert v.f_bavail*v.f_frsize>2<<30
        src=generar(l.fotos)
        previo=mapa(l.fotos)
        resultado=l.hacer("duracion",limite=1300)
        assert b"DURACION_OK" in resultado
        for linea in resultado.splitlines():
            if linea.startswith(b"['duracion'"):
                print(linea.decode("ascii"))
        dst,=l.salida.rglob(src.name)
        assert not dst.is_symlink() and dst.stat().st_nlink==1 and not dst.samefile(src)
        info=mapa(dst.parent)[dst.name]
        assert info[-1]==previo[src.name][-1] and src.stat().st_mtime_ns==dst.stat().st_mtime_ns
        flags=os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME
        with os.fdopen(os.open(src,flags),"rb") as a,os.fdopen(os.open(dst,flags),"rb") as b:
            while parte:=a.read(1<<20):
                assert b.read(len(parte))==parte
            assert not b.read(1)
        assert previo==mapa(l.fotos)
        print("Origen intacto. Copia privada tras autorización, mtime, suma y todos los bytes verificados.")
        print("Tres colores sintéticos repetidos. Prueba de duración y acceso temporal, sin medir exactitud semántica.")

if __name__=="__main__":
    ensayo(sys.argv[1])
