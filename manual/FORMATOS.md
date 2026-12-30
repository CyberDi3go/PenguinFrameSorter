# Qué puede leer y qué copia Penguin Frame Sorter

[English](FORMATS.md) · [Proyecto](../README.md)

Una vista previa correcta prueba que se pudieron obtener ciertos píxeles. La copia se comprueba por otro camino. Ningún lector de imágenes, vídeo o metadatos produce los bytes de la exportación.

## Matriz de laboratorio

Se usaron archivos sintéticos y muestras públicas verificadas sin recurrir a colecciones personales. La matriz corresponde a `pruebas/matriz.py` y se complementa con `pruebas/metadatos.py`, `pruebas/color.py`, `pruebas/animaciones.py`, `pruebas/archivo_historico.py`, `pruebas/camaras.py`, `pruebas/movimiento.py` y el recuento B. En esta tabla, **sí** significa que al menos una muestra válida de esa familia permitió la operación. **Parcial** indica campos seleccionados, una vista o un muestreo. **NE** significa «No ejecutada». Un resultado no se extiende a otras variantes, cámaras, perfiles o códecs. Las pruebas de lectura de metadatos incluyen dimensiones y tipo cuando no hay EXIF. La copia indica comprobación completa de los archivos ensayados.

| Material | Detección | Metadatos | Vista | Decodificación para análisis | IA local | Copia |
|---|---|---|---|---|---|---|
| JPEG, JPG, JFIF | Sí | Parcial, incluye EXIF de prueba | Sí | Imagen, con reducción JPEG cuando procede | Sí | Sí |
| JPEG con índice MPF en dos muestras MPO | Sí | Parcial | Sí | 2 imágenes en el archivo completo, solo la primera si falta la segunda. Lectura parcial protegida y señalada | Sí | Sí, se conserva cada archivo entero |
| PNG, BMP, TIFF | Sí | Parcial | Sí | Imagen, varios cuadros si el lector los reconoce | Sí | Sí |
| APNG, GIF y WebP animado | Sí | Parcial | Sí | Cuadros muestreados | Sí | Sí |
| WebP estático con extensión falsa | Sí | Parcial | Sí | Imagen | Sí | Sí |
| HEIC y HEIF con HEVC | Sí | Parcial | Sí | Imagen principal con libheif y libde265 | Sí | Sí |
| AVIF con AV1 | Sí | Parcial | Sí | Imagen principal con libheif y dav1d | Sí | Sí |
| JPEG XL estático | Sí | Parcial | Sí | Primer cuadro con libjxl | Sí | Sí |
| JPEG XL animado | Sí | Parcial | Sí | Cuadros temporizados con libjxl | Sí | Sí |
| AVIF animado sintético | Sí | Parcial | Sí | Pista AV1 temporal con FFmpeg y dav1d | Sí | Sí |
| Otras secuencias HEIF o AVIF de cámara | Preparada | NE | NE | Muestreo si se puede decodificar la pista. Imagen primaria protegida si la pista falla y se puede leer la imagen | NE | NE |
| DNG Bayer sintético | Sí | Parcial | Sí | Procesado con LibRaw | Sí | Sí |
| Archivos de ensayo de metadatos DNG, NEF y RW2 | Candidatos RAW | Parcial | Sí | LibRaw devolvió píxeles para 4/4 ejemplos pequeños | Sí | Sí |
| Archivos de ensayo de metadatos CR2, CR3, RAF, MRW y RAW genérico | Candidatos RAW | No interpretables | No | Fallo de análisis en 6/6 rutas, incluida una repetición | No | Sí |
| CR2 completo del paquete `rawtran-doc` | Sí | Parcial, incluye EXIF | Sí | LibRaw, 3596 × 2360, sin recurrir a la miniatura | Sí | Sí |
| Otros RAW completos de cámara, incluidos otros CR2, CR3, NEF, ARW, RAF, ORF y RW2 | Candidatos | NE | NE | Según cámara y LibRaw | NE | NE |
| MOV H.264 y HEVC | Sí | Parcial, incluye QuickTime | Sí | Cuadros muestreados | Sí | Sí |
| MP4 H.264, HEVC de 10 bits y MPEG-4 Parte 2 | Sí | Parcial | Sí | Cuadros muestreados | Sí | Sí |
| M4V H.264 y 3GP H.263 o MPEG-4 Parte 2 | Sí | Parcial | Sí | Cuadros muestreados | Sí | Sí |
| Matroska MKV con FFV1 y AV1 | Sí | Parcial | Sí | Cuadros muestreados | Sí | Sí |
| AVI MJPEG y WebM VP9 | Sí | Parcial | Sí | Cuadros muestreados | Sí | Sí |
| AVI con Cinepak, FFV1 y MSMPEG4v3 | Sí | Parcial | Sí | Siete muestras por vídeo | Sí | Sí |
| MPEG con MPEG-2 y MPG con MPEG-1 | Sí | Parcial | Sí | Cuadros muestreados | Sí | Sí |
| MTS y M2TS con H.264 | Sí | Parcial | Sí | Cuadros muestreados | Sí | Sí |
| Motion Photo sintética con vídeo H.264 añadido al JPEG | Sí | Parcial | Sí | Foto y momentos del vídeo dentro del mismo archivo | Sí | Sí, una pieza |
| XMP, AAE y JSON con correspondencia directa | Sí | Asociación | Sin vista | No se interpretan como instrucciones | No procede | Sí |
| JPEG y MOV truncados, falso ARW con datos arbitrarios | Candidatos | No interpretables | Sin vista | Fallo previsto | Pendiente | Sí, bytes idénticos |
| Sin permisos, vacíos, enlaces, FIFO, desconocidos | Incidencia | No procede | Sin vista | No procede | No procede | Pendiente |
| Documentos y trabajos reconocidos por extensión | Omitidos | Sin apertura de contenido | Sin vista | No procede | No procede | Fuera de la exportación |

**RAW y AVI de referencia.** En `movimiento.txt` se probaron cuatro contenidos de tres paquetes oficiales de Debian documentados en `terceros/movimiento-debian.tsv` y dos repeticiones. Se distinguió el identificador de códec `msmpeg4v3` del decodificador `msmpeg4`. La lectura independiente detectó 68 cuadros distintos en Cinepak, 795 en MSMPEG4v3 y una sola imagen repetida en los diez cuadros del FFV1. Las vistas autorizadas de momentos separados cambiaron solo en los dos primeros. Se verificaron los bytes y las fechas de acceso y modificación de las seis copias, junto con la integridad de los originales y una exclusión. Las muestras no se distribuyen en el repositorio.

**Alcance de la cobertura.** Se ensayaron un vídeo vertical, H.264 de 3840 × 2160, HEVC de 10 bits BT.2020 PQ y vídeo de frecuencia variable con patrones cortos. La prueba de color añadió escalas de grises PQ y HLG con matrices de giro. No se validaron vídeos de horas, recuperación de todos los códecs de una cámara concreta, variantes Dolby Vision, HDR dinámico, HEIC de profundidad o el modo de ráfaga propio de cada fabricante. Las pruebas de matriz no son una decodificación de todos los fotogramas de principio a fin. No hay sonido en el visor. Se conservan todos los canales, pistas y bytes incluidos al copiar.

## Cómo se identifica un archivo

1. El lector aplica primero el perfil, las exclusiones y la política de rutas. Un enlace, archivo especial o problema de acceso queda contabilizado. Los documentos conocidos por extensión, como PDF, ODT, DOCX y TXT, se omiten sin abrir su contenido. Una foto deliberadamente renombrada con una de esas extensiones puede quedar omitida. Se prioriza evitar la apertura de documentos.
2. En los candidatos se contrasta una cabecera de hasta 8192 bytes con firmas de imagen y contenedor. Los sufijos no distinguen mayúsculas. Se comprueban también nombres sin extensión o de extensión desconocida. Un archivo mal identificado, una firma incompleta o una variante sin lector pueden requerir revisión. Nunca ejecutes una copia por su nombre o extensión.
3. Los lectores de imágenes limitan las dimensiones, el tiempo y la memoria. El máximo general es de 120 millones de píxeles. El camino de HEIF, RAW y JPEG XL limita la lectura contigua a 384 MiB. Si no se puede revelar un RAW se intenta su imagen integrada y se indica cuando solo se obtuvo esa vista. Las fotos y los vídeos legibles que no admitan análisis siguen disponibles para copia íntegra con autorización privada.
4. En vídeo, FFmpeg se compila sin red, sin protocolos y con una lista explícita de demultiplexores y decodificadores. Lee únicamente un descriptor de entrada mediante `pread`. Se rechazan aperturas secundarias. Las muestras cubren posiciones de la duración y se añaden puntos alrededor de cambios de luminancia. Se utilizan las duraciones individuales de GIF, APNG, WebP y JPEG XL cuando se pueden leer dentro de los límites. Los primeros tres formatos admiten tablas exactas hasta 2.048 cuadros y 160 millones de píxeles acumulados. Si faltan tiempos, o si se excede ese presupuesto, se indica una aproximación. Se limita la lectura a 20.000 cuadros en los formatos de Pillow y a 4.096 en JPEG XL. Una secuencia corta con tiempos conocidos puede aportar todos los cuadros dentro del número permitido por el perfil. Las imágenes de una secuencia y otros formatos temporales quedan protegidos. La ausencia de una etiqueta en esta muestra no prueba que falte una persona u objeto en otros momentos.
5. Se aplica el giro de presentación al visualizar. Se intenta convertir perfiles ICC compatibles a sRGB con LittleCMS. En vídeo se usa la matriz de color y el rango declarados cuando se reconocen. La vista SDR de PQ y HLG usa una curva aproximada. No equivale a una reproducción HDR calibrada. Los archivos exportados conservan los perfiles, datos de color y metadatos de origen.

## Copias exactas, variantes y auxiliares

Se guarda una entrada por ruta. La clave de candidato de medios contiene tamaño y SHA-256 completo. La lectura se hace en bloques de 1 MiB. Para coincidir se exige también una comparación completa de los bytes. Una reanudación puede reutilizar la suma de una entrada cuya firma de sistema permanezca estable. Las copias se verifican de nuevo en el momento de exportar. Los enlaces físicos se identifican por dispositivo e inodo y se contabilizan aparte. La cifra por inodo es lógica y puede diferir del espacio físico en un sistema con compresión, archivos dispersos o bloques compartidos.

El representante se elige entre las rutas permitidas. Se prefiere la elección manual vigente, después una ruta con conjunto y finalmente el identificador de ruta menor en orden lexicográfico dentro del catálogo. La modificación de una etiqueta EXIF ya produce bytes distintos. El índice visual de parecidos propone candidatos mediante bandas de una huella perceptual, con límites para evitar una comparación cuadrática. Para posibles ráfagas se comprueban además hasta 24 fotografías públicas de la misma carpeta, con el mismo dispositivo y dimensiones y marcas de captura separadas por hasta dos segundos, con el mismo desfase horario o sin zona en ambas. La propuesta requiere también una distancia de hasta 12 bits en la huella visual de 64 bits. Este índice temporal se mantiene en RAM. Puede pasar por alto recortes fuertes, ráfagas o variantes de vídeo. Una sugerencia visual nunca agrupa como exactos dos archivos distintos.

- Una Live Photo puede vincularse por identificador de contenido de la foto y de QuickTime, dando preferencia a compañeros de la misma carpeta. El lector de la foto busca identificadores en marcas de Apple o XMP. Un nombre similar solo genera una duda. La misma imagen puede permanecer asociada a vídeos distintos en conjuntos distintos.
- Para RAW y JPEG se contrasta la base del nombre en la misma carpeta, el dispositivo y la fecha leída. Una coincidencia de nombre sin respaldo no basta. Cuando el archivo contiene foto y vídeo se buscan indicadores de movimiento y un rango ISO BMFF dentro de los mismos bytes. Ninguna referencia externa sirve de entrada.
- Un XMP o AAE con nombre compatible y asociación inequívoca se mantiene con su conjunto. Un XMP común puede acompañar al RAW cuando solo hay uno entre las posibilidades. Los JSON se aceptan si el nombre previo a `.json`, o a `.supplemental-metadata.json`, es el nombre completo del medio en la misma carpeta. Un JSON ambiguo queda señalado sin abrir. Los XMP o AAE dudosos se conservan como auxiliares aparte. Una correspondencia ambigua o truncada por límites de candidatos debe revisarse.
- Los nombres y bytes de los auxiliares se mantienen. No se reescriben sus referencias. Cuando una copia adicional y su conjunto deban ir a ramas distintas, el catálogo y el manifiesto retienen el vínculo lógico. La simulación cuenta las separaciones. Conviene comprobarlas antes de autorizar.
- Los indicios de privacidad se extienden a duplicados y asociaciones. Las animaciones detectadas, los vídeos, las vistas parciales y el contenido no evaluado se tratan como privados. Los detectores pueden equivocarse. La revisión de elementos sensibles se hace solo a petición.

## Tres comprobaciones de conservación

**Ejemplos adicionales de cámara.** En `camaras.txt` se probaron 21 archivos de referencia de Exiv2 y ExifTool más tres copias con fechas y nombres propios. En los once casos del grupo de imágenes y vídeos ordinarios hubo píxeles, vista e inferencia. Entre los trece ejemplos destinados al control de metadatos hubo cuatro vistas y nueve fallos de lectura. La colección de prueba incluye archivos muy pequeños que no representan negativos digitales completos. Las 24 rutas requirieron autorización y sus copias conservaron todos los bytes. Dos campos de modelo EXIF correspondían a la misma familia de teléfonos. Un campo de modelo no autentica el dispositivo. Faltan pruebas con originales completos y de procedencia conocida de teléfonos con iOS y Android.

**HEIC con varias imágenes.** El lector pide a libheif la imagen principal y el número de imágenes principales del contenedor. Si hay más de una, la vista parcial requiere revisión privada. La exportación autorizada conserva el contenedor completo, incluidas las miniaturas internas. La prueba `ejemplos.txt` comprueba este caso con dos nombres distintos y dos imágenes principales. El recuento de imágenes principales no identifica necesariamente todas las imágenes auxiliares de un fabricante.

**Interior del archivo.** La copia provisional y la publicada se comparan completas con el origen mediante tamaño, SHA-256 y lectura byte a byte. La comprobación de campos legibles contrasta, según el lector, dimensiones, orientación, fecha con fracción y zona, dispositivo, duración, códec, señales de ICC, GPS, EXIF, IPTC, XMP, identificador, movimiento, HDR y número de cuadros. No todos los lectores interpretan todos esos campos. «Metadatos no interpretables» es compatible con «Bytes idénticos». La fecha se presenta tal como puede leerse. Si no se puede validar se muestra «Fecha desconocida». La fecha del día de organización no sustituye a la de captura.

**Compañeros.** Cada auxiliar incluido tiene su propio archivo, firma y verificación íntegra. La asociación permanece en el catálogo, con identificadores opacos para el manifiesto. Las diferencias entre versiones de un auxiliar se mantienen por ruta.

**Sistema de archivos.** Se intentan conservar acceso y modificación en nanosegundos y los atributos extendidos de usuario compatibles y seguros. Se leen de nuevo los valores finales. PenguinFrameSorter limita los permisos de copia al dueño y retira ejecución, permisos especiales y escritura compartida. No propaga capacidades ni marcadores conocidos de confianza del escritorio. Hay límites de lectura de atributos y no se garantizan ACL, dueño, grupo ni atributos especiales. La fecha de cambio de estado y, por lo general, la de nacimiento pertenecen al archivo nuevo. El sistema puede redondear tiempos o actualizar el acceso si otra aplicación lee la salida. El informe del catálogo distingue los campos leídos y sus diferencias. Una exportación con todos los bytes verificados puede presentar diferencias de atributos. No implica conservación total de los atributos del sistema.
