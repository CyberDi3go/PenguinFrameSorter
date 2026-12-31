"""Verify the search evidence and the two public tables against each other.
Las cifras son de pruebas pequeñas y no miden reconocimiento de identidades.
"""
from pathlib import Path
import re

base=Path(__file__).resolve().parents[1]
fauna=("perro","loros","aves")
# Fixed totals come from the labels recorded before evaluation, never the predictions.
GRUPOS={
    "fauna":("Fotos CC0",57,57,fauna,(8,22,33),("Fotos","Photos")),
    "tramos":("Vídeos sintéticos",16,112,fauna,(8,12,12),("Vídeos","Clips")),
    "juegos":("Juegos, aplicaciones y controles",70,70,
               ("capturas de pantalla","equipos informáticos","videojuegos"),(30,28,20),("Juegos","Games")),
    "equipos":("Imágenes de equipos y controles",81,81,
               ("capturas de pantalla","equipos informáticos","videojuegos"),(32,37,4),("Equipos","Hardware")),
}


def medidas(grupo,previo=False,*,contenido=None):
    assert not previo or grupo=="equipos"
    video=grupo=="tramos"
    tipo,cantidad,muestras,nombres,totales,_=GRUPOS[grupo]
    p=base/"pruebas/evidencia"/("buscar-"+grupo+("-previo" if previo else "")+".txt")
    lineas=(p.read_text("utf-8") if contenido is None else contenido).splitlines()
    assert len(lineas)==4+len(nombres)*(3 if video else 2) and lineas[0]=="buscar_"+grupo+" OK"
    assert lineas[-2].startswith("ORDEN_IA_OK") and "originales sin cambios" in lineas[-1]
    assert lineas[1]==f"{tipo} {cantidad} · muestras {muestras}"
    for j,k in enumerate(nombres):
        a=j*(3 if video else 2)+2
        n,m,t,fp,fn=map(int,re.fullmatch(k+r" · conocidos (\d+) · cercanos (\d+) · aciertos (\d+) · falsos positivos (\d+) · omitidos (\d+)",lineas[a]).groups())
        tope,ok,ap=re.fullmatch(r"Aciertos en los primeros (\d+) · (\d+) · precisión media de recuperación ([01]\.\d{4})",lineas[a+1]).groups()
        assert n==int(tope)==t+fn and t+fp==m and 0<=t<=n
        assert n==totales[j] and max(n,m)<=cantidad
        assert 0<=int(ok)<=n and 0<=float(ap)<=1
        assert fp<=cantidad-n
        if n<=m:
            assert int(ok)<=t<=int(ok)+m-n
        else:
            assert t<=int(ok)<=t+n-m
        escena="—"
        if video:
            tramos,total=map(int,re.fullmatch(r"Tramos elegidos con el tema (\d+) de (\d+)",lineas[a+2]).groups())
            assert n==total and 0<=tramos<=total
            escena=f"{tramos}/{total}"
        yield k,n,m,t,fp,fn,ok,ap,escena

def tabla(en):
    lineas=[]
    for grupo in GRUPOS:
        tipo=GRUPOS[grupo][-1][int(en)]
        for k,n,m,t,fp,fn,ok,ap,escena in medidas(grupo):
            precision=f"{100*t/m:.1f}%" if m else "—"
            cobertura=f"{100*t/n:.1f}%"
            if not en:
                precision,cobertura,ap=(s.replace(".",",") for s in (precision,cobertura,ap))
            lineas.append(f"| {tipo} | {k} | {t}/{m} | {fp} | {fn} | {precision} | {cobertura} | {ok}/{n} | {ap} | {escena} |")
    return "\n".join(lineas)

def comprobar():
    inicial=list(medidas("equipos",True))
    actual=list(medidas("equipos"))
    # Las otras consultas no cambiaron. Es el mismo lote de 81 controles.
    assert inicial[:2]==actual[:2]
    assert inicial[2][1:8]==(4,2,0,2,4,"0","0.0966")
    assert actual[2][1:8]==(4,5,3,2,1,"3","0.8750")
    juegos=list(medidas("juegos"))
    assert juegos[2][1:8]==(20,17,16,1,4,"16","0.9161")
    for sufijo,nombre,decimal in (("","RESULTADOS",","),(".en","RESULTS",".")):
        doc=(base/"manual"/(nombre+".md")).read_text()
        assert all(t.replace(".",decimal) in doc for t in ("0.0966","0.8750","0.9161"))
        portada=(base/("README"+sufijo+".md")).read_text()
        for marca in ("buscar-equipos-previo.txt","buscar-juegos.txt","buscar-equipos.txt"):
            assert marca in doc
        assert "(manual/"+nombre+".md)" in portada and "(manual/BUSCAR.md#" in portada
    texto=(base/"manual/BUSCAR.md").read_text()
    es,en=texto.split("\n## English\n")
    assert es.count(tabla(False))==en.count(tabla(True))==1
    print("TABLAS_BUSQUEDA_OK · 2 idiomas. Grupos comprobados sin sumar controles.",len(GRUPOS))

if __name__=="__main__":
    comprobar()
