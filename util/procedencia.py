#!/usr/bin/python3
"""Cotejo de dependencias del constructor. No se incluye este módulo en la aplicación.
Usa solo ficheros locales. No instala ni ejecuta los .deb.
"""
import tempfile,argparse,hashlib,lzma,re,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
base=Path(__file__).resolve().parents[1]
datos=base/"build/debian"
clave="/usr/share/keyrings/debian-archive-keyring.pgp"
repos={"trixie":"debian","trixie-updates":"debian","trixie-security":"debian-security","trixie-backports":"debian"}
# De la rama de paquetes más nuevos solo se toma el motor de la tarjeta gráfica.
# The backports suite may only provide these packages, never newer versions of others.
SOLO={"trixie-backports":{"libggml1","libggml1-backend-vulkan","libggml-dev"}}

def sha(f):
    with open(f,"rb") as s:
        return hashlib.file_digest(s,"sha256").hexdigest()
def ver(x):
    return subprocess.check_output(x,stderr=subprocess.STDOUT,text=True)

def indice(stricto=True,relacion=None):
    """Verificar la firma con el llavero del constructor antes de leer los índices."""
    versiones={}
    for rama,repo in repos.items():
        firmado=datos/(rama+".InRelease")
        paquete=datos/(rama+".Packages.xz")
        with tempfile.TemporaryDirectory(dir=datos) as temporal:
            salida=Path(temporal)/"Release"
            ver(["sqv","--keyring",clave,"--output",str(salida),"--cleartext",str(firmado)])
            con=salida.read_text()
        if not con.startswith("Origin: Debian") or "\nCodename: "+rama+"\n" not in con:
            raise ValueError("Firma o distribución incorrecta")
        caduca=re.search("^Valid-Until: (.+)$",con,re.M)
        if stricto and caduca and datetime.now(timezone.utc)>parsedate_to_datetime(caduca[1]):
            raise ValueError("Índice de seguridad caducado")
        correcto=re.search("^ ([0-9a-f]{64}) +([0-9]+) main/binary-amd64/Packages.xz$",con,re.M)
        if not correcto or int(correcto[2])!=paquete.stat().st_size or sha(paquete)!=correcto[1]:
            raise ValueError("No corresponde el índice firmado")
        for entrada in lzma.open(paquete,"rt").read().split("\n\n"):
            if not entrada or (relacion is not None and entrada.partition("\n")[0][9:] not in relacion):
                continue
            p=dict(x.split(": ",1) for x in entrada.splitlines() if not x.startswith(" ") and ": " in x)
            if p.get("Architecture") not in ("all","amd64"):
                continue
            k=p["Package"]
            if k not in SOLO.get(rama,{k}):
                continue
            if k in versiones and subprocess.call(["dpkg","--compare-versions",p["Version"],"le",versiones[k]["Version"]])==0:
                continue
            p["rama"]=rama
            versiones[k]=p
    return versiones

def referencia(p):
    rel=p["Filename"]
    if not re.fullmatch(r"pool/(main|updates/main)/[a-zA-Z0-9_+./~%-]+\.deb",rel) or ".." in rel:
        raise ValueError("Ruta de paquete inesperada")
    return "https://deb.debian.org/"+repos[p["rama"]]+"/"+rel

def archivo(p):
    return datos/"debs"/(p["SHA256"]+".deb")

def comprobar(p):
    f=archivo(p)
    return not f.is_symlink() and f.is_file() and f.stat().st_size==int(p["Size"]) and sha(f)==p["SHA256"]

def lineas(p):
    origen=p.get("Source",p["Package"]).split()
    version=origen[1].strip("()") if len(origen)>1 else p["Version"]
    return [p["Package"],p["Version"],p["Architecture"],origen[0],version]

def bloquear(paquetes,f):
    f.write_text("Paquete\tVersión\tArquitectura\tFuente\tVersión fuente\tRama\tSHA-256 del paquete\tURL oficial\n"+
     "".join("\t".join(lineas(p)+[p["rama"],p["SHA256"],referencia(p)])+"\n" for p in paquetes))

def ejecutar():
    a=argparse.ArgumentParser()
    a.add_argument("inventario",type=Path)
    a.add_argument("--historico",action="store_true",help="Cotejo de una instantánea histórica sin descargas")
    op=a.parse_args()
    actuales=dict(r.split("\t")[:2] for r in op.inventario.read_text().splitlines()[1:])
    nombres=sorted(actuales)
    versiones=indice(not op.historico,set(nombres))
    paquetes=[versiones[k] for k in nombres]
    for k in actuales:
        if actuales[k]!=versiones[k]["Version"]:
            print("Revisión",k,actuales[k],versiones[k]["Version"],flush=True)
    print("Total",len(nombres),"paquetes · bytes",sum(int(x["Size"]) for x in paquetes),flush=True)
    (datos/"debs").mkdir(exist_ok=True)
    bloquear(paquetes,datos/"verificables.tsv")
    if (datos/"verificables.tsv").read_bytes()!=op.inventario.read_bytes():
        raise ValueError("La instantánea firmada difiere del inventario fijado")
    faltan=[p for p in paquetes if not comprobar(p)]
    print("Coinciden",len(paquetes)-len(faltan),"pendientes",len(faltan),flush=True)
    if faltan:
        print(" ".join(p["Package"] for p in faltan))
        sys.exit(1)
if __name__=="__main__":
    ejecutar()
