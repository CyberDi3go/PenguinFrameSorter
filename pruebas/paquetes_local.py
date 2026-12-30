"""Verify the Flatpak builder's checks using synthetic trees. No real installation."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"util"))
import paquetes as p


def preparar(base):
    p.BASE=base
    p.CARGA=base/"carga"
    p.SALIDA=base/"salida"
    p.ENSAYO=base/"verificacion"
    base.mkdir()
    (base/"terceros").mkdir()
    (p.CARGA/"app/files/bin").mkdir(parents=True)
    for k,nombre in (("app","menu-flatpak"),("base","base-flatpak")):
        archivos=["metadata"]
        if k=="base":
            archivos+=["usr/lib64/ld-linux-x86-64.so.2"]+[f"usr/lib/muestra{i}" for i in range(15)]
        else:
            archivos+=["files/share/icono","files/share/menu"]
        inventario=[]
        for s in archivos:
            d=p.CARGA/k/s
            d.parent.mkdir(parents=True,exist_ok=True)
            d.write_text("test")
            if s.startswith("usr/lib64/"):
                d.chmod(0o755)
            inventario.append(p.archivo(d)+"  "+s.replace("usr/","files/")+"\n")
            if s.startswith("files/"):
                e=p.CARGA/k/("export/"+s[6:])
                e.parent.mkdir(parents=True,exist_ok=True)
                e.write_text("test")
        (base/"terceros"/(nombre+".sha256")).write_text("".join(inventario))
    p.SALIDA.mkdir()
    lista=""
    for n in p.FICHEROS:
        (p.SALIDA/n).write_text("test")
        lista+=p.archivo(p.SALIDA/n)+"  "+n+"\n"
    (p.SALIDA/"SHA256SUMS").write_text(lista)


def rechaza(f):
    with patch.object(subprocess,"run") as invocado:
        try:
            f()
        except (SystemExit,OSError):
            assert not invocado.called
            return
    raise AssertionError("Faltó rechazo previo")


def comprobar():
    with tempfile.TemporaryDirectory(dir="/dev/shm") as d:
        raiz=Path(d)
        preparar(raiz/"bien")
        with patch.object(subprocess,"run") as ejecutar:
            p.cotejar()
            p.probar()
            assert len(ejecutar.call_args_list)==3
            llamada=ejecutar.call_args_list[1]
            args=llamada.args[0]
            assert args[0]=="/usr/bin/bwrap" and "--unshare-all" in args
            assert args.count("--bind")==1 and args[args.index("--bind")+1]==p.ENSAYO
            assert args[-1]==p.INICIO+p.INSTALAR and "--share-net" not in args
            entorno=llamada.kwargs["env"]
            assert entorno["FLATPAK_USER_DIR"]=="/destino/data/flatpak"
            assert entorno["HOME"]=="/tmp/home" and "DISPLAY" not in entorno
            assert "DBUS_SESSION_BUS_ADDRESS" not in entorno
        rechaza(p.probar)
        for i in range(12):
            base=raiz/str(i)
            preparar(base)
            b=p.CARGA/"app"
            m=b/"metadata"
            if i==0: m.write_text("[Context]\nshared=network;\n")
            if i==1: m.chmod(0o755)
            if i==2: (b/"files/share/icono").chmod(0o622)
            if i==3: (b/"export/share/menu").write_text("diferente")
            if i==4: (p.CARGA/"base/usr/extra").write_text("no")
            if i==5: (base/"otro").hardlink_to(m)
            if i==6: (p.CARGA/"otra").mkdir()
            if i==7: (b/"archivo").symlink_to(m)
            if i==8: (b/"alias").symlink_to(b/"files",target_is_directory=True)
            if i==9: (p.CARGA/"base/usr/lib64/ld-linux-x86-64.so.2").chmod(0o600)
            if i==10: (b/"export/share/icono").rename(base/"omitido")
            if i==11: os.mkfifo(b/"especial")
            rechaza(p.exportar)
            assert not p.ENSAYO.exists()
        for i in range(5):
            preparar(raiz/f"mal{i}")
            paquete=p.SALIDA/p.FICHEROS[0]
            if i==0: paquete.write_text("cambiado")
            if i==1: paquete.chmod(0o666)
            if i==2: (p.SALIDA/"SHA256SUMS").write_text("no")
            if i==3: (p.BASE/"enlace").hardlink_to(paquete)
            if i==4:
                paquete.rename(p.BASE/"movido")
                paquete.symlink_to(p.BASE/"movido")
            rechaza(p.probar)
            assert not p.ENSAYO.exists()
    print("PAQUETES_LOCAL_OK · 18 rechazos, entorno privado y cero instalaciones reales.")


if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el laboratorio aislado")
    os.umask(0o077)
    comprobar()
