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
GENTE=["Ana","Abuelo","María José"]
# La red solo ha acertado el verbo, o ni eso. Lo demás lo dice la frase.
SOLAS=(
 (30,3,"son capturas","copiar",dict(orden="mover",fotos="elegidas",destino="Capturas")),
 (30,1,"who is this","llamar",dict(orden="mirar",fotos="elegidas")),
 (30,1,"¿quién es?","llamar",dict(orden="mirar",fotos="elegidas")),
 (0,0,"junio del año pasado","ver",dict(orden="ver",fotos="todas",desde="2026-06-01",hasta="2026-06-30")),
 (0,0,"last year in june","ver",dict(orden="ver",fotos="todas",desde="2026-06-01",hasta="2026-06-30")),
 (0,0,"algún mapa","hablar",dict(orden="ver",fotos="todas",busca="mapa")),
 (0,0,"buenas noches","hablar",dict(orden="hablar",fotos="todas")),
 (0,0,"lo último que he hecho","deshacer",dict(orden="ver",fotos="todas")),
 (30,0,"deshaz lo último","deshacer",dict(orden="deshacer",fotos="todas")),
 (0,0,"quiero que me organices todas las fotos","hablar",dict(orden="copiar",fotos="todas")),
 (30,0,"las borrosas fuera","apartar",dict(orden="apartar",fotos="todas",calidad="borrosa")),
 (30,0,"los memes fuera","apartar",dict(orden="apartar",fotos="todas",carpeta="Memes")),
 (30,0,"borra las que no sirvan","apartar",dict(orden="apartar",fotos="todas")),
 (30,0,"bórralas que no las necesito","apartar",dict(orden="apartar",fotos="estas")),
 (30,0,"quita las que no son perros","quitar",dict(orden="quitar",fotos="estas",sin="perros")),
 (30,0,"las que no tienen perros fuera","quitar",dict(orden="quitar",fotos="estas",sin="perros")),
 (30,0,"quita las que no van aquí","quitar",dict(orden="quitar",fotos="todas")),
 (30,0,"mueve los que no son gatos a Otros animales","mover",dict(orden="mover",fotos="estas",sin="gatos",destino="Otros animales")),
 (0,0,"las que no tengan perros","ver",dict(orden="ver",fotos="todas",sin="perros")),
 (0,0,"las que no se ven bien","ver",dict(orden="ver",fotos="todas",calidad="baja")),
 (30,0,"hay perros aquí?","ver",dict(orden="ver",fotos="estas",busca="perros")),
 (0,0,"hay perros aquí?","ver",dict(orden="ver",fotos="todas",busca="perros")),
 (30,0,"mueve las que están en pantalla a Viajes","mover",dict(orden="mover",fotos="estas",destino="Viajes")),
 (30,0,"cuántos gatos hay aquí","contar",dict(orden="contar",fotos="estas",busca="gatos")),
 (30,4,"mándalas a Viajes","mover",dict(orden="mover",fotos="elegidas",destino="Viajes")),
 (30,4,"todas estas son de Recibos","mover",dict(orden="mover",fotos="elegidas",destino="Recibos")),
 (0,0,"fotos del 2023/05/10","ver",dict(orden="ver",fotos="todas",desde="2023-05-10",hasta="2023-05-10")),
 (0,0,"fotos del 5-10 de mayo","ver",dict(orden="ver",fotos="todas",desde="2026-05-05",hasta="2026-05-10")),
 (0,0,"fotos del 10-5","ver",dict(orden="ver",fotos="todas",desde="2026-05-10",hasta="2026-05-10")),
 (0,0,"la primera semana de agosto de 2022","ver",dict(orden="ver",fotos="todas",desde="2022-08-01",hasta="2022-08-07")),
 (0,0,"gatos a mediados de junio","ver",dict(orden="ver",fotos="todas",busca="gatos",desde="2026-06-11",hasta="2026-06-20")),
 (0,0,"primer trimestre de 2023","ver",dict(orden="ver",fotos="todas",desde="2023-01-01",hasta="2023-03-31")),
 (0,0,"fotos de mandalas","ver",dict(orden="ver",fotos="todas",busca="mandalas")),
 (0,0,"echa un vistazo a los perros","ver",dict(orden="ver",fotos="todas",busca="perros")),
 (0,0,"fotos del 3 al 10 de julio de 2023","ver",dict(orden="ver",fotos="todas",desde="2023-07-03",hasta="2023-07-10")),
 (0,0,"photos from july 4th 2022","ver",dict(orden="ver",fotos="todas",desde="2022-07-04",hasta="2022-07-04")),
 (0,0,"de 2024 en adelante","ver",dict(orden="ver",fotos="todas",desde="2024-01-01")),
 (0,0,"desde 2020 hasta hoy","ver",dict(orden="ver",fotos="todas",desde="2020-01-01")),
 (0,0,"Ana","hablar",dict(orden="ver",fotos="todas",persona="Ana")),
 (0,0,"Perros","hablar",dict(orden="ver",fotos="todas",carpeta="Perros")),
 (30,0,"quita todas las capturas","quitar",dict(orden="apartar",fotos="todas",carpeta="Capturas")),
 (30,0,"mueve todos los gatos a Viajes","mover",dict(orden="mover",fotos="todas",carpeta="Gatos",destino="Viajes")),
 (0,0,"deshazte de los tickets viejos","deshacer",dict(orden="apartar",fotos="todas",busca="tickets viejos")),
 (30,1,"no es un perro, es una captura","mover",dict(orden="mover",fotos="elegidas",destino="Capturas")),
 (30,3,"ponlas donde los perros","mover",dict(orden="mover",fotos="elegidas",destino="Perros")),
 (30,3,"quiero que estén en Viajes","ver",dict(orden="mover",fotos="elegidas",destino="Viajes")),
 (30,3,"tíralas","apartar",dict(orden="apartar",fotos="elegidas")),
 (30,2,"es mi padre","mirar",dict(orden="llamar",fotos="elegidas",destino="Padre")),
 (30,2,"these are photos of John","mirar",dict(orden="llamar",fotos="elegidas",destino="John")),
 (30,0,"más antiguas primero","ver",dict(orden="ver",fotos="estas")),
 (30,0,"solo fotos","ver",dict(orden="ver",fotos="estas",tipo="foto")),
 (30,0,"vuelve a enseñármelas todas","ver",dict(orden="ver",fotos="todas")),
 (30,0,"vuelve a dejarlo como antes","ver",dict(orden="deshacer",fotos="todas")),
 (0,0,"fotos del iPhone","ver",dict(orden="ver",fotos="todas",busca="iPhone")),
 # Un cambio nunca coge más de lo que dice la frase.
 (0,0,"borra los vídeos de más de 2 años","apartar",dict(orden="apartar",fotos="todas",tipo="video",hasta="2025-01-01")),
 (0,0,"borra los vídeos de más de 5 minutos","apartar",dict(orden="apartar",fotos="todas",tipo="video")),
 (0,0,"photos older than 3 years","ver",dict(orden="ver",fotos="todas",hasta="2024-01-01")),
 (0,0,"fotos de niños de más de 3 años","ver",dict(orden="ver",fotos="todas",busca="niños de más de 3 años")),
 (0,0,"fotos donde no salga Ana","ver",dict(orden="ver",fotos="todas",sin="Ana")),
 (0,0,"en la playa sin Ana ni el abuelo","ver",dict(orden="ver",fotos="todas",busca="playa",sin="Ana, Abuelo")),
 (0,0,"fiestas sin gatos ni Ana","ver",dict(orden="ver",fotos="todas",busca="fiestas",sin="Ana, gatos")),
 (0,0,"Ana sola en la playa","ver",dict(orden="ver",fotos="todas",persona="Ana",busca="playa")),
 (0,0,"fotos verticales de flores","ver",dict(orden="ver",fotos="todas",busca="flores")),
 (0,0,"fotos de antes de la navidad de 2022","ver",dict(orden="ver",fotos="todas",hasta="2022-12-19")),
 (0,0,"desde el verano de 2020","ver",dict(orden="ver",fotos="todas",desde="2020-06-21")),
 (0,0,"perros hasta finales de 2021","ver",dict(orden="ver",fotos="todas",busca="perros",hasta="2021-12-31")),
 (0,0,"fotos del último mes","ver",dict(orden="ver",fotos="todas",desde="2026-12-01",hasta="2027-01-01")),
 (0,0,"fotos de antes de ayer","ver",dict(orden="ver",fotos="todas",desde="2026-12-30",hasta="2026-12-30")),
 (0,0,"fotos del día 5","ver",dict(orden="ver",fotos="todas",desde="2026-12-05",hasta="2026-12-05")),
 (0,0,"fotos de la nochebieja de 2024","ver",dict(orden="ver",fotos="todas",desde="2024-12-31",hasta="2025-01-01")),
 (0,0,"quiero ver las de la nochevieja pasada","ver",dict(orden="ver",fotos="todas",desde="2026-12-31",hasta="2027-01-01")),
 (0,0,"fotos de gatos de hace dos años","ver",dict(orden="ver",fotos="todas",busca="gatos",desde="2025-01-01",hasta="2025-12-31")),
 (0,0,"las de la playa de los últimos 3 meses","ver",dict(orden="ver",fotos="todas",busca="playa",desde="2026-10-01",hasta="2027-01-01")),
 (0,0,"fotos de los años 90","ver",dict(orden="ver",fotos="todas",desde="1990-01-01",hasta="1999-12-31")),
 (0,0,"cats from last summer","ver",dict(orden="ver",fotos="todas",busca="cats",desde="2026-06-21",hasta="2026-09-22")),
 (0,0,"put beach photos into Summer","mover",dict(orden="mover",fotos="todas",busca="beach",destino="Summer")),
 (0,0,"ver solo las capturas de pantalla","ver",dict(orden="ver",fotos="todas",carpeta="Capturas")),
 (0,0,"gatos que no sean negros","ver",dict(orden="ver",fotos="todas",busca="gatos",sin="negros")),
 (0,0,"fotos que no sean oscuras","ver",dict(orden="ver",fotos="todas")),
 (0,0,"busca la captura en la que sale la contraseña del wifi","ver",dict(orden="ver",fotos="todas",texto="contraseña del wifi")),
 (0,0,"en cuántas sale Ana","ver",dict(orden="contar",fotos="todas",persona="Ana")),
 (0,0,"quiero una carpeta que se llame Londres 2019 con las fotos de Londres","mover",dict(orden="mover",fotos="todas",busca="Londres",destino="Londres 2019")),
 (30,0,"crea un álbum Navidad con todo esto","copiar",dict(orden="mover",fotos="estas",destino="Navidad")),
 (30,4,"a la papelera","apartar",dict(orden="apartar",fotos="elegidas")),
 (30,2,"estas son del Abuelo","mover",dict(orden="llamar",fotos="elegidas",destino="Abuelo")),
 (30,1,"está mal colocada, es un loro","mover",dict(orden="mover",fotos="elegidas",destino="Loros")),
 (0,0,"quiero una carpeta Obras con las fotos de andamios y grúas","ver",dict(orden="mover",fotos="todas",busca="andamios y grúas",destino="Obras")),
 (30,0,"sin los vídeos","ver",dict(orden="ver",fotos="estas",tipo="foto")),
 (0,0,"todo lo de 2020 menos las fotos","ver",dict(orden="ver",fotos="todas",tipo="video",desde="2020-01-01",hasta="2020-12-31")),
 (30,3,"son capturas","quitar",dict(orden="mover",fotos="elegidas",destino="Capturas")),
 (30,3,"esto es la playa","mirar",dict(orden="mover",fotos="elegidas",destino="Playa y mar")),
 (30,3,"llévalas a la playa","mover",dict(orden="mover",fotos="elegidas",destino="Playa y mar")),
 (30,1,"es el abuelo","mirar",dict(orden="llamar",fotos="elegidas",destino="Abuelo")),
 (40,4,"estas cuatro son de mi abuela","conservar",dict(orden="llamar",fotos="elegidas",destino="Abuela")),
 (40,1,"this is my brother","mirar",dict(orden="llamar",fotos="elegidas",destino="Brother")),
 (40,0,"no, esas no","ver",dict(orden="hablar",fotos="todas")),
 (40,0,"no son esas","ver",dict(orden="hablar",fotos="todas")),
 (0,0,"la foto donde se lee \"Calle Mayor\"","ver",dict(orden="ver",fotos="todas",texto="Calle Mayor")),
 (0,0,"qué fotos tengo que se vean fatal","ver",dict(orden="ver",fotos="todas",calidad="baja")),
 (30,1,"esto no es un perro","quitar",dict(orden="quitar",fotos="elegidas")),
 (30,2,"estas no son de Ana","quitar",dict(orden="quitar",fotos="elegidas",persona="Ana")),
 (0,0,"mete en Motos las fotos de motos","mover",dict(orden="mover",fotos="todas",busca="motos",destino="Motos")),
 (0,0,"en la carpeta Motos mete las fotos de motos","mover",dict(orden="mover",fotos="todas",busca="motos",destino="Motos")),
 (30,0,"dame solo las borrosas","ver",dict(orden="ver",fotos="estas",calidad="borrosa")),
 (30,5,"mételas en una carpeta que se llame Cumple Ana 2022","mover",dict(orden="mover",fotos="elegidas",destino="Cumple Ana 2022")),
 (30,5,"estas van con los ordenadores","mover",dict(orden="mover",fotos="elegidas",destino="Ordenadores y servidores")),
 (30,1,"este es Carlos, mi hermano","mirar",dict(orden="llamar",fotos="elegidas",destino="Carlos")),
 (30,1,"búscame más fotos suyas","parecidas",dict(orden="misma_persona",fotos="elegidas")),
 (0,0,"photos of cars that aren't red","ver",dict(orden="ver",fotos="todas",busca="cars",sin="red")),
 (0,0,"make a folder called Garden with the flower photos","mover",dict(orden="mover",fotos="todas",busca="flower",destino="Garden")),
 (0,0,"crea una carpeta que se llame Setas con las fotos de setas","mover",dict(orden="mover",fotos="todas",busca="setas",destino="Setas")),
 (30,1,"his name is Peter","mirar",dict(orden="llamar",fotos="elegidas",destino="Peter")),
 (30,1,"esta no es Ana","llamar",dict(orden="quitar",fotos="elegidas",persona="Ana")),
 (30,1,"no es Ana, es el abuelo","ver",dict(orden="llamar",fotos="elegidas",destino="Abuelo")),
 (30,1,"no es Ana?","mirar",dict(orden="mirar",fotos="elegidas")),
 (30,1,"es un gato?","mirar",dict(orden="mirar",fotos="elegidas")),
 (0,0,"fotos de gatos que no estén borrosas","ver",dict(orden="ver",fotos="todas",busca="gatos")),
 (0,0,"dame 5 fotos de gatos","ver",dict(orden="ver",fotos="todas",busca="gatos",cuantas=5)),
 (0,0,"enséñame las 20 últimas","ver",dict(orden="ver",fotos="todas",cuantas=20)),
 (0,0,"aparta todas las capturas borrosas","apartar",dict(orden="apartar",fotos="todas",carpeta="Capturas",calidad="borrosa")),
 (0,0,"find pictures with snow but no people","ver",dict(orden="ver",fotos="todas",busca="snow",sin="people")),
 (30,0,"y sin gente?","ver",dict(orden="ver",fotos="estas",sin="gente")),
 (30,4,"son de la montaña","ver",dict(orden="mover",fotos="elegidas",destino="Montaña")),
 (30,4,"ponlas con los coches","mover",dict(orden="mover",fotos="elegidas",destino="Coches")),
 (0,0,"haz una carpeta Setas con las fotos de setas","mover",dict(orden="mover",fotos="todas",busca="setas",destino="Setas")),
 (0,0,"fotos de Ana en la nieve","ver",dict(orden="ver",fotos="todas",persona="Ana",busca="nieve")),
 (0,0,"fotos de María José y Ana juntas","ver",dict(orden="ver",fotos="todas",persona="María José")),
 (0,0,"cuantas fotos hay en Perros","contar",dict(orden="contar",fotos="todas",carpeta="Perros")),
 (0,0,"todo lo de 2019 menos las capturas","ver",dict(orden="ver",fotos="todas",sin="capturas",desde="2019-01-01",hasta="2019-12-31")),
 (0,0,"ponme las fotos movidas aparte","apartar",dict(orden="apartar",fotos="todas",calidad="borrosa")),
 (30,0,"solo los vídeos","ver",dict(orden="ver",fotos="estas",tipo="video")),
 (30,0,"cuántas son","contar",dict(orden="contar",fotos="estas")),
 (30,1,"ponle de nombre Lucía","llamar",dict(orden="llamar",fotos="elegidas",destino="Lucía")),
 (30,2,"estas dos son de ana","ver",dict(orden="llamar",fotos="elegidas",destino="Ana")),
 (30,5,"no son gatos, son perros","quitar",dict(orden="mover",fotos="elegidas",destino="Perros")),
 (0,0,"perros pero que no salga gente","ver",dict(orden="ver",fotos="todas",busca="perros",sin="gente")),
 (0,0,"montañas nevadas sin esquiadores de 2019","ver",dict(orden="ver",fotos="todas",busca="montañas nevadas",sin="esquiadores",desde="2019-01-01",hasta="2019-12-31")),
 (0,0,"playas donde no haya nadie","ver",dict(orden="ver",fotos="todas",busca="playas",sin="gente")),
 (0,0,"street photos without cars","ver",dict(orden="ver",fotos="todas",busca="street",sin="cars")),
 (0,0,"vídeos donde salgan delfines","ver",dict(orden="ver",fotos="todas",tipo="video",busca="delfines")),
 (0,0,"cuántos vídeos tengo","ver",dict(orden="contar",fotos="todas",tipo="video")),
 (0,0,"how many birds do I have","hablar",dict(orden="contar",fotos="todas",busca="birds")),
 (0,0,"las 10 fotos más recientes de mi perro","ver",dict(orden="ver",fotos="todas",busca="perro",cuantas=10)),
 (0,0,"la foto más antigua de mi moto","ver",dict(orden="ver",fotos="todas",busca="moto",cuantas=1)),
 (0,0,"my latest pics","ver",dict(orden="ver",fotos="todas")),
 (0,0,"coches más antiguos","ver",dict(orden="ver",fotos="todas",busca="coches más antiguos")),
 (0,0,"perros pero que no salga nadie","ver",dict(orden="ver",fotos="todas",busca="perros",sin="gente")),
 (0,0,"las últimas cinco de mi moto","ver",dict(orden="ver",fotos="todas",busca="moto",cuantas=5)),
 (0,0,"las que salieron movidas","ver",dict(orden="ver",fotos="todas",calidad="borrosa")),
 (0,0,"show me blurry videos from 2020","ver",dict(orden="ver",fotos="todas",tipo="video",calidad="borrosa",desde="2020-01-01",hasta="2020-12-31")),
 (0,0,"aparta las que están muy oscuras","apartar",dict(orden="apartar",fotos="todas",calidad="oscura")),
 (0,0,"junta todo lo de mi moto en una carpeta que se llame Moto","mover",dict(orden="mover",fotos="todas",busca="moto",destino="Moto")),
 (0,0,"quiero una carpeta nueva con las fotos de setas, llámala Jardín","ver",dict(orden="mover",fotos="todas",busca="setas",destino="Jardín")),
 (0,0,"mueve los faros a Faros","ver",dict(orden="mover",fotos="todas",busca="faros",destino="Faros")),
 (0,0,"put the sunset pics in a folder called Sunsets","mover",dict(orden="mover",fotos="todas",busca="sunset",destino="Sunsets")),
 (40,0,"mete solo las de noche en Nocturnas","mover",dict(orden="mover",fotos="estas",busca="noche",destino="Nocturnas")),
 (40,0,"mueve estas a Viajes","ver",dict(orden="mover",fotos="estas",destino="Viajes")),
 (40,0,"de esas las que tengan agua","ver",dict(orden="ver",fotos="estas",busca="agua")),
 (40,0,"cuántas hay aquí","contar",dict(orden="contar",fotos="estas")),
 (40,1,"este es Marcos","mirar",dict(orden="llamar",fotos="elegidas",destino="Marcos")),
 (40,1,"esta es ana","mirar",dict(orden="llamar",fotos="elegidas",destino="ana")),
 (40,1,"no la quiero perder nunca","conservar",dict(orden="conservar",fotos="elegidas")),
 (40,0,"me he equivocado, deshaz eso","hablar",dict(orden="deshacer",fotos="todas")),
 (0,0,"ponme fotos de gatos","ver",dict(orden="ver",fotos="todas",busca="gatos")),
)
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
    malas=[]
    for pantalla,elegidas,frase,verbo,esperado in SOLAS:
        r={k:v for k,v in a.asentar(sin_faltas(frase,a.conocidas(),CARPETAS,GENTE),dict(a.VACIA,orden=verbo),CARPETAS,GENTE,elegidas,pantalla,"2027-01-01").items() if v}
        if "carpeta" in r and "busca" in esperado:
            # Si la cosa es una carpeta entera, es lo mismo decirlo de una forma u otra.
            r["busca"]=esperado["busca"] if a.carpeta_de(esperado["busca"],CARPETAS)==r.pop("carpeta") else "otra"
        if r!=esperado:
            malas.append((frase,r,esperado))
    assert not malas,malas
    # «María José» no es también «Ana María» ni sale dos veces.
    for frase,quienes,una in (("Ana y María José",["Ana","María José"],False),("maría josé o ana",["María José","Ana"],True),("banana",[],False),("la mañana de Ana",["Ana"],False)):
        q=a.gente_en(frase,GENTE)
        assert (q,a.cualquiera(frase,q))==(quienes,una),(frase,q)
    for frase,que in (("gatos que no estén borrosas","borrosa"),("todas menos las oscuras","oscura"),("cats that are not blurry","borrosa"),("fotos borrosas",""),("un gato negro","")):
        assert a.sin_malas(frase)[0]==que,frase
    for frase,miden,resto in (("vídeos de más de 5 minutos",dict(duracion=[300,0]),"vídeos"),("los vídeos que duren menos de 10 segundos",dict(duracion=[0,10]),"los vídeos"),
                              ("vídeos de 2 minutos o más en la nieve",dict(duracion=[120,0]),"vídeos en la nieve"),("short videos of dogs",dict(duracion=[0,15]),"videos of dogs"),
                              ("archivos que pesen más de 20 megas",dict(peso=[20<<20,0]),"archivos"),("fotos en vertical de la playa",dict(forma="vertical"),"fotos de la playa"),
                              *((x,{},x) for x in ("fotos de unos amigos","pelo largo","fotos de una mina","landscape photos","rayas horizontales","dame 5 fotos","niños de 3 años"))):
        assert a.medidas(frase)==(miden,resto),(frase,a.medidas(frase))
    for frase,solos in (("Ana sola en la playa",True),("Ana y el abuelo sin nadie más",True),("Ana en la playa",False),("sin nadie",False)):
        assert a.a_solas(frase,GENTE)[1]==solos,frase
    # El nombre de la carpeta nueva no es una persona más.
    assert a.gente_pedida("mete las de María José en una carpeta que se llame Cumple Ana",GENTE,"Cumple Ana")==["María José"]
    # Un archivo que mide lo que una pantalla sigue en Capturas aunque enseñe un calendario o un reloj. Un paisaje a esa medida, no.
    for pantalla,valor,segunda,queda in ((True,.97,7,4),(True,.77,281,4),(True,.97,232,232),(True,.5,7,7),(False,.97,7,7)):
        assert a.decidir([4],valor,segunda,"fuerte",pantalla)==queda,(pantalla,valor,segunda)
    # Las palabras corrientes no se cambian por su raíz.
    # Las que no enseñan nada tienen su carpeta. Y hay preguntas que no van de fotos.
    for frase in ("fotos donde no se ve nada","las hechas sin querer","photos where you can't see anything","fotos sacadas por error"):
        r=a.asentar(frase,dict(a.VACIA,orden="ver"),[*CARPETAS,"Hechas sin querer"],GENTE)
        assert (r["carpeta"],r["busca"],r["sin"])==("Hechas sin querer","",""),(frase,r)
    assert [a.de_cuantas(f) for f in ("¿cuántas carpetas hay?","cuántas personas distintas reconoces","how many folders do I have","cuántas carpetas de coches hay","cuántos perros hay")]==["carpetas","personas","carpetas","",""]
    assert [a.de_mi(f) for f in ("fotos en las que salgo yo","pictures of me","fotos de mi perro","show me dogs","dame un consejo")]==[True,True,False,False,False] and not a.de_mi("donde salgo yo",["Yo"])
    assert all(sin_faltas(p,a.conocidas(),CARPETAS,GENTE)==p for p in ("nombre","puede","siempre","solamente","hazme"))
    assert a.asentar("fotos de gatos",dict(a.VACIA,orden="ver",busca="gatos",calidad="otra"),CARPETAS,GENTE)["calidad"]==""
    for frase,queda in (("las 10 fotos más recientes de mi perro",(1,10,"de mi perro")),("mis últimas fotos",(1,0,"")),("la última foto",(1,1,"")),("the oldest photo of Ana",(-1,1,"of Ana")),
                        ("primeras 3 fotos de la playa",(-1,3,"de la playa")),("las más viejas",(-1,0,"")),("fotos recientes",(1,0,"fotos")),("gatos, primero las más antiguas",(-1,0,"gatos")),("ordénalas por fecha",(1,0,"")),("dogs oldest first",(-1,0,"dogs")),("la más nueva",(1,1,"")),*((f,(0,0,f)) for f in (
                        "el último verano","the last week","mi primer coche","las primeras nieves","fotos de los edificios más viejos","última semana","la primera vez en la nieve"))):
        assert a.por_fecha(frase)==queda,(frase,a.por_fecha(frase))
    for frase,queda in (("fotos sin tema",("fotos sin tema","")),("vídeos sin gente de 2020",("vídeos de 2020","gente")),
                        ("mueve los perros sin collar a Viajes",("mueve los perros a Viajes","collar")),("sin gente",("sin gente","")),("dogs but not puppies",("dogs","puppies"))):
        assert a.separar(frase)==queda,(frase,a.separar(frase))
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
    # La red repite en otro idioma lo que no debe salir. Vale lo que dice la frase.
    assert a.asentar("photos of the beach without people",dict(orden="ver",fotos="todas",busca="playa",sin="personas"),CARPETAS.split("|") if type(CARPETAS) is str else CARPETAS,GENTE)["sin"]=="people"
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
    print("ORDENES_OK ·",len(CASOS)+len(SOLAS),"peticiones")

if __name__=="__main__":
    run()
