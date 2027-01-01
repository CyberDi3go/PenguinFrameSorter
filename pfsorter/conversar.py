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
from conceptos import CHARLA
from vision import archivo,nativa
import asistente

ESPERA=600      # Segundos sin uso antes de liberar la memoria.
TURNO=420       # Un turno que no termina acaba con el proceso.
MB=9216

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
    def __init__(self,hilos):
        for k in CHARLA:
            archivo(k,False)
        self.lib=nativa("charla")
        self.lib.charla_abrir.restype=C.c_void_p
        self.lib.charla_abrir.argtypes=[C.c_char_p]*3+[C.c_int]
        self.lib.charla_base.argtypes=[C.c_void_p,C.POINTER(Parte),C.c_size_t]
        self.lib.charla_turno.argtypes=[C.c_void_p,C.POINTER(Parte),C.c_size_t,C.c_char_p,C.c_int,C.c_char_p,C.c_size_t]
        modelos=os.environ.get("PFSORTER_MODELOS","/modelos")+"/"
        motores=os.environ.get("PFSORTER_NATIVE","/lib")+"/motores"
        self.h=self.lib.charla_abrir(os.fsencode(motores),*(os.fsencode(modelos+k) for k in CHARLA),hilos)
        comprobar(self.h,"MODELO")
        self.fijo=None

    def preparar(self,carpetas,gente,hoy):
        if self.fijo!=(carpetas,gente,hoy):
            self.fijo=None
            comprobar(self.lib.charla_base(self.h,*partes(asistente.instrucciones(carpetas,gente,hoy)))>0,"CHARLA")
            self.fijo=(carpetas,gente,hoy)
            self.forma=asistente.gramatica(carpetas,gente)

    def elegir(self,rgb,w,h):
        """El tema de una foto dudosa según esta red, o 0 si no ve ninguno."""
        fijo,forma=asistente.repaso()
        if self.fijo!="repaso":
            self.fijo=None
            comprobar(self.lib.charla_base(self.h,*partes(fijo))>0,"CHARLA")
            self.fijo="repaso"
        return asistente.ELEGIBLES.get(self.turno([("<|im_start|>user\n",True),(rgb,w,h),
            ("<|im_end|>\n<|im_start|>assistant\n",True)],forma,40).strip(),0)

    def turno(self,lista,forma,maximo):
        b=C.create_string_buffer(8192)
        n=self.lib.charla_turno(self.h,*partes(lista),forma.encode("utf-8"),maximo,b,len(b))
        comprobar(n>0,"CHARLA")
        return b.raw[:n].decode("utf-8","replace")

def conversar(sock,hilos,peso):
    vigencia()
    limitar_mb(MB+peso*2)
    signal.signal(signal.SIGALRM,signal.SIG_DFL)
    signal.alarm(TURNO)
    c=Charla(hilos)
    while True:
        signal.alarm(0)
        if not select.select([sock],[],[],ESPERA)[0]:
            return
        signal.alarm(TURNO)
        q=recibir(sock)
        clase=q["clase"]
        if clase=="elegir":
            enviar(sock,{"tema":c.elegir(bytes(q["_bin"]),q["w"],q["h"])})
            continue
        c.preparar(q["carpetas"],q["gente"],q["hoy"])
        if clase=="preparar":
            enviar(sock,{"listo":True})
        elif clase=="orden":
            lista=asistente.turnos(q["antes"],q["caso"],q["frase"])
            enviar(sock,{"orden":json.loads(c.turno(lista,c.forma,asistente.TOPE))})
        else:
            comprobar(clase in ("mirar","hablar"),"SELECCION")
            foto=(bytes(q["_bin"]),q["w"],q["h"]) if clase=="mirar" else None
            texto=c.turno(asistente.libre(q["frase"],q["ingles"],foto),asistente.GRAMATICA_LIBRE,320)
            enviar(sock,{"texto":texto.strip()})
