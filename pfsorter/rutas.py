"""Solo el selector ve el sistema anfitrión. Nunca recorre recursivamente."""
import os
import re
import stat
import unicodedata
from base import (B,recinto,RUTA,DIR,SOLO,NA,comprobar,cerrar,identidad,huella,estable,
                  Fallo,proteger,encerrar,enviar,atender,codigo,vigencia,hijo,recibir,terminar,CORE)

LOCALES=frozenset(("ext2","ext3","ext4","xfs","btrfs","f2fs","tmpfs","vfat",
                   "exfat","ntfs3","bcachefs","jfs","reiserfs"))
# No inferir que FUSE, autofs, una superposición o un montaje de red es local.
RECHAZAR = ("/proc","/sys","/dev","/run/lock","/run/user/{}/gvfs".format(os.getuid()))

def debajo(p, r):
    return p==r or p.startswith(r.rstrip("/")+"/")

def cruza(p, q):
    return debajo(p,q) or debajo(q,p)

def partes(p, absoluto=False):
    comprobar(isinstance(p,str) and not ("\0" in p) and p.startswith("/")==absoluto,"ENLACE")
    if p==("/" if absoluto else ""):
        return []
    a=p[int(absoluto):].split("/")
    comprobar(len(a)<=256 and all(x not in ("",".","..") and len(os.fsencode(x))<=255 for x in a),"ENLACE")
    return a

def limpiar_exclusiones(ramas):
    comprobar(isinstance(ramas,list) and len(ramas)<=4096 and
              all(type(p) is str for p in ramas),"SELECCION")
    elegidas=set()
    for p in sorted(set(ramas),key=lambda p:(p.count("/"),p)):
        a=partes(p)
        comprobar(a,"EXCLUIDA")
        if not any("/".join(a[:i]) in elegidas for i in range(1,len(a))):
            elegidas.add(p)
    return sorted(elegidas)

def excluida(p, bloqueadas):
    if not bloqueadas:
        return False
    while p:
        if p in bloqueadas:
            return True
        p=p.rpartition("/")[0]
    return False

def desmontar(s):
    return re.sub(r"\\([0-7]{3})",lambda m:chr(int(m[1],8)),s)

def montajes():
    resultado={}
    with open("/proc/self/mountinfo","rt",encoding="utf-8",errors="surrogateescape") as f:
        for linea in f:
            a,b=linea.rstrip("\n").split(" - ",1)
            n,_,dev,raiz,sitio,opciones,*_=a.split(" ")
            fs,disco,superbloque,*_=b.split(" ")
            resultado[int(n)]=(desmontar(sitio),fs,dev,desmontar(raiz),desmontar(disco),opciones+","+superbloque)
    comprobar(resultado,"LOCAL")
    return resultado

def locales(p,tabla,objetivo=True):
    """Descarta los tipos no locales antes de abrir cualquier componente."""
    partes(p,True)
    if any(debajo(p,r) for r in RECHAZAR) and not debajo(p,"/dev/shm"):
        raise Fallo("LOCAL")
    candidatos=[]
    for n,(sitio,fs,dev,raiz,disco,opciones) in tabla.items():
        if debajo(p,sitio):
            if fs not in LOCALES:
                if recinto.FLATPAK and recinto.entregada(p,n,tabla[n]):
                    candidatos.append((len(sitio),n))
                    continue
                # El árbol de /dev no se enumera. Se admite su tmpfs de usuario.
                if (sitio=="/dev" and debajo(p,"/dev/shm")) or (
                    sitio=="/" and fs=="overlay" and debajo(p,"/dev/shm")):
                    continue
                raise Fallo("LOCAL")
            # Un subvolumen de Btrfs es habitual en Arch. Su raíz debe
            # coincidir exactamente con la declarada por el superbloque.
            if raiz!="/" and not (recinto.FLATPAK and recinto.concedido(sitio,n,tabla[n])):
                comprobar(fs=="btrfs" and any(v.startswith("subvol=") and
                          desmontar(v[7:])==raiz for v in opciones.split(",")),"SOLAPA")
            comprobar(not (disco.startswith(("//","/dev/nbd","/dev/rbd","/dev/drbd","/dev/etherd/",
                              "/dev/loop","/dev/ublk")) or "_netdev" in opciones),"LOCAL")
            candidatos.append((len(sitio),n))
        elif objetivo and debajo(sitio,p):
            raise Fallo("MONTAJE")
    comprobar(candidatos,"LOCAL")
    return max(candidatos)[1]

def anclar(p,tabla=None,objetivo=True,archivo=False,vetadas=frozenset(),*,origen=None,raiz_previa=None):
    """Check the selected origin on the same descriptor chain used for access.

    A previously excluded inode may only be inspected as the *last* O_PATH
    component when checking its own identity. Never follow it as a parent.
    """
    tabla=tabla if tabla is not None else montajes()
    mid=locales(p,tabla,objetivo)
    if origen is not None:
        comprobar(debajo(p,origen[0]) and origen[0]!="/","CAMBIO")
    fd=os.open("/",RUTA|os.O_DIRECTORY)
    try:
        prefijo=""
        a=partes(p,True)
        for i,k in enumerate(a):
            prefijo+="/"+k
            n=os.open(k,RUTA,dir_fd=fd)
            os.close(fd)
            fd=n
            t=os.fstat(n)
            comprobar(not stat.S_ISLNK(t.st_mode),"ENLACE")
            ident=tuple(identidad(t))
            if ident in vetadas:
                comprobar(i==len(a)-1 and raiz_previa==ident,"EXCLUIDA")
            comprobar((archivo and i==len(a)-1 and stat.S_ISREG(t.st_mode)) or
                      stat.S_ISDIR(t.st_mode),"ENLACE")
            m=B.montaje(n)
            comprobar(m in tabla and debajo(prefijo,tabla[m][0]),"LOCAL")
            comprobar(tabla[m][1] in LOCALES or (debajo(p,"/dev/shm") and prefijo=="/dev") or
                      (recinto.FLATPAK and recinto.es_portal(m,tabla[m])),"LOCAL")
            if origen is not None and prefijo==origen[0]:
                comprobar(disco(n,tabla)==origen[1],"CAMBIO")
            # Una sustitución del punto de montaje no se resuelve en su directorio subyacente.
            if any(prefijo==v[0] for v in tabla.values()):
                comprobar(tabla[m][0]==prefijo,"CAMBIO")
        comprobar(B.montaje(fd)==mid,"CAMBIO")
        return fd
    except BaseException:
        os.close(fd)
        raise

def fisica(p,tabla):
    sitio,fs,dev,raiz,dispositivo,_=tabla[locales(p,tabla,False)]
    ruta=raiz.rstrip("/")+"/"+p[len(sitio):].lstrip("/")
    # Una raíz montada dos veces, normalizaciones Unicode y volúmenes
    # insensibles a mayúsculas tampoco definen zonas independientes.
    return (dispositivo if fs=="btrfs" else dev),unicodedata.normalize("NFC",ruta.casefold())

def ascendencia(fd):
    vistos=set()
    d=os.dup(fd)
    try:
        for _ in range(258):
            clave=tuple(identidad(os.fstat(d)))
            if clave in vistos:
                return vistos
            vistos.add(clave)
            padre=os.open("..",RUTA|os.O_DIRECTORY,dir_fd=d)
            if B.montaje(padre)!=B.montaje(d):
                os.close(padre)
                return vistos
            os.close(d)
            d=padre
        raise Fallo("LIMITE")
    finally:
        os.close(d)

def separar(rutas,prohibidas,tabla):
    if recinto.FLATPAK:
        recinto.independientes(rutas)
    vistas=[]
    ids=set()
    ancestros=set()
    identidad_por_ruta={}
    for p in rutas:
        comprobar(p and p!="/" and not any(cruza(p,f) for f in prohibidas if f),"SOLAPA")
        with cerrar(anclar(p,tabla)) as fd:
            i=tuple(identidad(os.fstat(fd)))
            d,c=fisica(p,tabla)
            padres=ascendencia(fd)
            comprobar(i not in ancestros and not ids.intersection(padres) and all(not cruza(p,r) and
                      not (dev==d and cruza(c,f)) for r,dev,f in vistas),"SOLAPA")
            for r in prohibidas:
                if not r:
                    continue
                try:
                    k,g=fisica(r,tabla)
                except Fallo:
                    continue
                comprobar(k!=d or not cruza(c,g),"SOLAPA")
            ids.add(i)
            ancestros.update(padres)
            vistas.append((p,d,c))
            identidad_por_ruta[p]=disco(fd,tabla)
    return identidad_por_ruta

def comprobar_destino(p,fd,identidades,prohibidas):
    """Compara con los descriptores de la primera validación antes de delegar acceso."""
    tabla=montajes()
    comprobar(disco(fd,tabla)==identidades[p],"CAMBIO")
    comprobar(separar(list(identidades),prohibidas,tabla)==identidades,"CAMBIO")
    comprobar(disco(fd,tabla)==identidades[p],"CAMBIO")

def disco(fd,tabla):
    n=B.montaje(fd)
    comprobar(n in tabla,"CAMBIO")
    _,fs,dev,raiz,dispositivo,_=tabla[n]
    if recinto.FLATPAK and recinto.es_portal(n,tabla[n]):
        # The portal gives no filesystem type or creation date.
        return [*identidad(os.fstat(fd)),"portal","",raiz,"",B.nacimiento(fd)]
    # st_dev e inodo se vuelven a contrastar. Si cambia un dato se requiere revisión.
    return [*identidad(os.fstat(fd)),fs,dev,raiz,dispositivo,B.nacimiento(fd)]

def directorio_na(fd):
    try:
        return os.open(".",DIR|NA,dir_fd=fd)
    except PermissionError:
        # Un montaje verificablemente RO también evita actualizar atime.
        comprobar(os.fstatvfs(fd).f_flag & (os.ST_RDONLY | os.ST_NOATIME),"PERMISO")
        return os.open(".",DIR,dir_fd=fd)

def carpetas(p,bloqueadas,limite=1000,desde="",vetadas=frozenset(),*,origen=None):
    tabla=montajes()
    comprobar(not any(debajo(p,x) for x in bloqueadas),"EXCLUIDA")
    with cerrar(anclar(p,tabla,False,vetadas=vetadas,origen=origen)) as raiz:
        try:
            d=directorio_na(raiz)
        except Fallo as error:
            if error.codigo!="PERMISO" or recinto.FLATPAK:
                raise
            # O_NOATIME puede requerir ser propietario. En ese caso solo se
            # enumera el nivel solicitado en un montaje privado de solo lectura.
            s,pid=hijo(navegar_ro,raiz,tabla,p,bloqueadas,limite,desde,vetadas,conservar=(raiz,))
            try:
                datos=recibir(s)
                comprobar(not datos.get("error"),datos.get("error","PERMISO"))
                return datos
            finally:
                terminar(s,pid)
        with cerrar(d):
            return enumerar(d,tabla,p,bloqueadas,limite,desde,vetadas)

def navegar_ro(s,original,tabla,p,bloqueadas,limite,desde,vetadas):
    os.fchdir(original)
    os.unshare(os.CLONE_NEWNS)
    with cerrar(os.open(".",RUTA|os.O_DIRECTORY)) as fd:
        comprobar(identidad(os.fstat(fd))==identidad(os.fstat(original)),"CAMBIO")
        comprobar(not B.enlazar_ro(fd,os.fsencode(CORE+"/ranura"),0))
    os.close(original)
    encerrar(CORE+"/ranura")
    comprobar(os.statvfs("/").f_flag & os.ST_RDONLY)
    proteger()
    with cerrar(os.open("/",DIR)) as fd:
        enviar(s,enumerar(fd,tabla,p,bloqueadas,limite,desde,vetadas))

def enumerar(d,tabla,p,bloqueadas,limite,desde,vetadas):
    halladas=[]
    excluidas=frozenset(bloqueadas)
    # Por demanda, sin iconos, miniaturas, historial, carpetas de otros volúmenes o red.
    with os.scandir(d) as it:
        for ent in it:
            k=ent.name
            if k<=desde:
                continue
            r=p.rstrip("/")+"/"+k
            if excluida(r,excluidas):
                continue
            try:
                locales(r,tabla,False)
                if ent.is_dir(follow_symlinks=False):
                    if vetadas and tuple(identidad(ent.stat(follow_symlinks=False))) in vetadas:
                        continue
                    halladas.append(k)
                    if len(halladas)>2*limite:
                        halladas=sorted(halladas)[:limite+1]
            except (Fallo,OSError):
                continue
    return {"rutas":sorted(halladas)[:limite],"mas":len(halladas)>limite}

def acceso(raiz,p,carpeta=False,vetadas=frozenset()):
    """Recorre una ruta relativa. Cada paso ancla el inodo sin seguir enlaces."""
    a=partes(p)
    comprobar(a or carpeta,"ENLACE")
    d=os.dup(raiz)
    try:
        for i,k in enumerate(a):
            esdir=carpeta or i<len(a)-1
            n=os.open(k,RUTA,dir_fd=d)
            with cerrar(n):
                t=os.fstat(n)
                comprobar(B.montaje(n)==B.montaje(raiz),"MONTAJE")
                comprobar(tuple(identidad(t)) not in vetadas,"PERFIL")
                comprobar(stat.S_ISDIR(t.st_mode) if esdir else stat.S_ISREG(t.st_mode),"ENLACE")
                if esdir:
                    nuevo=os.dup(n)
                else:
                    # An alias may also exist in an excluded or ungranted
                    # tree. Don't open its contents to find out.
                    if recinto.FLATPAK:
                        comprobar(t.st_nlink==1,"VINCULO")
                    try:
                        nuevo=os.open(k,SOLO|NA,dir_fd=d)
                    except PermissionError:
                        comprobar(os.fstatvfs(d).f_flag & (os.ST_RDONLY|os.ST_NOATIME),"PERMISO")
                        nuevo=os.open(k,SOLO,dir_fd=d)
            os.close(d)
            d=nuevo
            comprobar(identidad(os.fstat(d))==identidad(t) and B.montaje(d)==B.montaje(raiz),"CAMBIO")
            if recinto.FLATPAK and not esdir:
                comprobar(os.fstat(d).st_nlink==1,"VINCULO")
        if carpeta:
            with cerrar(d):
                return directorio_na(d)
        return d
    except BaseException:
        try:
            os.close(d)
        except OSError:
            pass
        raise

def recorrer(raiz,bloqueadas,vetadas=frozenset()):
    def nivel(p):
        try:
            with cerrar(acceso(raiz,p,True,vetadas)) as fd, os.scandir(fd) as it:
                inicial=os.fstat(fd)
                for ent in it:
                    r=(p+"/" if p else "")+ent.name
                    # Importante: ni stat ni open sobre una entrada excluida.
                    if r in bloqueadas:
                        continue
                    try:
                        t=ent.stat(follow_symlinks=False)
                        comprobar(tuple(identidad(t)) not in vetadas,"PERFIL")
                        if stat.S_ISDIR(t.st_mode):
                            yield from nivel(r)
                        elif stat.S_ISREG(t.st_mode):
                            if recinto.FLATPAK:
                                comprobar(t.st_nlink==1,"VINCULO")
                            yield [r,huella(t),""]
                        else:
                            yield [r,None,"ENLACE" if stat.S_ISLNK(t.st_mode) else "ESPECIAL"]
                    except (Fallo,OSError) as e:
                        if codigo(e) in ("PERFIL","CAMBIO","DISCO","PROTECCION","MONTAJE"):
                            raise
                        yield [r,None,codigo(e)]
                comprobar(huella(os.fstat(fd))==huella(inicial),"CAMBIO")
        except (Fallo,OSError) as e:
            if codigo(e) in ("PERFIL","CAMBIO","DISCO","PROTECCION","MONTAJE"):
                raise
            yield [p+"/",None,codigo(e)]
    yield from nivel("")

def lector(sock,origen,montaje,exclusiones):
    if recinto.FLATPAK:
        recinto.datos(origen,recinto.LECTURA)
    else:
        # Nueva copia del espacio de montajes. Nada se propaga al anfitrión.
        os.fchdir(origen)
        os.unshare(os.CLONE_NEWNS)
        with cerrar(os.open(".",RUTA|os.O_DIRECTORY)) as d:
            comprobar(identidad(os.fstat(d))==identidad(os.fstat(origen)),"CAMBIO")
            comprobar(B.enlazar_ro(d,os.fsencode(montaje),0)==0)
        os.close(origen)
        encerrar(montaje)
    raiz=os.open(".",RUTA|os.O_DIRECTORY)
    comprobar(recinto.protegida(raiz) if recinto.FLATPAK else os.statvfs(".").f_flag & os.ST_RDONLY)
    proteger()
    bloqueadas=set(exclusiones)
    vetadas={tuple(d[:2]) for d in exclusiones.values()} if isinstance(exclusiones,dict) else set()
    flujo=None
    def resolver(q):
        nonlocal flujo
        vigencia()
        op=q["op"]
        if op=="inicio":
            flujo=recorrer(raiz,bloqueadas,vetadas)
            return {}
        if op=="lote":
            comprobar(flujo is not None,"REVISION")
            datos=[]
            final=False
            for _ in range(192):
                x=next(flujo,None)
                if x is None:
                    final=True
                    break
                datos.append(x)
            return {"datos":datos,"final":final}
        if op=="abrir":
            comprobar(not excluida(q["ruta"],bloqueadas),"EXCLUIDA")
            fd=acceso(raiz,q["ruta"],vetadas=vetadas)
            try:
                estable(fd,q["huella"])
                return {"_fd":fd,"nacimiento":B.nacimiento(fd)}
            except BaseException:
                os.close(fd)
                raise
        if op=="fin":
            return {}
        raise Fallo("SELECCION")
    enviar(sock,{"ro":True,"aislado":True})
    atender(sock,resolver)
