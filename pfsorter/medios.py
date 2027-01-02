"""Servidor de inferencia. Tras el sello solo ve código, modelos y canales anónimos."""
import os
import signal
import time
import math
import resource
import select
import base64
import hashlib
from PIL import Image
from base import *
from conceptos import PERFILES,REDES,BUSQUEDA,POTENCIAS,SEGUNDAS
from clasificador import ACEPTA,Clasificador,dibujo_prueba,indicio,parte
from vision import Codificador,Frases,Red,np,norma,describir,detectar,catalogo_modelos
from privacidad import iniciar_lector,revisar
from frases import interpretar,pareja
import decodificar
import asistente
import conversar
import grafica

# El asistente trabaja solo y con pausas. Un hilo por núcleo físico.
_CPU=len(os.sched_getaffinity(0))
HILOS=max(1,min(16,_CPU if _CPU<=4 else _CPU//2))

# Un vector de norma 1 en números de 8 bits. Ningún componente llega al tope.
ESCALA=230

# Partes a partir de las que el contenido se protege aunque el tema sea poco claro.
PAPEL,PANTALLA,DELICADO=.30,.45,.25

def cargar_matriz(modelo):
    """Matriz de temas del modelo, dentro del código verificado de la aplicación."""
    dim=REDES[modelo]["dim"]
    with open((CORE if recinto.FLATPAK else "")+"/app/temas-"+modelo+".f16","rb") as f:
        datos=f.read(1<<22)
    return Clasificador(datos,dim)

def calidad(im):
    g=im.convert("L").resize((192,192),Image.Resampling.BILINEAR)
    x=np.asarray(g,dtype="f")
    lap=4*x[1:-1,1:-1]-x[1:-1,:-2]-x[1:-1,2:]-x[:-2,1:-1]-x[2:,1:-1]
    a=np.asarray(g.resize((9,8),Image.Resampling.LANCZOS))
    dh=np.packbits(a[:,1:]>a[:,:-1]).tobytes().hex()
    return dict(luz=round(float(x.mean()),2),nitidez=round(float(lap.var()),2),dh=dh)

def codificar(v):
    return base64.b64encode(np.asarray(v,dtype="<f2").tobytes()).decode("ascii")

def codificar_consulta(sock,temas):
    """One bounded child, no media fd. Send its result over this socket only."""
    vigencia()
    limitar_mb(8192,90)
    q=recibir(sock)
    comprobar(set(q)=={"frase"},"FRASE")
    frase=q.pop("frase")
    tipo=interpretar(frase)[1]
    red=Frases("preciso")
    # Keep both the plain concept and a photographic context. Do not silently
    # discard the tail of a long phrase. Scores are similarities, not odds.
    def leer(que,foto="una foto de "):
        return norma(red.vector(que)+red.vector(foto+que))
    dos,escala=pareja(frase),1.
    if dos is None:
        v=leer(asistente.sin_relleno(frase) or frase)
    else:
        es,en,tal_cual=dos
        v=norma(leer(es)+leer(en,"a photo of "))
        if not tal_cual:
            v=norma(v+leer(asistente.sin_relleno(frase) or frase))
        # Con dos nombres el parecido sube. Así los cortes siguen diciendo lo mismo.
        escala=.85 if tal_cual else .94
    # Subtract a fraction of each image's usual agreement with the fixed
    # topic phrases. By linearity this needs only one dot product per
    # sample, including when a second query reuses RAM-only descriptors.
    enviar(sock,{"tipo":tipo},bloque=((v-.90*temas.fondo)*escala).astype("<f4").tobytes())

def puntuar(modelos,im,usar_ocr,clave=None,vistas=None,peso=1.):
    """Un fotograma: reparto entre temas, vector, privacidad y señal de documento."""
    privado=not usar_ocr or modelos["red"] is None
    sensible,legible=False,False
    if usar_ocr:
        try:
            sensible,legible,_=revisar(im,modelos.get("lectores"),clave,vistas)
            privado|=sensible or legible
        except BaseException as e:
            detalle_prueba(e)
            privado=True
            usar_ocr=False
    if modelos["red"] is None:
        return None,None,True,usar_ocr,sensible
    vector=modelos["red"].imagen(im)
    p,delicado=modelos["temas"].reparto(vector)
    p=modelos["temas"].apoyar(p,peso)
    if parte(p,7,272,273)>=PAPEL or parte(p,4)>=PANTALLA or delicado>=DELICADO:
        privado=True
    return p,vector,privado,usar_ocr,sensible or delicado>=.5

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
    repartos=[]
    sensibles=0
    marcas=[]
    muestras=[]
    vistas=set()
    clave=bytes.fromhex(q["clave"]) if q.get("clave") else None
    dudas=False
    privada=False
    visto=0
    peso=1.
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
            exacto=bool(meta.pop("exacto",False))
            # Solo en fotos. Cualquier cámara graba vídeo a la medida de una pantalla.
            peso=indicio(meta,exacto) if q.get("tipo")=="foto" and meta.get("cuadros",1)==1 else 1.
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
            comprobar(modelos["red"] is not None and not modelos.get("swap"),"MODELO")
            v=modelos["red"].imagen(img)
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
            cajas=detectar(modelos["detector"],img)
            if modelos["identidad"] is not None:
                for p,rect,pts in cajas:
                    if p>=.83 and min(rect[2:])>=28:
                        v=describir(modelos["identidad"],img,pts)
                        caras.append([codificar(v),[round(float(a/640),5) for a in rect]])
            return {"caras":caras,"persona":bool(cajas)}
        p,vec,priv,ocr,delicado=puntuar(modelos,img,ocr,clave,vistas,peso)
        privada|=priv
        sensibles+=delicado
        if not visto:
            meta.update(calidad(img))
        momento=round(trama["meta"].get("instante",0),3)
        temas=[]
        if p is not None:
            repartos.append(p)
            vector=vec if vector is None else vector+vec
            muestras.append(np.rint(norma(vec)*ESCALA).clip(-127,127).astype("i1").tobytes())
            k,valor=modelos["temas"].decidir(p)
            temas=[k]*(valor>=ACEPTA)
        marcas.append([momento,temas])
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
    puntos,cerca,reparto={},[],[]
    if repartos:
        # Un vídeo cuenta entero: manda lo que aparece en la mayor parte.
        media=np.mean(repartos,axis=0)
        k,valor=modelos["temas"].decidir(media)
        puntos[k]=[valor,1]
        cerca=modelos["temas"].cerca(media,k)
        reparto=modelos["temas"].principales(media)
    if sensibles:
        puntos[11]=[.95,3]
    privada|=bool(parcial or meta.get("movimiento") or meta.get("solo_previa") or q["tipo"]=="video" or meta.get("cuadros",1)>1 or meta.get("secuencia"))
    if privada:
        meta.pop("dh",None)
        caras=[]
    return dict(meta=meta,privado=bool(privada),ocr=ocr,caras=caras,parcial=parcial,
                estado="FALLO_IA" if modelos["red"] is None else "OK",
                vector=codificar(norma(vector)) if vector is not None and not privada else "",
                # El archivo mide justo lo que una pantalla y no lo firma una cámara.
                puntos=puntos,cerca=cerca,reparto=reparto,pantalla=peso>1,
                # Para buscar después: un vector por fotograma y las huellas de las palabras.
                busca=dict(v=base64.b64encode(b"".join(muestras)).decode("ascii"),
                           p=base64.b64encode(np.array(sorted(vistas)[:2400],dtype="<u4").tobytes()).decode("ascii")),
                momentos=marcas if visto>1 else [],seg=round(time.monotonic()-ini,4))

def clasificar(sock,fd,q,modelos,tarjeta=None):
    vigencia()
    comprobar(fcntl.fcntl(fd,fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDONLY)
    largo=q["accion"] in ("analizar","buscar")
    # El límite cuenta también los pesos compartidos con el proceso padre.
    limitar_mb(max(1664,q["mb"])+modelos["peso"]*2,900 if largo else 45)
    # Este hijo no conserva el descriptor durante OCR, comparación o inferencia.
    signal.signal(signal.SIGCHLD,signal.SIG_DFL)
    flujo,pid=hijo(decodificar.ejecutar,fd,q,modelos["peso"],conservar=(fd,))
    os.close(fd)
    signal.signal(signal.SIGALRM,signal.SIG_DFL)
    signal.alarm(1800 if largo else 60)
    try:
        # Ninguna petición puede reactivar un OCR deshabilitado al arrancar.
        if modelos.get("swap"):
            q["ocr"]=False
        if tarjeta is not None:
            modelos=dict(modelos,red=grafica.Ayuda(modelos["red"],tarjeta))
        res=combinar(modelos,flujo,q,sock)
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

def probar_vision(sock,modelo,temas):
    """Control numérico acotado antes de procesar medios, sin acceso a la colección."""
    vigencia()
    limitar_mb(1664+modelo.red["mb"]*3,60)
    v=modelo.imagen(Image.fromarray(dibujo_prueba()))
    comprobar(float(v@temas.patron)>=.999,"MODELO")
    enviar(sock,{"validado":True})

def servidor(sock,fd_modelos,swap,motores=()):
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
    preparados=dict(red=None,temas=None,modelo="",peso=0,detector=None,identidad=None,
                    ocr=disponibles["spa.traineddata"] and disponibles["eng.traineddata"],swap=swap)
    enviar(sock,{"modelos":disponibles,"ocr":preparados["ocr"] and not swap})
    reparto=grafica.Reparto(motores[:grafica.CLASIFICAN])
    repasos=list(motores[grafica.CLASIFICAN:])
    def responder_solicitud(q):
        vigencia()
        if q["op"]=="fin":
            return {}
        if q["op"]=="cargar":
            modelo=q["modelo"]
            comprobar(modelo in REDES,"MODELO")
            if disponibles[modelo+".onnx"] and preparados["modelo"]!=modelo:
                reparto.cerrar()
                preparados.update(red=None,temas=None,modelo="",peso=0)
                try:
                    red=Codificador(modelo)
                    temas=cargar_matriz(modelo)
                    # El servidor no ejecuta la primera inferencia sin límite.
                    # Si el hijo expira no se admiten resultados de ese motor.
                    prueba,pid_prueba=hijo(probar_vision,red,temas)
                    try:
                        comprobar(recibir(prueba)=={"validado":True},"MODELO")
                    finally:
                        terminar(prueba,pid_prueba)
                    preparados.update(red=red,temas=temas,modelo=modelo,peso=red.red["mb"]*3//2)
                except BaseException as e:
                    detalle_prueba(e)
            # La tarjeta se prepara aparte. Mientras tanto sigue el procesador.
            if q.get("grafica") is not True:
                reparto.cerrar()
            elif preparados["red"] is not None and reparto.canal is None:
                reparto.empezar(preparados["red"],preparados["temas"])
            if q.get("caras"):
                for k,nom in (("detector","yunet.onnx"),("identidad","sface.onnx")):
                    if preparados[k] is None and disponibles[nom]:
                        try:
                            preparados[k]=Red(nom)
                        except BaseException as e:
                            detalle_prueba(e)
            return {"clip":preparados["red"] is not None,"ocr":preparados["ocr"] and not swap,
                    "caras":bool(q.get("caras")) and preparados["detector"] is not None and preparados["identidad"] is not None,
                    "rss":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        if q["op"]=="consulta_visual":
            # La búsqueda de una sesión en memoria exige que nada pueda pasar al
            # disco. La de la biblioteca ya trabaja con un catálogo guardado.
            biblioteca=q.get("biblioteca") is True
            comprobar(q.keys()<={"op","biblioteca"} and (biblioteca or not swap),"RAM_NO_SEGURA")
            comprobar(all(disponibles[k] for k in BUSQUEDA),"MODELO")
            canal_texto,_=hijo(codificar_consulta,preparados["temas"] or cargar_matriz("preciso"))
            return {"_fd":canal_texto.detach()}
        if q["op"]=="charla":
            comprobar(set(q)=={"op","propio"} and all(disponibles[k] for k in SEGUNDAS[q["propio"]]),"MODELO")
            canal_charla,_=hijo(conversar.conversar,HILOS,preparados["peso"],q["propio"])
            return {"_fd":canal_charla.detach()}
        if q["op"]=="repaso":
            comprobar(set(q)=={"op","grafica","potencia","propio"} and
                      all(disponibles[k] for m in (q["propio"],*POTENCIAS[q["potencia"]]) for k in SEGUNDAS[m]),"MODELO")
            usados=[repasos.pop(0) for _ in repasos[:3]] if q["grafica"] is True else []
            canal_repaso,_=hijo(conversar.repasar,HILOS,preparados["peso"],q["potencia"],q["propio"],usados,conservar=usados)
            for s in usados:
                s.close()
            return {"_fd":canal_repaso.detach()}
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
        tarjeta=reparto.conectar() if q["accion"] in ("analizar","buscar") else None
        try:
            trabajo,_=hijo(clasificar,fd,q,preparados,tarjeta,conservar=[fd,tarjeta])
        except OSError as e:
            # Only a failed fork gets here. The catalog retries with fewer jobs.
            raise Fallo("OCUPADO" if e.errno in (errno.EAGAIN,errno.ENOMEM) else codigo(e)) from None
        finally:
            if tarjeta is not None:
                tarjeta.close()
        return dict(reparto.estado,_fd=trabajo.detach())
    atender(sock,responder_solicitud)
