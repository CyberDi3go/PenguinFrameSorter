#!/usr/bin/python3
"""Fotos públicas CC0 para los ensayos del buscador y de los vídeos breves.

Content is CC0, pinned by hash and held outside the source and build kits. No network, observer details or locations.
"""
from pathlib import Path
import hashlib,os,re,stat

base=Path(__file__).resolve().parents[1]
manifiesto="a958f15eafb41df3fa3447982d98963a9bd5f99cf025bc154100f669ecb7a212"
esperadas={"ajuste":[13]*20+[14]*9+[12]*9+[0]*16,
           "reserva":[13]*22+[14]*11+[12]*8+[0]*16}


def casos(grupo):
    raiz=base/"build/aves-banco"
    assert raiz.resolve()==raiz
    datos=(base/"terceros/fauna.tsv").read_bytes()
    assert hashlib.sha256(datos).hexdigest()==manifiesto
    filas=datos.decode("ascii").splitlines()
    assert filas[0]=="grupo\tclase\torden\tfuente\tregistro\tfoto\tsha256\tbytes"
    # Also disallow overlap with the original bird benchmark.
    previa=[s.split("\t") for s in (base/"terceros/aves.tsv").read_text().splitlines()[1:]]
    registros={("gbif",s[1]) for s in previa}
    fotos={s[2] for s in previa}
    hashes={s[3] for s in previa}
    grupos={g:[] for g in esperadas}
    contenido=[]
    for linea in filas[1:]:
        g,clase,taxon,fuente,registro,foto,h,t=linea.split("\t")
        assert fuente in ("gbif","inaturalist") and taxon
        assert all(re.fullmatch(r"[1-9][0-9]{3,14}",v) for v in (registro,foto))
        assert (fuente,registro) not in registros and foto not in fotos and h not in hashes
        assert re.fullmatch("[a-f0-9]{64}",h) and 1000<int(t)<=1250000
        fotos.add(foto)
        registros.add((fuente,registro))
        hashes.add(h)
        grupos[g].append(int(clase))
        if g!=grupo:
            continue
        with os.fdopen(os.open(raiz/(h+".jpg"),os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY),"rb") as f:
            a=os.fstat(f.fileno())
            assert stat.S_ISREG(a.st_mode) and a.st_size==int(t)
            b=f.read(int(t)+1)
        assert len(b)==int(t) and hashlib.sha256(b).hexdigest()==h
        assert b.startswith(b"\xff\xd8\xff") and b.endswith(b"\xff\xd9")
        contenido.append(b)
    assert grupos==esperadas and len(contenido)==len(esperadas[grupo])
    return contenido
