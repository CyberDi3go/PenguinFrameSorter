"""Offline publication checks on a synthetic disposable Git graph."""
from pathlib import Path
import os, subprocess, sys, tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"util"))
import revisar_git as control


def prueba():
    if os.getuid()==0 or not __debug__:
        raise RuntimeError("Usa una cuenta sin privilegios con las comprobaciones activas")
    if len(control.firmas())!=8:
        raise RuntimeError("Falta comprobar la procedencia de las firmas")
    with tempfile.TemporaryDirectory(prefix="pfsorter-git-") as tmp:
        d=Path(tmp).resolve()
        env=dict(control.ENTORNO)
        for k in ("GIT_AUTHOR_","GIT_COMMITTER_"):
            env[k+"NAME"]="PenguinFrameSorter contributors"
            env[k+"EMAIL"]="project@pfsorter.invalid"
        def git(*args,data=b"",**more):
            cmd=["/usr/bin/git","-c","core.hooksPath=/dev/null","-c","protocol.allow=never",*args]
            return subprocess.run(cmd,cwd=d,env=dict(env,**more),input=data,capture_output=True,
                                  timeout=15,check=True).stdout.strip().decode("ascii")
        git("init","-b","main","--template=")
        def nodo(data=b"Ensayo local\n",nombre="README.md",modo="100644",padre=None,
                 mensaje=b"Test fixture",**more):
            blob=git("hash-object","-w","--stdin",data=data)
            arbol=git("mktree",data=f"{modo} blob {blob}\t{nombre}\n".encode())
            return git("commit-tree",arbol,*(["-p",padre] if padre else []),data=mensaje,**more)
        def rama(r):
            git("update-ref","refs/heads/main",r)
        neutral=nodo()
        rama(neutral)
        # Keep the mock focused on the one-file throwaway project.
        with patch.object(control,"permitidas",return_value=["README.md"]), \
                patch.object(control,"firmas",return_value={}):
            assert control.revisar(d,True)==(neutral,1,1,1)
            assert control.revisar(d)==(neutral,1,1,1)
            casos=[
                dict(nombre="prueba.jpg"),dict(nombre=".env"),dict(modo="100755"),
                dict(modo="120000"),dict(data=b"x\0"),dict(data=b"\xff"),
                dict(data=b"X"*(512*1024+1)),dict(data=b"ghp_"+b"X"*30),
                dict(data=b"/home/"+b"privado/ejemplo"),dict(data=b"-----BEGIN "+"PRIVATE KEY-----".encode()),
                dict(data=b"https://git-lfs."+b"github.com/spec/v1"),
                dict(mensaje=b"Authorization: "+b"Bearer "+b"X"*20),
                dict(GIT_AUTHOR_EMAIL="inventado@example.invalid")]
            for i,caso in enumerate(casos):
                # The last commit is clean. The example is confined to its parent.
                rama(nodo(padre=nodo(**caso)))
                try:
                    control.revisar(d,True)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Revisar el control "+str(i))
            rama(nodo(padre=neutral))
            assert control.revisar(d,True)[1:]==(2,1,1)
        nombre="prueba.svg"
        grafico=(control.base/"assets/PenguinFrameSorter.svg").read_bytes()
        huella=control.GRAFICOS["assets/PenguinFrameSorter.svg"]
        with patch.object(control,"permitidas",return_value=[nombre]), \
                patch.object(control,"firmas",return_value={}), \
                patch.object(control,"GRAFICOS",{nombre:huella}):
            rama(nodo(grafico,nombre))
            assert control.revisar(d,True)[1:]==(1,1,1)
            rama(nodo(grafico,nombre,padre=nodo(grafico+b" ",nombre)))
            try:
                control.revisar(d,True)
            except ValueError as e:
                assert "Gráfico histórico" in str(e)
            else:
                raise AssertionError("El gráfico de la revisión anterior había cambiado")
        assert not git("remote")
    print("GIT_LOCAL_OK ·",len(casos)+1,"rechazos históricos y 3 referencias válidas.")
    print("Firmas binarias autorizadas",len(control.firmas()),"· repositorio sintético sin remotos.")


if __name__=="__main__":
    prueba()
