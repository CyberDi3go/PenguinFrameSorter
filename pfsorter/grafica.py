"""Uso opcional de la tarjeta gráfica. Nada de este archivo puede abrirla.

ES · El motor es otro programa, creado por el arranque y encerrado aparte. Aquí
solo se le envían cuadrados de píxeles ya reducidos y se comprueban sus
respuestas con el procesador. Ante cualquier fallo sigue el procesador.
EN · The engine is a separate confined program. This side sends it reduced
squares of pixels and checks its answers against the processor. Any failure
falls back to the processor, for that image and for the rest of the session.
"""
import select
import socket
import struct
import time
from PIL import Image
from base import *
from base import _exacto
from clasificador import dibujo_prueba
from vision import np,norma

CABECERA=struct.Struct("<4I")
SALUDO=struct.Struct("<64sQdQ")
CLAVE=0x50464732
MODELOS=("preciso",)
LOTE=8
# Coseno mínimo entre los dos motores. Por debajo no cambia un solo tema en la prueba.
IGUAL=.9995
# Todas las primeras imágenes se calculan dos veces. Después, una de cada tantas.
PRIMERAS,CADA=20,50
# Segundos que se esperan al preparar, a un lote y a una imagen con cola.
PLAZOS=[300,45,90]
IMAGEN,CONFORME,DISTINTO=1,2,3
# La integrada va bien, pero en este equipo el procesador acaba antes.
LENTA=27


class Motor:
    """Un motor en espera. Un solo cliente, un mensaje y una respuesta cada vez."""
    def __init__(self,sock,red):
        self.sock,self.red,self.serie=sock,red,0
        self.pix=red.red["lado"]**2*3

    def leer(self,n):
        return bytes(_exacto(self.sock,n))

    def iniciar(self,modelo,rapida):
        self.sock.settimeout(PLAZOS[0])
        try:
            self.sock.sendall(CABECERA.pack(CLAVE,0,MODELOS.index(modelo),int(rapida)))
        except ConnectionError:
            pass  # Ya terminó. Queda por leer el motivo.
        clave,serie,a,dim=CABECERA.unpack(self.leer(16))
        comprobar(clave==CLAVE)
        if serie==0xffffffff:
            return {"codigo":a}
        nombre,_,self.segundos,self.dedicada=SALUDO.unpack(self.leer(SALUDO.size))
        comprobar(serie==0 and 1<=a<=LOTE and dim==self.red.dim)
        self.lote=a
        nombre=nombre.split(b"\0")[0].decode("ascii","replace")
        return {"tarjeta":"".join(c for c in nombre if c.isalnum() or c in " ()-.,/_")[:60].strip() or "Vulkan"}

    def calcular(self,cuadrados):
        """Lista de cuadrados RGB a vectores de longitud uno."""
        n=len(cuadrados)
        comprobar(1<=n<=self.lote and all(len(c)==self.pix for c in cuadrados))
        self.serie+=1
        self.sock.settimeout(PLAZOS[1])
        self.sock.sendall(CABECERA.pack(CLAVE,self.serie,n,0)+b"".join(cuadrados))
        comprobar(CABECERA.unpack(self.leer(16))==(CLAVE,self.serie,n,0))
        y=np.frombuffer(self.leer(4*n*self.red.dim),dtype="<f4").reshape(n,-1)
        largo=np.linalg.norm(y,axis=1)
        comprobar(np.all(np.isfinite(y)) and np.all(largo>1e-3))
        return norma(y)


def muestras(lado):
    """Dibujos fijos para comparar los dos motores. Ninguna foto."""
    y,x=np.mgrid[0:lado,0:lado].astype("f")/lado
    azar=np.random.default_rng(20)
    yield np.stack([x,y,1-x],2)*255
    yield azar.integers(0,256,(lado,lado,3))
    yield np.stack([((x*9).astype(int)+(y*9).astype(int))%2]*3,2)*255
    yield np.stack([np.hypot(x-.5,y-.4)<.3,np.abs(x-y)<.1,y>.7],2)*200+30
    yield np.full((lado,lado,3),(12,40,160))
    yield np.asarray(Image.fromarray(azar.integers(0,256,(7,7,3),dtype="u1")).resize((lado,lado),Image.Resampling.BICUBIC))


def validar(motor,red,temas):
    """Mismos resultados que el procesador, de uno en uno y en lote."""
    dibujo=red.reducir(Image.fromarray(dibujo_prueba()))
    comprobar(float(motor.calcular([dibujo.tobytes()])[0]@temas.patron)>=.999,"MODELO")
    ims=[np.asarray(m).astype("u1") for m in muestras(red.red["lado"])]
    propios,tiempos=[],[]
    for m in ims:
        ini=time.perf_counter()
        propios.append(red.cuadrado(m))
        tiempos.append(time.perf_counter()-ini)
    propios=np.stack(propios)
    datos=[m.tobytes() for m in ims]
    solos=np.concatenate([motor.calcular([d]) for d in datos[:2]])
    lotes=np.concatenate([motor.calcular(datos[i:i+motor.lote]) for i in range(0,len(datos),motor.lote)])
    comprobar(((solos*propios[:2]).sum(1)>=IGUAL).all() and ((lotes*propios).sum(1)>=IGUAL).all(),"MODELO")
    # Una tarjeta con memoria propia siempre compensa. Una integrada comparte la
    # del procesador y solo se usa si no es más lenta que sus núcleos juntos.
    hilos=len(os.sched_getaffinity(0))
    return bool(motor.dedicada) or motor.segundos*(hilos//2 if hilos>4 else hilos)<=min(tiempos)


def repartir(sock,motores,red,modelo,temas):
    """Proceso propio. Junta las imágenes que esperan y comprueba una muestra.

    Solo conoce píxeles reducidos. No recibe rutas, nombres ni archivos.
    """
    limitar_mb(2048+red.red["mb"]*3)
    motor,estado=None,{"codigo":0}
    while motor is None and motores:
        m=Motor(motores.pop(0),red)
        try:
            # El primer intento usa las matrices de la tarjeta. El segundo no.
            estado=m.iniciar(modelo,bool(motores))
            if "tarjeta" in estado:
                if validar(m,red,temas):
                    motor=m
                else:
                    estado={"codigo":LENTA}
                    for s in motores:
                        s.close()
                    motores=[]
        except (OSError,Fallo) as e:
            detalle_prueba(e)
            estado={"codigo":1 if isinstance(e,Fallo) and e.codigo=="MODELO" else 0}
        if motor is None:
            m.sock.close()
    if motor is None:
        enviar(sock,estado)
        return
    enviar(sock,estado,motores[0].fileno() if motores else None)
    for m in motores:
        m.close()
    clientes={}
    espera=[]
    hechas=0
    def soltar(s):
        clientes.pop(s,None)
        s.close()
    while True:
        # Con algo en cola solo se mira si hay más. Así se llenan los lotes.
        listos=select.select([sock,*clientes],[],[],0 if espera else None)[0]
        if sock in listos:
            try:
                q=recibir(sock)
            except (OSError,Fallo):
                return
            comprobar(set(q)=={"_fd"})
            s=ipc(q)
            s.setblocking(False)
            clientes[s]=bytearray()
        for s in listos:
            if s not in clientes:
                continue
            buf=clientes[s]
            try:
                d=s.recv(1+motor.pix-len(buf))
            except BlockingIOError:
                continue
            except OSError:
                d=b""
            if not d:
                soltar(s)
                continue
            buf+=d
            if buf[0]==DISTINTO:
                return
            if buf[0]==CONFORME:
                del buf[0]
            if buf and buf[0]!=IMAGEN:
                soltar(s)
            elif len(buf)==1+motor.pix:
                espera.append((s,bytes(buf[1:])))
                buf.clear()
        espera=[(s,d) for s,d in espera if s in clientes]
        if not espera or len(espera)<motor.lote and listos:
            continue
        tanda,espera=espera[:motor.lote],espera[motor.lote:]
        for (s,_),v in zip(tanda,motor.calcular([d for _,d in tanda])):
            hechas+=1
            revisar=hechas<=PRIMERAS or hechas%CADA==0
            try:
                comprobar(s.send(bytes([revisar])+v.astype("<f4").tobytes())==1+4*red.dim)
            except (OSError,Fallo):
                soltar(s)


class Ayuda:
    """La red de un medio. Pregunta a la tarjeta y, si no responde bien, calcula aquí."""
    def __init__(self,red,sock):
        self.red,self.sock=red,sock
        sock.settimeout(PLAZOS[2])

    def imagen(self,img):
        pixeles=self.red.reducir(img)
        if self.sock is not None:
            try:
                self.sock.sendall(bytes([IMAGEN])+pixeles.tobytes())
                r=_exacto(self.sock,1+4*self.red.dim)
                v=np.frombuffer(r,dtype="<f4",offset=1).astype("f")
                comprobar(r[0]<2 and np.all(np.isfinite(v)) and abs(float(v@v)-1)<1.e-2)
                if not r[0]:
                    return v
                propio=self.red.cuadrado(pixeles)
                igual=float(v@propio)>=IGUAL
                self.sock.sendall(bytes([CONFORME if igual else DISTINTO]))
                if not igual:
                    self.soltar()
                return propio
            except (OSError,Fallo) as e:
                detalle_prueba(e)
                self.soltar()
        return self.red.cuadrado(pixeles)

    def soltar(self):
        self.sock.close()
        self.sock=None


class Reparto:
    """Lado del analista. Guarda los motores sin usar y el estado que se enseña."""
    def __init__(self,motores):
        self.motores=list(motores)
        self.canal=None
        self.pid=0
        self.listo=False
        self.estado={"grafica":""}
        self.motivo=0

    def empezar(self,red,temas):
        if not self.motores:
            self.estado={"grafica":"procesador","codigo":self.motivo}
            return
        usados,self.motores=self.motores[:2],self.motores[2:]
        try:
            self.canal,self.pid=hijo(repartir,usados,red,MODELOS[0],temas,conservar=usados)
            self.estado={"grafica":"preparando"}
        except Exception as e:
            # Nada de la tarjeta puede parar el análisis. Sigue el procesador.
            detalle_prueba(e)
            self.estado={"grafica":"procesador","codigo":0}
        for s in usados:
            s.close()

    def conectar(self):
        """Un canal nuevo para un medio, o nada si trabaja el procesador."""
        if self.canal is None:
            return None
        try:
            while select.select([self.canal],[],[],0)[0]:
                q=recibir(self.canal)
                if "_fd" in q:
                    self.motores.append(ipc(q))
                if self.listo or "tarjeta" not in q:
                    self.cerrar()
                    self.motivo=q.get("codigo",0)
                    self.estado={"grafica":"procesador","codigo":self.motivo}
                    return None
                self.estado={"grafica":q["tarjeta"]}
                self.listo=True
            if not self.listo:
                return None
            a,b=canal()
            try:
                enviar(self.canal,{},b.fileno())
            except BaseException:
                a.close()
                raise
            finally:
                b.close()
            return a
        except (OSError,Fallo) as e:
            detalle_prueba(e)
            self.cerrar()
            self.estado={"grafica":"procesador","codigo":0}

    def cerrar(self):
        if self.canal is not None:
            self.canal.close()
        self.canal=None
        self.listo=False
        self.estado={"grafica":""}
