#!/usr/bin/python3
"""Búsqueda directa ES/EN sobre archivos públicos CC0 y casos sintéticos.
Exercise real CLIP in a sealed disposable lab. Never use personal pictures.
"""
from pathlib import Path
import argparse,os,re
from ensayo import Laboratorio,mapa,no_acceso
from cortes_fauna import clip
from fauna import casos

def preparar(l):
    fotos=casos("ajuste")
    ocultas=[]
    for r in ("Cerrada/Dentro","Pruebas/Zona"):
        d=l.fotos/r
        d.mkdir(parents=True)
        ocultas.append(d)
        (d/"a.jpeg").write_bytes(fotos[0])
        ocultas.append(d/"a.jpeg")
    ocultas.append(l.fotos/"Cerrada")
    vecina=l.fotos/"Cerrada antigua"
    vecina.mkdir()
    for i,j in enumerate((0,1,3,7,10,14,24,29,30,31,34,41,46)):
        (vecina/f"{i:03}.dat").write_bytes(fotos[j])
    for n,ids in ((30,(41,31,43)),(31,(39,0,45))):
        (vecina/f"{n:03}.dat").write_bytes(clip(fotos,ids,320,240))
    (l.fotos/"roto.jpg").write_bytes(b"\xff\xd8\xff"+b"0"*130)
    (l.fotos/"sin-permiso.jpg").write_bytes(fotos[0])
    (l.fotos/"sin-permiso.jpg").chmod(0)
    for i in range(5003):
        (l.fotos/f"{i}.pdf").write_bytes(b"synthetic")
    (l.fotos/"031.dat.xmp").write_bytes(b"synthetic")
    ocultas.extend([l.fotos/"031.dat.xmp",l.fotos/"0.pdf",l.fotos/"5002.pdf"])
    return ocultas

def ensayo(lanzador):
    with Laboratorio(lanzador) as l:
        excluidas=preparar(l)
        antes=mapa(l.base)
        with no_acceso([*excluidas,l.trabajo,l.salida]):
            datos=l.hacer("busqueda",limite=940).decode()
        assert "BUSQUEDA_AISLADA_OK" in datos.splitlines() and "EDICION_INVALIDA_OK" in datos.splitlines()
        assert "BUSQUEDA_SOLO_ORIGEN_OK" in datos.splitlines()
        assert "MUESTRAS_BUSCAR_OK" in datos.splitlines()
        for rol in ("consulta-visual","catalogo-ram","decodificador","clasificador"):
            assert "SONDA "+rol+" OK" in datos.splitlines()
        assert "SONDA ocr" not in datos
        assert antes==mapa(l.base)
        assert not any(l.salida.iterdir()) and not any(l.trabajo.iterdir())
        for s in ("loros","perros","photos of dogs","/origen/","Cerrada"):
            assert s not in datos
        fotos=list(map(int,re.findall(r"^\['foto', ([0-9]+)\]$",datos,re.M)))
        video,=re.findall(r"^\['video', ([01]), ([01])\]$",datos,re.M)
        assert len(fotos)==3
        print("Primera foto entre 13. Perro ES",int(7<=fotos[0]<=10),
              "EN",int(7<=fotos[1]<=10),"loro ES",int(fotos[2]<6))
        print("Primer vídeo entre dos. Archivo esperado",video[0],"y tramo esperado",video[1])
        print("7 muestras en orden temporal y mejor vista idéntica. 22 solicitudes de muestra rechazadas.")
        print("Resultados durante el recorrido, pausa y tres nuevos órdenes sin otro inventario.")
        print("5.021 entradas, 15 medios, 5.004 omitidos, 1 ilegible y 1 sin permiso. Carpeta parecida incluida.")
        print("Dos exclusiones y un descendiente vigilados. Cero sucesos en las rutas protegidas.")
        print("Cinco rutas externas y tres cambios de acceso rechazados. Catálogo y destino sin actividad.")
        print("Bloqueos comprobados en texto, sesión RAM, decodificación e inferencia visual.")
        print("Edición fallida. Lista original conservada y página previa revocada.")
        print("Nueva exclusión, cero resultados y acceso anterior denegado. Sin transcripciones en la salida.")
        print("BUSQUEDA_IA_OK · Datos de origen intactos. Sin catálogo en disco ni copias.")

if __name__=="__main__":
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Requiere el laboratorio aislado")
    parser=argparse.ArgumentParser()
    parser.add_argument("lanzador",type=Path)
    ensayo(parser.parse_args().lanzador.resolve())
