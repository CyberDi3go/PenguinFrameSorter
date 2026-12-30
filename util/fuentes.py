#!/usr/bin/python3
"""Cotejo de fuentes con las firmas y los índices de Debian. No instala ni ejecuta scripts."""
from pathlib import Path
import argparse,concurrent.futures,lzma,os,re,tempfile
from procedencia import clave,datos,repos,sha,ver

raiz=datos/"fuentes"
def bloques(p):
    with lzma.open(p,"rt",encoding="utf-8",errors="strict") as f:
        lineas=[]
        for linea in f:
            if linea=="\n":
                yield "".join(lineas)
                lineas.clear()
            else:
                lineas.append(linea)
        if lineas:
            yield "".join(lineas)

def fuentes(paquetes):
    objetivo=set()
    for s in paquetes.read_text().splitlines()[1:]:
        k,_,_,p,v,r,*_=s.split("\t")
        objetivo.add((p,v,r))
    entradas=[]
    for rama,repo in repos.items():
        indice=datos/(rama+".Sources.xz")
        with tempfile.TemporaryDirectory(dir=datos) as temporal:
            salida=Path(temporal)/"Release"
            ver(["sqv","--keyring",clave,"--output",str(salida),"--cleartext",str(datos/(rama+".InRelease"))])
            texto=salida.read_text()
        h=re.search("^ ([0-9a-f]{64}) +([0-9]+) main/source/Sources.xz$",texto,re.M)
        if (not h or sha(indice)!=h[1] or int(h[2])!=indice.stat().st_size or
             not texto.startswith("Origin: Debian") or "\nCodename: "+rama+"\n" not in texto):
            raise ValueError("El índice de fuentes no corresponde al documento firmado")
        nombres={p for p,_,r in objetivo if r==rama}
        for s in bloques(indice):
            nombre=s.partition("\n")[0].removeprefix("Package: ")
            if nombre not in nombres:
                continue
            version=re.search("^Version: (.+)$",s,re.M)[1]
            llave=nombre,version,rama
            if llave not in objetivo:
                continue
            ruta=re.search("^Directory: (pool/[a-zA-Z0-9+._/-]+)$",s,re.M)[1]
            d=s.partition("Checksums-Sha256:\n")[2]
            archivos=re.findall(r"^ ([0-9a-f]{64}) (\d+) ([a-zA-Z0-9._+%~-]+)$",d,re.M)
            if not archivos or not any(a[2].endswith(".dsc") for a in archivos):
                raise ValueError("Fuentes sin firma de integridad")
            for h,t,n in archivos:
                if ".." in n or ".." in ruta or not n.startswith(nombre+"_"):
                    raise ValueError("Nombre incorrecto "+n)
                url="https://deb.debian.org/"+repo+"/"+ruta+"/"+n
                entradas.append([nombre,version,rama,n,int(t),h,url])
            objetivo.remove(llave)
    if objetivo:
        raise ValueError("Faltan fuentes "+str(sorted(objetivo)))
    return sorted(entradas)

def comprobar(fila,carpeta):
    k,_,_,n,t,h,_=fila
    p=carpeta/k/n
    return (not p.is_symlink() and p.is_file() and p.resolve().is_relative_to(carpeta.resolve())
            and p.stat().st_size==t and sha(p)==h)

def principal():
    a=argparse.ArgumentParser()
    a.add_argument("dependencias",type=Path)
    a.add_argument("indice",type=Path)
    a.add_argument("--elegir",nargs="*")
    a.add_argument("--carpeta",type=Path,default=raiz,help="Carpeta local con las fuentes autenticadas")
    a.add_argument("--comprobar",action="store_true")
    op=a.parse_args()
    seleccion=fuentes(op.dependencias)
    op.indice.write_text("Paquete fuente\tVersión\tRama\tArchivo\tBytes\tSHA-256\tURL oficial\n"+
               "".join("\t".join(map(str,f))+"\n" for f in seleccion))
    if op.elegir:
        seleccion=[f for f in seleccion if f[0] in op.elegir]
        if set(op.elegir)!={f[0] for f in seleccion}:
            raise ValueError("Paquete no incluido en el inventario")
    print(len({f[0] for f in seleccion}),"fuentes",len(seleccion),"archivos",sum(f[4] for f in seleccion),"bytes",flush=True)
    if not op.comprobar:
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        estado=list(pool.map(lambda f:comprobar(f,op.carpeta),seleccion))
    print("Verificados",sum(estado),"pendientes",estado.count(False))
    if not all(estado):
        raise SystemExit(1)
if __name__=="__main__":
    os.umask(0o077)
    principal()
