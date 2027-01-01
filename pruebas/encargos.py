"""Búsqueda por lo que se ve, lo que pone o la fecha, y el asistente con las redes reales.

Synthetic images only. Originals keep their bytes, dates and access times.
"""
import io,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
from arte import escena,guacamayo
from ensayo import Laboratorio,mapa

def papel():
    im=Image.new("RGB",(900,1100),"#fbfaf5")
    d=ImageDraw.Draw(im)
    f=lambda n:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",n)
    d.text((80,90),"GARANTÍA",fill="#222",font=f(70))
    for i,s in enumerate(("Lavadora modelo de ensayo","Dos años desde la compra","Conserve este documento","Tienda ficticia de pruebas")):
        d.text((80,240+80*i),s,fill="#333",font=f(38))
    return im

def final_con_loro(ruta):
    """Un vídeo de paisajes en el que el ave solo sale en el último tramo."""
    trozos=[escena("paisaje",91)]*6+[guacamayo(1)]*4
    datos=b"".join(im.convert("RGB").resize((640,480)).tobytes() for im in trozos)
    subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","640x480","-r","1","-i","pipe:0",
                    "-c:v","mpeg4","-q:v","3","-r","10",str(ruta)],input=datos,check=True)

def run(lanzador):
    with Laboratorio(lanzador) as l:
        for i in range(2):
            guacamayo(i).save(l.fotos/f"guacamayo-{i}.png")
        papel().save(l.fotos/"papel.png")
        ex=Image.Exif()
        ex[0x8769]={0x9003:"2019:07:14 12:00:00"}
        ex[306]="2019:07:14 12:00:00"
        escena("paisaje",97).convert("RGB").save(l.fotos/"fechada.jpg",exif=ex)
        escena("monitor",110).save(l.fotos/"monitor.png")
        final_con_loro(l.fotos/"final.mp4")
        previo=mapa(l.fotos)
        s=l.hacer("encargos",limite=900)
        assert b"ENCARGOS_BIEN" in s
        assert b"ENCARGOS_REABIERTOS" in l.hacer("encargos_volver",limite=440)
        assert previo==mapa(l.fotos)
        # Ni las palabras leídas ni las pedidas quedan en el catálogo.
        todo=b"".join(p.read_bytes() for p in l.trabajo.rglob("*") if p.is_file()).lower()
        assert not any(x in todo for x in (b"lavadora","garantía".encode(),b"garantia",b"un loro"))
        print("ENCARGOS_OK")

if __name__=="__main__":
    run(sys.argv[1])
