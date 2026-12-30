"""F. Comprueba reanudación tras cortar el supervisor en tres puntos distintos."""
from ensayo import *

def prueba(lanzador,en=False):
    with Laboratorio(lanzador) as l:
        for i,k in enumerate(("uno.jpg","dos.jpg","tres.jpg","cuatro.jpg")):
            p=l.fotos/k
            p.write_bytes(foto("JPEG",bool(i%2))+(bytes([i])*1346000))
            os.utime(p,ns=(1300000000000000000+i,1400000000000000000+i))
        previo=mapa(l.fotos)
        ajeno=l.salida/"preexistente"
        ajeno.write_bytes(b"este archivo es ajeno al programa")
        anterior=metadatos(ajeno)
        publicado={}
        for op,n,parciales in (("f_verificada",1,0),("f_parcial",1,1),("f_publicada",2,1),("f_final",4,1)):
            modo=op+("_en" if en else "")
            if op!="f_final":
                l.interrumpir(modo)
            else:
                l.hacer(modo,limite=220)
            assert previo==mapa(l.fotos)
            assert metadatos(ajeno)==anterior
            assert len(list(l.salida.glob("PenguinFrameSorter-*")))==1
            salidas=list(l.salida.rglob("*.jpg"))
            assert len(salidas)==n
            assert len(list(l.salida.rglob("*.parcial")))==parciales
            for p in salidas:
                rama=p.relative_to(l.salida).parts[1:]
                if rama[0]==("Private" if en else "Privadas"):
                    rama=rama[1:]
                assert rama[0]==("Organized" if en else "Organizadas")
                assert rama[-2]==("Unknown date" if en else "Fecha desconocida")
                with os.fdopen(os.open(p,os.O_NOATIME|os.O_RDONLY|os.O_NOFOLLOW),"rb") as f:
                    assert hashlib.file_digest(f,"sha256").digest()==previo[p.name][-1]
                if p in publicado:
                    assert publicado[p]==metadatos(p)
                publicado[p]=metadatos(p)
            print("Verificadas externamente",n,"sin alterar salidas anteriores. Provisionales",parciales,flush=True)
        assert len(list(l.salida.rglob("*.jsonl")))==1
        assert not list(l.trabajo.rglob("*-journal"))
        print("PLAN_OK","EN" if en else "ES","· Sin heredar autorizaciones ni reanudar en otro idioma.")
if __name__=="__main__":
    prueba(sys.argv[1],"--ingles" in sys.argv)
