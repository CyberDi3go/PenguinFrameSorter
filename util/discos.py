#!/usr/bin/python3
"""Crea exclusivamente tres ficheros nuevos de ensayo. No acepta dispositivos ni rutas de entrada."""
import ctypes as C
import os,re,shutil,stat,subprocess,sys,tarfile,tempfile
from pathlib import Path
from preparar_arch import verificar,base,sha,arranque,kernel

datos=base/"build/ensayo-disco"
tam={"btrfs":384,"xfs":512,"exfat":96}
modulos=("xfs","exfat","nls_utf8")

def origen():
    paquetes={}
    for s in (base/"terceros/discos.tsv").read_text().splitlines()[1:]:
        r,n,h,f,t=s.split("\t")
        assert r in ("core","extra") and re.fullmatch(r"[a-z0-9._-]+-x86_64\.pkg\.tar\.zst",n)
        p=datos/n
        assert p.resolve()==p and p.stat().st_size==int(t)
        assert re.fullmatch("[0-9a-f]{64}",h) and re.fullmatch("[0-9A-F]{40}",f)
        paquetes[p]=(h,f)
    assert len(paquetes)==6
    verificar(True,paquetes)
    return paquetes

def extraer(archivo,tabla,raiz):
    """Solo archivos regulares concretos de paquetes ya autenticados."""
    with subprocess.Popen(["/usr/bin/zstd","-qdc",archivo],stdout=subprocess.PIPE) as p:
        with tarfile.open(fileobj=p.stdout,mode="r|") as t:
            for m in t:
                if m.name not in tabla:
                    continue
                assert m.isfile() and 0<m.size<40*1024**2
                n=raiz/tabla[m.name]
                assert n.resolve()==n and n.is_relative_to(raiz)
                with t.extractfile(m) as a,n.open("xb") as b:
                    if m.name.endswith(".zst"):
                        subprocess.run(["/usr/bin/zstd","-qdc"],input=a.read(),stdout=b,check=True)
                    else:
                        shutil.copyfileobj(a,b)
                n.chmod(0o700 if n.parent.name=="bin" or "ld-linux" in n.name else 0o600)
        while p.stdout.read(1024**2):
            pass
        assert p.wait()==0

def herramientas(destino,paquetes):
    for k in ("bin","lib","lib64","dev","medios","tmp","proc","proc/self","sys","etc"):
        (destino/k).mkdir(mode=0o700)
    pref="root.x86_64/usr/lib/"
    librerias={"libc.so.6":"libc.so.6","libm.so.6":"libm.so.6","libgcc_s.so.1":"libgcc_s.so.1",
          "libblkid.so.1.1.0":"libblkid.so.1","libuuid.so.1.3.0":"libuuid.so.1",
          "libgcrypt.so.20.8.9":"libgcrypt.so.20","libgpg-error.so.0.42.1":"libgpg-error.so.0",
          "libudev.so.1.7.15":"libudev.so.1","libz.so.1.4":"libz.so.1","libzstd.so.1.6.0":"libzstd.so.1"}
    seleccion={pref+k:"lib/"+v for k,v in librerias.items()}
    seleccion[pref+"ld-linux-x86-64.so.2"]="lib64/ld-linux-x86-64.so.2"
    extraer(arranque,seleccion,destino)
    seleccion2={"usr/bin/mkfs."+k:"bin/mkfs."+k for k in tam}
    seleccion2.update({"usr/lib/"+k:"lib/"+v for k,v in {
           "libinih.so.0":"libinih.so.0","liblzo2.so.2.0.0":"liblzo2.so.2",
           "liburcu.so.8.2.0":"liburcu.so.8","liburcu-common.so.8.2.0":"liburcu-common.so.8"}.items()})
    for f in paquetes:
        extraer(f,seleccion2,destino)
    assert all((destino/n).is_file() for n in (*seleccion.values(),*seleccion2.values()))
    for k in ("null","zero","urandom","random"):
        (destino/"dev"/k).touch(exist_ok=False)
    for k in ("mountinfo","mounts"):
        (destino/"proc/self"/k).touch(exist_ok=False)
    (destino/"proc/mounts").symlink_to("self/mounts")
    (destino/"etc/mtab").symlink_to("../proc/self/mounts")

def discos(raiz,salida):
    # La herramienta ni siquiera ve un nodo de disco. Se ejecuta en una raíz
    # privada. Solo ve sus propias tablas de montaje, sin acceso general a
    # /proc, /sys, directorios de usuario ni privilegios del equipo.
    lib=C.CDLL(None,use_errno=True)
    def aislar():
        os.unshare(os.CLONE_NEWNS)
        for k in ("null","zero","urandom","random"):
            assert lib.mount(os.fsencode("/dev/"+k),os.fsencode(raiz/"dev"/k),None,4096,None)==0
        for k in ("mountinfo","mounts"):
            assert lib.mount(os.fsencode("/proc/self/"+k),os.fsencode(raiz/"proc/self"/k),None,4096,None)==0
        os.chdir(raiz)
        os.chroot(".")
        os.chdir("/")
        assert os.geteuid()!=0 and lib.prctl(38,1,0,0,0)==0
        assert set(os.listdir("/dev"))=={"null","zero","urandom","random"}
        assert set(os.listdir("/proc/self"))=={"mounts","mountinfo"} and not os.listdir("/sys")
        assert all(v.split()[4] in ("/","/proc/self/mountinfo","/proc/self/mounts",
             "/dev/null","/dev/zero","/dev/urandom","/dev/random") for v in Path("/proc/self/mountinfo").read_text().splitlines())
    for tipo,mib in tam.items():
        p=raiz/"medios"/(tipo+".img")
        with p.open("xb") as f:
            assert stat.S_ISREG(os.fstat(f.fileno()).st_mode)
            f.truncate(mib*1024**2)
        assert p.resolve()==p and p.stat().st_nlink==1
        args={"btrfs":["-q","--nodiscard"],"xfs":["-q","-K"],"exfat":[]}[tipo]
        subprocess.run(["/bin/mkfs."+tipo,*args,"/medios/"+p.name],preexec_fn=aislar,
            stdin=subprocess.DEVNULL,timeout=140,check=True,
            env={"PATH":"/bin","LD_LIBRARY_PATH":"/lib","HOME":"/inexistente","LC_ALL":"C","TZ":"UTC"})
        assert p.is_file() and p.stat().st_nlink==1 and p.stat().st_size==mib*1024**2
        p.rename(salida/p.name)
        print(tipo,"· solo imagen nueva, tamaño lógico MiB",mib,flush=True)

def principal():
    if not __debug__ or os.getuid()==0 or Path.cwd()!=base or datos.resolve()!=datos or len(sys.argv)!=1:
        raise SystemExit("Exclusivo del banco de pruebas, sin parámetros")
    u=str(os.getuid())
    assert os.getpid()==1 and Path("/proc/self/uid_map").read_text().split()==[u,u,"1"]
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    os.umask(0o077)
    final=datos/"verificado"
    assert not final.exists()
    paquetes=origen()
    with tempfile.TemporaryDirectory(dir=datos) as td:
        raiz=Path(td)
        salida=raiz/"salida"
        salida.mkdir()
        ruta="usr/lib/modules/7.3.11-arch1-2/kernel/fs/"
        extraer(kernel,{ruta+("nls" if k=="nls_utf8" else k)+"/"+k+".ko.zst":k+".ko" for k in modulos},salida)
        destino=raiz/"recinto"
        destino.mkdir()
        herramientas(destino,paquetes)
        discos(destino,salida)
        assert {k.name for k in salida.iterdir()}=={k+".img" for k in tam}|{k+".ko" for k in modulos}
        (salida/"SHA256SUMS").write_text("".join(sha(p)+"  "+p.name+"\n" for p in sorted(salida.iterdir())))
        salida.rename(final)
        print("Tres sistemas de archivos ficticios. Módulos reservados al núcleo virtual.",flush=True)

if __name__=="__main__":
    principal()
