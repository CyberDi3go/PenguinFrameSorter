"""Ventana de carpetas del escritorio. Un proceso propio, sin acceso a archivos.

ES · Solo existe en Flatpak. Habla con el portal local de selección por el bus
filtrado que ya recibe el paquete. No añade permisos. La persona elige en la
ventana del escritorio y este proceso devuelve una ruta que valida el supervisor.
EN · Flatpak only. A closed set of message types and one fixed method call. It
holds no folder, media, catalog or model access and cannot open connections
after its single local bus connection has been established.
"""
import array
import contextlib
import os
import re
import socket
import struct
from base import B,atender,comprobar,enviar,proteger,recinto

BUS="/run/flatpak/bus"
SERVICIO="org.freedesktop.portal.Desktop"
OBJETO="/org/freedesktop/portal/desktop"
DBUS="org.freedesktop.DBus"
TITULOS=((("Elige la carpeta con tus fotos y vídeos","Choose the folder with your photos and videos"),
          ("Elegir esta carpeta","Choose this folder")),
         (("Elige una foto para buscar otras como ella","Choose a photo to find others like it"),
          ("Usar en solo lectura","Use as read-only")),
         (("Elige una carpeta vacía para las copias","Choose an empty folder for the copies"),
          ("Guardar copias aquí","Save copies here")))
FIJOS={"y":("B",1),"b":("I",4),"n":("h",2),"q":("H",2),"i":("i",4),"u":("I",4),
       "x":("q",8),"t":("Q",8),"d":("d",8),"h":("I",4)}

class Variante:
    def __init__(self,firma,valor):
        self.firma=firma
        self.valor=valor

def descifrar(s):
    """Undo the percent encoding of a local file location."""
    return re.sub(rb"%([0-9A-Fa-f]{2})",lambda m:bytes([int(m[1],16)]),s.encode("utf-8"))

def siguiente(f,i=0):
    """End of one complete type. Signatures are at most 255 bytes long."""
    comprobar(i<len(f),"VENTANA")
    if f[i]=="a":
        return siguiente(f,i+1)
    if f[i] in "({":
        n=0
        while i<len(f):
            n+=(f[i] in "({")-(f[i] in ")}")
            i+=1
            if not n:
                return i
        comprobar(False,"VENTANA")
    return i+1

def tipos(f):
    r=[]
    i=0
    while i<len(f):
        j=siguiente(f,i)
        r.append(f[i:j])
        i=j
    return r

def paso(f):
    c=f[0]
    return 8 if c in "({" else 4 if c in "aso" else 1 if c in "gv" else FIJOS[c][1]

def rellenar(b,n):
    b.extend(bytes(-len(b)%n))

def poner(b,f,v):
    c=f[0]
    rellenar(b,paso(f))
    if c in FIJOS:
        b+=struct.pack("<"+FIJOS[c][0],v)
    elif c in "so":
        s=v.encode("utf-8")
        b+=struct.pack("<I",len(s))+s+b"\0"
    elif c=="g":
        s=v.encode("ascii")
        b+=bytes([len(s)])+s+b"\0"
    elif c=="v":
        poner(b,"g",v.firma)
        poner(b,v.firma,v.valor)
    elif c=="a":
        k=len(b)
        b+=bytes(4)
        rellenar(b,paso(f[1:]))
        i=len(b)
        for x in (v.items() if f[1]=="{" else v):
            poner(b,f[1:],x)
        b[k:k+4]=struct.pack("<I",len(b)-i)
    else:
        for g,x in zip(tipos(f[1:-1]),v,strict=True):
            poner(b,g,x)

class Lectura:
    def __init__(self,b,i=0):
        self.b=b
        self.i=i
        self.nivel=0
    def tomar(self,n):
        comprobar(0<=n<=len(self.b)-self.i,"VENTANA")
        self.i+=n
        return self.b[self.i-n:self.i]
    def quitar(self,f):
        self.nivel+=1
        comprobar(self.nivel<24,"VENTANA")
        try:
            return self.valor(f)
        finally:
            self.nivel-=1
    def valor(self,f):
        c=f[0]
        comprobar(c in FIJOS or c in "sogva({","VENTANA")
        self.tomar(-self.i%paso(f))
        if c in FIJOS:
            v,=struct.unpack("<"+FIJOS[c][0],self.tomar(FIJOS[c][1]))
            return bool(v) if c=="b" else v
        if c in "so":
            v=self.tomar(self.quitar("u")).decode("utf-8")
            comprobar(self.tomar(1)==b"\0","VENTANA")
            return v
        if c=="g":
            v=self.tomar(self.tomar(1)[0]).decode("ascii")
            comprobar(self.tomar(1)==b"\0","VENTANA")
            return v
        if c=="v":
            g=self.quitar("g")
            comprobar(g and siguiente(g)==len(g),"VENTANA")
            return self.quitar(g)
        if c=="a":
            n=self.quitar("u")
            self.tomar(-self.i%paso(f[1:]))
            comprobar(n<=len(self.b)-self.i,"VENTANA")
            fin=self.i+n
            r=[]
            while self.i<fin:
                r.append(self.quitar(f[1:]))
            comprobar(self.i==fin,"VENTANA")
            return dict(r) if f[1]=="{" else r
        return tuple(self.quitar(g) for g in tipos(f[1:-1]))

class Bus:
    def __init__(self):
        self.s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM|socket.SOCK_CLOEXEC)
        self.s.settimeout(8)
        self.s.connect(BUS)
        self.s.sendall(b"\0AUTH EXTERNAL "+str(os.getuid()).encode().hex().encode()+b"\r\n")
        comprobar(self.linea().startswith(b"OK "),"VENTANA")
        self.s.sendall(b"NEGOTIATE_UNIX_FD\r\n")
        self.adjuntos=self.linea()==b"AGREE_UNIX_FD"
        self.s.sendall(b"BEGIN\r\n")
        self.n=0
        self.avisos=[]
        self.nombre,=self.llamar(DBUS,"/org/freedesktop/DBus",DBUS,"Hello")
        comprobar(re.fullmatch(r":[0-9]+\.[0-9]+",self.nombre),"VENTANA")

    def linea(self):
        r=b""
        while not r.endswith(b"\r\n"):
            c=self.s.recv(1)
            comprobar(c and len(r)<512,"VENTANA")
            r+=c
        return r[:-2]

    def leer(self,n):
        r=bytearray()
        while len(r)<n:
            t=self.s.recv(n-len(r))
            comprobar(t,"VENTANA")
            r+=t
        return bytes(r)

    def mensaje(self):
        a=self.leer(16)
        orden,tipo,_,version,largo,_,campos=struct.unpack("<cBBBIII",a)
        comprobar(orden==b"l" and version==1 and largo<=1<<20 and campos<=1<<16,"VENTANA")
        b=Lectura(a+self.leer(campos+(-campos%8)),12)
        h=dict(b.quitar("a(yv)"))
        cuerpo=Lectura(self.leer(largo))
        # A body is only interpreted for the few messages this client awaits.
        return tipo,h,cuerpo

    @staticmethod
    def valores(h,cuerpo):
        return tuple(cuerpo.quitar(g) for g in tipos(h.get(8,"")))

    def llamar(self,destino,ruta,interfaz,metodo,firma="",*args,fd=None):
        self.n+=1
        c=bytearray()
        for g,x in zip(tipos(firma),args,strict=True):
            poner(c,g,x)
        h={1:Variante("o",ruta),2:Variante("s",interfaz),3:Variante("s",metodo),6:Variante("s",destino)}
        if firma:
            h[8]=Variante("g",firma)
        if fd is not None:
            comprobar(self.adjuntos,"VENTANA")
            h[9]=Variante("u",1)
        b=bytearray(struct.pack("<cBBBII",b"l",1,0,1,len(c),self.n))
        poner(b,"a{yv}",h)
        rellenar(b,8)
        datos=bytes(b+c)
        if fd is not None:
            datos=datos[self.s.sendmsg([datos],[(socket.SOL_SOCKET,socket.SCM_RIGHTS,array.array("i",[fd]))]):]
        self.s.sendall(datos)
        while True:
            t,h,cuerpo=self.mensaje()
            if t==4:
                comprobar(len(self.avisos)<256,"VENTANA")
                self.avisos.append((h,cuerpo))
            elif t in (2,3) and h.get(5)==self.n:
                comprobar(t==2,"VENTANA")
                return self.valores(h,cuerpo)

    def esperar(self,ruta):
        """Wait for the person. End if the portal itself disappears."""
        while True:
            for h,cuerpo in self.avisos:
                if h.get(1)==ruta and h.get(3)=="Response" and h.get(2)=="org.freedesktop.portal.Request":
                    return self.valores(h,cuerpo)
                if h.get(3)=="NameOwnerChanged" and h.get(7)==DBUS:
                    nombre,_,nuevo=self.valores(h,cuerpo)
                    comprobar(nombre!=SERVICIO or nuevo,"VENTANA")
            t,h,cuerpo=self.mensaje()
            self.avisos=[(h,cuerpo)] if t==4 else []

    @contextlib.contextmanager
    def peticion(self):
        """Escuchar la respuesta de una petición antes de hacerla."""
        ficha="pfsorter"+os.urandom(12).hex()
        ruta=OBJETO+"/request/"+self.nombre[1:].replace(".","_")+"/"+ficha
        regla="type='signal',sender='"+SERVICIO+"',interface='org.freedesktop.portal.Request',path='"+ruta+"'"
        self.avisos=[]
        self.s.settimeout(30)
        self.llamar(DBUS,"/org/freedesktop/DBus",DBUS,"AddMatch","s",regla)
        try:
            yield ficha,ruta
        finally:
            self.s.settimeout(30)
        self.llamar(DBUS,"/org/freedesktop/DBus",DBUS,"RemoveMatch","s",regla)

    def elegir(self,i,ingles,ventana,inicio):
        """Una carpeta o, con i=1, una sola foto. Nunca las dos cosas ni varias.

        The desktop remembers the last folder and complains if it is gone, so the
        window always starts in one that exists. It grants nothing by itself."""
        titulo,aceptar=TITULOS[i]
        with self.peticion() as (ficha,ruta):
            r,=self.llamar(SERVICIO,OBJETO,"org.freedesktop.portal.FileChooser","OpenFile","ssa{sv}",
                "x11:%x"%ventana,titulo[ingles],{"handle_token":Variante("s",ficha),"modal":Variante("b",True),
                "directory":Variante("b",i!=1),"accept_label":Variante("s",aceptar[ingles]),
                "current_folder":Variante("ay",os.fsencode(inicio)+b"\0")})
            comprobar(r==ruta,"VENTANA")
            self.s.settimeout(None)
            estado,datos=self.esperar(ruta)
        if estado==1:
            return {"cancelado":True}
        comprobar(estado==0,"VENTANA")
        uris=datos.get("uris")
        comprobar(type(uris) is list and len(uris)==1 and type(uris[0]) is str and
                  uris[0].startswith("file:///"),"VENTANA")
        return {"ruta":os.fsdecode(descifrar(uris[0][7:]))}

    def mostrar(self,fd,ventana):
        """Show one fixed folder of this app in the file manager. Nothing is read.

        The desktop answers the call at once and says later if it opened it."""
        with self.peticion() as (ficha,ruta):
            r,=self.llamar(SERVICIO,OBJETO,"org.freedesktop.portal.OpenURI","OpenDirectory","sha{sv}",
                           "x11:%x"%ventana,0,{"handle_token":Variante("s",ficha)},fd=fd)
            comprobar(r==ruta and self.esperar(ruta)[0]==0,"VENTANA")
        return {}

def servidor(sock):
    try:
        bus=Bus()
        bus.llamar(DBUS,"/org/freedesktop/DBus",DBUS,"AddMatch","s",
            "type='signal',sender='"+DBUS+"',interface='"+DBUS+"',member='NameOwnerChanged',arg0='"+SERVICIO+"'")
    except Exception:
        # Without a desktop bus the app still works with folders granted at launch.
        bus=None
    recinto.limitar([])
    proteger()
    enviar(sock,{"disponible":bus is not None})
    def resolver(q):
        nonlocal bus
        if q["op"]=="fin":
            return {}
        if q["op"]=="mostrar":
            comprobar(set(q)=={"op","ventana","_fd"} and type(q["ventana"]) is int and 0<q["ventana"]<1<<32,"SELECCION")
            comprobar(bus is not None,"VENTANA")
            try:
                return bus.mostrar(q["_fd"],q["ventana"])
            except (OSError,ValueError,LookupError,TypeError,struct.error):
                comprobar(False,"VENTANA")
        comprobar(q["op"]=="carpeta" and set(q)=={"op","i","ingles","ventana","inicio"} and type(q["i"]) is int and
                  q["i"] in (0,1,2) and type(q["ingles"]) is bool and type(q["ventana"]) is int and
                  0<q["ventana"]<1<<32 and type(q["inicio"]) is str and q["inicio"].startswith("/") and
                  "\0" not in q["inicio"] and len(os.fsencode(q["inicio"]))<4096,"SELECCION")
        comprobar(bus is not None,"VENTANA")
        try:
            return bus.elegir(q["i"],q["ingles"],q["ventana"],q["inicio"])
        except (OSError,ValueError,LookupError,TypeError,struct.error):
            comprobar(False,"VENTANA")
    atender(sock,resolver)
