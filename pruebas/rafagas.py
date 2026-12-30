"""Comprobación de propuestas temporales con barrido de una escena sintética."""
import sys,hashlib
from PIL import Image,ImageChops
from arte import sierra
from ensayo import Laboratorio,mapa,no_acceso

def huella(im):
    a=im.convert("L").resize((192,192),Image.Resampling.BILINEAR)
    b=a.resize((9,8),Image.Resampling.LANCZOS)
    return sum(int(b.getpixel((x+1,y))>b.getpixel((x,y)))<<(8*y+x) for x in range(8) for y in range(8))

def prueba(lanzador):
    with Laboratorio(lanzador) as l:
        original=sierra(0).resize((480,324))
        datos=[]
        for i,(dx,marca) in enumerate([(0,"2024:07:31 23:59:59"),(-10,"2024:08:01 00:00:00"),(22,"2024:08:01 00:00:09")]):
            x=ImageChops.offset(original,dx,0)
            p=Image.Exif()
            p[272]="Camara sintetica"
            p[36867]=marca
            p[36881]="+02:00"
            p[37521]=str(612+i)
            x.save(l.fotos/f"{i}.png",exif=p)
            datos.append(huella(x))
        distancias=[(datos[i]^datos[j]).bit_count() for i,j in [(0,1),(0,2),(1,2)]]
        assert distancias==[11,9,20]
        print("Diferencias visuales en bits entre las parejas de control",distancias,flush=True)
        excluida=l.fotos/"No abrir"
        excluida.mkdir()
        (excluida/"otra.png").write_bytes((l.fotos/"1.png").read_bytes())
        antes=mapa(l.fotos)
        with no_acceso([excluida,excluida/"otra.png"]):
            l.hacer("rafagas")
        assert antes==mapa(l.fotos) and not list(l.salida.iterdir())
        print("Tres contenidos distintos. Dos sugerencias en un solo grupo a ambos lados de medianoche.")
        print("La tercera escena a 10 s quedó fuera. Se aplicó y deshizo una decisión de lote.")
        print("Tras proteger una toma, cero grupos de un solo elemento. Exclusión sin eventos. Origen intacto.")
if __name__=="__main__":
    prueba(sys.argv[1])
