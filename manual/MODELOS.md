# Modelos de IA / AI models

[Español](#español) · [English](#english) · [Inicio / Home](../README.md) · [Procedencia / Provenance](PROCEDENCIA.md)

## Español

Todo se ejecuta en tu equipo, en el procesador o en una tarjeta AMD compatible, con los mismos resultados. Los modelos van dentro del paquete, se comprueban por SHA-256 antes de usarse y no pueden ejecutar código.

| Uso | Modelo | Autor | Licencia |
|---|---|---|---|
| Temas, **IA rápida** | Perception Encoder Core B/16 224 | Meta | Apache-2.0 |
| Temas, **IA de máxima precisión** | SigLIP 2 So400m/14 384 | Google | Apache-2.0 |
| Buscar con palabras | Codificador de texto de Perception Encoder | Meta | Apache-2.0 |
| Leer texto, solo para detectar documentos | Tesseract `tessdata_fast` en español e inglés | Tesseract OCR | Apache-2.0 |
| Agrupar personas, opcional | YuNet y SFace | OpenCV Zoo | MIT y Apache-2.0 |

Los pesos oficiales se descargan una sola vez al construir el paquete, de una revisión fija. [util/pesos.py](../util/pesos.py) los convierte a ONNX sin importar PyTorch ni ejecutar nada del archivo original.

### Cómo decide

1. El modelo convierte cada foto en una lista de números que describe lo que se ve. En los vídeos lo hace con varios momentos.
2. Una **capa de temas** propia compara esa lista con 198 descripciones y da un tema y una seguridad.
3. Si la seguridad es alta, la foto va a su carpeta. Si es media, aparece en **Por revisar** como dudosa. Si es baja, queda sin tema.
4. El texto leído solo sirve para reconocer documentos. No se guarda.

Cuando corriges una foto, esa decisión manda siempre sobre la de la IA.

### Cuánto acierta

Examen con **2.198 imágenes públicas** apartadas antes de ajustar nada. Ninguna se usó para entrenar la capa de temas. Las mismas imágenes se pasaron por la IA de la 1.0.1.

| | Bien colocadas | Mal colocadas | Sin clasificar o en duda |
|---|---:|---:|---:|
| IA de la 1.0.1 (CLIP ViT-B/32) | 37,5 % | 4,4 % | 58,1 % |
| **2.0, IA rápida** | **94,6 %** | 1,1 % | 4,3 % |
| **2.0, IA de máxima precisión** | **95,9 %** | 1,6 % | 2,5 % |

La 1.0.1 tenía 14 temas y la 2.0 tiene 38 en 12 carpetas. Contando solo los temas que ya existían, la 1.0.1 acertaba el 42,4 %.

**Por tema.** Porcentaje en su carpeta / en otra / en duda. [Resultado literal](../pruebas/evidencia/examen-2-0.txt).

| Tema | Imágenes | IA rápida | Máxima precisión |
|---|---:|---:|---:|
| Perros | 45 | 98 / 0 / 2 | 98 / 0 / 2 |
| Gatos | 39 | 97 / 0 / 3 | 97 / 0 / 3 |
| Loros | 45 | 100 / 0 / 0 | 100 / 0 / 0 |
| Otras aves | 49 | 100 / 0 / 0 | 98 / 0 / 2 |
| Otros animales | 48 | 98 / 2 / 0 | 96 / 2 / 2 |
| Caras y retratos | 48 | 100 / 0 / 0 | 100 / 0 / 0 |
| Grupos y fiestas | 141 | 100 / 0 / 0 | 99 / 0 / 1 |
| Montaña | 29 | 97 / 0 / 3 | 97 / 0 / 3 |
| Playa y mar | 42 | 95 / 0 / 5 | 98 / 0 / 2 |
| Nubes y cielo | 87 | 97 / 2 / 1 | 97 / 1 / 2 |
| Flores y plantas | 42 | 100 / 0 / 0 | 100 / 0 / 0 |
| Naturaleza y viajes | 78 | 91 / 1 / 8 | 96 / 0 / 4 |
| Astrofotografía | 45 | 96 / 2 / 2 | 98 / 0 / 2 |
| Cohetes | 45 | 98 / 0 / 2 | 89 / 2 / 9 |
| Telescopios | 6 | 67 / 0 / 33 | 83 / 17 / 0 |
| Calles y edificios | 42 | 90 / 0 / 10 | 95 / 0 / 5 |
| Interiores | 41 | 90 / 0 / 10 | 95 / 2 / 2 |
| Coches | 86 | 93 / 0 / 7 | 100 / 0 / 0 |
| Motos y bicis | 45 | 93 / 2 / 4 | 93 / 2 / 4 |
| Aviones | 45 | 93 / 0 / 7 | 98 / 0 / 2 |
| Barcos y trenes | 45 | 98 / 0 / 2 | 100 / 0 / 0 |
| Ordenadores y servidores | 85 | 96 / 1 / 2 | 99 / 1 / 0 |
| Periféricos y audio | 46 | 93 / 0 / 7 | 100 / 0 / 0 |
| Componentes | 45 | 98 / 2 / 0 | 98 / 2 / 0 |
| Cables y conectores | 45 | 93 / 0 / 7 | 98 / 2 / 0 |
| Aparatos | 46 | 87 / 0 / 13 | 83 / 9 / 9 |
| Juegos | 41 | 80 / 12 / 7 | 76 / 20 / 5 |
| Consolas y mandos | 45 | 93 / 0 / 7 | 98 / 0 / 2 |
| Capturas | 92 | 96 / 2 / 2 | 96 / 4 / 0 |
| Memes | 63 | 98 / 0 / 2 | 100 / 0 / 0 |
| Dibujos | 51 | 82 / 2 / 16 | 78 / 6 / 16 |
| Papeles | 129 | 97 / 0 / 3 | 99 / 1 / 0 |
| Apuntes | 42 | 100 / 0 / 0 | 100 / 0 / 0 |
| Recibos | 46 | 100 / 0 / 0 | 100 / 0 / 0 |
| Comida y bebida | 90 | 97 / 0 / 3 | 98 / 0 / 2 |
| Herramientas | 50 | 84 / 6 / 10 | 92 / 0 / 8 |
| Cajas y paquetes | 50 | 82 / 6 / 12 | 84 / 10 / 6 |
| Otros objetos | 117 | 91 / 3 / 7 | 93 / 0 / 7 |

Los dos modelos fallan más al distinguir un juego de una captura de pantalla, y con dibujos, cajas y aparatos sueltos. De 22 imágenes que no encajan en ningún tema, la rápida puso un 32 % en alguna carpeta y la precisa un 41 %.

**Cómo leerlo.** El examen y el ajuste salen de colecciones públicas parecidas entre sí. Tus fotos personales serán más variadas y acertará menos. Lo que peor se le da son los objetos pequeños, los recortes y las imágenes que podrían ir a dos sitios.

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
| NoTeS-Bank ICDAR 2025 | Apache-2.0 | Examen |
| SassyRong/meme-imgflip | CC0 | Examen |
| Voxel51/consolidated_receipt | CC BY 4.0 | Examen |
| bevaya/RICO-Screen2Words | CC BY 4.0 | Examen |
| creative-graphic-design/PubLayNet | CDLA-Permissive-1.0 | Examen |
| lytang/ChartMuseum | CC BY-SA 4.0 | Examen |
| taesiri/VideoGameQA-Bench | CC BY 4.0 | Examen |

### Límites

- Un tema es una propuesta, no una prueba de lo que hay en la foto.
- La detección de documentos y datos sensibles puede fallar en los dos sentidos.
- Agrupar caras no identifica a nadie. Los nombres los pones tú.

## English

Everything runs on your computer, on the processor or a compatible AMD card, with the same results. Models ship inside the package, are verified by SHA-256 before use and cannot execute code.

| Purpose | Model | Author | License |
|---|---|---|---|
| Topics, **fast AI** | Perception Encoder Core B/16 224 | Meta | Apache-2.0 |
| Topics, **high accuracy AI** | SigLIP 2 So400m/14 384 | Google | Apache-2.0 |
| Search by words | Perception Encoder text encoder | Meta | Apache-2.0 |
| Text reading, only to detect documents | Tesseract `tessdata_fast`, Spanish and English | Tesseract OCR | Apache-2.0 |
| People grouping, optional | YuNet and SFace | OpenCV Zoo | MIT and Apache-2.0 |

Official weights are fetched once, at build time, from a pinned revision. [util/pesos.py](../util/pesos.py) converts them to ONNX without importing PyTorch or executing anything from the original file.

### How it decides

1. The model turns each photo into a list of numbers describing what is visible. Videos use several moments.
2. Our own **topic layer** compares that list with 198 descriptions and returns a topic and a confidence.
3. High confidence files the photo in its folder. Medium confidence shows it under **To review**. Low confidence leaves it without a topic.
4. Recognized text is used only to detect documents. It is never stored.

Your corrections always take precedence over the AI.

### Measured accuracy

Test on **2,198 public images** set aside before any fitting. None of them were used to train the topic layer. The same images went through the 1.0.1 AI.

| | Filed correctly | Filed wrongly | Unfiled or in doubt |
|---|---:|---:|---:|
| 1.0.1 AI (CLIP ViT-B/32) | 37.5% | 4.4% | 58.1% |
| **2.0, fast AI** | **94.6%** | 1.1% | 4.3% |
| **2.0, high accuracy AI** | **95.9%** | 1.6% | 2.5% |

Version 1.0.1 had 14 topics and 2.0 has 38 in 12 folders. Counting only the topics that already existed, 1.0.1 scored 42.4%.

**By topic.** Percentage in its folder / in another one / unsure. [Literal result](../pruebas/evidencia/examen-2-0.txt).

| Topic | Images | Fast AI | High accuracy |
|---|---:|---:|---:|
| Dogs | 45 | 98 / 0 / 2 | 98 / 0 / 2 |
| Cats | 39 | 97 / 0 / 3 | 97 / 0 / 3 |
| Parrots | 45 | 100 / 0 / 0 | 100 / 0 / 0 |
| Other birds | 49 | 100 / 0 / 0 | 98 / 0 / 2 |
| Other animals | 48 | 98 / 2 / 0 | 96 / 2 / 2 |
| Faces and portraits | 48 | 100 / 0 / 0 | 100 / 0 / 0 |
| Groups and parties | 141 | 100 / 0 / 0 | 99 / 0 / 1 |
| Mountains | 29 | 97 / 0 / 3 | 97 / 0 / 3 |
| Beach and sea | 42 | 95 / 0 / 5 | 98 / 0 / 2 |
| Clouds and sky | 87 | 97 / 2 / 1 | 97 / 1 / 2 |
| Flowers and plants | 42 | 100 / 0 / 0 | 100 / 0 / 0 |
| Nature and travel | 78 | 91 / 1 / 8 | 96 / 0 / 4 |
| Astrophotography | 45 | 96 / 2 / 2 | 98 / 0 / 2 |
| Rockets | 45 | 98 / 0 / 2 | 89 / 2 / 9 |
| Telescopes | 6 | 67 / 0 / 33 | 83 / 17 / 0 |
| Streets and buildings | 42 | 90 / 0 / 10 | 95 / 0 / 5 |
| Indoors | 41 | 90 / 0 / 10 | 95 / 2 / 2 |
| Cars | 86 | 93 / 0 / 7 | 100 / 0 / 0 |
| Motorbikes and bikes | 45 | 93 / 2 / 4 | 93 / 2 / 4 |
| Planes | 45 | 93 / 0 / 7 | 98 / 0 / 2 |
| Boats and trains | 45 | 98 / 0 / 2 | 100 / 0 / 0 |
| Computers and servers | 85 | 96 / 1 / 2 | 99 / 1 / 0 |
| Peripherals and audio | 46 | 93 / 0 / 7 | 100 / 0 / 0 |
| Components | 45 | 98 / 2 / 0 | 98 / 2 / 0 |
| Cables and connectors | 45 | 93 / 0 / 7 | 98 / 2 / 0 |
| Devices | 46 | 87 / 0 / 13 | 83 / 9 / 9 |
| Games | 41 | 80 / 12 / 7 | 76 / 20 / 5 |
| Consoles and controllers | 45 | 93 / 0 / 7 | 98 / 0 / 2 |
| Screenshots | 92 | 96 / 2 / 2 | 96 / 4 / 0 |
| Memes | 63 | 98 / 0 / 2 | 100 / 0 / 0 |
| Drawings | 51 | 82 / 2 / 16 | 78 / 6 / 16 |
| Papers | 129 | 97 / 0 / 3 | 99 / 1 / 0 |
| Notes | 42 | 100 / 0 / 0 | 100 / 0 / 0 |
| Receipts | 46 | 100 / 0 / 0 | 100 / 0 / 0 |
| Food and drink | 90 | 97 / 0 / 3 | 98 / 0 / 2 |
| Tools | 50 | 84 / 6 / 10 | 92 / 0 / 8 |
| Boxes and parcels | 50 | 82 / 6 / 12 | 84 / 10 / 6 |
| Other objects | 117 | 91 / 3 / 7 | 93 / 0 / 7 |

Both models fail most when telling a game from a screenshot, and with drawings, boxes and single appliances. Of 22 images that fit no topic, the fast model filed 32% in some folder and the accurate one 41%.

**How to read this.** Fitting and test images come from similar public collections. Personal photos are more varied, so expect a lower score. Small objects, crops and images that could fit two topics are the weakest cases.

The datasets and their declared licenses are listed in the [table above](#material-de-ajuste-y-de-examen). No user photo was used. The images are not distributed with the app or the source.

### Limits

- A topic is a suggestion, not evidence of what a photo contains.
- Detection of documents and sensitive data can fail in both directions.
- Face grouping identifies nobody. You provide the names.
