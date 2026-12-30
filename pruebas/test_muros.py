"""Pruebas de núcleo en tmpfs: roles reales, negativos y comprobación independiente."""
from pathlib import Path
import tempfile
import sys
import os
import unittest
import hashlib
import json
import socket
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
from base import *
from rutas import anclar,lector
import exportar,almacen

def actor(sock,fd):
    lock=almacen.iniciar_privado(fd)
    a=almacen.Almacen("Clave de ensayo 8",["origen-prueba"])
    a.guardar("privado","VALORQUEDEBEQUEDARCIFRADO")
    a.cerrar()
    a2=almacen.Almacen("Clave de ensayo 8",["origen-prueba"])
    assert a2.cargar("privado").endswith("CIFRADO")
    a2.cerrar()
    try:
        almacen.Almacen("otra clave de prueba",["origen-prueba"])
        assert False
    except Fallo as e:
        assert e.codigo=="CLAVE"
    enviar(sock,{"exito":True})

def asignador(s):
    comprobar(not B.sin_conexiones())
    encerrar("pruebas/campo")
    p=recibir(s)
    f=p["_fd"]
    a,pid=hijo(actor,f,conservar=(f,))
    os.close(f)
    comprobar(recibir(a).get("exito"))
    terminar(a,pid)
    enviar(s,{"ok":1})
    p=recibir(s)
    exportar.servidor(s,p["_fd"])

def control(root):
    assert B.espacio()==0
    a,pid=hijo(asignador)
    assert B.solo_lectura()==B.sin_conexiones()==0
    for d in ("privado","copias"):
        fd=anclar(root+"/"+d)
        enviar(a,{},fd)
        os.close(fd)
        r=recibir(a)
        assert not r.get("error"),r.get("error")
    s=anclar(root+"/origen")
    ls,pidl=hijo(lector,s,os.path.abspath("pruebas/campo"),[],conservar=[s])
    assert recibir(ls).get("ro")
    pedir(ls,"inicio")
    u,h,_=pedir(ls,"lote")["datos"][0]
    f=pedir(ls,"abrir",ruta=u,huella=h)["_fd"]
    sha=hashlib.sha256(os.pread(f,h[2],0)).hexdigest()
    pedir(a,"iniciar",id="b"*24)
    rel="Organizadas/Prueba/"+u
    token=pedir(a,"preparar",rel=rel)["token"]
    r=pedir(a,"copiar",fd=f,token=token,sha=sha,firma=h)
    assert r.get("integridad")=="IDENTICA" and "MTIME" not in r["diferencias"]
    os.close(r["_fd"])
    try:
        pedir(a,"preparar",rel=rel)
        assert False
    except Fallo as e:
        assert e.codigo=="COLISION"
    token=pedir(a,"preparar",rel=rel,token=token)["token"]
    r=pedir(a,"copiar",fd=f,token=token,sha=sha,firma=h)
    assert r.get("revalidada")
    os.close(r["_fd"])
    pedir(a,"informe_inicio")
    pedir(a,"informe_lote",filas=[{"ruta":"c"*32,"estado":1}])
    pedir(a,"informe_fin")
    terminar(ls,pidl)
    terminar(a,pid)

class Muros(unittest.TestCase):
    def test_aislamiento_cifrado_y_publicacion(self):
        with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
            base=Path(d)
            for x in ("origen","privado","copias"):
                (base/x).mkdir()
            x=base/"origen/a con espacios.dat"
            x.write_bytes(os.urandom(13541))
            os.utime(x,ns=(1000000000000000123,1311234567890123456))
            os.setxattr(x,"user.prueba",b"uno")
            original=x.stat()
            pid=os.fork()
            if pid==0:
                try:
                    import inspector
                    control(d)
                    os._exit(0)
                except BaseException as e:
                    inspector.incidencia(e)
                    os._exit(1)
            self.assertEqual(os.waitpid(pid,0)[1],0)
            t=x.stat()
            self.assertEqual((t.st_atime_ns,t.st_mtime_ns,t.st_ctime_ns),(original.st_atime_ns,original.st_mtime_ns,original.st_ctime_ns))
            o=next((base/"copias").rglob("*.dat"))
            self.assertEqual(x.stat().st_mtime_ns,o.stat().st_mtime_ns)
            self.assertEqual(os.getxattr(o,"user.prueba"),b"uno")
            self.assertEqual(o.read_bytes(),x.read_bytes())
            self.assertNotEqual(o.stat().st_ino,x.stat().st_ino)
            bd=next((base/"privado").rglob("*.sqlite"))
            self.assertNotIn(b"VALORQUEDEBEQUEDARCIFRADO",bd.read_bytes())
            self.assertEqual(list(bd.parent.iterdir()),[bd])

if __name__=="__main__":
    unittest.main()
