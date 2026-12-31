#!/usr/bin/python3
"""Flatpak instalado por un usuario ficticio en un invitado QEMU TCG.

Only the throwaway installation created under build/flatpak/actualizacion/verificacion
is eligible. Never export, copy, or inspect a real Flatpak home. No host
services, devices, user files, or network in the guest. See COMPILAR.md.
"""
import argparse
from pathlib import Path
import os,shutil,subprocess,sys,stat,tempfile,tarfile,re
base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base/"pruebas"),str(base/"util")]
from maquina import carpeta,ext4,imagenes,sha
from procedencia import datos as deb,indice,bloquear,comprobar
b=base/"build/flatpak"
u="usr/lib/x86_64-linux-gnu"
nombres={"strace","flatpak","dbus-daemon","bwrap","bash","xdg-dbus-proxy","env","id","true","false"}

def insumos_firmados():
    registro=base/"terceros/flatpak-laboratorio.tsv"
    lineas=registro.read_text().splitlines()[1:]
    solicitados={s.split("\t")[0] for s in lineas}
    v=indice(False,solicitados)
    assert len(v)==len(lineas) and v.keys()==solicitados
    with tempfile.TemporaryDirectory(dir=b) as t:
        ref=Path(t)/"cotejo"
        bloquear([v[k] for k in sorted(v)],ref)
        assert registro.read_bytes()==ref.read_bytes()
    for k in sorted(v):
        assert comprobar(v[k]),k
    return lineas


def poblar(root,libdir):
    for k in ("dev","proc","sys","tmp","run","var","home","datos",u,"usr/lib64","usr/libexec","usr/bin","usr/share/X11","etc","ensayo/lib"):
        (root/k).mkdir(parents=True,exist_ok=True)
    for k in ("lib64","lib","bin"):
        (root/k).symlink_to("usr/"+k)
    (root/"usr/bin/sh").symlink_to("bash")
    (root/"usr/lib64/ld-linux-x86-64.so.2").symlink_to("../lib/x86_64-linux-gnu/ld-linux-x86-64.so.2")
    for s in insumos_firmados():
        k,ver,ar,src,vr,origen,h,ruta=s.split("\t")
        assert re.fullmatch(r"[a-f0-9]{64}",h)
        paquete=deb/"debs"/(h+".deb")
        assert not paquete.is_symlink() and paquete.resolve()==paquete
        with subprocess.Popen(["dpkg-deb","--fsys-tarfile",paquete],stdout=subprocess.PIPE) as p:
            with tarfile.open(fileobj=p.stdout,mode="r|") as t:
                for m in t:
                    n=Path(m.name)
                    if n.is_absolute() or ".." in n.parts:raise ValueError(n)
                    if not ((n.parent==Path(u) and ".so" in n.name) or (n.parent==Path("usr/bin") and n.name in nombres)
                            or n.is_relative_to("usr/lib/locale/C.utf8") or n==Path("usr/lib/os-release")):continue
                    a=root/n
                    a.parent.mkdir(parents=True,exist_ok=True)
                    if m.isfile():
                        with t.extractfile(m) as f,a.open("xb") as g:shutil.copyfileobj(f,g)
                        a.chmod(0o755 if m.mode&0o100 else 0o644)
                    elif m.issym():
                        assert Path(m.linkname).parent==Path(".")
                        a.symlink_to(m.linkname)
            p.stdout.read()
            assert p.wait()==0
    assert all((root/"usr/bin"/n).is_file() for n in ("flatpak","dbus-daemon","bash","bwrap"))
    assert (root/u/"ld-linux-x86-64.so.2").exists()
    (root/"etc/os-release").symlink_to("../usr/lib/os-release")
    (root/"etc/nsswitch.conf").write_text("passwd: files\ngroup: files\nhosts: files\n")
    (root/"etc/passwd").write_text("root:x:0:0::/root:/bin/false\nprueba:x:1000:1000::/datos/home:/bin/false\n")
    (root/"etc/group").write_text("root:x:0:\nprueba:x:1000:\n")
    (root/"etc/hosts").write_text("")
    (root/"etc/machine-id").write_text("83fa8482ace549648f4975995629cd54\n")
    (root/"ensayo/pfsorter-solo-vm").touch()
    (root/"ensayo/bus.conf").write_text("""<busconfig>
    <type>system</type><listen>unix:path=/datos/run/system-test</listen>
    <auth>EXTERNAL</auth>
    <policy context="default"><allow user="1000"/><allow own="*"/><allow send_destination="*"/><allow receive_sender="*"/></policy>
    </busconfig>
    """)
    shutil.copyfile(base/"pruebas/invitado_flatpak.sh",root/"ensayo/invitado.sh")
    shutil.copyfile(base/"pruebas/invitado.py",root/"ensayo/invitado.py")
    shutil.copyfile(base/"pruebas/huella_gestor.py",root/"ensayo/huella_gestor.py")
    (root/"ensayo/flatpak-prueba").touch()
    from maquina import bibliotecas,binarios,usr
    for a in ("xkbcomp","Xvfb"):
        shutil.copy(binarios/a,root/"usr/bin"/a)
    shutil.copytree(usr/"share/X11/xkb",root/"usr/share/X11/xkb")
    for f in ("libselinux.so.1","libnettle.so.8","libunwind.so.8","libpixman-1.so.0",
              "libXfont2.so.2","libfontenc.so.1","libXtst.so.6","libXext.so.6","libxkbfile.so.1"):
        shutil.copyfile(bibliotecas/f,root/"ensayo/lib"/f)
    subprocess.run(["gcc","-O2","-fPIE","-pie","-fstack-protector-strong","-Wall","-Wextra","-Werror",
        "-Wl,-z,now,-z,relro,-z,noexecstack",base/"pruebas/verificador_vm.c",
        libdir/"libpython3.13.so.1.0","-o",root/"ensayo/verificador"],check=True)
    subprocess.run(["gcc","-O2","-static-pie","-fstack-protector-strong","-D_FORTIFY_SOURCE=3","-Wall","-Wextra","-Werror",
            "-Wl,-z,now,-z,relro,-z,noexecstack","-s",base/"pruebas/inicio_flatpak.c","-o",root/"init"],check=True)
    for k in ("strace","flatpak","bash","dbus-daemon","bwrap"):
        p=root/"usr/bin"/k
        r=subprocess.run([root/u/"ld-linux-x86-64.so.2","--library-path",root/u,"--list",p],capture_output=True,env={})
        for l in r.stdout.decode().splitlines():
            if "=>" in l and "ld-linux-x86-64" not in l:
                assert "=> "+str(root/u)+"/" in l,l
        assert r.returncode==0,r.stderr[:90]
    for k in ("Xvfb","xkbcomp","/ensayo/verificador"):
        candidato=root/k.lstrip("/") if k.startswith("/") else root/"usr/bin"/k
        rutas=":".join(str(p) for p in (root/"ensayo/lib",libdir,root/u))
        p=subprocess.run([root/u/"ld-linux-x86-64.so.2","--library-path",rutas,"--list",candidato],capture_output=True,env={})
        for l in p.stdout.decode().splitlines():
            if "=>" in l and "ld-linux-x86-64" not in l:
                if not any("=> "+f+"/" in l for f in rutas.split(":")):
                    print("Requiere añadir ",l.split("=>")[0].strip(),flush=True)
                    raise ValueError("Dependencia de la pantalla")
        assert p.returncode==0,p.stderr[:120]
    print("Cargador y dependencias oficiales de las cuatro herramientas y pantalla cotejados",flush=True)

def crear(nombre,debian,traza,perfiles=False,buscar=False):
    assert not buscar or (traza and not perfiles)
    assert __debug__ and os.getuid()==os.geteuid()==1000 and Path.cwd()==base and b.resolve()==b
    img=carpeta(nombre)
    img.mkdir(mode=0o700)
    if debian:
        from linux_debian import preparar as arranque
        arranque(img,base/"build/arranque-debian")
    else:
        kernel=base/"build/autenticado2/vmlinuz"
        assert sha(kernel)=="9a11541559fae300004c654b53be8e4ce95555870b36f5068267eb94cad45d19"
        shutil.copyfile(kernel,img/"vmlinuz")
    with tempfile.TemporaryDirectory(dir=img) as work:
        d=Path(work)
        so=d/"root"
        datos=d/"datos"
        datos.mkdir()
        for k in ("home","data","config","cache","run","system"):
            (datos/k).mkdir(mode=0o700)
        (datos/"home/.pf-local").touch()
        (datos/"home/Extra").mkdir(mode=0o700)
        from caso_b import preparar
        muestra=datos/"home/Muestra local"
        preparar(muestra)
        for k,n in (("origen","Álbum de ensayo"),("catalogo","Catalogos"),("copias","Copias")):
            (muestra/k).rename(muestra/n)
        # Private installation of a local build. Preserve the OSTree hardlinks.
        from despliegue import lugar,cotejar
        fuente=lugar()
        subprocess.run(["/usr/bin/cp","-a","--",fuente,datos/"data/flatpak"],check=True)
        # A separate stage for the extra probe. The GUI uses the installed
        # application without this override in the final acceptance run.
        instalacion=(datos/"data/flatpak/app/local.pfsorter.PenguinFrameSorter/current/active/files").resolve()
        assert instalacion.is_relative_to(datos) and instalacion.is_dir()
        cotejar(datos/"data/flatpak")
        origen=instalacion
        libdir=origen/"bin/nucleo/lib"
        poblar(so,libdir)
        if traza:
            (so/"ensayo/observar-red").touch()
        if buscar:
            (so/"ensayo/consulta-lectura").touch()
        if perfiles:
            (so/"ensayo/inicios-sin-analisis").touch()
        etapa=datos/"evaluacion"
        shutil.copytree(origen,etapa,copy_function=os.link)
        (etapa/".ensayo-privado-pf").touch(exist_ok=False)
        shutil.copyfile(base/"pruebas/cercas_flatpak.py",etapa/"cercas.py")
        subprocess.run(["gcc","-O2","-fPIE","-pie","-fstack-protector-strong","-Wall","-Wextra","-Werror",
            "-Wl,-z,now,-z,relro,-z,noexecstack,--disable-new-dtags,-rpath,/app/bin/nucleo/lib",base/"pruebas/testigo_flatpak.c",
            origen/"bin/nucleo/lib/libpython3.13.so.1.0","-o",etapa/"bin/testigo"],check=True)
        cargador=so/u/"ld-linux-x86-64.so.2"
        p=subprocess.run([cargador,"--library-path",str(libdir)+":"+str(so/u),"--list",etapa/"bin/testigo"],
                         capture_output=True,env={})
        assert p.returncode==0
        for linea in p.stdout.decode().splitlines():
            if "=>" in linea and "ld-linux-x86-64" not in linea:
                assert any("=> "+str(l)+"/" in linea for l in (libdir,so/u))
        print("Instalación cotejada. Sonda de permisos separada del programa instalado.",flush=True)
        ext4(img/"so.img",so,320)
        ext4(img/"datos.img",datos,2350)
    (img/"SHA256SUMS").write_text("".join(sha(img/n)+"  "+n+"\n" for n in imagenes(img)))
    print("Preparada máquina",nombre,flush=True)
if __name__=="__main__":
    os.umask(0o077)
    p=argparse.ArgumentParser()
    p.add_argument("maquina")
    p.add_argument("--debian",action="store_true")
    p.add_argument("--traza",action="store_true")
    p.add_argument("--perfiles",action="store_true",help="Additional GUI checks without analysis using 0, 1 or 2 folder grants")
    p.add_argument("--buscar",action="store_true",help="Run a read-only two-query search instead of library and export")
    args=p.parse_args()
    if args.buscar and (not args.traza or args.perfiles):
        p.error("--buscar requires --traza and cannot be combined with --perfiles")
    crear(args.maquina,args.debian,args.traza,args.perfiles,args.buscar)
