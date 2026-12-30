#!/usr/bin/python3
"""Reglas de comparación por fotograma. No son mediciones de precisión."""
from pathlib import Path
import io,os,sys

if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
    raise SystemExit("Trabaja en un laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
os.environ["PFSORTER_NATIVE"]=os.path.abspath("build")
import medios as m
from conceptos import ANCLAS,FAUNA,RAZONES,PANTALLAS

def contrastar(perro,loro,otras,ajeno):
    datos={12:perro,13:loro,14:otras,0:ajeno}
    v=m.np.array([datos[k] for k,ps in FAUNA for _ in ps],dtype="f")
    r={k:[.91,1] for k in (12,13,14)}
    r[1]=[.72,2]
    r[11]=[.95,3]
    m.animales(v,{k:.22 for k in ANCLAS},.21,r)
    assert r[1]==[.72,2] and r[11]==[.95,3] and 2 not in r and 3 not in r
    return {k for k in (12,13,14) if r[k][0]>=.68}

def probar():
    assert 10 in RAZONES
    with Path("build/anclas.f32").open("rb") as f:
        a=m.cargar_anclas(f)
    assert m.FIN_FAUNA==m.N_TEMAS+sum(len(ss) for k,ss in FAUNA)
    assert not a.flags.writeable and len(a)==m.N_ANCLAS==m.FIN_FAUNA+sum(len(ss) for k,ss in PANTALLAS)
    assert {k for k,_ in FAUNA}=={12,13,14,0}
    assert [len(x) for x in ANCLAS.values()] and sum(len(x) for x in ANCLAS.values())==m.N_TEMAS
    b=a.tobytes()
    for mala in [b"",b[:-1],b+b"\0",a[:m.N_TEMAS].tobytes(),bytes(len(b)),
                 m.np.array([m.np.nan],dtype="<f4").tobytes()+b[4:]]:
        try:
            m.cargar_anclas(io.BytesIO(mala))
        except m.Fallo as e:
            assert e.codigo=="MODELO"
        else:
            raise AssertionError("Tabla no válida")
    assert contrastar(.32,.23,.24,.21)=={12}
    assert contrastar(.22,.31,.29,.26)=={13}
    assert contrastar(.22,.29,.31,.24)=={14}
    assert not contrastar(.23,.31,.31,.20)
    assert not contrastar(.23,.31,.309,.20)
    assert not contrastar(.23,.309,.31,.20)
    assert not contrastar(.28,.29,.32,.34)
    assert not contrastar(.23,.24,.25,.19)
    # Changing the entire animal annex must leave every other topic intact.
    c=a.copy()
    c[m.N_TEMAS:m.FIN_FAUNA]=c[m.N_TEMAS:m.FIN_FAUNA][::-1].copy()
    for vector in a:
        u,v={},{}
        x=m.contextual(vector,a,{},u)
        y=m.contextual(vector,c,{},v)
        assert set(x)==set(y)==set(ANCLAS)-{0}
        assert u==v
        assert all(x[k]==y[k] for k in x if k not in (12,13,14))
        assert sum(x[k][0]>=.68 for k in (12,13,14))<=1
    print("ANIMALES_OK · 6 tablas inválidas rechazadas, 8 contrastes y",len(a),"controles de los demás temas.")

if __name__=="__main__":
    probar()
