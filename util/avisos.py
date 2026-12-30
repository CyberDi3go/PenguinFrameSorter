#!/usr/bin/python3
"""Contrast a *local* Debian Security Tracker JSON snapshot to the release inventory.

Solo para mantenimiento, fuera del producto. No consulta la red. Los avisos se
asocian a paquetes fuente, no prueban la exposición de una función concreta.
"""
import argparse,collections,functools,json,os,re,subprocess
from pathlib import Path
from procedencia import base,sha

REFERENCIA="64ce5968fc7353005e813bb0ea42e91f565a3e23a2fae17077a3b19ec20e733e"
COMPILADOS={"glibc","openssl","gcc-14","zbar","tesseract"}

def filas(k):
    for l in (base/"terceros/portable"/(k+".tsv")).read_text().splitlines()[1:]:
        yield l.split("\t")

@functools.lru_cache(maxsize=4000)
def anterior(actual,fija):
    if not all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9+.:~-]{0,100}",v) for v in (actual,fija)):
        raise ValueError("Sintaxis de versión no admitida")
    if fija=="0" or actual==fija:
        return False
    r=subprocess.run(["/usr/bin/dpkg","--compare-versions",actual,"lt",fija],
        env={"PATH":"/usr/bin:/bin","LC_ALL":"C","HOME":"/inexistente"},capture_output=True,timeout=5)
    if r.returncode not in (0,1) or r.stderr:
        raise ValueError("La comparación de versiones no se pudo validar")
    return not r.returncode

def comprobar(f,nueva=False,detalle=False):
    if f.is_symlink() or not f.is_file() or not 1<<20<f.stat().st_size<350_000_000:
        raise ValueError("Se necesita una instantánea JSON local")
    h=sha(f)
    if not nueva and h!=REFERENCIA:
        raise ValueError("No corresponde a la instantánea de referencia")
    datos=json.loads(f.read_bytes())
    if not isinstance(datos,dict) or not {"glibc","openssl","python3.13","pillow","sqlite3"}<=datos.keys() or sha(f)!=h:
        raise ValueError("El archivo ha cambiado o es incompleto")
    paquetes={}
    versiones={}
    for binario,_,_,fuente,v,*_ in filas("componentes"):
        if versiones.setdefault(fuente,v)!=v:
            raise ValueError("Hay que comprobar manualmente dos versiones de la misma fuente")
        paquetes[binario]=fuente
    uso=collections.Counter(paquetes[r[2]] for r in filas("archivos"))
    total=collections.Counter()
    lista=[]
    print("Debian trixie · SHA-256 del listado público",h)
    if detalle:
        print("Fuente\tVersión de referencia\tAviso\tEstado en Debian\tUrgencia\tAnotación nodsa")
    else:
        print("Fuente\tVersión de referencia\tArchivos directos\tAbiertos\tIndeterminados\tResueltos\tRevisar actualización")
    for nombre,v in sorted(versiones.items()):
        c=collections.Counter()
        pendientes=set()
        hay_version=False
        for clave,ficha in datos.get(nombre,{}).items():
            z=ficha["releases"].get("trixie")
            if not z:
                continue
            hay_version=True
            estado=z["status"]
            if estado not in ("open","undetermined","resolved"):
                raise ValueError("Estado no reconocido")
            if v not in z.get("repositories",{}).values():
                pendientes.add("version")
            c[estado]+=1
            if estado=="resolved":
                fija=z.get("fixed_version")
                if not fija or anterior(v,fija):
                    pendientes.add("fijada")
                    c["revisar"]+=1
                continue
            c["urgencia:"+z.get("urgency","sin asignar")]+=1
            if z.get("nodsa"):
                c["nodsa"]+=1
            if detalle:
                # Sin descripciones del rastreador ni texto libre del JSON.
                u=z.get("urgency","sin asignar")
                if (not re.fullmatch(r"[a-z0-9][a-z0-9+.-]{0,80}",nombre)
                    or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9+.:~-]{0,100}",v)
                    or not re.fullmatch(r"(?:CVE|TEMP)-[0-9A-Za-z-]{3,48}",clave)
                    or u not in ("high","medium","low","unimportant","not yet assigned","sin asignar")):
                    raise ValueError("Revisar el formato de los avisos")
                lista.append((nombre,v,clave,estado,u,"sí" if z.get("nodsa") else "—"))
        if not hay_version:
            c["sin_registro"]=1
        if pendientes:
            c["paquete_revisar"]=1
        if uso[nombre] or nombre in COMPILADOS:
            c["directo_o_compilado"]=c["open"]+c["undetermined"]
        total.update(c)
        if not detalle:
            print(nombre,v,uso[nombre],c["open"],c["undetermined"],c["resolved"],
                  ",".join(sorted(pendientes)) or ("sin datos" if not hay_version else "—"),sep="\t")
    if detalle:
        if len(lista)!=total["open"]+total["undetermined"]:
            raise ValueError("Avisos pendientes sin enumerar")
        for fila in sorted(lista):
            print(*fila,sep="\t")
        print("Asociaciones",len(lista),"· identificadores únicos",len({f[2] for f in lista}),
              "· familias de fuentes",len({f[0] for f in lista}))
    print("Referencias fuente",len(versiones),"· sin datos para la rama",total["sin_registro"])
    print("Abiertos",total["open"],"· sin determinar",total["undetermined"],"· sin DSA prevista",total["nodsa"])
    print("De ellos, en paquetes que aportan archivos o se compilan/enlazan",total["directo_o_compilado"])
    print("Resueltos según Debian",total["resolved"],"· requieren comprobar versión",total["revisar"])
    print("Versiones que necesitan cotejo adicional",total["paquete_revisar"])
    for k,n in sorted(total.items()):
        if k.startswith("urgencia:") and k[9:] in ("high","medium","low","unimportant","not yet assigned","sin asignar"):
            print(k[9:],n)
    print("Solo asociación a la familia de fuentes. No acredita aplicación, mitigación ni ausencia de fallos.")
    if total["paquete_revisar"]:
        raise SystemExit(2)

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("json",type=Path)
    a.add_argument("--otra-instantanea",action="store_true",help="Revisar una versión nueva obtenida y verificada por separado")
    a.add_argument("--pendientes",action="store_true",help="Enumerar avisos abiertos o sin determinar por paquete fuente")
    args=a.parse_args()
    comprobar(args.json,args.otra_instantanea,args.pendientes)
