"""Compila el único programa Vulkan de PenguinFrameSorter, sin incluir código externo."""
from pathlib import Path
import ctypes as c
from debs import Archivos
from procedencia import sha
v,s,n,i=c.c_void_p,c.c_char_p,c.c_size_t,c.c_int
base=Path(__file__).resolve().parents[1]
archivo,_=Archivos().obtener("libshaderc1","usr/lib/x86_64-linux-gnu/libshaderc.so.1")
lib=c.CDLL(str(archivo))
def api(k,r,*args):
    f=getattr(lib,"shaderc_"+k)
    f.argtypes=args
    f.restype=r
    return f
comp=api("compiler_initialize",v)()
if not comp:
    raise RuntimeError("Sin compilador")
t=(base/"seguridad/matriz.comp").read_bytes()
result=api("compile_into_spv",v,v,s,n,i,s,s,v)(comp,t,len(t),2,b"matriz.comp",b"main",None)
if not result:
    raise RuntimeError("No se pudo compilar el sombreador")
try:
    if api("result_get_compilation_status",i,v)(result):
        raise RuntimeError(api("result_get_error_message",s,v)(result))
    d=base/"build/matriz.spv"
    d.write_bytes(c.string_at(api("result_get_bytes",v,v)(result),api("result_get_length",n,v)(result)))
    print(sha(d),d.name)
finally:
    api("result_release",None,v)(result)
    api("compiler_release",None,v)(comp)
