#!/usr/bin/python3
"""Banco de pruebas del constructor. No acepta orígenes, catálogos ni destinos del usuario."""
from pathlib import Path
import argparse,os,sys,subprocess,tempfile
base=Path(__file__).resolve().parents[1]
conjuntos={"basicas":["primer_muro","test_muros","test_fallos","consultas","caso_b","metadatos","color","multiplicacion","ensayo","detencion","cortes","progreso"],
     "contenidos":["matriz","animaciones","multipagina","codigos","calidad","rostros","reserva","medidas","perfiles","rafagas"],
     "carpetas":["carpetas"],
     "interfaz":["selector","tamanos","gui --sonda","gui --muestra","gui --memoria","gui --fallo","gui --interrumpir"],
     "ingles":["idiomas","gui --sonda --ingles","gui --muestra --ingles","gui --memoria --ingles","privados --ingles"],
     "privacidad":["canal","aislamiento","precarga","catalogo","texto","demora","memoria","privados"],
     "pantallas":["tecnologia","geometria","superficies --ajuste","superficies --pequenas","superficies",
                  "superficies --nuevo"],
     "variantes":["variantes"],"vulkan":["aceleracion"],"escala":["escala","volumen"],"ficheros":["cien_mil"],"grande":["grande","duracion"],
     "arch":["arch_entorno","arch_grafico","arch_grafico --denegar","arch_grafico --menu","arch_grafico --memoria","diario"],
     "debian":["arch_grafico --debian"],"ubuntu":["arch_grafico --ubuntu"],
     "ejemplos":["ejemplos"],"camaras":["camaras"],"escenas":["escenas"],"aves":["aves","aves --visibles","aves --equipos"],
     "fauna":["animales","fauna --ajuste","fauna"],
     "monitores":["cotidianas --ajuste","cotidianas"],"juegos":["cotidianas --juegos"],
     "programas":["programas --ajuste","programas"],"clips":["cortes_fauna"],"git":["git_local"],
     "flatpak":["contexto_flatpak","paquetes_local","protecciones","resumen_local"],"movimiento":["movimiento"],
     "busqueda":["vocabulario","busqueda_ram","exclusiones","buscador","privacidad_busqueda","gui --buscar","gui --buscar --ingles"],
     "breves":["breves"],
     "resoluciones":["resoluciones","resoluciones --etiquetas"],
     "cierres":["arch_grafico","arch_grafico --debian"],
     "recuperacion":["busqueda_calidad","busqueda_calidad --videos","busqueda_calidad --equipos","busqueda_calidad --juegos"],
     "etiquetas":["gui --etiquetas","gui --etiquetas --ingles",
                  "gui --etiquetas --memoria","gui --etiquetas --memoria --ingles"],
     "estimacion":["medidas --estimacion"],"historico":["archivo_historico"],"vigencia":["vigencia"],"temas":["temas"],"agrupaciones":["agrupaciones"],
     "mixto":["cien_mil --mixto"],"mixto-corto":["cien_mil --mixto --corto"],
     "paquetes":["arch_grafico --paquete","arch_grafico --paquete --wayland"],
     "busqueda_arch":["arch_grafico --paquete --buscar","arch_grafico --paquete --buscar --wayland"],
     "wayland":["arch_grafico --wayland"]}

def prueba(entrada):
    modulo,*arg=entrada.split()
    aislado=["/usr/bin/unshare","-cmfinp","--mount-proc","--keep-caps","--propagation","private"]
    programa=["/usr/bin/python3","-B","pruebas/"+modulo+".py"]
    if modulo in ("primer_muro","test_muros","test_fallos","color","volumen","consultas","carpetas","idiomas","canal","geometria",
                  "agrupaciones","animales","tecnologia","selector","vocabulario","git_local","contexto_flatpak","busqueda_ram","multiplicacion","paquetes_local","protecciones","resumen_local"):
        return aislado+programa
    if modulo=="arch_entorno":
        return aislado+["/usr/bin/python3","-B","pruebas/caso_b.py","./pruebas/arch_entorno.py"]
    if modulo=="arch_grafico":
        return aislado+programa+["dist/PenguinFrameSorter 1.0-dev","--recorrido",*arg]
    if modulo=="diario":
        return aislado+programa+["build/Ensayo"]
    return aislado+programa+["build/Ensayo/PenguinFrameSorter"]+arg

def main():
    if not __debug__ or os.getuid()==0 or Path.cwd()!=base or base.name!="PenguinFrameSorter":
        raise SystemExit("Trabaja en la carpeta PenguinFrameSorter de un entorno desechable y sin privilegios")
    a=argparse.ArgumentParser()
    a.add_argument("grupos",nargs="+",choices=list(conjuntos))
    op=a.parse_args()
    if not (base/"build/Ensayo/nucleo/app/inspector.py").is_file() or not (base/"build/Ensayo/PenguinFrameSorter").is_file():
        raise SystemExit("Falta la compilación instrumentada de laboratorio")
    os.umask(0o077)
    (base/"pruebas/campo").mkdir(exist_ok=True)
    env=dict(PATH="/usr/bin:/usr/sbin:/bin",LC_ALL="C.UTF-8",TZ="UTC",HOME="/inexistente",
             OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    destino=Path(tempfile.mkdtemp(prefix="resultados-",dir=base/"build"))
    print("Resultados de este ensayo",destino,flush=True)
    for g in dict.fromkeys(op.grupos):
        for caso in conjuntos[g]:
            print("Comprobando",caso,flush=True)
            salida=destino/(caso.replace(" --","-")+".txt")
            with salida.open("xb") as f,subprocess.Popen(prueba(caso),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as p:
                for s in p.stdout:
                    f.write(s)
                    f.flush()
                    sys.stdout.buffer.write(s)
                    sys.stdout.buffer.flush()
                if p.wait():
                    raise SystemExit("Prueba interrumpida o fallida "+caso)
    print("Controles de la serie superados")
if __name__=="__main__":
    main()
