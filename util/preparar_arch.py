#!/usr/bin/python3
"""Cotejar y preparar un Arch de laboratorio desde dos archivos locales autenticados."""
from pathlib import Path
import argparse,os,re,subprocess,sys,stat,tarfile,shutil,tempfile
from procedencia import base,sha
arch=base/"build/arch"
maquina=base/"build/maquina"
arranque=arch/"archlinux-bootstrap-2026.12.01-x86_64.tar.zst"
kernel=maquina/"linux-7.3.11.arch1-2-x86_64.pkg.tar.zst"
sellos={arranque:("9aae9261f3cbbbec396f73ca0173834f0f451e33679ad753f1a80a0dec7eeb0c",
                  "3E80CA1A8B89F69CBA57D98A76A5EF9054449A5C"),
        kernel:("a26197d0d41e819ac89554e80f9383137c5e7e8441145ac5bd81e28d14beec82",
                  "05C7775A9E8B977407FE08E69D4C5AA15426DA0A")}
archivos={"archlinux-trusted":"384c7daf07a89ec6610859142b009ca5c0b3062ed3ab2d3c50629fef9d002e8f",
          "archlinux-revoked":"aafbc33d6be7e200dd6226dbb467623a38a00db431826258bccfaf5cebfef6a1",
          "archlinux.gpg":"6e5e9373e4684d646f2274e2df54d7fea5f79bc0df981ad8cd7851d1d2454ba3"}
def verificar(con_kernel,adicionales=None):
    referencias={**sellos,**(adicionales or {})}
    lista=[arranque]+([kernel] if con_kernel else [])+list(adicionales or {})
    for f in lista:
        if f.is_symlink() or not f.is_file() or sha(f)!=referencias[f][0]:
            raise ValueError(f.name)
    with tempfile.TemporaryDirectory(dir=arch) as d:
        home=Path(d)
        prefijo="root.x86_64/usr/share/pacman/keyrings/"
        subprocess.run(["tar","--zstd","--no-same-owner","--no-xattrs","--warning=no-unknown-keyword",
                 "-xf",str(arranque),"-C",d]+[prefijo+k for k in archivos],check=True)
        for k,h in archivos.items():
            if sha(home/prefijo/k)!=h:
                raise ValueError("Llavero inesperado")
        maestras={r.split(":")[0] for r in (home/prefijo/"archlinux-trusted").read_text().splitlines()}
        revocadas=set((home/prefijo/"archlinux-revoked").read_text().splitlines())
        def gpg(*args):
            return subprocess.check_output(["gpg","--no-options","--homedir",d,"--batch","--no-autostart",
                 "--no-auto-key-retrieve","--no-auto-key-import","--disable-dirmngr",*args],
                 text=True,stderr=subprocess.DEVNULL)
        gpg("--import",str(home/prefijo/"archlinux.gpg"))
        for f in lista:
            h,huella=referencias[f]
            firma=base/"terceros"/(f.name+".sig")
            estado=gpg("--status-fd=1","--verify",str(firma),str(f))
            if huella in revocadas or "[GNUPG:] VALIDSIG "+huella+" " not in estado or re.search(
                    r"\[GNUPG:\] (BADSIG|EXPSIG|EXPKEYSIG|REVKEYSIG|ERRSIG) ",estado):
                raise ValueError("Revisa la firma del artefacto")
            certificaciones=set()
            identidad=False
            for fila in gpg("--with-colons","--check-sigs",huella).splitlines():
                campos=fila.split(":")
                if campos[0] in ("uid","sub","pub"):
                    identidad=campos[0]=="uid" and "@archlinux.org>" in campos[9] and campos[1] not in ("r","e")
                if identidad and campos[:2]==["sig","!"] and len(campos)>12:
                    certificaciones.add(campos[12])
            ok=len((certificaciones&maestras)-revocadas)
            if ok<3:
                raise ValueError("Certificaciones insuficientes")
            print(f.name,"SHA-256",h,"firma válida",huella,"certificaciones maestras",ok,flush=True)

def extraer(destino):
    """Solo archivos ordinarios, directorios y vínculos internos de la imagen comprobada."""
    raiz=destino/"root.x86_64"
    raiz.mkdir(parents=True)
    links=[]
    with subprocess.Popen(["zstd","-qdc",str(arranque)],stdout=subprocess.PIPE) as p:
        with tarfile.open(fileobj=p.stdout,mode="r|") as t:
            for m in t:
                a=Path(m.name)
                if a in (Path("version"),Path("pkglist.x86_64.txt")) and m.isfile():
                    continue
                if not a.is_relative_to("root.x86_64") or ".." in a.parts:
                    raise ValueError("Ruta no permitida")
                rel=a.relative_to("root.x86_64")
                if not rel.parts or rel.parts[0] not in ("usr","etc","bin","sbin","lib","lib64"):
                    continue
                f=raiz/rel
                if m.isdir():
                    f.mkdir(parents=True,exist_ok=True)
                elif m.isfile():
                    f.parent.mkdir(parents=True,exist_ok=True)
                    with t.extractfile(m) as s,f.open("xb") as g:
                        shutil.copyfileobj(s,g)
                    f.chmod(0o700 if m.mode&0o100 else 0o600)
                elif m.issym() or m.islnk():
                    links.append((f,m.linkname,m.issym()))
        p.stdout.read()
        if p.wait():
            raise ValueError("Descompresión fallida")
    for f,n,simbolico in links:
        if simbolico:
            if not Path(n).is_absolute() and (f.parent/n).resolve().is_relative_to(raiz):
                f.symlink_to(n)
        else:
            src=destino/n
            if src.resolve().is_relative_to(raiz) and src.is_file() and not src.is_symlink():
                shutil.copy(src,f)
    for k in ("Aplicacion","antes","proc","dev/shm","tmp","var","run","home"):
        (raiz/k).mkdir(parents=True,exist_ok=True)
    for k in ("null","zero","urandom","random"):
        (raiz/"dev"/k).touch()
    (destino/"labfs").mkdir(exist_ok=True)
    print("Preparada raíz de prueba sin propietarios, capacidades ni dispositivos del paquete",flush=True)

def iniciar():
    if not __debug__ or os.getuid()==0:
        raise SystemExit(1)
    os.umask(0o077)
    p=argparse.ArgumentParser()
    p.add_argument("--kernel",action="store_true")
    p.add_argument("--extraer",action="store_true")
    p.add_argument("--destino",type=Path,default=arch)
    a=p.parse_args()
    destino=a.destino.resolve()
    if not destino.is_relative_to(base/"build"):
        raise ValueError("Se necesita un destino en build")
    verificar(a.kernel)
    if a.extraer:
        extraer(destino)
    if a.kernel and a.extraer:
        p=destino/"vmlinuz"
        with p.open("xb") as f:
            subprocess.run(["tar","--zstd","-xOf",str(kernel),"usr/lib/modules/7.3.11-arch1-2/vmlinuz"],stdout=f,check=True)
        if sha(p)!="9a11541559fae300004c654b53be8e4ce95555870b36f5068267eb94cad45d19":
            raise ValueError("Kernel distinto")
if __name__=="__main__":
    iniciar()
