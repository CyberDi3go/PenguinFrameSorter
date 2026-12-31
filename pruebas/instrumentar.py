"""Solo el empaquetador de ensayos utiliza estas inserciones. El producto no las contiene."""
from pathlib import Path
import sys
def agregar(raiz):
    def cambiar(modulo,antes,despues):
        archivo=raiz/(modulo+".py")
        texto=archivo.read_text()
        assert texto.count(antes)==1,(modulo,antes)
        archivo.write_text(texto.replace(antes,despues))
    cambiar("inicio","from control import ejecutar",'''if os.environ.get("PFSORTER_QA"):
    import inspector
    sys.excepthook=lambda t,e,b:inspector.incidencia(e)
    import integracion
    if integracion.iniciar():
        sys.exit(0)
from control import ejecutar''')
    cambiar("base","    inicio=3\n","    inicio=4\n")
    cambiar("base","def detalle_prueba(e):\n","def detalle_prueba(e):\n    __import__('inspector').incidencia(e)\n")
    cambiar("control","def gui(sock,autoridad,fallo,ajustes=None):",'''def gui(sock,autoridad,fallo):
    if os.environ.get("PFSORTER_QA","").startswith("gui_rotura_"):
        # Obligar al supervisor a contestar por un canal que ya no recibe.
        sock.shutdown(socket.SHUT_RD)
        enviar(sock,{"op":"inicio"})
        os._exit(79)
    if os.environ.get("PFSORTER_QA") and not os.environ.get("PFSORTER_QA","").startswith("gui_"):
        import integracion
        comprobar(not fallo)
        proteger()
        integracion.gui(sock)
        return''')
    cambiar("control","        retorno_interrumpido=True\n",
            '        retorno_interrumpido=True\n        os.write(3,b"RUPTURA_CONFIRMADA\\n")\n')
    cambiar("control",'''    comprobar(bool(os.environ.get("DISPLAY")),"PROTECCION")
    os.environ["QT_QPA_PLATFORM"]="xcb"''','''    if os.environ.get("PFSORTER_QA","").startswith("gui_"):
        os.environ["QT_QPA_PLATFORM"]="offscreen"
    else:
        comprobar(bool(os.environ.get("DISPLAY")),"PROTECCION")
        os.environ["QT_QPA_PLATFORM"]="xcb"''')
    cambiar("interfaz","        detalle_prueba(e)\n","        detalle_prueba(e)\n        app.exit(104)\n        return\n")
    cambiar("interfaz","    w.show()\n",'''    if os.environ.get("PFSORTER_QA","").startswith("gui_fallo_"):
        os._exit(79)
    w.show()
    if os.environ.get("PFSORTER_QA","").startswith("gui_"):
        import interfaz_qa
        interfaz_qa.prueba(w,app)
''')
    cambiar("privacidad","        indicio=bool(PRIVADOS.search(s))",
        """        __import__('inspector').reconocido(s)
        indicio=bool(PRIVADOS.search(s))
        if indicio and idioma=='eng' and os.environ.get('PFSORTER_QA','').startswith('documentos_en__'):
            os.write(3,b'INDICIO_INGLES\\n')""")
    cambiar("privacidad","        return n!=0",
        "        if n>0 and os.environ.get('PFSORTER_QA','').startswith('codigos__'):\n            os.write(3,b'CODIGO_DETECTADO\\n')\n        return n!=0")
    cambiar("decodificar",'    im,meta=obtener(fd,q,t,op=="meta")','''    if q["tipo"]=="video" and os.environ.get("PFSORTER_QA","").startswith("detencion__"):
        os.write(3,b"LECTOR_ACTIVO\\n")
        time.sleep(2.4)
    im,meta=obtener(fd,q,t,op=="meta")''')
    # Exercise delayed and failed process exit *after* the final IPC frame.
    # Neither a decoder that is still running nor one that died abnormally
    # should be reported as a successful completed preview.
    cambiar("decodificar",'        enviar(sock,{"fin":True})','''        enviar(sock,{"fin":True})
        if q["accion"]=="vista":
            prueba=os.environ.get("PFSORTER_QA","")
            if prueba.startswith(("cambia_vista__","cambia_muestra__")):
                time.sleep(.65)
                os.write(3,b"DECODIFICACION_EN_CIERRE\\n")
            elif prueba.startswith("cierre_medio__"):
                os.write(3,b"FALLO_DESPUES_DE_FIN\\n")
                os._exit(47)''')
    # Solo indicadores binarios para los ensayos de imágenes fijadas.
    # No extraer cadenas, recuentos de caracteres, píxeles, nombres ni vectores.
    cambiar("medios","    return etiquetas,vector,privado,usar_ocr",'''    if os.environ.get("PFSORTER_QA","").startswith(("escenas__","aves__","equipos__","visibles__","fauna_ajuste__","fauna_reserva__","programas_ajuste__","programas_reserva__","monitores_ajuste__","monitores_reserva__","juegos_reserva__","cotidianas_ajuste__","cotidianas_reserva__")):
        factores=(not usar_ocr,sensible,legible,extenso,etiquetas.get(11,[0])[0]>=.28,
                  etiquetas.get(7,[0])[0]>=.42,etiquetas.get(4,[0])[0]>=.55,
                  etiquetas.get(4,[0,0])[1]==9,meta.get("movimiento"),meta.get("solo_previa"),privado)
        os.write(3,b"FACTORES "+bytes(48+int(bool(z)) for z in factores)+b"\\n")
    return etiquetas,vector,privado,usar_ocr''')
    cambiar("medios","        estado=terminar(flujo,pid)",'''        estado=terminar(flujo,pid)
        if q["tipo"]=="video" and os.environ.get("PFSORTER_QA","").startswith("detencion__"):
            os.write(3,b"LECTOR_FINALIZADO\\n")''')
    cambiar("medios","    limitar_mb(1664,30)",'''    limitar_mb(1664,30)
    if os.environ.get("PFSORTER_QA","").startswith("demora__"):
        os.write(3,b"CONTROL_INICIADO\\n")
        time.sleep(150)
        os.write(3,b"EXPIRACION_FALLIDA\\n")''')
    marcas=[
        ("control","        comprobar(not B.sin_conexiones() and not B.solo_lectura())","selector",""),
        ("control","    encerrar(CORE+\"/vacio\")","asignador",""),
        ("control","    proteger(lectura=False)","menu",""),
        ("control","        proteger()","interfaz-ipc",""),
        ("interfaz","    app.setStyle(\"Fusion\")","interfaz-qt",""),
        ("almacen","    proteger(lectura=False)","catalogo",""),
        ("motor","        proteger()\n        candado=None","catalogo-ram",""),
        ("rutas","    proteger()\n    bloqueadas=set(exclusiones)","lector",""),
        ("rutas","    proteger()\n    with cerrar(os.open(\"/\",DIR)) as fd:","navegacion",""),
        ("inventario",'        with cerrar(self.ruta_fd(r)) as fd:\n            if aux:',"catalogo-fd","fd"),
        ("medios","    proteger()","modelos",""),
        ("medios","    limitar_mb(1664,30)","validacion",""),
        ("gpu","    control=v.inferir(patron())","gpu",""),
        ("medios","    os.close(fd)","clasificador",""),
        ("decodificar",'    comprobar(64<=q["lado"]<=2400 and 0<=q.get("t",0)<=8640000,"LIMITE")',"decodificador","fd"),
        ("medios","    limitar_mb(2048,45)","consulta-visual",""),
        ("privacidad",'    gris=im.convert("L")',"ocr",""),
        ("exportar","    comprobar(not B.sin_atributos())","exportador",""),
        ("exportar",'        src=q["_fd"]',"exportador-fd","src"),
    ]
    for archivo,fragmento,rol,descriptor in marcas:
        p=raiz/(archivo+".py")
        texto=p.read_text()
        assert texto.count(fragmento)==1,rol
        ancla=fragmento.partition("\n")[0]
        margen=ancla[:len(ancla)-len(ancla.lstrip())]
        if ancla.endswith(":"):
            margen+="    "
        if descriptor:
            descriptor=","+descriptor
        sustitucion=ancla+"\n"+margen+"__import__('inspector').sonda('"+rol+"'"+descriptor+")"
        p.write_text(texto.replace(fragmento,fragmento.replace(ancla,sustitucion,1)))
    for fichero,lugar,clave in [
            ("planes",'            self.avance["bytes"]+=q["bytes"]',"f_verificada"),
            ("exportar","                escribir(f,b)","f_parcial"),
            ("exportar","            publicar(d,temp,n)","f_publicada")]:
        p=raiz/(fichero+".py")
        t=p.read_text()
        assert t.count(lugar)==1
        sangria=lugar[:len(lugar)-len(lugar.lstrip())]
        p.write_text(t.replace(lugar,lugar+"\n"+sangria+"__import__('inspector').interrumpir('"+clave+"')"))
    for p in raiz.glob("*.py"):
        compile(p.read_text(),p.name,"exec")
if __name__=="__main__":
    agregar(Path(sys.argv[1]))
