#!/usr/bin/python3
"""Coteja evidencias ya revisadas con el informe. No abre la aplicación.

Check numeric consistency of a release report. This does not authenticate
the files or prove that a claim applies outside the specific test lab.
"""
import ast
import re
import sys
from pathlib import Path

base=Path(__file__).resolve().parents[1]
if not __debug__ or Path.cwd()!=base or len(sys.argv)!=1:
    raise SystemExit("Ejecuta sin argumentos desde la raíz de fuentes, sin -O")
sys.path.insert(0,str(base/"util"))
from kit import archivos,permitidas
from revisar_git import revisar_texto
from mediciones import comprobar as cotejar_clasificacion
from busqueda_medidas import comprobar as cotejar_busqueda


def enlaces():
    """Check only the local link and heading syntax used by these manuals."""
    import os
    rutas={p.relative_to(base) for p in archivos()}
    docs={p:p.read_text("utf-8") for p in rutas if p.suffix==".md"}
    anclas={p:set() for p in docs}
    for p,t in docs.items():
        for fila in re.findall(r"^#{1,6} (.*)$",t,re.M):
            nombre=re.sub(r"[^\w -]","",fila.strip().lower()).replace(" ","-")
            j=0
            unico=nombre
            while unico in anclas[p]:
                j+=1
                unico=nombre+"-"+str(j)
            anclas[p].add(unico)
    internos=secciones=0
    directorios={d for p in rutas for d in p.parents}
    for p,t in docs.items():
        for a in re.findall(r"\]\(([^) <>]+)\)",t):
            if a.startswith("https://"):
                continue
            rel,_,fragmento=a.partition("#")
            destino=Path(os.path.normpath(p.parent/rel)) if rel else p
            assert destino in rutas or destino in directorios,(p,a)
            internos+=1
            if fragmento:
                assert fragmento in anclas.get(destino,set()),(p,a)
                secciones+=1
    from manuales import manuales,ENLACE
    guias=dict(manuales(base))
    refs=0
    assert len(guias)==16
    for nombre,contenido in guias.items():
        for _,url in ENLACE.findall(contenido):
            if url.startswith("https://"):
                continue
            doc,_,seccion=url.partition("#")
            assert (doc or nombre) in guias,(nombre,url)
            assert not seccion or seccion in anclas[Path("manual")/(doc or nombre)],(nombre,url)
            refs+=1
    print(len(guias),"guías de uso y",refs,"enlaces internos sin salir del directorio.")
    print(len(docs),"documentos cotejados con el inventario.",internos,
          "enlaces internos,",secciones,"a secciones. Sin consultar Internet.")


def cargar():
    nombres=[p for p in permitidas() if p.startswith("pruebas/evidencia/")]
    assert len(set(nombres))==len(nombres) and len(nombres)>=80
    datos={}
    for p in archivos():
        if str(p.relative_to(base)) not in nombres:
            continue
        assert p.stat().st_size<=512*1024
        texto=p.read_text("utf-8")
        assert texto.strip() and "\0" not in texto and "Traceback (most recent call last)" not in texto,p.name
        revisar_texto(texto.encode("utf-8"))
        datos[p.stem]=texto
    assert len(datos)==len(nombres)
    informe=(base/"manual/RESULTADOS.md").read_text("utf-8")
    en=(base/"manual/RESULTS.md").read_text("utf-8")
    for nombre in re.findall(r"[\x60]([a-z0-9_-]+)\.txt[\x60]",informe+"\n"+en):
        assert nombre in datos,nombre
    n=re.findall(r"^(\d+) páginas cotejadas con la consulta completa\.",datos["consultas"],re.M)
    assert len(n)==1
    paginas=f"{int(n[0]):,}"
    assert (paginas.replace(",",".")+" páginas cotejadas") in informe
    assert (paginas+" pages matched") in en
    return datos,informe


def filas(informe,titulo):
    tabla=informe.split(titulo,1)[1].split("\n\n",1)[0].splitlines()
    return [[c.strip() for c in f.strip("|").split("|")] for f in tabla if f.startswith("| ") and not f.startswith("| -")]


def porcentaje(valor):
    return "—" if valor is None else f"{valor:g}".replace(".",",")+" %"


def contrastar_idiomas(informe):
    """Check that the independent English write-up retains the same figures."""
    ingles=(base/"manual/RESULTS.md").read_text("utf-8")
    for es,en,n in (("Categoría | VP |","Topic | TP |",14),
                    ("Categoría externa |","External category |",6),
                    ("Presentación | Aciertos","Input | Correct |",5),
                    ("Lote y versión |","Set and version |",8)):
        def tabla(t,k):
            titulo,=re.findall(r"^\| "+re.escape(k)+r".*$",t,re.M)
            return [r[1:] for r in filas(t,"\n"+titulo+"\n")]
        original=tabla(informe,es)
        traducida=tabla(ingles,en)
        assert len(original)==len(traducida)==n
        assert original==[[v.replace(".",",") for v in f] for f in traducida],es


def dibujos(datos,informe):
    tabla=filas(informe,"| Categoría | VP | FP | FN | Precisión | Exhaustividad | Pendientes |")
    assert len(tabla)==14
    revisadas=set()
    for linea in datos["reserva"].splitlines():
        if not linea.startswith(("['etiqueta', ","['sin datos de identidad', ")):
            continue
        assert len(linea)<120 and re.fullmatch(r"\['[a-z ]+', [0-9., None]+\]",linea)
        _,k,*d=ast.literal_eval(linea)
        assert k not in revisadas and k in range(1,15)
        revisadas.add(k)
        if k in (2,3):
            assert not d and tabla[k-1][1:]==["—"]*6
            continue
        n,v,f,o,p,r,u=d
        assert n==16 and min(v,f,o)>=0 and v+f+o<=n
        assert p==(round(100*v/(v+f),1) if v+f else None)
        assert r==(round(100*v/(v+o),1) if v+o else None)
        assert u in [round(100*i/n,1) for i in range(n+1)]
        assert tabla[k-1][1:]==[str(v),str(f),str(o),porcentaje(p),porcentaje(r),porcentaje(u)],k
    assert len(revisadas)==14
    originales=[sum(int(f[i]) for f in tabla if f[i]!="—") for i in (1,2,3)]
    seccion=informe.split("### Cambios de encuadre",1)[1].split("### Capturas",1)[0]
    totales=[[int(x) for x in v] for v in re.findall(r"^\| [^|\n]+ \| (\d+) \| (\d+) \| (\d+) \|$",seccion,re.M)]
    assert len(totales)==5 and totales[0]==originales
    lotes=datos["variantes"].split("Variante ")[1:]
    assert len(lotes)==4 and "VARIANTES_OK" in lotes[-1]
    for lote,esperados in zip(lotes,totales[1:],strict=True):
        obs=re.findall(r"^(\d+) (\d+) (\d+) (\d+) [0-9.]+$",lote,re.M)
        assert sorted(int(c[0]) for c in obs)==[1,*range(4,15)]
        assert [sum(int(c[i]) for c in obs) for i in (1,2,3)]==esperados
    print("G · 14 categorías, cuatro presentaciones adicionales y totales cotejados.")


def escenas(datos,informe):
    t=datos["escenas"]
    assert "ESCENAS_OK · 12/12" in t
    protegidas,=re.findall(r"^\['escenas', 12, 'privadas', ([0-9]{1,2}), 'identidades', 0\]$",t,re.M)
    assert int(protegidas)<=12 and f"Se protegieron {protegidas} de las 12 entradas" in informe
    assert "Totales 0 0 11 2 2 2 0 0 0 0 12" in t.splitlines()
    assert "['personas', 5, 2, 2]" in t.splitlines()
    cab="| Categoría externa | Positivos | VP | FP | FN | Precisión | Exhaustividad | Pendientes |"
    tabla=filas(informe,cab)
    esperadas={1:("Personas",2),7:("Documentos y apuntes",1),10:("Comida y bebida",1),
               12:("Perro",2),13:("Loro",0),14:("Otras aves",1)}
    lotes=re.findall(r"^\['clase', (\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\]$",t,re.M)
    assert len(lotes)==len(tabla)==len(esperadas)
    vistos=set()
    def tasa(n,d):
        return porcentaje(round(100*n/d,1) if d else None)
    for entrada in lotes:
        k,pos,vp,fp,fn,dudas=map(int,entrada)
        nombre,n=esperadas[k]
        assert k not in vistos and pos==n==vp+fn and pos+fp<=12 and dudas+vp+fp<=12
        vistos.add(k)
        assert [nombre,*map(str,(pos,vp,fp,fn)),tasa(vp,vp+fp),tasa(vp,pos),tasa(dudas,12)] in tabla
    print("G · Seis categorías predefinidas contrastadas en las doce imágenes externas.")


def paneles(datos,informe):
    tabla=filas(informe,"| Lote y versión | VP de captura | FP | FN | Precisión | Exhaustividad | Candidatas sin confirmar |")
    etiquetas=("ajuste","pequenas-anterior","pequenas-piloto","pequenas","anterior","piloto","reserva","nuevo")
    for fila,nombre in zip(tabla,etiquetas,strict=True):
        texto=datos["panel-"+nombre]
        assert "SUPERFICIES_OK" in texto
        grupos={}
        for clase,priv,captura,equipo in re.findall(
                r"^(\w+) 6 protegidas ([0-6]) como captura ([0-6]) como equipo ([0-6])$",texto,re.M):
            assert clase not in grupos
            grupos[clase]=(int(priv),int(captura),int(equipo))
        assert set(grupos)=={"captura","monitor","otra","recorte"}
        for k,tipo in enumerate(("captura","monitor"),1):
            verdad=("captura","recorte") if k==1 else ("monitor",)
            v=sum(grupos[t][k] for t in verdad)
            f=sum(x[k] for t,x in grupos.items() if t not in verdad)
            o=len(verdad)*6-v
            p=round(100*v/(v+f),2) if v+f else None
            r=round(100*v/(v+o),2)
            marca=tipo+" VP "+str(v)+" FP "+str(f)+" FN "+str(o)+" precisión "
            m=re.search(r"^"+re.escape(marca)+r"(.+) exhaustividad ([0-9.]+) pendientes (\d+) de 24 ([0-9.]+) %$",texto,re.M)
            assert m and m[1]==(str(p) if p is not None else "sin positivos") and float(m[2])==r
            dudas=int(m[3])
            assert 0<=dudas<=24-v-f and float(m[4])==round(100*dudas/24,2)
            if k==1:
                assert fila[1:]==[str(v),str(f),str(o),porcentaje(round(p,1)),porcentaje(round(r,1)),str(dudas)+"/24"],nombre
    print("G · Ocho lotes cotejados con sus cuatro grupos, incluidas las versiones descartadas.")


def recursos(datos,informe):
    from tablas import tabla_archivos,tabla_gui,numero,en_ingles
    en=(base/"manual/RESULTS.md").read_text("utf-8")
    actual=datos["escala-actual"]
    assert actual.endswith("ESCALA_INTEGRIDAD_OK\n")
    assert actual.count("Árbol íntegro, dos exclusiones sin sucesos y destino vacío.")==2
    assert actual.count("['modo', 0]")==actual.count("['modo', 2]")==1
    tabla,tamanos=tabla_gui(actual)
    assert informe.count(tabla)==1 and all(n in informe for n in tamanos)
    assert en.count(en_ingles(tabla))==1 and all(n.replace(".",",") in en for n in tamanos)
    tabla,tamanos=tabla_gui(datos["escala-conservacion"])
    assert informe.count(tabla)==1 and all(n in informe for n in tamanos)
    assert en.count(en_ingles(tabla))==1
    for nombre,n in (("cien-mil",1000),("mixto-grande",2000)):
        tabla,prep,volumen=tabla_archivos(datos[nombre],n,nombre=="mixto-grande")
        assert informe.count(tabla)==1 and prep in informe and volumen in informe,nombre
        assert en.count(en_ingles(tabla))==1,nombre
    tabla_archivos(datos["mixto-corto"],20,True)
    muestra={v[0]:v for v in (ast.literal_eval(x) for x in datos["diversidad"].splitlines() if x.startswith("['"))}
    for clave,pos,cifras in (("diversidad",-1,3),("muestra",3,3),("muestra",-1,2),("restantes",-1,3)):
        assert numero(muestra[clave][pos],cifras)+" s" in informe
    ensayo=datos["estimacion"]
    assert "ESTIMACION_OK" in ensayo
    a,b=[x.split()[1:] for x in ensayo.splitlines() if x.startswith(("muestra ","resto "))]
    assert len(a)==len(b)==9 and int(a[0])+int(b[0])==int(a[1])+int(b[1])==96
    assert [a[3],b[3]]==["0","96"]
    pronostico,=[x.split()[-4:] for x in ensayo.splitlines() if x.startswith("Pronóstico s foto")]
    assert abs(float(pronostico[0])+float(pronostico[1])-float(pronostico[2]))<.01
    assert pronostico[-1]==b[5]
    assert all(numero(x,2)+" s" in informe for x in pronostico[:3])
    assert numero(a[5],3)+" s" in informe and numero(b[5],3)+" s" in informe
    assert "VOLUMEN_OK" in datos["volumen"] and "VARIANTES_OK" in datos["variantes"]
    print("H · 100.000 archivos y 200.000 rutas diferenciados. Dos aperturas por prueba.")


def privacidad(datos):
    casos={"exito","erroneo","fallo","cancelar","matar","reinicio","apagado"}
    for prueba in ("texto","diario"):
        r=datos[prueba].splitlines()
        assert len([z for z in r if "frases reconocidas" in z])==len(casos)
        for k in casos:
            s=[z for z in r if z.startswith("K "+k+" frases reconocidas ")]
            assert len(s)==1 and " hallazgos persistentes 0 " in s[0] and s[0].endswith("marcadores neutros True")
            n=int(s[0].split()[4])
            assert (n==0 if k=="apagado" else 1<=n<=4)
            if prueba=="diario":
                assert f"K {k} diario y syslog sintéticos · controles positivos 2 · coincidencias 0" in r
    for prueba in ("aislamiento","arch-bloqueo","arch-menu","arch-ram","arch-ram-xwayland",
                   "arch-x11","arch-xwayland","debian-x11","ubuntu-x11"):
        r=datos[prueba].splitlines()
        for operacion in ("AF_INET","AF_INET6","AF_NETLINK","AF_PACKET","bind(","listen(","accept(","accept4("):
            assert [z for z in r if z.startswith(operacion+" ")]==[operacion+" 0"],(prueba,operacion)
        if prueba=="aislamiento":
            assert "connect( 0" in r and any("0 eventos de lectura" in z for z in r)
        else:
            assert "Cierre limpio" in r and "Restos en HOME" in r[-1] and r[-1].endswith(" · 0"),prueba
    print("D, J y K · Nueve registros de red, siete estados con y sin diario de laboratorio.")


def integridad(datos):
    for nombre in ("apertura","recuento"):
        caso=datos[nombre]
        assert "'rutas': 7, 'principales': 4, 'adicionales': 3" in caso
        assert "'verificados': 7" in caso and "INDEPENDIENTE_OK" in caso
    assert "7/7 bytes, SHA-256" in datos["metadatos"]
    assert "['ejemplos', 15, 12, 3, 0]" in datos["ejemplos"]
    assert "EJEMPLOS_OK · 15/15" in datos["ejemplos"]
    assert "['heic privado', 2, 'vistas sin permiso rechazadas', 2]" in datos["ejemplos"]
    assert "['integridad', 'COMPLETO', 15, 0, 0]" in datos["ejemplos"]
    for formato,n in (("avif",1),("heic",2),("jpeg",5),("png",5),("webp",2)):
        assert f"['lector', '{formato}', 'OK', {n}]" in datos["ejemplos"]
    referencia=datos["camaras"]
    assert "CAMARAS_OK · 24/24" in referencia and "['campos', 5, 0]" in referencia
    assert "['camaras', 24, 21, 3, 24, 8, 24]" in referencia
    assert "['copia', 'COMPLETO', 24, 9, 0]" in referencia
    lectores=[ast.literal_eval(x) for x in referencia.splitlines() if x.startswith("['lector',")]
    assert sum(x[-1] for x in lectores)==24 and sum(x[-1] for x in lectores if x[3]=="OK")==15
    raw=[ast.literal_eval(x) for x in referencia.splitlines() if x.startswith("['raw',")]
    assert {x[1] for x in raw}=={"dng","raf","rw2","nef","cr2","cr3","mrw","raw"}
    assert sum(x[-1] for x in raw)==10
    for nombre in ("arch-vm","arch-sin-modelos","precision-vm","volumenes-vm","corte-vm"):
        caso=datos[nombre]
        assert "FIN_VM_PFSORTER=0 errno=0" in caso and "ARCH_VM_OK" in caso
    assert "CORTE_VM_RECUPERADO" in datos["corte-vm"]
    for nombre in ("gui","gui-en","gui-ram","gui-ram-en","recorrido","recorrido-en"):
        assert "GUI_INTEGRIDAD_OK" in datos[nombre],nombre
    for nombre in ("etiquetas","etiquetas-en","etiquetas-ram","etiquetas-ram-en"):
        texto=datos[nombre]
        for k in ("GUI_INTEGRIDAD_OK","LOTES_OK","FILTRO_COMPLETO_OK","LECTURA_OK"):
            assert k in texto,nombre
        idioma="EN" if nombre.endswith("-en") else "ES"
        assert "ETIQUETAS_OK "+idioma in texto
        assert ("RAM · Sin cambios" in texto)==("-ram" in nombre)
        filas=[ast.literal_eval(x) for x in texto.splitlines() if x.startswith("['Rótulos de prueba")]
        (fila,)=filas
        n,vp,fp,fn,pendientes,fuera=fila[2]
        assert n==4 and vp+fn==3 and fp in (0,1) and 0<=pendientes<=n and fuera==0
    for nombre in ("gui-fallo","gui-rotura"):
        assert "estado 107" in datos[nombre]
    print("A, B, F e I · Recuento exacto, copias, sesiones gráficas y registros del invitado.")


def busqueda(datos):
    assert "BUSQUEDA_IA_OK" in datos["buscador"] and "5.021 entradas" in datos["buscador"]
    assert "BUSQUEDA_RAM_OK" in datos["buscar-ram"] and "200000" in datos["buscar-ram"]
    assert "BUSQUEDA_MIXTA_OK" in datos["buscar-ram"] and "320000" in datos["buscar-ram"]
    assert "1.779 instantes coincidentes" in datos["buscar-ram"]
    assert "Edición fallida. Lista original conservada y página previa revocada." in datos["buscador"]
    assert "Cinco rutas externas y tres cambios de acceso rechazados." in datos["buscador"]
    assert "7 muestras en orden temporal" in datos["buscador"] and "22 solicitudes" in datos["buscador"]
    assert "EXCLUSIONES_OK" in datos["exclusiones"]
    assert datos["exclusiones"].count("sustitución detectada, sin recorrido")==3
    assert datos["exclusiones"].count("operación detenida, sin actividad")==7
    for op in ("cambia_raiz","cambia_frase","cambia_muestra","cambia_vista","cambia_detalle",
               "cambia_salida","cambia_plan"):
        assert op+" · operación detenida" in datos["exclusiones"]
    assert "28 rechazos, dos límites" in datos["selector"]
    assert datos["selector"].count("2.013 carpetas en tres consultas explícitas")==2
    assert datos["selector"].count("Respuestas antiguas sin efecto")==2
    assert "PERFIL_CAMBIADO_OK" in datos["alcance"]
    for nombre in ("gui","gui-en","gui-ram","gui-ram-en"):
        assert "HERENCIA_OK" in datos[nombre]
    for nombre in ("buscar-gui","buscar-gui-en"):
        s=datos[nombre]
        assert "GUI_INTEGRIDAD_OK" in s and "RUTAS_ESCRITAS_OK" in s
        assert "NAVEGAR_MUESTRAS_OK" in s
        assert ("BUSCAR_GUI_OK EN" if nombre.endswith("-en") else "BUSCAR_GUI_OK ES") in s
        assert "2 vídeos, 1 tras ampliar exclusiones, sin catálogo" in s
    for nombre in ("buscar-diario","buscar-privacidad"):
        t=datos[nombre]
        assert "BUSQUEDA_PRIVADA_OK" in t and t.count("coincidencias 0 · sockets de red 0")==2
    assert datos["buscar-diario"].count("diario y syslog sintéticos · controles positivos 2")==2
    assert "Archivos de diario sin compresión" in datos["buscar-diario"]
    cotejar_busqueda()
    print("Búsqueda en memoria · identidad de raíces, dos interfaces, aislamiento y recuperación.")


def instantes_breves(datos,english=False):
    """Distinguish temporal coverage, the first displayed sample and retrieval."""
    s=datos["breves"].splitlines()
    assert len(s)==10 and s[0].startswith("12 vídeos sintéticos H.264, 6 s a 8 fps. Escena de 4 fotogramas.")
    assert s[-1]=="BREVES_OK · Exclusión sin actividad, originales intactos, sin catálogo ni copias."
    encabezados=("Profile","Samples","Distinct instants","Dogs sampled","Best sample shows dog","Search TP",
                 "TP showing dog on opening","Search FP","Missed") if english else (
                 "Perfil","Muestras","Instantes distintos","Perros muestreados","Mejor muestra con perro",
                 "VP de búsqueda","VP con perro al abrir","FP de búsqueda","Omitidos")
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    res=[fila(encabezados),fila(["---"]+["---:"]*(len(encabezados)-1))]
    for j,(op,nom,n) in enumerate((("breves_base",("Equilibrado","Balanced"),7),
                                   ("breves_maximo",("Máxima precisión","High accuracy"),14))):
        k=4*j+1
        assert s[k]==op+" OK"
        def leer(patron,f):
            return map(int,re.fullmatch(patron,s[k+f]).groups())
        m,u=leer(r"Muestras analizadas (\d+) · instantes únicos comprobados (\d+)",1)
        p,vis,bien=leer(r"Perros · presentes (\d+) · muestreados (\d+) · mejor instante correcto (\d+)",2)
        v,primero,f,o=leer(r"Cercanos · aciertos (\d+) · con escena visible al abrir (\d+) · falsos positivos (\d+) · omitidos (\d+)",3)
        assert 12<=u<=m==12*n and p==8 and v+o==p and f<=12-p
        assert 0<=primero<=bien<=vis<=p and primero<=v and bien-primero<=o
        res.append(fila([nom[int(english)],m,u,f"{vis}/{p}",f"{bien}/{p}",f"{v}/{p}",primero,f,o]))
    return "\n".join(res)


def comprobar_breves(datos):
    for idioma,nombre in ((False,"RESULTADOS"),(True,"RESULTS")):
        doc=(base/"manual"/(nombre+".md")).read_text("utf-8")
        assert doc.count(instantes_breves(datos,idioma))==1
    print("Escenas breves · cobertura, vistas y aciertos cotejados con ambos informes.")


def tabla_recuento(lineas,english=False):
    """Rebuild the four rows from actual byte counts after independent unpacking."""
    encabezado=("Files in the trial export","Bytes each","SHA-256 of each file") if english else (
                 "Archivos en la exportación de prueba","Bytes por archivo","SHA-256 por archivo")
    etiquetas=(("a.jpeg","z.JpG","ü 3"),("a.mov","b.mov"),("edicion.png",),("sol.png",))
    datos=[re.fullmatch(r"Muestra B · ([1-3]) × ([1-9][0-9]{0,7}) · ([0-9a-f]{64})",s).groups()
           for s in lineas if s.startswith("Muestra B · ")]
    assert len(datos)==len({h for _,_,h in datos})==4
    assert sum(int(n)*int(t) for n,t,_ in datos)==251920
    tabla=["| "+" | ".join(encabezado)+" |","| --- | ---: | --- |"]
    for nombres,(n,t,h) in zip(etiquetas,datos,strict=True):
        assert len(nombres)==int(n)
        archivos=", ".join(f"`{nombre}`" for nombre in nombres)
        tabla.append(f"| {archivos} | {t} | `{h}` |")
    return "\n".join(tabla)


def sellos_previos(datos,nombre):
    """Keep checks on the retired pair independent of the current single app."""
    import hashlib
    r=datos["sellos-historicos"]
    assert hashlib.sha256(r.encode("ascii")).hexdigest()=="82c239011335f49fc2ff9bceb13365dc7cfb4211440bec7cf69089a51acb55f5"
    partes=re.split(r"^\[([a-z-]+)\]\n",r,flags=re.M)
    assert partes[0]=="" and partes[1::2]==["ensayo","publicacion","publicacion-flatpak","menu-flatpak"]
    return dict(zip(partes[1::2],partes[2::2],strict=True))[nombre].splitlines()


def cierre_y_permisos(datos):
    s=datos["flatpak-diagnostico"].splitlines()
    assert len(s)==14 and sum("cierre 107" in l for l in s)==2
    assert sum("Estados de hijos recogidos por el supervisor [0, 0, 0, -11]" in l for l in s)==2
    assert sum("7/7 copias · 4 rutas con fallo visual" in l for l in s)==5
    assert sum("Siete hitos alcanzados en la copia instrumentada." in l for l in s)==2
    assert any("Rechazo del ensayo por objetos en la carpeta privada" in l for l in s)
    assert "Ocho cierres Qt en pantalla aislada sin medios." in datos["cierre-qt"]
    assert datos["cierre-qt"].endswith("CIERRE_QT_OK\n")
    assert datos["contexto-exacto"].startswith("CONTEXTO_FLATPAK_OK · 14 perfiles previstos y 105 rechazos previos al acceso.\n")
    assert "PAQUETES_LOCAL_OK · 18 rechazos" in datos["paquete-local-unico"]
    print("Cierres anómalos previos, controles de cierre y permisos de la nueva aplicación cotejados.")


def repeticion_qt(datos):
    t=datos["cierres-qt-actual"]
    esperado=(base/"terceros/publicacion-flatpak.sha256").read_text("ascii")
    for vuelta in range(1,13):
        esperado+=f"Vuelta {vuelta} de 12\n"+datos["cierre-qt"]
    assert t==esperado+"CIERRES_QT_OK\n"
    print("Qt · doce series de ocho cierres, con las sumas actuales de Flatpak.")


def invitado_actual(datos,nombre,nucleo,fallos,*,instrucciones=False,consulta=False,directa=False,perfiles=False,uml=False):
    """Match the guest to the actual OSTree revision and both device checks."""
    identificador,=re.findall(r"^Commit: ([a-f0-9]{64})$",datos["flatpak-actual"],re.M)
    lineas=datos[nombre].splitlines()
    origen="Despliegue directo de OSTree" if directa else "Instalación desde paquete"
    assert lineas[:2]==[origen+" · OSTree "+identificador,
                        "Instalación cotejada. Sonda de permisos separada del programa instalado."]
    assert lineas.count("Control funcional con reloj de instrucciones TCG y una CPU virtual. Sin mediciones de duración.")==int(instrucciones)
    assert not any(t.startswith(("filesystems=","Traceback","Señales fatales","Estados de hijos","UML ran out",
                                 "BadDrawable","BadWindow","syscall_stub_dump_error")) for t in lineas)
    # Reject contradictory records even when all expected success lines are also present.
    for prefijo in ("Código de salida al cerrar ","FIN_VM_PFSORTER=","Kernel invitado ","sockets=",
                    "AF_INET ","AF_INET6 ","AF_NETLINK ","AF_PACKET ","bind( ","listen( ","accept( ",
                    "accept4( ","Conexiones solo al socket UNIX ","Origen intacto. "):
        assert sum(t.startswith(prefijo) for t in lineas)==1,(nombre,prefijo)
    assert sum(t.startswith("Rutas en carpetas de fallo de análisis ") for t in lineas)==int(not consulta)
    equipo="Invitado UM sin red externa, carpetas ni dispositivos del equipo" if uml else \
           "Máquina TCG sin NIC, monitor, portapapeles, carpetas ni discos del equipo"
    for marca in ("Kernel invitado "+nucleo+" x86_64","Flatpak 1.16.6","sockets=x11;",
                  equipo,
                  "Flatpak · caché de bibliotecas presente antes de ejecutar la aplicación.",
                  "Flatpak. NNP, seccomp, Landlock, tres montajes en el modo previsto, solo interfaz de bucle local.",
                  "Ocho controles. 24 aperturas de sockets denegadas. Lecturas fuera del alcance rechazadas.",
                  "Selector sin lectura de fotos. Lector de una subcarpeta sin acceso al padre ni a sus archivos.",
                  "BARRERAS_FLATPAK_OK","Flatpak. Red, escritura en el origen y acceso a otra carpeta rechazados.",
                  "Flatpak. Persistencia, política de bus de sesión y entorno adicionales rechazados.",
                  "Código de salida al cerrar 0","AF_INET 0","AF_INET6 0","AF_NETLINK 0","AF_PACKET 0",
                  "bind( 0","listen( 0","accept( 0","accept4( 0","Conexiones solo al socket UNIX de la pantalla local 2",
                  "RED_FLATPAK_OK","Sin restos en temporales. Cierre del ejecutable sin instrumentar.",
                  "Gestor con permiso ficticio y sin aplicación · un directorio vacío añadido.",
                  "GESTOR_PERSISTENCIA_OK",
                  "FIN_VM_PFSORTER=0 errno=0"):
        assert lineas.count(marca)==1,(nombre,marca)
    assert lineas.index("GESTOR_PERSISTENCIA_OK")>lineas.index("Sin restos en temporales. Cierre del ejecutable sin instrumentar.")
    if uml:
        assert not instrucciones and not directa
        assert lineas.count("Landlock ABI del invitado 6")==1
        assert lineas[-3:]==["FIN_VM_PFSORTER=0 errno=0","Imágenes intactas después de retirar la copia en memoria.",
                             "UM_FLATPAK_OK"]
    else:
        assert lineas[-1].startswith("ARCH_VM_OK · imágenes externas intactas tras descartar las capas temporales ")
    assert lineas.count("Permiso adicional rechazado antes de autorizar ubicaciones.")==6
    assert lineas.count("INICIOS_FLATPAK_OK")==int(perfiles)
    for i in range(3):
        assert lineas.count(f"Flatpak. Accesos por función con {i} rutas · selector, lector y asignador verificados.")==1
        assert lineas.count(f"Flatpak. Rutas de trabajo visibles {i} · resto ausentes y cambios de ruta denegados.")==1
        marca=f"Inicio y cierre sin análisis con {i} rutas · cero eventos sobre nueve archivos · catálogo y destino vacíos."
        assert lineas.count(marca)==int(perfiles)
    if consulta:
        assert fallos is None and not any("Rutas en carpetas" in t for t in lineas)
        assert not any("catálogo seleccionados" in t or "Simulación sin escritura" in t for t in lineas)
        marcas=("Búsqueda en origen de solo lectura con dos exclusiones","Primer tema · siete tarjetas ocultas",
                "Segundo tema · siete tarjetas ocultas","CONSULTA_FLATPAK_OK",
                "Siete medios abiertos y leídos · cero eventos en exclusiones, documento, catálogo y destino.",
                "Origen intacto. Memoria compartida vacía y archivos de la plataforma sin cambios.")
    else:
        assert "CONSULTA_FLATPAK_OK" not in lineas and isinstance(fallos,int)
        marcas=("Origen y catálogo seleccionados","Solicitud de análisis desde la interfaz, dos exclusiones",
                "Análisis concluido","Simulación sin escritura en el destino",
                "B · 7 medios, 4 principales, 3 adicionales. 7/7 nombres, tamaño, SHA-256, atime y mtime.",
                "Origen intacto. Exclusiones y documento con cero eventos.",
                "Flatpak · directorios de la plataforma 8 · caché de bibliotecas y enlace del gestor sin cambios · archivos añadidos por la aplicación 0",
                f"Rutas en carpetas de fallo de análisis {fallos}")
    for marca in marcas:
        assert lineas.count(marca)==1,(nombre,marca)
    hitos=["BARRERAS_FLATPAK_OK"]
    if perfiles:
        hitos.append("INICIOS_FLATPAK_OK")
    hitos.extend(marcas[:3] if consulta else marcas[:4])
    hitos.extend(["Código de salida al cerrar 0",marcas[3] if consulta else marcas[4],"RED_FLATPAK_OK",
                  "Sin restos en temporales. Cierre del ejecutable sin instrumentar.",
                  "GESTOR_PERSISTENCIA_OK","FIN_VM_PFSORTER=0 errno=0"])
    orden=[lineas.index(h) for h in hitos]
    assert orden==sorted(orden),nombre
    fila=f"{nucleo}` · `{nombre}.txt` | 7/7 | {fallos} | 0 | 0 |"
    if not consulta:
        for idioma in ("RESULTADOS","RESULTS"):
            assert (base/("manual/"+idioma+".md")).read_text("utf-8").count(fila)==1
    print("Flatpak instalado ·",nucleo,"· búsqueda" if consulta else "· copia 7/7, fallos visuales "+str(fallos))


def paridad(datos):
    t=datos["paridad"].splitlines()
    assert len(t)==13 and t[0].startswith("Freedesktop 26.08 · 13797 archivos")
    assert t[1].startswith("local.pfsorter.PenguinFrameSorter 964 archivos")
    assert t[2]=="Portable y Flatpak · 784 archivos por edición contrastados con sus manifiestos fijados"
    assert t[3]=="Tipo, SHA-256, longitud y permiso de ejecución coincidentes en 776 de 778 componentes y 6 de 6 datos de modelos"
    arbol=ast.parse((base/"pfsorter/vision.py").read_text("utf-8"))
    modelo,=[ast.literal_eval(n.value) for n in arbol.body if isinstance(n,ast.Assign)
             and any(isinstance(v,ast.Name) and v.id=="MODELOS" for v in n.targets)]
    longitudes={"bpe.gz":1356917,"clip.f16":353436700,"eng.traineddata":4113088,
                "sface.onnx":9896933,"spa.traineddata":2294433,"yunet.onnx":232589}
    assert modelo.keys()==longitudes.keys()
    assert t[4:10]==[f"{k} {longitudes[k]} {modelo[k]}" for k in sorted(modelo)]
    assert t[10:]==["Componentes específicos de aislamiento nucleo/app/recinto.py nucleo/lib/barrera.so",
                     "PARIDAD_OK","DESPLIEGUE_OK"]
    print("Cotejo de modelos y componentes, dos ediciones")


def incidencias_um(datos):
    t=datos["flatpak-um-controles"].splitlines()
    assert len(t)==22 and t[0].endswith("6.12.123-pfs-lab x86_64 · Landlock ABI 6")
    assert [s.split()[-1] for s in t[1:4]]==[
        "6e2ce9f968a175d65422594bcf3f857bc5c452e5e36c8cd3e56f6e7200d8c957",
        "261942349d18272761bf740365c52abf9791867368abe31468d74f4d78093fd3",
        "37abbd54fef7ee8ece2452fbdcddee2243b9ec2ace9f6c5b4b7724b9ae3733f1"]
    for i,marca in enumerate(("Estado 59","Estado 85","Estado 85","BadDrawable","Aviso y estado 85",
                              "interrumpido sin resultado"),1):
        assert t[5+i].startswith(f"{i}. ") and marca in t[5+i]
    assert "Ninguno cuenta como recorrido completo." in t[13]
    assert "3555 muestras" in t[14] and t[14].endswith("61055.")
    assert "ambos fallaron" in t[15] and "sysctl.vm.percpu_pagelist_high_fraction=1000" in t[16]
    assert "Causa exacta sin confirmar." in t[17]
    assert "reloj de instrucciones" in t[18] and "búsqueda desde paquete" in t[19]
    assert t[20].endswith("Sin resultados funcionales ni de rendimiento.")
    assert t[21].endswith("Estado del proceso externo sin recuperar. Control incompleto.")
    print("UM · seis incidencias, un intento incompleto y controles de memoria. TCG · dos intentos interrumpidos.")


def control_gestor(datos):
    t=datos["flatpak-control-gestor"].splitlines()
    assert t[1]==datos["flatpak-actual"].splitlines()[-1]
    assert t[2]=="Kernel invitado 7.3.11-arch1-2 x86_64"
    assert t[8:11]==["assert huella_gestor(hogar)==sin_programa and temp()==inicial",
                     "Fallo de aserción del verificador","FIN_VM_PFSORTER=81 errno=0"]
    assert t[11]=="Recorrido interrumpido en el primer perfil. Sin resultado global."
    assert t.count("Flatpak 1.16.6")==2 and t.count("sockets=x11;")==2
    assert t[-5:]==["GESTOR_SOLO · Plataforma sin aplicación ni archivos de la muestra.",
                    "Ensayo del gestor 0 nuevos 0 cambios 0 sólo permiso ficticio False",
                    "Ensayo del gestor 1 nuevos 1 cambios 0 sólo permiso ficticio True",
                    "Directorio sintético vacío · modo 0o40755","GESTOR_SOLO_OK"]
    print("Flatpak · primer control interrumpido y efecto del permiso de persistencia reproducido por separado.")


def bloqueo_actual(datos):
    t=datos["flatpak-bloqueo-actual"].splitlines()
    assert t[0] in datos["flatpak-actual"].splitlines() and t[1] in datos["flatpak-actual"].splitlines()
    assert t[-1]=="BLOQUEO_FLATPAK_OK" and not any(x.startswith("filesystems=") for x in t)
    for marca in ("Flatpak 1.16.6","Landlock ABI no disponible","sockets=x11;",
                  "Flatpak · caché de bibliotecas presente antes de ejecutar la aplicación.",
                  "Aviso de bloqueo en español e inglés confirmado antes de abrir una colección.",
                  "Flatpak · caché de bibliotecas y enlace del gestor sin cambios · archivos añadidos por la aplicación 0",
                  "Las nueve entradas de prueba siguen intactas. Sin eventos de acceso en origen, catálogo y destino.",
                  "Catálogo y destino sin archivos.","Conexiones solo al socket UNIX de la pantalla local 2",
                  "AF_INET 0","AF_INET6 0","AF_NETLINK 0","AF_PACKET 0","bind( 0","listen( 0",
                  "accept( 0","accept4( 0","RED_FLATPAK_OK"):
        assert t.count(marca)==1,marca
    print("Flatpak instalado · sin Landlock, bloqueo previo y sin acceso a los nueve ficheros.")


def huellas_ensayo(datos):
    """Bind the new single bundle to the current four pins and independent checks."""
    import hashlib
    carpeta=base/"terceros"
    app="PenguinFrameSorter-1.0-dev-x86_64.flatpak"
    tar="PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst"
    ejemplos="Muestra-PenguinFrameSorter.tar.zst"
    spdx="PenguinFrameSorter-1.0-dev.spdx.json"
    entregas={app,tar,ejemplos,spdx}
    def lista(nombre,archivos):
        lineas=(carpeta/(nombre+".sha256")).read_text("ascii").splitlines()
        assert len(lineas)==len(archivos) and all(re.fullmatch(r"[a-f0-9]{64}  [^\x00-\x20\\]+",s) for s in lineas)
        assert {s[66:] for s in lineas}==archivos and len({s[:64] for s in lineas})==len(lineas)
        return {s[66:]:s for s in lineas}
    actual=lista("ensayo",entregas)
    final="PenguinFrameSorter-1.0.1-x86_64.flatpak"
    vigente=lista("flatpak-1.0.1",{final})
    for n in ("README.md","README.en.md"):
        comprobar="printf '%s\\n' '"+vigente[final]+"' | sha256sum --check --strict -"
        assert (base/n).read_text().splitlines().count(comprobar)==1,n
    assert hashlib.sha256((carpeta/"inventario.spdx.json").read_bytes()).hexdigest()==actual[spdx][:64]
    assert not set(actual.values()).intersection(sellos_previos(datos,"ensayo"))
    audit_arch=datos["portable-actual"]
    instalado=datos["flatpak-actual"]
    for nombre in (spdx,ejemplos,tar):
        assert audit_arch.splitlines().count(actual[nombre])==1
    assert instalado.splitlines().count(actual[app])==1
    assert "137 entradas con SHA-256" in audit_arch
    for sufijo,control in (("",audit_arch),("-flatpak",instalado)):
        filas=lista("publicacion"+sufijo,{"PenguinFrameSorter","componentes.sha256","SHA256SUMS"})
        assert all(control.splitlines().count(s)==1 for s in filas.values())
        assert "Lanzador estático sin modo de ensayos · SHA-256 "+filas["PenguinFrameSorter"][:64] in control.splitlines()
        for marca in ("Sumas correctas SHA256SUMS 961","Sumas correctas componentes.sha256 778",
                      "Guías locales cotejadas con el kit 16","Modelos y vocabulario 6 verificados"):
            assert control.splitlines().count(marca)==1
    identificador="local.pfsorter.PenguinFrameSorter"
    menu=lista("menu-flatpak",{"metadata","files/share/applications/"+identificador+".desktop",
        "files/share/icons/hicolor/scalable/apps/"+identificador+".svg"})
    assert all(instalado.splitlines().count(s)==1 for s in menu.values())
    assert not any(s.startswith("filesystems=") for s in instalado.splitlines())
    for linea in ("sockets=x11;","COTEJO_FLATPAK_OK","PAQUETES_FLATPAK_OK",
                  "org.freedesktop.Platform/x86_64/26.08",
                  identificador+" 964 archivos y metadatos de instalación cotejados"):
        assert instalado.splitlines().count(linea)==1,linea
    assert instalado.splitlines().count("DESPLIEGUE_OK")==2
    referencia,=re.findall(r"^Commit: ([a-f0-9]{64})$",instalado,re.M)
    assert referencia in datos["flatpak-origen"].splitlines()
    for servidor in ("x11","xwayland"):
        for opcion in ("copiar","buscar"):
            registro=datos[opcion+"-actual-"+servidor].splitlines()
            for nombre in (tar,ejemplos):
                assert registro.count(actual[nombre])==1
            for fila in ("Cierre limpio","AF_INET 0","AF_INET6 0","AF_PACKET 0","AF_NETLINK 0",
                         "bind( 0","listen( 0","accept( 0","accept4( 0","Archivos en HOME al terminar 0",
                         "Origen montado de solo lectura intacto. Exclusiones sin aperturas, lecturas ni cambios.",
                         "Restos en HOME, temporales de la aplicación y memoria compartida del laboratorio · 0"):
                assert registro.count(fila)==1,(servidor,opcion,fila)
            if opcion=="buscar":
                assert "BUSQUEDA_ARCH_OK" in registro
            else:
                assert sum("7/7 medios con nombre, SHA-256 y mtime correctos" in s for s in registro)==1
                assert "Cero copias en ramas sin analizar o con fallo visual." in registro
    print("Entrega individual · cuatro sumas, dos aplicaciones, instalación, X11 y Xwayland cotejados.")


def reconstruccion_flatpak(datos):
    """Match the two OSTree records, preserve the two distinct outer hashes."""
    from huella_paquete import NOMBRE,OSTREE,ENTREGA,REPETICION,INSTANTES,POSICION,TAMANO
    a=datos["flatpak-actual"].splitlines()
    b=datos["reconstruccion-flatpak-actual"].splitlines()
    ident,=re.findall(r"^Commit: ([0-9a-f]{64})$",datos["flatpak-actual"],re.M)
    assert ident==OSTREE and ENTREGA!=REPETICION
    assert a[-1]==ENTREGA+"  "+NOMBRE
    assert a[-1] in (base/"terceros/ensayo.sha256").read_text("ascii").splitlines()
    assert REPETICION not in (base/"terceros/ensayo.sha256").read_text("ascii")
    assert b[0]=="CARGA_FLATPAK_OK"
    fin=a.index("PAQUETES_FLATPAK_OK")
    assert b[1:fin-4]==a[6:fin+1]
    assert b[fin-4:]==[
        "OSTree "+ident,REPETICION+"  "+NOMBRE,"REPLICA_FLATPAK_OK",
        "COMPARACIÓN POSTERIOR DE LOS DOS REGISTROS",
        "SHA-256 "+ENTREGA+" "+NOMBRE,"OSTree "+ident,
        f"GVariant · campo temporal {POSICION} longitud 8 valor {INSTANTES[0]}",
        "Instantes de los dos controles "+" ".join(map(str,INSTANTES)),
        "SHA-256 de la segunda construcción "+REPETICION,
        f"Bytes distintos entre los dos registros 2 de {TAMANO}","COMPARACION_DELTA_OK",
        "Cero bytes, enlace y hora alterada rechazados para la descarga.",
        "Cambio fuera de la hora rechazado en los dos modos.","DELTA_CONTROLES_OK"]
    print("Flatpak · misma revisión OSTree, dos bytes de la hora de empaquetado explican la diferencia.")


def reconstruccion_actual(datos):
    t=datos["reconstruccion-actual"].splitlines()
    actual=(base/"terceros/publicacion.sha256").read_text("ascii").splitlines()
    assert len(t)==6 and t[1:4]==actual
    assert t[0].startswith("RECONSTRUCCION_OK · Extracción nueva, comprobación de modelos")
    assert t[4] in (base/"terceros/ensayo.sha256").read_text("ascii").splitlines()
    assert t[4].endswith("  PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst")
    assert t[5]=="Mismos bytes en lanzador, inventario interno, inventario completo y archivo comprimido."
    print("Portable reproducido · tres inventarios o ejecutables y el archivo de distribución cotejados.")


def huellas_anteriores(datos):
    """Prove agreement between reviewed records, never publisher identity."""
    import hashlib
    x11=("arch-x11","arch-xwayland")
    nombres={
        "Muestra-PenguinFrameSorter.tar.zst":x11,
        "PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst":(*x11,"reconstruccion"),
        "PenguinFrameSorter-1.0-dev-flatpak-x86_64.tar.zst":("flatpak-conjunto",),
        "PenguinFrameSorter-1.0-dev-x86_64.flatpak":("flatpak-local",),
        "PenguinFrameSorter-Base-1.0-dev-x86_64.flatpak":("flatpak-local",),
        "PenguinFrameSorter-1.0-dev.spdx.json":(),
    }
    raiz=base/"terceros"
    lineas=sellos_previos(datos,"ensayo")
    assert [s[66:] for s in lineas]==sorted(nombres)
    assert len({s[:64] for s in lineas})==len(nombres)
    for s in lineas:
        assert re.fullmatch(r"[a-f0-9]{64}  [a-zA-Z0-9_.-]+",s)
        for prueba in nombres[s[66:]]:
            assert datos[prueba].splitlines().count(s)==1,prueba
        if not nombres[s[66:]]:
            assert s[:64]=="49f60835837f50cf3086d9910abfc2970a5b76566fd0010d99c92de272c16732"
    a=datos["flatpak-conjunto"].splitlines()
    for idioma,nombre in ((False,"RESULTADOS"),(True,"RESULTS")):
        doc=(base/"manual"/(nombre+".md")).read_text("utf-8")
        assert doc.count(tabla_recuento(a,idioma))==1
    assert a.count("Cotejados 63 archivos y 23 directorios")==1 and a[-1]=="CONJUNTO_ARCH_OK"
    for locale in ("C","C.UTF-8"):
        assert a.count(locale+" · ambos Flatpak idénticos, muestra sin cambios, cero ficheros ejecutables")==1
    print("Seis sumas históricas contrastadas con los registros de la entrega retirada.")


def busqueda_arch(datos):
    for entorno in ("x11","xwayland"):
        s=datos["buscar-arch-"+entorno].splitlines()
        assert s[:2]==datos["arch-"+entorno].splitlines()[:2]
        assert s.count('NAME="Arch Linux"')==1
        assert any("Weston headless" in x for x in s)==(entorno=="xwayland")
        for t in (1,2):
            assert s.count(f"Tema {t} · estado finalizado · 5 fotos y 2 vídeos · 7 tarjetas ocultas")==1
        for t in ("Búsqueda en origen de solo lectura con dos exclusiones",
                  "Consulta cambiada en la misma sesión, sin tomar PRIMARY ni CLIPBOARD",
                  "Solo en memoria. Sin accesos a catálogo ni copias. Árbol idéntico al inicial.",
                  "Origen montado de solo lectura intacto. Exclusiones sin aperturas, lecturas ni cambios.",
                  "Código de salida al cerrar 0","BUSQUEDA_ARCH_OK","Cierre limpio","Archivos en HOME al terminar 0",
                  "Todas las conexiones son al socket UNIX del servidor gráfico local 2",
                  "Restos en HOME, temporales de la aplicación y memoria compartida del laboratorio · 0",
                  "AF_INET 0","AF_INET6 0","AF_NETLINK 0","AF_PACKET 0","bind( 0","listen( 0","accept( 0","accept4( 0"):
            assert s.count(t)==1
    print("Búsqueda en Arch · las dos sesiones gráficas corresponden a los archivos comprimidos comprobados.")


def segunda_salida(datos):
    r=datos["flatpak-salida"].splitlines()
    assert len(r)==24 and r.count("Código de salida al cerrar 107")==1
    assert "Códigos de procesos del ensayo [(0, 21), (1, 3), (107, 3)]" in r
    assert r[-2]=="FIN_VM_PFSORTER=81 errno=2"
    assert "Rutas en carpetas de fallo de análisis 4" in r
    for s in ("BARRERAS_FLATPAK_OK","Simulación sin escritura en el destino",
              "B · 7 medios, 4 principales, 3 adicionales. 7/7 nombres, tamaño, SHA-256, atime y mtime.",
              "Origen intacto. Exclusiones y documento con cero eventos.",
              "AF_INET 0","AF_INET6 0","AF_NETLINK 0","AF_PACKET 0","bind( 0","listen( 0",
              "accept( 0","accept4( 0","RED_FLATPAK_OK"):
        assert s in r and s in datos["flatpak-debian"].splitlines()
    assert "Código de salida al cerrar 0" not in r
    print("Flatpak en emulación · incidencia de cierre 107 registrada por separado.")


def cotejar_cierres(datos):
    """Two independent, ordinary portable launches following the guest anomaly."""
    a=datos["cierres"]
    marca="Archivos de la pantalla en el tmpfs de pruebas antes del arranque "
    cabecera,arch,debian=a.split(marca)
    assert not cabecera
    assert 'NAME="Arch Linux"' in arch and "Debian 13 · glibc " in debian
    for entorno in (arch,debian):
        lineas=entorno.splitlines()
        assert "Traceback" not in entorno and "AssertionError" not in entorno
        for paso in ("Ventana X11 nativa abierta","Análisis por interfaz finalizado",
                     "Código de salida al cerrar 0","Cierre limpio",
                     "B mediante X11 · 7/7 medios con nombre, SHA-256 y mtime correctos, 4 principales y 3 repetidas.",
                     "Cero copias en ramas sin analizar o con fallo visual.",
                     "Origen montado de solo lectura intacto. Exclusiones sin aperturas, lecturas ni cambios.",
                     "Restos en HOME, temporales de la aplicación y memoria compartida del laboratorio · 0"):
            assert lineas.count(paso)==1
        for op in ("AF_INET","AF_INET6","AF_NETLINK","AF_PACKET","bind(","listen(","accept(","accept4("):
            assert [s for s in lineas if s.startswith(op+" ")]==[op+" 0"]
    print("Cierres del portable · controles independientes en Arch y Debian.")


def paquetes(datos):
    """Cotejar las identidades registradas, el alcance y las pruebas de cada núcleo.

    This checks the published transcript against independent records. It cannot
    inspect a user's machine, authenticate a binary or replace a new test.
    """
    s=datos["despliegue"].splitlines()
    assert len(s)==3 and s[-1]=="DESPLIEGUE_OK"
    assert s[0].startswith("local.pfsorter.Base 16 archivos")
    assert s[1].startswith("local.pfsorter.PenguinFrameSorter 964 archivos")
    rutas="filesystems=~/PenguinFrameSorter/Originales:ro;~/PenguinFrameSorter/Catalogos;~/PenguinFrameSorter/Copias;"
    for nombre in ("arch-ram","arch-ram-xwayland"):
        assert "Vista de Repetidas activa en memoria" in datos[nombre]
    for nombre in ("arch-x11","arch-xwayland"):
        t=datos[nombre]
        assert "59 ficheros con 16 guías verificadas" in t
        assert "Paquete y muestra extraídos con las herramientas de Arch Linux" in t
        assert "7/7 medios con nombre, SHA-256 y mtime correctos" in t
    b=datos["flatpak-bloqueo"].splitlines()
    for marca in ("Landlock ABI no disponible","Flatpak 1.16.6",rutas,"sockets=x11;",
                  "Aviso de bloqueo en español e inglés confirmado antes de abrir una colección.",
                  "Las nueve entradas de prueba siguen intactas. Sin eventos de acceso en origen, catálogo y destino.",
                  "Catálogo y destino sin archivos.","RED_FLATPAK_OK","BLOQUEO_FLATPAK_OK"):
        assert b.count(marca)==1,marca
    for op in ("AF_INET","AF_INET6","AF_NETLINK","AF_PACKET","bind(","listen(","accept(","accept4("):
        assert [s for s in b if s.startswith(op+" ")]==[op+" 0"]
    cierre=datos["flatpak-cierre"].splitlines()
    assert cierre.count("assert os.waitpid(self.pid,0)[1]==0")==1
    assert cierre.count("Resultado del banco del invitado · FIN_VM_PFSORTER=81 errno=2")==1
    assert "Simulación sin escritura en el destino" in cierre and "RED_FLATPAK_OK" not in cierre
    tabla=datos["flatpak-local"].splitlines()
    assert tabla.count(rutas)==tabla.count("sockets=x11;")==1
    assert "PAQUETES_FLATPAK_OK" in tabla and "DESPLIEGUE_OK" in tabla
    assert "MISMO_DESPLIEGUE_OK" in tabla
    for nombre in ("PenguinFrameSorter-Base","PenguinFrameSorter"):
        patron=r"[0-9a-f]{64}  "+nombre+r"-1\.0-dev-x86_64\.flatpak"
        assert sum(bool(re.fullmatch(patron,s)) for s in tabla)==1
    for nombre in ("runtime/local.pfsorter.Base","app/local.pfsorter.PenguinFrameSorter"):
        patron=re.escape(nombre)+r"/x86_64/1\.0-dev [0-9a-f]{64}"
        assert sum(bool(re.fullmatch(patron,s)) for s in tabla)==1
    sellos=sellos_previos(datos,"publicacion-flatpak")
    assert [s[66:] for s in sellos]==["PenguinFrameSorter","componentes.sha256","SHA256SUMS"]
    assert all(s in tabla for s in sellos)
    assert sellos[0][:64] in datos["auditoria-flatpak"]
    assert datos["auditoria-flatpak"].endswith("COTEJO_FLATPAK_OK\n")
    for nombre,kernel in (("flatpak-debian","6.12.122+deb13-amd64"),("flatpak-arch","7.3.11-arch1-2")):
        v=datos[nombre].splitlines()
        if nombre=="flatpak-debian":
            assert v.count("Código de salida al cerrar 0")==1
        for op in ("AF_INET","AF_INET6","AF_NETLINK","AF_PACKET","bind(","listen(","accept(","accept4("):
            assert [s for s in v if s.startswith(op+" ")]==[op+" 0"],(nombre,op)
        assert v.count("Permiso adicional rechazado antes de autorizar ubicaciones.")==6
        for marca in ("Kernel invitado "+kernel+" x86_64","Flatpak 1.16.6","sockets=x11;",rutas,
                      "Ocho controles. 24 aperturas de sockets denegadas. Lecturas fuera del alcance rechazadas.",
                      "BARRERAS_FLATPAK_OK","Simulación sin escritura en el destino",
                      "B · 7 medios, 4 principales, 3 adicionales. 7/7 nombres, tamaño, SHA-256, atime y mtime.",
                      "Origen intacto. Exclusiones y documento con cero eventos.",
                      "RED_FLATPAK_OK","Sin restos en temporales. Cierre del ejecutable sin instrumentar.",
                      "FIN_VM_PFSORTER=0 errno=0"):
            assert v.count(marca)==1,(nombre,marca)
        assert any(s.startswith("ARCH_VM_OK") for s in v)
        assert sum("archivos en la carpeta privada al cerrar 0" in s for s in v)==1
        assert sum("Rutas en carpetas de fallo de análisis" in s for s in v)==1
        assert v.index("BARRERAS_FLATPAK_OK")<v.index("RED_FLATPAK_OK")<v.index("FIN_VM_PFSORTER=0 errno=0")
    print("Flatpak · dos máquinas, seis rechazos por núcleo, verificación de copias, aislamiento y huellas.")


def contrastar_avisos(datos,pendientes,*,reciente=False):
    """Match tracker summaries to pinned package families and direct files.

    A count of zero direct files cannot clear an advisory. Some code is
    recompiled, statically linked or supplied by the host environment.
    """
    from collections import Counter
    p=base/"terceros/portable"
    paquetes={}
    fuentes={}
    for s in (p/"componentes.tsv").read_text("utf-8").splitlines()[1:]:
        nombre,_,_,fuente,v,*_=s.split("\t")
        assert nombre not in paquetes and fuentes.get(fuente,v)==v
        paquetes[nombre]=fuente
        fuentes[fuente]=v
    assert len(paquetes)==125 and len(fuentes)==89
    entradas=(p/"archivos.tsv").read_text("utf-8").splitlines()[1:]
    directos=Counter(paquetes[s.split("\t")[2]] for s in entradas)
    resumen=datos["avisos"].splitlines()
    assert resumen[0]==datos["pendientes"].splitlines()[0]
    vistos=set()
    resueltos=sin_datos=0
    por_estado=Counter()
    for nombre,v,registro,estado,urgencia,nodsa in pendientes:
        assert fuentes[nombre]==v and estado in ("open","undetermined")
        assert nodsa in ("sí","—") and re.fullmatch(r"(?:CVE-[0-9]{4}-[0-9]{4,}|TEMP-[0-9]+-[0-9A-F]{6})",registro)
        por_estado[nombre,estado]+=1
    for linea in resumen[2:]:
        if "\t" not in linea:
            continue
        nombre,v,n,a,u,r,nota=linea.split("\t")
        assert nombre not in vistos and fuentes[nombre]==v
        vistos.add(nombre)
        assert directos[nombre]==int(n)
        assert por_estado[nombre,"open"]==int(a)
        assert por_estado[nombre,"undetermined"]==int(u)
        resueltos+=int(r)
        sin_datos+=nota=="sin datos"
    assert vistos==set(fuentes) and resueltos==2160 and sin_datos==26
    assert Counter(f[4] for f in pendientes)=={"not yet assigned":265 if reciente else 262,"low":1,"unimportant":72}
    assert sum(f[5]=="sí" for f in pendientes)==(187 if reciente else 175)
    print("Cotejadas 89 familias y",len(pendientes),"referencias pendientes. El alcance en ejecución requiere evaluación aparte.")


def interfaz_actual(datos):
    t=datos["interfaz-actual"]
    assert t.endswith("GRUPO_GUI_OK\n") and t.count("Comprobando gui ")==8
    for op in ("--sonda","--muestra","--memoria","--fallo","--interrumpir"):
        for idioma in ((""," --ingles") if op not in ("--fallo","--interrumpir") else ("",)):
            pagina=t.split("Comprobando gui "+op+idioma+"\n")[1].split("Comprobando gui ")[0]
            assert pagina.count("estado ")==1
            if op in ("--fallo","--interrumpir"):
                assert "estado 107\n" in pagina and "Cierre anómalo de la interfaz detectado sin catálogo, exportación ni cambios en el origen." in pagina
                assert ("RUPTURA_CONFIRMADA" in pagina)==(op=="--interrumpir")
                continue
            assert "estado 0\n" in pagina and "GUI_INTEGRIDAD_OK" in pagina
            if op=="--muestra":
                for marca in ("VISOR_OK","REPRODUCCION_OK","EXPORTACION_GUI_OK 28 medios y 2 auxiliares",
                    "TEMAS_OK · 30 rutas, sin carpetas de fecha, con repetidas aparte.",
                    "30/30 nombres, SHA-256 y mtime correctos por verificación externa."):
                    assert marca in pagina,marca
            if op=="--sonda":
                assert "SONDAS_OK 12" in pagina and "CAMBIO_PERFIL_OK" in pagina
            if op=="--memoria":
                assert "RAM · Sin cambios en la carpeta de prueba, sin catálogo ni copias." in pagina
    print("Interfaz · seis recorridos normales y dos fallos inducidos detectados con código 107.")


def sistemas_actuales(datos):
    t=datos["sistemas-actuales"]
    assert t.startswith((base/"terceros/publicacion.sha256").read_text("ascii"))
    for sistema,veces in (("Debian 13 · glibc",2),("Ubuntu 24.04 · glibc",1),('NAME="Arch Linux"',1)):
        assert t.count(sistema)==veces
    for parte in t.split("\n\n")[1:]:
        assert "Análisis por interfaz finalizado" in parte
        for marca in ("Código de salida al cerrar 0","Cierre limpio","AF_INET 0","AF_INET6 0","AF_PACKET 0",
                      "AF_NETLINK 0","bind( 0","listen( 0","accept( 0","accept4( 0",
                      "Todas las conexiones son al socket UNIX del servidor gráfico local 2",
                      "Archivos en HOME al terminar 0","Cero copias en ramas sin analizar o con fallo visual.",
                      "Origen montado de solo lectura intacto. Exclusiones sin aperturas, lecturas ni cambios.",
                      "Restos en HOME, temporales de la aplicación y memoria compartida del laboratorio · 0",
                      "B mediante X11 · 7/7 medios con nombre, SHA-256 y mtime correctos, 4 principales y 3 repetidas."):
            assert parte.splitlines().count(marca)==1,marca
    assert len(t.split("\n\n"))==5
    print("Portable · recorridos adicionales con las bibliotecas de Arch, Debian y Ubuntu verificados.")


def controles_actuales(datos):
    t=datos["controles-actuales"]
    assert t.count("FIN_VM_PFSORTER=0")==0
    assert "X11 BadWindow, solicitud 3, estado del invitado 81" in t
    assert "una ruta de prueba obsoleta" in t and "Espera agotada en el observador del cierre forzado" in t
    assert "23/23 copias independientes." in t and "21 con análisis y uno sin análisis" in t
    assert t.count("GUI_INTEGRIDAD_OK")==6 and t.count("RUTAS_ESCRITAS_OK")==2
    for idioma in ("ES","EN"):
        assert t.count("BUSCAR_GUI_OK "+idioma)==1 and t.count("ETIQUETAS_OK "+idioma)==2
    for modo in ("exito","erroneo","fallo","cancelar","matar","reinicio","apagado"):
        marca=r"^K "+modo+r" frases reconocidas [0-4] hallazgos persistentes 0 archivos inspeccionados [1-9]\d* escrituras SQLite observadas [1-9]\d* marcadores neutros True$"
        assert len(re.findall(marca,t,re.M))==1,modo
    assert "Contenidos 24 rutas 48 protegidos 24 OCR activo 24" in t and t.endswith("GRUPO_GUI_OK\n")
    print("Repetición · incidencias conservadas, siete controles de texto y seis recorridos de interfaz.")


def composicion(datos):
    """Match source-package advisories to the file manifest, without guessing exploitability."""
    from collections import Counter
    directorio=base/"terceros/portable"
    paquetes=[l.split("\t") for l in (directorio/"componentes.tsv").read_text().splitlines()[1:]]
    ficheros=[l.split("\t") for l in (directorio/"archivos.tsv").read_text().splitlines()[1:]]
    origen={p[0]:(p[3],p[4]) for p in paquetes}
    assert len(origen)==len(paquetes)==125 and len(set(origen.values()))==89
    assert len(ficheros)==len({r[0] for r in ficheros})==731
    assert all(len(r)==4 and re.fullmatch(r"[a-f0-9]{64}",r[3]) for r in ficheros)
    directas=Counter(origen[n] for _,_,n,_ in ficheros)
    referencias=[s.split("\t") for s in datos["pendientes-recientes"].splitlines() if s.count("\t")==5][1:]
    total=Counter((fila[0],fila[1]) for fila in referencias)
    assert total.keys()<=set(origen.values()) and len(total)==38 and sum(total.values())==338
    otras={"tesseract":"compilación local","zbar":"compilación local","glibc":"bibliotecas del entorno"}
    assert {n for n,_ in total.keys()-directas.keys()}==otras.keys()
    lineas=["Cruce por paquete fuente, sin determinar si el código afectado se ejecuta.",
        "Inventory by source package. Presence alone does not establish exposure.",
        "Fuente\tVersión de referencia\tAvisos\tArchivos directos\tProcedencia"]
    for nombre,v in sorted(total,key=lambda k:(-total[k],k)):
        tipo=otras.get(nombre,"archivos de Debian")
        lineas.append(f"{nombre}\t{v}\t{total[nombre,v]}\t{directas[nombre,v]}\t{tipo}")
    assert sum(directas[k] for k in total)==622
    assert sum(total[k] for k in total if directas[k])==310
    assert sum(total[k] for k in total if k[0] in ("tesseract","zbar"))==17
    assert sum(total[k] for k in total if k[0]=="glibc")==11
    return "\n".join(lineas)+"\n"


def segunda_revision(datos):
    """Match both snapshots. Preserve the initial build's historical results."""
    d=datos["cotejo-debian"].splitlines()
    assert len(d)==9 and d[-1]=="COTEJO_DEBIAN_OK"
    assert d[3:7]==["Paquetes contrastados 125","trixie 115","trixie-updates 0","trixie-security 10"]
    assert d[7].endswith("5 discrepancias de control rechazadas")
    for s,k in zip(d[:3],("trixie","trixie-updates","trixie-security"),strict=True):
        assert re.fullmatch(k+r" 2026-[0-9-]{5}T[0-9:]{8}Z [0-9a-f]{64} [0-9a-f]{64}",s)
    nuevos={s:datos[s+"-recientes"] for s in ("avisos","pendientes")}
    sello="bf640769c8c5ddf591e707b48f02fefe47fad0eac60173b9452b54c39d785c9d"
    for texto in nuevos.values():
        assert texto.splitlines()[0].endswith(sello)
        assert "Abiertos 337 · sin determinar 1 · sin DSA prevista 187" in texto
        assert "Resueltos según Debian 2160 · requieren comprobar versión 0" in texto
        assert "Versiones que necesitan cotejo adicional 0" in texto
    def entradas(texto):
        v=[s.split("\t") for s in texto.splitlines() if s.count("\t")==5][1:]
        assert len(v)==len({t[2] for t in v})
        return {t[2]:t for t in v}
    actuales=entradas(nuevos["pendientes"])
    historico=entradas(datos["pendientes"])
    assert len(actuales)==338 and len({t[0] for t in actuales.values()})==38
    assert sum(t[3]=="open" for t in actuales.values())==337
    assert set(historico)<=set(actuales)
    assert all(t[:4]==actuales[k][:4] for k,t in historico.items())
    a={k:t[0] for k,t in actuales.items() if k not in historico}
    assert a=={"CVE-2026-137063":"leptonlib","CVE-2026-162442":"sqlite3","CVE-2026-162672":"sqlite3"}
    contrastar_avisos(nuevos,list(actuales.values()),reciente=True)
    for nombre in ("RESULTADOS","RESULTS"):
        doc=(base/"manual"/(nombre+".md")).read_text()
        assert all(k in doc for k in (*a,sello))


def entrega(datos):
    assert "CONTEXTO_FLATPAK_OK" in datos["contexto-flatpak"] and "31 rechazos" in datos["contexto-flatpak"]
    assert "BASE_REPETIDA_OK" in datos["flatpak-base-repetida"]
    assert "PAQUETES_LOCAL_OK · 18 rechazos" in datos["paquetes-local"]
    assert "PERMISOS_REALES_OK" in datos["permisos-reales"] and "8 adicionales" in datos["permisos-reales"]
    assert "SELECTOR_OK" in datos["selector"] and datos["selector"].count("consultas al abrir o editar 0")==2
    assert "1452 páginas" in datos["consultas"] and "Cero discrepancias" in datos["consultas"]
    assert "MULTIPAGINA_OK · 2/2" in datos["multipagina"] and "cierre_medio OK" in datos["multipagina"]
    assert "dos resultados reutilizados" in datos["multipagina"]
    for nombre in ("monitores","monitores-ajuste"):
        assert datos[nombre].count("Una imagen con lectura parcial, protegida")==1
    assert "762 traducciones" in datos["idiomas"] and "614 textos literales y 132" in datos["idiomas"]
    for idioma in ("es","en"):
        assert datos["selector"].count(idioma+" · cuatro perfiles Flatpak con y sin intercambio. Sin aperturas.")==1
    assert "TECNOLOGIA_OK" in datos["tecnologia"] and "ANIMALES_OK" in datos["animales"]
    assert "768 cotejos de privacidad" in datos["tecnologia"]
    assert "VOCABULARIO_OK · 664 formas y 103 expresiones" in datos["vocabulario"]
    assert "ANCLAS_OK" in datos["anclas"] and "256 vectores" in datos["anclas"] and "238 vectores siguen idénticos" in datos["anclas"]
    for s in ("MATRICES_OK","80 productos exactos","33 rechazos","32 rechazos","27 rechazos"):
        assert s in datos["multiplicacion"]
    assert "GIT_LOCAL_OK" in datos["git-local"] and "14 rechazos históricos" in datos["git-local"]
    # The counts here are scoped to this release's source-level snapshot.
    pendientes=[f.split("\t") for f in datos["pendientes"].splitlines() if f.count("\t")==5][1:]
    assert len(pendientes)==len({f[2] for f in pendientes})==335
    assert len({f[0] for f in pendientes})==37 and sum(f[3]=="open" for f in pendientes)==334
    assert sum(f[3]=="undetermined" for f in pendientes)==1
    contrastar_avisos(datos,pendientes)
    segunda_revision(datos)
    assert composicion(datos)==datos["composicion"]
    assert "requieren comprobar versión 0" in datos["avisos"]
    assert "Verificados 308 pendientes 0" in datos["paquetes-fuente"]
    assert "137 entradas con SHA-256" in datos["inventario"]
    assert "SPDX_OK · 137 paquetes con SHA-256, 137 relaciones" in datos["spdx"]
    sellos=sellos_previos(datos,"publicacion")
    assert len(sellos)==3
    assert sellos[0].endswith("  PenguinFrameSorter") and sellos[0][:64] in datos["auditoria"]
    assert all(f[:64] in datos["reconstruccion"] for f in sellos)
    assert "RECONSTRUCCION_OK" in datos["reconstruccion"]
    print("Avisos de dependencias, fuentes externas y tres sumas de reconstrucción cotejados.")


if __name__=="__main__":
    enlaces()
    datos,informe=cargar()
    cotejar_clasificacion(datos)
    contrastar_idiomas(informe)
    dibujos(datos,informe)
    escenas(datos,informe)
    paneles(datos,informe)
    recursos(datos,informe)
    privacidad(datos)
    integridad(datos)
    busqueda(datos)
    comprobar_breves(datos)
    from mediciones import comprobar_resoluciones
    comprobar_resoluciones(datos)
    entrega(datos)
    cotejar_cierres(datos)
    segunda_salida(datos)
    busqueda_arch(datos)
    paquetes(datos)
    huellas_anteriores(datos)
    huellas_ensayo(datos)
    control_gestor(datos)
    paridad(datos)
    incidencias_um(datos)
    invitado_actual(datos,"flatpak-um-actual","6.12.123-pfs-lab",0,uml=True)
    invitado_actual(datos,"flatpak-um-perfiles","6.12.123-pfs-lab",0,perfiles=True,uml=True)
    invitado_actual(datos,"flatpak-um-busqueda","6.12.123-pfs-lab",None,uml=True,consulta=True)
    invitado_actual(datos,"flatpak-debian-actual","6.12.122+deb13-amd64",4)
    invitado_actual(datos,"flatpak-arch-actual","7.3.11-arch1-2",4,perfiles=True)
    bloqueo_actual(datos)
    repeticion_qt(datos)
    reconstruccion_actual(datos)
    reconstruccion_flatpak(datos)
    cierre_y_permisos(datos)
    controles_actuales(datos)
    sistemas_actuales(datos)
    interfaz_actual(datos)
    print("INFORME_OK ·",len(datos),"evidencias. Coherencia interna sin acreditar origen ni seguridad.")
