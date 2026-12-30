#!/usr/bin/python3
"""Consulta y cancelación efímeras. Detect secrets in writes without persisting the trace."""
from pathlib import Path
import argparse,hashlib,os,re,subprocess
from caso_b import preparar
from ensayo import Laboratorio,mapa,no_acceso
from texto import busqueda

def correr(l,op,frases):
    env={"PFSORTER_QA":op+"__"+l.nombre}
    for v in ("HOME","TMPDIR","XDG_CACHE_HOME","XDG_RUNTIME_DIR"):
        p=l.base/v
        p.mkdir(mode=0o700)
        env[v]=str(p)
    revisar=busqueda(frases)
    # Detectar las centinelas en texto y escrituras codificadas en hexadecimal.
    # No se observan sendmsg/recvmsg del IPC privado que debe transportar la consulta.
    for f in frases:
        assert revisar(f.encode("utf-16le")) and revisar(f.encode())
        assert revisar(b"".join(b"\\x%02x"%z for z in f.encode()),True)
    antes=mapa(l.base)
    fd=os.memfd_create("observador-efimero",os.MFD_CLOEXEC)
    args=["/usr/bin/strace","--kill-on-exit","-f","-qq","-s","1048576","-xx","-e",
          "trace=write,writev,pwrite64,pwritev,pwritev2,execve,execveat,open,openat,openat2,creat,rename,renameat,renameat2,unlink,unlinkat,socketpair,socket,connect,bind,listen,accept,accept4",
          "-o","/proc/self/fd/"+str(fd),*l.orden]
    try:
        cerradas=[l.fotos/x for x in ("Familia","Familia/Fondo/A","Familia/Fondo/A/oculta.JPG","Privado")]
        with no_acceso(cerradas):
            r=subprocess.run(args,env=env,capture_output=True,pass_fds=(fd,),start_new_session=True,timeout=420)
        datos=os.pread(fd,os.fstat(fd).st_size,0)
    finally:
        os.close(fd)
    assert not revisar(r.stdout+r.stderr) and not revisar(datos,True)
    assert r.returncode==0 and b"CONSULTA_EFIMERA_OK" in r.stderr,r.returncode
    assert b"socketpair(AF_UNIX" in datos and b"execve(" in datos and b"write(" in datos
    assert not re.search(rb"\b(?:socket|connect|bind|listen|accept4?)\(",datos)
    assert not re.search(rb"\bAF_(?:INET6?|NETLINK|PACKET)\b",datos)
    assert mapa(l.base)==antes
    assert not any(l.trabajo.iterdir()) and not any(l.salida.iterdir())
    print(op,"· dos centinelas efímeras · coincidencias 0 · sockets de red 0 · exclusiones sin accesos",flush=True)

def run(lanzador,diario=None):
    acumuladas=[]
    for modo in ("privacidad_buscar","cancelar_buscar"):
        with Laboratorio(lanzador) as l:
            preparar(l.base)
            frases=[hashlib.sha256(f"frase-{n}-{l.nombre}".encode()).hexdigest()[:16] for n in range(2)]
            correr(l,modo,frases)
            acumuladas.extend(frases)
            if diario:
                diario(modo,acumuladas)
    print("BUSQUEDA_PRIVADA_OK · Cierre y cancelación. Sin cambios en los árboles vigilados.")

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el laboratorio aislado")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador",type=Path)
    run(parser.parse_args().lanzador.resolve())
