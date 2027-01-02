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
import asistente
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
# No hay memoria libre en la tarjeta para ese modelo.
SIN_SITIO=28
# Los primeros motores que crea el arranque clasifican. Los demás son de la segunda IA.
CLASIFICAN=4
# La segunda IA se compara con el procesador en las primeras fotos y luego en una de cada tantas.
COMPARA,REPITE=12,100


def limpio(nombre):
    """El nombre de la tarjeta viene del controlador. Solo letras, cifras y pocos signos."""
    nombre=nombre.split(b"\0")[0].decode("ascii","replace")
    return "".join(c for c in nombre if c.isalnum() or c in " ()-.,/_")[:60].strip() or "Vulkan"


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
        return {"tarjeta":limpio(nombre)}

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


def _trozos(lista):
    """Textos con su longitud delante, como los lee el motor."""
    return b"".join(struct.pack("<2I",len(b),int(c))+b for b,c in ((t.encode("utf-8"),c) for t,c in lista))


def repartida(texto,forma):
    """La descripción, si la hay, y lo que le toca a cada nombre. Debajo van su número y sus millonésimas."""
    dice,_,cuenta=texto.strip().rpartition("\n")
    nombres=forma.strip("\n").split("\n")
    n=[int(x) for x in cuenta.split() if x.isascii() and x.isdigit() and len(x)<8]
    comprobar(n and len(n)==len(cuenta.split()) and not len(n)%2 and max(n[::2])<len(nombres) and sum(n[1::2])<=1000100)
    return dice,{nombres[i]:x/1e6 for i,x in zip(n[::2],n[1::2])}

def elegida(dice,parte):
    """El nombre con más parte, debajo de la descripción, y su parte."""
    r=max(parte,key=parte.get)
    return (dice+"\n"+r if dice else r),min(1.,parte[r])


# Dibujos con una pregunta evidente, para comprobar el modelo grande en cada tarjeta.
DIBUJO=256
def _referencias():
    y,x=np.mgrid[:DIBUJO,:DIBUJO]-DIBUJO//2
    def pintar(zona,color,fondo=(245,245,245)):
        a=np.empty((DIBUJO,DIBUJO,3),dtype=np.uint8)
        a[:]=fondo
        a[zona]=color
        return a.tobytes()
    circulo=pintar(x*x+y*y<80*80,(210,30,30))
    cuadrado=pintar((abs(x)<70)&(abs(y)<70),(30,60,210))
    rayas=pintar((y+DIBUJO//2)//32%2==0,(0,0,0),(255,255,255))
    triangulo=pintar((y>-78)&(y<72)&(abs(x)<(y+78)//2),(20,150,60))
    return [(circulo,"un círculo rojo","Sí"),(circulo,"un cuadrado azul","No"),(cuadrado,"un cuadrado azul","Sí"),
            (cuadrado,"un triángulo verde","No"),(rayas,"rayas blancas y negras","Sí"),(rayas,"un círculo rojo","No"),
            (triangulo,"un triángulo verde","Sí"),(triangulo,"rayas blancas y negras","No")]
REFERENCIAS=_referencias()

def mitad(rgb,w,h):
    """La ligera mira a la mitad de puntos. Con todos tarda mucho y no acierta más."""
    if max(w,h)<=512 or min(w,h)<2:
        return rgb,w,h
    a=np.frombuffer(rgb,dtype=np.uint8).reshape(h,w,3)[:h//2*2,:w//2*2].astype(np.uint16)
    a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2]+2)//4
    return a.astype(np.uint8).tobytes(),w//2,h//2

class Segunda:
    """La segunda IA en la tarjeta, vista desde el proceso que pregunta por las fotos.

    Cada pregunta lleva unas instrucciones fijas, un texto corto y las respuestas
    que valen. Con el modelo ligero, mientras el motor se prepara sigue el procesador,
    y esas mismas fotos sirven para comparar los dos. El grande no cabe en todos los
    equipos, así que se comprueba con dibujos de respuesta conocida. Con demasiadas
    diferencias, o si el motor falla, se prueba el siguiente y al final lo hace todo
    el procesador. Solo salen píxeles ya reducidos."""
    def __init__(self,motores,modelos,empieza="entre"):
        self.motores=list(motores)
        # Cada modelo se intenta con las matrices de la tarjeta y, si falla, sin ellas.
        self.pasos=[(m,rapida) for m in modelos for rapida in (1,0)]
        self.fijos={m:asistente.miradas(m) for m in modelos}
        self.empieza=empieza
        self.modelo=modelos[-1]
        self.casos=[]
        self.sock=None
        self.codigo=0
        self.empezar()

    def empezar(self):
        self.soltar()
        self.lista=self.buena=False
        self.base=self.empieza
        self.hechas=self.iguales=self.distintas=self.serie=self.examinada=0
        if self.motores and self.pasos:
            self.modelo,rapida=self.pasos.pop(0)
            if self.modelo=="fuerte":
                self.base="elegir"
            lista,forma=self.fijos[self.modelo][self.base]
            turno=asistente.PLANTILLAS[self.modelo][2:]
            self.sock=self.motores.pop(0)
            self.sock.settimeout(PLAZOS[0])
            self.fin=time.monotonic()+PLAZOS[0]
            try:
                self.sock.sendall(CABECERA.pack(CLAVE,0,len(lista),rapida|2*(self.modelo=="fuerte"))
                                  +_trozos([*lista,*((t,True) for t in turno),(forma,False)]))
            except OSError:
                pass  # Ya terminó. Queda por leer el motivo.

    def soltar(self):
        if self.sock is not None:
            self.sock.close()
        self.sock=None

    def estado(self):
        if self.buena:
            return {"grafica":self.tarjeta,"ia":self.modelo}
        return {"grafica":"preparando"} if self.sock is not None else {"grafica":"procesador","codigo":self.codigo}

    def leer_saludo(self):
        clave,serie,a,b=CABECERA.unpack(bytes(_exacto(self.sock,16)))
        comprobar(clave==CLAVE)
        if serie==0xffffffff:
            self.codigo=a
            if a==SIN_SITIO:
                self.pasos=[p for p in self.pasos if p[0]!=self.modelo]
            raise Fallo("MODELO")
        nombre,_,_=struct.unpack("<64sQd",bytes(_exacto(self.sock,80)))
        comprobar(serie==0 and 512<=a<=4096 and 16<=b<=4096)
        self.lado,self.cabe=a,b
        self.tarjeta=limpio(nombre)
        self.lista=True

    def turno(self,w,h,cuerpo):
        self.serie+=1
        self.sock.settimeout(PLAZOS[2])
        self.sock.sendall(CABECERA.pack(CLAVE,self.serie,w,h)+cuerpo)
        clave,serie,n,seguro=CABECERA.unpack(bytes(_exacto(self.sock,16)))
        comprobar(clave==CLAVE and serie==self.serie and 0<n<=self.cabe and seguro<=1000000)
        return bytes(_exacto(self.sock,n)).decode("utf-8","replace").strip(),seguro/1e6

    def preguntar(self,base,texto,forma,rgb,w,h,cree=0,varios=False,segura=False):
        comprobar(0<w<=self.lado and 0<h<=self.lado and len(rgb)==w*h*3)
        if self.modelo!="fuerte":
            rgb,w,h=mitad(rgb,w,h)
        self.leida=False
        return asistente.mirar(self.modelo,base,texto,forma,cree,varios,segura,lambda *q:self.una(*q,rgb,w,h))

    def una(self,base,texto,forma,rgb,w,h):
        if base!=self.base:
            lista=self.fijos[self.modelo][base][0]
            self.turno(0,len(lista),_trozos(lista))
            self.base,self.leida=base,False
        # La foto va una vez. Si hay otra pregunta sobre ella, el motor ya la tiene leída.
        w,h,rgb=(0,0,b"") if self.leida else (w,h,rgb)
        r=self.turno(w,h,_trozos([(texto,False),(forma,False)])+rgb)
        self.leida=True
        return r if forma.startswith("root ::=") else elegida(*repartida(r[0],forma))

    def comparar(self,suya,propia):
        """Las dudosas son difíciles y alguna puede salir distinta. Más de una de cada cuatro, no."""
        self.iguales+=suya[0]==propia[0]
        self.distintas+=suya[0]!=propia[0]
        comprobar(self.distintas*4<=max(COMPARA,self.iguales+self.distintas),"MODELO")

    def examinar(self,i):
        """Un dibujo con una pregunta de respuesta evidente, en vez de repetir el cálculo."""
        rgb,frase,debe=REFERENCIAS[i%len(REFERENCIAS)]
        r,seguro=self.preguntar("cotejar",*asistente.busca(frase),rgb,DIBUJO,DIBUJO)
        comprobar(r==debe and seguro>=.9,"MODELO")

    def responder(self,base,texto,forma,rgb,w,h,propio,cree=0,varios=False,segura=False):
        """La respuesta elegida y su seguridad. Propio la calcula el procesador cuando hace falta."""
        caso=(base,texto,forma,rgb,w,h,cree,varios,segura)
        while self.sock is not None:
            try:
                if not self.lista:
                    # Con el grande compensa esperar. El del procesador es otro y acierta menos.
                    espera=max(0,self.fin-time.monotonic()) if self.modelo=="fuerte" else 0
                    if not select.select([self.sock],[],[],espera)[0]:
                        comprobar(time.monotonic()<self.fin)
                        break
                    self.leer_saludo()
                if not self.buena:
                    if self.modelo=="fuerte":
                        for i in range(len(REFERENCIAS)):
                            self.examinar(i)
                        self.examinada=self.serie
                    elif len(self.casos)<COMPARA:
                        break
                    else:
                        for otro,suyo in self.casos:
                            self.comparar(self.preguntar(*otro),suyo)
                    self.buena=True
                suya=self.preguntar(*caso)
                self.hechas+=1
                if self.modelo=="fuerte":
                    # Hace más de una pregunta en algunas fotos, así que se cuentan las preguntas.
                    if self.serie-self.examinada>=REPITE:
                        self.examinar(self.hechas)
                        self.examinada=self.serie
                    return suya
                if self.hechas%REPITE:
                    return suya
                mio=propio(*caso)
                self.comparar(suya,mio)
                return mio
            except (OSError,Fallo) as e:
                detalle_prueba(e)
                self.empezar()
        mio=propio(*caso)
        if self.sock is not None and len(self.casos)<COMPARA:
            self.casos.append((caso,mio))
        return mio
