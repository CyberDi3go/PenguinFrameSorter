# Revisión y construcción sin conexión

> Para la 1.0 empieza por [la guía desde GitHub](RECONSTRUIR.md) y [el registro de la edición](EDICION.md). Esta guía conserva las instrucciones históricas de desarrollo, las dependencias del constructor y la preparación de la plataforma. Los comandos antiguos del portable y los identificadores `1.0-dev` corresponden al árbol de desarrollo.

[Build instructions in English](BUILD.md) · [Independent verification](VERIFY.md)

Este manual se dirige a quien vaya a **auditar o reconstruir** el programa. La aplicación portable no necesita estas herramientas ni descarga nada. No ejecutes utilidades de construcción en tus carpetas de fotos. Usa un entorno aislado, desechable y sin conexión, con un usuario normal. No instales paquetes de Debian en Arch.

## Archivos de la entrega

| Archivo | Contenido |
|---|---|
| `PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst` | Directorio `PenguinFrameSorter 1.0-dev` con el lanzador, dependencias, pesos, avisos legales y documentación |
| `PenguinFrameSorter-1.0-dev-x86_64.flatpak` | Una aplicación con dependencias privadas, modelos, licencias y guías. El gestor utiliza Freedesktop 26.08 |
| `Muestra-PenguinFrameSorter.tar.zst` | Directorio `Prueba PenguinFrameSorter`, dos árboles sintéticos y guía de uso |
| `PenguinFrameSorter-1.0-dev-revision.tar.zst` | Directorio `Revision-PenguinFrameSorter` para lectura, solo texto UTF-8 sin permisos de ejecución. Código de PenguinFrameSorter, ensayos, manuales, avisos e inventarios. Sin binarios, pesos ni paquetes externos |
| `PenguinFrameSorter-1.0-dev-fuentes.tar.zst` | Directorio `PenguinFrameSorter` con el código, pruebas, resultados, herramientas de construcción, índices firmados, paquetes locales y fuentes de las bibliotecas recompiladas |
| `PenguinFrameSorter-1.0-dev-terceros.tar.zst` | Directorio `Fuentes-PenguinFrameSorter` con los paquetes fuente completos de las dependencias de distribución |
| `PenguinFrameSorter-1.0-dev.spdx.json` | Inventario de componentes de la distribución en SPDX 2.3 |
| `PenguinFrameSorter-1.0-dev.bundle` | Historial Git local para revisión y continuidad. El paquete de reconstrucción lleva por separado los insumos externos |
| `SHA256SUMS` | Sumas SHA-256 de los archivos publicados. Conserva una referencia independiente para cotejarlas |

El kit de fuentes utiliza los pesos de la carpeta portable. El complemento de terceros permite inspeccionar o reconstruir dependencias de distribución. No se necesita ese complemento para recompilar PenguinFrameSorter a partir de las bibliotecas verificadas que ya incluye el kit. No redistribuimos un sistema operativo, el compilador del anfitrión o un disco de máquina virtual.

## Cotejo de los archivos

[Las sumas de ensayo](../terceros/ensayo.sha256) cubren el portable, la muestra, el Flatpak único y el inventario SPDX de esta compilación. Si dispones de una copia independiente y verificada de esa lista, guárdala como `ensayo.sha256` y ejecuta el siguiente comando en el directorio privado de descargas **antes de extraer nada**.

```sh
sha256sum --strict --check --ignore-missing ensayo.sha256
```

Exige una confirmación explícita de **cada** archivo que vayas a utilizar. El comando admite ausencias. Una lista sin firma no autentica a quien la publica. Las sumas de Flatpak corresponden a esta exportación concreta. En otras exportaciones pueden cambiar las fechas y los metadatos de OSTree. Compara también los contenidos instalados.

Haz este primer control con herramientas de confianza. Si la suma publicada no coincide, no abras el programa ni ejecutes sus scripts. Desde la carpeta donde están las descargas, en un directorio de trabajo vacío y privado, estos comandos corresponden a una extracción completa.

```sh
umask 077
export LC_ALL=C.UTF-8
sha256sum --check --ignore-missing SHA256SUMS
tar -xf PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst
tar -xf PenguinFrameSorter-1.0-dev-revision.tar.zst
tar -xf PenguinFrameSorter-1.0-dev-fuentes.tar.zst
tar -xf PenguinFrameSorter-1.0-dev-terceros.tar.zst
tar -xf Muestra-PenguinFrameSorter.tar.zst
(cd "PenguinFrameSorter 1.0-dev" && sha256sum --check --quiet SHA256SUMS)
(cd "PenguinFrameSorter 1.0-dev/nucleo" && sha256sum --check --quiet ../componentes.sha256)
(cd "Prueba PenguinFrameSorter" && sha256sum --check --quiet SHA256SUMS)
(cd "Fuentes-PenguinFrameSorter" && sha256sum --check --quiet SHA256SUMS)
(cd Revision-PenguinFrameSorter && sha256sum --check --quiet SHA256SUMS)
(cd PenguinFrameSorter && sha256sum --check --quiet SHA256SUMS)
(cd "PenguinFrameSorter 1.0-dev" && sha256sum --check ../Revision-PenguinFrameSorter/terceros/publicacion.sha256)
```

`--ignore-missing` permite elegir descargas. Comprueba que se haya validado expresamente cada archivo que pretendas usar. Para una primera lectura sin ejecutar código del proyecto puedes tomar solo el paquete de revisión, abrir sus archivos en un editor de texto y omitir los comandos para los demás paquetes. Para compilar utiliza el kit completo. No extraigas sobre una versión anterior. Los directorios vacíos de la aplicación tienen una función de aislamiento y deben conservarse. La consulta `sha256sum` por sí sola no detecta un archivo adicional. La revisión de estructura y ELF se hace desde el código del kit después de cotejarlo.

```sh
cd PenguinFrameSorter
/usr/bin/python3 -B util/auditar.py "../PenguinFrameSorter 1.0-dev"
```

El inventario de procedencia en `terceros/inventario.spdx.json` se entrega también como `PenguinFrameSorter-1.0-dev.spdx.json`. Para regenerarlo en memoria y compararlo con la referencia usa `/usr/bin/python3 -B util/inventario.py` desde la raíz de las fuentes o de la revisión. El código solo necesita la biblioteca estándar. Los enlaces son referencias de procedencia y no se consultan. Cada suma identifica el objeto indicado. La suma de un archivo .deb identifica el paquete de origen. Los ficheros incorporados tienen sumas propias en `archivos.tsv`. Los avisos y la relación de fuentes se incluyen por separado. El inventario sigue la estructura de paquetes de SPDX 2.3. No se ha certificado con un validador independiente ni cotejado con todos los avisos de vulnerabilidad.

El verificador contrasta los SHA-256 del lanzador, el inventario del núcleo y la lista de sumas de toda la distribución con `terceros/publicacion.sha256`. Comprueba los módulos Python del programa contra el código fuente del kit, los seis directorios vacíos de montaje, las entradas, el permiso de ejecución restringido al lanzador y al punto de entrada fijo, los inventarios de terceros, los pesos y la suma del inventario del núcleo incluida en el lanzador. Usa `readelf` para comprobar dependencias, arquitectura, rutas de carga, pila, reubicaciones y encabezados `GNU_RELRO`. Comprueba también que los ejecutables sean PIE, que los objetos recompilados pidan resolución inmediata y que ningún segmento `LOAD` tenga permisos de escritura y ejecución a la vez. La aleatorización de direcciones depende del sistema al ejecutar. No arranca el programa inspeccionado. Estos controles asumen que el verificador, el sistema y los inventarios de referencia son fiables.

## Entorno del constructor

Se usó Debian 13 amd64 como entorno de compilación independiente, con GNU binutils 2.44, GCC y G++ 14, GNU Make 4.4.1, CPython 3.13, NumPy, Pillow, pkgconf, cabeceras de Linux, glibc y zlib, las bibliotecas de enlace mencionadas en el `Makefile` y las herramientas `dpkg-deb`, `gpg`, `sqv`, `tar`, `zstd` y utilidades básicas de GNU. La relación de versiones está en `terceros/constructor.tsv`. Se requiere el llavero Debian oficial en `/usr/share/keyrings/debian-archive-keyring.pgp`. Debe estar presente antes de empezar. CMake, otras cabeceras y los objetos de enlace del lanzador quedan seleccionados por los paquetes del kit. No ejecutes el proceso como administrador, con `python -O`, con inyección de bibliotecas o con herramientas de orígenes no comprobados.

El entorno de ejecución está destinado a **Arch Linux x86_64**. Allí se espera el cargador ELF, una glibc compatible con símbolos hasta al menos `GLIBC_2.39`, sus bibliotecas de compatibilidad y un servidor X11 local ya activo. Si el escritorio usa Wayland se necesita Xwayland disponible en esa sesión. Las referencias de Arch son los paquetes oficiales `glibc`, `xorg-server` o `xorg-xwayland` y un kernel Linux compatible. El acelerador opcional requiere un nodo amdgpu permitido y las funciones de Vulkan descritas en `ESTADO.md`. No requiere instalar Python, PyQt, FFmpeg, ROCm ni controladores de un repositorio externo. Si el núcleo o la política local niegan los mecanismos de aislamiento, no los debilites para iniciar el programa.

## Reconstrucción local del portátil

Cada reconstrucción completa se hace desde una **extracción nueva** del kit. La carpeta de compilación debe tener una ruta sencilla sin espacios ni caracteres especiales por las reglas de Make y las herramientas de terceros. La ruta de la aplicación terminada sí admite espacios. Reserva varios GiB para el árbol de trabajo. Los comandos siguientes se ejecutan en `PenguinFrameSorter`.

```sh
/usr/bin/python3 -B util/reconstruir.py --modelos "../PenguinFrameSorter 1.0-dev/modelos" --procesos 2
/usr/bin/python3 -B util/auditar.py "dist/PenguinFrameSorter 1.0-dev"
cmp "dist/PenguinFrameSorter 1.0-dev/componentes.sha256" "../PenguinFrameSorter 1.0-dev/componentes.sha256"
cmp "dist/PenguinFrameSorter 1.0-dev/PenguinFrameSorter" "../PenguinFrameSorter 1.0-dev/PenguinFrameSorter"
cmp "dist/PenguinFrameSorter 1.0-dev/SHA256SUMS" "../PenguinFrameSorter 1.0-dev/SHA256SUMS"
```

El script realiza estos pasos locales.

1. Comprueba los seis archivos de modelos y copia las versiones autorizadas al directorio de construcción. El modelo CLIP de la aplicación ya tiene formato numérico. Si se dispone del archivo original exacto de OpenAI en lugar de la conversión, `util/pesos.py` permite inspeccionar y repetir la extracción de los bloques de esa versión en otra copia desechable del proyecto.
2. Verifica las firmas de los índices y la correspondencia de todos los archivos de los 137 paquetes del constructor. La opción `--historico` mantiene el contraste de firmas, nombres, versiones, longitudes y sumas aun cuando ya haya caducado un índice de esta instantánea. No permite cambiar versiones ni descargar. Para exigir vigencia adicional en la fecha de consulta usa `/usr/bin/python3 -B util/procedencia.py terceros/kit.tsv`.
3. Extrae solo archivos ordinarios necesarios para construir. No instala ni ejecuta scripts de mantenimiento de paquetes. Vuelve a verificar los índices de fuentes y los originales de Tesseract y ZBar que se recompilan.
4. Verifica la firma de FFmpeg. Compila el filtro, los lectores, las operaciones de CLIP, el enlazador a ONNX Runtime, la ruta Vulkan y el programa de cálculo SPIR-V. Construye las bibliotecas reducidas de OCR y códigos. Los conceptos fijos de texto se codifican con CLIP.
5. Copia los componentes fijados y coteja los SHA-256 de los inventarios de distribución. Calcula el inventario del núcleo, compila el lanzador estático con la suma del inventario, genera `SHA256SUMS` y revisa la entrega.

No uses una suma distinta sin averiguar el motivo. El código de los modelos, la ruta de compilación, las bibliotecas del constructor, el compilador, la aritmética de CPU y las opciones de optimización pueden influir en el resultado. No hay promesa de recompilación idéntica en cualquier entorno.

## Reconstrucción de Flatpak sin red

Usa el mismo árbol recién reconstruido en un entorno desechable del constructor. No utilices `--laboratorio`. El banco de referencia emplea Flatpak 1.16.6 de Debian, Bubblewrap, OSTree, `desktop-file-validate` y `dbus-daemon`. Los modelos y las dependencias verificadas deben haberse preparado para el portable. Los tres primeros pasos son locales y no necesitan instalar la plataforma.

```sh
/usr/bin/python3 -B util/paquetes.py preparar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
(cd build/flatpak/individual/paquetes && sha256sum --strict --check SHA256SUMS)
```

`preparar` crea la aplicación en `build/flatpak/individual/carga`, con las reglas Landlock, el menú y el icono. El perfil declara el socket local X11. No hay concesiones de carpetas. `cotejar` contrasta el menú, el icono, los permisos, los manifiestos y los componentes con las referencias del kit. `exportar` repite la auditoría y crea el repositorio OSTree y el único paquete. La exportación especifica el descriptor de Flathub para que el gestor del usuario pueda resolver `org.freedesktop.Platform/x86_64/26.08`. No descarga el entorno durante la construcción. Los procesos de Flatpak se ejecutan sin red, con un bus privado y solo la salida de su etapa como carpeta de trabajo escribible.

### Cotejar el contenedor y la revisión

`build-export` fija la fecha de la revisión. El generador del paquete también incluye una hora de creación en el delta estático de OSTree. En esta prueba los SHA-256 de los dos archivos fueron distintos. Consulta el [cotejo de la segunda construcción](RESULTADOS.md#segunda-construcción-del-flatpak). La suma de la descarga se verifica íntegra incluso si el contenido instalado coincide.

Después de comprobar la descarga con `sha256sum`, puedes examinar el ejemplar situado bajo `dist/` desde las fuentes de esta revisión. La segunda orden es solo para comparar la salida de una compilación propia bajo `build/flatpak/individual/paquetes/`.

```sh
/usr/bin/python3 -I -B pruebas/huella_paquete.py --entrega
/usr/bin/python3 -I -B pruebas/huella_paquete.py --reconstruccion
```

El comparador abre el archivo fijo en modo de lectura y comprueba su tamaño. Se basa en el segundo campo del GVariant `(a{sv}tayay(a{sv}aya(say)sstayay)aya(uayttay)a(yaytt))`, un entero de 64 bits en orden de red. La posición corresponde solo a estos registros. Al cambiar de versión vuelve a verificar la estructura completa con GLib. Ningún resultado de `--reconstruccion` autoriza a instalar o publicar un archivo.

### Entorno verificado para la prueba de instalación

La verificación de instalación requiere una copia **de laboratorio**, obtenida por separado. Prepara una cuenta o una máquina virtual nueva, sin datos personales, con la clave y la dirección de Flathub comprobadas por un canal de confianza. Estas órdenes de aprovisionamiento usan red. Ejecútalas únicamente en ese entorno independiente si necesitas obtener la plataforma.

```sh
flatpak remote-add --user flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user --no-deps --no-related flathub org.freedesktop.Platform/x86_64/26.08
flatpak info --user --show-commit org.freedesktop.Platform/x86_64/26.08
```

La referencia utilizó la clave `6E5C05D979C76DAF93C081354184DD4D907A7CAE`, con verificación de firmas de resúmenes y objetos de la distribución. El identificador de despliegue fue `55c0997eecae4eeeb6701b6f95c830388eee17280bb4d9e48f5e50368200188b`. La rama puede avanzar. Ante otra versión, interrumpe la comparación y revisa y vuelve a probar los cambios. No rebajes una plataforma de uso normal para reproducir un ensayo.

Vuelve al constructor sin red. Copia únicamente la instalación de esa cuenta desechable (`$XDG_DATA_HOME/flatpak`, normalmente `~/.local/share/flatpak`) como `build/flatpak/plataforma/data/flatpak`. Usa un árbol nuevo de directorios privados, bajo el usuario sin privilegios del constructor. Conserva los permisos, los enlaces simbólicos sin seguirlos y los enlaces físicos internos. No debe existir ninguna aplicación instalada ni otro entorno. Crea la marca de laboratorio en ese directorio nuevo. La marca no reemplaza la comprobación de contenido.

```sh
umask 077
(set -C && printf '%s\n' Freedesktop-26.08-PenguinFrameSorter > build/flatpak/plataforma/.ensayo-local)
/usr/bin/python3 -B -I pruebas/despliegue.py --plataforma
/usr/bin/python3 -B util/paquetes.py probar
/usr/bin/python3 -B -I pruebas/despliegue.py
```

`probar` verifica primero la plataforma, copia el entorno en un perfil temporal e instala con `--bundle --no-deps --no-related`. El cotejo posterior incluye manifiestos, ejecutables, archivos, enlaces del entorno y metadatos de instalación. El perfil queda en `build/flatpak/individual/verificacion` para las pruebas. No se usa la cuenta real. Los destinos preexistentes se rechazan. `todo` encadena las cuatro etapas y requiere la plataforma preparada. No regeneres las referencias en el mismo paso que las comprueba.

`util/conjunto.py` sirve para archivar un paquete junto con la muestra en un ensayo opcional. El archivo comprimido resultante no es un requisito de instalación. El inventario de la antigua base local se conserva solo para revisar resultados históricos.

## Contrastar el complemento de código fuente

En el directorio `PenguinFrameSorter`, con el complemento extraído junto al kit, se puede contrastar la relación completa de fuentes con las firmas de los índices y verificar cada archivo.

```sh
/usr/bin/python3 -B util/fuentes.py terceros/kit.tsv build/cotejo.tsv --carpeta ../Fuentes-PenguinFrameSorter --comprobar
cmp terceros/fuentes-kit.tsv build/cotejo.tsv
```

El lector de paquetes solo usa archivos locales. Los originales comprimidos de FFmpeg, Tesseract y ZBar que se usan para la construcción se incluyen en el kit. En el caso de las bibliotecas dinámicas de la distribución cuyos binarios ya están fijados, el complemento identifica los archivos `.dsc`, archivos fuente y cambios de empaquetado. Su revisión o reconstrucción por separado debe respetar las indicaciones y condiciones de cada proyecto.

## Pruebas automáticas

Las pruebas de sistema están diseñadas para el entorno desechable del constructor. No las ejecutes sobre una cuenta de trabajo. Nunca introduzcas fotos personales en el banco. La compilación de ensayo y su protocolo de control son exclusivos de material sintético. No los uses con colecciones personales.

Tras construir el programa normal y desde la misma carpeta, crea el banco de ensayo.

```sh
make build/vulkan-qa.so
/usr/bin/python3 -B util/portable.py --laboratorio build/Ensayo
/usr/bin/python3 -B pruebas/estatico.py
/usr/bin/python3 -B pruebas/serie.py basicas
/usr/bin/python3 -B pruebas/serie.py contenidos
/usr/bin/python3 -B pruebas/serie.py pantallas
/usr/bin/python3 -B pruebas/serie.py variantes
/usr/bin/python3 -B pruebas/serie.py privacidad
/usr/bin/python3 -B pruebas/serie.py interfaz
/usr/bin/python3 -B pruebas/serie.py ingles
/usr/bin/python3 -B pruebas/serie.py etiquetas
/usr/bin/python3 -B pruebas/serie.py flatpak
/usr/bin/python3 -B pruebas/serie.py vulkan
/usr/bin/python3 -B pruebas/serie.py escala
/usr/bin/python3 -B pruebas/serie.py ficheros
/usr/bin/python3 -B pruebas/serie.py grande
```

También se puede partir de una segunda extracción limpia del kit y usar `util/reconstruir.py --laboratorio --destino build/Ensayo --modelos "../PenguinFrameSorter 1.0-dev/modelos"`. Las pruebas gráficas externas sobre la variante sin instrumentación necesitan además la compilación normal.

`estatico.py` revisa importaciones y llamadas directas de la aplicación con el árbol de sintaxis de Python, y compila por separado las unidades de C propias con diagnósticos y `-fanalyzer`. Es una comprobación de regresión limitada. Necesita los encabezados de construcción y GCC. El grupo `contenidos` compila un generador de cuatro cuadros de color para JPEG XL. Usa los encabezados del constructor y `libjxl.so.0.11`. No recibe ningún fichero de entrada. El grupo `privacidad` incluye además los rechazos del lanzador y de estructuras de catálogo inadecuadas.

Con el complemento `Fuentes-PenguinFrameSorter` extraído y verificado junto a `PenguinFrameSorter` puedes ejecutar `/usr/bin/python3 -B pruebas/serie.py ejemplos`. Busca los tres originales comprimidos de libheif, Pillow y ONNX Runtime. En la copia del constructor también pueden estar en `build/debian/fuentes`. Antes de leer únicamente los ejemplos enumerados en `pruebas/ejemplos.py` se cotejan tamaño y SHA-256 de cada paquete con `terceros/fuentes-kit.tsv`. No se extrae su árbol ni se ejecutan programas procedentes de los archivos comprimidos. Las imágenes se preparan en la carpeta efímera del laboratorio. El informe solo conserva cifras y estados.

Para el ensayo opcional `camaras`, los dos archivos fuente de Exiv2 y ExifTool son material de prueba externo. Sus tamaños, URLs oficiales de Debian, versiones y SHA-256 constan en `terceros/camaras.tsv`. No son dependencias del programa ni se reparten como muestras. En una estación de desarrollo, coteja los dos archivos originales y colócalos con sus nombres exactos en `build/camaras`. No los extraigas ni ejecutes sus scripts. Con el kit preparado y sin conexión, ejecuta `/usr/bin/python3 -B pruebas/serie.py camaras`. El lector comprueba los índices de fuentes con las firmas de Debian, limita las entradas a una lista de ejemplos y las carga en la memoria del laboratorio. El cotejo independiente lee los directorios TIFF de los ejemplos HEIF con EXIF identificable. Las fechas, modelos y ubicaciones no se imprimen. Los archivos breves para comprobar metadatos pueden carecer de píxeles suficientes para el revelado.

Para el grupo opcional `escenas` utiliza en `build/imagenes-publicas` los cuatro archivos verificados que identifica `terceros/escenas.tsv`. Déjalos comprimidos. El quinto archivo, `eagle.png`, es un [ejemplo CC0 de scikit-image](https://gitlab.com/scikit-image/data/-/raw/1e4f62ac31ba4553d176d4473a5967ad1b076d62/eagle.png) de 1.511.050 bytes y SHA-256 `928f1bbe7403b533265f56db3a6b07c835dfa8e2513f5c5075ca2f1960f6179e`. Se contrasta el identificador del recurso y su suma con el registro del árbol autenticado de scikit-image. La preparación de estos archivos de laboratorio es externa y voluntaria. Si faltan, deja la medición pendiente. No instales ni importes esos paquetes.

Ejecuta `/usr/bin/python3 -B pruebas/serie.py escenas` en el entorno de laboratorio. Comprueba los índices de fuentes de Debian, la longitud y la suma de cada archivo y las referencias de licencia. El lector extrae en memoria solo los miembros previstos y trata los ficheros de Python de los proyectos externos como texto. Copia las 12 imágenes a un directorio temporal con nombres opacos y sin extensiones. Compara los resultados automáticos con las marcas de evaluación predefinidas, sin detección facial ni ajustes del modelo. Las observaciones de `escenas.txt` no incluyen transcripciones, rutas, imágenes ni vectores. No distribuyas los medios de prueba.

En las dos revisiones de Debian, el aviso general `Files: *` de `debian/copyright` indica BSD-3-Clause. El banco solo lee los ejemplos caninos `gallery/assets/dog1.jpg` y `dog2.jpg` del archivo de fuentes de TorchVision. La documentación de scikit-image en `skimage/data/_fetchers.py` describe cada uno de los diez ejemplos seleccionados como CC0 o de dominio público. El águila de Dayane Machado es uno de ellos. El registro `skimage/data/_registry.py` fija su URL y su SHA-256. Se cotejan textos y sumas, sin ejecutar estos módulos. Esto describe el material de evaluación local y no concede una autorización general de redistribución.

El grupo `estimacion` contrasta una previsión local con la lectura siguiente. Genera 96 JPEG y 96 MOV H.264 distintos más una imagen excluida. Fuerza dos análisis con el mismo perfil Equilibrado, dos procesos, CPU y OCR. Requiere FFmpeg con libx264 para crear los vídeos de prueba. Se contrastan las cifras y la reutilización sin exigir un margen de velocidad fijo. El resto del trabajo del equipo afecta a los tiempos observados.

El grupo `mixto-corto` comprueba primero el mismo procedimiento de `mixto` con veinte contenidos y 2.000 archivos. El segundo grupo usa cien carpetas, 2.000 contenidos distintos y 200.000 archivos independientes. Requiere más de 4 GiB libres en el tmpfs de pruebas y más de 205.000 inodos libres. Mantén margen para el cifrado, la inferencia, los índices y la supervisión. No lo ejecutes en la carpeta de una colección. El verificador conserva el inventario inicial y compara los 200.001 archivos tras cada cierre, incluida la copia de control en la rama excluida. La vigilancia de accesos a esa rama comienza después del inventario externo y finaliza antes del cotejo.

El grupo `etiquetas` repite el ejercicio de `APRENDER.md` en ambos idiomas y con cada tipo de catálogo. Los eventos recorren los controles de Qt. Se contrastan las cifras en la tabla con un recuento obtenido de las sugerencias previas. En memoria se coteja todo el árbol sintético al salir. Esta vía requiere un laboratorio sin intercambio activo. No desactives protecciones del anfitrión para realizarla.

El grupo `ingles` comprueba el diccionario, los argumentos de las traducciones, el cambio de idioma y tema, los filtros, el catálogo en memoria, la galería ficticia con exportación y el OCR en inglés. La opción de laboratorio `--fallo` fuerza el cierre de la interfaz para detectar si el supervisor lo confunde con un éxito. El grupo `grande` incluye también `duracion.py`, con un vídeo sintético de tres horas generado a partir de escenas repetidas.

El grupo `pantallas` ejecuta primero la comprobación geométrica y luego cuatro lotes de 24 imágenes por separado. `--ajuste` pinta controles Qt artificiales sin conectarse al escritorio. `--pequenas` vuelve a representar las mismas escenas a menor resolución y con compresión. El tercer lote, sin argumentos, utiliza otros diseños. El cuarto, `--nuevo`, usa `pruebas/contraste.py` y se reservó hasta decidir la regla de protección. Preserva la separación por escena. Para medir una mejora posterior necesitas nuevas escenas de reserva, sin reajustar reglas con las cifras ya observadas. Las salidas `panel-ajuste.txt` y `panel-pequenas.txt` muestran por índice el tipo, la protección y dos ternas de estado, evidencia y motivo para captura y equipo. Un estado de 1 indica aceptación, 0 duda y -1 ausencia de candidato. Las puntuaciones no son porcentajes.

Cada ejecución de `serie.py` escribe su propio directorio en `build/resultados-…`. Las capturas son de ventanas sintéticas del ensayo y quedan en `build`. `pruebas/evidencia` contiene las observaciones recogidas durante el desarrollo. Los controles negativos del banco pueden informar de una excepción esperada mediante su clase, número y función. Esa instrumentación está ausente del portátil. El lanzador de ensayo tiene un nombre y una estructura parecidos, de ahí la importancia de mantenerlo separado y desechar la carpeta del constructor al terminar.

El constructor de pruebas usó también FFmpeg y ffprobe del sistema para fabricar y verificar medios, util-linux con `unshare`, strace, iproute2, Pillow, ReportLab, fuentes DejaVu, biblioteca de Tesseract y utilidades X11 de laboratorio. Para los ensayos de escritorio se necesitan Xorg con controlador dummy, xauth, xwininfo, XTest, ImageMagick y `desktop-file-validate`. El control de texto exige memoria sin intercambio persistente y una instancia de pruebas aislada. El ensayo de escala usa un tmpfs con espacio e inodos suficientes para 200.000 entradas. Se complementa con `volumen.py`, que introduce directamente 200.000 registros distintos y etiquetas simuladas para medir la carga del catálogo. El ensayo `grande` usa un MP4 H.264 sintético de dos segundos, con una caja de relleno dispersa que cruza los 4 GiB. La copia se escribe entera. Se exige un tmpfs con al menos 6 GiB libres y un mínimo de 8 GiB de memoria disponible, sin intercambio. El grupo `ficheros` crea 100.000 PNG independientes en tmpfs con 1.000 contenidos, calcula una referencia de todo el árbol y realiza dos aperturas. Exige más de 2 GiB y 105.000 inodos libres. No se debe ejecutar en paralelo con una tarea que pueda provocar agotamiento de recursos. Vulkan por software es especialmente sensible a la carga y los tiempos máximos.

Los ensayos usan espacios de nombres privados para procesos, montajes y red. Que `unshare` sea rechazado indica que el entorno no puede realizar esa prueba. No recurras a sudo ni cambies parámetros del equipo para conseguir que se ejecute. Los casos con sondas requieren su propio espacio de red sin salida, incluso cuando los intentos de conexión deben ser rechazados.

### Pruebas de búsqueda y exclusiones

El grupo `busqueda` comprueba vocabulario, reordenamiento de fichas simuladas, cambios de identidad de carpetas excluidas, privacidad de la consulta y las dos interfaces. `recuperacion` mide la búsqueda con la reserva de fauna, las secuencias de vídeo derivadas, los aparatos físicos y los juegos. `monitores` prueba la clasificación con fotos de pantallas y otros aparatos. Véanse [el método](BUSCAR.md) y [la procedencia](PROCEDENCIA.md).

Los conjuntos de prueba externos son opcionales para compilar. El laboratorio solo acepta las copias locales verificadas. Si falta un archivo, deja la medición pendiente y conserva las filas del inventario.

- `terceros/fauna.tsv` fija el orden zoológico, las identificaciones externas y los SHA-256. Coloca los JPEG exactos en `build/aves-banco/<sha256>.jpg`. Para el lote anterior `terceros/aves.tsv`, usa `build/aves/<sha256>.jpg`.
- `terceros/equipos-fotos.tsv` fija los números de página en Wikimedia Commons. Comprueba la licencia y la ficha de cada original mediante `https://commons.wikimedia.org/?curid=ID`. La ruta de laboratorio es `build/commons/<ID>.jpg`. No sustituyas un original por una miniatura.
- `terceros/pantallas.tsv` y `terceros/juegos.tsv` enumeran las imágenes dentro de paquetes de Debian. Sus archivos `-debian.tsv` fijan los paquetes. Utiliza el repositorio verificado del constructor en `build/debian/debs`. El lector compara el índice con el inventario y extrae solo los bytes del fichero esperado en memoria. Nunca instales los paquetes para reproducir estas pruebas.
- Los grupos de juegos separan sesenta paquetes por fuente antes de medir. En cada mitad hay veinte juegos y diez aplicaciones. No sumes los resultados de distintos lotes con controles compartidos.

```sh
/usr/bin/python3 -B pruebas/serie.py busqueda recuperacion
/usr/bin/python3 -B pruebas/serie.py fauna programas clips
/usr/bin/python3 -B pruebas/serie.py monitores juegos
/usr/bin/python3 -B pruebas/serie.py breves
```

El grupo `breves` compara dos perfiles de búsqueda con escenas de medio segundo en 12 vídeos sintéticos de la reserva de fauna. El verificador externo contrasta los cambios de imagen del visor con la secuencia de montaje, fijada en `pruebas/breves.py`.

Para repetir el experimento de tamaño y compresión usa `/usr/bin/python3 -B pruebas/serie.py resoluciones` con los mismos datos que en `juegos`. Se preparan lotes efímeros para el buscador y el clasificador. Compara los SHA-256 de lote y verifica que todas las filas «Ranking» sean permutaciones de los índices 0 a 69. Los casos con lectura parcial se conservan.

El grupo `juegos` mide las etiquetas automáticas y las dudas en las mismas 70 imágenes que `recuperacion` usa para `buscar-juegos`. Conserva el orden de las 28 fotos, las 30 capturas de programas y los 12 controles de fauna. La verificación mediante `pruebas/informe.py` comprueba también que las clasificaciones de esas 28 fotos coinciden con las de `monitores`.

El grupo `programas` necesita también las muestras de paquetes de Debian descritas en `terceros/pantallas.tsv` y `terceros/pantallas-debian.tsv`. Usa `movimiento` solo con las entradas íntegras verificadas contra `terceros/movimiento.tsv` y `terceros/movimiento-debian.tsv`.

## Pruebas externas con Arch

Después de preparar la raíz de Arch y con la referencia de Debian verificada, el grupo `/usr/bin/python3 -B pruebas/serie.py cierres` recorre la exportación en esos dos entornos de forma consecutiva. Usa el portable sin instrumentación y la pantalla X11 de laboratorio. Comprueba el código de salida, las copias, el acceso a las exclusiones y la ausencia de restos en las zonas vigiladas. Un cierre limpio del portable no determina la causa de un error en otro entorno.

En la máquina de prueba, `pruebas/verificador_vm.c` inicia únicamente el guion fijo de control del invitado. El programa de escritorio no admite ese guion como argumento. El verificador se compila aparte y solo se añade a la máquina sintética.

Son opcionales para reproducir los resultados del laboratorio. El kit incluye las firmas y los controles, sin descargas automáticas. Si no se dispone de las imágenes auténticas y herramientas necesarias, deja estas pruebas como «No ejecutada».

1. En un constructor desechable prepara `build/arch` con `archlinux-bootstrap-2026.12.01-x86_64.tar.zst` de Arch y `build/maquina` con `linux-7.3.11.arch1-2-x86_64.pkg.tar.zst` de core. Contrasta los identificadores de `PROCEDENCIA.md` y las claves de firma por un canal de confianza. Las firmas separadas se guardan en `terceros`.
2. Ejecuta `/usr/bin/python3 -B util/preparar_arch.py --kernel --extraer`. Para las pruebas de espacio de usuario sin emulación basta la imagen bootstrap y la opción `--extraer`. No debe existir previamente el directorio de extracción `build/arch/root.x86_64`.
3. Ejecuta `/usr/bin/python3 -B pruebas/serie.py arch` para usar la raíz de prueba con Xorg y el diario sintético. Ningún código de comprobación del diario requiere acceso al diario real del usuario. `pruebas/arch_grafico.py` usa el lanzador normal bajo X11. Incluye la denegación de un espacio de nombres imprescindible, la prueba voluntaria del acceso del menú en una cuenta ficticia y la prueba sin catálogo de disco con `--memoria`. Esta última vigila también la titularidad de las selecciones de texto del servidor X11 temporal. El caso del diario y la comprobación adicional de raíz usan el banco instrumentado.
4. Para repetir la sesión con Xwayland, coloca en `build/wayland` los cuatro archivos de `terceros/pantalla.tsv`, nombrados con el SHA-256 seguido de `.deb`. Ejecuta `/usr/bin/python3 -B util/pantalla_virtual.py` y después `/usr/bin/python3 -B pruebas/serie.py wayland`. El banco verifica las sumas con los índices firmados. Weston emplea Pixman y una pantalla sintética, con Xwayland en una ventana raíz de 1.440 × 900. Se usa una credencial temporal del ensayo.
5. Si se desea repetir la prueba con emulación de CPU, en `build/maquina` deben estar disponibles localmente los paquetes de construcción de `terceros/virtualizacion.tsv`. Cada archivo se nombra con su SHA-256 seguido de `.deb`. Esas utilidades externas de ensayo se verifican con los índices de Debian, se extraen en un subdirectorio del laboratorio y no se instalan. El banco de máquina virtual requiere un usuario de laboratorio con UID y GID 1000, varios GiB de disco temporal y 4 GiB adicionales de RAM para el invitado.

```sh
/usr/bin/python3 -B util/virtualizacion.py
/usr/bin/python3 -B pruebas/maquina.py crear vm-1 "dist/PenguinFrameSorter 1.0-dev" build/arch
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-1
```

La preparación usa `mke2fs` exclusivamente contra dos archivos regulares nuevos, creados con exclusión en `build/maquina/vm-1`. La raíz de ensayo contiene un subconjunto del sistema de usuario de Arch, los recursos de prueba de X11, el programa normal y el verificador. El PID 1 especial únicamente prepara el invitado, descarta privilegios antes de la sesión y apaga ese invitado al finalizar. QEMU usa TCG, sin red, sin imagen física, sin montaje del anfitrión y con una capa temporal de escritura. Solo el sistema de ensayo contiene ese código. El lanzador portable no crea máquinas virtuales.

Para el ensayo de metadatos I, el modo `crear-segundos` crea en el disco virtual de destino un ext4 con inodos de 128 bytes. Para el ensayo de modelos ausentes, `crear-sin-modelos` conserva el lanzador y el núcleo originales y omite la carpeta externa de pesos. Ambas variantes parten de un paquete completo ya verificado. Requieren nombres distintos de máquina. No reutilices imágenes que ya existan.

```sh
/usr/bin/python3 -B pruebas/maquina.py crear-segundos vm-2 "dist/PenguinFrameSorter 1.0-dev" build/arch
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-2
/usr/bin/python3 -B pruebas/maquina.py crear-sin-modelos vm-3 "dist/PenguinFrameSorter 1.0-dev" build/arch
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-3
```

El grupo `/usr/bin/python3 -B pruebas/serie.py busqueda_arch` recorre el portable extraído, primero en X11 y después en Xwayland. Requiere también `/usr/bin/tesseract` y sus datos `eng` en el laboratorio para comprobar los rótulos sintéticos de la interfaz. Usa el caso B, dos frases y las dos exclusiones. La aplicación no ejecuta el OCR de biblioteca en la búsqueda.

### Control de Flatpak en la CPU del constructor

Tras `util/paquetes.py probar`, el ensayo opcional para un constructor Debian 13 x86_64 usa el despliegue desechable ya cotejado. Requiere Flatpak, Bubblewrap, util-linux, strace, D-Bus, servidor Xorg con controlador dummy, xauth, xwininfo, ImageMagick, Python con Pillow, FFmpeg con libx264 y Tesseract con inglés del sistema. Ejecútalo en un laboratorio aislado desde la raíz del proyecto. Ningún comando usa tu pantalla ni tus datos.

```sh
/usr/bin/python3 -I -B pruebas/flatpak_nativo.py
```

Añade `--buscar` para comprobar la búsqueda instalada con el origen en solo lectura. El hogar sintético está en `/home`. Bajo `/tmp`, Flatpak añade su propio montaje y la aplicación rechaza la ruta con `SOLAPA`.

Para aislar los efectos del propio gestor, añade `--solo-gestor` al final en una pasada aparte. El control ejecuta únicamente `/usr/bin/true` dentro de Flatpak, repite el perfil normal y compara el cambio tras conceder un permiso ficticio de persistencia. Comprueba que se crea un único directorio vacío y que las ubicaciones vigiladas no reciben accesos. `GESTOR_SOLO_OK` solo acredita este control.

El programa de prueba prepara la instalación, dos buses privados y una pantalla dentro de un recinto sin red y con almacenamiento temporal. `--prefijo-local` está reservado a constructores con una copia oficial de las herramientas previamente cotejada y montada en `/usr/local`. El banco no busca ni instala dependencias. Si Landlock no está disponible o su ABI es inferior a 5, espera `BLOQUEO_FLATPAK_OK`. En una CPU nativa con las protecciones requeridas, espera `FLATPAK_NATIVO_OK` tras analizar y exportar siete medios. Ningún estado cuenta como prueba del otro. No desactives protecciones para forzar ninguna de las dos ramas.

### Comparar los motores de las dos ediciones

Una vez preparados el portable en `dist/PenguinFrameSorter 1.0-dev` y el perfil marcado de verificación del paquete, ejecuta `/usr/bin/python3 -B -I pruebas/despliegue.py --comparar` desde la raíz. El control de solo lectura comprueba primero el despliegue. Coteja por separado los manifiestos fijados y exige que las únicas diferencias entre los componentes sean las dos piezas de aislamiento. Busca `PARIDAD_OK` y `DESPLIEGUE_OK`. El informe contrasta los seis tamaños y hashes de modelos con el registro y las sumas de `pfsorter/vision.py` sin importar el motor.

### Dos invitados de Flatpak

Estas pruebas opcionales requieren un entorno de laboratorio aislado y la instalación desechable de `util/paquetes.py probar` en `build/flatpak/individual/verificacion`. El comprobador solo acepta esa ubicación. No copies el perfil de Flatpak de un usuario real.

1. Prepara las herramientas verificadas de QEMU, SeaBIOS y Xvfb descritas en esta sección con `util/virtualizacion.py`. Usa una cuenta normal de prueba con UID 1000. Se necesitan GCC, `mke2fs`, espacio para dos imágenes ext4 nuevas por invitado y sus copias temporales. Los nombres de las máquinas deben estar libres.
2. Añade a `build/debian/debs` los archivos de [flatpak-laboratorio.tsv](../terceros/flatpak-laboratorio.tsv) y [nucleo-debian.tsv](../terceros/nucleo-debian.tsv) con el nombre `<sha256>.deb`. Son entradas adicionales de laboratorio. Verifica los índices firmados de origen. El constructor coteja estos inventarios con los índices locales antes de extraer archivos concretos. Los ensayos no descargan paquetes.
3. Para el segundo arranque se usa el núcleo de Arch verificado. La ruta de laboratorio es `build/autenticado2/vmlinuz`. Se puede generar con `/usr/bin/python3 -B util/preparar_arch.py --kernel --extraer --destino build/autenticado2` en una carpeta nueva. El resto del invitado utiliza el mismo conjunto mínimo de herramientas de Debian.

```sh
/usr/bin/python3 -B -I pruebas/despliegue.py
/usr/bin/python3 -B -I pruebas/linux_debian.py
/usr/bin/python3 -B -I pruebas/maquina_flatpak.py vm-66 --debian --traza
/usr/bin/python3 -B -I pruebas/maquina_flatpak.py vm-65 --traza
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-66
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-65
```

La sonda de [permisos](../pruebas/cercas_flatpak.py) se coloca en otra carpeta dentro del invitado. El [recorrido final](../pruebas/invitado.py) usa la instalación original con `flatpak run --user`. La observación de red empieza en el lanzamiento de la aplicación. La máquina carece de interfaz externa. El ensayo no mide el rendimiento de un escritorio instalado. Si faltan los insumos o la emulación agota el tiempo, conserva el resultado como pendiente o fallo de análisis. No desactives las protecciones para completar el ensayo.

#### Permisos parciales y tiempo de análisis

Añade `--perfiles` a la creación de una máquina nueva para comprobar tres arranques adicionales del Flatpak instalado antes del recorrido completo. La primera vez no se concede ninguna carpeta, en la segunda se concede el origen en lectura y en la tercera también el catálogo. En cada caso se comprueba desde fuera el estado de la interfaz tras marcar la casilla de prueba, el código de salida, nueve archivos vigilados, la ausencia de catálogo y copias, y la huella privada del gestor. No se pulsa el botón de apertura. La traza de red detallada solo corresponde al recorrido completo.

Usa `--traza --buscar` en otra máquina recién creada para probar la búsqueda independiente. Es incompatible con `--perfiles`. Concede al ejecutable instalado solo el origen en lectura. El verificador introduce dos consultas ficticias en la pantalla de 1340 × 855, deja ocultas las tarjetas y comprueba la lectura de los siete medios admitidos. Vigila aparte el documento, las dos exclusiones, el catálogo y el destino. Una geometría o tipografía inesperada puede invalidar la observación. Esta prueba evalúa el alcance del acceso y la interfaz. Para la relevancia de los resultados consulta las mediciones del informe.

Para separar las limitaciones de tiempo de la emulación de un posible error funcional, repite el arranque en otra capa desechable con `probar-instrucciones` en vez de `probar`. QEMU usa una CPU virtual y su reloj de instrucciones. Se conservan el programa, sus límites y las pruebas de integridad. Registra el resultado por separado, sin deducir tiempos, precisión o rendimiento del equipo final. Un recorrido con errores de análisis puede comprobar las copias sin demostrar que el clasificador funciona.

### Comprobación adicional con User-mode Linux

Este laboratorio opcional contrasta las ejecuciones en CPU emulada con otra ruta que ejecuta las instrucciones de la aplicación en CPU x86_64. Se mantienen los mismos límites de memoria y tiempo del programa. La receta está dirigida a quienes mantienen las pruebas. **No se instala ni se sustituye el núcleo del equipo y el usuario de la aplicación no necesita ejecutar estos pasos.**

1. Prepara la instalación marcada y los insumos de las dos máquinas virtuales anteriores. Crea un disco de pruebas nuevo con `pruebas/maquina_flatpak.py vm-77 --traza`. Guarda el SHA-256 de `datos.img`. Este disco contiene únicamente la instalación de prueba, la sonda separada y material sintético.
2. En un constructor sin red y sin privilegios, usa el fuente de Debian `linux-source-6.12`, versión `6.12.123-1`. Comprueba el paquete contra el índice firmado y la suma del registro `flatpak-um-controles.txt` antes de extraerlo. Usa `ARCH=um` y `defconfig`, `CONFIG_LOCALVERSION="-pfs-lab"`, `CONFIG_LSM="landlock,yama"`. Habilita Landlock, seccomp con filtros, espacios de nombres de usuario, PID y red, sockets UNIX, inotify, ext4, tmpfs y UBD. Desactiva módulos, HOSTFS, UML_NET, VIRTIO_UML y MCONSOLE. Ejecuta `olddefconfig`, verifica de nuevo las opciones y compila el objetivo `linux`. Registra el hash de la configuración y del ejecutable. Una herramienta o configuración distinta puede cambiar esas sumas.
3. En una copia temporal de la raíz de `pruebas/maquina_flatpak.py` creada con `poblar`, adapta exclusivamente el arranque del **invitado de pruebas** a `6.12.123-pfs-lab` y `/dev/ubdb`. En `inicio_flatpak.c` valida la ABI de Landlock mediante `landlock_create_ruleset(NULL,0,LANDLOCK_CREATE_RULESET_VERSION)` y exige al menos 5 antes de iniciar la sesión. En la copia de `invitado.py` exige la misma versión de núcleo que el arranque. Conserva la marca `observar-red` y usa una raíz nueva con `consulta-lectura` para la búsqueda. Para la repetición con tres arranques iniciales, usa otra raíz con `inicios-sin-analisis` y sin la marca de consulta. La instalación que se prueba permanece sin cambios.
4. Arranca el binario UM como usuario normal dentro de Bubblewrap, con todos los espacios de nombres privados, sin red externa, perfil ni carpetas del usuario. Expón únicamente el cargador y libc del sistema, el núcleo y la raíz de solo lectura y una copia de `datos.img` en tmpfs privado. Los parámetros específicos del invitado fueron `mem=4096M`, `ubd0r=/inicio.img`, `ubd1=/tmp/datos.img`, `root=/dev/ubda ro rootfstype=ext4 init=/init` y `fb_tunnels=none`. Tras los intentos fallidos se añadió únicamente al arranque del invitado `sysctl.vm.percpu_pagelist_high_fraction=1000` para reducir el conjunto de páginas libres retenidas por CPU. Deja intactos los límites del anfitrión.
5. Contrasta los hitos de la interfaz, el estado de cierre, los accesos y la traza de red con `pruebas/informe.py`. Tras cada sesión, descarta el tmpfs y verifica de nuevo las dos imágenes originales. Registra por separado los intentos interrumpidos y los procesos de control. Las mediciones de velocidad de este montaje carecen de valor para estimar la duración en una estación de trabajo.

### Interrupción del invitado durante una escritura

La prueba F usa dos arranques de la misma máquina virtual desechable y el código de lectura y exportación. No conecta dispositivos del anfitrión. `probar-corte` detiene únicamente el proceso de emulación que acaba de lanzar, después de que su verificador señale la pausa tras el primer bloque. Se comprueba el indicador de recuperación de ext4 antes de arrancar la segunda vez. El disco de datos es una copia temporal que se descarta al terminar. Las imágenes de referencia se verifican antes y después.

```sh
/usr/bin/python3 -B pruebas/maquina.py crear-corte vm-5 "dist/PenguinFrameSorter 1.0-dev" build/arch
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar-corte vm-5
```

El verificador del invitado guarda únicamente un comprobante sintético para revalidar la primera copia. La reanudación normal desde el catálogo se comprueba por separado en `cortes.txt`. Los bytes del fichero provisional que sobrevivan al cierre brusco dependen de la escritura diferida del invitado. La prueba exige conservar ese fichero e impedir que reciba el nombre de una salida final. Un apagón de hardware real queda fuera del ensayo.

## Ensayos adicionales del constructor

### Sistemas de archivos en el invitado de Arch

Para este ensayo independiente se necesitan el kernel y el bootstrap anteriores, las herramientas de virtualización ya verificadas y los seis archivos oficiales de `terceros/discos.tsv` en `build/ensayo-disco`. Cada archivo se identifica por su nombre original. Los directorios de pruebas deben ser nuevos y privados. No se monta un disco del equipo. Las herramientas de preparación solo reciben archivos ordinarios recién creados en un recinto sin nodos de disco, en un espacio de usuario sin privilegios sobre el anfitrión. Las firmas se contrastan con el mismo llavero que el kernel. El modo de ensayo adicional incorpora al invitado tres módulos extraídos del mismo paquete firmado del kernel. Solo el sistema virtual de prueba los utiliza.

```sh
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B util/discos.py
/usr/bin/python3 -B pruebas/maquina.py crear-volumenes vm-4 "dist/PenguinFrameSorter 1.0-dev" build/arch
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-4
```

El objetivo es probar el lector y el exportador sobre ext4, un subvolumen de Btrfs, XFS y un origen exFAT. La máquina usa capas de escritura temporales y coteja de nuevo las imágenes después del apagado. El ensayo no mide tiempos de disco, no monta sistemas de red ni valida hardware externo.

### Debian y Ubuntu

Con el entorno de Xorg del constructor y ambos árboles de aplicación preparados, `/usr/bin/python3 -B pruebas/serie.py debian` utiliza el paquete `libc6` fijado en el kit. Para `/usr/bin/python3 -B pruebas/serie.py ubuntu` prepara por separado `build/ubuntu` con estos cuatro objetos del archivo oficial de Ubuntu, obtenidos desde `https://archive.ubuntu.com/ubuntu/` en una fase distinta de la construcción sin red.

| Objeto local | Ruta en el archivo |
|---|---|
| `ubuntu-archive-keyring.gpg` | `project/ubuntu-archive-keyring.gpg` |
| `InRelease` | `dists/noble-security/InRelease` de la instantánea indicada |
| `Packages.xz` | `dists/noble-security/main/binary-amd64/by-hash/SHA256/41188c5bf036cc4bdc5cee6f7bc54a69bd91e7fb15db8529eba9d769c05cc927` |
| `libc6.deb` | `pool/main/g/glibc/libc6_2.39-0ubuntu8.14_amd64.deb` |

`pruebas/glibc.py` fija los cuatro SHA-256 y exige la huella de firma de Ubuntu `F6ECB3762474EDA9D21B7022871920D1991BC93C`. El archivo oficial se actualiza y puede dejar de ofrecer algún objeto histórico. Ante una discrepancia no mezcles versiones. Los dos bancos usan nueve archivos del entorno de ejecución en una raíz temporal mínima y el núcleo Linux del constructor. No implican el arranque de distribuciones completas. La política AppArmor de una instalación de Ubuntu puede impedir los espacios de nombres. No la relajes para abrir el programa.

### Windows

La descripción, la preparación de herramientas y las pruebas de la compilación cruzada están en `plataformas/windows/README.md` del kit. No se incluye un ejecutable de Windows. La compilación de pruebas no forma parte del objetivo Linux.

## Comparar con índices más recientes sin cambiar la compilación

El control opcional `/usr/bin/python3 -B pruebas/cotejo_debian.py` necesita las tres parejas de índices de Debian descargadas aparte en `build/indices-actuales`. En cada pareja utiliza `RAMA.InRelease` y `RAMA.Packages.xz` para `main/binary-amd64`. Las ramas son `trixie`, `trixie-updates` y `trixie-security`. Conserva los índices de construcción aparte en `build/debian`. No ejecutes el control como administrador. Si falta una firma, un índice temporal ha caducado o surge un cambio, revisa la diferencia y reconstruye en un árbol nuevo antes de sustituir paquetes.

El informe usa también `/usr/bin/python3 -B util/avisos.py --otra-instantanea build/indices-actuales/tracker.json` y el mismo comando con `--pendientes` para cotejar una copia local separada del rastreador público de Debian. Las fechas y huellas están en [Resultados](RESULTADOS.md#segundo-cotejo-de-seguridad-del-31-de-diciembre). Los comparadores funcionan sin red. No envíes inventarios a ningún servicio.

## Contrastar el informe de resultados

En el kit completo de fuentes, `/usr/bin/python3 -B pruebas/informe.py` revisa la presencia de las evidencias autorizadas y coteja cifras de clasificación, resultados de los lotes de pantallas, medidas de escala, ensayos de privacidad y red, recuento de copias, pruebas de Arch, referencias de avisos y sumas de reconstrucción. Lee las evidencias incluidas con la entrega. No abre la aplicación. La comprobación de coherencia no autentica esas evidencias ni acredita lo que pasará en otro equipo.

Para obtener de nuevo las tres tablas de escala a partir de las dos aperturas de cada catálogo, ejecuta `/usr/bin/python3 -B pruebas/tablas.py`. Solo lee los registros agregados de `escala-conservacion.txt`, `cien-mil.txt` y `mixto-grande.txt`. La preparación y el recuento de bytes se muestran aparte. `informe.py` comprueba las filas completas, incluidas las unidades, la columna de cada apertura y el tiempo de consulta de las últimas páginas.

### Esquema SPDX 2.3

El cotejo local `/usr/bin/python3 -B util/inventario.py` está incluido en la reconstrucción. Hay un control opcional de estructura para quien disponga de `python3-jsonschema` en un constructor de Debian. No se usa en el ordenador de ejecución.

El proyecto SPDX ofrece el [esquema JSON v2.3](https://github.com/spdx/spdx-spec/blob/aadf3b0b8dbbabdb4d880b0fc714255fea436ff7/schemas/spdx-schema.json). El ensayo utiliza una copia externa sin editar de 45.312 bytes y SHA-256 `239208b7ac287b3cf5d9a9af23f9d69863971102a5e1587a27a398b43490b89b` situada en `build/spdx-schema.json`. Se vuelve a calcular su identificador de objeto de Git. Las referencias del esquema deben ser internas. Tras preparar los archivos, sin conexión, ejecuta lo siguiente.

```sh
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -I -B pruebas/inventario_spdx.py
```

El validador de la forma y el control de relaciones deben detectar dos cambios de prueba en memoria. La validación no cambia las declaraciones de licencia ni requiere cargar el inventario en un servicio externo.

## Empaquetar y comprobar otra vez

El portable y la aplicación Flatpak llevan 16 guías de uso. `util/manuales.py` convierte los enlaces a archivos exclusivos del repositorio en rutas de lectura dentro del kit de fuentes. El informe técnico completo, las instrucciones de compilación y el manual de Git se conservan en el kit. Así se pueden añadir los resultados medidos sobre un paquete sellado sin reconstruirlo para insertar su propio informe. `util/auditar.py` coteja exactamente el contenido de cada guía incluida.

Estos comandos parten de `PenguinFrameSorter` después de una reconstrucción. Utiliza nombres nuevos, ya que el empaquetador rechaza sobrescribir. La creación del paquete de terceros se hace desde el directorio que contiene sus fuentes ya cotejadas, situado bajo `build`.

```sh
/usr/bin/python3 -B util/distribuir.py "dist/PenguinFrameSorter 1.0-dev" dist/PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst
/usr/bin/python3 -B util/kit.py build/revision/Revision-PenguinFrameSorter --revision
/usr/bin/python3 -B util/distribuir.py build/revision/Revision-PenguinFrameSorter dist/PenguinFrameSorter-1.0-dev-revision.tar.zst
/usr/bin/python3 -B util/kit.py build/kit/PenguinFrameSorter
/usr/bin/python3 -B util/distribuir.py build/kit/PenguinFrameSorter dist/PenguinFrameSorter-1.0-dev-fuentes.tar.zst
/usr/bin/python3 -B util/crear_muestra.py
/usr/bin/python3 -B util/distribuir.py "build/guiada/Prueba PenguinFrameSorter" dist/Muestra-PenguinFrameSorter.tar.zst --fechas
```

Para recomprimir el complemento ya verificado, extráelo en una carpeta nueva `build/libres` y usa `/usr/bin/python3 -B util/distribuir.py build/libres/Fuentes-PenguinFrameSorter dist/PenguinFrameSorter-1.0-dev-terceros.tar.zst`. En el constructor original, cuando están presentes las 94 fuentes autenticadas en `build/debian/fuentes`, `util/kit.py build/libres/Fuentes-PenguinFrameSorter --terceros` prepara también ese árbol.

Tras generar el portable y la muestra, `/usr/bin/python3 -B pruebas/serie.py paquetes` verifica y extrae ambos en una raíz temporal con `bsdtar` y `sha256sum` de Arch antes de hacer los recorridos X11 y Xwayland. Requiere el bootstrap y las herramientas de Weston ya preparados. Se comparan los nombres, SHA-256 y tiempos de modificación de la muestra extraída con dos configuraciones regionales, `C` y `C.UTF-8`.

Para cotejar el Git local sin publicar nada, usa los siguientes comandos desde una carpeta de revisión nueva, tras validar la suma del archivo y revisar el contenido como texto. La copia de Git no incluye paquetes de distribución, imágenes sintéticas, catálogos ni modelos.

```sh
git bundle list-heads PenguinFrameSorter-1.0-dev.bundle
git clone --no-checkout --branch main PenguinFrameSorter-1.0-dev.bundle historial
git -C historial bundle verify ../PenguinFrameSorter-1.0-dev.bundle
git -C historial fsck --full
git -C historial log --oneline
```

`manual/codigo.lista` y `manual/evidencias.lista` limitan los archivos de código y resultados admisibles. Se mantienen ordenadas, se revisan de forma explícita y no contienen rutas personales. El empaquetador coteja cada suma, rechaza permisos inseguros, enlaces y tipos de entrada inesperados, conserva directorios vacíos, comprime con GNU tar y Zstandard y relee todo el contenido. Para la muestra conserva y comprueba la fecha de modificación con nanosegundos y verifica el límite de longitud de nombres del encabezado de archivo. Los archivos de entrega normales llevan metadatos de empaquetado uniformes. El programa ya extraído no genera estos paquetes. Al terminar el trabajo técnico, la carpeta del constructor contiene artefactos de compilación y pruebas. Mantenla separada del programa portable, del catálogo y de las exportaciones.


### Guía visual opcional / Optional visual guide

**ES** La guía no forma parte del ejecutable. Ejecuta las pruebas `gui --sonda`, `gui --memoria` y `gui --muestra` en ambos idiomas con imágenes sintéticas en un constructor privado. `pruebas/serie.py` incluye esos ensayos. Verifica las diez capturas elegidas por `util/guia.py`. No copies imágenes externas en `build/`. Con los paquetes de construcción de Debian 13 `python3-reportlab` 4.3.1-1 y `fonts-liberation` 1:2.1.5-3, ejecuta `/usr/bin/python3 -B util/guia.py`. Abre localmente `output/pdf/PenguinFrameSorter-1.0-dev-guia.pdf` o renderiza sus doce páginas con Poppler. El generador comprueba tamaños, fuentes y desbordamientos. Revisa las pantallas, el texto y la ausencia de acciones de PDF. Los identificadores de prueba, el espacio libre y las duraciones pueden cambiar entre ejecuciones. La guía queda fuera de las sumas internas del portable.

**EN** This optional offline guide uses the Spanish and English GUI tests (`--sonda`, `--memoria` and `--muestra`) with synthetic fixtures only. Review all ten screenshots before running the build command above. Verify twelve pages, embedded fonts and no active PDF content. The guide is a separate document. The app does not load it, ReportLab or its fonts. Test paths and counters may vary between runs.

**Liberation Sans** · Embedded subsets under SIL Open Font License 1.1. Digitized data copyright (c) 2010 Google Corporation with Reserved Font Arimo, Tinos and Cousine. Copyright (c) 2012 Red Hat, Inc. with Reserved Font Name Liberation. See `/usr/share/doc/fonts-liberation/copyright` on the builder.
