"""OCR transitorio. Solo salen tres booleanos y, si se piden, huellas de palabras.

El texto no sale de este proceso. Para poder buscar después una palabra se
devuelve un número por palabra, calculado con la clave del catálogo. Con él se
comprueba si una palabra concreta estaba, y no se puede leer la frase.
The text never leaves this process. Keyed word fingerprints allow a later search
for a given word. They hold no sentence, order or repetition.
"""
import ctypes as C
import hashlib
import re
import sys
import os
from decodificar import firma,P,I,S,Z
from vision import archivo
from base import comprobar,Fallo
from asistente import palabras

PALABRAS=800    # Por foto o fotograma.

def huellas(texto,clave):
    """Huellas de 32 bits de las palabras de un texto, sin repetir."""
    return {int.from_bytes(hashlib.blake2b(p.encode("utf-8"),digest_size=4,key=clave).digest(),"little")
            for p in palabras(texto)}

PRIVADOS=re.compile(
 r"\b(?:dni|nie|nif|pasaporte|passport|documento nacional|identidad|permiso de conducir|"
 r"caduca|apellidos|cuenta|banco|banca|iban|swift|tarjeta|cvv|bizum|saldo|transferencia|"
 r"sanitari\w*|historia cl[ií]nica|paciente|receta|diagn[oó]stico|m[eé]dico|hospital|salud|"
 r"contrato|n[oó]mina|irpf|impuesto\w*|hacienda|tributaria|factura|domicilio|firma|direcci[oó]n|"
 r"password|contrase[nñ]a|credencial\w*|clave|otp|c[oó]digo|pin|autenticaci[oó]n|verificaci[oó]n|"
 r"recuperaci[oó]n|whatsapp|telegram|mensajes?|escribe un mensaje|chats?|privado|confidencial|"
 r"identity|national id|social security|driver['’]?s? licen[cs]e|surname|date of birth|expiry|"
 r"account|bank(?:ing)?|cardholder|balance|credit card|debit card|routing number|statement|"
 r"health|patient|medical|insurance|prescription|diagnosis|clinic|invoice|payroll|contract|tax|"
 r"address|signature|passcode|credentials?|authentication|verification|recovery|one[- ]time|"
 r"security code|messages?|private|confidential)\b"
 r"|(?:\d[\s-]*){5,}|[\w.+-]+@[\w.-]+",re.I)

def codigo_barras(im):
    z=C.CDLL("libzbar.so.0")
    g=lambda k,r,*a:firma(z,"zbar_"+k,r,*a)
    lector=g("image_scanner_create",P)()
    imagen=g("image_create",P)()
    comprobar(lector and imagen,"ANALISIS")
    pix=im.tobytes()
    try:
        g("image_set_format",None,P,C.c_ulong)(imagen,int.from_bytes(b"Y800","little"))
        g("image_set_size",None,P,I,I)(imagen,*im.size)
        g("image_set_data",None,P,P,Z,P)(imagen,pix,len(pix),None)
        n=g("scan_image",I,P,P)(lector,imagen)
        return n!=0
    finally:
        g("image_destroy",None,P)(imagen)
        g("image_scanner_destroy",None,P)(lector)

def revisar(im,lectores=None,clave=None,vistas=None):
    """Se ejecuta en el hijo efímero. Ni la cadena ni sus fragmentos cruzan el IPC.

    Both passes accept pinned in-memory data. Neither language may overrule a
    privacy flag from the other. The UI locale cannot weaken this check.
    Prepared readers are single use. Later frames start new ones, so no
    state from one frame can reach another.
    """
    lectores={} if lectores is None else lectores
    gris=im.convert("L")
    barras=codigo_barras(gris)
    es=lectura(gris,"spa",lectores.pop("spa",None),clave,vistas)
    en=lectura(gris,"eng",lectores.pop("eng",None),clave,vistas)
    return barras or es[0] or en[0],es[1] or en[1],es[2] or en[2]

def tesseract():
    lib=C.CDLL("libtesseract.so.5")
    return lib,lambda k,r,*a:firma(lib,"TessBaseAPI"+k,r,*a)

def iniciar_lector(idioma):
    """Load one verified language. It has not received any image yet.

    The media service may do this once. Each job then uses a private
    copy-on-write copy in its own short-lived process.
    """
    comprobar(idioma in ("spa","eng"),"ANALISIS")
    _,t=tesseract()
    modelo=archivo(idioma+".traineddata")
    api=t("Create",P)()
    comprobar(api,"ANALISIS")
    try:
        init=t("Init5",I,P,P,I,S,I,P,I,P,P,Z,I)
        comprobar(init(api,modelo,len(modelo),idioma.encode("ascii"),1,None,0,None,None,0,0)==0,"ANALISIS")
    except BaseException:
        t("Delete",None,P)(api)
        raise
    return api

def lectura(gris,idioma,api=None,clave=None,vistas=None):
    comprobar(idioma in ("spa","eng"),"ANALISIS")
    lib,t=tesseract()
    if api is None:
        api=iniciar_lector(idioma)
    ptr=None
    try:
        t("SetPageSegMode",None,P,I)(api,11)
        variable=t("SetVariable",I,P,S,S)
        # stderr ya apunta al dispositivo nulo del núcleo desde el lanzador.
        # Tesseract no debe reabrir por nombre un archivo de depuración en el recinto RO.
        for k,v in ((b"debug_file",b""),(b"tessedit_write_images",b"0"),
                    (b"classify_enable_learning",b"0"),(b"user_defined_dpi",b"180")):
            comprobar(variable(api,k,v),"SIN_OCR")
        pix=gris.tobytes()
        t("SetImage",None,P,P,I,I,I,I)(api,pix,gris.width,gris.height,1,gris.width)
        comprobar(t("Recognize",I,P,P)(api,None)==0,"ANALISIS")
        ptr=t("GetUTF8Text",P,P)(api)
        comprobar(ptr,"ANALISIS")
        bruto=C.string_at(ptr)
        comprobar(len(bruto)<1<<20,"LIMITE")
        s=bruto.decode("utf-8","ignore")
        indicio=bool(PRIVADOS.search(s))
        legible=sum(c.isalnum() for c in s)>=4
        extenso=sum(c.isalnum() for c in s)>=34
        if clave is not None and vistas is not None and legible:
            vistas.update(sorted(huellas(s,clave))[:PALABRAS])
        C.memset(ptr,0,len(bruto))
        del s,bruto
        return indicio,legible,extenso
    finally:
        if ptr:
            firma(lib,"TessDeleteText",None,P)(ptr)
        t("Clear",None,P)(api)
        t("Delete",None,P)(api)
