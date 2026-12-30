"""Cotejo local de dependencias del código de ejecución y diagnóstico previo al enlace."""
from pathlib import Path
import ast,os,re,sys,subprocess,tempfile

def inspeccionar():
    base=Path(__file__).resolve().parents[1]
    if os.getuid()==0 or not __debug__ or Path.cwd()!=base:
        raise SystemExit("Trabaja dentro del constructor desechable y sin permisos elevados.")
    # Solo se lee el código. No se importa el programa.
    importaciones=set()
    prohibidas={"urllib","requests","http","httpx","ftplib","smtplib","telnetlib","xmlrpc",
                "subprocess","webbrowser","socketserver","pickle","shelve","marshal","multiprocessing",
                "QNetworkAccessManager","QtNetwork","QtWebEngine","QtWebEngineWidgets","dbus"}
    llamadas={"exec","eval","os.system","os.popen","os.posix_spawn","os.posix_spawnp",
              "os.execv","os.execve","os.execl","os.spawnl","socket.create_connection",
              "socket.create_server","socket.getaddrinfo","socket.gethostbyname","socket.getnameinfo",
              "socket.gethostbyaddr","QDesktopServices.openUrl","QProcess.start"}
    def referencia(nodo):
        if isinstance(nodo,ast.Name):
            return nodo.id
        if isinstance(nodo,ast.Attribute):
            return referencia(nodo.value)+"."+nodo.attr
        return ""
    plano=base/"plataformas/flatpak"
    fuentes=sorted((base/"pfsorter").glob("*.py"))+sorted(plano.glob("*.py"))
    for p in fuentes:
        codigo=p.read_text()
        arbol=ast.parse(codigo)
        compile(arbol,p.name,"exec")
        for nodo in ast.walk(arbol):
            if isinstance(nodo,(ast.Import,ast.ImportFrom)):
                modulo=getattr(nodo,"module",None)
                nombres=[nom.name for nom in nodo.names]+([modulo] if modulo else [])
                for nombre in nombres:
                    assert not prohibidas.intersection(nombre.split(".")),(p.name,nodo.lineno)
                importaciones.update([modulo] if modulo else nombres)
            if isinstance(nodo,ast.Call):
                assert referencia(nodo.func) not in llamadas,(p.name,nodo.lineno)
        assert not re.search(r"https?://|\bPFSORTER_QA\b",codigo),p.name
    print(len(fuentes),"módulos Python ·",len(importaciones),"importaciones distintas")
    print("Sin importación directa de los clientes de red, procesos externos o deserialización de objetos de la lista.")
    print("Sin llamadas directas de la lista de exclusión ni URL HTTP en la aplicación.")
    entorno=dict(PATH="/usr/bin:/bin",LC_ALL="C",HOME="/inexistente")
    version=subprocess.check_output(["/usr/bin/gcc","-dumpfullversion"],env=entorno,text=True).strip()
    print("GCC",version,"· -fanalyzer -Wall -Wextra -Wshadow")
    n=0
    with tempfile.TemporaryDirectory(dir="build") as d:
        entorno["TMPDIR"]=str(Path(d).resolve())
        cabeceras=sorted((base/"seguridad").glob("*.c"))+sorted(plano.glob("*.c"))
        for p,es_plano in [(p,False) for p in cabeceras]+[(base/"seguridad/lanzar.c",True)]:
            extra=["-DDISTRIBUCION_FLATPAK"] if es_plano else []
            objeto=Path(d)/(p.stem+("-flatpak" if es_plano else "")+".o")
            resultado=subprocess.run(["/usr/bin/gcc","-c","-std=gnu17","-O1","-Wall","-Wextra","-Wshadow",
                "-Wno-deprecated-declarations","-fanalyzer","-fstack-protector-strong",
                '-DFIRMA="'+"0"*64+'"',"-Ibuild/ffmpeg-8.1.4","-Ibuild/debian/extraido/usr/include/x86_64-linux-gnu",
                "-Ibuild/debian/extraido/usr/include",*extra,str(p),"-o",str(objeto)],capture_output=True,env=entorno)
            if resultado.returncode or resultado.stderr or not objeto.is_file():
                sys.stderr.buffer.write(resultado.stderr)
                raise SystemExit(p.name)
            print(p.name+(" (Flatpak)" if es_plano else ""),"· sin diagnósticos",flush=True)
            n+=1
    print(n,"unidades en C inspeccionadas. Sin ejecución ni enlace de los objetos de prueba.")
    print("Comprobación de regresión limitada. No certifica el programa ni las bibliotecas.")
if __name__=="__main__":
    inspeccionar()
