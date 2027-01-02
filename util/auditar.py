#!/usr/bin/python3
"""Inspección local del inventario y los ELF sin ejecutar el lanzador ni cargar las .so."""
from pathlib import Path
import argparse,hashlib,json,os,re,stat,subprocess
from icono import svg
from manuales import manuales
from procedencia import sha,base

def exige(v,nombre):
    if not v:
        raise ValueError(nombre)
def indice(p,carpeta,fuera=None):
    exige(not p.is_symlink() and p.is_file() and p.stat().st_nlink==1 and p.stat().st_size<=4<<20,"Inventario irregular")
    lineas=p.read_text().splitlines()
    listado={s[66:]:s[:64] for s in lineas if re.match(r"^[0-9a-f]{64}  [^/]",s)}
    reales=set()
    vacios=set()
    for f in carpeta.rglob("*"):
        z=f.lstat()
        exige(z.st_mode&0o22==0 and (stat.S_ISDIR(z.st_mode) or stat.S_ISREG(z.st_mode)),"Permisos o tipo")
        if stat.S_ISDIR(z.st_mode) and not any(f.iterdir()):
            vacios.add(f)
        if f.is_file() and f!=fuera:
            exige(z.st_nlink==1,"Enlace físico")
            k=str(f.relative_to(carpeta))
            reales.add(k)
            exige(listado.get(k)==sha(f),"Contenido distinto "+k)
    exige(len(lineas)==len(listado) and reales==listado.keys(),"Faltan archivos")
    print("Sumas correctas",p.name,len(listado))
    return vacios

def elf(p):
    opciones=dict(text=True,errors="strict",env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
    # En el constructor con CPU compartida el análisis de versiones de LLVM
    # puede superar 20 s de pared. No cambia los límites de la aplicación.
    r=subprocess.check_output(["/usr/bin/readelf","-W","-h","-l","-d","-V","--",str(p)],timeout=120,**opciones)
    exige("Class:" in r and "ELF64" in r and "Advanced Micro Devices X86-64" in r,p.name)
    exige(re.search(r"Type:\s+DYN\b",r) and "GNU_RELRO" in r,p.name)
    segmentos=re.findall(r"^\s*LOAD\s+([^\n]+)$",r,re.M)
    exige(segmentos and all(not ("W" in s and "E" in s) for s in segmentos),p.name)
    exige("GNU_STACK" in r and not re.search(r"GNU_STACK[^\n]*RWE",r) and "(TEXTREL)" not in r,p.name)
    exige(not re.search(r"\((?:AUDIT|DEPAUDIT|FILTER|AUXILIARY)\)",r),p.name)
    for cargador in re.findall(r"Requesting program interpreter:\s+([^\]]+)\]",r):
        exige(cargador=="/lib64/ld-linux-x86-64.so.2",p.name)
    if p.name in {"PenguinFrameSorter","pfsorter-core","barrera.so","redes.so","video.so",
                  "jxl.so","libzbar.so.0","libtesseract.so.5","motor"}:
        exige("BIND_NOW" in r or re.search(r"\(FLAGS_1\).*\bNOW\b",r),p.name)
    for ruta in re.findall(r"\((?:RPATH|RUNPATH)\)[^\n]*?\[(.*?)\]",r):
        exige(ruta in ("$ORIGIN","$ORIGIN/../lib"),"Ruta de carga inesperada "+ruta)
    return r
def verificar(p):
    exige(p.is_dir() and not p.is_symlink() and p.stat().st_mode&0o22==0,"Carpeta inválida")
    p=p.resolve(strict=True)
    core=p/"nucleo"
    lib=core/"lib"
    sello=p/"componentes.sha256"
    a=p/"PenguinFrameSorter"
    # La referencia procede del kit de auditoría, independiente del directorio
    # que se inspecciona. No basta con volver a calcular las sumas del portátil.
    referencias=(a,sello,p/"SHA256SUMS")
    for f in referencias:
        exige(not f.is_symlink() and f.is_file() and f.stat().st_nlink==1,f.name)
    observado="".join(sha(f)+"  "+f.name+"\n" for f in referencias)
    registro="publicacion-2.0.sha256"
    exige((base/"terceros"/registro).read_text()==observado,
          "El lanzador o el inventario no corresponden a esta publicación")
    vacios=indice(p/"SHA256SUMS",p,p/"SHA256SUMS")
    puntos={core/k for k in ("vacio","ranura","tmp/.X11-unix","dev","sys","modelos")}
    exige(vacios==indice(sello,core)==puntos,"Puntos de montaje o directorios vacíos inesperados")
    exige((core/"PenguinFrameSorter.svg").read_bytes()==svg().encode("ascii"),"Icono del menú")
    programas={f for f in p.rglob("*") if f.is_file() and f.stat().st_mode&0o7111}
    entrada=core/"bin/pfsorter-core"
    motor,repaso=core/"grafica/motor",core/"grafica/repaso"
    exige(programas=={a,entrada,motor,repaso} and all((f.stat().st_mode&0o7111)==0o100 for f in programas),
          "Permisos de ejecución o modos especiales inesperados")
    exige((lib/"libpython3.13.so.1.0").is_file() and not (core/"bin/python3.13").exists()
          and b"Py_BytesMain" in entrada.read_bytes() and b"LD_BIND_NOW" in a.read_bytes(),
          "Punto de entrada incorrecto")
    exige(set(re.findall(r"\(NEEDED\).*?\[(.+?)\]",elf(entrada)))=={"libc.so.6"},
          "Dependencia previa al restablecimiento de los límites")
    print("Inventario general fijado en el kit · 6 directorios vacíos, 4 permisos de ejecución del propietario")
    def modulos(d):
        return {f.name:sha(f) for f in d.glob("*.py")}
    guias=dict(manuales(base))
    exige(set(guias)=={f.name for f in p.glob("*.md")},"Lista de guías inesperada")
    for nombre,texto in guias.items():
        exige((p/nombre).read_bytes()==texto.encode("utf-8"),"Guía distinta "+nombre)
    print("Guías locales cotejadas con el kit",len(guias))
    fuentes=modulos(base/"pfsorter")
    fuentes["recinto.py"]=sha(base/"plataformas/flatpak/recinto.py")
    exige(b"/.flatpak-info" in a.read_bytes() and
          b"pf_restringir" in (lib/"barrera.so").read_bytes(),
          "Se esperaba el aislamiento adicional de Flatpak")
    exige(modulos(core/"app")==fuentes,"El código Python difiere del kit")
    print("Sello y lanzador coinciden con el kit. Módulos Python idénticos",len(fuentes))
    exige(a.is_file() and os.access(a,os.X_OK),"Permiso de arranque")
    exige(sha(sello).encode() in a.read_bytes(),"No coincide la suma empotrada")
    exige(b"PFSORTER_QA" not in a.read_bytes() and "(NEEDED)" not in elf(a),"El arranque debe ser estático y sin instrumentar")
    # El anclaje de confianza de este verificador debe ser independiente de la carpeta analizada.
    for nombre in ("archivos.tsv","textos.tsv","componentes.tsv"):
        exige(sha(base/"terceros/portable"/nombre)==sha(p/nombre),"Inventario distinto "+nombre)
    for fichero,carpeta in (("archivos.tsv",core),("textos.tsv",p/"licencias")):
        for s in (p/fichero).read_text().splitlines()[1:]:
            nombre,_,_,resumen=s.split("\t")
            exige(resumen==sha(carpeta/nombre),nombre)
    m=json.loads((base/"modelos/manifest.json").read_text())
    exige(m==json.loads((p/"modelos.json").read_text()),"Versión de modelos")
    for nombre,ficha in m.items():
        exige(sha(p/"modelos"/nombre)==ficha["sha256"],nombre)
    print("Modelos y vocabulario",len(m),"verificados")
    necesarias=set()
    versiones=set()
    total=0
    for f in sorted(core.rglob("*")):
        if not f.is_file():
            continue
        if f.parent==core/"app" and f.suffix==".py":
            exige(not any(z in f.read_text() for z in ("PFSORTER_QA","import inspector","import integracion","import interfaz_qa")),f.name)
        with f.open("rb") as h:
            if h.read(4)!=b"\x7fELF":
                continue
        total+=1
        r=elf(f)
        if f.parent==motor.parent:
            # Motores de la tarjeta gráfica. Solo enlazan con su carpeta y el sistema base.
            usa=set(re.findall(r"\(NEEDED\).*?\[(.+?)\]",r))
            exige(usa<={"charla.so","libggml.so.1","libggml-base.so.1","libvulkan.so.1","libgomp.so.1","libstdc++.so.6",
                        "libgcc_s.so.1","libm.so.6","libc.so.6","ld-linux-x86-64.so.2"},str(usa))
            exige(("libvulkan.so.1" in usa)==(f.name=="libggml-vulkan.so"),f.name)
            continue
        necesarias.update(re.findall(r"\(NEEDED\).*?\[(.+?)\]",r))
        versiones.update(re.findall(r"\bGLIBC_([0-9.]+)",r))
    exige({f.name for f in motor.parent.iterdir()}=={"motor","repaso","charla.so","libggml.so.1","libggml-base.so.1","libggml-vulkan.so"}
          and sha(motor.parent/"charla.so")==sha(lib/"charla.so"),"Motores de la tarjeta gráfica")
    exige(all(f.name.startswith("libggml-cpu-") for f in (lib/"motores").iterdir()) and len(list((lib/"motores").iterdir()))==14,
          "Motores del asistente")
    exige(set(re.findall(r"\bcharla_\w+",subprocess.run(["nm","-D","--defined-only",str(lib/"charla.so")],capture_output=True,text=True,check=True).stdout))
          =={"charla_abrir","charla_base","charla_foto","charla_turno","charla_reparto","charla_cerrar"},"Puente del asistente")
    externas=necesarias-{f.name for f in lib.iterdir() if f.is_file()}
    print("Ejecutables PIE, bibliotecas reubicables y GNU_RELRO. Sin segmentos LOAD de escritura y ejecución simultáneas.")
    exige(externas=={"libc.so.6","libm.so.6","ld-linux-x86-64.so.2"},str(externas))
    exige(not any((lib/s).exists() for s in ("libvulkan.so.1","libdrm.so.2","libQt5Network.so.5","libcurl.so.4","libarchive.so.13")),"Componentes inesperados")
    py=lib/"python3.13"
    pil=py/"site-packages/PIL"
    ausentes=("urllib/request.py","urllib/response.py","ssl.py","socketserver.py",
              "http/client.py","netrc.py","logging/handlers.py","pdb.py","shelve.py",
              "site-packages/PIL/ImageGrab.py","site-packages/PIL/ImageShow.py")
    exige(not any((py/k).exists() for k in ausentes),"Se ha incorporado una herramienta de red o de escritorio no autorizada")
    exige({r.name for r in pil.glob("*ImagePlugin.py")}=={k+"ImagePlugin.py" for k in
           ("Bmp","Gif","Jpeg","Mpo","Png","Tiff","WebP")},"Lista de lectores de Pillow")
    print("Siete lectores de Pillow autorizados. Ausentes",len(ausentes),"módulos no utilizados de red, depuración o escritorio.")
    tope=max(versiones,key=lambda k:tuple(map(int,k.split("."))))
    print("ELF del núcleo",total,"· sin pila ejecutable ni TEXTREL · GLIBC máxima requerida por símbolos",tope)
    print("DT_NEEDED del sistema",sorted(externas))
    print("Lanzador estático sin modo de ensayos · SHA-256",sha(a))
if __name__=="__main__":
    opciones=argparse.ArgumentParser()
    opciones.add_argument("directorio",type=Path)
    argumentos=opciones.parse_args()
    verificar(argumentos.directorio)
