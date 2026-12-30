"""Comprobar el cierre de descriptores con mensajes incompletos sin usar archivos."""
from pathlib import Path
import array,os,socket,struct,sys

if not (__debug__ and os.getuid()!=0 and os.getpid()==1 and len(Path("/proc/net/dev").read_text().splitlines())==3):
    raise SystemExit("Trabaja en el laboratorio aislado")
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
from base import Fallo,MAX_BIN,MAX_JSON,canal,recibir,enviar

def total():
    return len(os.listdir("/proc/self/fd"))

def mensaje(json,bloque=b"",n=None,b=None):
    return struct.pack("!II",len(json) if n is None else n,len(bloque) if b is None else b)+json+bloque

malos=[(1,b"\0"),(1,mensaje(b"")),(1,mensaje(b"{}",n=MAX_JSON+1)),
       (1,mensaje(b"{}",b=MAX_BIN+1)),(2,mensaje(b"{}")),(4,mensaje(b"{}")),
       (1,mensaje(b'{"_fd":1}')),(1,mensaje(b'{"_bin":1}')),(1,mensaje(b"[]")),
       (1,mensaje(b"{")),(1,mensaje(b"{}",n=9)),(1,mensaje(b"{}",b"x",b=5)),
       (1,mensaje(b"\xff")),(1,mensaje(b'{"n":NaN}')),(1,mensaje(b'{"n":Infinity}')),
       (1,mensaje(b'{"n":-Infinity}')),(1,mensaje(b'{"n":1e309}')),
       (1,mensaje(b'{"x":1,"x":2}')),(1,mensaje(b'{"a":{"b":1,"\\u0062":2}}')),
       (1,mensaje(b'{"x":"\xc3\xa1"}'))]
inicio=total()
lectura,escritura=os.pipe2(os.O_CLOEXEC)
try:
    for cantidad,datos in malos:
        for _ in range(16):
            emisor,destino=canal()
            with emisor,destino:
                derechos=array.array("i",[lectura]*cantidad)
                assert emisor.sendmsg([datos],[(socket.SOL_SOCKET,socket.SCM_RIGHTS,derechos)])==len(datos)
                emisor.shutdown(socket.SHUT_WR)
                try:
                    recibir(destino)
                except Fallo:
                    pass
                else:
                    raise AssertionError("El canal aceptó un mensaje incorrecto")
            assert total()==inicio+2,"Descriptor sin cerrar"
    print(len(malos)*16,"mensajes rechazados. Cero descriptores pendientes.")
    emisor,destino=canal()
    with emisor,destino:
        enviar(emisor,{"op":"ficticio","dato":"á 📷\udc80","valor":0.25},lectura,b"\x01\x02")
        res=recibir(destino)
        recibido=res.pop("_fd")
        try:
            assert not os.get_inheritable(recibido) and recibido!=lectura
            assert res=={"op":"ficticio","dato":"á 📷\udc80","valor":0.25,"_bin":b"\x01\x02"}
            assert os.write(escritura,b"x")==1 and os.read(recibido,1)==b"x"
        finally:
            os.close(recibido)
        datos=mensaje(b'{"v":4}')
        emisor.sendall(datos[:2])
        emisor.sendall(datos[2:])
        assert recibir(destino)=={"v":4}
finally:
    os.close(lectura)
    os.close(escritura)
assert total()==inicio
print("CANAL_OK · entrada válida, descriptor no heredable y carga parcial en un par UNIX anónimo.")
