"""Cómputo Vulkan aislado. Solo acepta fotogramas RGB de 224 × 224 preparados en memoria."""
import re
import select
from PIL import Image,ImageOps
from base import *
from conceptos import MAX_PROCESOS
from vision import Clip,np,nativa

def valor(p,n=200):
    with open(p,"rb",buffering=0) as f:
        return f.read(n)

def detectar():
    """Solo sysfs del núcleo. No abre nodos de dispositivos para el inventario inicial."""
    dispositivos=[]
    try:
        for nombre in sorted(os.listdir("/sys/class/drm")):
            if not re.fullmatch(r"renderD[0-9]{3}",nombre):
                continue
            menor=int(nombre[7:])
            if not 128<=menor<192:
                continue
            ruta="/sys/class/drm/"+nombre
            try:
                if valor(ruta+"/dev").strip()!=f"226:{menor}".encode("ascii"):
                    continue
                pci=ruta+"/device"
                if valor(pci+"/vendor").strip()!=b"0x1002" or os.path.basename(os.readlink(pci+"/driver"))!="amdgpu":
                    continue
                vram=int(valor(pci+"/mem_info_vram_total"))
                ident=int(valor(pci+"/device"),16)
                if vram>0 and 0<ident<=65535:
                    dispositivos.append([f"AMD 0x{ident:04x}",vram,menor,ident])
            except (OSError,ValueError):
                continue
    except OSError:
        pass
    return sorted(dispositivos,key=lambda d:-d[1])

def dispositivo(tarjeta):
    """Expone a Mesa únicamente el render node seleccionado y sus datos PCI públicos."""
    _,_,menor,pci=tarjeta
    comprobar(tarjeta in detectar() and 128<=menor<192)
    nombre="renderD"+str(menor)
    iddev="226:"+str(menor)
    raiz=CORE+"/sys"
    dev=CORE+"/dev/dri"
    with cerrar(os.open("/dev/dri/"+nombre,RUTA)) as fd:
        t=os.fstat(fd)
        comprobar(stat.S_ISCHR(t.st_mode) and t.st_rdev==os.makedev(226,menor))
        base="/sys/class/drm/"+nombre+"/device"
        ub=os.path.basename(os.path.realpath(base))
        comprobar(re.fullmatch(r"[a-f0-9]{4}:[a-f0-9]{2}:[a-f0-9]{2}\.[0-7]",ub))
        carpeta=raiz+"/devices/"+ub
        nodo=carpeta+"/drm/"+nombre
        for d in (dev,nodo,raiz+"/dev/char",raiz+"/class/drm",raiz+"/bus/pci/drivers/amdgpu",raiz+"/bus/pci/devices"):
            os.makedirs(d,mode=0o700,exist_ok=True)
        for k in ("vendor","device","subsystem_device","subsystem_vendor","revision","class"):
            v=valor(base+"/"+k,20)
            comprobar(re.fullmatch(b"0x[0-9a-fA-F]{2,8}\n?",v))
            if k=="device":
                comprobar(int(v,16)==pci)
            with open(carpeta+"/"+k,"xb") as f:
                f.write(v)
        with open(carpeta+"/uevent","xb") as f:
            f.write(f"DRIVER=amdgpu\nPCI_SLOT_NAME={ub}\nPCI_ID=1002:{pci:04X}\n".encode("ascii"))
        with open(nodo+"/dev","xb") as f:
            f.write((iddev+"\n").encode())
        with open(nodo+"/uevent","xb") as f:
            f.write(f"MAJOR=226\nMINOR={menor}\nDEVNAME=dri/{nombre}\n".encode())
        os.symlink("/sys/bus/pci",carpeta+"/subsystem")
        os.symlink("/sys/bus/pci/drivers/amdgpu",carpeta+"/driver")
        os.symlink("/sys/devices/"+ub,raiz+"/bus/pci/devices/"+ub)
        os.symlink("/sys/devices/"+ub,nodo+"/device")
        os.symlink("/sys/devices/"+ub+"/drm/"+nombre,raiz+"/dev/char/"+iddev)
        os.symlink("/sys/devices/"+ub+"/drm/"+nombre,raiz+"/class/drm/"+nombre)
        ruta=dev+"/"+nombre
        with open(ruta,"xb"):
            pass
        comprobar(not B.enlazar_ro(fd,os.fsencode(ruta),1))
        comprobar(os.stat(ruta).st_rdev==t.st_rdev)

def aislar(tarjeta,modelos):
    if modelos is not None:
        os.fchdir(modelos)
    os.unshare(os.CLONE_NEWNS)
    with cerrar(os.open(CORE,RUTA|os.O_DIRECTORY)) as fd:
        comprobar(not B.enlazar_ro(fd,os.fsencode(CORE),2))
    if modelos is not None:
        with cerrar(os.open(".",RUTA|os.O_DIRECTORY)) as fd:
            comprobar(identidad(os.fstat(fd))==identidad(os.fstat(modelos)),"CAMBIO")
            comprobar(not B.enlazar_ro(fd,os.fsencode(CORE+"/modelos"),0))
        os.close(modelos)
    for k in ("/dev","/sys"):
        comprobar(not B.temporal_gpu(os.fsencode(CORE+k),0))
    if tarjeta[3]:
        dispositivo(tarjeta)
    for k in ("/dev","/sys"):
        comprobar(not B.temporal_gpu(os.fsencode(CORE+k),1))
    encerrar(CORE)
    from medios import biblioteca
    biblioteca()
    for k in ("/","/sys","/dev","/modelos"):
        comprobar(os.statvfs(k).f_flag & os.ST_RDONLY)
    # Antes de cargar ningún código del controlador, la raíz y todos sus
    # submontajes son RO. El inicio de Vulkan ha de poder abrir el nodo DRM.
    proteger(lectura=False)
    for k in ("DISPLAY","XAUTHORITY","PFSORTER_USUARIO","PFSORTER_BASE","XDG_RUNTIME_DIR"):
        os.environ.pop(k,None)
    driver="/app/"+("radeon" if tarjeta[3] else "lvp")+"_icd.json"
    os.environ.update(VK_DRIVER_FILES=driver,VK_ICD_FILENAMES=driver,VK_LOADER_LAYERS_DISABLE="~all~",
                      MESA_SHADER_CACHE_DISABLE="true",MESA_DISK_CACHE_SINGLE_FILE="false",
                      LP_NUM_THREADS="2",XDG_CACHE_HOME="/inexistente")

class Vulkan:
    def __init__(self,tarjeta):
        self.lib=nativa("vulkan")
        p=C.c_void_p
        i=C.c_uint32
        self.lib.iniciar.argtypes=[p,C.c_size_t,i,i]
        self.lib.pf_multiplicar_v2.argtypes=[p,C.c_size_t,p,C.c_size_t,p,C.c_size_t,i,i,i]
        self.lib.ocupado.restype=C.c_uint64
        self.lib.liberar.restype=None
        with open("/app/matriz.spv","rb") as f:
            programa=f.read(65536)
        comprobar(not self.lib.iniciar(programa,len(programa),tarjeta[3],tarjeta[2]),"MODELO")
        vigencia()
        self.clip=Clip(multiplicar=self.producto)

    def producto(self,x,w):
        comprobar(w.dtype==np.float32 and w.flags.c_contiguous and w.flags.aligned and
                  x.ndim==2 and w.ndim==2 and 1<=x.shape[0]<=50 and
                  1<=x.shape[1]==w.shape[0]<=3072 and 1<=w.shape[1]<=3072,"MODELO")
        x=np.require(x,dtype="f",requirements=("C","A"))
        y=np.empty((x.shape[0],w.shape[1]),dtype="f")
        estado=self.lib.pf_multiplicar_v2(x.ctypes.data,x.nbytes,w.ctypes.data,w.nbytes,
                                          y.ctypes.data,y.nbytes,*x.shape,w.shape[1])
        comprobar(estado==0,"MODELO")
        return y

    def inferir(self,img):
        v=self.clip.imagen(img)
        comprobar(v.shape==(512,) and np.all(np.isfinite(v)) and abs(float(v@v)-1)<1.e-3,"MODELO")
        return v.astype("<f4").tobytes()

def patron():
    # Patrón fijo sin contenido del usuario. Atraviesa los doce bloques de CLIP.
    return Image.frombytes("RGB",(224,224),bytes((i*37+i//679)%256 for i in range(224*224*3)))

def servidor(s,tarjeta,modelos):
    signal.alarm(20)
    aislar(tarjeta,modelos)
    signal.alarm(0)
    enviar(s,{"recinto":True})
    orden=recibir(s)
    if orden.get("op")!="activar":
        return
    signal.alarm(90)
    v=Vulkan(tarjeta)
    # La reserva de todos los bloques de pesos sucede con un patrón sintético.
    # El controlador puede dimensionar memoria anónima durante esta fase.
    v.inferir(patron())
    comprobar(not B.solo_lectura())
    vigencia()
    control=v.inferir(patron())
    signal.alarm(0)
    enviar(s,{"memoria":v.lib.ocupado()},bloque=control)
    canales={s}
    try:
        while True:
            for c in select.select(list(canales),[],[])[0]:
                vigencia()
                if c==s:
                    q=recibir(c)
                    if q["op"]=="fin":
                        return
                    comprobar(q["op"]=="registrar" and len(canales)<=2*MAX_PROCESOS+1)
                    a=ipc(q)
                    a.settimeout(4)
                    canales.add(a)
                    enviar(c,{"registrado":True})
                    continue
                try:
                    q=recibir(c)
                    comprobar(q.get("op")=="imagen" and len(q["_bin"])==224*224*3 and "_fd" not in q)
                except (Fallo,OSError):
                    canales.remove(c)
                    c.close()
                    continue
                signal.alarm(25)
                vector=v.inferir(Image.frombytes("RGB",(224,224),bytes(q["_bin"])))
                del q
                try:
                    enviar(c,{},bloque=vector)
                except OSError:
                    canales.remove(c)
                    c.close()
                signal.alarm(0)
    finally:
        signal.alarm(5)
        v.lib.liberar()


class Gestor:
    def __init__(self,tarjetas,modelos):
        self.socket=None
        self.memoria=0
        self.estado="NO_DISPONIBLE"
        if not tarjetas or modelos is None:
            return
        try:
            self.socket,self.pid=hijo(servidor,tarjetas[0],modelos,conservar=(modelos,))
            self.socket.settimeout(24)
            comprobar(recibir(self.socket).get("recinto"))
            self.estado="PENDIENTE"
        except Exception as e:
            self.desactivar(e)

    def desactivar(self,e):
        detalle_prueba(e)
        if self.socket:
            self.socket.close()
        self.socket=None
        self.estado="CPU_RESPALDO"
        self.memoria=0

    def cerrar(self):
        if not self.socket:
            return
        with self.socket:
            try:
                self.socket.settimeout(8)
                enviar(self.socket,{"op":"fin"})
                self.socket.shutdown(socket.SHUT_WR)
                self.socket.recv(1)
            except OSError:
                pass
        self.socket=None

    def activar(self,modelo):
        if self.estado!="PENDIENTE" or not modelo:
            return
        try:
            self.socket.settimeout(92)
            d=pedir(self.socket,"activar")
            u=modelo.imagen(patron())
            v=np.frombuffer(d["_bin"],dtype="<f4")
            comprobar(v.shape==u.shape and np.isfinite(v).all() and
                       float(u@v)>.999 and float(np.max(np.abs(v-u)))<.003,"MODELO")
            self.memoria=d["memoria"]
            self.estado="VULKAN"
            self.socket.settimeout(35)
        except Exception as e:
            self.desactivar(e)

    def canal(self):
        if self.estado!="VULKAN":
            return None
        a,b=canal()
        try:
            with b:
                comprobar(pedir(self.socket,"registrar",fd=b.fileno()).get("registrado"))
            a.settimeout(45)
            return a
        except Exception as e:
            a.close()
            self.desactivar(e)
            return None

class Inferencia:
    def __init__(self,cpu,s):
        self.cpu=cpu
        self.s=s
        self.error=False

    def imagen(self,img):
        if self.s and not self.error:
            try:
                pix=ImageOps.fit(img,(224,224),Image.Resampling.BICUBIC)
                d=pedir(self.s,"imagen",bloque=pix.tobytes())
                v=np.frombuffer(d["_bin"],dtype="<f4")
                comprobar(v.shape==(512,) and np.all(np.isfinite(v)) and abs(float(v@v)-1)<1.e-3,"MODELO")
                return v
            except Exception as e:
                detalle_prueba(e)
                self.error=True
                self.s.close()
        return self.cpu.imagen(img)
