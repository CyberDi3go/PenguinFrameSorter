#!/usr/bin/python3
"""K con journald de Arch en una raíz sintética, sin diario ni servicios del anfitrión.
Solo se entra desde unshare -cmfinp --mount-proc --keep-caps --propagation private.
"""
from pathlib import Path
import os,sys,stat,subprocess,ctypes as C,secrets,shutil,time,socket,contextlib

base=Path(__file__).resolve().parents[1]
so=base/"build/arch/root.x86_64"
raiz=base/"build/arch/labfs"
machine="d"+secrets.token_hex(16)[1:]
lib=C.CDLL(None,use_errno=True)
def exigir(x):
    if x: raise OSError(C.get_errno(),os.strerror(C.get_errno()))
def validar():
    u=os.getuid()
    if not __debug__ or u==0 or Path("/proc/self/uid_map").read_text().split()!=[str(u),str(u),"1"]:
        raise RuntimeError("Se necesita un usuario sin privilegios aislado")
    assert base.name=="PenguinFrameSorter" and base==Path.cwd() and raiz.resolve()==raiz
    assert "CapEff:\t000001ffffffffff" in Path("/proc/self/status").read_text()
    assert Path("/proc/1/cmdline").read_bytes().split(b"\0")[2].endswith(b"diario.py")
    assert list(Path("/sys/class/net").glob("lo")) or "lo:" in Path("/proc/net/dev").read_text()
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
def tmp(p,tam):
    exigir(lib.mount(b"tmpfs",os.fsencode(p),b"tmpfs",6,("size="+tam+",mode=0755").encode()))
def bind(de,a):
    exigir(lib.mount(os.fsencode(de),os.fsencode(a),None,4096,None))
def entrar():
    if not os.path.ismount(raiz) or not (raiz/"etc/solo-ensayo-efimero").exists():
        os._exit(199)
    os.chdir(raiz)
    os.chroot(".")
    os.chdir("/")
def hijo():
    validar()
    assert (raiz/"etc/solo-ensayo-efimero").exists() and os.path.ismount(raiz)
    exigir(lib.mount(os.fsencode(raiz),os.fsencode(raiz),None,4096|16384,None))
    os.chdir(raiz)
    exigir(lib.syscall(155,b".",b"antes"))
    os.chdir("/")
    exigir(lib.umount2(b"/antes",2))
    p="/Aplicacion/PenguinFrameSorter"
    os.execve(p,[p],{"PFSORTER_QA":os.environ["PFSORTER_QA"]})
def preparar(carpeta):
    validar()
    assert os.getpid()==1 and not os.path.ismount(raiz)
    tmp(raiz,"1800M")
    tmp("/dev/shm","1500M")
    for nombre in ("tmp","run/systemd/journal","run/log/journal","var/log","etc/systemd","proc","usr","dev/shm","home","antes"):
        (raiz/nombre).mkdir(parents=True,exist_ok=True)
    for nombre in ("lib64","lib","bin","sbin"):
        (raiz/nombre).symlink_to("usr/"+("lib" if nombre.startswith("lib") else "bin"))
    for nombre in ("dev/null","dev/zero","dev/urandom","dev/random"):
        (raiz/nombre).touch()
        bind("/"+nombre,raiz/nombre)
    bind("/dev/shm",raiz/"dev/shm")
    bind("/proc",raiz/"proc")
    bind(so/"usr",raiz/"usr")
    exigir(lib.mount(None,os.fsencode(raiz/"usr"),None,4096|32|7|int(os.statvfs(raiz/"usr").f_flag&0x1c0e),None))
    assert os.statvfs(raiz/"usr").f_flag&os.ST_RDONLY
    for nombre in ("passwd","group","os-release"):
        shutil.copyfile(so/"etc"/nombre,raiz/"etc"/nombre) if nombre!="os-release" else shutil.copyfile(so/"usr/lib/os-release",raiz/"etc/os-release")
    (raiz/"dev/log").symlink_to("../run/systemd/journal/dev-log")
    (raiz/"etc/machine-id").write_text(machine+"\n")
    (raiz/"etc/solo-ensayo-efimero").touch()
    (raiz/"etc/systemd/journald.conf").write_text("""[Journal]
Storage=volatile
Seal=no
Compress=no
ReadKMsg=no
ForwardToSyslog=yes
ForwardToConsole=no
ForwardToKMsg=no
ForwardToWall=no
RuntimeMaxUse=24M
""")
    if carpeta:
        assert (carpeta/"nucleo/app/inspector.py").is_file()
        shutil.copytree(carpeta,raiz/"Aplicacion")

env={"PATH":"/usr/bin","LANG":"C","HOME":"/home","SYSTEMD_LOG_TARGET":"console","SYSTEMD_COLORS":"0","SYSTEMD_PAGER":"cat"}
def cliente():
    c=subprocess.run(["/usr/bin/journalctl","--no-pager","-a","-o","export","--directory=/run/log/journal/"+machine],
           preexec_fn=entrar,env=env,capture_output=True,timeout=10)
    if c.returncode:
        raise RuntimeError("No se pudo leer el diario de prueba")
    return c.stdout
def comprobar(oyente,mensaje,revisar):
    local=raiz/"run/systemd/journal"
    assert stat.S_ISSOCK((local/"dev-log").lstat().st_mode)
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as emisor:
        emisor.sendto(b"<14>laboratorio: "+mensaje,str(local/"dev-log"))
    datos=[]
    t=time.monotonic()
    oyente.settimeout(.22)
    while time.monotonic()-t<6:
        try:
            datos.append(oyente.recv(2097152))
            if mensaje in datos[-1]:
                break
        except socket.timeout:
            continue
    flujo=b"\n".join(datos)
    assert mensaje in flujo,"No se recibió el control de syslog"
    for i in range(10):
        salida=cliente()
        if mensaje in salida:
            break
        time.sleep(.15)
    assert mensaje in salida,"No se recibió el control de journald"
    assert revisar(flujo)==revisar(salida)==0
    return salida.count(b"__CURSOR="),len(datos)
def ejecutar(carpeta):
    preparar(carpeta)
    ruta=raiz/"run/systemd/journal"
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as oyente:
        oyente.bind(str(ruta/"syslog"))
        j=subprocess.Popen(["/usr/lib/systemd/systemd-journald"],env=env,preexec_fn=entrar,
                  stdin=subprocess.DEVNULL,stderr=subprocess.PIPE,stdout=subprocess.PIPE)
        try:
            for i in range(100):
                if j.poll() is not None:
                    print("Diario sintético no iniciado",j.returncode,j.stderr.read()[-720:] if not carpeta else b"")
                    raise RuntimeError("No se inició el diario")
                if (ruta/"dev-log").is_socket():
                    break
                time.sleep(.05)
            counts=comprobar(oyente,b"inicio-"+secrets.token_hex(6).encode(),lambda b:0)
            print("Journald privado de Arch y receptor syslog iniciados. Controles positivos correctos",counts,flush=True)
            if carpeta:
                import texto
                def verificar(modo,frases):
                    verificar.revisar=texto.busqueda(frases)
                    n=comprobar(oyente,b"fin-"+secrets.token_hex(6).encode(),verificar.revisar)
                    print("K",modo,"diario y syslog sintéticos · controles positivos 2 · coincidencias 0",flush=True)
                orden=["/usr/bin/unshare","-cm","--keep-caps","--propagation","private",sys.executable,"-B",__file__,"hijo"]
                if "--previa" in sys.argv:
                    import caso_b
                    with texto.Laboratorio(orden) as l:
                        caso_b.preparar(l.base)
                        ensayo=subprocess.run(orden,env={"PFSORTER_QA":l.nombre},capture_output=True,timeout=140)
                        print("Ensayo previo",ensayo.returncode,ensayo.stderr[-800:] if ensayo.returncode else b"")
                        assert not ensayo.returncode and b"INTEGRACION_OK" in ensayo.stderr
                        return
                if "--busqueda" in sys.argv:
                    import privacidad_busqueda
                    privacidad_busqueda.run(orden,verificar)
                else:
                    texto.run(orden,verificar)
        finally:
            if j.poll() is None:
                j.terminate()
            out,err=j.communicate(timeout=10)
        if carpeta:
            assert verificar.revisar(out+err)==0
            diarios=[p for p in (raiz/"run/log/journal").rglob("*") if p.is_file()]
            assert diarios and not any(verificar.revisar(p.read_bytes()) for p in diarios)
            print("K · Archivos de diario sin compresión",len(diarios),"· coincidencias 0")
            assert not [p for d in ("var/log","tmp","home") for p in (raiz/d).rglob("*") if p.is_file()]
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="hijo":
        hijo()
    else:
        ejecutar(Path(sys.argv[-1]) if len(sys.argv)>1 else None)
