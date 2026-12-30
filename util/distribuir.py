#!/usr/bin/python3
"""Empaquetado local. Verifica antes, comprime en un fichero nuevo y vuelve a leerlo."""
from pathlib import Path
from decimal import Decimal
import argparse,os,re,stat,subprocess,sys,tarfile,hashlib
from procedencia import sha,base

def nombre_ok(p):
    return not any(c in str(p) for c in ("\r","\n","\\","\0")) and ".." not in p.parts

def comprobar(arbol):
    if (arbol.resolve()!=arbol or not arbol.is_dir() or not nombre_ok(arbol) or
        not any(arbol.is_relative_to(base/x) for x in ("dist","build"))):
        raise ValueError("Origen de empaquetado no admitido")
    ficheros={}
    for p in (arbol,*sorted(arbol.rglob("*"))):
        z=p.lstat()
        if (not nombre_ok(p) or z.st_mode&0o7022 or z.st_uid!=os.getuid() or
            not (stat.S_ISDIR(z.st_mode) or stat.S_ISREG(z.st_mode) and z.st_nlink==1)):
            raise ValueError("Tipo, enlace o permisos no permitidos "+str(p))
        if p.is_file():
            ficheros[p.relative_to(arbol.parent)]=(sha(p),z.st_size,z.st_mode&0o777)
    manual=arbol/"SHA256SUMS"
    listado="".join(h+"  "+str(n.relative_to(arbol.name))+"\n" for n,(h,_,_) in ficheros.items()
              if n.relative_to(arbol.name)!=Path("SHA256SUMS"))
    if not manual.is_file() or listado!=manual.read_text():
        raise ValueError("Contenido distinto al inventario")
    return ficheros

def leer(archivo,arbol,esperados,fechas=False):
    caminos=set()
    vistos=set()
    with subprocess.Popen(["zstd","-qdc",str(archivo)],stdout=subprocess.PIPE) as p:
        with tarfile.open(fileobj=p.stdout,mode="r|") as t:
            for m in t:
                a=Path(m.name)
                if (not nombre_ok(a) or not a.is_relative_to(arbol.name) or a in caminos or
                    not (m.isfile() or m.isdir()) or m.mode&0o7022):
                    raise ValueError("Entrada inesperada "+m.name)
                caminos.add(a)
                if m.isfile():
                    if fechas:
                        ns=Decimal(m.pax_headers.get("mtime",str(m.mtime)))*1_000_000_000
                        if ns!=(arbol.parent/a).stat().st_mtime_ns:
                            raise ValueError("Fecha distinta "+m.name)
                    with t.extractfile(m) as f:
                        h=hashlib.sha256()
                        while trozo:=f.read(1024*1024):
                            h.update(trozo)
                    if esperados.get(a)!=(h.hexdigest(),m.size,m.mode&0o777):
                        raise ValueError("Diferencia "+m.name)
                    vistos.add(a)
        p.stdout.read()
        if p.wait():
            raise ValueError("La descompresión no terminó bien")
    if vistos!=esperados.keys() or caminos!={a.relative_to(arbol.parent) for a in [arbol,*arbol.rglob("*")]}:
        raise ValueError("El árbol no coincide. Revisa también los directorios vacíos")
    print("Cotejados",len(vistos),"archivos y",len(caminos)-len(vistos),"directorios",flush=True)

def crear(arbol,objetivo,fechas,solo=False):
    if objetivo.resolve()!=objetivo or not objetivo.name.endswith(".tar.zst") or not objetivo.is_relative_to(base/"dist"):
        raise ValueError("Destino esperado en dist")
    os.umask(0o077)
    material=comprobar(arbol)
    print("Inventario correcto",arbol.name,flush=True)
    if not solo:
        args=["tar","--sort=name","--owner=0","--group=0","--numeric-owner","--no-xattrs","--no-acls","--no-selinux"]
        if fechas:
            # La muestra conserva los ns en mtime PAX y los bytes UTF-8 de
            # nombres cortos en ustar. Así bsdtar no los recodifica en LC_ALL=C.
            if any(len(str(p.relative_to(arbol.parent)).encode("utf-8"))>=100
                   for p in (arbol,*arbol.rglob("*"))):
                raise ValueError("Nombre largo en la muestra sintética")
            args+=["--format=posix","--pax-option=delete=path,delete=atime,delete=ctime,exthdr.name=%d/PaxHeaders/%f"]
        else:
            args+=["--format=gnu","--mtime=@1796060900"]
        env={"PATH":"/usr/bin:/bin","LC_ALL":"C","TZ":"UTC","HOME":"/inexistente"}
        with objetivo.open("xb") as salida:
            with subprocess.Popen(args+["-C",str(arbol.parent),"-cf","-","--",arbol.name],env=env,stdout=subprocess.PIPE) as p:
                subprocess.run(["zstd","-q","-T1","-8","-c"],env=env,stdin=p.stdout,stdout=salida,check=True)
                p.stdout.close()
                if p.wait():
                    raise ValueError("Compresión fallida")
            salida.flush()
            os.fsync(salida.fileno())
    leer(objetivo,arbol,material,fechas)
    print(sha(objetivo)+"  "+objetivo.name,flush=True)

if __name__=="__main__":
    if not __debug__ or os.getuid()==0:
        raise SystemExit(1)
    p=argparse.ArgumentParser()
    p.add_argument("arbol",type=Path)
    p.add_argument("destino",type=Path)
    p.add_argument("--fechas",action="store_true",help="Mantener los tiempos originales de la muestra sintética")
    p.add_argument("--solo-cotejo",action="store_true")
    args=p.parse_args()
    crear(Path.cwd()/args.arbol,Path.cwd()/args.destino,args.fechas,args.solo_cotejo)
