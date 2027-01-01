#!/usr/bin/python3
"""El conversor de pesos no ejecuta nada de lo que lee y escribe siempre los mismos bytes.
Fabricated files only. The official weights are checked separately by digest.
"""
import io,os,pickle,struct,sys,tempfile,zipfile
from pathlib import Path
import numpy as np
sys.path.insert(0,"util")
import pesos

class Orden:
    """Un archivo hostil pediría ejecutar un programa al abrirlo."""
    def __reduce__(self):
        return (os.system,("touch intruso",))

def falla(tipo,fn,*a):
    try:
        fn(*a)
    except tipo:
        return
    raise AssertionError("Faltó un rechazo")

def paquete(ruta,datos,almacenes=()):
    with zipfile.ZipFile(ruta,"w") as z:
        z.writestr("red/data.pkl",datos)
        for k,v in almacenes:
            z.writestr("red/data/"+k,v)

def pruebas():
    with tempfile.TemporaryDirectory(prefix="pfsorter-pesos-") as d:
        d=Path(d)
        os.chdir(d)
        for n,malo in enumerate((Orden(),{"a":Orden()},np.float64,Path)):
            p=d/f"malo{n}.pt"
            paquete(p,pickle.dumps(malo))
            falla(ValueError,pesos.abrir,p)
        assert not Path("intruso").exists()
        # Cabeceras recortadas, enormes o con un tipo de dato desconocido.
        for n,b in enumerate((b"",struct.pack("<Q",1<<40)+b"{}",struct.pack("<Q",9)+b"{")):
            p=d/f"corto{n}.safetensors"
            p.write_bytes(b)
            falla((ValueError,struct.error),pesos.abrir,p)
        a=np.arange(6,dtype="<f4").reshape(2,3)
        cab=b'{"x":{"dtype":"F32","shape":[2,3],"data_offsets":[0,24]},"y":{"dtype":"I64","shape":[3],"data_offsets":[0,24]}}'
        p=d/"bien.safetensors"
        p.write_bytes(struct.pack("<Q",len(cab))+cab+a.tobytes())
        leer=pesos.abrir(p)
        assert np.array_equal(leer("x"),a)
        falla(KeyError,leer,"y")
        # Un archivo distinto del oficial no se convierte.
        falla(ValueError,pesos.convertir,"preciso.onnx",p,d/"salida.onnx")
        assert not (d/"salida.onnx").exists()
    assert pesos.entero(300)==b"\xac\x02" and pesos.entero(-1)==b"\xff"*9+b"\x01"
    def red():
        g=pesos.Grafo("q8")
        x=g.lineal("x",np.linspace(-1,1,80*64,dtype="f").reshape(80,64),np.zeros(64,"f"))
        return g.cerrar(x,("n",80),"ensayo")
    assert red()==red() and len(red())>80*64

if __name__=="__main__":
    if not __debug__ or os.getuid()==0:
        raise SystemExit("Trabaja en un laboratorio aislado")
    pruebas()
    print("CONVERSOR_OK · 4 archivos hostiles, 3 cabeceras dañadas y un archivo no oficial rechazados.")
