"""Verify native array contracts using generated data. Never load a photo or a driver."""
import ctypes as C
import os
import re
from pathlib import Path
import sys

raiz=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(raiz/"pfsorter"))
os.environ.update(PFSORTER_LIB=str(raiz/"build/barrera.so"),PFSORTER_NATIVE=str(raiz/"build"),
                  PFSORTER_MODELOS=str(raiz/"modelos"))
from vision import np,calculo,redes,Red,cpu,Fallo,nativa


def empaquetar(w):
    k,n=w.shape
    if n%16 or not calculo.admite_bloques():
        return w
    return np.ascontiguousarray(w.reshape(k,n//16,16).transpose(1,0,2))


def numerica():
    total=0
    rng=np.random.default_rng(411)
    # Integer inputs and small, exactly representable sums. Include all AVX tail sizes.
    for m in (1,2,3,4,5,6,9,10,11,50,77):
        for k,n in ((1,1),(3,15),(16,16),(23,32),(48,17),(64,128),(129,48)):
            a=rng.integers(-3,4,(k,m),dtype=np.int16).T
            w=rng.integers(-4,5,(k,n)).astype("f")
            antes=a.tobytes(),w.tobytes()
            ref=a.astype("d")@w.astype("d")
            out=cpu(a,empaquetar(w))
            assert out.dtype==np.float32 and np.array_equal(ref,out)
            assert antes==(a.tobytes(),w.tobytes())
            total+=1
    # Inclusive dimension limits on separate, inexpensive products.
    for m,k,n in ((1024,1,16),(1,4096,3),(2,2,4096)):
        a,w=np.ones((m,k),dtype="f"),np.ones((k,n),dtype="f")
        assert np.all(cpu(a,empaquetar(w))==k)
        total+=1
    print("Cálculo ·",total,"productos exactos con referencia de doble precisión.")


def variantes(f,args,pares,extras,memoria):
    """Use only owned allocations, never dereference a mismatched array in Python."""
    antes=[a.tobytes() for a in memoria]
    pruebas=list(extras)
    for i in pares:
        j=(pares.index(i)+1)%len(pares)
        pruebas.extend(((i,None),(i,args[i]+1),(i,args[pares[j]]),(i,args[pares[j]]+4),
                        (i+1,0),(i+1,args[i+1]-1),(i+1,args[i+1]+4)))
    for i,valor in pruebas:
        q=list(args)
        q[i]=valor
        assert f(*q)==-1,(i,valor)
        assert all(a.tobytes()==b for a,b in zip(memoria,antes))
    return len(pruebas)


def matrices():
    x=np.arange(80,dtype="f").reshape(5,16)
    w=empaquetar(np.ones((16,16),dtype="f"))
    y=np.full((5,16),-42,dtype="f")
    argumentos=[x.ctypes.data,x.nbytes,w.ctypes.data,w.nbytes,y.ctypes.data,y.nbytes,5,16,16]
    dims=[(6,-1),(6,0),(6,1025),(7,0),(7,4097),(8,0),(8,4097),(8,15),(7,15),(6,4)]
    bloques=int(w.ndim==3)
    n=variantes(calculo.pf_producto_v2,argumentos+[bloques],[0,2,4],
                dims+[(9,1-bloques),(9,2)],[x,w,y])
    assert calculo.pf_producto_v2(*argumentos,bloques)==0
    assert np.all(y==x.sum(axis=1,keepdims=True))
    print("CPU ·",n,"rechazos antes de modificar entradas o salida.")
    # Loading the binding alone never creates a Vulkan instance or selects a device.
    lib=nativa("vulkan")
    lib.pf_multiplicar_v2.argtypes=[C.c_void_p,C.c_size_t]*3+[C.c_uint32]*3
    lib.liberar.argtypes=[]
    lib.liberar.restype=None
    n=variantes(lib.pf_multiplicar_v2,argumentos,[0,2,4],dims,[x,w,y])
    assert lib.pf_multiplicar_v2(*argumentos)==-1
    lib.liberar()
    lib.liberar()
    print("Vulkan sin iniciar ·",n+1,"rechazos. Funcionamiento con Mesa en prueba aparte.")


def iniciar_red():
    # The Debian build can register the same ONNX schemas twice. Count only
    # identical source locations. Any other diagnostic fails this test.
    fd=os.memfd_create("prueba-onnx",os.MFD_CLOEXEC)
    with os.fdopen(fd,"w+b") as avisos:
        anterior=os.dup(2)
        try:
            os.dup2(fd,2)
            red=Red("sface.onnx")
        finally:
            os.dup2(anterior,2)
            os.close(anterior)
        avisos.seek(0)
        t=avisos.read(1024*1024)
        assert len(t)<1024*1024
    esquema=(rb"Schema error: Trying to register schema with name [a-zA-Z0-9_]+ "
             rb"\(domain: [a-z.]* version: \d+\) from file (\./onnx/defs/[A-Za-z0-9_./]+ line \d+)"
             rb", but it is already registered from file \1")
    lineas=[s for s in t.splitlines() if s]
    assert all(re.fullmatch(esquema,s) for s in lineas),"Diagnóstico nativo no previsto"
    print("ONNX · Avisos del proveedor por doble registro del mismo esquema",len(lineas))
    return red


def facial():
    assert not redes.cargar(None,32)
    red=iniciar_red()
    a=np.ones((3,112,112),dtype="f")
    y=np.full(200000,-8,dtype="f")
    ns=np.zeros(16,dtype=np.int32)
    args=[red.r,a.ctypes.data,a.nbytes,112,y.ctypes.data,y.nbytes,ns.ctypes.data,ns.nbytes]
    n=variantes(redes.pf_inferir_v2,args,[1,4,6],[(0,None),(3,0),(3,-1),(3,113),(3,640)],[a,y,ns])
    try:
        red.evaluar(np.zeros((112,112,2),dtype=np.uint8))
    except Fallo:
        n+=1
    else:
        raise AssertionError
    assert redes.pf_inferir_v2(*args)==1 and ns[0]==128 and not np.any(ns[1:])
    assert np.isfinite(y[:128]).all() and (y[128:]==-8).all() and (a==1).all()
    print("ONNX ·",n,"rechazos y una salida de 128 elementos verificada.")


if __name__=="__main__":
    numerica()
    matrices()
    facial()
    print("MATRICES_OK · Tamaño, forma, alineación y solapamiento comprobados.")
