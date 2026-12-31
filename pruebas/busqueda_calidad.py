#!/usr/bin/python3
"""Measure retrieval, separate from automatic tagging. Offline public test sets.
Mide el orden y las coincidencias de la búsqueda. Ningún ajuste con este lote.
"""
import argparse,ast,os,re
from pathlib import Path
from ensayo import Laboratorio,mapa,no_acceso
from cortes_fauna import clip,TRIOS
from fauna import casos,esperadas

def ensayo(lanzador,videos,equipos,juegos,*,lote_juegos=None):
    if lote_juegos is not None:
        assert juegos and not videos and not equipos and len(set(lote_juegos))==len(lote_juegos)==70
    if equipos or juegos:
        import cotidianas
        if juegos:
            fotos=cotidianas.juegos_reserva() if lote_juegos is None else lote_juegos
            lista=[5]*28+[6]*20+[4]*10+[0]*12
        else:
            fotos,n=cotidianas.equipos("reserva")
            assert n==28 and len(fotos)==81
            lista=[5]*28+[4]*28+[6]*4+[5]*9+[0]*12
        temas={"capturas de pantalla":{4,6},"equipos informáticos":{5},"videojuegos":{6}}
        tipo="Juegos, aplicaciones y controles" if juegos else "Imágenes de equipos y controles"
        op="buscar_juegos" if juegos else "buscar_equipos"
    else:
        fotos=casos("reserva")
        lista=esperadas["reserva"]
        temas={"perro":{12},"loros":{13},"aves":{13,14}}
        tipo="Vídeos sintéticos" if videos else "Fotos CC0"
        op="buscar_tramos" if videos else "buscar_fauna"
    assert len(fotos)==len(lista)
    indices=TRIOS if videos else [(i,) for i in range(len(lista))]
    with Laboratorio(lanzador) as l:
        for i,ids in enumerate(indices):
            w,h=((176,144),(320,240),(640,360),(360,640))[i%4]
            datos=clip(fotos,ids,w,h) if videos else fotos[i]
            (l.fotos/f"{i:03}.dat").write_bytes(datos)
        fuera=l.fotos/"Excluida"
        fuera.mkdir()
        (fuera/"otro.jpg").write_bytes(fotos[0])
        antes=mapa(l.base)
        with no_acceso([fuera,fuera/"otro.jpg",l.trabajo,l.salida]):
            s=l.hacer(op,limite=2600).decode()
        assert "MEDIR_BUSQUEDA_OK" in s.splitlines() and mapa(l.base)==antes
        muestras,=re.findall(r"^\['muestras', ([0-9]{1,4})\]$",s,re.M)
        assert len(indices)<=int(muestras)<=len(indices)*7
        print(tipo,len(indices),"· muestras",muestras)
        medidos=set()
        for linea in s.splitlines():
            if not linea.startswith("['orden',"):
                continue
            assert len(linea)<1200 and re.fullmatch(r"\['orden', [0-2], [0-9]{1,2}, \[[0-9, ]+\], \[[0-9, ]*\]\]",linea)
            _,k,m,orden,tramos=ast.literal_eval(linea)
            assert sorted(orden)==list(range(len(indices))) and 0<=m<=len(orden) and k not in medidos
            assert len(tramos)==(len(indices) if videos else 0)
            medidos.add(k)
            if lote_juegos is not None:
                # Fixed, non-identifying public fixture indices. Let the independent
                # report recompute threshold counts, rank metrics and omissions.
                print("Ranking",k,m,*orden)
            nombre,tags=list(temas.items())[k]
            positivos={i for i,t in enumerate(indices) if any(lista[c] in tags for c in t)}
            aciertos=set(orden[:m])&positivos
            n=len(positivos)
            correctos=sum(i in positivos for i in orden[:n])
            ap=sum(sum(uno in positivos for uno in orden[:j])/j
                 for j,i in enumerate(orden,1) if i in positivos)/n
            print(nombre,"· conocidos",n,"· cercanos",m,"· aciertos",len(aciertos),
                    "· falsos positivos",m-len(aciertos),"· omitidos",n-len(aciertos))
            print("Aciertos en los primeros",n,"·",correctos,"· precisión media de recuperación %.4f"%ap)
            if videos:
                tramos_bien=sum(lista[indices[j][u]] in tags for j,u in zip(orden,tramos) if j in positivos)
                print("Tramos elegidos con el tema",tramos_bien,"de",n)
        assert medidos=={0,1,2}
        print("ORDEN_IA_OK · Una lectura de análisis, dos cambios de tema y una exclusión sin actividad.")
        print("Sin catálogo en disco, sin exportación y originales sin cambios.",
              "30 programas nuevos y 40 controles compartidos." if juegos else
              "Misma reserva que la evaluación de equipos." if equipos else "Misma reserva que la evaluación de fauna.")

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el laboratorio aislado")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador",type=Path)
    tipo=parser.add_mutually_exclusive_group()
    tipo.add_argument("--videos",action="store_true")
    tipo.add_argument("--equipos",action="store_true")
    tipo.add_argument("--juegos",action="store_true")
    args=parser.parse_args()
    ensayo(args.lanzador.resolve(),args.videos,args.equipos,args.juegos)
