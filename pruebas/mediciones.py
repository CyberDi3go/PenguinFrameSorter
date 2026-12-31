#!/usr/bin/python3
"""Reproduce the bilingual tables from reviewed, aggregate evidence only.

ES · Coteja por separado el clasificador, la cola de revisión y las omisiones
del filtro. Los clips, recortes y controles repetidos no son nuevas escenas.
EN · An unconfirmed suggestion is not an automatic true positive. Never add
overlapping sets together or infer personal accuracy from these examples.
"""
from pathlib import Path
import re

base=Path(__file__).resolve().parents[1]
# Counts fixed by the manifests before running each benchmark.
GRUPOS={
    "fauna":(57,{12:8,13:22,14:11},"FAUNA_RESERVA_OK"),
    "programas":(53,{4:32,5:9,6:4},"PROGRAMAS_RESERVA_OK"),
    "juegos":(70,{4:30,5:28,6:20},"JUEGOS_RESERVA_OK"),
    "monitores":(81,{4:32,5:37,6:4},"MONITORES_RESERVA_OK"),
    "monitores-ajuste":(76,{4:26,5:38,6:3},"MONITORES_AJUSTE_OK"),
    "cortes-fauna":(16,{12:8,13:12,14:3},"CORTES_FAUNA_OK"),
    "aves":(24,{13:20,14:4},"AVES_OK"),
    "visibles":(20,{13:16,14:4},"VISIBLES_OK"),
    "equipos":(3,{4:2,5:1},"EQUIPOS_OK"),
    "fauna-ajuste":(54,{12:9,13:20,14:9},"FAUNA_AJUSTE_OK"),
    "programas-ajuste":(46,{4:26,5:8,6:3},"PROGRAMAS_AJUSTE_OK"),
}
TEMAS={4:("Capturas","Screenshots"),5:("Equipos","Hardware"),6:("Juegos","Games"),
       12:("Perros","Dogs"),13:("Loros","Parrots"),14:("Otras aves","Other birds")}
PRINCIPALES=("fauna","programas")
ADICIONALES=("cortes-fauna","aves","visibles","equipos","monitores")
AJUSTE=("fauna-ajuste","programas-ajuste","monitores-ajuste")


def filas(texto,nombre):
    n,esperados,cierre=GRUPOS[nombre]
    assert cierre+" ·" in texto and "Traceback" not in texto
    if nombre=="cortes-fauna":
        assert "16 protegidos." in texto and "48/48 tramos muestreados" in texto
    else:
        privadas=re.findall(r"^\['escenas', "+str(n)+r", 'privadas', (\d{1,2}), 'identidades', 0\]$",texto,re.M)
        assert len(privadas)==1 and int(privadas[0])<=n
    def obtener(k):
        patron=r"^\['"+k+r"', "+", ".join([r"([0-9]{1,2})"]*6)+r"\]$"
        registros=re.findall(patron,texto,re.M)
        assert len(registros)==len(esperados)==texto.count("['"+k+"', ")
        res={int(tema):tuple(map(int,lista)) for tema,*lista in registros}
        assert set(res)==set(esperados)
        return res
    clases=obtener("clase")
    filtros=obtener("filtro")
    for tema,positivos in esperados.items():
        p,v,f,o,d=clases[tema]
        encontrados,correctas,recuperables,descartables,ausentes=filtros[tema]
        assert p==positivos==v+o and v==correctas and d==recuperables+descartables
        assert v+f+d==encontrados<=n and o==recuperables+ausentes
        assert f+descartables<=n-p
        yield tema,p,v,f,o,d,recuperables,ausentes


def tabla(datos,nombres=PRINCIPALES,english=False):
    def tasa(v,n):
        if not n:
            return "—"
        t=f"{100*v/n:.1f}".removesuffix(".0")
        return (t if english else t.replace(".",","))+" %"
    titulos=("Set","Topic","TP","FP","FN","Precision","Recall","Pending","Pending %","True pending","Missed by filter") if english else (
            "Lote","Tema","VP","FP","FN","Precisión","Exhaustividad","Dudas","Dudas %","Positivas en duda","Fuera del filtro")
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    lineas=[fila(titulos),fila(["---","---"]+["---:"]*(len(titulos)-2))]
    for nombre in nombres:
        n=GRUPOS[nombre][0]
        for k,pos,v,f,o,d,t,m in filas(datos[nombre],nombre):
            lineas.append(fila((nombre+" · "+str(n),TEMAS[k][int(english)],v,f,o,tasa(v,v+f),
                           tasa(v,pos),d,tasa(d,n),t,m)))
    return "\n".join(lineas)


def portada(datos,english=False):
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    titulos=("Topic","Correct automatic tags","False positives","Further matches to confirm","Review queue") if english else (
             "Tema","Aciertos automáticos","Falsos positivos","Aciertos posibles al revisar","Dudas totales")
    lineas=[fila(titulos),fila(["---","---:","---:","---:","---:"])]
    for n in ("monitores",):
        for k,pos,v,f,o,d,t,m in filas(datos[n],n):
            lineas.append(fila((TEMAS[k][int(english)],f"{v}/{pos}",f,t,d)))
    return "\n".join(lineas)


def componentes(datos,english=False):
    """Check that the shared controls have not been counted as extra hits."""
    titulos=("Split","Physical subject","N","Hardware TP","Pending","Screenshot FP","Pending","Game FP","Pending") if english else (
            "Lote","Motivo físico","N","Equipos VP","Dudas","Capturas FP","Dudas","Juegos FP","Dudas")
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    lineas=[fila(titulos),fila(["---","---"]+["---:"]*7)]
    for sufijo,numeros in (("-ajuste",(14,16)),("",(13,15))):
        grupo="monitores"+sufijo
        control="programas"+sufijo
        registros={}
        for sujeto,n in zip(("pantallas","aparatos"),numeros,strict=True):
            patron=r"^\['"+sujeto+r"', "+", ".join([r"([0-9]{1,2})"]*7)+r"\]$"
            valores,=re.findall(patron,datos[grupo],re.M)
            total,*v=map(int,valores)
            assert total==n and all(v[k]+v[k+1]<=n for k in (0,2,4))
            registros[sujeto]=v
            nombre=("Development" if english else "Ajuste") if sufijo else ("Held out" if english else "Reserva")
            tema={"pantallas":("Monitores","Displays"),"aparatos":("Otros equipos","Other devices")}[sujeto][int(english)]
            lineas.append(fila((nombre,tema,n,*v)))
        suma=[a+b for a,b in zip(*registros.values(),strict=True)]
        def desglose(lote):
            return {k:(vp,fp,d) for k,_,vp,fp,_,d,_,_ in filas(datos[lote],lote)}
        completo=desglose(grupo)
        compartido=desglose(control)
        assert GRUPOS[grupo][0]-GRUPOS[control][0]==sum(numeros)
        for k,pos in ((5,0),(4,2),(6,4)):
            delta=tuple(a-b for a,b in zip(completo[k],compartido[k],strict=True))
            assert delta==(suma[pos] if k==5 else 0,0 if k==5 else suma[pos],suma[pos+1])
    return "\n".join(lineas)


def grupos_juegos(texto):
    """Cross-check class counts against all four independent subgroups."""
    nombres=(("fisicos",28,{5}),("juegos",20,{4,6}),("otras_apps",10,{4}),("fauna",12,set()))
    grupos=[]
    for grupo,n,temas in nombres:
        patron=r"^\['"+grupo+r"', "+", ".join([r"([0-9]{1,2})"]*7)+r"\]$"
        valores,=re.findall(patron,texto,re.M)
        total,*pares=map(int,valores)
        assert total==n and all(pares[k]+pares[k+1]<=n for k in (0,2,4))
        grupos.append((n,temas,pares))
    assert sum(n for n,_,_ in grupos)==GRUPOS["juegos"][0]
    assert texto.count("Una imagen con lectura parcial, protegida y mantenida en el lote.")==1
    etiquetas=list(filas(texto,"juegos"))
    for j,(k,pos,v,f,o,d,t,m) in enumerate(etiquetas):
        assert k==j+4 and pos==sum(n for n,temas,_ in grupos if k in temas)
        assert v==sum(p[2*j] for _,temas,p in grupos if k in temas)
        assert f==sum(p[2*j] for _,temas,p in grupos if k not in temas)
        assert t==sum(p[2*j+1] for _,temas,p in grupos if k in temas)
        assert d==sum(p[2*j+1] for _,_,p in grupos)
    return grupos,etiquetas


def comparar_juegos(datos,english=False,*,resumen=False):
    """Same 70 images. Overlapping positives, separate retrieval and tagging."""
    from busqueda_medidas import medidas
    grupos,etiquetas=grupos_juegos(datos["juegos"])
    # Compare predictions on the same 28 physical photographs from the other test.
    anteriores=[]
    for grupo in ("pantallas","aparatos"):
        patron=r"^\['"+grupo+r"', "+", ".join([r"([0-9]{1,2})"]*7)+r"\]$"
        valores,=re.findall(patron,datos["monitores"],re.M)
        anteriores.append(list(map(int,valores)))
    n,*pares=(x+y for x,y in zip(*anteriores,strict=True))
    assert (n,pares[2:4]+pares[:2]+pares[4:])==(grupos[0][0],grupos[0][2])
    titulos=("Topic","Search hits","Search FP","Correct automatic tags","Tag FP","True pending","Review queue") if english else (
            "Tema","Aciertos de búsqueda","FP de búsqueda","Aciertos automáticos","FP automáticos","Positivas en duda","Dudas totales")
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    if resumen:
        titulos=("Topic","Search hits","Search false positives","Automatic hits","Automatic false positives",
                 "Awaiting review") if english else ("Tema","Aciertos de búsqueda","Falsos positivos en búsqueda",
                 "Aciertos automáticos","Falsos positivos automáticos","Pendientes de revisión")
    lineas=[fila(titulos),fila(["---"]+["---:"]*(len(titulos)-1))]
    for j,(automaticos,busqueda) in enumerate(zip(etiquetas,medidas("juegos"),strict=True)):
        k,pos,v,f,o,d,t,m=automaticos
        consulta,conocidos,_,vp,fp,*_=busqueda
        assert k==j+4 and consulta==("capturas de pantalla","equipos informáticos","videojuegos")[j]
        assert pos==conocidos
        if resumen:
            # Both README files show two representative topics with a direct
            # link to the full evaluation, including every excluded row.
            if k in (4,5):
                nombre={4:("Capturas de pantalla","Screenshots"),5:("Equipos electrónicos","Electronic equipment")}
                lineas.append(fila((nombre[k][int(english)],f"{vp}/{pos}",fp,f"{v}/{pos}",f,d)))
        else:
            lineas.append(fila((TEMAS[k][int(english)],f"{vp}/{pos}",fp,f"{v}/{pos}",f,t,d)))
    return "\n".join(lineas)


def resoluciones(datos,english=False):
    """Match both inputs, rebuild each result set and recompute AP from ranks."""
    from busqueda_medidas import medidas
    titulos=("Input","Resized","Topic","Search hits","Search FP","Lost","Gained",
             "AP","Correct tags","Tag FP","Pending") if english else (
            "Entrada","Reducidas","Tema","Aciertos de búsqueda","FP de búsqueda","Perdidos","Ganados",
            "AP","Etiquetas correctas","FP de etiquetas","Dudas")
    def fila(valores):
        return "| "+" | ".join(map(str,valores))+" |"
    lineas=[fila(titulos),fila(["---","---:","---"]+["---:"]*8)]
    perfiles=(("png320","PNG 320",320),("jpeg320","JPEG 320",320),("png128","PNG 128",128))
    def bloques(texto):
        registros=iter(texto.splitlines())
        for nombre,_,lado in perfiles:
            assert next(registros)=="Perfil "+nombre
            sello,=re.fullmatch(r"Lote ([0-9a-f]{64})",next(registros)).groups()
            n,=re.fullmatch(r"Reducidas ([0-9]{1,2}) de 69 · máximo "+str(lado)+
                            r" · control MPF intacto 1",next(registros)).groups()
            assert 0<int(n)<=69
            cuerpo=[]
            for linea in registros:
                if linea=="Fin "+nombre:
                    break
                cuerpo.append(linea)
            else:
                raise AssertionError("Falta fin del perfil")
            yield sello,int(n),cuerpo
        assert list(registros)==["RESOLUCIONES_OK"]
    entrada=bloques(datos["resoluciones-buscar"])
    biblioteca=bloques(datos["resoluciones-etiquetar"])
    lotes=set()
    referencia={}
    for (nombre,etiqueta,lado),(s,n,b),(v,r,d) in zip(perfiles,entrada,biblioteca,strict=True):
        assert s==v and s not in lotes and n==r
        lotes.add(s)
        if nombre=="png320":
            n320=n
        else:
            assert n==n320 if lado==320 else n>=n320
        assert d[0]=="juegos_reserva OK" and d[-1].startswith("JUEGOS_RESERVA_OK")
        _,clases=grupos_juegos("\n".join(d))
        ordenes=[z.split() for z in b if z.startswith("Ranking ")]
        resumen="\n".join(z for z in b if not z.startswith("Ranking "))
        consultas=medidas("juegos",contenido=resumen)
        positivos=[set(range(28,58)),set(range(28)),set(range(28,48))]
        for j,(ranking,prueba,clase,si) in enumerate(zip(ordenes,consultas,clases,positivos,strict=True)):
            _,cuantos,recuperados,vp,fp,omitidos,primeros,ap,_=prueba
            tema,total,bien,falsos,_,dudas,_,_=clase
            assert len(ranking)==73 and ranking[:3]==["Ranking",str(j),str(recuperados)]
            assert total==cuantos==len(si) and tema==4+j
            orden=list(map(int,ranking[3:]))
            assert sorted(orden)==list(range(70))
            fuertes=set(orden[:recuperados])
            aciertos=fuertes&si
            assert (vp,fp,omitidos)==(len(aciertos),len(fuertes-si),len(si-fuertes))
            assert int(primeros)==len(set(orden[:total])&si)
            puestos=[p for p,i in enumerate(orden,1) if i in si]
            media=sum(j/p for j,p in enumerate(puestos,1))/total
            assert f"{media:.4f}"==ap
            if nombre=="png320":
                referencia[tema]=aciertos
                faltan=nuevos="—"
            else:
                faltan=len(referencia[tema]-aciertos)
                nuevos=len(aciertos-referencia[tema])
            lineas.append(fila([etiqueta,n,TEMAS[tema][int(english)],f"{vp}/{total}",fp,faltan,nuevos,
                                ap if english else ap.replace(".",","),f"{bien}/{total}",falsos,dudas]))
    return "\n".join(lineas)


def comprobar_resoluciones(datos):
    for idioma,nombre in ((False,"RESULTADOS"),(True,"RESULTS")):
        doc=(base/"manual"/(nombre+".md")).read_text("utf-8")
        assert doc.count(resoluciones(datos,idioma))==1
    print("Búsqueda y etiquetas a distintas resoluciones · 9 órdenes recalculados y 9 clasificaciones cotejadas.")


def comprobar(datos):
    for english,sufijo,manual in [(False,"","RESULTADOS"),(True,".en","RESULTS")]:
        texto=(base/("README"+sufijo+".md")).read_text("utf-8")
        doc=(base/"manual"/(manual+".md")).read_text("utf-8")
        assert doc.count(comparar_juegos(datos,english))==1
        assert doc.count(portada(datos,english))==1
        assert texto.count(comparar_juegos(datos,english,resumen=True))==1
        for grupo in (PRINCIPALES,ADICIONALES,AJUSTE,("juegos",)):
            assert doc.count(tabla(datos,grupo,english))==1
        assert doc.count(componentes(datos,english))==1
    print("G · Clasificación y cola de revisión cotejadas en dos idiomas. Lotes sin sumar variantes.",len(GRUPOS))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Ejecuta sin -O")
    valores={k:(base/"pruebas/evidencia"/(k+".txt")).read_text("utf-8") for k in GRUPOS}
    for en in (False,True):
        print(portada(valores,en),end="\n\n")
        print(componentes(valores,en),end="\n\n")
        print(comparar_juegos(valores,en),end="\n\n")
        for grupo in (PRINCIPALES,ADICIONALES,AJUSTE,("juegos",)):
            print(tabla(valores,grupo,en),end="\n\n")
