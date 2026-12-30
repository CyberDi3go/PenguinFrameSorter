#!/usr/bin/python3
"""Contrast rules, privacy monotonicity and anchor ordering, without external images.
Controles de funcionamiento. Los ejemplos no miden aciertos en bibliotecas reales.
"""
import os
import sys
from pathlib import Path
from unittest.mock import patch
from PIL import Image

if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["PFSORTER_NATIVE"]=os.path.abspath("build")
import medios as m
from conceptos import ANCLAS,PANTALLAS,RAZONES

def contrastar(software,hardware,juego,ajeno,*,duda=False,anterior=.22,**meta):
    datos={4:software,5:hardware,6:juego,0:ajeno}
    v=m.np.array([datos[k] for k,ps in PANTALLAS for _ in ps],dtype="f")
    r={}
    base={k:.22 for k in ANCLAS}
    base[6]=anterior
    assert m.tecnologia(v,base,.21,meta,r)==duda
    assert set(r)<={4,5,6}
    return {k for k in r if r[k]>=.68}

def proteger():
    class Modelo:
        def imagen(self,imagen):
            return m.np.ones(2)
    modelo={"clip":Modelo(),"anclas":None}
    im=Image.new("RGB",(196,120),"#555555")
    def perfil(vector,anclas,meta,adicional):
        adicional.update({5:.96})
        return {4:[.49,1],5:[.1,1],7:[.08,1],11:[.03,1]}
    with patch.object(m,"contextual",side_effect=perfil):
        for informe in ((True,False,False),(False,True,False),(False,False,True)):
            with patch.object(m,"revisar",return_value=informe):
                r,_,privado,ocr=m.puntuar(modelo,im,{},True)
                assert privado and ocr and r[5]==[.96,11]
                if informe[-1]:
                    assert r[4]==[.72,4]
        with patch.object(m,"trama_interfaz",return_value=(True,False)), \
                patch.object(m,"revisar",return_value=(False,False,False)):
            r,_,privado,ocr=m.puntuar(modelo,im,{},True)
            assert privado and ocr and r[4]==[.49,9] and r[5]==[.96,11]
        assert m.puntuar(modelo,im,{},False)[2]

def probar():
    assert 11 in RAZONES and {k for k,_ in PANTALLAS}=={0,4,5,6}
    assert contrastar(.29,.26,.23,.21,duda=True)=={4}
    assert contrastar(.22,.31,.29,.26)=={5}
    assert contrastar(.22,.29,.31,.24)=={6}
    assert contrastar(.31,.24,.31,.20)=={4,6}
    assert contrastar(.31,.24,.31,.20,codec="video")=={6}
    assert not contrastar(.31,.24,.23,.20,duda=True,dispositivo="camara")
    assert not contrastar(.30,.30,.23,.20,duda=True)
    assert not contrastar(.28,.29,.32,.34)
    assert not contrastar(.23,.24,.25,.19)
    assert contrastar(.24,.32,.25,.22,duda=True)=={5}
    assert contrastar(.24,.32,.27,.22)=={5}
    assert contrastar(.24,.32,.25,.22,anterior=.29)=={5}
    assert not contrastar(.25,.32,.25,.325)
    proteger()
    with Path("build/anclas.f32").open("rb") as f:
        a=m.cargar_anclas(f)
    c=a.copy()
    c[m.FIN_FAUNA:]=c[m.FIN_FAUNA:][::-1].copy()
    for vector in a:
        x,y={},{}
        p,q=m.contextual(vector,a,{},x),m.contextual(vector,c,{},y)
        assert p==m.contextual(vector,a,{}) and set(p)==set(q)
        assert all(p[k]==q[k] for k in p if k!=6)
        if p[6]!=q[6]:
            assert min(p[6],q[6])==[.55,11] and max(p[6],q[6])[0]>.55
        assert set(x)|set(y)<={4,5,6}
    print("TECNOLOGIA_OK · 13 escenarios, 5 controles de privacidad y",len(a),"vectores. Solo juego admite moderación.")

if __name__=="__main__":
    probar()
