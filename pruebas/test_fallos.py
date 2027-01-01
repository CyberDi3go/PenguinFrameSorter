"""Fallos de copia y rutas con actores aislados. No admite rutas externas."""
from pathlib import Path
import tempfile,sys,stat,os,ctypes as C,select,unittest,hashlib,time,signal,contextlib,socket
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
from base import *
from rutas import anclar,separar,montajes,lector,disco,acceso,locales,carpetas,comprobar_destino
import exportar,inspector
from ensayo import mapa,no_acceso

def negativo(esperado,fn,*a,**kw):
    try:
        fn(*a,**kw)
    except (Fallo,OSError) as exc:
        assert codigo(exc) in esperado.split(),(esperado,codigo(exc))
        return
    raise AssertionError("Faltó un rechazo")

def alterar(tipo,carpeta):
    # Simula incidentes exclusivamente en la copia de prueba, sin cambiar el código distribuido.
    if tipo=="medio_retirado":
        def desconexion(d,b):
            os.write(d,b[:4])
            raise OSError(errno.ENODEV,"medio retirado")
        exportar.escribir=desconexion
    elif tipo=="corrupcion":
        def corrupcion(d,b):
            os.write(d,bytes([b[0]^0xff])+b[1:])
        exportar.escribir=corrupcion
    elif tipo=="precision":
        antes=exportar.aplicar
        def truncar(d,a):
            r=antes(d,a)
            os.utime(d,ns=(a["atime"]//1000000000*1000000000,a["mtime"]//1000000000*1000000000))
            return r
        exportar.aplicar=truncar

def escritor(sock,fd,tipo):
    alterar(tipo,fd)
    exportar.servidor(sock,fd)

def orden(s,fd,h,token,sha):
    enviar(s,dict(op="copiar",firma=h,sha=sha,token=token),fd)
    while True:
        r=recibir(s)
        if "avance" not in r:
            break
        enviar(s,{"seguir":True})
    if r.get("error"):
        raise Fallo(r["error"])
    return r

@contextlib.contextmanager
def banco(o,d,tipo):
    if tipo=="lleno":
        assert C.CDLL(None,use_errno=True).mount(b"tmpfs",os.fsencode(d),b"tmpfs",6,b"mode=0700,size=512k")==0
    fd=anclar(str(d))
    s,pid=hijo(escritor,fd,tipo,conservar=(fd,))
    os.close(fd)
    assert recibir(s).get("disco")
    plan="f"*24
    q=pedir(s,"iniciar",id=plan)
    destino=d/("PenguinFrameSorter-"+plan)
    nombre="Organizadas/prueba/dato.jpeg"
    final=destino/nombre
    f=os.open(o/"dato.jpeg",os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME)
    try:
        h=huella(os.fstat(f))
        sha=hashlib.sha256(os.pread(f,h[2],0)).hexdigest()
        yield s,pid,f,h,sha,final,q["sello"],nombre
    finally:
        os.close(f)
        terminar(s,pid)

def ejecutar(base,tipo):
    assert B.espacio()==0
    o,d=base/"origen",base/"copias"
    if tipo=="ramas_permitidas":
        previo=mapa(o)
        for i in range(4):
            privada,principal,duplicada,ajena=(("Private","Organized","Duplicates set aside","Organizadas") if i%2 else
                                               ("Privadas","Organizadas","Repetidas apartadas","Organized"))
            with cerrar(anclar(str(d))) as fd:
                s,pid=hijo(escritor,fd,tipo,conservar=(fd,))
            try:
                assert recibir(s).get("disco")
                plan=str(i)*24
                carpeta=d/("PenguinFrameSorter-"+plan)
                negativo("SIN_PLAN",pedir,s,"iniciar",id=plan,carpetas_en="en")
                negativo("SIN_PLAN",pedir,s,"iniciar",id=plan,privados=1)
                assert not carpeta.exists()
                pedir(s,"iniciar",id=plan,carpetas_en=bool(i%2),privados=bool(i//2))
                for op in ("preparar","verificar_salida"):
                    for rel in (ajena+"/Ejemplo/foto.jpg",principal+"/foto.jpg",duplicada+"/foto.jpg"):
                        negativo("SIN_PLAN",pedir,s,op,rel=rel)
                    for rel in (privada+"/Otro/grupo/a.jpg",privada+"/"+ajena+"/prueba/a.jpg",
                                privada+"/"+principal+"/a.jpg"):
                        negativo("SIN_PLAN" if i>=2 else "PRIVADO",pedir,s,op,rel=rel)
                    if i<2:
                        negativo("PRIVADO",pedir,s,op,rel=privada+"/"+principal+"/grupo/a.jpg")
                assert not list(carpeta.iterdir())
                rel=(privada+"/" if i>=2 else "")+principal+"/grupo/a.jpg"
                assert pedir(s,"preparar",rel=rel)["token"]
                assert not (carpeta/rel).exists()
            finally:
                terminar(s,pid)
        assert mapa(o)==previo
        return
    if tipo=="identidad_previa":
        trabajo=base/"catalogo"
        trabajo.mkdir()
        tabla=montajes()
        elegidas=separar(list(map(str,(o,d,trabajo))),[],tabla)
        with cerrar(anclar(str(trabajo))) as cat, cerrar(anclar(str(d))) as dst:
            comprobar_destino(str(trabajo),cat,elegidas,[])
            comprobar_destino(str(d),dst,elegidas,[])
            # Cambia la entrada de directorio mientras el descriptor viejo sigue abierto.
            trabajo.rename(base/"anterior")
            trabajo.mkdir()
            negativo("CAMBIO",comprobar_destino,str(trabajo),cat,elegidas,[])
            with cerrar(anclar(str(trabajo))) as nuevo:
                negativo("CAMBIO",comprobar_destino,str(trabajo),nuevo,elegidas,[])
            negativo("CAMBIO",comprobar_destino,str(d),dst,elegidas,[])
            assert not list(trabajo.iterdir()) and not list((base/"anterior").iterdir())
        return
    if tipo=="caminos":
        t=montajes()
        (o/"sub").mkdir()
        (d/"enlace").symlink_to(o,target_is_directory=True)
        for entrada in [[o,o],[o,o/"sub"],[o/"sub",o]]:
            negativo("SOLAPA",separar,list(map(str,entrada)),[],t)
        negativo("ENLACE",anclar,str(d/"enlace"))
        for r in ("a/..","a/./..","a//b","../origen","./dato.jpeg"):
            negativo("ENLACE",anclar,str(d)+"/"+r)
        for fs in ("cifs","smb3","nfs4","fuse.sshfs","fuse.davfs","autofs","9p","overlay"):
            tt=t.copy()
            tt[-1100]=(str(d),fs,"0:99999","/","laboratorio","rw")
            negativo("LOCAL",locales,str(d),tt)
            negativo("MONTAJE",locales,str(base),tt)
        for dispositivo in ("/dev/nbd1","/dev/loop3","/dev/rbd4","/dev/drbd3","/dev/ublk1"):
            tt=dict(t)
            tt[-1100]=(str(d),"ext4","0:99999","/",dispositivo,"rw")
            negativo("LOCAL",locales,str(d),tt)
        tt=dict(t)
        tt[-1100]=(str(d),"btrfs","0:99999","/@home","/dev/sda2","rw,subvolid=257,subvol=/@home")
        assert locales(str(d),tt)==-1100
        tt[-1100]=(str(d),"btrfs","0:99999","/@home/alias","/dev/sda2","rw,subvolid=257,subvol=/@home")
        negativo("SOLAPA",locales,str(d),tt)
        # Bind real en el espacio de prueba. Ni alias ni montajes internos.
        assert C.CDLL(None).mount(os.fsencode(o),os.fsencode(d),None,4096,None)==0
        negativo("SOLAPA",anclar,str(d))
        negativo("MONTAJE",anclar,str(base))
        return
    if tipo=="movida":
        x=o/"Privada"
        x.mkdir()
        (x/"no.jpg").write_bytes(b"privado")
        with cerrar(anclar(str(x))) as f:
            perfil={"Privada":disco(f,montajes())}
        with cerrar(anclar(str(o))) as src:
            s,pid=hijo(lector,src,os.path.abspath("pruebas/campo"),perfil,conservar=[src])
        assert recibir(s)["ro"]
        y=o/"Nombre cambiado"
        x.rename(y)
        with no_acceso([y,y/"no.jpg"]):
            vetadas={tuple(perfil["Privada"][:2])}
            assert not carpetas(str(o),[str(x)],vetadas=vetadas)["rutas"]
            negativo("EXCLUIDA",carpetas,str(y),[str(x)],1000,"",vetadas)
            # O_PATH lookups do not emit inotify events. Use a missing child
            # as a tripwire. Following the root would produce ENOENT instead.
            propia=tuple(perfil["Privada"][:2])
            with cerrar(anclar(str(y),vetadas=vetadas,raiz_previa=propia)) as fd:
                assert disco(fd,montajes())==perfil["Privada"]
            negativo("EXCLUIDA",anclar,str(y/"no existe"),vetadas=vetadas,raiz_previa=propia)
            negativo("CAMBIO",anclar,str(o/"no existe"),origen=(str(o),perfil["Privada"]))
            negativo("CAMBIO",anclar,str(o),origen=(str(d),perfil["Privada"]))
            pedir(s,"inicio")
            negativo("PERFIL",pedir,s,"lote")
            negativo("PERFIL",pedir,s,"abrir",ruta="Nombre cambiado/no.jpg",huella=[])
        terminar(s,pid)
        return
    original=mapa(o)
    with banco(o,d,tipo) as (s,pid,f,h,sha,final,sello,nombre):
        if tipo=="enlace":
            a=final.parent.parent
            a.symlink_to(o,target_is_directory=True)
            negativo("CAMBIO ENLACE",pedir,s,"preparar",rel=nombre)
        elif tipo=="colision_previa":
            final.parent.mkdir(parents=True,mode=0o700)
            final.write_bytes(b"ajeno")
            negativo("COLISION",pedir,s,"preparar",rel=nombre)
            assert final.read_bytes()==b"ajeno"
        else:
            token=pedir(s,"preparar",rel=nombre)["token"]
            tmp=final.parent/token["temp"]
            if tipo=="colision_tardia":
                final.write_bytes(b"ajeno")
                negativo("COLISION",orden,s,f,h,token,sha)
                assert final.read_bytes()==b"ajeno" and tmp.is_file()
            elif tipo=="cambio":
                (o/"dato.jpeg").write_bytes(b"cambio realizado por el verificador")
                negativo("CAMBIO",orden,s,f,h,token,sha)
                assert not final.exists() and tmp.exists()
            elif tipo=="sustitucion":
                movido=final.parent.with_name("movido")
                final.parent.rename(movido)
                final.parent.mkdir(mode=0o700)
                negativo("CAMBIO",orden,s,f,h,token,sha)
                assert not final.exists() and (movido/tmp.name).exists()
            elif tipo=="suplantacion":
                tmp.rename(tmp.with_suffix(".guardada"))
                tmp.write_bytes(b"ajeno")
                negativo("CAMBIO",orden,s,f,h,token,sha)
                assert not final.exists() and tmp.read_bytes()==b"ajeno"
            elif tipo in ("lleno","corrupcion","medio_retirado"):
                error={"lleno":"ESPACIO","corrupcion":"INTEGRIDAD","medio_retirado":"DISCO"}[tipo]
                negativo(error,orden,s,f,h,token,sha)
                assert not final.exists() and tmp.is_file()
                if tipo=="lleno":
                    assert 0<tmp.stat().st_size<h[2]
            elif tipo in ("precision","averia_posterior","fin_lote"):
                r=orden(s,f,h,token,sha)
                os.close(r["_fd"])
                assert r["integridad"]=="IDENTICA" and final.stat().st_ino!=h[1]
                if tipo=="fin_lote":
                    argumentos=dict(rel=nombre,id=token["id"],firma=r["firma"])
                    assert "atime" in pedir(s,"verificar_salida",**argumentos)
                    final.write_bytes(b"ajeno")
                    negativo("CAMBIO",pedir,s,"verificar_salida",**argumentos)
                    assert final.read_bytes()==b"ajeno"
                    return
                if tipo=="precision":
                    assert "MTIME" in r["diferencias"] and "ATIME" in r["diferencias"]
                    assert r["origen"]["mtime"]==h[3] and r["copia"]["mtime"]!=h[3]
                    assert hashlib.sha256(final.read_bytes()).hexdigest()==sha
                else:
                    with final.open("r+b") as g:
                        g.write(b"alteracion por programa de prueba")
                    test=mapa(final.parent)
                    prep=pedir(s,"preparar",rel=nombre,token=token,verificado=True)
                    assert prep["revisar"]
                    negativo("INTEGRIDAD",orden,s,f,h,prep["token"],sha)
                    assert test==mapa(final.parent)
            else:
                raise ValueError(tipo)
    if tipo!="cambio":
        assert mapa(o)==original

class Fallos(unittest.TestCase):
    def correr(self,nombre):
        with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
            base=Path(d)
            for x in ("origen","copias"):
                (base/x).mkdir(mode=0o700)
            p=base/"origen/dato.jpeg"
            p.write_bytes(os.urandom((3<<20)+875))
            os.utime(p,ns=(1313131313131313131,1515151515151515151))
            pid=os.fork()
            if pid==0:
                try:
                    ejecutar(base,nombre)
                    os._exit(0)
                except BaseException as e:
                    inspector.incidencia(e)
                    os._exit(1)
            self.assertEqual(os.waitpid(pid,0)[1],0)

for tipo in ("ramas_permitidas","caminos","identidad_previa","movida","enlace","colision_previa","colision_tardia","cambio","sustitucion",
        "suplantacion","lleno","corrupcion","medio_retirado","precision","averia_posterior","fin_lote"):
    setattr(Fallos,"test_"+tipo,lambda self,n=tipo:self.correr(n))

if __name__=="__main__":
    os.umask(0o077)
    unittest.main(verbosity=2)
