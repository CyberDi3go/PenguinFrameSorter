#!/usr/bin/python3
"""B en Arch emulado por software, sin red, sin dispositivos ni carpetas compartidas.
Dos imágenes ext4 de laboratorio y, opcionalmente, otros tres ficheros de pruebas
generados por util/discos.py. Cada volumen de datos recibe una capa desechable.
"""
import os,subprocess,sys,stat,hashlib,shutil,tempfile,resource,re
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"util"))
from procedencia import sha
from virtualizacion import datos,destino
usr=destino/"usr"
binarios=usr/"bin"
bibliotecas=usr/"lib/x86_64-linux-gnu"
def entorno(temp):
    return {"PATH":"/usr/bin:/usr/sbin:/bin","HOME":"/inexistente","TMPDIR":str(temp),"LANG":"C",
       "LC_ALL":"C","TZ":"UTC","LD_LIBRARY_PATH":str(bibliotecas),"QEMU_MODULE_DIR":"/inexistente"}

def carpeta(nombre):
    if not re.fullmatch(r"vm-[0-9]{1,4}",nombre) or datos.resolve()!=datos:
        raise ValueError("Nombre de laboratorio no válido")
    return datos/nombre

def ext4(ruta,dir,mib,segundos=False):
    # Rechazar cualquier archivo preexistente. No se admiten dispositivos ni
    # rutas externas. La herramienta solo recibe el fichero regular recién creado.
    assert ruta.parent.parent==datos and ruta.resolve()==ruta
    with ruta.open("xb") as f:
        f.truncate(mib*1024*1024)
        assert stat.S_ISREG(os.fstat(f.fileno()).st_mode)
    opciones=["-I","128","-O","extent,metadata_csum,^extra_isize"] if segundos else ["-O","extent,metadata_csum"]
    subprocess.run([usr/"sbin/mke2fs","-q","-t","ext4","-b","4096","-m","0",*opciones,
              "-E","lazy_itable_init=1,lazy_journal_init=1","-d",dir,ruta],check=True,
              env=entorno(ruta.parent),stdin=subprocess.DEVNULL,timeout=400)
    if segundos:
        with ruta.open("rb") as f:
            f.seek(1024+88)
            assert int.from_bytes(f.read(2),"little")==128
        print("Disco de datos ext4 con inodos de 128 bytes comprobados en su superbloque")

def otras_imagenes(img,r):
    from discos import datos as origen,modulos,tam
    origen=origen/"verificado"
    assert origen.resolve()==origen
    entradas={k+".ko" for k in modulos}|{k+".img" for k in tam}
    assert set(p.name for p in origen.iterdir())==entradas|{"SHA256SUMS"}
    for k in (*entradas,"SHA256SUMS"):
        p=origen/k
        assert p.is_file() and p.resolve()==p and p.stat().st_nlink==1 and p.stat().st_uid==os.getuid()
    lineas=(origen/"SHA256SUMS").read_text().splitlines()
    assert len(lineas)==len(entradas) and {s[66:] for s in lineas}==entradas
    for k in sorted(entradas):
        archivo=origen/k
        if k.endswith(".ko"):
            destino=r/"ensayo"/k
            shutil.copyfile(archivo,destino)
        else:
            assert archivo.stat().st_size==tam[k[:-4]]*1024**2
            destino=img/k
            subprocess.run(["/usr/bin/cp","--sparse=always","--",archivo,destino],check=True)
        assert sha(destino)+"  "+k in lineas
    for n in ("principal","btrfs","xfs","exfat"):
        (r/n).mkdir(mode=0o755)
        (r/n).chmod(0o755)

def imagenes(img):
    nombres=["so.img","datos.img","vmlinuz"]
    if (img/"arranque.cpio").exists():
        assert not (img/"btrfs.img").exists()
        nombres.append("arranque.cpio")
    elif (img/"btrfs.img").exists():
        nombres+=["btrfs.img","xfs.img","exfat.img"]
    return nombres

def principal(nombre,app,so,segundos=False,sin_modelos=False,volumenes=False,corte=False):
    from caso_b import preparar
    from auditar import verificar
    img=carpeta(nombre)
    sistema=so/"root.x86_64"
    for p in (so,app):
        if not (p.resolve()==p and p.is_relative_to(base) and p.is_dir()):
            raise ValueError("Únicamente construcciones de laboratorio")
    assert sha(so/"vmlinuz")=="9a11541559fae300004c654b53be8e4ce95555870b36f5068267eb94cad45d19"
    verificar(app)
    img.mkdir(mode=0o700)
    shutil.copyfile(so/"vmlinuz",img/"vmlinuz")
    with tempfile.TemporaryDirectory(dir=img) as work:
        d=Path(work)
        r=d/"so"
        m=d/"datos"
        for k in ("dev","proc","sys","tmp","run","var","home","datos","usr/lib","usr/bin","usr/share/X11","etc","ensayo/lib"):
            (r/k).mkdir(parents=True,exist_ok=True)
        for k in ("lib64","lib"):
            (r/k).symlink_to("usr/lib")
        (r/"bin").symlink_to("usr/bin")
        # La glibc y las bibliotecas de sistema pertenecen al bootstrap oficial.
        for f in (sistema/"usr/lib").glob("*.so*"):
            if not f.is_file() or not f.resolve().is_relative_to(sistema):
                continue
            if f.is_symlink() and f.readlink().parent==Path("."):
                (r/"usr/lib"/f.name).symlink_to(f.readlink())
            else:
                shutil.copyfile(f,r/"usr/lib"/f.name)
        (r/"usr/lib/ld-linux-x86-64.so.2").chmod(0o700)
        shutil.copytree(sistema/"usr/lib/locale/C.utf8",r/"usr/lib/locale/C.utf8")
        shutil.copyfile(sistema/"usr/lib/os-release",r/"etc/os-release")
        (r/"etc/passwd").write_text("root:x:0:0::/root:/bin/false\nprueba:x:1000:1000::/home/prueba:/bin/false\n")
        (r/"etc/group").write_text("root:x:0:\nprueba:x:1000:\n")
        (r/"etc/nsswitch.conf").write_text("passwd: files\ngroup: files\nhosts: files\n")
        (r/"etc/hosts").write_text("")
        (r/"ensayo/pfsorter-solo-vm").touch()
        validador=("corte_vm.py" if corte else "volumenes_vm.py" if volumenes else
                   "precision_vm.py" if segundos else "invitado.py")
        shutil.copyfile(base/"pruebas"/validador,r/"ensayo/invitado.py")
        if volumenes:
            otras_imagenes(img,r)
        if segundos or volumenes or corte:
            from PIL import Image
            foto=Image.new("RGB",(280,128),(34,145,113))
            ex=Image.Exif()
            ex[36867]="2011:10:08 17:21:55"
            ex[37521]="8453"
            ex[36881]="+02:00"
            foto.save(r/"ensayo/con-exif.JPG",exif=ex)
            if corte:
                # Both inputs live on the guest's immutable root disk.
                origen=r/"corte"
                origen.mkdir(mode=0o700)
                shutil.copyfile(r/"ensayo/con-exif.JPG",origen/"primera.JPG")
                Image.new("RGB",(2048,1024),(64,121,192)).save(origen/"segunda.bmp")
                for i,p in enumerate(sorted(origen.iterdir())):
                    os.utime(p,ns=(1234567890123456790+i,1345678901234567890+i))
        shutil.copy(sistema/"usr/bin/bash",r/"usr/bin/bash")
        (r/"usr/bin/sh").symlink_to("bash")
        for a in ("xkbcomp","Xvfb"):
            shutil.copy(binarios/a,r/"usr/bin"/a)
        shutil.copytree(usr/"share/X11/xkb",r/"usr/share/X11/xkb")
        for f in ("libselinux.so.1","libnettle.so.8","libunwind.so.8","libpixman-1.so.0",
                  "libXfont2.so.2","libfontenc.so.1","libXtst.so.6","libXext.so.6","libxkbfile.so.1"):
            shutil.copyfile(bibliotecas/f,r/"ensayo/lib"/f)
        # A separate, guest-only control program drives the synthetic desktop.
        # The portable second stage cannot run a script supplied on the CLI.
        subprocess.run(["gcc","-O2","-fPIE","-pie","-fstack-protector-strong","-Wall","-Wextra","-Werror",
            "-Wl,-z,now,-z,relro,-z,noexecstack",base/"pruebas/verificador_vm.c",
            app/"nucleo/lib/libpython3.13.so.1.0","-o",r/"ensayo/verificador"],check=True)
        subprocess.run(["gcc","-O2","-static-pie","-fstack-protector-strong","-Wall","-Wextra","-Werror",
            *(["-DVOLUMENES_QA"] if volumenes else []),
            "-Wl,-z,now,-z,relro,-z,noexecstack","-s",base/"pruebas/inicio_vm.c","-o",r/"init"],check=True)
        # Los pesos externos son opcionales. Conservar también los puntos
        # de montaje vacíos del núcleo y el sello original de sus ficheros.
        excluir=(lambda p,n: ["modelos"] if Path(p)==app else []) if sin_modelos or volumenes or corte else None
        shutil.copytree(app,r/"PenguinFrameSorter 1.0-dev",ignore=excluir)
        if sin_modelos:
            assert not (r/"PenguinFrameSorter 1.0-dev/modelos").exists() and (r/"PenguinFrameSorter 1.0-dev/nucleo/modelos").is_dir()
            print("Escenario de fallo controlado. Sin paquete externo de modelos.")
        preparar(m)
        # La política rechaza de forma deliberada un bind de subdirectorio.
        # La fuente cabe en el disco inmutable, físicamente distinto del de datos.
        (m/"origen").rename(r/"origen")
        print("Creando dos imágenes locales de ext4 con material íntegramente sintético",flush=True)
        ext4(img/"so.img",r,1900)
        ext4(img/"datos.img",m,128,segundos)
    (img/"SHA256SUMS").write_text("".join(sha(img/n)+"  "+n+"\n" for n in imagenes(img)))
    print("Preparada máquina desechable",nombre,flush=True)

def iniciar_invitado(args,img,d,interrumpir=False,recuperar=False):
    with subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                          cwd=img,env=entorno(d)) as r:
        ok=recobrado=False
        for b in r.stdout:
            s=b.decode(errors="replace").strip()
            print(s,flush=True)
            if interrumpir and s=="CORTE_VM_BLOQUE_CONFIRMADO":
                # Only ever stop this just-started TCG guest. The caller has
                # supplied a private, disposable copy of the test data image.
                r.kill()
                assert r.wait()==-9
                return
            if s=="FIN_VM_PFSORTER=0 errno=0":
                ok=True
            if s=="CORTE_VM_RECUPERADO":
                recobrado=True
        assert r.wait()==0 and ok and not interrumpir and recuperar==recobrado

def ejecutar(nombre,corte=False,instrucciones=False):
    img=carpeta(nombre)
    assert img.resolve()==img and img.parent==datos and img.is_dir()
    u=str(os.getuid())
    assert u!="0" and Path("/proc/self/uid_map").read_text().split()==[u,u,"1"]
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    assert Path("/proc/1/cmdline").read_bytes().split(b"\0")[2].endswith(b"maquina.py")
    assert "/dev/kvm" not in str(img)
    ficheros=imagenes(img)
    for n in ficheros:
        p=img/n
        assert p.is_file() and not p.is_symlink() and p.stat().st_nlink==1 and p.stat().st_uid==os.getuid()
    sello=(img/"SHA256SUMS").read_text()
    def cotejar():
        assert sello=="".join(sha(img/n)+"  "+n+"\n" for n in ficheros)
    cotejar()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    with tempfile.TemporaryDirectory(dir=img) as d:
        args=[binarios/"qemu-system-x86_64","-no-user-config","-nodefaults","-display","none","-monitor","none",
              "-serial","stdio","-no-reboot","-nic","none","-m","4096","-cpu","max","-smp","2",
              "-machine","pc,accel=tcg","-L",usr/"share/qemu","-bios",usr/"share/seabios/bios-256k.bin",
              "-sandbox","on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny",
              "-kernel",img/"vmlinuz","-append","root=/dev/vda rootfstype=ext4 ro init=/init console=ttyS0 quiet loglevel=3 panic=2",
              "-drive","file=so.img,if=virtio,format=raw,readonly=on",
              "-drive","file=datos.img,if=virtio,format=raw,snapshot=on"]
        if instrucciones:
            # A second functional control for CPUs emulated in software.
            # The normal guest stays on real time. Never use this mode for
            # throughput, latency, expiry or recovery measurements.
            assert not corte
            args[args.index("-smp")+1]="1"
            args[args.index("-machine")+1]="pc"
            args+=["-accel","tcg,thread=single","-icount","shift=0,align=off,sleep=off"]
            print("Control funcional con reloj de instrucciones TCG y una CPU virtual. Sin mediciones de duración.",flush=True)
        if "arranque.cpio" in ficheros:
            from linux_debian import FIRMAS
            assert not corte and sha(img/"vmlinuz")==FIRMAS["vmlinuz"]
            args+=["-initrd","arranque.cpio"]
        else:
            for n in ficheros[3:]:
                args+=["-drive","file="+n+",if=virtio,format=raw,snapshot=on"]
        print("Máquina TCG sin NIC, monitor, portapapeles, carpetas ni discos del equipo",flush=True)
        if corte:
            assert len(ficheros)==3 and args[-1]=="file=datos.img,if=virtio,format=raw,snapshot=on"
            copia=Path(d)/"reinicio.img"
            assert copia.parent.parent==img and copia.resolve()==copia
            with (img/"datos.img").open("rb") as f, copia.open("xb") as g:
                shutil.copyfileobj(f,g,1<<20)
            assert sha(copia)==sha(img/"datos.img")
            def necesita_recuperar():
                with copia.open("rb") as f:
                    f.seek(1024+56)
                    assert f.read(2)==b"\x53\xef"  # ext4
                    f.seek(1024+96)
                    return bool(int.from_bytes(f.read(4),"little") & 4)
            assert not necesita_recuperar()
            args[-1]="file="+str(copia.relative_to(img))+",if=virtio,format=raw,cache=writeback"
            iniciar_invitado(args,img,d,interrumpir=True)
            assert necesita_recuperar()
            print("Interrupción forzada del invitado. ext4 requiere recuperación. Segundo arranque.",flush=True)
            iniciar_invitado(args,img,d,recuperar=True)
        else:
            iniciar_invitado(args,img,d)
    cotejar()
    print("ARCH_VM_OK · imágenes externas intactas tras descartar las capas temporales",len(ficheros)-1,flush=True)

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or Path.cwd()!=base or any(c in str(base) for c in ",\n"):
        raise SystemExit(1)
    os.umask(0o077)
    if len(sys.argv)==5 and sys.argv[1] in ("crear","crear-segundos","crear-sin-modelos","crear-volumenes","crear-corte"):
        principal(sys.argv[2],base/sys.argv[3],base/sys.argv[4],
                  sys.argv[1]=="crear-segundos",sys.argv[1]=="crear-sin-modelos",sys.argv[1]=="crear-volumenes",
                  sys.argv[1]=="crear-corte")
    elif len(sys.argv)==3 and sys.argv[1] in ("probar","probar-corte","probar-instrucciones"):
        ejecutar(sys.argv[2],sys.argv[1]=="probar-corte",sys.argv[1]=="probar-instrucciones")
    else:
        raise SystemExit(2)
