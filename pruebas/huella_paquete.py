#!/usr/bin/python3
"""Read-only comparison for this particular lab build. Not a signature check.
Compara dos registros del mismo ensayo sin cambiar los archivos.
"""
from pathlib import Path
import hashlib
import os
import stat
import sys

NOMBRE="PenguinFrameSorter-1.0-dev-x86_64.flatpak"
OSTREE="9c9389839ee62809dc04b6ecfc1fb3659cf5867b627c54a1af78e7bce0000c98"
ENTREGA="f16f3c7766ecf407c0f3992d3a9390c1616634535a7bc59a9330f4d70a406535"
REPETICION="fddea48ddeb97805c0f8a8b4428c2b85beab523d7bb50fba5be4ebfe6b65a64f"
INSTANTES=(1798692177,1798699081)
TAMANO=423330696
# For these two observations only, GLib places child 1 (big-endian
# timestamp) here, immediately before child 3 (destination checksum).
# Solo para estos dos registros. El desplazamiento no es universal.
POSICION=423295928


def verificar(paquete,instalador):
    """Compare a trusted builder's own output or check the exact trial file.
    Never accept a rebuilt artifact as the reference download.
    """
    assert __debug__ and paquete.name==NOMBRE and paquete.resolve()==paquete
    previo=paquete.lstat()
    assert stat.S_ISREG(previo.st_mode) and previo.st_size==TAMANO
    with os.fdopen(os.open(paquete,os.O_NOFOLLOW|os.O_RDONLY|os.O_CLOEXEC),"rb") as f:
        assert os.path.samestat(previo,os.fstat(f.fileno()))
        resumen=hashlib.sha256()
        quedan=POSICION
        while quedan:
            b=f.read(min(quedan,1<<20))
            assert b
            resumen.update(b)
            quedan-=len(b)
        sello=f.read(8)
        resto=f.read(TAMANO-POSICION-8+1)
        assert len(sello)==8 and len(resto)==TAMANO-POSICION-8
        assert resto[:32].hex()==OSTREE
        despues=os.fstat(f.fileno())
        assert (previo.st_mtime_ns,previo.st_ctime_ns,previo.st_size)==(
            despues.st_mtime_ns,despues.st_ctime_ns,despues.st_size)
    assert os.path.samestat(previo,paquete.lstat())

    def suma(fecha):
        # Only the hash input changes, in memory. Never write a package.
        h=resumen.copy()
        h.update(fecha)
        h.update(resto)
        return h.hexdigest()

    actual=suma(sello)
    fecha=int.from_bytes(sello,"big")
    print("SHA-256",actual,NOMBRE)
    if instalador:
        assert actual==ENTREGA and fecha==INSTANTES[0]
    else:
        print("Solo comparación del constructor. Builder comparison only.")
    assert 0<fecha<1<<34
    a,b=(n.to_bytes(8,"big") for n in INSTANTES)
    assert suma(a)==ENTREGA and suma(b)==REPETICION
    diferentes=sum(u!=v for u,v in zip(a,b,strict=True))
    assert diferentes==2
    print("OSTree",OSTREE)
    print("GVariant · campo temporal",POSICION,"longitud",len(sello),"valor",fecha)
    print("Instantes de los dos controles",*INSTANTES)
    print("SHA-256 de la segunda construcción",REPETICION)
    print("Bytes distintos entre los dos registros",diferentes,"de",TAMANO)
    print("COMPARACION_DELTA_OK")


if __name__=="__main__":
    base=Path(__file__).resolve().parents[1]
    if not __debug__ or os.getuid()==0 or Path.cwd()!=base or sys.argv[1:] not in (
            ["--entrega"],["--reconstruccion"]):
        raise SystemExit("Usa --entrega o --reconstruccion desde la raíz de las fuentes.")
    entrega=sys.argv[1]=="--entrega"
    carpeta=base/("dist" if entrega else "build/flatpak/individual/paquetes")
    verificar(carpeta/NOMBRE,entrega)
