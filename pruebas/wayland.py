"""Weston sin salidas físicas y Xwayland rootful. Prueba aislada del constructor."""
from pathlib import Path
import tempfile,subprocess,secrets,os,time,contextlib,hashlib,stat
base=Path(__file__).resolve().parents[1]
binario=base/"build/wayland/herramientas"

def recinto():
    u=str(os.getuid())
    assert __debug__ and u!="0" and Path("/proc/self/uid_map").read_text().split()==[u,u,"1"]
    assert Path.cwd()==base and binario.resolve()==binario
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    assert "CapEff:\t000001ffffffffff" in Path("/proc/self/status").read_text()
    assert os.getpid()==1 and os.path.ismount("/tmp") and os.path.ismount("/dev/shm")
    for p in ("/tmp","/dev/shm"):
        assert not list(Path(p).iterdir())
    def resumen(p):
        a=p.lstat()
        assert a.st_uid==os.getuid() and stat.S_ISREG(a.st_mode) and not a.st_mode&0o077
        with p.open("rb") as f:
            return hashlib.file_digest(f,"sha256").hexdigest()
    assert (binario/"SHA256SUMS").read_text()=="".join(resumen(p)+"  "+p.name+"\n" for p in sorted(
        binario.iterdir()) if p.name!="SHA256SUMS")

@contextlib.contextmanager
def arrancar(args,env):
    p=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=env)
    try:
        yield p
    finally:
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=12)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        if p.returncode and p.returncode!=-15:
            print("Fallo en el servidor sintético",p.returncode,p.stderr.read().decode(errors="replace")[-1400:])
        p.stderr.close()

@contextlib.contextmanager
def pantalla_wayland():
    recinto()
    num=":"+str(320+secrets.randbelow(380))
    # El cliente de PenguinFrameSorter y el verificador son clientes del servidor X11
    # temporal incluso si el anfitrión de ese servidor usa Wayland.
    with tempfile.TemporaryDirectory(prefix="pfsorter-x11-",dir="/dev/shm") as d:
        directorio=Path(d)
        auth=directorio/".Xauthority"
        auth.touch(mode=0o600)
        simple={"LC_ALL":"C.UTF-8","DISPLAY":num,"XAUTHORITY":str(auth),"HOME":d,"PATH":"/usr/bin:/bin"}
        subprocess.run(["xauth","-f",str(auth)],input=("add "+num+" . "+secrets.token_hex(16)+"\n").encode(),
                       check=True,env=simple)
        env=dict(simple,LD_LIBRARY_PATH=str(binario),XDG_RUNTIME_DIR=d,XDG_CONFIG_HOME=d,
                 XDG_CACHE_HOME=d,XDG_DATA_HOME=d,WAYLAND_DISPLAY="wayland-pfsorter",
                 WESTON_MODULE_MAP=";".join(k+"="+str(binario/k) for k in ("headless-backend.so","kiosk-shell.so")),
                 XKB_DEFAULT_LAYOUT="us",DBUS_SESSION_BUS_ADDRESS="disabled:",DBUS_SYSTEM_BUS_ADDRESS="disabled:")
        del env["DISPLAY"]
        cmd=[binario/"weston","--no-config","--backend=headless","--renderer=pixman",
             "--shell=kiosk-shell.so","--socket=wayland-pfsorter","--width=1440","--height=900","--idle-time=0"]
        with arrancar(cmd,env) as weston:
            for i in range(120):
                if weston.poll() is not None:
                    raise RuntimeError("Sin compositor")
                if (directorio/"wayland-pfsorter").is_socket():
                    break
                time.sleep(.1)
            else:
                raise TimeoutError("Compositor")
            x=[binario/"Xwayland",num,"-nolisten","tcp","-auth",str(auth),"-noreset","-shm",
               "-geometry","1440x900","-dpi","96","-extension","GLX"]
            with arrancar(x,env) as p:
                for i in range(150):
                    if p.poll() is not None or weston.poll() is not None:
                        raise RuntimeError("Sin servidor de pantalla")
                    t=subprocess.run(["xwininfo","-root"],env=simple,capture_output=True,timeout=12)
                    if t.returncode==0:
                        assert b"Width: 1440" in t.stdout and b"Height: 900" in t.stdout
                        break
                    time.sleep(.1)
                else:
                    raise TimeoutError("Pantalla")
                print("Weston headless con Pixman y Xwayland rootful 1440 × 900. Sin pantalla física.",flush=True)
                yield dict(simple,WAYLAND_DISPLAY="wayland-pfsorter",XDG_SESSION_TYPE="wayland",XDG_RUNTIME_DIR=d)

if __name__=="__main__":
    from arch_grafico import tmp
    assert os.getpid()==1 and os.getuid()!=0 and not os.geteuid()==0
    assert Path("/proc/self/uid_map").read_text().split()==[str(os.getuid()),str(os.getuid()),"1"]
    assert len(Path("/proc/net/dev").read_text().splitlines())==3
    tmp("/tmp","80M")
    tmp("/dev/shm","100M")
    with pantalla_wayland():
        pass
    print("Cierre del banco de Wayland")
