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
    assert "756 traducciones" in datos["idiomas"] and "608 textos literales y 132" in datos["idiomas"]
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
    assert "requieren comprobar versión 0" in datos["avisos"]
    assert "Verificados 308 pendientes 0" in datos["paquetes-fuente"]
    assert "137 entradas con SHA-256" in datos["inventario"]
    assert "SPDX_OK · 137 paquetes con SHA-256, 137 relaciones" in datos["spdx"]
    sellos=(base/"terceros/publicacion.sha256").read_text("ascii").splitlines()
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
    entrega(datos)
    print("INFORME_OK ·",len(datos),"evidencias. Coherencia interna sin acreditar origen ni seguridad.")
