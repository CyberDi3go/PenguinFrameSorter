#!/usr/bin/python3
"""Validación opcional del inventario, sin descargar el esquema ni seguir enlaces.

Read only the local, pinned SPDX 2.3 schema and the package manifest.
The schema is not part of the distribution. No network resolver is needed.
"""
from pathlib import Path
from urllib.parse import urlsplit
import collections,copy,hashlib,json,re,sys

base=Path(__file__).resolve().parents[1]
# SPDX project, tag v2.3, schemas/spdx-schema.json
COMMIT="aadf3b0b8dbbabdb4d880b0fc714255fea436ff7"
BLOB="ee61e6686e885f8139c132647fd0b4f483b8fb81"
SUMA="239208b7ac287b3cf5d9a9af23f9d69863971102a5e1587a27a398b43490b89b"

def leer(p,limite):
    assert p.resolve()==p and p.is_file() and p.stat().st_size<=limite
    return p.read_bytes()

def local(d):
    if isinstance(d,dict):
        if "$ref" in d:
            assert d["$ref"].startswith("#/")
        for v in d.values():
            local(v)
    elif isinstance(d,list):
        for v in d:
            local(v)

def objeto(pares):
    assert len(dict(pares))==len(pares)
    return dict(pares)

def estructura(a):
    assert a["spdxVersion"]=="SPDX-2.3" and a["SPDXID"]=="SPDXRef-DOCUMENT"
    ps=a["packages"]
    enlaces=a["relationships"]
    assert (len(ps),len(enlaces))==(131,133)
    ids={p["SPDXID"] for p in ps}
    assert len(ids)==len(ps) and not a["SPDXID"] in ids
    dominios={"deb.debian.org","ffmpeg.org","huggingface.co","openaipublic.azureedge.net",
              "raw.githubusercontent.com","snapshot.debian.org","media.githubusercontent.com"}
    for p in ps:
        suma,=p["checksums"]
        assert suma["algorithm"]=="SHA256" and re.fullmatch("[0-9a-f]{64}",suma["checksumValue"])
        if p["downloadLocation"] not in ("NONE","NOASSERTION"):
            url=urlsplit(p["downloadLocation"])
            assert url.scheme=="https" and url.netloc in dominios
            assert not url.fragment and not url.query and url.path.startswith("/")
    assert collections.Counter(e["relationshipType"] for e in enlaces)=={
        "GENERATED_FROM":114,"OTHER":7,"DEPENDS_ON":11,"DESCRIBES":1}
    visitados={a["SPDXID"]}
    pendientes=enlaces[:]
    while pendientes:
        n=len(pendientes)
        for e in pendientes[:]:
            if e["spdxElementId"] in visitados:
                assert e["relatedSpdxElement"] in ids
                visitados.add(e["relatedSpdxElement"])
                pendientes.remove(e)
        assert len(pendientes)<n
    assert visitados==ids|{a["SPDXID"]}

def comprobar():
    if not __debug__ or len(sys.argv)!=1:
        raise SystemExit("Active las comprobaciones y ejecute sin parámetros")
    from jsonschema import Draft7Validator
    bruto=leer(base/"build/spdx-schema.json",45312)
    assert len(bruto)==45312 and hashlib.sha256(bruto).hexdigest()==SUMA
    assert hashlib.sha1(b"blob 45312\0"+bruto).hexdigest()==BLOB
    esquema=json.loads(bruto,object_pairs_hook=objeto)
    assert esquema["$id"]=="http://spdx.org/rdf/terms/2.3"
    local(esquema)
    Draft7Validator.check_schema(esquema)
    control=Draft7Validator(esquema,format_checker=Draft7Validator.FORMAT_CHECKER)
    a=json.loads(leer(base/"terceros/flatpak-2.0.spdx.json",1<<20),object_pairs_hook=objeto)
    control.validate(a)
    estructura(a)
    sin_campo=copy.deepcopy(a)
    del sin_campo["packages"][0]["downloadLocation"]
    assert not control.is_valid(sin_campo)
    roto=copy.deepcopy(a)
    roto["relationships"][0]["relatedSpdxElement"]="SPDXRef-Desconocido"
    try:
        estructura(roto)
    except AssertionError:
        pass
    else:
        raise AssertionError("Falta de destino no detectada")
    print("SPDX 2.3 · Esquema fijo de SPDX, revisión",COMMIT)
    print("SHA-256 del esquema",SUMA)
    print("SPDX_OK ·",len(a["packages"]),"paquetes con SHA-256 y",len(a["relationships"]),"relaciones. Dos controles negativos.")
    print("El control de formato no verifica la licencia ni la seguridad de cada componente.")

if __name__=="__main__":
    comprobar()
