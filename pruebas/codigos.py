"""Códigos aleatorios generados en RAM. Se comunica solo detección y recuentos."""
from ensayo import *
from PIL import Image,ImageDraw
from reportlab.graphics.barcode import qrencoder,code128
import secrets

def qr(s):
    codigo=qrencoder.QRCode(3,qrencoder.QRErrorCorrectLevel.M)
    codigo.addData(s)
    codigo.make()
    n=codigo.getModuleCount()
    im=Image.new("L",((n+8)*10,)*2,255)
    d=ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            if codigo.isDark(i,j):
                d.rectangle((40+10*j,40+10*i,49+10*j,49+10*i),fill=0)
    return im

def barras(s):
    cod=code128.Code128(s)
    cod.validate()
    cod.encode()
    modulos=cod.decompose()
    x=33
    im=Image.new("L",(670,215),255)
    d=ImageDraw.Draw(im)
    for b in modulos:
        w=3*(ord(b.upper())-64)
        if b.isupper():
            d.rectangle((x,33,x+w-1,183),fill=0)
        x+=w
    assert x<640
    return im

def ejecutar(lanzador):
    with Laboratorio(lanzador) as l:
        marcas=[secrets.token_hex(9).upper(),secrets.token_hex(5).upper()]
        for i,generar in enumerate((qr,barras)):
            generar(marcas[i]).save(l.fotos/(str(i)+".png"))
        antes=mapa(l.fotos)
        out=l.hacer("codigos")
        detectados=out.count(b"CODIGO_DETECTADO\n")
        assert detectados==2 and mapa(l.fotos)==antes
        archivos=[p for p in l.trabajo.rglob("*") if p.is_file()]
        assert len(archivos)==1
        detectados_disco=sum(c.encode(t) in p.read_bytes() or c.encode(t) in out
                for c in marcas for t in ("utf-8","utf-16le","utf-16be","utf-32le","utf-32be") for p in archivos)
        assert not detectados_disco
        print("Detecciones",detectados,"· Elementos protegidos 2 · Coincidencias en catálogo y salida",detectados_disco)
if __name__=="__main__":
    ejecutar(sys.argv[1])
