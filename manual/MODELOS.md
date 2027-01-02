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

1. SigLIP 2 convierte cada foto en una lista de números que describe lo que se ve. En los vídeos lo hace con varios momentos.
2. Una **capa de temas** propia compara esa lista con 205 descripciones. También mira a qué ejemplos públicos ya conocidos se parece más la foto. Con las dos cosas da un tema y una seguridad.
3. Con una seguridad de 0,68 o más, la foto va a su carpeta. Por debajo queda en duda o sin tema.
4. Al terminar, la segunda IA coloca todo lo que quedó suelto.
   - **En duda.** Elige entre los tres temas más probables.
   - **Sin tema.** Mira la foto sin pistas. Si tampoco sabe qué es, va a **Otros objetos**.
   - **Seguridad media (0,68 a 0,92).** Con la IA precisa, también se comprueban. Solo se cambian de carpeta si responde con una seguridad de 0,99 o más.
5. Al acabar no queda nada pendiente. En los detalles de cada foto pone por qué está en su carpeta. La segunda IA se elige o se apaga en Opciones.

Cuando corriges una foto, esa decisión manda siempre sobre la de la IA.

### Cuánto acierta

Examen con **2.198 imágenes públicas** apartadas antes de ajustar nada. Las mismas imágenes se pasaron por la IA de la 1.0.

| | Bien colocadas | Mal colocadas | Sin clasificar o en duda |
|---|---:|---:|---:|
| IA de la 1.0 (CLIP ViT-B/32) | 37,5 % | 4,4 % | 58,1 % |
| **2.0** | **95,5 %** | 1,2 % | 3,2 % |
| 2.0, las mismas fotos estropeadas | 94,4 % | 1,9 % | 3,7 % |

- Las **fotos estropeadas** son 1.792 del examen giradas, recortadas, borrosas, oscuras, muy comprimidas, con filtros o de poca resolución.
- La 1.0 tenía 14 temas y la 2.0 tiene 40 en 12 carpetas. Contando solo los temas que ya existían, la 1.0 acertaba el 42,4 %.
- **Segunda mirada.** En 155 fotos públicas dudosas colocó 40, una de cada cuatro. En 22 coincide con la etiqueta de la colección. Las otras 18 se miraron una a una, y 17 están bien y una es discutible.
- **Asistente.** Seis listas de peticiones, en español y en inglés, con faltas y frases ambiguas. En la quinta, de 60 que nunca había visto, entendió 58 a la primera. En la sexta, de 38 hechas con otras fotos ya en pantalla, entendió 33. Después de corregir las reglas salen 344 de las 349 tal como se esperaba y las otras 5 con una lectura parecida, aunque esa cifra es optimista porque las reglas se ajustaron con ellas.

**Por tema.** Porcentaje en su carpeta, en otra y en duda. [Resultado literal](../pruebas/evidencia/examen-2-0.txt).

| Tema | Imágenes | Bien / mal / en duda |
|---|---:|---:|
| Perros | 45 | 98 / 0 / 2 |
| Gatos | 39 | 97 / 0 / 3 |
| Loros | 45 | 100 / 0 / 0 |
| Otras aves | 49 | 98 / 0 / 2 |
| Otros animales | 48 | 96 / 0 / 4 |
| Caras y retratos | 48 | 100 / 0 / 0 |
| Grupos y fiestas | 141 | 100 / 0 / 0 |
| Montaña | 29 | 100 / 0 / 0 |
| Playa y mar | 42 | 95 / 0 / 5 |
| Nubes y cielo | 87 | 97 / 1 / 2 |
| Flores y plantas | 42 | 100 / 0 / 0 |
| Naturaleza y viajes | 78 | 96 / 0 / 4 |
| Astrofotografía | 45 | 98 / 0 / 2 |
| Cohetes | 45 | 89 / 0 / 11 |
| Telescopios | 6 | 83 / 17 / 0 |
| Calles y edificios | 42 | 90 / 0 / 10 |
| Interiores | 41 | 98 / 2 / 0 |
| Coches | 86 | 97 / 0 / 3 |
| Motos y bicis | 45 | 96 / 2 / 2 |
| Aviones | 45 | 96 / 0 / 4 |
| Barcos y trenes | 45 | 98 / 0 / 2 |
| Ordenadores y servidores | 85 | 99 / 1 / 0 |
| Periféricos y audio | 46 | 98 / 0 / 2 |
| Componentes | 45 | 98 / 0 / 2 |
| Cables y conectores | 45 | 96 / 2 / 2 |
| Aparatos | 46 | 85 / 7 / 9 |
| Juegos | 41 | 78 / 15 / 7 |
| Consolas y mandos | 45 | 93 / 0 / 7 |
| Capturas | 92 | 96 / 2 / 2 |
| Memes | 63 | 100 / 0 / 0 |
| Dibujos | 51 | 75 / 6 / 20 |
| Papeles | 129 | 99 / 1 / 0 |
| Apuntes | 42 | 100 / 0 / 0 |
| Recibos | 46 | 100 / 0 / 0 |
| Comida y bebida | 90 | 97 / 0 / 3 |
| Herramientas | 50 | 94 / 0 / 6 |
| Cajas y paquetes | 50 | 84 / 10 / 6 |
| Otros objetos | 117 | 93 / 1 / 6 |

Lo que más le cuesta son los juegos que parecen una captura de pantalla, los dibujos, las cajas y los aparatos sueltos. De 22 imágenes que no encajan en ningún tema, puso un 41 % en alguna carpeta.

**Buscar con palabras.** En 35 búsquedas de una sola idea, como «perros» o «un puente», entre 11.904 imágenes públicas, 95 de cada 100 de los diez primeros resultados eran lo pedido. Las ideas corrientes dan lo mismo en español que en inglés.

**Cómo leerlo.** El examen y el ajuste salen de colecciones públicas parecidas entre sí, y el examen también sirvió para elegir entre varias versiones. Tus fotos personales serán más variadas y acertará menos. Lo que peor se le da son los objetos pequeños, los recortes y las imágenes que podrían ir a dos sitios.

### Material de ajuste y de examen

La capa de temas se ajustó con imágenes públicas de licencia abierta. No se usó ninguna foto de usuarios. Las imágenes no se distribuyen con la aplicación ni con el código. También aprendió de 1.888 versiones estropeadas de esas mismas fotos de ajuste.

| Conjunto | Licencia declarada | Uso |
|---|---|---|
| Open Images V7, validación y prueba | CC BY 2.0, anotaciones CC BY 4.0 | Ajuste y examen |
| Bingsu/Gameplay_Images | CC BY 4.0 | Ajuste |
| HuggingFaceM4/ChartQA | GPL-3.0 | Ajuste |
| UI-MOPD/Uni-GUI-Mobile y Uni-GUI-Desktop-1 | Apache-2.0 | Ajuste |
| Zexanima/website_screenshots | MIT | Ajuste |
| badigadiii/game_screenshots_100 | MIT | Ajuste |
| dixantp/desktop-accessibility-screenshot-json-dumps | CC BY 4.0 | Ajuste |
| DocLayNet 1.2 | CDLA-Permissive-1.0 | Ajuste |
| jsdnrs/ICDAR2019-SROIE | CC BY 4.0 | Ajuste |
| pielet/cat-memes y memes sintéticos propios | MIT | Ajuste |
| Smithsonian Open Access, minerales, meteoritos y fósiles | CC0 | Ajuste y examen |
| cmudrc/3d-printed-or-not | CC BY 4.0 | Ajuste y examen |
| Cielos casi negros con un punto de luz, sintéticos propios | GPL-3.0 | Ajuste y examen |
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

1. SigLIP 2 turns each photo into a list of numbers describing what is visible. Videos use several moments.
2. Our own **topic layer** compares that list with 205 descriptions. It also checks which known public examples the photo resembles most. From both it returns a topic and a confidence.
3. With a confidence of 0.68 or more, the photo goes to its folder. Below that it stays doubtful or without a topic.
4. At the end, the second AI files everything left loose.
   - **Doubtful.** It picks among the three most likely topics.
   - **No topic.** It looks at the photo without hints. If it cannot tell either, the photo goes to **Other objects**.
   - **Medium confidence (0.68 to 0.92).** The accurate AI also checks these. They only change folder if it answers with a confidence of 0.99 or more.
5. Nothing is left pending at the end. The details of each photo say why it is in its folder. The second AI can be chosen or turned off in Preferences.

Your corrections always take precedence over the AI.

### Measured accuracy

Exam with **2,198 public images** set aside before any fitting. The same images went through the 1.0 AI.

| | Filed correctly | Filed wrongly | Unfiled or in doubt |
|---|---:|---:|---:|
| 1.0 AI (CLIP ViT-B/32) | 37.5% | 4.4% | 58.1% |
| **2.0** | **95.5%** | 1.2% | 3.2% |
| 2.0, the same photos degraded | 94.4% | 1.9% | 3.7% |

- The **degraded photos** are 1,792 from the exam, rotated, cropped, blurred, darkened, heavily compressed, filtered or in low resolution.
- Version 1.0 had 14 topics and 2.0 has 40 in 12 folders. Counting only the topics that already existed, 1.0 scored 42.4%.
- **Second look.** Out of 155 doubtful public photos it filed 40, one in four. In 22 it matches the collection's label. The other 18 were checked one by one, and 17 are right and one is debatable.
- **Assistant.** Six lists of requests, in Spanish and English, with typos and ambiguous phrases. In the fifth one, with 60 it had never seen, it understood 58 at the first attempt. In the sixth, 38 requests made while other photos were on screen, it understood 33. After fixing the rules 344 of the 349 come out as expected and the other 5 with a similar reading, although that figure is optimistic because the rules were tuned with them.

**By topic.** Percentage in its folder, in another one and unsure. [Literal result](../pruebas/evidencia/examen-2-0.txt).

| Topic | Images | Right / wrong / unsure |
|---|---:|---:|
| Dogs | 45 | 98 / 0 / 2 |
| Cats | 39 | 97 / 0 / 3 |
| Parrots | 45 | 100 / 0 / 0 |
| Other birds | 49 | 98 / 0 / 2 |
| Other animals | 48 | 96 / 0 / 4 |
| Faces and portraits | 48 | 100 / 0 / 0 |
| Groups and parties | 141 | 100 / 0 / 0 |
| Mountains | 29 | 100 / 0 / 0 |
| Beach and sea | 42 | 95 / 0 / 5 |
| Clouds and sky | 87 | 97 / 1 / 2 |
| Flowers and plants | 42 | 100 / 0 / 0 |
| Nature and travel | 78 | 96 / 0 / 4 |
| Astrophotography | 45 | 98 / 0 / 2 |
| Rockets | 45 | 89 / 0 / 11 |
| Telescopes | 6 | 83 / 17 / 0 |
| Streets and buildings | 42 | 90 / 0 / 10 |
| Indoors | 41 | 98 / 2 / 0 |
| Cars | 86 | 97 / 0 / 3 |
| Motorbikes and bikes | 45 | 96 / 2 / 2 |
| Planes | 45 | 96 / 0 / 4 |
| Boats and trains | 45 | 98 / 0 / 2 |
| Computers and servers | 85 | 99 / 1 / 0 |
| Peripherals and audio | 46 | 98 / 0 / 2 |
| Components | 45 | 98 / 0 / 2 |
| Cables and connectors | 45 | 96 / 2 / 2 |
| Devices | 46 | 85 / 7 / 9 |
| Games | 41 | 78 / 15 / 7 |
| Consoles and controllers | 45 | 93 / 0 / 7 |
| Screenshots | 92 | 96 / 2 / 2 |
| Memes | 63 | 100 / 0 / 0 |
| Drawings | 51 | 75 / 6 / 20 |
| Papers | 129 | 99 / 1 / 0 |
| Notes | 42 | 100 / 0 / 0 |
| Receipts | 46 | 100 / 0 / 0 |
| Food and drink | 90 | 97 / 0 / 3 |
| Tools | 50 | 94 / 0 / 6 |
| Boxes and parcels | 50 | 84 / 10 / 6 |
| Other objects | 117 | 93 / 1 / 6 |

The hardest cases are games that look like a screenshot, drawings, boxes and single appliances. Of 22 images that fit no topic, it filed 41% in some folder.

**Searching by words.** In 35 searches for a single idea, such as “dogs” or “a bridge”, over 11,904 public images, 95 of every 100 top-ten results were what was asked for. Common ideas give the same results in Spanish and English.

**How to read this.** Fitting and test images come from similar public collections, and the exam was also used to choose between versions. Personal photos are more varied, so expect a lower score. Small objects, crops and images that could fit two topics are the weakest cases.

The datasets and their declared licenses are listed in the [table above](#material-de-ajuste-y-de-examen). No user photo was used. The images are not distributed with the app or the source.

### Limits

- A topic is a suggestion, not evidence of what a photo contains.
- Videos have no exam of their own. They are judged by several of their moments, with the same AI as photos.
- The assistant may misunderstand a request. That is why it shows the photos and waits for your confirmation before changing anything, and every change can be undone.
- Detection of documents and sensitive data can fail in both directions.
- Face grouping identifies nobody. You provide the names.
