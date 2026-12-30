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

def contraste_dispositivo():
    def procesar(extra=.32,*,camara=True,juego=.22,valor=.44,codec=False,captura=.268):
        datos={4:captura,5:.22,6:juego,0:.21}
        v=[datos[k] for k,ps in m.INTERFACES for _ in ps]
        v.extend(extra for k,ps in m.DISPOSITIVOS for _ in ps)
        original={k:.22 for k in ANCLAS}
        señales={4:[.73,1],6:[valor,1]}
        adicional={}
        m.tecnologia(m.np.array(v,dtype="f"),original,.21,
                     dict(dispositivo=camara,codec=codec),adicional,señales)
        return señales,adicional
    z,d=procesar()
    assert z[4]==[.55,11] and z[6]==[.30,11] and d[5]>=.68
    assert procesar(extra=.23)[0][4]==[.73,1]
    assert procesar(camara=False)[0][4]==[.73,1]
    assert procesar(codec=True)[0]=={4:[.73,1],6:[.44,1]}
    assert procesar(valor=.68)[0][6]==[.68,1]
    assert procesar(juego=.255)[0][6]==[.44,1]
    assert procesar(extra=.251,captura=.251)[0][6]==[.44,1]
    assert procesar(extra=.28,captura=.27)[0][4]==[.73,1]

def consulta(a):
    prev=a.copy()
    # Generic aliases alone may use the supplemental anchors. A description
    # or other topic must go through unchanged, in either language.
    for termino in ("dog","cat","video game menu","dog next to computer","phone screen","red computer hardware",
                    "screenshots of a website","electronic devices in a shop","video game controller","a red gamepad"):
        v=a[0]
        assert m.orientar_consulta(termino,v,a) is v
    for termino in ("computer equipment","screenshots","computer hardware","electronic devices"):
        v=m.orientar_consulta(termino,a[0],a)
        assert v.shape==(512,) and abs(float(v@v)-1)<1.e-4
        assert not m.np.array_equal(v,a[0])
        assert m.np.array_equal(v,m.orientar_consulta(termino,a[0],a))
    # Verify the prompt slices independently through one label per row.
    generales=m.np.array([k for k,g in ANCLAS.items() for _ in g])
    pantallas=m.np.array([k for k,g in PANTALLAS for _ in g])
    def centro(b,ids,k):
        return m.norma(b[ids==k].mean(axis=0))
    def completo(k):
        return m.norma(centro(a[:m.N_TEMAS],generales,k)+centro(a[m.FIN_FAUNA:],pantallas,k))
    resultado=centro(a[m.FIN_FAUNA:],pantallas,6)
    resultado=m.norma(m.norma(resultado-.20*completo(5))-.10*completo(4))
    for termino in ("video game","video games","videogame","videogames","gameplay",
                    "computer game","computer games"):
        v=m.orientar_consulta(termino,a[0],a)
        assert v.shape==(512,) and abs(float(v@v)-1)<1.e-4 and m.np.allclose(v,resultado)
    assert m.np.array_equal(prev,a)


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
    contraste_dispositivo()
    with Path("build/anclas.f32").open("rb") as f:
        a=m.cargar_anclas(f)
    consulta(a)
    c=a.copy()
    c[m.FIN_FAUNA:]=c[m.FIN_FAUNA:][::-1].copy()
    previo=a.copy()
    previo[m.FIN_FAUNA+sum(len(ss) for k,ss in m.INTERFACES):]=0
    for vector in a:
        x,y={},{}
        p,q=m.contextual(vector,a,{},x),m.contextual(vector,c,{},y)
        assert p==m.contextual(vector,a,{}) and set(p)==set(q)
        assert all(p[k]==q[k] for k in p if k!=6)
        if p[6]!=q[6]:
            assert min(p[6],q[6]) in ([.30,11],[.55,11])
        assert set(x)|set(y)<={4,5,6}
        for meta in ({},{"dispositivo":"prueba"},{"codec":"prueba"}):
            u,v={},{}
            antiguo=m.contextual(vector,previo,meta,u)
            nuevo=m.contextual(vector,a,meta,v)
            # New hardware prompts never reduce the set flagged private by
            # the previous screenshot evidence at .55 or change documents.
            if max(antiguo[4][0],u.get(4,0))>=.55:
                assert max(nuevo[4][0],v.get(4,0))>=.55
            assert u.get(5,0)<=v.get(5,0)
            assert antiguo[7]==nuevo[7] and antiguo[11]==nuevo[11]
    print("TECNOLOGIA_OK · 13 escenarios, 5 controles de privacidad y",len(a),"vectores.")
    print("8 controles de aparatos, 21 consultas y",len(a)*3,"cotejos de privacidad entre matrices.")

if __name__=="__main__":
    probar()
