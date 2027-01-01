"""Private, networkless VM test of production roles, with synthetic fixtures only.

This script is placed under a private /app override for one process only.
It must not be included in the exported application or platform.
"""
import os,re,sys,errno,socket
assert __debug__ and os.getuid()==1000 and os.geteuid()==1000 and os.getcwd()=="/app/bin"
# Exact guest kernel releases, including the isolated User-mode Linux lab.
assert os.uname().release in ("7.3.11-arch1-2","6.12.122+deb13-amd64","6.12.123-pfs-lab")
assert os.path.isfile("/app/.ensayo-privado-pf") and os.path.isfile("/.flatpak-info")
nucleo="/app/bin/nucleo"
sys.path[:]=[nucleo+"/app",nucleo+"/lib/python3.13",nucleo+"/lib/python3.13/lib-dynload"]
from base import B,Fallo,proteger,vigencia,DIR,NA,RUTA,cerrar
import recinto,rutas

def infranqueable(f,*a):
    try:
        f(*a)
    except OSError as e:
        assert e.errno in (errno.EROFS,errno.EACCES,errno.EPERM,errno.EAFNOSUPPORT),e.errno
        return
    raise AssertionError("Falta una barrera")

def ver(raiz):
    with cerrar(os.open(raiz,DIR|NA)) as fd:
        assert os.fstat(fd).st_ino

def negar(raiz):
    infranqueable(os.open,raiz,DIR|NA)

def rol(caso):
    origen,privado,copias=recinto.CARPETAS
    if caso==0:
        assert not B.sin_conexiones() and not B.solo_lectura()
        for ruta in (origen+"/a.jpeg","/sys/block/zram0/../uevent","/sys/block/zram3/backing_dev/otro"):
            try:
                recinto.selector({ruta})
            except Fallo as error:
                assert error.codigo=="PROTECCION"
            else:
                raise AssertionError("El selector aceptó un permiso de lectura no previsto")
        recinto.selector()
        # Kept open so that the rules outlive the kernel cache.
        assert len(recinto.SUJETOS)==2
        rutas.montajes()
        with open("/proc/swaps",encoding="ascii") as f:
            assert len(f.readlines())==1
        ver(origen)
        for p in (privado,copias,nucleo):
            negar(p)
        # A regular file under the chosen source remains unreadable to the
        # component that can enumerate directory names.
        infranqueable(os.open,origen+"/a.jpeg",os.O_RDONLY|NA)
    elif caso==1:
        assert not B.sin_conexiones() and not B.solo_lectura()
        tabla=rutas.montajes()
        ids=rutas.separar([origen,privado],[],tabla)
        fd=rutas.anclar(origen,tabla)
        rutas.comprobar_destino(origen,fd,ids,[])
        recinto.solo_origen()
        recinto.datos(fd,recinto.LECTURA)
        proteger()
        assert os.statvfs(".").f_flag & os.ST_RDONLY
        ver(".")
        ver(origen)
        with cerrar(os.open("a.jpeg",os.O_RDONLY|NA)) as f:
            assert os.fstat(f).st_size>0
        negar(privado)
        negar(copias)
        negar(nucleo)
    elif caso in (2,3):
        raiz=privado if caso==2 else copias
        fd=os.open(raiz,RUTA)
        assert not B.sin_conexiones()
        recinto.asignador()
        recinto.datos(fd,caso)
        proteger(lectura=False)
        if caso==3:
            assert not B.crear_exclusivo()
        ver(raiz)
        negar(copias if caso==2 else privado)
        negar(origen)
        negar(nucleo)
    elif caso==4:
        recinto.modelos(B.modelos_incluidos())
        proteger()
        ver(nucleo)
        negar(origen)
        negar(privado)
        negar(copias)
    elif caso==5:
        recinto.interfaz("",False)
        proteger()
        ver(nucleo)
        negar(origen)
        negar(privado)
        negar(copias)
        negar("/app/bin/modelos")
    elif caso==6:
        assert not B.sin_conexiones()
        recinto.asignador()
        recinto.limitar([])
        proteger()
        for p in (origen,privado,copias,nucleo):
            negar(p)
    elif caso==7:
        assert not B.sin_conexiones() and not B.solo_lectura()
        elegida=origen+"/Lote adicional"
        fd=os.open(elegida,RUTA)
        recinto.solo_origen()
        recinto.datos(fd,recinto.LECTURA)
        proteger()
        ver(elegida)
        with cerrar(os.open("ü 3",os.O_RDONLY|NA)) as f:
            assert os.fstat(f).st_size>0
        for p in (origen,privado,copias,nucleo):
            negar(p)
        infranqueable(os.open,origen+"/a.jpeg",os.O_RDONLY|NA)
        infranqueable(os.open,"../a.jpeg",os.O_RDONLY|NA)
    vigencia()
    # Nobody but the engine may open the graphics card, in any mode.
    for p in ("/dev/dri","/dev/dri/renderD128","/dev/dri/card0","/dev/kfd"):
        if os.path.lexists(p):
            infranqueable(os.open,p,os.O_RDONLY|NA)
    for familia in (socket.AF_INET,socket.AF_INET6,socket.AF_UNIX):
        infranqueable(socket.socket,familia,socket.SOCK_STREAM)

def perfiles_parciales(cantidad):
    """Check all three roles even when a role receives an empty ruleset."""
    origen,catalogo,_=recinto.CARPETAS
    for i in range(3):
        pid=os.fork()
        if pid:
            assert os.waitpid(pid,0)[1]==0,(cantidad,i)
            continue
        try:
            assert not B.sin_conexiones()
            if i==2:
                recinto.asignador()
                if cantidad>=2:
                    ver(catalogo)
                if cantidad:
                    negar(origen)
            else:
                assert not B.solo_lectura()
                if i==0:
                    recinto.selector()
                    rutas.montajes()
                else:
                    recinto.solo_origen()
                if cantidad:
                    ver(origen)
                    if i==0:
                        infranqueable(os.open,origen+"/a.jpeg",os.O_RDONLY|NA)
                    else:
                        with cerrar(os.open(origen+"/a.jpeg",os.O_RDONLY|NA)) as f:
                            assert os.fstat(f).st_size>0
                if cantidad>=2:
                    negar(catalogo)
            negar(nucleo)
            negar("/usr")
            os._exit(0)
        except BaseException as e:
            informe(e,i)
            os._exit(94)
    print("Flatpak. Accesos por función con",cantidad,"rutas · selector, lector y asignador verificados.")

def probar():
    assert not B.solo_ficheros_nss()
    if sys.argv[1:]==["negativo"]:
        try:
            recinto.preparacion()
        except Fallo as error:
            assert error.codigo=="PROTECCION" and not recinto.ACTIVAS
            print("Permiso adicional rechazado antes de autorizar ubicaciones.")
            return
        raise AssertionError("El recinto ha admitido permisos adicionales")
    recinto.preparacion()
    cantidad=3 if len(sys.argv)==1 else ("vacio","lectura","catalogo").index(sys.argv[1])
    raices=tuple("/datos/home/Muestra local/"+r for r in ("Álbum de ensayo","Catalogos","Copias"))
    propio=recinto.CARPETAS[1] if cantidad==1 else ""
    if propio:
        assert re.fullmatch(r"/var/data/Catalogos/[0-9a-f]{24}",propio) and not os.path.lexists(propio)
        assert recinto.CARPETAS==(raices[0],propio,"") and set(recinto.ACTIVAS)=={raices[0],propio}
    else:
        assert recinto.CARPETAS==tuple(p if i<cantidad else "" for i,p in enumerate(raices))
        assert set(recinto.ACTIVAS)==set(raices[:cantidad])
    # Existing unshared siblings are invisible even before per-role Landlock.
    assert not any(os.path.lexists(p) for p in (*raices[cantidad:],"/datos/home/Extra","/datos/home/.pf-local"))
    for i,p in enumerate(raices):
        if i<cantidad:
            recinto.comprobar_ruta(p,i)
        for otra in (p+"/sub",p+"/..",p+"2","/",raices[(i+1)%3],""):
            try:
                recinto.comprobar_ruta(otra,i)
            except Fallo as error:
                assert error.codigo=="PERMISO"
            else:
                raise AssertionError("El permiso debía limitarse a la ruta exacta")
    if cantidad<3:
        perfiles_parciales(cantidad)
        print("Flatpak. Rutas de trabajo visibles",cantidad,"· resto ausentes y cambios de ruta denegados.")
        return
    assert [bool(os.statvfs(p).f_flag&os.ST_RDONLY) for p in recinto.CARPETAS]==[True,False,False]
    print("Flatpak. NNP, seccomp, Landlock, tres montajes en el modo previsto, solo interfaz de bucle local.")
    for i in range(8):
        pid=os.fork()
        if not pid:
            try:
                rol(i)
                os._exit(0)
            except BaseException as e:
                informe(e,i)
                os._exit(94)
        assert os.waitpid(pid,0)[1]==0,i
    print("Ocho controles. 24 aperturas de sockets denegadas. Lecturas fuera del alcance rechazadas.")
    print("Selector sin lectura de fotos. Lector de una subcarpeta sin acceso al padre ni a sus archivos.")
    print("BARRERAS_FLATPAK_OK")

def informe(e,i):
    traza=[]
    t=e.__traceback__
    while t:
        traza.append(t.tb_lineno)
        t=t.tb_next
    print("Ensayo de permisos",i,type(e).__name__,getattr(e,"errno",0),traza,flush=True)

try:
    probar()
except BaseException as e:
    informe(e,-1)
    raise SystemExit(95) from None
