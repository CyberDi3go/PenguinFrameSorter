"""Codifica los conceptos del programa una vez. No lee ni recibe medios."""
import os,sys
from pathlib import Path
raiz=Path(__file__).resolve().parents[1]
os.chdir(raiz)
sys.path.insert(0,str(raiz/"pfsorter"))
os.environ.update(PFSORTER_LIB=str(raiz/"build/barrera.so"),PFSORTER_MODELOS=str(raiz/"modelos"),PFSORTER_NATIVE=str(raiz/"build"))
from vision import Clip,np
from conceptos import ANCLAS,FAUNA,PANTALLAS
modelo=Clip(False,True)
with open("build/anclas.f32","wb") as w:
    # Keep the original matrix first. Append the per-species alternatives
    # without changing the background used by other classes.
    especies=[["a photo of "+s for s in grupo] for _,grupo in FAUNA]
    for lista in (*ANCLAS.values(),*especies,*(g for k,g in PANTALLAS)):
        for s in lista:
            vector=modelo.texto(s)
            assert abs(np.linalg.norm(vector)-1)<1.e-4
            w.write(vector.astype("<f4").tobytes())
