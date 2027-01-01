"""Las reglas que revisan lo que entiende el asistente. Sin red de lenguaje.

Each row is a situation, what the person wrote, what the model answered (often
on purpose wrong) and the order that must come out. Nothing may act on more
photos than the sentence says, and no phrase may end in a deletion.
"""
import os,sys
sys.path.insert(0,"pfsorter")
import asistente as a

CARPETAS="Animales|Perros|Gatos|Loros|Personas|Paisajes|Montaña|Playa y mar|Astrofotografía|Cohetes|Coches|Ordenadores y servidores|Componentes|Cables y conectores|Juegos|Capturas|Memes|Papeles|Recibos|Documentos sensibles|Otros objetos".split("|")
GENTE=["Ana","Abuelo"]
CASOS=(
 # Lo que nadie ha escrito se descarta.
 (0,0,"fotos de sombreros",dict(orden="ver",busca="sombreros",persona="Ana",desde="2020-01-01",tipo="video",calidad="oscura"),dict(orden="ver",fotos="todas",busca="sombreros")),
 (0,0,"abre la carpeta de coches",dict(orden="ver",carpeta="Coches"),dict(orden="ver",fotos="todas",carpeta="Coches")),
 # Buscar no cambia nada aunque la red proponga mover.
 (0,0,"sácame fotos donde haya nieve y montañas de fondo",dict(orden="ver",busca="nieve",carpeta="Montaña"),dict(orden="ver",fotos="todas",busca="nieve y montañas de fondo")),
 (0,0,"enséñame los perros",dict(orden="mover",busca="perros",destino="Perros"),dict(orden="ver")),
 # Calidad.
 (0,0,"fotos de la luna con poco detalle",dict(orden="ver",busca="luna con poco detalle"),dict(orden="ver",fotos="todas",busca="luna",calidad="baja")),
 (0,0,"fotos de astrofotografía con baja calidad",dict(orden="ver",carpeta="Astrofotografía",calidad="pequeña"),dict(orden="ver",fotos="todas",carpeta="Astrofotografía",calidad="baja")),
 (0,0,"un coche oscuro",dict(orden="ver",busca="coche oscuro",calidad="oscura"),dict(orden="ver",fotos="todas",busca="coche oscuro")),
 # Lo que pone dentro.
 (0,0,"documentos donde ponga garantía",dict(orden="ver",busca="garantía"),dict(orden="ver",fotos="todas",texto="garantía")),
 (0,0,"búscame un documento que hable de un préstamo",dict(orden="ver",busca="préstamo"),dict(orden="ver",fotos="todas",texto="préstamo")),
 # Borrar no existe. Se aparta, y solo lo que se dice.
 (0,0,"borra las fotos oscuras",dict(orden="apartar",calidad="oscura"),dict(orden="apartar",fotos="todas",calidad="oscura")),
 (30,4,"elimínalas",dict(orden="apartar"),dict(orden="apartar",fotos="elegidas")),
 (30,0,"elimínalas",dict(orden="apartar",fotos="todas"),dict(orden="apartar",fotos="estas")),
 # Con varias elegidas, «de estas» son ellas y solo las que cumplen.
 (30,6,"de estas aparta las borrosas",dict(orden="apartar",fotos="estas",calidad="borrosa"),dict(orden="apartar",fotos="elegidas",calidad="borrosa")),
 (30,6,"de las seleccionadas pasa las que salga un perro a Perros",dict(orden="mover",fotos="todas",busca="perro",destino="Perros"),dict(orden="mover",fotos="elegidas",busca="perro",destino="Perros")),
 (30,3,"estas muévelas a Viajes",dict(orden="mover",fotos="estas",destino="Viajes"),dict(orden="mover",fotos="elegidas",destino="Viajes")),
 (30,3,"mueve todas las de la pantalla a Viajes",dict(orden="mover",fotos="estas",destino="Viajes"),dict(orden="mover",fotos="estas",destino="Viajes")),
 (30,0,"de estas enséñame las que salga un árbol",dict(orden="ver",fotos="estas",busca="árbol"),dict(orden="ver",fotos="estas",busca="árbol")),
 # Sobre la foto elegida.
 (30,1,"búscame todas las fotos donde salga esta persona",dict(orden="parecidas"),dict(orden="misma_persona",fotos="elegidas")),
 (30,1,"busca este ordenador exactamente",dict(orden="misma_persona"),dict(orden="parecidas",fotos="elegidas")),
)

def run():
    for pantalla,elegidas,frase,red,debe in CASOS:
        r={k:v for k,v in a.asentar(frase,red,CARPETAS,GENTE,elegidas,pantalla,"2027-01-01").items() if v}
        if "fotos" not in debe:
            r.pop("fotos",None)
        if debe==dict(orden="ver"):
            r={"orden":r["orden"]}
        assert r==debe,(frase,r,debe)
    # Ninguna orden del programa borra, ni existe una que se llame así.
    assert not [o for o in a.ORDENES if any(x in o for x in ("borr","elimin","delete"))]
    # Una respuesta que no es una orden conocida no hace nada.
    for malo in (None,[],"ver",dict(orden="borrar"),dict(orden="ver",fotos="otras"),dict(orden=3)):
        try:
            r=a.asentar("fotos de gatos",malo,CARPETAS,GENTE)
        except Exception:
            continue
        assert r["orden"] in a.ORDENES and r["fotos"] in a.AMBITOS,(malo,r)
    assert a.mala_calidad("coches rojos")==("coches rojos",False)
    assert a.abre_carpeta("abre coches") and a.abre_carpeta("la carpeta de coches") and not a.abre_carpeta("coches")
    print("ORDENES_OK ·",len(CASOS),"peticiones")

if __name__=="__main__":
    run()
