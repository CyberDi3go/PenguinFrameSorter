#!/usr/bin/python3
"""Offline Flatpak builds. Only the builder uses these sandboxed CLI commands.

Todos los argumentos de Flatpak son constantes. No se monta el directorio
personal del constructor ni se instalan aplicaciones en su cuenta real.
"""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys

BASE=Path(__file__).resolve().parents[1]
RAIZ=BASE/"build/flatpak/actualizacion"
PLATAFORMA=BASE/"build/flatpak/plataforma/data/flatpak"
CARGA=RAIZ/"carga"
SALIDA=RAIZ/"paquetes"
ENSAYO=RAIZ/"verificacion"
FICHEROS=("PenguinFrameSorter-2.0-x86_64.flatpak",)
AMBIENTE={"LANG":"C.UTF-8","PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","TZ":"UTC",
          "SOURCE_DATE_EPOCH":"1796060900","PYTHONDONTWRITEBYTECODE":"1",
          "PYTHONNOUSERSITE":"1","HOME":"/inexistente","PYTHONHASHSEED":"0"}
# No host services, user data or network namespace. A private bus satisfies
# Flatpak builds that probe for a system bus even on a local-only operation.
INICIO=r"""
set -eu -o pipefail
umask 077
uid="$(id -u)"
gid="$(id -g)"
test "$uid" -ne 0
printf 'root:x:0:0:root:/root:/bin/false\nbuilder:x:%s:%s::/tmp/home:/bin/false\n' "$uid" "$gid" >/etc/passwd
printf 'root:x:0:\nbuilder:x:%s:\n' "$gid" >/etc/group
printf 'passwd: files\ngroup: files\nhosts: files\n' >/etc/nsswitch.conf
printf '756ac01bddea40e7aa81ae2b0d7e3246\n' >/etc/machine-id
mkdir -m 700 /tmp/{home,cache,config,system} /run/build "$XDG_DATA_HOME"
cat >/tmp/bus.conf <<END
<busconfig>
  <type>system</type><listen>unix:tmpdir=/run/build</listen>
  <auth>EXTERNAL</auth>
  <policy context="default">
    <allow user="$uid"/><allow own="*"/><allow send_destination="*"/><allow receive_sender="*"/>
  </policy>
</busconfig>
END
dbus-daemon --config-file=/tmp/bus.conf --fork --nopidfile --print-address=1 >/tmp/address
DBUS_SYSTEM_BUS_ADDRESS="$(cat /tmp/address)"
test -n "$DBUS_SYSTEM_BUS_ADDRESS"
export DBUS_SYSTEM_BUS_ADDRESS
flatpak --version
"""
PERMISOS=r"""
flatpak build-finish --unshare=network --unshare=ipc --socket=x11 --device=dri \
    --filesystem=~/.penguinFrameSorter:create /destino
"""
APLICACION=r"""
flatpak build-export --timestamp=2027-01-01T12:00:00Z \
    /destino/repositorio /carga/app 1.0
flatpak build-bundle --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo /destino/repositorio \
    /destino/PenguinFrameSorter-2.0-x86_64.flatpak local.pfsorter.PenguinFrameSorter 1.0
"""
INSTALAR=r"""
cp -a --no-preserve=ownership /plataforma "$XDG_DATA_HOME/flatpak"
flatpak install --noninteractive --user --no-deps --no-related --bundle \
    /carga/PenguinFrameSorter-2.0-x86_64.flatpak
flatpak info --user --show-runtime local.pfsorter.PenguinFrameSorter//1.0 |grep -Fx org.freedesktop.Platform/x86_64/26.08
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0
"""


def exigir(ok):
    if not ok:
        raise SystemExit("Carpeta, entorno o inventario inesperado / Unexpected directory, environment or inventory")


def carpeta(p):
    t=p.lstat()
    exigir(p.resolve()==p and stat.S_ISDIR(t.st_mode) and t.st_uid==os.getuid() and not t.st_mode&0o7022)


def archivo(p):
    t=p.lstat()
    exigir(p.resolve()==p and stat.S_ISREG(t.st_mode) and t.st_uid==os.getuid() and t.st_nlink==1
           and not t.st_mode&0o7022)
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def python(programa,*args):
    subprocess.run(["/usr/bin/python3","-B",BASE/programa,*args],check=True,cwd=BASE,env=AMBIENTE)


def aislado(operacion,destino,origen=None):
    """Only the disposable output folder is writable. Never run the package."""
    exigir(operacion in (PERMISOS,APLICACION,INSTALAR))
    carpeta(destino)
    orden=["/usr/bin/bwrap","--unshare-all","--die-with-parent","--new-session",
           "--ro-bind","/usr","/usr","--symlink","usr/lib","/lib","--symlink","usr/lib64","/lib64",
           "--symlink","usr/bin","/bin","--tmpfs","/etc","--proc","/proc","--dev","/dev",
           "--tmpfs","/tmp","--tmpfs","/run","--dir","/var","--symlink","../tmp","/var/tmp",
           "--bind",destino,"/destino"]
    if origen is not None:
        carpeta(origen)
        orden.extend(("--ro-bind",origen,"/carga"))
    if operacion==INSTALAR:
        carpeta(PLATAFORMA)
        orden.extend(("--ro-bind",PLATAFORMA,"/plataforma"))
    datos="/destino/data" if operacion==INSTALAR else "/tmp/data"
    entorno=dict(AMBIENTE,HOME="/tmp/home",XDG_DATA_HOME=datos,XDG_CACHE_HOME="/tmp/cache",
                 XDG_RUNTIME_DIR="/run/build",XDG_CONFIG_HOME="/tmp/config",GIO_USE_VFS="local",
                 FLATPAK_USER_DIR=datos+"/flatpak",FLATPAK_SYSTEM_DIR="/tmp/system")
    orden.extend(("--chdir","/tmp","--","/bin/bash","--noprofile","--norc","-c",INICIO+operacion))
    subprocess.run(orden,check=True,env=entorno,stdin=subprocess.DEVNULL)


def preparar():
    CARGA.mkdir(mode=0o700)
    python("util/portable.py","--flatpak",CARGA/"app/files/bin")
    sellar()


def sellar():
    # Also supports the fresh, audited payload from reconstruir.py --flatpak.
    for d in (CARGA,CARGA/"app",CARGA/"app/files",CARGA/"app/files/bin"):
        carpeta(d)
    exigir({p.name for p in (CARGA/"app").iterdir()}=={"files"})
    exigir({p.name for p in (CARGA/"app/files").iterdir()}=={"bin"})
    python("util/auditar.py",CARGA/"app/files/bin")
    python("util/flatpak.py","app",CARGA/"app")
    aislado(PERMISOS,CARGA/"app")
    print("CARGA_FLATPAK_OK",flush=True)


def cotejar():
    carpeta(CARGA)
    exigir({p.name for p in CARGA.iterdir()}=={"app"})
    d=CARGA/"app"
    carpeta(d)
    referencia=(BASE/"terceros/menu-flatpak.sha256").read_text("ascii").splitlines()
    esperado={s[66:]:s[:64] for s in referencia}
    exigir(len(esperado)==len(referencia)==3 and "metadata" in esperado)
    for ruta,h in list(esperado.items()):
        if ruta.startswith("files/share/"):
            esperado["export/"+ruta[6:]]=h
    for p in d.rglob("*"):
        t=p.lstat()
        if stat.S_ISDIR(t.st_mode):
            carpeta(p)
            continue
        exigir(stat.S_ISREG(t.st_mode))
        if p.is_relative_to(d/"files/bin"):
            continue
        ruta=str(p.relative_to(d))
        exigir(not t.st_mode&0o111 and ruta in esperado and archivo(p)==esperado.pop(ruta))
    exigir(not esperado)
    carpeta(CARGA/"app/files/bin")
    python("util/auditar.py",CARGA/"app/files/bin")
    print("COTEJO_FLATPAK_OK",flush=True)


def exportar():
    cotejar()
    SALIDA.mkdir(mode=0o700)
    aislado(APLICACION,SALIDA,CARGA)
    sumas="".join(archivo(SALIDA/n)+"  "+n+"\n" for n in FICHEROS)
    with (SALIDA/"SHA256SUMS").open("x",encoding="ascii") as f:
        f.write(sumas)
    print("PAQUETES_FLATPAK_OK",flush=True)


def probar():
    carpeta(SALIDA)
    sumas="".join(archivo(SALIDA/n)+"  "+n+"\n" for n in FICHEROS)
    exigir((SALIDA/"SHA256SUMS").lstat().st_size==len(sumas))
    archivo(SALIDA/"SHA256SUMS")
    exigir((SALIDA/"SHA256SUMS").read_text("ascii")==sumas)
    exigir(not os.path.lexists(ENSAYO))
    carpeta(PLATAFORMA)
    python("pruebas/despliegue.py","--plataforma")
    ENSAYO.mkdir(mode=0o700)
    with (ENSAYO/".ensayo-local").open("x",encoding="ascii") as f:
        f.write("PenguinFrameSorter-1.0\n")
    aislado(INSTALAR,ENSAYO,SALIDA)
    python("pruebas/despliegue.py")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("operacion",choices=("preparar","sellar","cotejar","exportar","probar","todo"))
    a=parser.parse_args()
    exigir(__debug__ and os.getuid()==os.geteuid()!=0 and BASE==Path.cwd() and sys.platform=="linux")
    os.umask(0o077)
    carpeta(BASE/"build")
    RAIZ.parent.mkdir(exist_ok=True,mode=0o700)
    carpeta(RAIZ.parent)
    RAIZ.mkdir(exist_ok=True,mode=0o700)
    carpeta(RAIZ)
    if a.operacion=="todo":
        preparar()
        exportar()
        probar()
    else:
        {"preparar":preparar,"sellar":sellar,"cotejar":cotejar,"exportar":exportar,"probar":probar}[a.operacion]()


if __name__=="__main__":
    main()
