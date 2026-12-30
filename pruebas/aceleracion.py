"""Vulkan por software exclusivo de laboratorio. Nunca se presenta como una GPU AMD."""
from ensayo import *
import re
def run(lanzador):
    print("Vulkan con Mesa lavapipe sobre CPU en aislamiento. Sin tarjeta física.",flush=True)
    for modo in ("vulkan","vulkan_error","vulkan_perdida","vulkan_sonda"):
        with Laboratorio(lanzador) as l:
            (l.fotos/"sonda.txt").write_bytes(b"sonda")
            for j in range(3):
                (l.fotos/(str(j)+".png")).write_bytes(foto("PNG" if j else "JPEG",j==2))
            antes=mapa(l.fotos)
            red=l.base/"sockets"
            l.orden=["/usr/bin/strace","-f","-qq","-o",str(red),"-e","trace=socket,socketpair,connect,bind,listen,accept,accept4",lanzador]
            if modo=="vulkan_sonda":
                l.orden=[lanzador]
                salida=l.hacer(modo,limite=350)
                assert b"SONDA gpu OK" in salida and mapa(l.fotos)==antes
                print("GPU. Sockets denegados y escritura en el original denegada.",flush=True)
                continue
            try:
                salida=l.hacer(modo,limite=350)
                for ln in salida.splitlines():
                    if ln.startswith(b"['motor'"):
                        print(ln.decode(),flush=True)
            finally:
                print("Conexiones, sockets con nombre y escuchas",len(re.findall(r"\b(?:socket|bind|connect|listen|accept4?)\(",red.read_text())),flush=True)
            assert not re.search(r"\b(?:socket|bind|connect|listen|accept4?)\(",red.read_text())
            assert mapa(l.fotos)==antes
            assert not list(l.trabajo.rglob("*-journal"))
    print("ACELERACION_DE_LABORATORIO_OK")
if __name__=="__main__":
    run(sys.argv[1])
