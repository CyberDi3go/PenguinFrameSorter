# Procedencia, licencias y alcance de la verificación

[English](PROVENANCE.md) · [Seguridad](SEGURIDAD.md) · [Avisos de dependencias](AVISOS.md)

**PenguinFrameSorter 1.0-dev es una aplicación nueva a medida, pendiente de validación.** Carece de un historial público de mantenimiento, firma de un distribuidor reconocido, auditoría independiente o aprobación por Arch Linux. No se puede atribuir a PenguinFrameSorter la reputación de los proyectos que utiliza. Si tu política exige que cada ejecutable esté publicado y avalado por un proveedor oficial, no lo ejecutes. Puedes examinar el código y los manifiestos sin arrancarlo.

El material de construcción se obtuvo de los proyectos y repositorios oficiales indicados aquí. Ninguna dirección de este documento se utiliza para conectarse desde PenguinFrameSorter. No hay descargadores en el código de ejecución ni en los procedimientos de recompilación entregados. No se han usado archivos de usuarios para ajustar, probar o verificar los modelos.

El código original se distribuye bajo GPL-3.0-o-posterior, **sin garantía**, en la medida que permita la ley. Consulta en particular las secciones 15 a 17 de `COPYING`. El repositorio público contiene código en desarrollo y documentación. Antes de distribuir binarios, verifica las licencias de cada componente y peso, obligaciones de entrega de fuentes y avisos, marcas, derechos de terceros, patentes de códecs según la jurisdicción y normativa sobre datos personales. No se afirma que exista autorización universal para todos los usos o países.

## Qué cubre cada comprobación

- El **SHA-256** permite detectar cambios con respecto a un valor de confianza. Una lista entregada junto con el binario no autentica por sí misma la identidad de su autor. Los modelos y archivos del núcleo tienen verificación adicional al abrir.
- Para los **paquetes de construcción de Debian**, se verificó la firma de `InRelease` mediante `sqv` y el llavero del constructor. Se cotejaron las longitudes y sumas de `Packages.xz` y `Sources.xz` con el texto firmado, el nombre de la rama y después la versión, el tamaño y el SHA-256 de cada paquete o fuente. El constructor extrae archivos ordinarios. No ejecuta scripts de instalación de paquetes. No se añade ningún repositorio a Arch.
- La **compilación local** combina archivos de distribución y componentes compilados a partir de fuentes. El origen oficial de las fuentes no constituye una firma del binario resultante. Se han evitado formatos que requieran ejecutar código de un repositorio remoto para cargar el modelo.
- Para los **modelos**, se usan identificadores publicados en los propios proyectos, sumas calculadas al preparar el lote y verificaciones sobre los bytes que se van a usar. Los identificadores de Git sirven para cotejar la versión de un archivo. No constituyen una certificación criptográfica del proveedor.
- **No se ha hecho** una auditoría independiente, una certificación de ausencia de malware ni una evaluación exhaustiva de vulnerabilidades actuales o futuras de cada códec, biblioteca o controlador. No hay actualizaciones automáticas. Repite la revisión antes de cambiar de versión.

## Programa y componentes de ejecución

El código original de PenguinFrameSorter se ofrece bajo **GPL-3.0-o-posterior**, con el texto en `COPYING` en las fuentes y `licencias/PenguinFrameSorter.txt` en el portátil. La licencia de cada componente ajeno se conserva por separado. Consulta `licencias/distribucion/`, `licencias/textos/` y los textos específicos. En caso de diferencias prevalecen las licencias originales. La cabecera oficial de Microsoft mantiene su aviso MIT.

| Función | Componente de referencia | Procedencia |
|---|---|---|
| Entorno de ejecución | CPython 3.13.5, Qt 5.15.15, PyQt5 5.15.11, DejaVu | Debian 13, ramas oficiales main |
| Catálogo y cifrado | SQLite 3.46.1, libsodium 1.0.18 | Debian 13 |
| Sumas y arranque nativo | OpenSSL 3.5.10, glibc estática 2.41-12+deb13u6, libgcc 14.2.0-19 | Objetos de paquetes verificados |
| Visión local | NumPy 2.2.4 y ONNX Runtime 1.21.0 de Debian, operaciones propias de CLIP | Sin extensiones de modelo de terceros ni código Python de pesos |
| Fotografías | Pillow 11.1.0, libheif 1.23.7, libde265 1.1.3, dav1d 1.5.1, LibRaw 0.21.4, libjxl 0.11.2 y bibliotecas de imagen | Debian 13 |
| Vídeo | FFmpeg 8.1.4 y dav1d | Fuentes firmadas por FFmpeg y biblioteca de Debian |
| OCR y códigos | Tesseract 5.5.0, Leptonica 1.84.1, ZBar 0.23.93 | Tesseract y ZBar recompilados desde los archivos originales comprobados en los índices de fuentes de Debian |
| Aceleración opcional | Cargador Vulkan 1.4.309, controlador RADV de Mesa 25.0.7 y programa de cálculo propio | Debian 13 y código local. Requiere amdgpu en el equipo |
| Interfaz con el sistema | Cargador ELF, familia glibc, X11 local o Xwayland | Sistema Arch del usuario. No se instala ningún paquete del sistema |

Las revisiones completas de distribución están en `componentes.tsv`. Los 125 registros incluyen paquetes de código incorporado, objetos de enlace y referencias para las licencias. No se usan todas las funciones de esos paquetes. Por ejemplo, las bibliotecas de lectura de códigos y OCR del portátil son compilaciones reducidas propias. Las entradas Debian de Tesseract y ZBar identifican las fuentes y los avisos legales de referencia.

- `archivos.tsv` enlaza 731 archivos incorporados con su ruta en el paquete verificado, nombre de paquete y suma.
- `textos.tsv` identifica 148 archivos de licencias de la distribución. Se añaden los avisos específicos junto al programa.
- `componentes.sha256` cubre todos los archivos del núcleo. El lanzador estático lleva la suma de este inventario. `SHA256SUMS` del portátil cubre también el lanzador, modelos, tablas y manuales. Las carpetas vacías de montaje se deben conservar.
- `modelos.json` identifica seis archivos. El mismo contenido se entrega en `modelos/manifest.json` en las fuentes.
- `terceros/portable/` y `terceros/laboratorio/` son listas independientes. El banco incluye QtTest, una plataforma gráfica de prueba y Vulkan por software. El portátil excluye los modos de laboratorio.
- `terceros/kit.tsv` fija 137 paquetes para reconstrucción y pruebas. `terceros/constructor.tsv` describe las versiones de las herramientas ya presentes en el constructor. `terceros/fuentes.tsv` relaciona el portátil con 89 paquetes fuente. `terceros/fuentes-kit.tsv` cubre 94 paquetes fuente y 308 archivos de la entrega complementaria, incluidos los cambios de distribución. Las fuentes complementarias se entregan aparte para que no sea necesario instalarlas ni extraerlas para usar la guía.

### Variante Flatpak

La aplicación y los modelos se distribuyen en un solo `.flatpak` para CPU. El entorno compartido `org.freedesktop.Platform/x86_64/26.08` procede de Flathub y se instala por separado mediante el gestor cuando sea necesario. La fuente del entorno no acredita la autoría ni la seguridad de la aplicación. La prueba fijó el commit de plataforma `55c0997eecae4eeeb6701b6f95c830388eee17280bb4d9e48f5e50368200188b` y contrastó el árbol instalado. La compilación enlaza su propia barrera Landlock. `terceros/menu-flatpak.sha256` y `terceros/publicacion-flatpak.sha256` identifican los ficheros propios. El entorno compartido y los componentes del gestor indicados en `terceros/flatpak-laboratorio.tsv` son externos al programa. La aplicación carece de firma de un editor reconocido.

## Arranque de CPython

La biblioteca `libpython3.13.so.1.0` procede del paquete `libpython3.13` de Debian 13, versión `3.13.5-2+deb13u5`. El SHA-256 del archivo .deb es `aa4cdb7e15f5f445ab268160d428518a4daf2a086ee3e6ea30f6082785236dea`. La biblioteca extraída tiene SHA-256 `362412239e5c87cbcd67c720f368ebf414632bfad3e0f30d1e3e95db9cc60b55`. Las bibliotecas estándar y extensiones proceden de los paquetes de la misma versión. Se usa el aviso de derechos al que remiten los enlaces de documentación del paquete.

`seguridad/entrada.c` sustituye al intérprete de propósito general del entorno de construcción. Solo carga la biblioteca después de repetir el filtro y restringe los parámetros de Python a una secuencia fija. Se compila como PIE. `util/auditar.py` verifica los permisos y las propiedades de los encabezados ELF sin lanzar el software inspeccionado. Los objetos con carga dinámica se resuelven de forma inmediata por `LD_BIND_NOW`. Esta opción no convierte en protección RELRO completa los binarios que se enlazaron solo con protección parcial.

## Procedencia de los pesos

| Archivo | Proveedor y versión | Comprobación | Licencia declarada |
|---|---|---|---|
| `clip.f16` | OpenAI, CLIP ViT-B/32 | El archivo original de pesos coincide con el SHA-256 publicado por OpenAI. Se concatenaron los 305 bloques numéricos de la versión exacta con `util/pesos.py`. Se vuelve a comprobar el resultado | MIT |
| `bpe.gz` | OpenAI, vocabulario simple de CLIP 16e6 | Identificador del archivo Git `7b5088a527f720063f044eb928eee315f63b2fc0` y SHA-256 local | MIT |
| `yunet.onnx` | OpenCV Zoo, YuNet de marzo de 2023 | SHA-256 de Git LFS del proyecto | MIT |
| `sface.onnx` | OpenCV Zoo, SFace de diciembre de 2021 en int8 | SHA-256 de Git LFS del proyecto | Apache-2.0 |
| `spa.traineddata` | Tesseract OCR, tessdata_fast español | Identificador del archivo Git `72e901f13ca52cfe34cf239a368b9ed3c0ddaf26` y SHA-256 local | Apache-2.0 |
| `eng.traineddata` | Tesseract OCR, tessdata_fast inglés | Identificador del archivo Git `bbef4675053b5b468cdb477053e28b1c698ba08e` y SHA-256 local | Apache-2.0 |

Las direcciones originales y las sumas completas están en `modelos.json`. El identificador del archivo oficial de OpenAI antes de la conversión es `40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af`. La conversión no importa PyTorch ni interpreta objetos pickle. El portátil no contiene el archivo de pesos de PyTorch. El SHA-256 del archivo numérico resultante es `0615a2ecc7d967e4e95103f10bb0a7a984c64ab47766153ca5f2786a70301c8e`. Los filtros de la biblioteca usan etiquetas, términos conocidos y decisiones locales. La búsqueda directa usa el codificador de texto local y el vocabulario verificado para comparar una frase con representaciones visuales de los píxeles. El índice de esa sesión solo reside en memoria. Los conceptos fijos de CLIP se calculan durante la compilación, sin texto ni imágenes personales.

Para la interfaz de ONNX Runtime se usó la cabecera `include/onnxruntime/core/session/onnxruntime_c_api.h` de `microsoft/onnxruntime`, etiqueta `v1.21.0`, con SHA-256 `7783e9664bdb0b1b36145b5c8587dd1bc9a399aa000edf2e3dd03003cafc6882`. La biblioteca empleada en ejecución procede de la distribución firmada. Los binarios del modelo se cargan desde memoria y se aceptan solo las versiones previstas.

## Fuentes de vídeo y OCR

La versión `ffmpeg-8.1.4.tar.xz` procede de `https://ffmpeg.org/releases/`. Su SHA-256 es `8155bdaf6640bfcec206d543a152832d1737a225eb64edf7d9e4f912f0f04bac`. `util/ffmpeg.sh` verifica el archivo y la firma de la clave de publicación `FCF986EA15E6E293A5644F10B4322F04D67658D8`. Se incluyen el archivo fuente, la firma y la clave pública. El código de vídeo se puede volver a compilar y enlazar desde el kit. La compilación de FFmpeg limita los componentes, desactiva red, protocolos, dispositivos, herramientas y autodetección. El permiso de uso de un códec puede depender de la legislación local.

El kit incorpora los originales de `tesseract_5.5.0.orig.tar.gz` y `zbar_0.23.93.orig.tar.gz` con suma cotejada contra los índices de Debian. Se recompilan con `util/ocr.py`. Tesseract se construye sin cURL, libarchive, herramientas de entrenamiento, ScrollView ni OpenMP. De ZBar solo se incorporan las unidades necesarias para leer una imagen en memoria. No se incluyen cámara o bus de sesión. El paquete de fuentes complementarias aporta además los archivos de distribución correspondientes.

## Qué se ha verificado en el laboratorio

Los documentos `InRelease` incluidos corresponden a **trixie** del 21 de noviembre de 2026, **trixie-security** del 29 de diciembre y **trixie-updates** del 30 de diciembre. Los dos últimos indicaban validez hasta el 5 y el 6 de enero de 2027 respectivamente, en UTC. Se comprobaron dentro de su periodo de vigencia. El modo histórico permite reproducir las mismas versiones, conserva las comprobaciones de firma, nombre, índice, versión y contenido y no acredita que sigan actualizadas.

Para contrastar el entorno de Arch se han usado archivos oficiales separados del producto.

| Archivo | SHA-256 | Huella OpenPGP del firmante |
|---|---|---|
| `archlinux-bootstrap-2026.12.01-x86_64.tar.zst` | `9aae9261f3cbbbec396f73ca0173834f0f451e33679ad753f1a80a0dec7eeb0c` | `3E80CA1A8B89F69CBA57D98A76A5EF9054449A5C` |
| `linux-7.3.11.arch1-2-x86_64.pkg.tar.zst` | `a26197d0d41e819ac89554e80f9383137c5e7e8441145ac5bd81e28d14beec82` | `05C7775A9E8B977407FE08E69D4C5AA15426DA0A` |

El cotejo inicial partió de la suma oficial del bootstrap, la base de paquetes core y las firmas separadas. `util/preparar_arch.py` vuelve a comprobar las sumas, el llavero y la firma. Para cada firmante se comprobaron cinco certificaciones del identificador de Arch con las claves maestras activas de ese llavero. La verificación depende de los valores iniciales contrastados y de la confianza en el llavero de la instantánea. Una comprobación independiente puede hacerse desde un sistema Arch con su propio llavero actualizado. Las firmas se incluyen en el kit, sin redistribuir un sistema Arch ni máquinas virtuales.

Las herramientas de la máquina virtual de prueba, entre ellas QEMU, SeaBIOS, mke2fs y la pantalla X11 de ensayo, se extrajeron en una carpeta desechable del constructor Debian a partir de paquetes oficiales verificados. El inventario adicional figura en `terceros/virtualizacion.tsv`. En `terceros/pantalla.tsv` se identifican los cuatro paquetes de prueba de Weston y Xwayland, contrastados también con los índices firmados. No se instalan ni forman parte del portátil. No se usa un acelerador de virtualización del equipo, una tarjeta de red emulada, un puente, una carpeta de usuario ni un disco físico compartido. El programa de la prueba se inicia sin privilegios dentro del invitado.


## Otros entornos de prueba

Los paquetes de esta sección se emplean para comprobar compatibilidad y aislamiento en el laboratorio. Quedan fuera del ejecutable, del catálogo y de la distribución portable.

- **Debian 13.** Se extrajeron nueve archivos de la biblioteca de ejecución de `libc6`, versión `2.41-12+deb13u6`, de la rama trixie-security, SHA-256 `e9bb3497fa0def62266ef6300d07ce830ef52d52922352723417d3719ef87f0e`.
- **Ubuntu 24.04.** Se utilizó el índice de noble-security del 30 de diciembre de 2026 a las 03:33:54 UTC. `sqv` verificó la firma de `InRelease` con la huella `F6ECB3762474EDA9D21B7022871920D1991BC93C`. Se cotejó el índice con la firma, y el paquete `libc6` versión `2.39-0ubuntu8.14` con ese índice. Su SHA-256 es `d8a19cfaa7f524f8027ba84763c984c2ca1667cc73f22c8bf9b9f8160e1019b6`. La prueba de nueve archivos comparte el kernel del constructor. `pruebas/glibc.py` y `COMPILAR.md` identifican los ficheros auxiliares.
- **Discos sintéticos.** `terceros/discos.tsv` contiene nombres, tamaños, sumas y firmantes de seis paquetes de Arch para preparar imágenes de Btrfs, XFS y exFAT. El cotejo de las firmas OpenPGP utiliza las claves maestras del mismo bootstrap. Las herramientas de preparación operan sobre archivos ordinarios de nueva creación en un recinto sin dispositivos de disco. Los módulos de sistema de archivos proceden del mismo paquete firmado que el kernel virtual. El ordenador que ejecuta la aplicación no recibe ninguna de estas utilidades ni módulos del programa.
- **Windows.** Se contrastaron seis paquetes de MinGW-w64 con los índices de Debian. El inventario `terceros/windows.tsv` incluye versiones y sumas. Se usaron para compilar dos veces una prueba autónoma. La ejecución de ese programa bajo Windows y la validación de sus políticas están pendientes. Solo se incluye el código del experimento en la entrega de fuentes.

## Material de evaluación

Las fotos y vídeos de laboratorio se mantienen fuera del repositorio y de la entrega. Los archivos `terceros/escenas.tsv` y `terceros/camaras.tsv` identifican archivos de fuentes de Debian. Los registros de aves y fauna se refieren a ejemplos con información de licencia pública. Para las 111 fotos del banco de fauna se comprobó CC0 tanto en la ficha como en la fotografía. Los dos bancos de programas usan 75 imágenes de trece paquetes de Debian. El negativo CR2 completo y tres vídeos AVI sin audio provienen de `rawtran-doc`, `mrpt-common` y `opencv-doc`. Sus registros están en `terceros/movimiento-debian.tsv` y `terceros/movimiento.tsv`. Los ensayos consultan las copias ya disponibles, verifican las sumas y leen únicamente los miembros previstos. Las licencias de estos materiales son independientes. No se adquieren derechos de redistribución por ejecutar las pruebas.

## Publicación del código en desarrollo

El inventario SPDX 2.3 del kit incluye dependencias del portátil y referencias a los modelos. El archivo `terceros/publicacion.sha256` fija los tres puntos de comparación de esta construcción. Las listas `manual/codigo.lista` y `manual/evidencias.lista` separan el material revisado de los datos de trabajo del laboratorio. El historial Git y la licencia del código se pueden revisar por separado.

El nombre de trabajo elegido es **Penguin Frame Sorter**. El icono del pingüino que sostiene una foto se dibujó desde cero para este proyecto, con trazados geométricos y degradados sencillos. Los trazados de `pfsorter/emblema.py` se distribuyen en las mismas condiciones que el código. La aplicación los pinta en memoria. El empaquetador crea un SVG estático para el menú sin scripts, enlaces ni referencias a imágenes. No se ha incorporado ningún logotipo de terceros.

Las búsquedas preliminares sin coincidencia exacta en índices públicos de software no reservan el nombre ni descartan coincidencias fonéticas, territoriales, comerciales o de marca. El proyecto no se presenta como producto de Arch Linux, OpenAI, OpenCV, Microsoft, Debian, Ubuntu ni de los demás proveedores. Sigue pendiente la revisión del nombre y de las condiciones de distribución para un lanzamiento.
