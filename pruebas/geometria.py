"""Regresión de señales geométricas sin modelos ni medio externo."""
import os, random, sys
from pathlib import Path
from unittest.mock import patch
from PIL import Image,ImageDraw

if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["PFSORTER_NATIVE"]=os.path.abspath("build")
import medios


def cuadricula(w,h):
    im=Image.new("RGB",(w,h),"#f2f4f6")
    d=ImageDraw.Draw(im)
    for x in range(10,w,max(w//9,8)):
        d.line((x,0,x,h),fill="#404044")
    for y in range(10,h,max(h//7,8)):
        d.line((0,y,w,y),fill="#4b4d4e")
    return im


def probar():
    for tam in ((2,2),(95,200),(280,91),(1,1536)):
        assert medios.trama_interfaz(cuadricula(*tam))==(False,False)
    for tam in ((157,187),(642,318),(415,825),(1536,1536)):
        assert medios.trama_interfaz(cuadricula(*tam))[0]
    im=cuadricula(512,333)
    antes=im.tobytes()
    for k in ("dispositivo","codec"):
        datos={4:[.5,1]}
        assert medios.corroborar_interfaz(im,{k:"control"},datos) is False
        assert datos=={4:[.5,1]}
    for otro in ({5:[.35,1]},{7:[.45,3]}):
        datos={4:[.51,1],**otro}
        assert medios.corroborar_interfaz(im,{},datos) is False
        assert datos=={4:[.51,1],**otro}
    # The helper only runs before user corrections, on machine suggestions.
    for original in ({},{4:[0.,1]},{4:[.14,1]},{4:[.68,1]},{4:[.92,1]}):
        datos={k:v[:] for k,v in original.items()}
        assert medios.corroborar_interfaz(im,{},datos) is False
        assert datos==original
    for muestra,esperado in ((.22,.31),(.39,.39),(.4,.4),(.50,.50)):
        datos={4:[muestra,1],11:[.95,3]}
        assert medios.corroborar_interfaz(im,{},datos) is True
        assert datos=={4:[esperado,9],11:[.95,3]}
    for valor in range(101):
        datos={4:[valor/100,1],11:[.95,3]}
        marca=medios.corroborar_interfaz(im,{},datos)
        assert marca is (15<=valor<68)
        assert datos[4][0]>=valor/100 and datos[11]==[.95,3]
        assert (datos[4][1]==9)==marca
        for umbral in range(32,97):
            assert (datos[4][0]>=umbral/100)==(valor/100>=umbral/100)
    # This unit test supplies a weak score and no readable text. The
    # isolated full-stack tests exercise the actual model and OCR.
    class Control:
        def imagen(self,imagen):
            return medios.np.ones(2)
    with patch.object(medios,"contextual",side_effect=lambda *_:{4:[.21,1],11:[0,1]}), \
            patch.object(medios,"revisar",return_value=(False,False,False)):
        modelo={"clip":Control(),"anclas":None}
        datos,_,privado,ocr=medios.puntuar(modelo,im,{},True)
        assert privado is True and ocr and datos[4]==[.31,9]
        _,_,privado,_=medios.puntuar(modelo,im,{"dispositivo":"prueba"},True)
        assert privado is False
    assert im.tobytes()==antes
    # Uniform or noisy fields with no user interface cannot corroborate a score.
    for plano in (Image.new("RGB",im.size,"#efefef"),
                  Image.frombytes("RGB",im.size,random.Random(9517).randbytes(im.width*im.height*3))):
        assert medios.trama_interfaz(plano)==(False,False)
        datos={4:[.49,1]}
        assert medios.corroborar_interfaz(plano,{},datos) is False
        assert datos=={4:[.49,1]}
    print("GEOMETRIA_OK · 8 dimensiones, 2 controles sin estructura, 101 valores y 65 umbrales.")
    print("6.565 decisiones de aceptación idénticas. Pista débil protegida sin texto legible.")
    print("Se conserva la prioridad de dispositivo, vídeo, equipo y documento. Datos sintéticos sin inferencia.")


if __name__=="__main__":
    probar()
