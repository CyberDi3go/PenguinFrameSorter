#!/usr/bin/python3
"""Comparación gráfica del mismo portátil con cargadores de otras distribuciones.

This is an isolated ABI test, not a boot of the distribution. No installers,
maintainer scripts, network, guest images, or changes to the host loader.
"""
import hashlib,lzma,os,re,shutil,subprocess,sys,tarfile,tempfile
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"util"))
from procedencia import sha

ARCHIVOS={"ld-linux-x86-64.so.2","libc.so.6","libm.so.6","libresolv.so.2",
          "libpthread.so.0","libdl.so.2","libmvec.so.1","libutil.so.1","librt.so.1"}
UBUNTU={
    "ubuntu-archive-keyring.gpg":"80a36b0a6de2f69f49d2df75ef473ccde121e9e190b9ea01d20a4f63778d5c31",
    "InRelease":"5fde1b8b8a9352494cb8abec2bd333ad4502a9ec65dbd1ee17f7318a0205929a",
    "Packages.xz":"41188c5bf036cc4bdc5cee6f7bc54a69bd91e7fb15db8529eba9d769c05cc927",
    "libc6.deb":"d8a19cfaa7f524f8027ba84763c984c2ca1667cc73f22c8bf9b9f8160e1019b6"}
UBUNTU_FIRMA="F6ECB3762474EDA9D21B7022871920D1991BC93C"

def comprobar(distro):
    assert distro in ("debian","ubuntu")
    d=base/"build"/distro
    if distro=="ubuntu":
        for k,h in UBUNTU.items():
            assert (d/k).resolve()==d/k and sha(d/k)==h,k
        llave=d/"ubuntu-archive-keyring.gpg"
        inrelease=d/"InRelease"
        paquetes=d/"Packages.xz"
        deb=d/"libc6.deb"
        version="2.39-0ubuntu8.14"
        identidad="Ubuntu 24.04"
        lineas=["Origin: Ubuntu","Suite: noble-security","Codename: noble"]
    else:
        llave=Path("/usr/share/keyrings/debian-archive-keyring.pgp")
        inrelease=d/"trixie-security.InRelease"
        paquetes=d/"trixie-security.Packages.xz"
        partes=next(x for x in (base/"terceros/kit.tsv").read_text().splitlines() if x.startswith("libc6\t")).split("\t")
        assert partes[5]=="trixie-security" and partes[1]=="2.41-12+deb13u6" and re.fullmatch(r"[a-f0-9]{64}",partes[6])
        deb=d/"debs"/(partes[6]+".deb")
        assert deb.resolve()==deb and sha(deb)==partes[6]
        version=partes[1]
        identidad="Debian 13"
        lineas=["Origin: Debian","Codename: trixie-security"]
    with tempfile.TemporaryDirectory(dir=d) as td:
        r=Path(td)/"Release"
        firma=subprocess.check_output(["sqv","--keyring",llave,"--output",r,"--cleartext",inrelease],text=True).split()
        assert firma and (distro!="ubuntu" or firma==[UBUNTU_FIRMA])
        contenido=r.read_text()
    assert all(x in contenido.splitlines() for x in lineas)
    ref=re.search(r"^ ([a-f0-9]{64}) +(\d+) main/binary-amd64/Packages\.xz$",contenido,re.M)
    assert ref and sha(paquetes)==ref[1] and paquetes.stat().st_size==int(ref[2])
    cadena=next(x for x in lzma.open(paquetes,"rt").read().split("\n\n") if x.startswith("Package: libc6\n"))
    campos=dict(x.split(": ",1) for x in cadena.splitlines() if ": " in x and not x.startswith(" "))
    assert campos["Version"]==version and campos["Source"].split()[0]=="glibc" and campos["Architecture"]=="amd64"
    assert sha(deb)==campos["SHA256"] and deb.stat().st_size==int(campos["Size"])
    print("Cotejadas firma, rama, índice y paquete",identidad,"· libc6",version,campos["SHA256"],flush=True)
    return deb,identidad+" · glibc "+version

def poblar(distro,raiz):
    assert __debug__ and os.getuid()!=0 and os.getpid()==1
    assert raiz.resolve()==raiz and os.path.ismount(raiz) and raiz.is_relative_to(base/"build")
    deb,nombre=comprobar(distro)
    rel=Path("usr/lib/x86_64-linux-gnu")
    carpeta=raiz/rel
    carpeta.mkdir(parents=True)
    with subprocess.Popen(["dpkg-deb","--fsys-tarfile",deb],stdout=subprocess.PIPE) as p:
        with tarfile.open(fileobj=p.stdout,mode="r|") as t:
            for m in t:
                f=Path(m.name)
                if f.parent!=rel or f.name not in ARCHIVOS:
                    continue
                assert m.isfile() and 0<m.size<4<<20
                with t.extractfile(m) as a,(raiz/f).open("xb") as b:
                    shutil.copyfileobj(a,b)
                (raiz/f).chmod(0o700 if m.mode&0o100 else 0o600)
        p.stdout.read()
        assert p.wait()==0
    assert set(x.name for x in carpeta.iterdir())==ARCHIVOS
    (raiz/"usr/lib64").mkdir()
    (raiz/"usr/lib64/ld-linux-x86-64.so.2").symlink_to("../lib/x86_64-linux-gnu/ld-linux-x86-64.so.2")
    for d in ("lib64","lib"):
        (raiz/d).symlink_to("usr/"+d)
    print("Raíz mínima de nueve archivos del entorno de ejecución. Kernel de laboratorio",os.uname().release,flush=True)
    return nombre

if __name__=="__main__":
    assert __debug__ and os.getuid()!=0
    for distribucion in sys.argv[1:]:
        comprobar(distribucion)
