"""G · Estabilidad ante recortes, compresión y orientación en la misma reserva."""
from pathlib import Path
import ast,sys,os
from PIL import Image,ImageOps
from reserva import escena_prueba
from calidad import Laboratorio,etiqueta,mapa

def generar(tipo,im,p):
    if tipo=="recorte":
        x,y=im.width//10,im.height//10
        im.crop((x,y,im.width-x,im.height-y)).save(p)
    elif tipo=="pequeña":
        im.resize((320,216),Image.Resampling.LANCZOS).save(p)
    elif tipo=="jpeg":
        im.save(p,"JPEG",quality=50,optimize=False,subsampling=2)
    elif tipo=="orientación":
        ex=Image.Exif()
        ex[274]=6
        im.transpose(Image.Transpose.ROTATE_90).save(p,"JPEG",quality=91,exif=ex,subsampling=0)
        with Image.open(p) as a:
            assert a.getexif()[274]==6 and a.size==(im.height,im.width)
            assert ImageOps.exif_transpose(a).size==im.size
    else:
        raise ValueError(tipo)

def ensayo(lanzador):
    assert __debug__ and os.getuid()!=0 and os.getpid()==1
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    print("Las mismas 16 escenas de reserva, sin referencias ni ajuste. Cuatro presentaciones adicionales.",flush=True)
    for tipo in ("recorte","pequeña","jpeg","orientación"):
        with Laboratorio(lanzador) as l:
            for i in range(16):
                generar(tipo,escena_prueba(i),l.fotos/etiqueta(i))
            antes=mapa(l.fotos)
            salida=l.hacer("evaluar",limite=720)
            assert mapa(l.fotos)==antes
            filas=[]
            for fila in salida.splitlines():
                if fila.startswith(b"['etiqueta', "):
                    valores=ast.literal_eval(fila.decode("ascii"))
                    assert len(valores)==9 and valores[2]==16
                    filas.append(valores)
            assert {r[1] for r in filas}==set(range(1,15))-{2,3} and len(filas)==12
            print("Variante",tipo,"· 16/16 fuentes intactas, documento protegido. Categoría VP FP FN y % pendiente.",flush=True)
            for _,k,n,vp,fp,fn,_,_,pendientes in filas:
                print(k,vp,fp,fn,pendientes)
            vp,fp,fn=(sum(r[k] for r in filas) for k in (3,4,5))
            print("Totales multietiqueta",tipo,"VP",vp,"FP",fp,"FN",fn,flush=True)
    print("VARIANTES_OK · 64/64 fuentes intactas. Las variantes no son 64 escenas independientes.")
if __name__=="__main__":
    ensayo(sys.argv[1])
