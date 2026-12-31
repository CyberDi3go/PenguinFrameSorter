"""Servidor de inferencia. Tras el sello solo ve código, modelos y canales anónimos."""
import os
import signal
import time
import math
import resource
import select
import base64
import hashlib
import functools
import gpu
from PIL import Image,ImageOps
from base import *
from conceptos import ANCLAS,FAUNA,PANTALLAS,INTERFACES,DISPOSITIVOS,PERFILES
from vision import Clip,Red,np,norma,describir,detectar,catalogo_modelos
from privacidad import iniciar_lector,revisar
from frases import interpretar
import decodificar

N_TEMAS=sum(map(len,ANCLAS.values()))
FIN_FAUNA=N_TEMAS+sum(len(frases) for _,frases in FAUNA)
N_ANCLAS=FIN_FAUNA+sum(len(frases) for _,frases in PANTALLAS)

def cargar_anclas(f):
    """Rechaza la tabla entera si se mezclan generaciones del clasificador."""
    n=N_ANCLAS*512*4
    datos=f.read(n+1)
    comprobar(len(datos)==n,"MODELO")
    a=np.frombuffer(datos,dtype="<f4").reshape(N_ANCLAS,512)
    comprobar(np.all(np.isfinite(a)) and np.all(np.abs((a*a).sum(axis=1)-1)<1.e-3),"MODELO")
    return a

def animales(v,m,fondo,resultados):
    """Contrasta las especies antes de confirmar. Nunca identifica mascotas."""
    # Una sola frase llamativa no debe dominar todas sus alternativas.
    # Agrupar primero evita favorecer a una especie por el número de frases.
    mejores={0:-1.,12:-1.,13:-1.,14:-1.}
    pos=0
    for k,frases in FAUNA:
        parte=v[pos:pos+len(frases)]
        pos+=len(frases)
        fuerza=float(parte.max()+parte.mean())*.5
        mejores[k]=max(mejores[k],fuerza)
    fondo_ajeno=max(mejores[0],max(s for k,s in m.items() if k not in (12,13,14)))
    for k in (12,13,14):
        rival=max(fondo_ajeno,max(s for j,s in mejores.items() if j!=k))
        s=mejores[k]
        # Con el umbral inicial, se exige margen de 0,012 para las clases
        # específicas y de 0,008 para el conjunto heterogéneo de otras aves.
        evidencia=min((s-.175)*8.5,.28+(s-fondo)*9,.56+(s-rival)*(15 if k==14 else 10))
        # Conservar una pista general discrepante solo como posible candidata
        # al umbral inicial. Las personas pueden regular el umbral por tema.
        previa=min(resultados[k][0],.49)
        if evidencia>previa:
            resultados[k]=[round(min(.98,evidencia),3),10]
        else:
            resultados[k]=[previa,1]

def calidad(im):
    g=im.convert("L").resize((192,192),Image.Resampling.BILINEAR)
    x=np.asarray(g,dtype="f")
    lap=4*x[1:-1,1:-1]-x[1:-1,:-2]-x[1:-1,2:]-x[:-2,1:-1]-x[2:,1:-1]
    a=np.asarray(g.resize((9,8),Image.Resampling.LANCZOS))
    dh=np.packbits(a[:,1:]>a[:,:-1]).tobytes().hex()
    return dict(luz=round(float(x.mean()),2),nitidez=round(float(lap.var()),2),dh=dh)

def tecnologia(v,m,fondo,meta,adicional,resultados=None):
    """Collect extra evidence separately. A device score must never cancel
    privacy triggered by OCR, geometry or one of the original topic scores.
    """
    mejores={0:-1.,4:-1.,5:-1.,6:-1.}
    pos=0
    for k,frases in INTERFACES:
        parte=v[pos:pos+len(frases)]
        pos+=len(frases)
        s=float(parte.max()+parte.mean())*.5
        mejores[k]=max(s,mejores[k])
    otro=max(mejores[0],max(s for k,s in m.items() if k not in (4,5,6)))
    captura,equipo,juego=(mejores[k] for k in (4,5,6))
    def aportar(k,s,rival):
        # Absolute strength, contrast with the whole frame and margin over a
        # plausible alternative must all agree. Do not inflate weak candidates.
        valor=min(.97,(s-.180)*8.5,.28+(s-fondo)*9,.58+(s-rival)*10)
        if valor>=.56:
            adicional[k]=max(adicional.get(k,0.),round(valor,3))
        return round(valor,3)
    # Supplemental device prompts are not opponents of the original
    # screenshot or game cues. In particular a new device score must not
    # remove a privacy trigger that a screenshot would previously have set.
    fisico=equipo
    for _,frases in DISPOSITIVOS:
        parte=v[pos:pos+len(frases)]
        pos+=len(frases)
        fisico=max(fisico,float(parte.max()+parte.mean())*.5)
    respaldo=aportar(5,fisico,max(otro,captura,juego))
    # A digital game may also be a screenshot. Physical displays are a
    # competing explanation, even when the frame includes the game UI.
    if not meta.get("dispositivo") and not meta.get("codec"):
        aportar(4,captura,max(otro,equipo))
    aportar(6,juego,max(otro,equipo,captura-.016))
    # Una placa de circuito o la ventana de una aplicación pueden parecer
    # un tablero de juego. Ante una explicación alternativa clara, conservar
    # la sugerencia para revisión. No descartar una partida en una pantalla.
    if resultados is not None and not meta.get("codec"):
        # A photographed keypad is not necessarily a screenshot. Retain
        # review and the .55 privacy guard even with strong device evidence.
        if (meta.get("dispositivo") and respaldo>=.68 and
                fisico>=captura+.018 and resultados[4][0]>.55):
            resultados[4]=[.55,11]
        dominante=max(fisico,captura)
        # Clear competing explanation, little evidence of a game. Leave
        # videos and strong or close calls out of this weak-candidate rule.
        if (.31<=resultados[6][0]<.62 and dominante>=.26 and dominante>=otro+.010
                and dominante>=juego+.045 and juego<.24 and m[6]<.275):
            resultados[6]=[.30,11]
    alternativo=max(equipo,captura)
    return (alternativo>=.28 and alternativo>=otro+.012 and
            alternativo>=juego+.035 and juego<.26 and m[6]<.28)

def contextual(vector,anclas,meta,adicional=None):
    """Evidencia relativa, sin interpretar cosenos como probabilidades."""
    v=anclas@vector
    i=0
    m={}
    conceptos={}
    for k,ps in ANCLAS.items():
        valores=v[i:i+len(ps)]
        i+=len(ps)
        m[k]=float(np.max(valores)*.8+np.mean(valores)*.2)
        conceptos[k]=valores
    # La palabra «screenshot» por sí sola tiene una afinidad visual alta
    # también con dibujos sin interfaz. Se conserva como indicio débil.
    m[4]-=.016
    mayor=max(m.values())
    fondo=float(np.median(list(m.values())))
    resultados={}
    for k,s in m.items():
        if not k:
            continue
        evidencia=min((s-.175)*8.5, .88+(s-mayor)*19, .33+(s-fondo)*14)
        if k==13 and m[14]>s+.004 or k==14 and m[13]>s+.004:
            evidencia-=.25
        if k==4:
            if meta.get("dispositivo") or m[5]>=s+.012:
                evidencia-=.18
            elif m[6]>.267 and m[5]<.234 and s>.225 and not meta.get("codec"):
                # Captura de juego probable. No se fuerza la procedencia.
                evidencia=max(evidencia,.55)
        if k==5:
            if meta.get("dispositivo") and s>.22:
                evidencia+=.08
            if m[6]>.25 and s>.23:
                evidencia=max(evidencia,min(.88,.4+12*(s-.23)))
        if k==6 and m[5]>.244 and max(conceptos[6][0],conceptos[6][1],conceptos[6][4])<m[5]-.007:
            # Una pantalla y los periféricos de juego no bastan para afirmar una partida.
            evidencia=min(evidencia,.46)
        if k==1 and s>.245 and m[12]>.24:
            evidencia=max(evidencia,min(.61,.33+8*(s-.214)))
        resultados[k]=[round(min(.98,max(0.,evidencia)),3),1]
    animales(v[i:FIN_FAUNA],m,fondo,resultados)
    if tecnologia(v[FIN_FAUNA:],m,fondo,meta,adicional if adicional is not None else {},resultados):
        if resultados[6][0]>.55:
            resultados[6]=[.55,11]
    return resultados

def codificar(v):
    return base64.b64encode(np.asarray(v,dtype="<f2").tobytes()).decode("ascii")

def trama_interfaz(im):
    """Geometría de controles gráficos. Devuelve dos indicios, nunca píxeles ni texto."""
    if min(im.size)<96:
        return False,False
    # Longitud máxima y memoria acotadas por el decodificador antes de esta etapa.
    a=np.asarray(im.convert("L"),dtype=np.int16)
    dx=np.abs(np.diff(a,axis=1))
    dy=np.abs(np.diff(a,axis=0))
    if ((dy[:,:-1]<=5)&(dx[:-1,:]<=5)).mean()<.42:
        return False,False
    # Reglas alineadas en gran parte de una fila o columna. Se agrupan bordes gruesos.
    def inicios(m):
        return np.flatnonzero(m & ~np.r_[False,m[:-1]])
    x=dx>16
    y=dy>16
    columnas=len(inicios(x.mean(axis=0)>.46))
    filas=len(inicios(y.mean(axis=1)>.46))
    rejilla=(filas>=2 and columnas>=2) or max(columnas,filas)>=6
    # Varias líneas de glifos con una sangría o espaciado común.
    banda=x.mean(axis=1)>.045
    banda[1:-1]|=banda[2:]&banda[:-2]
    ini=inicios(banda)
    fina=np.flatnonzero(banda & ~np.r_[banda[1:],False])
    utiles=(fina-ini>=3)&(fina-ini<max(24,im.height//10))
    if utiles.sum()<4:
        return rejilla,False
    marcas=ini[utiles]
    espacios=np.diff(marcas)
    centros=(marcas+fina[utiles])//2
    margenes=np.argmax(x[centros],axis=1)
    # Tolerancias relativas para la escala de la imagen de análisis.
    def repetido(t,tolerancia):
        return (np.abs(t-np.median(t))<=tolerancia).sum()>=max(3,len(t)*.65)
    regulares=repetido(espacios,max(2.,float(np.median(espacios))*.08))
    alineadas=repetido(margenes,max(3.,im.width*.015))
    return rejilla,bool(regulares and alineadas)

def corroborar_interfaz(im,meta,etiquetas):
    # La geometría es una pista para revisión privada. Las cuadrículas
    # también aparecen en papel, edificios y patrones textiles.
    if meta.get("dispositivo") or meta.get("codec"):
        return False
    indicio=etiquetas.get(4,[0])[0]
    if not .15<=indicio<.68 or etiquetas.get(5,[0])[0]>=.35 or etiquetas.get(7,[0])[0]>=.45:
        return False
    rejilla,alineacion=trama_interfaz(im)
    if rejilla or alineacion:
        # Se muestra desde 0,31. El umbral mínimo de aceptación es 0,32.
        etiquetas[4]=[max(.31,indicio),9]
        return True
    return False

def encuadre(im):
    if max(im.size)<=min(im.size)*1.23:
        return im
    return ImageOps.pad(im,(224,224),Image.Resampling.BICUBIC,color=(123,117,104))

def orientar_consulta(termino,v,anclas):
    """Use a visual prototype only for exact, generic subject queries.

    Never simplify compound requests. A 'dog beside a monitor', for example,
    must keep the original text embedding and all of its qualifiers.
    """
    def base(k):
        i=0
        for tema,grupo in ANCLAS.items():
            if tema==k:
                return norma(anclas[i:i+len(grupo)].mean(axis=0))
            i+=len(grupo)
        raise Fallo("MODELO")

    def detalle(k,grupos):
        i=FIN_FAUNA
        partes=[]
        for tema,grupo in grupos:
            if tema==k:
                partes.append(anclas[i:i+len(grupo)])
            i+=len(grupo)
        return norma(np.vstack(partes).mean(axis=0))

    if termino=="screenshots":
        k,peso=4,.25
    elif termino in ("computer equipment","electronic devices","computer hardware"):
        k,peso=5,1.
    elif termino in ("video game","video games","videogame","videogames","gameplay",
                     "computer game","computer games"):
        # "Video game" by itself can describe a controller or console.
        # Compare actual play scenes against physical devices and other
        # interfaces. Only the exact generic query uses the ensemble.
        juegos=detalle(6,PANTALLAS)
        equipo=norma(base(5)+detalle(5,PANTALLAS))
        interfaz=norma(base(4)+detalle(4,PANTALLAS))
        return norma(norma(juegos-.20*equipo)-.10*interfaz)
    else:
        return v
    return norma(v+peso*norma(base(k)+detalle(k,INTERFACES)))


def codificar_consulta(sock,anclas):
    """One bounded child, no media fd. Send its result over this socket only."""
    vigencia()
    limitar_mb(2048,45)
    q=recibir(sock)
    comprobar(set(q)=={"frase"},"FRASE")
    termino,tipo=interpretar(q.pop("frase"))
    if termino=="screenshot":
        termino="screenshots"
    red=Clip(False,True)
    # Keep both the plain concept and a photographic context. Do not silently
    # discard the tail of a long phrase. Scores are similarities, not odds.
    v=norma(red.texto(termino,True)+red.texto("a photo of "+termino,True))
    v=orientar_consulta(termino,v,anclas)
    comprobar(v.shape==(512,) and np.all(np.isfinite(v)) and abs(float(v@v)-1)<1.e-3,"MODELO")
    # Subtract a fraction of each image's usual agreement with the 69
    # general prompts. By linearity this needs only one dot product per
    # sample, including when a second query reuses RAM-only descriptors.
    fondo=anclas[:N_TEMAS].mean(axis=0)
    enviar(sock,{"tipo":tipo},bloque=(v-.60*fondo).astype("<f4").tobytes())

def puntuar(modelos,im,meta,usar_ocr,completo=False):
    r=modelos
    privado=not usar_ocr or r["clip"] is None
    sensible,legible,extenso=False,False,False
    if usar_ocr:
        try:
            sensible,legible,extenso=revisar(im,r.get("lectores"))
            privado|=sensible or legible
        except BaseException as e:
            detalle_prueba(e)
            privado=True
            usar_ocr=False
    vector=None
    etiquetas={}
    adicional={}
    if r["clip"] is not None:
        marco=encuadre(im)
        apaisada=marco is not im
        vector=r["clip"].imagen(marco)
        comprobar(np.all(np.isfinite(vector)),"ANALISIS")
        etiquetas=contextual(vector,r["anclas"],meta,adicional)
        if apaisada and completo:
            centro=r["clip"].imagen(im)
            comprobar(np.all(np.isfinite(centro)),"ANALISIS")
            for k,p in contextual(centro,r["anclas"],meta,adicional).items():
                etiquetas[k]=max(etiquetas[k],p)
            vector=norma(vector+centro)
    if extenso and etiquetas.get(7,[0])[0]>.2:
        etiquetas[7]=max(etiquetas.get(7,[0,0]),[.61,3])
    if extenso and etiquetas.get(4,[0])[0]>.45 and not meta.get("dispositivo") and etiquetas.get(5,[0])[0]<.35:
        etiquetas[4]=max(etiquetas[4],[.72,4])
    if r["clip"] is not None and corroborar_interfaz(im,meta,etiquetas):
        privado=True
    for k,valor in adicional.items():
        if valor>etiquetas[k][0]:
            etiquetas[k]=[valor,11]
    if sensible:
        etiquetas[11]=[.95,3]
    if (etiquetas.get(11,[0])[0]>=.28 or etiquetas.get(7,[0])[0]>=.42
            or etiquetas.get(4,[0])[0]>=.55 or meta.get("movimiento")
            or meta.get("solo_previa")):
        privado=True
    if privado and 11 not in etiquetas:
        etiquetas[11]=[.2,7]
    return etiquetas,vector,privado,usar_ocr

def estrato(im,meta):
    """Señales efímeras para escoger la muestra. Sin texto reconocido ni miniatura."""
    a=np.asarray(im.resize((8,8),Image.Resampling.BOX),dtype="f")
    color=a.mean(axis=(0,1))
    brillo=a.mean(axis=2)
    contraste=float(brillo[:4].mean()-brillo[4:].mean())
    escena=[int(im.width>im.height*1.1)-int(im.height>im.width*1.1),
            int(color.mean()//52),
            3 if float(color.max()-color.min())<18 else int(color.argmax()),
            int(contraste>20)-int(contraste< -20),
            int(brillo.std()//32)]
    camara=meta.get("dispositivo","")
    return {"camara":hashlib.sha256(camara.encode("utf-8")).hexdigest()[:20] if camara else "",
            "anio":meta.get("fecha","")[:4],"escena":escena}

def combinar(modelos,src,q,control):
    ini=time.monotonic()
    caras=[]
    meta={}
    puntos={}
    marcas=[]
    muestras=[]
    imagen=None
    dudas=False
    privada=False
    visto=0
    vector=None
    ocr=bool(q["ocr"] and modelos["ocr"])
    while True:
        # El catálogo solo recibe en este canal. Un cierre de su sentido de
        # envío interrumpe el muestreo sin conceder permiso para enviar señales.
        listos=select.select([src,control],[],[])[0]
        comprobar(control not in listos,"CERRADO")
        trama=recibir(src)
        if trama.get("error"):
            raise Fallo(trama["error"])
        if trama.get("fin"):
            break
        if trama["meta"].get("fallo"):
            dudas=True
            continue
        if not visto:
            meta=trama["meta"]
        if q["accion"]=="meta":
            continue
        w,h=trama["w"],trama["h"]
        comprobar(0<w<=q["lado"] and 0<h<=q["lado"] and len(trama["_bin"])==w*h*3)
        if q["accion"]=="vista":
            comprobar(recibir(src).get("fin"),"ANALISIS")
            return trama
        img=Image.frombytes("RGB",(w,h),bytes(trama.pop("_bin")))
        if q["accion"]=="buscar":
            # A private, visual-only RAM session. No OCR, face descriptors,
            # content labels, paths, EXIF or user query go through this path.
            comprobar(modelos["clip"] is not None and not modelos.get("swap"),"MODELO")
            marco=encuadre(img)
            v=modelos["clip"].imagen(marco)
            if marco is not img and q["lado"]>=1536:
                v=norma(v+modelos["clip"].imagen(img))
            comprobar(v.shape==(512,) and np.all(np.isfinite(v)) and abs(float(v@v)-1)<.01,"ANALISIS")
            instante=float(trama["meta"].get("instante",0))
            comprobar(0<=instante<=8640000 and visto<18,"ANALISIS")
            marcas.append(instante)
            muestras.append(v.astype("<f2").tobytes())
            dudas|=bool(trama["meta"].get("solo_previa") or trama["meta"].get("movimiento_pendiente"))
            visto+=1
            continue
        if q["accion"]=="estrato":
            comprobar(recibir(src).get("fin"),"ANALISIS")
            return estrato(img,meta)
        if q["accion"]=="rostros":
            comprobar(recibir(src).get("fin"),"ANALISIS")
            if modelos["detector"] is None:
                raise Fallo("MODELO")
            lienzo,cajas=detectar(modelos["detector"],img)
            if modelos["identidad"] is not None:
                for p,rect,pts in cajas:
                    if p>=.83 and min(rect[2:])>=28:
                        v=describir(modelos["identidad"],lienzo,pts)
                        caras.append([codificar(v),[round(float(a/640),5) for a in rect]])
            return {"caras":caras,"persona":bool(cajas)}
        resultado,vec,priv,ocr=puntuar(modelos,img,meta,ocr,q["lado"]>=1536)
        privada|=priv
        if not visto:
            imagen=img
            meta.update(calidad(img))
        if vec is not None:
            vector=vec if vector is None else vector+vec
        momento=round(trama["meta"].get("instante",0),3)
        marcas.append([momento,[k for k,z in resultado.items() if z[0]>=.6]])
        for k,r in resultado.items():
            puntos[k]=max(puntos.get(k,[0,0]),r)
        visto+=1
    if q["accion"]=="meta":
        return {"meta":meta}
    comprobar(visto>0,"ANALISIS")
    if q["accion"]=="buscar":
        return {"tiempos":marcas,"parcial":dudas,"_bin":b"".join(muestras)}
    # El muestreo temporal deja intervalos sin examinar. El conjunto queda protegido.
    if dudas:
        meta["muestras_omitidas"]=True
        if visto==1:
            meta["solo_previa"]=True
    parcial=bool(dudas or meta.get("solo_previa") or meta.get("movimiento_pendiente"))
    privada|=bool(parcial or q["tipo"]=="video" or meta.get("cuadros",1)>1 or meta.get("secuencia"))
    if privada:
        meta.pop("dh",None)
        caras=[]
    return dict(meta=meta,privado=bool(privada),ocr=ocr,caras=caras,parcial=parcial,
                estado="FALLO_IA" if modelos["clip"] is None else "OK",
                vector=codificar(norma(vector)) if vector is not None and not privada else "",
                puntos={k:v for k,v in puntos.items() if v[0]>=.15},
                momentos=marcas if visto>1 else [],seg=round(time.monotonic()-ini,4))

def clasificar(sock,fd,q,modelos,tubo=None):
    vigencia()
    comprobar(fcntl.fcntl(fd,fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDONLY)
    largo=q["accion"] in ("analizar","buscar")
    limitar_mb(max(1664,q["mb"]),150 if largo else 45)
    # Este hijo no conserva el descriptor durante OCR, comparación o inferencia.
    signal.signal(signal.SIGCHLD,signal.SIG_DFL)
    flujo,pid=hijo(decodificar.ejecutar,fd,q,conservar=(fd,))
    os.close(fd)
    signal.signal(signal.SIGALRM,signal.SIG_DFL)
    signal.alarm(300 if largo else 60)
    try:
        # Ninguna petición puede reactivar un OCR deshabilitado al arrancar.
        if modelos.get("swap"):
            q["ocr"]=False
        if tubo is not None:
            modelos["clip"]=gpu.Inferencia(modelos["clip"],tubo)
        res=combinar(modelos,flujo,q,sock)
        if largo:
            res["acelerado"]=tubo is not None and not modelos["clip"].error
        res["rss"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    except BaseException as e:
        detalle_prueba(e)
        res={"error":codigo(e) if isinstance(e,Fallo) else "ANALISIS"}
    finally:
        # The final frame is not proof that the decoder exited or released
        # the source fd. Reap it before any caller can treat this as complete.
        estado=terminar(flujo,pid)
    if estado!=0 and not res.get("error"):
        res={"error":"ANALISIS"}
    responder(sock,res)

def biblioteca():
    for m in list(sys.modules.values()):
        ruta=getattr(m,"__path__",None)
        if isinstance(ruta,list):
            ruta[:]=[x.removeprefix(CORE) for x in ruta]
    p="/lib/python3.13"
    sys.path[:]=["/app",p,p+"/lib-dynload",p+"/site-packages"]
    os.environ["LIBHEIF_PLUGIN_PATH"]="/lib/heif"
    os.environ["PFSORTER_MODELOS"]="/modelos"
    os.environ["PFSORTER_NATIVE"]="/lib"

def probar_vision(sock,modelo):
    """Control numérico acotado antes de procesar medios, sin acceso a la colección."""
    vigencia()
    limitar_mb(1664,30)
    v=modelo.imagen(Image.new("RGB",(224,224),"red"))
    comprobar(v.shape==(512,) and np.all(np.isfinite(v)) and abs(float(v@v)-1)<1.e-3,"MODELO")
    enviar(sock,{"validado":True})

def servidor(sock,fd_modelos,swap,tarjetas=()):
    acelerador=gpu.Gestor(tarjetas,fd_modelos)
    if recinto.FLATPAK:
        recinto.modelos(fd_modelos)
    else:
        if fd_modelos is not None:
            os.fchdir(fd_modelos)
            os.unshare(os.CLONE_NEWNS)
            with cerrar(os.open(".",RUTA|os.O_DIRECTORY)) as fd:
                comprobar(identidad(os.fstat(fd))==identidad(os.fstat(fd_modelos)),"CAMBIO")
                comprobar(B.enlazar_ro(fd,os.fsencode(CORE+"/modelos"),0)==0)
            os.close(fd_modelos)
        encerrar(CORE)
        biblioteca()
    proteger()
    from PIL import PngImagePlugin,JpegImagePlugin,TiffImagePlugin,GifImagePlugin,BmpImagePlugin,WebPImagePlugin,MpoImagePlugin
    signal.signal(signal.SIGCHLD,signal.SIG_IGN)
    disponibles=catalogo_modelos()
    preparados=dict(clip=None,detector=None,identidad=None,anclas=None,
                    ocr=disponibles["spa.traineddata"] and disponibles["eng.traineddata"],swap=swap)
    enviar(sock,{"modelos":disponibles,"ocr":preparados["ocr"] and not swap,"acelerador":acelerador.estado})
    def responder_solicitud(q):
        vigencia()
        if q["op"]=="fin":
            return {}
        if q["op"]=="cargar":
            if disponibles["clip.f16"] and preparados["clip"] is None:
                try:
                    preparados["clip"]=Clip()
                    with open((CORE if recinto.FLATPAK else "")+"/app/anclas.f32","rb") as f:
                        preparados["anclas"]=cargar_anclas(f)
                    # El servidor no ejecuta la primera inferencia sin límite.
                    # Si el hijo expira no se admiten resultados de ese motor.
                    prueba,pid_prueba=hijo(probar_vision,preparados["clip"])
                    try:
                        comprobar(recibir(prueba)=={"validado":True},"MODELO")
                    finally:
                        terminar(prueba,pid_prueba)
                except BaseException as e:
                    detalle_prueba(e)
                    preparados["clip"]=None
                    preparados["anclas"]=None
            if q.get("caras"):
                for k,nom in (("detector","yunet.onnx"),("identidad","sface.onnx")):
                    if preparados[k] is None and disponibles[nom]:
                        try:
                            preparados[k]=Red(nom)
                        except BaseException as e:
                            detalle_prueba(e)
            preparados["gpu"]=q.get("gpu",False)
            if preparados["gpu"]:
                acelerador.activar(preparados["clip"])
            return {"clip":preparados["clip"] is not None,"ocr":preparados["ocr"] and not swap,
                    "caras":bool(q.get("caras")) and preparados["detector"] is not None and preparados["identidad"] is not None,
                    "acelerador":acelerador.estado if preparados["gpu"] else "CPU",
                    "vram":acelerador.memoria,
                    "rss":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        if q["op"]=="consulta_visual":
            comprobar(set(q)=={"op"} and not swap,"RAM_NO_SEGURA")
            comprobar(disponibles["clip.f16"] and disponibles["bpe.gz"] and preparados["clip"] is not None,"MODELO")
            canal_texto,_=hijo(codificar_consulta,preparados["anclas"])
            return {"_fd":canal_texto.detach()}
        comprobar(q["op"]=="medio")
        fd=q["_fd"]
        comprobar(q["accion"] in ("analizar","vista","meta","rostros","estrato","buscar"))
        if q["accion"]=="buscar":
            comprobar(not swap and q["ocr"] is False and q["caras"] is False,"RAM_NO_SEGURA")
        comprobar(q["mb"] in [v["mb"] for v in PERFILES.values()] and
                  0<=q["muestras"]<=12 and 0<=q["refinar"]<=6)
        if q["accion"]=="analizar" and q["ocr"] and preparados["ocr"] and not swap and "lectores" not in preparados:
            # Verified models only. No image has reached this process, and no
            # job writes back to it. A failure keeps the per-job start.
            preparados["lectores"]={}
            try:
                preparados["lectores"]={k:iniciar_lector(k) for k in ("spa","eng")}
            except Exception as e:
                detalle_prueba(e)
        tubo=acelerador.canal() if q["accion"] in ("analizar","buscar") and preparados.get("gpu") else None
        try:
            trabajo,_=hijo(clasificar,fd,q,preparados,tubo,conservar=[fd,tubo])
        except OSError as e:
            # Only a failed fork gets here. The catalog retries with fewer jobs.
            raise Fallo("OCUPADO" if e.errno in (errno.EAGAIN,errno.ENOMEM) else codigo(e)) from None
        finally:
            if tubo:
                tubo.close()
        return {"_fd":trabajo.detach()}
    try:
        atender(sock,responder_solicitud)
    finally:
        acelerador.cerrar()
