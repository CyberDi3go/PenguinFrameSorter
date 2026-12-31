"""Escritor aislado. Solo crea salidas nuevas en un único destino confirmado."""
import base64
import fcntl
import hashlib
import re
import select
import secrets
from base import *
from rutas import partes
from conceptos import ramas_copias

def escribir(fd,d):
    v=memoryview(d)
    while v:
        n=os.write(fd,v)
        comprobar(n>0,"DISCO")
        v=v[n:]

def sincronizar(fd):
    os.fsync(fd)

def limitado(fd):
    salida={}
    problemas=[]
    usados=0
    try:
        for nombre in os.listxattr(fd):
            if nombre.startswith("user.document-portal."):
                # Ubicación que añade el portal. No es un atributo del archivo.
                continue
            try:
                valor=os.getxattr(fd,nombre)
                usados+=len(valor)+len(os.fsencode(nombre))
                if usados>1<<20:
                    problemas.append("XATTR_LIMITE")
                    break
                salida[nombre]=base64.b64encode(valor).decode("ascii")
            except OSError:
                problemas.append("XATTR_LECTURA")
    except OSError:
        problemas.append("XATTR_LISTA")
    t=os.fstat(fd)
    return dict(modo=stat.S_IMODE(t.st_mode),uid=t.st_uid,gid=t.st_gid,
                atime=t.st_atime_ns,mtime=t.st_mtime_ns,ctime=t.st_ctime_ns,
                nacimiento=B.nacimiento(fd),xattr=salida),problemas

def aplicar(dst,v):
    # No otorgar permisos de ejecución, escritura compartida, set-id ni capacidades.
    p=[]
    try:
        os.fchmod(dst,(v["modo"]&0o600)|0o400)
    except OSError:
        p.append("PERMISOS")
    for nombre,b64 in v["xattr"].items():
        if (not nombre.startswith("user.") or nombre.startswith((
                "user.trusted","user.overlay.","user.xdg.trusted","user.mime_type","user.pax."))):
            p.append("XATTR_NO_SEGURO")
            continue
        try:
            os.setxattr(dst,nombre,base64.b64decode(b64),os.XATTR_CREATE)
        except OSError:
            p.append("XATTR_NO_ADMITIDO")
    try:
        os.utime(dst,ns=(v["atime"],v["mtime"]))
    except (OSError,OverflowError):
        p.append("FECHAS")
    return p

def rotulador(sock):
    """Aplica permisos y fechas a la copia nueva. Nunca recibe un original."""
    def resolver(q):
        vigencia()
        if q["op"]=="fin":
            return {}
        # Originals only ever arrive open for reading. Landlock denies the rest.
        comprobar(q["op"]=="aplicar" and stat.S_ISREG(os.fstat(q["_fd"]).st_mode) and
                  fcntl.fcntl(q["_fd"],fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDWR)
        return {"avisos":aplicar(q["_fd"],q["atributos"])}
    atender(sock,resolver)

def diferencia(original,otro):
    return [k.upper() for k in original if otro.get(k)!=original[k]]

def publicar(d,temp,nombre):
    if B.no_reemplazar(d,os.fsencode(temp),os.fsencode(nombre)):
        e=C.get_errno()
        raise OSError(e,os.strerror(e))
    sincronizar(d)

def clave_dir(fd):
    return [*identidad(os.fstat(fd)),B.nacimiento(fd)]

def abrir_componente(d,nombre,crear):
    if crear:
        try:
            os.mkdir(nombre,0o700,dir_fd=d)
            sincronizar(d)
        except FileExistsError:
            pass
    n=os.open(nombre,DIR|NA,dir_fd=d)
    try:
        t=os.fstat(n)
        comprobar(t.st_uid==os.getuid() and t.st_mode&0o077==0 and B.montaje(n)==B.montaje(d),"CAMBIO")
        return n
    except BaseException:
        os.close(n)
        raise

def caminar(raiz,nombres,crear):
    d=os.dup(raiz)
    try:
        for k in nombres:
            siguiente=abrir_componente(d,k,crear)
            os.close(d)
            d=siguiente
        return d
    except BaseException:
        os.close(d)
        raise

def comprobar_actual(d,n,fd):
    t=os.stat(n,dir_fd=d,follow_symlinks=False)
    comprobar(stat.S_ISREG(t.st_mode) and t.st_nlink==1 and
              identidad(t)==identidad(os.fstat(fd)),"CAMBIO")

def comparar(src,dst,h,sha,progreso):
    esperado=h[2]
    estable(src,h)
    a=os.fstat(dst)
    comprobar(a.st_size==esperado and a.st_nlink==1 and identidad(a)!=h[:2],"INTEGRIDAD")
    hs=hashlib.sha256()
    hd=hashlib.sha256()
    for pos in range(0,esperado,BLOQUE):
        n=min(esperado-pos,BLOQUE)
        x=os.pread(src,n,pos)
        y=os.pread(dst,n,pos)
        comprobar(len(x)==n and x==y,"INTEGRIDAD")
        hs.update(x)
        hd.update(y)
        progreso(n)
    comprobar(not os.pread(src,1,esperado) and not os.pread(dst,1,esperado),"INTEGRIDAD")
    comprobar(hs.hexdigest()==sha==hd.hexdigest(),"INTEGRIDAD")
    estable(src,h)
    estable(dst,huella(a))

class Exportador:
    def __init__(self,sock,rotulos):
        self.sock=sock
        self.rotulos=rotulos
        self.raiz=os.open(".",DIR|NA)
        if recinto.FLATPAK:
            recinto.espacio_propio(recinto.COPIAS,self.raiz)
        self.d=None
        self.actual=None
        self.informe=None
        self.procesado=0
        self.anterior=time.monotonic()

    def estado(self):
        v=os.fstatvfs(self.raiz)
        comprobar(not v.f_flag & os.ST_RDONLY,"PERMISO")
        return {"libres":v.f_bavail*v.f_frsize,"bloque":v.f_frsize,
                "disco":clave_dir(self.raiz),"nombre_max":v.f_namemax}

    def iniciar(self,q):
        comprobar(self.d is None and bool(re.fullmatch("[0-9a-f]{24}",q["id"])),"SIN_PLAN")
        en=q.get("carpetas_en",False)
        self.privados=q.get("privados",False)
        comprobar(type(en) is bool and type(self.privados) is bool,"SIN_PLAN")
        self.ramas=ramas_copias(en)
        self.nombre="PenguinFrameSorter-"+q["id"]
        if recinto.FLATPAK:
            recinto.espacio_propio(recinto.COPIAS,self.raiz)
        if not q.get("continuar"):
            os.mkdir(self.nombre,0o700,dir_fd=self.raiz)
            sincronizar(self.raiz)
        self.d=abrir_componente(self.raiz,self.nombre,False)
        fcntl.flock(self.d,fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.sello=clave_dir(self.d)
        if q.get("continuar"):
            comprobar(q["continuar"]==self.sello,"CAMBIO")
        return {"sello":self.sello}

    def reconfirmar(self):
        comprobar(self.d is not None,"SIN_PLAN")
        with cerrar(abrir_componente(self.raiz,self.nombre,False)) as raiz:
            comprobar(self.sello==clave_dir(raiz),"CAMBIO")
            if self.actual:
                with cerrar(caminar(raiz,self.partes,False)) as r:
                    comprobar(clave_dir(r)==clave_dir(self.actual[0]),"CAMBIO")

    def ruta_autorizada(self,relativa):
        # A writer accepts exactly one planned language. The private root
        # requires separate permission, even for an otherwise valid path.
        a=partes(relativa)
        privada,principal,repetida=self.ramas
        comprobar(3<=len(a)<=10,"SIN_PLAN")
        i=0
        if a[0]==privada:
            comprobar(self.privados,"PRIVADO")
            i=1
        comprobar(len(a)>=3+i and a[i] in (principal,repetida),"SIN_PLAN")
        return a

    def preparar(self,q):
        self.reconfirmar()
        comprobar(self.actual is None,"PENDIENTE")
        a=self.ruta_autorizada(q["rel"])
        self.partes=a[:-1]
        d=caminar(self.d,self.partes,True)
        nombre=a[-1]
        f=None
        try:
            try:
                existente=os.stat(nombre,dir_fd=d,follow_symlinks=False)
            except FileNotFoundError:
                existente=None
            reanuda=existente is not None
            if reanuda:
                comprobar(stat.S_ISREG(existente.st_mode) and existente.st_nlink==1 and q.get("token"),"COLISION")
                comprobar(identidad(existente)==q["token"]["id"][:2],"COLISION")
                f=os.open(nombre,SOLO|NA,dir_fd=d)
                comprobar(clave_dir(f)==q["token"]["id"],"COLISION")
                temp=""
            else:
                comprobar(not q.get("verificado"),"CAMBIO")
                temp=".pfsorter-"+secrets.token_hex(12)+".parcial"
                f=os.open(temp,os.O_EXCL|os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC|NA,0o600,dir_fd=d)
                sincronizar(d)
            comprobar(B.montaje(f)==B.montaje(d))
            token={"id":clave_dir(f),"temp":temp}
            self.actual=(d,nombre,f,temp,token)
            return {"token":token,"revisar":reanuda}
        except BaseException:
            if f is not None:
                os.close(f)
            os.close(d)
            raise

    def avanzar(self,n):
        self.procesado+=n
        t=time.monotonic()
        if t-self.anterior>.25:
            self.anterior=t
            enviar(self.sock,{"avance":self.procesado})
            # Una cancelación no borra el provisional y no se confunde con éxito.
            r=recibir(self.sock)
            comprobar(r.get("seguir") is True,"CERRADO")

    def verificar_salida(self,q):
        """Cierra el lote comprobando también las primeras salidas publicadas."""
        self.reconfirmar()
        a=self.ruta_autorizada(q["rel"])
        try:
            with cerrar(caminar(self.d,a[:-1],False)) as d, cerrar(os.open(a[-1],RUTA,dir_fd=d)) as f:
                t=os.fstat(f)
                comprobar(stat.S_ISREG(t.st_mode) and t.st_nlink==1 and
                          clave_dir(f)==q["id"] and huella(t)==q["firma"] and
                          B.montaje(f)==B.montaje(d),"CAMBIO")
                comprobar_actual(d,a[-1],f)
                with cerrar(caminar(self.d,a[:-1],False)) as final:
                    comprobar(clave_dir(final)==clave_dir(d),"CAMBIO")
                return {"atime":t.st_atime_ns}
        except (FileNotFoundError,NotADirectoryError):
            raise Fallo("CAMBIO")

    def abandonar(self):
        if self.actual:
            os.close(self.actual[2])
            os.close(self.actual[0])
            self.actual=None

    def copiar(self,q):
        self.reconfirmar()
        d,n,f,temp,token=self.actual
        src=q["_fd"]
        comprobar(fcntl.fcntl(src,fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDONLY)
        h=q["firma"]
        sha=q["sha"]
        comprobar(q["token"]==token,"SIN_PLAN")
        estable(src,h)
        attrs,avisos=limitado(src)
        self.procesado=0
        if temp:
            x=hashlib.sha256()
            for pos in range(0,h[2],BLOQUE):
                tam=min(BLOQUE,h[2]-pos)
                b=os.pread(src,tam,pos)
                comprobar(len(b)==tam,"CAMBIO")
                x.update(b)
                escribir(f,b)
                self.avanzar(tam)
            comprobar(x.hexdigest()==sha,"CAMBIO")
            estable(src,h)
            sincronizar(f)
            comparar(src,f,h,sha,self.avanzar)
            avisos+=pedir(self.rotulos,"aplicar",fd=f,atributos=attrs)["avisos"]
            sincronizar(f)
            self.reconfirmar()
            comprobar_actual(d,temp,f)
            estable(src,h)
            publicar(d,temp,n)
        comprobar_actual(d,n,f)
        fd=os.open(n,SOLO|NA,dir_fd=d)
        try:
            comprobar(clave_dir(fd)==token["id"],"CAMBIO")
            comparar(src,fd,h,sha,self.avanzar)
            atributos,problemas=limitado(fd)
            self.reconfirmar()
            comprobar_actual(d,n,fd)
            estable(src,h)
            avisos+=problemas+diferencia(attrs,atributos)
            return {"_fd":fd,"origen":attrs,"copia":atributos,"diferencias":sorted(set(avisos)),
                    "firma":huella(os.fstat(fd)),
                    "bytes":h[2],"integridad":"IDENTICA","revalidada":not temp}
        except BaseException:
            os.close(fd)
            raise

    def manifiesto(self,q):
        self.reconfirmar()
        if q["op"]=="informe_inicio":
            comprobar(self.informe is None)
            self.iname="manifiesto-"+secrets.token_hex(6)+".jsonl"
            self.itemp="."+self.iname+".parcial"
            self.informe=os.open(self.itemp,os.O_CREAT|os.O_EXCL|os.O_RDWR|os.O_NOFOLLOW|NA,0o600,dir_fd=self.d)
            self.sum=hashlib.sha256()
        elif q["op"]=="informe_lote":
            for fila in q["filas"]:
                comprobar(set(fila)<=set("ruta contenido conjunto categorias rol estado verificacion atributos auxiliares relaciones error salida".split()))
                # Todos los demás campos son enteros o identificadores hexadecimales.
                comprobar(re.fullmatch(rb'[a-zA-Z0-9{}_:,"\[\]\-]+',serializar(fila)))
                linea=serializar(fila)+b"\n"
                self.sum.update(linea)
                escribir(self.informe,linea)
        else:
            sincronizar(self.informe)
            os.lseek(self.informe,0,os.SEEK_SET)
            with os.fdopen(os.dup(self.informe),"rb") as f:
                comprobar(hashlib.file_digest(f,"sha256").digest()==self.sum.digest(),"INTEGRIDAD")
            comprobar_actual(self.d,self.itemp,self.informe)
            publicar(self.d,self.itemp,self.iname)
            comprobar_actual(self.d,self.iname,self.informe)
            os.close(self.informe)
            self.informe=None
            return {"manifiesto":self.iname}
        return {}

    def resolver(self,q):
        vigencia()
        op=q["op"]
        if op=="estado":
            return self.estado()
        if op=="iniciar":
            return self.iniciar(q)
        if op=="preparar":
            return self.preparar(q)
        if op=="verificar_salida":
            return self.verificar_salida(q)
        if op=="copiar":
            try:
                return self.copiar(q)
            finally:
                self.abandonar()
        if op in ("informe_inicio","informe_lote","informe_fin"):
            return self.manifiesto(q)
        if op=="fin":
            self.abandonar()
            return {}
        raise Fallo("SELECCION")

def servidor(sock,fd):
    if recinto.FLATPAK:
        recinto.datos(fd,recinto.COPIAS)
    else:
        encerrar(fd)
    proteger(lectura=False)
    comprobar(not B.crear_exclusivo())
    # From here on this process can also receive originals open for reading.
    rotulos,_=hijo(rotulador)
    comprobar(not B.sin_atributos())
    e=Exportador(sock,rotulos)
    enviar(sock,e.estado())
    atender(sock,e.resolver)
