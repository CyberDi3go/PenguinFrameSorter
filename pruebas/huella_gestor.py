"""Compare the disposable Flatpak profile with a platform-only run.
Compara el perfil sintético con una ejecución que utiliza solo la plataforma.
"""
import hashlib
import os
import re
import stat


def huella_gestor(hogar):
    """Only on the synthetic VM account. Characterize Flatpak's own loader
    cache before our executable starts. Never follow an unverified link.
    """
    base=hogar/".var/app/local.pfsorter.PenguinFrameSorter"
    assert base.resolve()==base and base.is_dir()
    objetos={}
    for p in base.rglob("*"):
        nombre=p.relative_to(base).as_posix()
        st=p.lstat()
        assert st.st_uid==os.getuid()
        if stat.S_ISDIR(st.st_mode):
            objetos[nombre]=("D",st.st_mode)
        elif stat.S_ISLNK(st.st_mode):
            assert nombre==".ld.so/active"
            destino=os.readlink(p)
            assert re.fullmatch("[0-9a-f]{64}",destino)
            objetos[nombre]=("L",destino)
        else:
            assert stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size<8<<20
            assert re.fullmatch(r"\.ld\.so/[0-9a-f]{64}",nombre)
            with os.fdopen(os.open(p,os.O_NOFOLLOW|os.O_RDONLY|os.O_NOATIME),"rb") as f:
                assert os.path.samestat(st,os.fstat(f.fileno()))
                assert f.read(17)==b"glibc-ld.so.cache"
                f.seek(0)
                objetos[nombre]=("F",st.st_size,hashlib.file_digest(f,"sha256").digest())
    assert [n for n in objetos if objetos[n][0]=="F"]==[".ld.so/"+objetos[".ld.so/active"][1]]
    return objetos
