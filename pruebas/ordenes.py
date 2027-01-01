"""Las reglas que revisan lo que entiende el asistente. Sin red de lenguaje.

Each row is a situation, what the person wrote, what the model answered (often
on purpose wrong) and the order that must come out. Nothing may act on more
photos than the sentence says, and no phrase may end in a deletion.
"""
import os,sys
sys.path.insert(0,"pfsorter")
os.environ["PFSORTER_LIB"]=os.path.abspath("build/barrera.so")
import asistente as a
from faltas import sin_faltas

CARPETAS="Animales|Perros|Gatos|Loros|Personas|Paisajes|Montaña|Playa y mar|Astrofotografía|Cohetes|Coches|Ordenadores y servidores|Componentes|Cables y conectores|Juegos|Capturas|Memes|Papeles|Recibos|Documentos sensibles|Otros objetos".split("|")
GENTE=["Ana","Abuelo"]
CASOS=(
 # Lo que nadie ha escrito se descarta.
 (0,0,"fotos de sombreros",dict(orden="ver",busca="sombreros",persona="Ana",desde="2020-01-01",tipo="video",calidad="oscura"),dict(orden="ver",fotos="todas",busca="sombreros")),
 (0,0,"abre la carpeta de coches",dict(orden="ver",carpeta="Coches"),dict(orden="ver",fotos="todas",carpeta="Coches")),
 # Buscar no cambia nada aunque la red proponga mover.
 (0,0,"sácame fotos donde haya nieve y montañas de fondo",dict(orden="ver",busca="nieve",carpeta="Montaña"),dict(orden="ver",fotos="todas",busca="nieve y montañas de fondo")),
 (0,0,"enséñame los perros",dict(orden="mover",busca="perros",destino="Perros"),dict(orden="ver")),
 (0,0,"coches rojos pero que no sean de juguete",dict(orden="ver",busca="coches rojos",sin="juguetes"),dict(orden="ver",fotos="todas",busca="coches rojos",sin="juguetes")),
 (0,0,"videos with a dog swimming",dict(orden="ver",busca="perro nadando",tipo="video"),dict(orden="ver",fotos="todas",busca="dog swimming",tipo="video")),
 (0,0,"photos from 2020 of an old lighthouse",dict(orden="ver",busca="faro antiguo",desde="2020-01-01",hasta="2020-12-31"),dict(orden="ver",fotos="todas",busca="old lighthouse",desde="2020-01-01",hasta="2020-12-31")),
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
 (0,0,"crea una carpeta Setup con las fotos de mi escritorio y el monitor",dict(orden="mover",destino="Setup"),dict(orden="mover",fotos="todas",busca="escritorio y el monitor",destino="Setup")),
 (30,0,"crea una carpeta Setup con estas fotos",dict(orden="mover",destino="Setup"),dict(orden="mover",fotos="estas",destino="Setup")),
 (0,0,"mete los vídeos de juegos en Gameplays",dict(orden="mover",busca="juegos",tipo="video"),dict(orden="mover",fotos="todas",carpeta="Juegos",tipo="video",destino="Gameplays")),
 (30,2,"estas son de Telescopios, no de aquí",dict(orden="quitar",fotos="elegidas"),dict(orden="mover",fotos="elegidas",destino="Telescopios")),
 (30,2,"estas no son de aquí",dict(orden="quitar",fotos="elegidas"),dict(orden="quitar",fotos="elegidas")),
 (0,0,"ordena mi carpeta",dict(orden="hablar"),dict(orden="copiar",fotos="todas")),
 (0,0,"ordéname todas las fotos",dict(orden="ver",busca="fotos"),dict(orden="copiar",fotos="todas")),
 (0,0,"ordenadores",dict(orden="ver",busca="ordenadores"),dict(orden="ver",fotos="todas",busca="ordenadores")),
 (0,0,"fotos de mi mesa ordenada",dict(orden="ver",busca="mesa ordenada"),dict(orden="ver",fotos="todas",busca="mesa ordenada")),
 # Lo que la red suelta de la petición vuelve, si es algo que se puede ver.
 (0,0,"memes de gatos",dict(orden="ver",busca="gatos",tipo="video"),dict(orden="ver",fotos="todas",busca="memes de gatos")),
 (0,0,"facturas de 2023",dict(orden="ver",desde="2023-01-01",hasta="2023-12-31"),dict(orden="ver",fotos="todas",busca="facturas",desde="2023-01-01",hasta="2023-12-31")),
 (0,0,"mete los perros y los gatos en Mascotas",dict(orden="mover",carpeta="Perros",destino="Mascotas"),dict(orden="mover",fotos="todas",busca="perros y los gatos",destino="Mascotas")),
 (0,0,"enseñame fotos d mi coxe azul",dict(orden="ver",busca="coche azul"),dict(orden="ver",fotos="todas",busca="coche azul")),
 (0,0,"mueve los documentos que estén en Memes a Papeles",dict(orden="mover",busca="Memes",destino="Papeles"),dict(orden="mover",fotos="todas",busca="documentos",carpeta="Memes",destino="Papeles")),
 (0,0,"selecciona los loros verdes y ponlos en una carpeta que se llame Verdes",dict(orden="mover",busca="loros verdes",destino="Verdes"),dict(orden="mover",fotos="todas",busca="loros verdes",destino="Verdes")),
 (0,0,"lleva los loros verdes a una carpeta llamada Verdes",dict(orden="mover",busca="loros",destino="Verdes"),dict(orden="mover",fotos="todas",busca="loros verdes",destino="Verdes")),
 (30,0,"estas no son gatos",dict(orden="quitar",fotos="estas"),dict(orden="quitar",fotos="estas")),
 (0,0,"fotos pixeladas",dict(orden="ver",calidad="baja"),dict(orden="ver",fotos="todas",calidad="baja")),
 (30,5,"estas cinco no pintan nada aquí",dict(orden="quitar",fotos="elegidas"),dict(orden="quitar",fotos="elegidas")),
 (30,1,"fotos de este verano",dict(orden="ver"),dict(orden="ver")),
 (30,1,"en qué otras fotos salgo yo aquí",dict(orden="misma_persona"),dict(orden="misma_persona",fotos="elegidas")),
 # Nombrar otra cosa no es hablar de lo que hay en pantalla ni de lo elegido.
 (4,0,"cuantas fotos hay de perros",dict(orden="contar",fotos="estas",busca="perros"),dict(orden="contar",fotos="todas",carpeta="Perros")),
 (4,0,"mete las fotos de loros y cohetes en una carpeta llamada Retro",dict(orden="mover",fotos="estas",destino="Retro"),dict(orden="mover",fotos="todas",busca="loros y cohetes",destino="Retro")),
 (4,4,"mete las fotos de loros y cohetes en una carpeta llamada Retro",dict(orden="mover",fotos="elegidas",destino="Retro"),dict(orden="mover",fotos="todas",busca="loros y cohetes",destino="Retro")),
 (4,0,"put the photos of rockets in a folder called Space",dict(orden="mover",fotos="estas",destino="Space"),dict(orden="mover",fotos="todas",busca="rockets",destino="Space")),
 (4,4,"aparta los coches",dict(orden="apartar",fotos="elegidas"),dict(orden="apartar",fotos="todas",carpeta="Coches")),
 (4,0,"y las de noche?",dict(orden="ver",fotos="estas",busca="noche"),dict(orden="ver",fotos="estas",busca="noche")),
 (4,0,"aparta las borrosas",dict(orden="apartar",fotos="estas",calidad="borrosa"),dict(orden="apartar",fotos="estas",calidad="borrosa")),
 (4,2,"muévelas a Viajes",dict(orden="mover",fotos="elegidas",destino="Viajes"),dict(orden="mover",fotos="elegidas",destino="Viajes")),
 (4,0,"guárdalas en una carpeta llamada Retro",dict(orden="mover",destino="Retro"),dict(orden="mover",fotos="estas",destino="Retro")),
 (4,0,"mueve las fotos de pantallas rotas a Averías",dict(orden="mover",fotos="estas",destino="Averías"),dict(orden="mover",fotos="todas",busca="pantallas rotas",destino="Averías")),
 (4,0,"y los loros?",dict(orden="ver",fotos="estas",carpeta="Loros"),dict(orden="ver",fotos="todas",carpeta="Loros")),
 (4,0,"y en la playa?",dict(orden="ver",fotos="estas",busca="playa"),dict(orden="ver",fotos="estas",busca="playa")),
 (4,0,"guarda los mapas antiguos en Mapas",dict(orden="conservar",fotos="estas",destino="Mapas"),dict(orden="mover",fotos="todas",busca="mapas antiguos",destino="Mapas")),
 (4,0,"how many rockets do I have",dict(orden="contar",fotos="estas",busca="rockets"),dict(orden="contar",fotos="todas",busca="rockets")),
 (4,0,"aparta los vídeos",dict(orden="apartar",fotos="estas",tipo="video"),dict(orden="apartar",fotos="estas",tipo="video")),
 (0,0,"busca fotos de noche con estrellas",dict(orden="ver",busca="estrellas"),dict(orden="ver",fotos="todas",busca="noche con estrellas")),
 # Sobre la foto elegida.
 (30,1,"búscame todas las fotos donde salga esta persona",dict(orden="parecidas"),dict(orden="misma_persona",fotos="elegidas")),
 (30,1,"búscame todas las fotos donde salga este ordenador exactamente",dict(orden="ver",texto="ordenador"),dict(orden="parecidas",fotos="elegidas")),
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
        # Lo entendido recoge la petición entera. Nada se calla.
        if r["orden"] in ("ver","contar","mover","quitar","apartar","conservar","desmarcar") and len(debe)>1:
            assert not a.sin_atender(frase,dict(a.VACIA,**debe)),(frase,a.sin_atender(frase,dict(a.VACIA,**debe)))
    # Ninguna orden del programa borra, ni existe una que se llame así.
    assert not [o for o in a.ORDENES if any(x in o for x in ("borr","elimin","delete"))]
    # Una respuesta que no es una orden conocida no hace nada.
    for malo in (None,[],"ver",dict(orden="borrar"),dict(orden="ver",fotos="otras"),dict(orden=3)):
        try:
            r=a.asentar("fotos de gatos",malo,CARPETAS,GENTE)
        except Exception:
            continue
        assert r["orden"] in a.ORDENES and r["fotos"] in a.AMBITOS,(malo,r)
    for frase,entendido,faltan in (("busca coches rojos en la playa de Cádiz",dict(busca="coches rojos"),["playa","Cádiz"]),
                                   ("mete los perros y los gatos en Mascotas",dict(orden="mover",carpeta="Perros",destino="Mascotas"),["gatos"]),
                                   ("aparta las borrosas de Londres",dict(orden="apartar",calidad="borrosa"),["Londres"])):
        assert a.sin_atender(frase,dict(a.VACIA,**dict(dict(orden="ver"),**entendido)))==faltan,(frase,a.sin_atender(frase,dict(a.VACIA,**entendido)))
    for frase,nombre in (("a Viajes","Viajes"),("en la carpeta Mascotas","Mascotas"),("una nueva que se llame Setup","Setup"),
                         ("to a new folder called Trips","Trips"),("no, déjalo",""),("deshaz lo último",""),("¿cuál hay?",""),("busca coches","")):
        assert a.es_nombre(frase)==nombre,(frase,a.es_nombre(frase))
    for frase,n in (("mueve estas tres a otro sitio",3),("aparta estos 12 vídeos",12),("move these two to Trips",2),("mueve estas a Viajes 2019",0),("las de 2019",0),("fotos de un perro",0)):
        assert a.cuantas(frase)==n,(frase,a.cuantas(frase))
    assert a.sin_atender("mueve estas tres a Viajes",dict(a.VACIA,orden="mover",fotos="elegidas",destino="Viajes"))==[]
    for frase,temas in (("perros y gatos",(12,221)),("coches, motos y aviones",(261,262,263)),("dogs or cats",(12,221)),("nieve y montañas",()),("memes de gatos",())):
        assert a.concepto(frase)==(temas,bool(temas)),(frase,a.concepto(frase))
    for frase,si in (("borra las fotos repetidas",True),("aparta las repetidas",True),("aparta los perros",False)):
        assert a.de_repetidas(frase,dict(a.VACIA,orden="apartar",fotos="estas"))==si,frase
    assert a.mala_calidad("coches rojos")==("coches rojos",False)
    assert a.abre_carpeta("abre coches") and a.abre_carpeta("la carpeta de coches") and not a.abre_carpeta("coches")
    # Las faltas corrientes se arreglan. Lo que existe, los nombres y lo que va entre comillas no se toca.
    def limpia(frase):
        return sin_faltas(frase,a.conocidas(),CARPETAS,("María","John"))
    for mal,bien in (("bsuca fotos de cohces rojos","busca fotos de coches rojos"),("muestrame los portatilse","muestrame los portatiles"),
                     ("las fotso de ordenaodres","las fotos de ordenadores"),("kiero ver abiones","quiero ver aviones"),
                     ("fotos de la cuidad","fotos de la ciudad"),("fotos con Jhon en la pisicna","fotos con John en la piscina"),
                     ("show me pictues of dosg","show me pictures of dogs"),("montanas nevaads","montanas nevadas")):
        assert limpia(mal)==bien,(mal,limpia(mal))
    for frase in ("plata y oro","la planta del piso","el pato y el plato","fotos que ponga gaot","«cohce» escrito","las de mi perro Tobi","cuantas fotos hay de las seleccionadas"):
        assert limpia(frase)==frase,(frase,limpia(frase))
    sobran=[(f,limpia(f)) for _,_,f,*_ in CASOS if limpia(f)!=f and "coxe" not in f]
    assert not sobran,sobran
    print("ORDENES_OK ·",len(CASOS),"peticiones")

if __name__=="__main__":
    run()
