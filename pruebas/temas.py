"""G · una foto y un vídeo dentro de varios temas. Elección principal por lote."""
from pathlib import Path
import json,sys
from ensayo import Laboratorio,mapa
from pistas import video,jpeg

def run(lanzador):
    with Laboratorio(lanzador) as l:
        piezas={"portada.jpg":jpeg(),"partida.mp4":video("mp4",seg=1.5)}
        for k,b in piezas.items():
            (l.fotos/k).write_bytes(b)
        previo=mapa(l.fotos)
        a=l.hacer("temas_elegir",limite=440)
        assert b"TEMA_ELEGIDO" in a and not list(l.salida.iterdir())
        b=l.hacer("temas_volver",limite=440)
        assert b"TEMA_RECUPERADO" in b and previo==mapa(l.fotos)
        filas=list(l.salida.rglob("*.jsonl"))
        assert len(filas)==1
        destino=filas[0].parent
        m=[json.loads(s) for s in filas[0].read_bytes().splitlines()]
        assert len(m)==2 and all({1,6}<=set(f["categorias"]) and f["verificacion"]=="IDENTICA" for f in m)
        rutas=[p for p in destino.rglob("*") if p.is_file() and p!=filas[0]]
        assert len(rutas)==len(piezas) and {p.name for p in rutas}==piezas.keys()
        for p in rutas:
            assert p.parent.name=="Ocio interactivo" and p.parent.parent.name=="Organizadas"
            assert p.read_bytes()==piezas[p.name]
            if p.suffix==".mp4":
                assert p.relative_to(destino).parts[0]=="Privadas"
        print("Dos temas simultáneos, una salida física por medio. Elección de carpeta, deshacer y reinicio verificados.")
        print("2/2 copias con bytes idénticos y ambas etiquetas en el manifiesto. Vídeo en la rama privada.")
        print("TEMAS_OK")
if __name__=="__main__":
    run(sys.argv[1])
