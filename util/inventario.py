#!/usr/bin/python3
"""Inventario SPDX de las entradas de la distribución. Solo usa tablas de texto locales."""
import argparse,collections,hashlib,json,os,re,sys,uuid
from pathlib import Path
from urllib.parse import quote

BASE=Path(__file__).resolve().parents[1]
TERCEROS=BASE/"terceros"
PORTABLE=TERCEROS/"portable"
REFERENCIA=TERCEROS/"flatpak-2.0.spdx.json"
ENTRADAS,RELACIONES=132,134

def filas(p):
    for s in p.read_text(encoding="utf-8").splitlines()[1:]:
        yield s.split("\t")

def paquete(id_,nombre,version,fichero,h,origen,licencia="NOASSERTION",nota=""):
    if not (re.fullmatch(r"[a-f0-9]{64}",h) and re.fullmatch(r"[A-Za-z0-9.-]+",id_) and
            (origen in ("NONE","NOASSERTION") or origen.startswith("https://")) and
            fichero==Path(fichero).name):
        raise ValueError("Referencia de paquete inválida")
    p={"SPDXID":"SPDXRef-"+id_,"name":nombre,"versionInfo":version,"packageFileName":fichero,
       "filesAnalyzed":False,"downloadLocation":origen,"licenseConcluded":"NOASSERTION",
       "licenseDeclared":licencia,"copyrightText":"NOASSERTION",
       "checksums":[{"algorithm":"SHA256","checksumValue":h}]}
    if nota:
        p["comment"]=nota
    return p

def generar():
    ps=[]
    rel=[]
    def relacion(a,clase,b,detalle=None):
        d=dict(spdxElementId=a,relationshipType=clase,relatedSpdxElement=b)
        if detalle:
            d["comment"]=detalle
        rel.append(d)
    def agregar(p,tipo="OTHER",detalle=None):
        ps.append(p)
        if tipo:
            relacion("SPDXRef-PenguinFrameSorter",tipo,p["SPDXID"],detalle)
    pines="publicacion-2.0.sha256"
    sello={n:h for h,n in (s.split("  ",1) for s in
           (TERCEROS/pines).read_text().splitlines())}
    agregar(paquete("PenguinFrameSorter","PenguinFrameSorter","2.0","PenguinFrameSorter",sello["PenguinFrameSorter"],"NONE","GPL-3.0-or-later",
           "Suma del lanzador estático. SHA-256 del inventario de su núcleo "+sello["componentes.sha256"]+
           ". La licencia indicada corresponde al código propio. Véanse los avisos de cada componente."),None)
    relacion("SPDXRef-DOCUMENT","DESCRIBES","SPDXRef-PenguinFrameSorter")
    archivos=collections.Counter(r[2] for r in filas(PORTABLE/"archivos.tsv"))
    textos=collections.defaultdict(list)
    for r in filas(PORTABLE/"textos.tsv"):
        textos[r[2]].append("licencias/"+r[0])
    elegidos={r[0]:r for r in filas(TERCEROS/"kit.tsv")}
    nombres=set()
    for i,fila in enumerate(filas(PORTABLE/"componentes.tsv"),1):
        nombre,v,arq,fuente,vf,rama,h,url=fila
        if fila!=elegidos.get(nombre) or nombre in nombres:
            raise ValueError("Versión de Debian sin verificar o duplicada")
        nombres.add(nombre)
        p=paquete("Debian-"+str(i),nombre,v,url.rsplit("/",1)[1],h,url,
          nota="Debian 13, "+rama+". Paquete fuente "+fuente+" "+vf+". Ficheros incorporados directamente al núcleo según archivos.tsv, "+str(archivos[nombre])+".")
        p["supplier"]="Organization: Debian"
        p["externalRefs"]=[dict(referenceCategory="PACKAGE-MANAGER",referenceType="purl",
            referenceLocator="pkg:deb/debian/"+quote(nombre,safe=".-")+"@"+quote(v,safe=".-")+"?arch="+arq+"&distro=debian-13")]
        if nombre in textos:
            p["licenseComments"]="Consulte "+", ".join(textos[nombre])+"."
        agregar(p,"GENERATED_FROM" if archivos[nombre] else "OTHER",None if archivos[nombre] else
               "Referencia de construcción, enlace, fuentes o avisos. No implica que se ejecute el paquete completo.")
    if not archivos.keys()<=nombres or len(nombres)!=112:
        raise ValueError("Revisar el alcance de la instantánea de Debian")
    agregar(paquete("FFmpeg","FFmpeg","8.1.4","ffmpeg-8.1.4.tar.xz",
        "8155bdaf6640bfcec206d543a152832d1737a225eb64edf7d9e4f912f0f04bac",
        "https://ffmpeg.org/releases/ffmpeg-8.1.4.tar.xz",nota="Compilación reducida local. Consulte util/ffmpeg.sh y los avisos de FFmpeg."),"GENERATED_FROM")
    agregar(paquete("llama.cpp","llama.cpp","1.1.0","llama.cpp_1.1.0+dfsg.orig.tar.xz",
        "87cb77fd756841d039532370ff466dba10261c6968fccc00f2a8f037ee42c90e",
        "https://snapshot.debian.org/file/3a1a208234f7120e497def811dc1cf1a5ec315c8","MIT",
        "Fuente de Debian. Solo la biblioteca y la lectura de imágenes, con util/charla.sh. Sin servidor, red ni programas."),"GENERATED_FROM")
    for nombre,v,rama,fichero,n,h,url in filas(TERCEROS/"fuentes.tsv"):
        if nombre in ("tesseract","zbar") and fichero.endswith(".orig.tar.gz"):
            agregar(paquete("Codigo-"+nombre,nombre,v.split("-")[0],fichero,h,url,
                    nota="Fuente original de Debian para la compilación local con util/ocr.py."),"GENERATED_FROM")
    cabecera=BASE/"seguridad/onnxruntime_c_api.h"
    h=hashlib.sha256(cabecera.read_bytes()).hexdigest()
    if h!="7783e9664bdb0b1b36145b5c8587dd1bc9a399aa000edf2e3dd03003cafc6882":
        raise ValueError("Cabecera distinta")
    agregar(paquete("ORTHeader","ONNX Runtime C API","1.21.0",cabecera.name,h,
           "https://raw.githubusercontent.com/microsoft/onnxruntime/v1.21.0/include/onnxruntime/core/session/onnxruntime_c_api.h",
           "MIT","Cabecera de compilación de Microsoft. La biblioteca de ejecución procede de Debian."),"GENERATED_FROM")
    modelos=json.loads((BASE/"modelos/manifest.json").read_text())
    for i,(fichero,v) in enumerate(sorted(modelos.items()),1):
        local="sha256_original" in v
        p=paquete("Datos-"+str(i),v["nombre"],v["version"],fichero,v["sha256"],
          "NONE" if local else v["origen"],v["licencia"],v["proveedor"]+". "+v.get("conversion","Modelo o vocabulario incluido."))
        agregar(p,"DEPENDS_ON")
        if local:
            # Varias redes pueden salir de un mismo archivo oficial.
            clave="Pesos-"+v["version"]
            if clave not in {o["SPDXID"][8:] for o in ps}:
                agregar(paquete(clave,v["nombre"]+" original",v["version"],v["origen"].rsplit("/",1)[1],
                    v["sha256_original"],v["origen"],v["licencia"],"Pesos de partida. No se distribuye el archivo original."),None)
            relacion(p["SPDXID"],"GENERATED_FROM","SPDXRef-"+clave)
    agregar(paquete("Papirus","Papirus icon theme","20250501","papirus-icon-theme_20250501.orig.tar.gz",
            "3831a487f813479ad3224fdbfb0c7023f23056899bc78c93737f341aa655558e",
            "https://deb.debian.org/debian/pool/main/p/papirus-icon-theme/papirus-icon-theme_20250501.orig.tar.gz","GPL-3.0-only",
            "Veinticinco iconos sin cambios en terceros/papirus. util/papirus.py los convierte en los trazos de pfsorter/papirus.py."),"GENERATED_FROM")
    datos=(BASE/"pfsorter/temas-preciso.f16").read_bytes()
    agregar(paquete("Temas-preciso","Capa de temas","2.0","temas-preciso.f16",
        hashlib.sha256(datos).hexdigest(),"NONE","GPL-3.0-or-later",
        "Ajustada para este proyecto con imágenes públicas. Véase manual/PROCEDENCIA.md."),"DEPENDS_ON")
    datos=(BASE/"pfsorter/temas-preciso.i8").read_bytes()
    agregar(paquete("Ejemplos-preciso","Ejemplos de la capa de temas","2.0","temas-preciso.i8",
        hashlib.sha256(datos).hexdigest(),"NONE","GPL-3.0-or-later",
        "Resumen numérico de imágenes públicas. No contiene imágenes. Véase manual/MODELOS.md."),"DEPENDS_ON")
    ids={p["SPDXID"] for p in ps}
    if len(ids)!=len(ps) or len(ps)!=ENTRADAS or len(rel)!=RELACIONES:
        raise ValueError("Inventario incompleto")
    for r in rel:
        if r["spdxElementId"] not in ids|{"SPDXRef-DOCUMENT"} or r["relatedSpdxElement"] not in ids:
            raise ValueError("Enlace interno incorrecto")
    namespace=uuid.uuid5(uuid.NAMESPACE_OID,hashlib.sha256(json.dumps([ps,rel],sort_keys=True).encode()).hexdigest())
    d={"spdxVersion":"SPDX-2.3","SPDXID":"SPDXRef-DOCUMENT","dataLicense":"CC0-1.0",
       "name":"PenguinFrameSorter-2.0-flatpak-x86_64","documentNamespace":namespace.urn,
       "creationInfo":{"created":"2027-01-01T12:00:00Z","creators":["Tool: PenguinFrameSorter-inventario-2.0"]},
       "comment":"Inventario de procedencia a nivel de paquete. Los archivos .deb son referencias, no instaladores de la aplicación. Los listados de archivos, fuentes y avisos se suministran por separado. Plataforma externa requerida y no incluida: org.freedesktop.Platform/x86_64/26.08.",
       "packages":ps,"relationships":rel}
    return (json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode("utf-8")

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--generar",action="store_true",help="Emite el JSON en la salida estándar sin escribir archivos.")
    op=a.parse_args()
    b=generar()
    if op.generar:
        sys.stdout.buffer.write(b)
    else:
        if b!=REFERENCIA.read_bytes():
            raise SystemExit("El inventario difiere de los datos de referencia.")
        print("Inventario de procedencia reproducido.",ENTRADAS,"entradas con SHA-256 y",RELACIONES,"relaciones, incluido el documento.")
        print("Cotejo local de contenido y enlaces. Sin consultas de red ni evaluación de vulnerabilidades.")
if __name__=="__main__":
    main()
