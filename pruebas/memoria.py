"""Comprobación de sesión RAM, sin usar carpetas externas al banco."""
import os,sys,subprocess
from pathlib import Path
from ensayo import Laboratorio,mapa,foto,no_acceso

def prueba(lanzador):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Ejecuta esta prueba en el banco aislado.")
    with Laboratorio(lanzador) as l:
        base=l.fotos/"Excluir"
        base.mkdir()
        a=foto("PNG")
        (base/"fuera.png").write_bytes(a)
        for k in ("una.png","otra.png"):
            (l.fotos/k).write_bytes(a)
        zonas=[base,base/"fuera.png",l.trabajo,l.salida]
        inicial=mapa(l.base)
        with no_acceso(zonas):
            l.hacer("swap_ram")
            test=l.hacer("ram_sonda")
            assert test.count(b"SONDA catalogo-ram OK")==2 and b"RAM_OK" in test
            print("Filtro de solo lectura y denegación de red verificados en dos catálogos en memoria.",flush=True)
            l.interrumpir("ram_matar")
            l.hacer("ram_nuevo")
        assert mapa(l.base)==inicial
        print("Sin cambios tras cierre normal, terminación forzada y reinicio. Dos rutas de un contenido. Perfil y marcas descartados.",flush=True)
        print("Intercambio a disco simulado, carpeta de trabajo, contraseña, copias, informe de destino y acceso de menú rechazados.",flush=True)
        with no_acceso(zonas):
            cmd=["/usr/bin/strace","-qq","-f","-s","140","-e",
              "trace=open,openat,openat2,creat,rename,renameat,renameat2,link,linkat,mkdir,mkdirat,unlink,unlinkat,truncate,ftruncate",lanzador]
            p=subprocess.run(cmd,capture_output=True,env={"PFSORTER_QA":"ram_traza__"+l.nombre},timeout=220)
            texto=p.stderr.splitlines()
            assert p.returncode==0 and b"ENSAYO_OK" in p.stderr and b"RAM_OK" in p.stderr and not p.stdout
            assert len(texto)>200 and b"uid_map" in p.stderr
            # Los únicos descriptores de escritura permitidos en el arranque
            # son el dispositivo nulo y los mapas de usuario del nuevo recinto.
            aperturas=[s for s in texto if any(w in s for w in (b"O_TRUNC",b"O_WRONLY",b"O_RDWR",b"O_CREAT",b"O_TMPFILE"))]
            escritura=[s for s in aperturas if not any(x in s for x in (
                b'"/dev/null"', b'"/proc/self/setgroups"', b'"/proc/self/uid_map"', b'"/proc/self/gid_map"'))]
            cambios=[s for s in texto if any((w+b"(") in s for w in
                   (b"creat",b"rename",b"renameat",b"renameat2",b"link",b"linkat",b"mkdir",b"mkdirat",b"unlink",b"unlinkat",b"truncate",b"ftruncate"))]
            assert not [s for s in escritura+cambios if b" = -1 " not in s],(len(escritura),len(cambios))
        assert inicial==mapa(l.base)
        print("Traza de todos los descendientes · 0 aperturas de escritura persistente y 0 cambios aceptados en archivos o directorios.",flush=True)
        for i in range(5000):
            (l.fotos/("documento-%04d.txt"%i)).write_bytes(b"ensayo")
        antes=mapa(l.base)
        with no_acceso(zonas+[l.fotos/"una.png",l.fotos/"otra.png"]):
            l.hacer("ram_tope")
        assert antes==mapa(l.base)
        print("Más de 5.000 entradas · detenido durante el inventario antes de abrir medios. Cero entradas nuevas en el árbol.",flush=True)
if __name__=="__main__":
    prueba(sys.argv[1])
