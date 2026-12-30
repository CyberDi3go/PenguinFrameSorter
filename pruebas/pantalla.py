"""Servidor X sintético con contraseña efímera. Solo para ensayos gráficos locales."""
from pathlib import Path
import tempfile,subprocess,secrets,os,time,contextlib
@contextlib.contextmanager
def pantalla():
    num=":"+str(320+secrets.randbelow(380))
    with tempfile.TemporaryDirectory(prefix="pfsorter-x11-",dir="/dev/shm") as d:
        auth=Path(d)/".Xauthority"
        auth.touch(mode=0o600)
        subprocess.run(["xauth","-f",str(auth)],input=("add "+num+" . "+secrets.token_hex(16)+"\n").encode(),check=True)
        args=["/usr/lib/xorg/Xorg",num,"-nolisten","tcp","-noreset","-novtswitch","-sharevts","-auth",str(auth),"-config",os.path.abspath("pruebas/xorg-laboratorio.conf"),"-logfile",os.path.abspath("build/pantalla.log"),"-extension","GLX"]
        env={"LC_ALL":"C.UTF-8","DISPLAY":num,"XAUTHORITY":str(auth),"HOME":d,"PATH":"/usr/bin:/bin"}
        proceso=subprocess.Popen(args,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        try:
            for i in range(60):
                if proceso.poll() is not None:
                    print(proceso.stderr.read().decode()[-600:]);raise RuntimeError("Sin pantalla")
                r=subprocess.run(["xwininfo","-root"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                if r.returncode==0:
                    break
                time.sleep(.1)
            else:
                raise RuntimeError("Tiempo de inicio excedido")
            yield env
        finally:
            proceso.terminate()
            proceso.wait(timeout=8)
if __name__=="__main__":
    with pantalla() as e: print("Pantalla local lista")
