"""Comprobación de niveles acromáticos y rotación. Solo genera patrones de laboratorio."""
import math, os, sys, struct, tempfile, subprocess, hashlib
from pathlib import Path
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["PFSORTER_NATIVE"]=os.path.abspath("build")
import decodificar as leer

def contrato(fd):
    """The interface rejects mismatched sizes before changing application buffers."""
    C=leer.C
    f=leer.Ficha()
    ficha=C.sizeof(f)
    limite=3*64*64+128
    datos=C.create_string_buffer(limite)
    f.w=57
    antes=bytes(f),bytes(datos)
    for t,lado,rgb,n,out,tam in (
        (0,64,datos,limite,C.byref(f),ficha-1),(0,64,datos,limite-1,C.byref(f),ficha),
        (0,64,None,0,C.byref(f),ficha),(-1,64,datos,limite,C.byref(f),ficha),
        (0,64,datos,limite,None,ficha),(0,31,datos,limite,C.byref(f),ficha),
        (-1,3073,None,0,C.byref(f),ficha),(math.nan,64,datos,limite,C.byref(f),ficha)):
        assert leer._v(fd,t,lado,rgb,n,out,tam,0,0)==-1
        assert (bytes(f),bytes(datos))==antes
    assert leer._v(fd,-1,64,None,0,C.byref(f),ficha,0,0)==0
    assert (f.w,f.h,f.codigo,f.decodificador)==(480,80,b"hevc",b"hevc")
    assert bytes(datos)==antes[1]
    assert leer._v(fd,0,64,datos,limite,C.byref(f),ficha,0,0)==0
    assert f.sw==64 and f.sh>0 and bytes(datos)!=antes[1]
    print("Contrato de vídeo · ocho rechazos sin cambios, metadatos y vista de 64 píxeles comprobados")

def probar(curva):
    valores=(0.,0.17,0.34,0.52,0.74,0.98)
    y=b"".join(struct.pack("<H",64+round(v*876))*80 for v in valores)*80
    gris=y+struct.pack("<H",512)*(480*80//2)
    num="16" if curva=="smpte2084" else "18"
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        medio=Path(d)/"carta.mp4"
        args=["ffmpeg","-v","error","-nostdin","-filter_threads","1","-f","rawvideo","-video_size","480x80",
              "-pixel_format","yuv420p10le","-framerate","1","-i","pipe:0","-c:v","libx265",
              "-pix_fmt","yuv420p10le","-colorspace","bt2020nc","-color_trc",curva,"-color_primaries","bt2020",
              "-x265-params","pools=none:frame-threads=1:log-level=error:lossless=1:colorprim=bt2020:colormatrix=bt2020nc:transfer="+num,"-tag:v","hvc1","-threads","1",str(medio)]
        subprocess.run(args,input=gris,check=True,timeout=60)
        original=hashlib.sha256(medio.read_bytes()).digest()
        with medio.open("rb") as f:
            contrato(f.fileno())
            im,m=leer.video(f.fileno(),0,480)
        assert hashlib.sha256(medio.read_bytes()).digest()==original
        assert m["hdr"] and im.size==(480,80),(m["hdr"],im.size)
        pix=[im.getpixel((40+i*80,40)) for i in range(len(valores))]
        assert all(max(v)-min(v)<=4 for v in pix)
        medidas=[round(sum(p)/3) for p in pix]
        assert all(a<b for a,b in zip(medidas,medidas[1:]))
        assert medidas[0]<=4 and medidas[-1]>=235
        if curva=="smpte2084":
            assert 173<=medidas[3]<=210
        else:
            assert 132<=medidas[3]<=195
        print(curva,"· grises de la vista SDR",medidas,"· patrón original sin cambios")
        girado=Path(d)/"giro.mp4"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-display_rotation:v:0","90","-i",str(medio),"-map","0:v:0","-c","copy",
                        str(girado)],check=True,timeout=50)
        with girado.open("rb") as f:
            ver,datos=leer.video(f.fileno(),0,480)
        assert abs(datos["orientacion"])==90 and ver.size==(80,480),(datos["orientacion"],ver.size)
        assert ver.getpixel((40,40))[0]>=235 and ver.getpixel((40,440))[0]<=4
        print("Giro visual de 90 grados confirmado con el orden de los extremos de la carta")

def fechas():
    for s in ("2009:02:29 00:01:15","2010-03-01T04:05:06+18:00","2010-03-01T04:05:06-01:99",
              "2010-03-01T04:05:06+1401","2010-03-01T24:05:06Z","sin fecha"):
        assert not leer.fecha(s)
    assert leer.fecha("2008:02:29 10:11:12.12345-0330")=="2008-02-29T10:11:12.12345-0330"
    assert leer.fecha("2010-03-01T04:05:06+14:00")=="2010-03-01T04:05:06+14:00"
    print("Fechas, fracciones, bisiesto y zona horaria · 8 controles superados")

if __name__=="__main__":
    fechas()
    for c in ("smpte2084","arib-std-b67"):
        probar(c)
