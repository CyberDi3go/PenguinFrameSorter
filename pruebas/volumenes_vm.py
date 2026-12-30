"""A, C, F e I entre volúmenes desechables del invitado. Sin interfaz ni IA."""
from pathlib import Path
import ctypes as C
import sys,os,stat,hashlib,errno,select

if not (__debug__ and os.getuid()==1000 and os.getppid()==1 and os.uname().release=="7.3.11-arch1-2"
        and Path("/ensayo/pfsorter-solo-vm").is_file() and Path("/ensayo/con-exif.JPG").is_file()
        and Path("/proc/1/comm").read_text().strip()=="init"
        and len(Path("/proc/net/dev").read_text().splitlines())==3):
    raise SystemExit("Exclusivo de la máquina virtual de prueba")

app="/PenguinFrameSorter 1.0-dev"
sys.path[:0]=[app+"/nucleo/app",app+"/nucleo/lib/python3.13/site-packages"]
os.environ["PFSORTER_BASE"]=app
os.environ["PFSORTER_NATIVE"]=app+"/nucleo/lib"
from base import B,huella,pedir,recibir,enviar,hijo,terminar,SOLO,NA,Fallo
from rutas import lector,anclar,separar,montajes,locales
from control import ESCRITURA_SEGURA
import exportar
lib=C.CDLL(None,use_errno=True)
tabla=montajes()
for sitio,sistema in (("/btrfs","btrfs"),("/xfs","xfs"),("/exfat","exfat"),("/datos","ext4")):
    mid=locales(sitio,tabla)
    assert tabla[mid][1]==sistema
    assert (sistema in ESCRITURA_SEGURA)==(sistema!="exfat")
    if sitio=="/btrfs":
        assert tabla[mid][3]=="/@fotos"
assert len({os.stat(n).st_dev for n in ("/btrfs","/xfs","/exfat","/datos")})==4
print("Cuatro volúmenes de datos · exFAT admitido exclusivamente como origen.")

def datos(p):
    t=p.lstat()
    attrs=tuple(sorted((k,os.getxattr(p,k)) for k in os.listxattr(p)))
    with os.fdopen(os.open(p,os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY),"rb") as f:
        b=f.read()
    return dict(dev=t.st_dev,ino=t.st_ino,modo=t.st_mode,usuario=t.st_uid,grupo=t.st_gid,
                atime=t.st_atime_ns,mtime=t.st_mtime_ns,ctime=t.st_ctime_ns,attrs=attrs,
                sha=hashlib.sha256(b).hexdigest(),contenido=b)

def copiar(origen,destino,antes,identificador):
    assert not B.espacio()
    assert len(separar([str(origen),str(destino)],[app],montajes()))==2
    fd=anclar(str(destino))
    writer,w=hijo(exportar.servidor,fd,conservar=(fd,))
    os.close(fd)
    assert recibir(writer).get("disco")
    assert B.solo_lectura()==B.sin_conexiones()==0
    fd=anclar(str(origen))
    reader,r=hijo(lector,fd,app+"/nucleo/ranura",{"ocultas":list(id_oculta)},conservar=(fd,))
    os.close(fd)
    assert recibir(reader).get("ro")
    pedir(reader,"inicio")
    lote=pedir(reader,"lote")
    assert lote["final"] and set(x[0] for x in lote["datos"])==set(antes)
    pedir(writer,"iniciar",id=identificador)
    for n,h,cod in lote["datos"]:
        assert not cod
        fd=pedir(reader,"abrir",ruta=n,huella=h)["_fd"]
        assert os.fstatvfs(fd).f_flag & os.ST_RDONLY and huella(os.fstat(fd))==h
        try:
            os.pwrite(fd,b"",0)
        except OSError as e:
            assert e.errno in (errno.EROFS,errno.EPERM,errno.EBADF)
        else:
            raise AssertionError("El descriptor del lector admitió escritura")
        rel=("Repetidas/Grupo/" if n=="repetida.JPEG" else "Organizadas/Prueba/")+n
        token=None
        for vuelta in range(2):
            token=pedir(writer,"preparar",rel=rel,token=token)["token"]
            enviar(writer,dict(op="copiar",firma=h,sha=antes[n]["sha"],token=token),fd)
            while True:
                x=recibir(writer)
                if "avance" not in x:
                    break
                enviar(writer,{"seguir":True})
            if "error" in x:
                raise RuntimeError(x["error"])
            assert x["integridad"]=="IDENTICA" and x["revalidada"]==bool(vuelta)
            for k in ("atime","mtime"):
                assert x["origen"][k]==x["copia"][k]==antes[n][k]
            assert x["origen"]["xattr"]==x["copia"]["xattr"]
            os.close(x["_fd"])
        os.close(fd)
    terminar(reader,r)
    terminar(writer,w)

def ensayo(a,b,pos):
    global id_oculta
    origen=Path(a)/("prueba-"+str(pos))
    destino=Path(b)/("salida-"+str(pos))
    origen.mkdir(mode=0o700)
    destino.mkdir(mode=0o700)
    oculta=origen/"ocultas"
    oculta.mkdir(mode=0o700)
    (oculta/"nunca.JPG").write_bytes(b"synthetic")
    id_oculta=(oculta.stat().st_dev,oculta.stat().st_ino)
    muestra=Path("/ensayo/con-exif.JPG").read_bytes()
    archivos=["Cámara.JPG","repetida.JPEG","Cámara.JPG.xmp"]
    for i,n in enumerate(archivos):
        p=origen/n
        with p.open("xb") as f:
            f.write(muestra if i<2 else b"<test/>")
        if a!="/exfat":
            os.setxattr(p,"user.prueba",b"dato"+bytes([i]),os.XATTR_CREATE)
        os.utime(p,ns=(1234567890123456789+i,1523344556789012345+i*4000000007))
    antes={n:datos(origen/n) for n in archivos}
    antes_dir=origen.stat()
    if a=="/btrfs":
        try:
            separar([str(origen),"/principal/@fotos/"+origen.name],[app],tabla)
        except Fallo as error:
            assert error.codigo=="SOLAPA"
        else:
            raise AssertionError("Alias del subvolumen admitido")
        print("Rechazado el alias del origen a través del montaje superior.")
    fd=lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
    assert fd>=0 and lib.inotify_add_watch(fd,os.fsencode(oculta),0xfff|0x02000000)>=0
    pid=os.fork()
    if not pid:
        try:
            copiar(origen,destino,antes,str(pos)*24)
        except BaseException:
            import traceback
            traceback.print_exc()
            os._exit(1)
        os._exit(0)
    assert os.waitpid(pid,0)[1]==0
    assert not select.select([fd],[],[],0)[0]
    os.close(fd)
    assert {n:datos(origen/n) for n in archivos}==antes
    assert all(getattr(antes_dir,k)==getattr(origen.stat(),k) for k in ("st_atime_ns","st_mtime_ns","st_ctime_ns"))
    lista=[p for p in destino.rglob("*") if p.is_file()]
    assert len(lista)==3 and {p.name for p in lista}==set(archivos)
    for p in lista:
        out=datos(p)
        original=antes[p.name]
        assert out["dev"]!=original["dev"] and not out["modo"]&0o7177
        assert all(out[k]==original[k] for k in ("atime","mtime","sha","contenido","attrs"))
    print(a,b,"· 3/3 nombres, bytes, SHA-256, atime y mtime de origen. Segunda lectura verificada. Sin eventos en la exclusión.")
for i,(a,b) in enumerate((("/btrfs","/xfs"),("/xfs","/btrfs"),("/exfat","/datos/copias"),("/datos/copias","/btrfs")),1):
    ensayo(a,b,i)
print("VOLUMENES_VM_OK · 12/12 rutas verificadas y revalidadas. Atributos user.* en los tres orígenes compatibles.")
