"""Construir un arranque mínimo Debian 13 para el invitado de prueba.

The kernel, modules, BusyBox and initramfs are used only inside a sealed
TCG guest. Never run or install them on the host. There is no network
client and no signing key in this test utility. See COMPILAR.md.
"""
from pathlib import Path
import hashlib,lzma,os,stat,subprocess,sys,tarfile

base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"util"))
from procedencia import indice,bloquear,archivo,comprobar,sha
VERSION="6.12.122+deb13-amd64"
PAQUETES=["busybox-static","linux-image-"+VERSION,"linux-image-amd64"]
FIRMAS={
    "vmlinuz":"13ded5fca1b02fa7d147024193ada49840330bbd75383be2559ad0d68a49a04b",
    "busybox":"7ae95c260622412ceba6eb9f45d68f616cdc091a1d71d6c0a08b5875bb2c31dd",
    "virtio_blk.ko":"74eb563e0f83cfc252d2d4c48c77f04e058577572dd28890974fdce559f5e379",
    "crc32c_generic.ko":"6df8fd502efd45d6a81c5e4e7393bc1744b24cd9c77012333da83646cc39ea5f",
    "crc16.ko":"2a21a97a1fc829e4713e47aa8084043610ad1ac3ad912439be4c17d9f0efc553",
    "mbcache.ko":"38b257f4f617ffce486a660f22808b3194b8c91ccdaf876a71ef2521d63e24b6",
    "jbd2.ko":"5f3d157fea25f59b59fba76435b820f3ec3c615b4af7fcf2ba9d7f475496ee4e",
    "ext4.ko":"073f961c8b4bd77930b21a0c8d68f927856fd2ddacad10b9c1635dc57607bfd9",
}
INICIO=b"""#!/bin/busybox sh
set -eu
[ "$$" = 1 ] && [ -f /pfsorter-arranque-desechable ] || exit 201
b=/bin/busybox
[ "$("$b" uname -r)" = "6.12.122+deb13-amd64" ] || exit 202
echo 'Debian 13, initramfs de prueba'
"$b" mount -t devtmpfs dev /dev
"$b" mount -t proc proc /proc
for m in virtio_blk crc32c_generic crc16 mbcache jbd2 ext4
do
    "$b" insmod "/lib/$m.ko"
done
n=0
while [ ! -b /dev/vda ] || [ ! -b /dev/vdb ]
do
    n=$((n+1))
    [ "$n" -lt 40 ] || exit 204
    "$b" sleep 1
done
"$b" mount -r -t ext4 /dev/vda /so
[ -f /so/ensayo/pfsorter-solo-vm ] || exit 205
"$b" umount /proc
"$b" umount /dev
exec /bin/busybox switch_root /so /init
"""

def extraer(destino):
    """Read only the eight pinned members of the authenticated package pair."""
    import tempfile
    assert __debug__ and os.getuid()!=0 and Path.cwd()==base
    assert destino.parent==base/"build" and destino.resolve()==destino
    p=indice(False,set(PAQUETES))
    with tempfile.TemporaryDirectory(dir=destino.parent) as tmp:
        lista=Path(tmp)/"nucleo.tsv"
        bloquear([p[k] for k in sorted(PAQUETES)],lista)
        assert lista.read_bytes()==(base/"terceros/nucleo-debian.tsv").read_bytes()
    archivos={}
    for k in PAQUETES:
        f=archivo(p[k])
        assert f.resolve()==f and comprobar(p[k])
        with subprocess.Popen(["/usr/bin/dpkg-deb","--fsys-tarfile",f],stdout=subprocess.PIPE) as proc:
            with tarfile.open(fileobj=proc.stdout,mode="r|") as t:
                for m in t:
                    if not m.isfile():
                        continue
                    a=Path(m.name)
                    assert not a.is_absolute() and ".." not in a.parts
                    nombre=a.name.removesuffix(".xz")
                    if str(a)=="boot/vmlinuz-"+VERSION:
                        nombre="vmlinuz"
                    elif str(a) in ("bin/busybox","usr/bin/busybox"):
                        nombre="busybox"
                    elif nombre not in FIRMAS or not nombre.endswith(".ko") or VERSION not in a.parts:
                        continue
                    assert nombre not in archivos and m.size<32<<20
                    with t.extractfile(m) as parte:
                        datos=parte.read()
                    if a.suffix==".xz":
                        datos=lzma.decompress(datos,memlimit=128<<20)
                    assert hashlib.sha256(datos).hexdigest()==FIRMAS[nombre]
                    archivos[nombre]=datos
            proc.stdout.read()
            assert proc.wait()==0
    assert archivos.keys()==FIRMAS.keys()
    destino.mkdir(mode=0o700)
    for nombre,contenido in archivos.items():
        with (destino/nombre).open("xb") as f:
            f.write(contenido)
    print("Ocho componentes de arranque cotejados con los paquetes de Debian para el invitado.")

def preparar(img,insumos):
    assert __debug__ and os.getuid()!=0 and img.resolve()==img and img.parent==base/"build/maquina"
    for nombre,h in FIRMAS.items():
        f=insumos/nombre
        assert f.resolve()==f and f.is_file() and sha(f)==h
    datos=bytearray()
    def alinear():
        datos.extend(b"\0"*(-len(datos)%4))
    def agregar(n,modo,contenido=b""):
        ruta=n.encode("ascii")+b"\0"
        campos=[len(datos)+1,modo,0,0,1,0,len(contenido),0,1,0,0,len(ruta),0]
        datos.extend(b"070701"+"".join("%08x"%v for v in campos).encode("ascii")+ruta)
        alinear()
        datos.extend(contenido)
        alinear()
    for n in ("bin","dev","lib","proc","so"):
        agregar(n,stat.S_IFDIR|0o755)
    agregar("pfsorter-arranque-desechable",stat.S_IFREG|0o400)
    agregar("init",stat.S_IFREG|0o700,INICIO)
    agregar("bin/busybox",stat.S_IFREG|0o700,(insumos/"busybox").read_bytes())
    for n in FIRMAS:
        if n.endswith(".ko"):
            agregar("lib/"+n,stat.S_IFREG|0o400,(insumos/n).read_bytes())
    agregar("TRAILER!!!",0)
    datos.extend(b"\0"*(-len(datos)%512))
    with (img/"vmlinuz").open("xb") as f:
        f.write((insumos/"vmlinuz").read_bytes())
    with (img/"arranque.cpio").open("xb") as f:
        f.write(datos)

if __name__=="__main__":
    os.umask(0o077)
    extraer(base/"build/arranque-debian")
