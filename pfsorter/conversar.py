"""Proceso del asistente. Solo ve código, modelos y su canal anónimo.

ES · Un hijo del servidor de modelos abre la red de lenguaje con el puente
charla.so, lee las instrucciones una vez y contesta turnos. Recibe frases y
píxeles ya reducidos. No recibe rutas, no abre fotos, no guarda nada y se cierra
solo cuando deja de usarse.
EN · A child of the model server opens the language model through the charla.so
bridge, reads the instructions once and answers turns. It receives phrases and
reduced pixels. It gets no paths, opens no photos, stores nothing and exits by
itself when idle.
"""
import ctypes as C
import json
import os
import select
import signal
from base import comprobar,enviar,limitar_mb,recibir,vigencia
from conceptos import POTENCIAS,SEGUNDAS
from vision import archivo,nativa
import asistente
import grafica

ESPERA=600      # Segundos sin uso antes de liberar la memoria.
TURNO=420       # Un turno que no termina acaba con el proceso.
# Memoria que puede usar cada modelo.
MB={"ligera":9216,"fuerte":14336}

class Parte(C.Structure):
    _fields_=[("texto",C.c_char_p),("rgb",C.c_char_p),("largo",C.c_uint64),
              ("w",C.c_uint32),("h",C.c_uint32),("control",C.c_uint32),("reserva",C.c_uint32)]

def partes(lista):
    """[(texto, es_control)] o [(píxeles, ancho, alto)] en la forma del puente."""
    r=[]
    for p in lista:
        if len(p)==3:
            r.append(Parte(None,p[0],len(p[0]),p[1],p[2],0,0))
        else:
            b=p[0].encode("utf-8")
            r.append(Parte(b,None,len(b),0,0,int(p[1]),0))
    return (Parte*len(r))(*r),len(r)

class Charla:
    def __init__(self,hilos,modelo="ligera"):
        self.modelo=modelo
        nombres=SEGUNDAS[modelo]
        for k in nombres:
            archivo(k,False)
        self.lib=nativa("charla")
        self.lib.charla_abrir.restype=C.c_void_p
        self.lib.charla_abrir.argtypes=[C.c_char_p]*3+[C.c_int]*2+[C.c_char_p]
        self.lib.charla_base.argtypes=self.lib.charla_foto.argtypes=[C.c_void_p,C.POINTER(Parte),C.c_size_t]
        self.lib.charla_turno.argtypes=[C.c_void_p,C.POINTER(Parte),C.c_size_t,C.c_char_p,C.c_int,C.c_char_p,C.c_size_t,C.POINTER(C.c_double)]
        self.lib.charla_reparto.argtypes=[C.c_void_p,C.POINTER(Parte),C.c_size_t,C.POINTER(C.c_char_p),C.c_int,C.c_int,
                                          C.POINTER(C.c_double),C.c_char_p,C.c_size_t]
        modelos=os.environ.get("PFSORTER_MODELOS","/modelos")+"/"
        motores=os.environ.get("PFSORTER_NATIVE","/lib")+"/motores"
        self.h=self.lib.charla_abrir(os.fsencode(motores),*(os.fsencode(modelos+k) for k in (nombres[0],nombres[-1])),hilos,6144,None)
        comprobar(self.h,"MODELO")
        self.fijo=None
        # Probabilidad de la última respuesta frente a las demás que valían.
        self.seguro=C.c_double()

    def preparar(self,carpetas,gente,hoy):
        if self.fijo!=(carpetas,gente,hoy):
            self.fijo=None
            comprobar(self.lib.charla_base(self.h,*partes(asistente.instrucciones(carpetas,gente,hoy,self.modelo)))>0,"CHARLA")
            self.fijo=(carpetas,gente,hoy)
            self.forma=asistente.gramatica(carpetas,gente)

    def mirar(self,base,texto,forma,rgb,w,h,primera=(),varios=False):
        """Lo mismo que contesta la tarjeta, calculado en el procesador."""
        if self.modelo!="fuerte":
            rgb,w,h=grafica.mitad(rgb,w,h)
        self.leida=False
        return asistente.mirar(self.modelo,base,texto,forma,primera,varios,lambda *q:self.preguntar(*q,rgb,w,h))

    def preguntar(self,base,texto,forma,rgb,w,h):
        if self.fijo!=base:
            self.fijo=None
            comprobar(self.lib.charla_base(self.h,*partes(asistente.miradas(self.modelo)[base][0]))>0,"CHARLA")
            self.fijo,self.leida=base,False
        _,_,antes,luego=asistente.PLANTILLAS[self.modelo]
        if not self.leida:
            # Se lee una vez aunque luego se pregunte más por ella.
            comprobar(self.lib.charla_foto(self.h,*partes([(antes,True),(rgb,w,h)]))>0,"CHARLA")
            self.leida=True
        pregunta=[*([(texto,False)] if texto else []),(luego,True)]
        if not forma.startswith("root ::="):
            # Una lista de nombres. Cuánto le toca a cada uno, que es lo que contesta la tarjeta.
            nombres=forma.strip("\n").split("\n")
            b,parte=C.create_string_buffer(8192),(C.c_double*len(nombres))()
            n=self.lib.charla_reparto(self.h,*partes(pregunta),(C.c_char_p*len(nombres))(*(x.encode("utf-8") for x in nombres)),
                                      len(nombres),60*forma.startswith("\n"),parte,b,len(b))
            comprobar(n>=0,"CHARLA")
            return b.raw[:n].decode("utf-8","replace").strip(),dict(zip(nombres,parte))
        r=self.turno(pregunta,forma,100,C.byref(self.seguro)).strip()
        return r,self.seguro.value

    def turno(self,lista,forma,maximo,seguro=None):
        b=C.create_string_buffer(8192)
        n=self.lib.charla_turno(self.h,*partes(lista),forma.encode("utf-8"),maximo,b,len(b),seguro)
        comprobar(n>0,"CHARLA")
        return b.raw[:n].decode("utf-8","replace")

def repasar(sock,hilos,peso,potencia,propio,motores=()):
    """Segunda IA. Mira lo que no está claro y comprueba lo que encuentra una búsqueda.

    Con una tarjeta compatible, lo hace la tarjeta. «propio» es el modelo del procesador."""
    vigencia()
    limitar_mb(MB[propio]+peso*2)
    signal.signal(signal.SIGALRM,signal.SIG_DFL)
    signal.alarm(TURNO)
    fijos=asistente.miradas()
    tarjeta=grafica.Segunda(motores,POTENCIAS[potencia])
    c=None
    def mirar(*caso):
        # Si todo lo hace la tarjeta, el procesador no llega a abrir el suyo.
        nonlocal c
        if c is None:
            c=Charla(hilos,propio)
        return c.mirar(*caso)
    while True:
        signal.alarm(0)
        if not select.select([sock],[],[],ESPERA)[0]:
            return
        # Un relevo de la tarjeta al procesador puede sumar varias esperas.
        signal.alarm(TURNO*3)
        q=recibir(sock)
        clase=q["clase"]
        comprobar(clase in fijos,"SELECCION")
        texto,forma,primera="",fijos[clase][1],q.get("primera",[])
        comprobar(asistente.es_reparto(primera),"SELECCION")
        if clase=="entre":
            temas=q["temas"]
            comprobar(type(temas) is list and 1<=len(temas)<=3 and all(type(k) is int and k in asistente.ELEGIBLES.values() for k in temas),"SELECCION")
            texto,forma=asistente.entre(temas)
        elif clase=="cotejar":
            comprobar(type(q["frase"]) is str and 0<len(q["frase"])<=200 and q["frase"].isprintable(),"FRASE")
            texto,forma=asistente.busca(q["frase"])
        r,seguro,vistas=tarjeta.responder(clase,texto,forma,bytes(q["_bin"]),q["w"],q["h"],mirar,primera,q.get("varios") is True)
        estado=tarjeta.estado()
        if estado["grafica"]=="procesador":
            estado["ia"]=propio
        enviar(sock,dict(estado,seguro=seguro,
                         **({"sale":r=="Sí"} if clase=="cotejar" else {"tema":asistente.ELEGIBLES.get(r,0),"vistas":vistas})))

def conversar(sock,hilos,peso,modelo):
    vigencia()
    limitar_mb(MB[modelo]+peso*2)
    signal.signal(signal.SIGALRM,signal.SIG_DFL)
    signal.alarm(TURNO)
    c=Charla(hilos,modelo)
    while True:
        signal.alarm(0)
        if not select.select([sock],[],[],ESPERA)[0]:
            return
        signal.alarm(TURNO)
        q=recibir(sock)
        clase=q["clase"]
        c.preparar(q["carpetas"],q["gente"],q["hoy"])
        if clase=="preparar":
            enviar(sock,{"listo":True})
        elif clase=="orden":
            lista=asistente.turnos(q["antes"],q["caso"],q["frase"],modelo)
            enviar(sock,{"orden":json.loads(c.turno(lista,c.forma,asistente.TOPE))})
        else:
            comprobar(clase in ("mirar","hablar"),"SELECCION")
            foto=(bytes(q["_bin"]),q["w"],q["h"]) if clase=="mirar" else None
            texto=c.turno(asistente.libre(q["frase"],q["ingles"],foto,modelo),asistente.GRAMATICA_LIBRE,320)
            enviar(sock,{"texto":texto.strip()})
