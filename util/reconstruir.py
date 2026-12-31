#!/usr/bin/python3
"""Reconstrucción solo con los ficheros locales del kit. No instala ni consulta servicios."""
from pathlib import Path
import argparse,json,os,shutil,subprocess,sys
from procedencia import base,sha,datos

def corre(*cmd):
    print("Ejecutando",*map(str,cmd),flush=True)
    subprocess.run(list(map(str,cmd)),check=True,cwd=base,env=entorno)
def python(programa,*args):
    corre("/usr/bin/python3","-B","-s",base/"util"/programa,*args)
def comprueba(a,b):
    if sha(a)!=sha(b):
        raise SystemExit("No coincide "+str(a))
def copiar_modelos(d):
    objetivo=base/"modelos"
    m=json.loads((objetivo/"manifest.json").read_text())
    for k,item in m.items():
        p=d/k
        if p.is_symlink() or not p.is_file() or sha(p)!=item["sha256"]:
            raise SystemExit("Modelo incorrecto o ausente "+k)
        f=objetivo/k
        if not f.exists():
            with p.open("rb") as src,f.open("xb") as dst:
                shutil.copyfileobj(src,dst,1<<20)
        if f.is_symlink() or f.stat().st_nlink!=1 or sha(f)!=item["sha256"]:
            raise SystemExit("Revisa el directorio de modelos")
    print("Verificados",len(m),"modelos y vocabulario",flush=True)

def principal():
    p=argparse.ArgumentParser()
    p.add_argument("--modelos",type=Path,default=base/"modelos",help="Carpeta modelos de una distribución válida de PenguinFrameSorter.")
    p.add_argument("--destino",type=Path,help="Destino exclusivo de la variante de laboratorio.")
    grupo=p.add_mutually_exclusive_group()
    grupo.add_argument("--laboratorio",action="store_true",help="Instrumentación exclusiva de las pruebas, sin uso personal.")
    grupo.add_argument("--flatpak",action="store_true",help="Construir y verificar la carga antes de exportarla (predeterminado).")
    p.add_argument("--procesos",type=int,choices=range(1,9),default=3)
    a=p.parse_args()
    if a.laboratorio:
        a.destino=a.destino or base/"build/Ensayo"
    else:
        if a.destino is not None:
            p.error("Flatpak requiere su directorio fijo de construcción")
        a.destino=base/"build/flatpak/actualizacion/carga/app/files/bin"
    if not __debug__ or os.getuid()==0 or sys.version_info[:2]!=(3,13):
        raise SystemExit("Usa el Python 3.13 del constructor como usuario normal, sin -O")
    if a.destino.exists() or not any(a.destino.resolve().is_relative_to(base/x) for x in ("dist","build")):
        raise SystemExit("Usa una carpeta nueva en dist o build")
    if any(c in str(base) for c in " :$#;'\t\n\"&\x60|"):
        raise SystemExit("El directorio de compilación necesita una ruta sencilla. El portable admite espacios.")
    if not (datos/"debs").is_dir():
        raise SystemExit("Faltan los archivos de construcción. Consulta COMPILAR.md")
    if (datos/"extraido").exists():
        raise SystemExit("Se necesita una extracción nueva de los fuentes")
    os.umask(0o077)
    temp=base/"build/temporales"
    temp.mkdir(exist_ok=True)
    entorno.update(TMPDIR=str(temp),JOBS=str(a.procesos))
    copiar_modelos(a.modelos)
    python("procedencia.py","terceros/kit.tsv","--historico")
    python("debs.py","--historico")
    comprueba(datos/"versiones.tsv",base/"terceros/kit.tsv")
    python("fuentes.py","terceros/portable/componentes.tsv",datos/"fuentes.tsv","--elegir","tesseract","zbar","--comprobar")
    comprueba(datos/"fuentes.tsv",base/"terceros/fuentes.tsv")
    corre("make","all",*(["build/vulkan-qa.so"] if a.laboratorio else []))
    python("anclas.py")
    variante=["--laboratorio"] if a.laboratorio else ["--flatpak"]
    python("portable.py",*variante,a.destino.resolve())
    if not a.laboratorio:
        python("auditar.py",*variante,a.destino.resolve())

entorno=dict(PATH="/usr/bin:/bin",HOME="/inexistente",LC_ALL="C",LANG="C",TZ="UTC",
          SOURCE_DATE_EPOCH="1796060900",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONHASHSEED="0")
if __name__=="__main__":
    principal()
