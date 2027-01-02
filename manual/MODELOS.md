# Modelos de IA / AI models

[Español](#español) · [English](#english) · [Inicio / Home](../README.md) · [Procedencia / Provenance](PROCEDENCIA.md)

## Español

Todo se ejecuta en tu equipo. Los modelos van dentro del paquete, se comprueban por SHA-256 antes de usarse y no pueden ejecutar código.

| Uso | Modelo | Autor | Licencia |
|---|---|---|---|
| Reconocer fotos y vídeos, y buscar con palabras | SigLIP 2 So400m/14 384 | Google | Apache-2.0 |
| Segunda IA, la precisa | Gemma 4 12B IT, QAT Q4_0 | Google | Apache-2.0 |
| Segunda IA ligera y asistente | Qwen3-VL 4B Instruct | Alibaba Cloud | Apache-2.0 |
| Leer texto | Tesseract `tessdata_fast` en español e inglés | Tesseract OCR | Apache-2.0 |
| Agrupar personas, opcional | YuNet y SFace | OpenCV Zoo | MIT y Apache-2.0 |

SigLIP 2 funciona en el procesador o en una tarjeta compatible, con los mismos resultados. La segunda IA usa también la tarjeta. La precisa pide unos 9 GB libres y la ligera unos 5. El asistente y lo demás, en el procesador. Los pesos oficiales se descargan una sola vez al construir el paquete, de una revisión fija. [util/pesos.py](../util/pesos.py) convierte los de Google a ONNX sin importar PyTorch ni ejecutar nada del archivo original. Los de Qwen y Gemma no se convierten. El archivo grande de Gemma solo se reparte en cuatro partes con [util/partir.py](../util/partir.py), sin cambiar un peso.

### Cómo decide

1. SigLIP 2 convierte cada foto en una lista de números que describe lo que se ve. En los vídeos lo hace con varios momentos. Una foto muy oscura se aclara antes, solo en la copia reducida que ve la IA.
2. Una **capa de temas** propia compara esa lista con 205 descripciones y da un tema y una seguridad.
3. La segunda IA comprueba el resultado. Con la tarjeta, la precisa mira todas las fotos, de menos a más seguras. En el procesador, solo las que tienen menos de 0,92.
   - **La precisa** mira la foto con la lista de todas las carpetas delante. De un vídeo ve hasta cuatro momentos a la vez. Si no coincide con la primera, o si las dos dudan, describe la foto en una frase y vuelve a elegir. Cuanto más segura estaba la primera, más se le pide para cambiarla. Con menos de 0,68 manda la segunda. Entre 0,68 y 0,90 necesita una seguridad de 0,50, y por encima, de 0,80. Si la primera veía muy claro un paisaje o una calle, con 0,90 o más, que haya gente al fondo no lo cambia. Si las dos ven a una persona, no manda lo que tiene detrás, salvo un coche, un animal u otra cosa que vea clara las dos veces. Y si contestó con seguridad y al describir la foto deja de tenerla, vale lo primero.
   - **La ligera** solo decide entre los tres temas más probables, y solo si la primera estaba por debajo de 0,68. Por debajo de 0,35 elige sin pistas.
4. Toda foto acaba en una carpeta. Si ninguna sabe qué es, va a **Otros objetos**.
5. Las fotos en las que no se distingue nada, como las del bolsillo, van a **Hechas sin querer**. Solo lo decide la segunda IA, la precisa, porque a la primera una foto a oscuras le parece el cielo de noche. Ninguna se borra.

En los detalles de cada foto pone por qué está en su carpeta. La segunda IA se elige o se apaga en Preferencias.

Cuando corriges una foto, esa decisión manda siempre sobre la de la IA.

### Cuánto acierta

Examen con **2.176 imágenes públicas** apartadas antes de ajustar nada. Las mismas imágenes se pasaron por la IA de la 1.0.

| | Bien colocadas | Mal colocadas | Sin clasificar |
|---|---:|---:|---:|
| IA de la 1.0 (CLIP ViT-B/32) | 37,5 % | 4,4 % | 58,1 % |
| 2.0, solo la primera IA | 98,0 % | 2,0 % | 0 % |
| **2.0, con las dos** | **97,7 %** | 2,3 % | 0 % |
| 2.0, con las dos, tras mirar los fallos | 99,1 % | 0,9 % | 0 % |
| 2.0, solo la primera, con fotos estropeadas | 97,2 % | 2,8 % | 0 % |

**Con fotos al azar.** Trescientas fotos públicas de todo tipo, elegidas al azar y nunca usadas. Una por una se decidió a ciegas en qué carpetas encajaba cada una, antes de ver ninguna respuesta. En una no se distinguía nada, así que cuentan 299. Es la cifra que más se parece a lo que verás con tus fotos.

| 299 fotos al azar | Bien | Mal |
|---|---:|---:|
| Solo la primera IA | 274 (91,6 %) | 25 |
| **Con las dos, según la etiqueta** | **282 (94,3 %)** | 17 |
| Con las dos, tras mirar los 17 fallos | 294 (98,3 %) | 5 |

En 12 de los 17 la carpeta también valía para la foto, por ejemplo unos ciervos en el bosque que fueron a Otros animales. Esa segunda cuenta es un juicio de quien hizo el examen. Después se corrigieron dos reglas con lo aprendido de estos fallos, así que lo que mejoren aquí no cuenta.

Para medir esas dos reglas se hizo un segundo examen igual, con otras 150 fotos al azar. Salió algo peor, y dos de los fallos eran culpa de las reglas nuevas.

| Otras 150 fotos al azar | Bien | Mal |
|---|---:|---:|
| Solo la primera IA | 136 (90,7 %) | 14 |
| **Con las dos, según la etiqueta** | **139 (92,7 %)** | 11 |
| Con las dos, tras mirar los 11 fallos | 143 (95,3 %) | 7 |

Juntando los dos exámenes son **421 de 449 según la etiqueta, el 93,8 %**, y 437 tras mirar los fallos, el 97,3 %. Las dos reglas se afinaron después y en estas 150 fotos los fallos bajan de 11 a 7. Ese número ya no es a ciegas.

**Con vídeos al azar.** De 64 vídeos públicos nunca usados, 60 quedaron bien, el 94 %. En tres de los cuatro fallos salía una persona y se eligió lo que tenía detrás. Es una de las dos reglas corregidas después.

**Con fotos estropeadas al azar.** 60 fotos públicas al azar, estropeadas a propósito: desenfocadas, movidas, casi a oscuras o reducidas a unos cien puntos de lado. Las originales ya se habían usado al ajustar las reglas, así que no es un examen a ciegas. La primera IA sola falla 10 y las dos juntas 5, un 91,7 % bien según la etiqueta. De esos 5, dos eran fuegos artificiales en Grupos y fiestas, que es su carpeta, y solo una estaba claramente mal.

**Con capturas de reloj y tableta.** 18 dibujadas para la prueba. La primera acierta las 18 cuando cuenta con el tamaño del archivo. La segunda sacaba dos de Capturas, un reloj de agujas y un calendario, y ahora ya no puede cambiar eso si el archivo mide justo lo que una pantalla.

- **Las dos IA.** La segunda es la precisa, Gemma 4. Según la etiqueta, en este examen fallan 50 y la primera sola falla 43. Se miraron las 50 y 30 estaban en una carpeta que también valía, de ahí el 99,1 %. Las 43 de la primera no se miraron, así que ese 99,1 % solo se puede comparar consigo mismo. A 241 fotos que la primera tenía poco claras no se les pudo preguntar y cuentan con la respuesta de la primera. Este examen se hizo antes de los últimos ajustes. Donde la segunda ayuda de verdad es en las fotos difíciles. En 125 fotos públicas de otra tanda, elegidas por ser las más dudosas, la primera sola falla 34 y las dos juntas 12.
- Las **fotos estropeadas** son 1.774 del examen giradas, recortadas, borrosas, oscuras, muy comprimidas, con filtros o de poca resolución.
- La 1.0 tenía 14 temas y la 2.0 tiene 41 en 13 carpetas. Contando solo los temas que ya existían, la 1.0 acertaba el 42,4 %.
- **Asistente.** En la última lista, de 55 peticiones que nunca había visto, en español y en inglés, con faltas y frases ambiguas, entendió 52 a la primera, el 94,5 %. Las otras tres se corrigieron después. Con la IA grande en el asistente fueron 51 y tardaba más del doble, así que se queda la ligera. Antes hubo otras seis listas. En la quinta, de 60, entendió 58. En la sexta, de 38 hechas con otras fotos ya en pantalla, entendió 33. Después de corregir las reglas salen 342 de las 349 tal como se esperaba y las otras 7 con una lectura parecida, aunque esa cifra es optimista porque las reglas se ajustaron con ellas.

**Por tema.** Solo con la primera IA, en 2.867 imágenes, que incluyen los temas añadidos después. [Resultado literal](../pruebas/evidencia/examen-2-0.txt).

| Tema | Imágenes | Bien |
|---|---:|---:|
| Perros | 45 | 100 % |
| Gatos | 39 | 100 % |
| Loros | 45 | 100 % |
| Otras aves | 57 | 100 % |
| Otros animales | 58 | 98 % |
| Caras y retratos | 55 | 100 % |
| Grupos y fiestas | 151 | 100 % |
| Montaña | 30 | 100 % |
| Playa y mar | 56 | 98 % |
| Nubes y cielo | 98 | 96 % |
| Flores y plantas | 51 | 100 % |
| Naturaleza y viajes | 92 | 98 % |
| Astrofotografía | 50 | 100 % |
| Cohetes | 45 | 96 % |
| Telescopios | 6 | 83 % |
| Calles y edificios | 55 | 98 % |
| Interiores | 53 | 98 % |
| Coches | 91 | 100 % |
| Motos y bicis | 57 | 98 % |
| Aviones | 49 | 100 % |
| Barcos y trenes | 54 | 100 % |
| Ordenadores y servidores | 94 | 99 % |
| Periféricos y audio | 52 | 98 % |
| Componentes | 54 | 98 % |
| Cables y conectores | 56 | 96 % |
| Impresión y diseño 3D | 32 | 94 % |
| Aparatos | 79 | 96 % |
| Juegos | 176 | 96 % |
| Consolas y mandos | 57 | 100 % |
| Capturas | 92 | 96 % |
| Memes | 63 | 100 % |
| Dibujos | 72 | 90 % |
| Papeles | 138 | 99 % |
| Apuntes | 46 | 100 % |
| Recibos | 46 | 100 % |
| Comida y bebida | 100 | 100 % |
| Herramientas | 67 | 96 % |
| Cajas y paquetes | 72 | 89 % |
| Minerales y fósiles | 148 | 97 % |
| Otros objetos | 186 | 98 % |

Lo que más le cuesta son las cajas, los dibujos y los juegos que parecen una foto.

**Buscar con palabras.** En 35 búsquedas de una sola idea, como «perros» o «un puente», entre 11.904 imágenes públicas, 95 de cada 100 de los diez primeros resultados eran lo pedido. Las ideas corrientes dan lo mismo en español que en inglés.

**Cómo leerlo.** El examen y el ajuste salen de colecciones públicas parecidas entre sí, y el examen también sirvió para elegir entre varias versiones. Tus fotos personales serán más variadas y acertará menos. Lo que peor se le da son los objetos pequeños, los recortes y las imágenes que podrían ir a dos sitios.

### Material de ajuste y de examen

La capa de temas se ajustó con imágenes públicas de licencia abierta. No se usó ninguna foto de usuarios. Las imágenes no se distribuyen con la aplicación ni con el código. También aprendió de 2.418 versiones estropeadas de esas mismas fotos de ajuste: movidas, desenfocadas, oscuras, diminutas y con otros cambios.

| Conjunto | Licencia declarada | Uso |
|---|---|---|
| Open Images V7, validación y prueba | CC BY 2.0, anotaciones CC BY 4.0 | Ajuste y examen |
| Bingsu/Gameplay_Images | CC BY 4.0 | Ajuste |
| HuggingFaceM4/ChartQA | GPL-3.0 | Ajuste |
| UI-MOPD/Uni-GUI-Mobile y Uni-GUI-Desktop-1 | Apache-2.0 | Ajuste |
| Zexanima/website_screenshots | MIT | Ajuste |
| badigadiii/game_screenshots_100 | MIT | Ajuste |
| asgaardlab/GameplayCaptions | Apache-2.0 | Ajuste y examen |
| dixantp/desktop-accessibility-screenshot-json-dumps | CC BY 4.0 | Ajuste |
| DocLayNet 1.2 | CDLA-Permissive-1.0 | Ajuste |
| jsdnrs/ICDAR2019-SROIE | CC BY 4.0 | Ajuste |
| pielet/cat-memes y memes sintéticos propios | MIT | Ajuste |
| Smithsonian Open Access, minerales, meteoritos y fósiles | CC0 | Ajuste y examen |
| cmudrc/3d-printed-or-not | CC BY 4.0 | Ajuste y examen |
| Cielos casi negros con un punto de luz, sintéticos propios | GPL-3.0 | Ajuste y examen |
| Capturas de reloj, tableta, móvil y ordenador, sintéticas propias | GPL-3.0 | Ajuste |
| NoTeS-Bank ICDAR 2025 | Apache-2.0 | Examen |
| SassyRong/meme-imgflip | CC0 | Examen |
| Voxel51/consolidated_receipt | CC BY 4.0 | Examen |
| bevaya/RICO-Screen2Words | CC BY 4.0 | Examen |
| creative-graphic-design/PubLayNet | CDLA-Permissive-1.0 | Examen |
| lytang/ChartMuseum | CC BY-SA 4.0 | Examen |
| taesiri/VideoGameQA-Bench | CC BY 4.0 | Examen |

### Límites

- Un tema es una propuesta, no una prueba de lo que hay en la foto.
- Los vídeos no tienen examen propio. Se juzgan por varios de sus momentos, con la misma IA que las fotos.
- El asistente puede entender mal una petición. Por eso enseña las fotos y espera tu confirmación antes de cambiar nada, y se puede deshacer.
- La detección de documentos y datos sensibles puede fallar en los dos sentidos.
- Agrupar caras no identifica a nadie. Los nombres los pones tú.

## English

Everything runs on your computer. Models ship inside the package, are verified by SHA-256 before use and cannot execute code.

| Purpose | Model | Author | License |
|---|---|---|---|
| Recognizing photos and videos, and searching by words | SigLIP 2 So400m/14 384 | Google | Apache-2.0 |
| Second AI, the accurate one | Gemma 4 12B IT, QAT Q4_0 | Google | Apache-2.0 |
| Light second AI and assistant | Qwen3-VL 4B Instruct | Alibaba Cloud | Apache-2.0 |
| Reading text | Tesseract `tessdata_fast`, Spanish and English | Tesseract OCR | Apache-2.0 |
| People grouping, optional | YuNet and SFace | OpenCV Zoo | MIT and Apache-2.0 |

SigLIP 2 runs on the processor or a supported card, with the same results. The second AI also uses the card. The accurate one needs about 9 GB free and the light one about 5. The assistant and everything else run on the processor. Official weights are fetched once, at build time, from a pinned revision. [util/pesos.py](../util/pesos.py) converts Google's to ONNX without importing PyTorch or executing anything from the original file. Qwen's and Gemma's are not converted. Gemma's large file is only split into four parts with [util/partir.py](../util/partir.py), without changing a weight.

### How it decides

1. SigLIP 2 turns each photo into a list of numbers describing what is visible. Videos use several moments. A very dark photo is brightened first, only in the reduced copy the AI sees.
2. Our own **topic layer** compares that list with 205 descriptions and returns a topic and a confidence.
3. The second AI checks the result. With the card, the accurate one looks at every photo, from least to most certain. On the processor, only at those below 0.92.
   - **The accurate one** looks at the photo with the list of every folder in front of it. For a video it sees up to four moments at once. If it does not agree with the first one, or both are unsure, it describes the photo in a sentence and chooses again. The surer the first one was, the more it takes to change the photo. Below 0.68 the second one decides. Between 0.68 and 0.90 it needs a confidence of 0.50, and above that, 0.80. If the first one saw a landscape or a street very clearly, at 0.90 or more, people in the background do not change it. If both see a person, what is behind them does not decide, except for a car, an animal or another thing it sees clearly both times. And if it answered with confidence and loses it when describing the photo, the first answer stands.
   - **The light one** only chooses among the three most likely topics, and only if the first one was below 0.68. Below 0.35 it chooses without hints.
4. Every photo ends up in a folder. If neither can tell what it is, it goes to **Other objects**.
5. Photos where nothing can be made out, such as the ones taken inside a pocket, go to **Accidental photos**. Only the accurate second AI decides that, because a dark photo looks like the night sky to the first one. None is ever deleted.

The details of each photo say why it is in its folder. The second AI can be chosen or turned off in Preferences.

Your corrections always take precedence over the AI.

### Measured accuracy

Exam with **2,176 public images** set aside before any fitting. The same images went through the 1.0 AI.

| | Filed correctly | Filed wrongly | Unfiled |
|---|---:|---:|---:|
| 1.0 AI (CLIP ViT-B/32) | 37.5% | 4.4% | 58.1% |
| 2.0, first AI only | 98.0% | 2.0% | 0% |
| **2.0, both** | **97.7%** | 2.3% | 0% |
| 2.0, both, after looking at the failures | 99.1% | 0.9% | 0% |
| 2.0, first AI only, degraded photos | 97.2% | 2.8% | 0% |

**With random photos.** Three hundred public photos of every kind, picked at random and never used before. The folders each one fits were decided one by one, blind, before seeing any answer. In one of them nothing could be made out, so 299 count. This is the figure closest to what you will see with your own photos.

| 299 random photos | Right | Wrong |
|---|---:|---:|
| First AI alone | 274 (91.6%) | 25 |
| **Both, going by the label** | **282 (94.3%)** | 17 |
| Both, after looking at the 17 failures | 294 (98.3%) | 5 |

In 12 of the 17 the folder also suited the photo, such as deer in a forest filed under Other animals. That second count is the judgment of whoever ran the exam. Two rules were then corrected with what these failures taught, so any gain here does not count.

To measure those two rules, a second exam like it was run with another 150 random photos. It went somewhat worse, and two of the failures were caused by the new rules.

| Another 150 random photos | Right | Wrong |
|---|---:|---:|
| First AI alone | 136 (90.7%) | 14 |
| **Both, going by the label** | **139 (92.7%)** | 11 |
| Both, after looking at the 11 failures | 143 (95.3%) | 7 |

Both exams together give **421 of 449 going by the label, 93.8%**, and 437 after looking at the failures, 97.3%. The two rules were refined afterwards and failures on these 150 photos drop from 11 to 7. That number is no longer blind.

**With random videos.** Out of 64 public videos never used before, 60 were filed correctly, 94%. In three of the four failures there was a person and what was behind them was chosen. That is one of the two rules corrected afterwards.

**With random degraded photos.** 60 random public photos, degraded on purpose: out of focus, shaken, almost dark or reduced to about a hundred pixels a side. The originals had already been used while adjusting the rules, so this is not a blind exam. The first AI alone misses 10 and both together 5, 91.7% right going by the label. Of those 5, two were fireworks in Groups and parties, which is their folder, and only one was clearly wrong.

**With watch and tablet screenshots.** 18 drawn for the test. The first one gets all 18 right when it takes the file size in pixels into account. The second one took two of them out of Screenshots, an analog watch and a calendar, and now it cannot change that when the file measures exactly what a screen does.

- **Both AIs.** The second one is the accurate one, Gemma 4. Going by the label, 50 fail in this exam and the first one alone fails 43. The 50 were looked at and 30 were in a folder that also suited them, hence the 99.1%. The first one's 43 were not looked at, so that 99.1% can only be compared with itself. 241 photos the first one found unclear could not be asked about and count with the first one's answer. This exam was run before the last adjustments. Where the second one really helps is with hard photos. On 125 public photos from another batch, chosen because they were the most unclear, the first one alone misses 34 and both together 12.
- The **degraded photos** are 1,774 from the exam, rotated, cropped, blurred, darkened, heavily compressed, filtered or in low resolution.
- Version 1.0 had 14 topics and 2.0 has 41 in 13 folders. Counting only the topics that already existed, 1.0 scored 42.4%.
- **Assistant.** In the last list, with 55 requests it had never seen, in Spanish and English, with typos and ambiguous phrases, it understood 52 at the first attempt, 94.5%. The other three were fixed afterwards. With the large AI in the assistant it was 51 and took more than twice as long, so the light one stays. There were six earlier lists. In the fifth one, with 60, it understood 58. In the sixth, 38 requests made while other photos were on screen, it understood 33. After fixing the rules 342 of the 349 come out as expected and the other 7 with a similar reading, although that figure is optimistic because the rules were tuned with them.

**By topic.** First AI only, on 2,867 images, which include the topics added later. [Literal result](../pruebas/evidencia/examen-2-0.txt).

| Topic | Images | Right |
|---|---:|---:|
| Dogs | 45 | 100% |
| Cats | 39 | 100% |
| Parrots | 45 | 100% |
| Other birds | 57 | 100% |
| Other animals | 58 | 98% |
| Faces and portraits | 55 | 100% |
| Groups and parties | 151 | 100% |
| Mountains | 30 | 100% |
| Beach and sea | 56 | 98% |
| Clouds and sky | 98 | 96% |
| Flowers and plants | 51 | 100% |
| Nature and travel | 92 | 98% |
| Astrophotography | 50 | 100% |
| Rockets | 45 | 96% |
| Telescopes | 6 | 83% |
| Streets and buildings | 55 | 98% |
| Indoors | 53 | 98% |
| Cars | 91 | 100% |
| Motorbikes and bikes | 57 | 98% |
| Planes | 49 | 100% |
| Boats and trains | 54 | 100% |
| Computers and servers | 94 | 99% |
| Peripherals and audio | 52 | 98% |
| Components | 54 | 98% |
| Cables and connectors | 56 | 96% |
| 3D printing and design | 32 | 94% |
| Devices | 79 | 96% |
| Games | 176 | 96% |
| Consoles and controllers | 57 | 100% |
| Screenshots | 92 | 96% |
| Memes | 63 | 100% |
| Drawings | 72 | 90% |
| Papers | 138 | 99% |
| Notes | 46 | 100% |
| Receipts | 46 | 100% |
| Food and drink | 100 | 100% |
| Tools | 67 | 96% |
| Boxes and parcels | 72 | 89% |
| Minerals and fossils | 148 | 97% |
| Other objects | 186 | 98% |

It finds boxes, drawings and games that look like a photo the hardest.

**Searching by words.** In 35 searches for a single idea, such as “dogs” or “a bridge”, over 11,904 public images, 95 of every 100 top-ten results were what was asked for. Common ideas give the same results in Spanish and English.

**How to read this.** Fitting and test images come from similar public collections, and the exam was also used to choose between versions. Personal photos are more varied, so expect a lower score. Small objects, crops and images that could fit two topics are the weakest cases.

The datasets and their declared licenses are listed in the [table above](#material-de-ajuste-y-de-examen). No user photo was used. The images are not distributed with the app or the source.

### Limits

- A topic is a suggestion, not evidence of what a photo contains.
- Videos have no exam of their own. They are judged by several of their moments, with the same AI as photos.
- The assistant may misunderstand a request. That is why it shows the photos and waits for your confirmation before changing anything, and every change can be undone.
- Detection of documents and sensitive data can fail in both directions.
- Face grouping identifies nobody. You provide the names.
