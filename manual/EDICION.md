# Penguin Frame Sorter 1.0.1 · Linux x86_64

[Español](#español) · [English](#english) · [CyberDi3go](https://github.com/CyberDi3go/PenguinFrameSorter)

## Español

### Identidad y alcance

- [Uso y requisitos](USO.md) · [Suma SHA-256 del archivo](../terceros/flatpak-1.0.sha256) · [Inventario SPDX](../terceros/flatpak-1.0.spdx.json) · [Huellas internas](../terceros/publicacion-1.0.sha256).
- Aplicación `local.pfsorter.PenguinFrameSorter`, rama `1.0`. Revisión OSTree `4168351b4fc1e315bd598c71489236baa037a7282241e60a8e488be38ab63dac`. La revisión identifica el contenido instalado. La suma del archivo identifica además su representación comprimida.
- El instalador para Linux reúne el programa, los modelos, los lectores, la guía y las licencias. La plataforma Freedesktop 26.08 es una dependencia compartida de Flatpak. Se necesita para ejecutar esta edición. El programa utiliza CPU y no descarga modelos.
- El origen se elige en la aplicación o se concede a mano con `:ro`. Para buscar basta esa carpeta. Para exportar hace falta otra, privada y separada. Un catálogo existente y las carpetas exportadas contienen información personal. Las exclusiones del programa filtran el recorrido dentro del origen. No son permisos del núcleo para subcarpetas individuales. Para separar datos sensibles con el límite más estricto, colócalos fuera de todo el árbol concedido.

### Pruebas de la 1.0.1

La letra tenía un tamaño fijo y en pantallas de mucha densidad no se podía leer. Ahora la interfaz sigue la escala que el escritorio comunica a X11 y se puede ajustar con botones o con el teclado. El botón **Elegir…** abre la ventana de carpetas del escritorio. Los permisos del paquete, los modelos y el formato del catálogo no cambian. Una primera compilación 1.0.1 sin este selector queda en el [histórico](../terceros/historico/flatpak-1.0.1-previa.sha256). Los resultados corresponden al mismo laboratorio y a datos sintéticos. No se ha usado un escritorio físico.

| Comprobación | Resultado observado |
|---|---|
| Comparación con la 1.0 | 930 de 948 archivos idénticos y uno nuevo, `portal.py`. Cambian la guía, 14 módulos Python, los filtros de `barrera.so`, el lanzador y la lista de componentes. La [1.0](../terceros/historico/flatpak-1.0-definitiva.sha256) queda en el histórico. |
| Tamaño de la interfaz | Catorce casos en pantallas virtuales, de 1024 × 700 a 3840 × 2160, con y sin escala comunicada. Tamaño inicial correcto, recorrido completo con pulsaciones reales de X11, atajos, listas, diálogos, cambio de idioma y muestras en píxeles reales. |
| Paquete instalado | La auditoría de la carga y del Flatpak se ha superado. La instalación y las copias en Debian y Arch se probaron con la 1.0 y no se han repetido. |
| Laboratorio instrumentado | 24 pruebas superadas con el código de esta compilación, entre ellas aislamiento, permisos de Flatpak, exclusiones, buscador, privacidad, catálogo, reanudación y `gui --sonda` en los dos idiomas. No se ha repetido el banco completo. Las sondas nuevas comprueban que ni el catálogo ni el exportador pueden cambiar permisos, fechas o atributos de un original. |
| Selector de carpetas | Flatpak 1.16.6 y xdg-desktop-portal 1.20.3 reales, con una ventana de carpetas simulada que devuelve la ruta. Elegir, analizar siete archivos sintéticos, exportar 7 de 7 copias idénticas, cambiar de destino tras simular, cierre forzado y reapertura con **Reanudar**. Contenido, permisos, fechas de modificación y accesos de archivo del origen intactos. Carpeta personal, ocultas y del sistema rechazadas. |
| Pendiente | La ventana de carpetas de GNOME, KDE y otros escritorios, y una colección grande a través del portal. Un escritorio físico, incluida la escala fraccionaria de GNOME y KDE, y varios monitores con densidades distintas. |

### Pruebas de la 1.0

Su revisión OSTree es `1531c38bb4bfb4095b0358e70bf6d3d76d8d1cbac2b0305d1d1b27ab2e370125`. Esta edición conserva todas las funciones de la 1.0.1 de desarrollo, que no llegó a publicarse. Además usa más procesos a la vez, prepara el OCR una sola vez, sigue adelante si encuentra un archivo ilegible y reconoce el catálogo si Linux renumera el disco. Los resultados siguientes corresponden al paquete identificado arriba o a su compilación instrumentada, en un laboratorio Debian 13 x86_64 con Linux 6.18, Landlock ABI 7, Flatpak 1.16.6, X11 virtual y datos sintéticos. No se ha usado un escritorio físico ni una colección privada.

| Comprobación | Resultado observado |
|---|---|
| Entradas | 160 de 160 archivos externos coinciden en tamaño y SHA-256. |
| Reproducción de la 1.0.1 de desarrollo | Un clon limpio sin cambios produjo la misma carga y la misma revisión OSTree `f1f3cfeb43a5705483ada93db83167efbc87196e6eb67e1faf9a638b6ed44b54`. |
| Comparación con la compilación previa | 932 de 948 archivos idénticos. Cambian la guía, 13 módulos Python, el lanzador y la lista de componentes. Modelos, lectores y bibliotecas nativas no cambian. La [compilación previa](../terceros/historico/flatpak-1.0-previa.sha256) se cotejó antes con la 1.0.1 de desarrollo. |
| Velocidad | 48 fotos JPEG sintéticas de 12 MP en un servidor de 4 hilos, perfil Equilibrado con OCR. 12,1 s con los dos procesos de antes, 6,8 s con tres y 5,4 s con cuatro. El resumen de resultados fue idéntico en todos los casos. También lo fue al forzar 12 y 16 procesos en una variante de laboratorio, sin ganancia en solo cuatro hilos. No predice los tiempos de otro equipo. |
| Cierre inesperado | Se mató el programa a mitad del análisis de 120 fotos. Al reabrir se reutilizaron 64 resultados guardados y se analizaron los 56 restantes. Origen intacto. |
| Archivos ilegibles | Errores de lectura simulados. Los aislados quedan como incidencia, ocho seguidos detienen el trabajo y una copia sana sustituye al ejemplar ilegible. |
| Colección grande | 100.000 archivos sintéticos independientes con 1000 imágenes PNG distintas, en el mismo servidor. Primera pasada en 211 s y reapertura del catálogo en 39 s. Origen intacto y rama excluida sin abrir. Son imágenes pequeñas y muy repetidas. Una colección con decenas de miles de fotos distintas tarda mucho más. |
| Instalación sin red | Archivo instalado en un perfil desechable. Coinciden 951 archivos con sus metadatos, la revisión OSTree y Freedesktop 26.08. El único permiso permanente es `x11`. |
| Organizar con el paquete instalado | 7/7 copias con nombre, SHA-256 y fecha de modificación correctos, 4 principales y 3 repetidas. Origen intacto, exclusiones sin accesos, resumen voluntario con modo 0600, cierre 0. Solo hubo conexiones a la pantalla local. |
| Buscar con el paquete instalado | Solo con el origen en lectura y dos exclusiones. Dos temas consecutivos en la misma sesión, ambos terminados, con 5 fotos y 2 vídeos. Sin escrituras ni red, cierre 0. Resuelve la duda que quedó abierta en la primera 1.0. |
| Arch Linux | Los mismos tres ensayos, instalación, organizar y buscar, superados con el sistema de usuario de Arch y su Flatpak 1.18.6 sobre el mismo núcleo y X11 virtual. No equivale a un escritorio Arch físico. |
| Laboratorio instrumentado | Superados los grupos `basicas`, `flatpak`, `privacidad`, `busqueda`, `contenidos`, `interfaz`, `ingles` y `etiquetas`, además de `tecnologia`, `geometria`, `superficies` y `superficies --nuevo`. |
| Pendiente | Escritorio físico con su compositor, GPU física, otras distribuciones, la velocidad con más de cuatro hilos, decenas de miles de contenidos distintos, grupos `escenas` y `escala`, y auditoría independiente. `superficies --ajuste` y `--pequenas` no arrancan porque el banco pide una escena `familia` que `pruebas/arte.py` no define. Es un defecto de la prueba, anterior a esta edición. |

La compilación desde cero descubrió dos dependencias del constructor que no estaban declaradas, `libjsoncpp26` y `librsvg2-common`. Ya figuran en [constructor.tsv](../terceros/constructor.tsv).

### Registro de la 1.0.1 de desarrollo

Esa revisión añadió el resumen voluntario con `Ctrl+I`. La [guía](USO.md#guardar-un-resumen-local-opcional) explica las dos opciones de acceso. La interfaz no transmite consultas, imágenes o rutas al escritor del informe. Los intervalos ofrecen una aproximación y pueden decir algo sobre la sesión. La revisión del texto antes de compartir sigue siendo importante.

| Comprobación | Resultado observado |
|---|---|
| Comparación con la 1.0 | Cambiaron ocho módulos Python, el manual incorporado, el inventario del núcleo y su lanzador. Se conservaron los seis archivos de modelos y vocabulario, los lectores y las bibliotecas nativas. |
| Paquete | 948 entradas en `SHA256SUMS` y 780 en `componentes.sha256`. Los 33 módulos Python coinciden con el código. Se reprodujo el inventario SPDX de 137 entradas. |
| Instalación sin red | Se instaló el archivo con Flatpak 1.16.6 en un perfil desechable y se cotejaron 951 archivos de aplicación y sus metadatos. Coincidieron la revisión OSTree, Freedesktop 26.08 y el permiso `x11`. No hay concesión permanente de carpetas, red ni dispositivos gráficos. |
| Límites de acceso | Se aceptaron 14 configuraciones de prueba y se rechazaron 105. Se detectaron diez cambios de identidad de rutas. La prueba de búsquedas con dos marcas de texto ficticias no las encontró en escrituras y no observó sockets de red ni accesos a exclusiones. |
| Resumen | `pruebas/resumen_local.py` comprueba datos ficticios intercambiados, umbrales, índices inválidos, autorización, tres escrituras independientes con modo 0600, enlaces y colisión durante la publicación. El archivo ocupado se conservó. |
| Copias en Linux emulado | Flatpak 1.16.6, Linux 6.12.123, Landlock ABI 6 y X11 virtual. Se comprobó el guardado del resumen, la simulación sin escritura y 7/7 copias con tamaño, nombre, SHA-256 y tiempos correctos. Cero eventos en las exclusiones, origen intacto y salida 0. Solo se observaron conexiones locales a la pantalla. |
| Interfaz en laboratorio | En español e inglés se verificaron la vista previa, el guardado desactivado sin permiso, siete resultados protegidos, un cambio de consulta con dos vídeos y una nueva búsqueda con exclusiones ampliadas. Ninguno de los tres directorios de prueba cambió. |
| Escala | 200.000 fichas y 320.000 descriptores numéricos sintéticos para probar el índice y el orden. Esta cifra excluye la decodificación y la inferencia. |

### GPU y aislamiento

La compilación de Flatpak usa CPU. La versión de escritorio experimental prepara un controlador Vulkan AMD mediante un dispositivo de render y un espacio de montajes privado. El lanzador de Flatpak rechaza permisos de dispositivos, no concede `ioctl` de dispositivo con Landlock y bloquea los cambios de raíz y de espacio de nombres. Añadir `--device=dri` no es compatible con esta edición. No uses `--device=all` ni desactives los controles.

En un ensayo separado con Mesa lavapipe sobre CPU y carga simultánea, el límite de cuatro segundos de una espera Vulkan hizo que el motor volviera a CPU. La prueba exigía Vulkan activo y falló. No se probó rendimiento en una GPU física. Antes de ofrecer una opción de GPU hacen falta un proceso aislado sin acceso a los medios, verificación de resultados con la CPU, pruebas de pérdida de dispositivo, comprobaciones de aislamiento y mediciones de extremo a extremo con hardware real.

**Medición de referencia.** En un servidor x86_64 compartido y con un solo hilo, una foto JPEG sintética de 12 MP necesitó unos 55 ms para decodificar, 85 ms para reducir, 241 ms de OCR, 25 ms de detección facial y 146 ms de CLIP. Desde entonces el OCR se prepara una sola vez y tarda menos. Una GPU solo aceleraría la última parte. Aunque fuera instantánea, el análisis completo ganaría como máximo alrededor de un 35 % y la búsqueda directa, sin OCR ni caras, alrededor del doble. No predice los tiempos de otro equipo. El diseño propuesto está en [CONTINUAR.md](../CONTINUAR.md#motor-de-gpu-aislado-como-siguiente-paso).

### Antecedentes de la 1.0 inicial

Los siguientes resultados y la incidencia de búsqueda corresponden a la [edición original](https://github.com/CyberDi3go/PenguinFrameSorter/tree/v1.0), con [su propia suma](../terceros/historico/flatpak-1.0-inicial.sha256). No sustituyen a las pruebas de la actualización.

Pruebas con archivos generados, códigos de salida y verificadores externos. No se usaron colecciones privadas. No extrapoles un ensayo pequeño a todas las combinaciones de archivos, discos, controladores o escritorios.

| Comprobación | Resultado observado |
|---|---|
| Permisos | 14 perfiles admitidos y 105 rechazados antes del acceso en `pruebas/contexto_flatpak.py`. Red, escritura en el origen y acceso adicional denegados en el invitado. |
| Preparación | Fallos simulados de CLIP, OCR y detección de caras impidieron empezar el inventario. Se rechazaron enlaces físicos, espacios de salida ocupados por archivos ajenos y permisos inseguros. |
| Integridad | En el ensayo instrumentado, 7 de 7 copias verificadas por un lector independiente. Coincidieron tamaños, SHA-256, tiempos de acceso y modificación en nanosegundos y los atributos extendidos probados. Se comprobaron los originales y se ejercitaron cancelación, cortes y reanudación. |
| Exclusiones | Ningún evento de apertura, lectura o cambio en las carpetas vigiladas del ensayo. Los cambios de inventario se detectaron en el control final. |
| Formatos | De 53 entradas, se exportaron y cotejaron 41 medios y 5 archivos asociados. Hubo 3 medios sin análisis y 8 incidencias registradas. El documento de control quedó sin abrir. |
| Instalación | Archivo instalado sin red en un perfil de prueba limpio con Flatpak de Debian. Coincidieron la revisión OSTree, los permisos, la plataforma y el contenido de la aplicación. |
| Aplicación instalada | Simulación sin escritura. 7 de 7 copias verificadas, 4 principales y 3 repetidas. Cero rutas en carpetas de fallo de análisis, origen intacto y salida 0. Solo se observaron comunicaciones locales con la pantalla, sin archivos adicionales de la aplicación en los temporales inspeccionados. |
| Privacidad | Tras agotarse el tiempo en una ejecución bajo carga, la repetición instrumentada del OCR completó las siete situaciones con cero coincidencias persistentes de las frases de control. El diario del sistema queda fuera de este control. |

El ensayo de instalación compara el contenido y los metadatos de los 949 archivos de la aplicación con el árbol auditado. La prueba gráfica usa esa misma revisión instalada directamente desde el repositorio local en una máquina virtual Linux 6.12.123, Landlock ABI 6, Flatpak 1.16.6 y Freedesktop 26.08. Es una prueba independiente de la instalación del archivo. Los ensayos de fallos usan una compilación instrumentada aparte, sin distribución al usuario.

### Limitación de la búsqueda instalada en la primera 1.0

La primera consulta sobre el origen de solo lectura con dos exclusiones mostró siete tarjetas protegidas. Al cambiar de tema, el verificador de la máquina virtual agotó 600 segundos sin confirmar a la vez las siete tarjetas y el indicador de fin. El recorrido terminó antes de sus comprobaciones posteriores al cierre. La causa queda pendiente de diagnóstico. No se puede concluir si falló la detección visual del ensayo o la aplicación.

Por separado, `pruebas/gui.py --buscar` en el laboratorio instrumentado completó el cambio de tema, dos vídeos y una nueva consulta tras ampliar las exclusiones, con salida 0 y los tres directorios intactos. En `pruebas/privacidad_busqueda.py`, la consulta no dejó las frases de control en las escrituras vigiladas y no se observaron sockets de red ni accesos a exclusiones. Si una búsqueda deja de actualizarse, comienza otra sesión en solo lectura y vuelve a comprobar las exclusiones. La organización por copias se verificó en un recorrido independiente.

### Cómo reconstruir

**Desde un clon limpio**, sigue [RECONSTRUIR.md](RECONSTRUIR.md). Los comandos de este apartado presuponen un kit ya preparado.

El árbol de GitHub contiene el código y los manifiestos. La preparación sin red requiere el kit de fuentes con las entradas verificadas de Debian y FFmpeg y una carpeta de modelos cuyas sumas coincidan con el inventario. Usa un entorno desechable de Debian 13 amd64, Python 3.13 del sistema y una cuenta sin privilegios. Consulta [herramientas y procedencia](COMPILAR.md#entorno-del-constructor) y [plataforma de ensayo](COMPILAR.md#entorno-verificado-para-la-prueba-de-instalación). Usa el árbol recién extraído, sin resultados previos, en una ruta sencilla. En este ejemplo los modelos están junto al árbol.

```sh
umask 077
/usr/bin/python3 -B util/reconstruir.py --flatpak --modelos ../modelos --procesos 2
/usr/bin/python3 -B util/paquetes.py sellar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
(cd build/flatpak/actualizacion/paquetes && sha256sum --strict --check SHA256SUMS)
/usr/bin/python3 -B util/paquetes.py probar
```

La salida está en `build/flatpak/actualizacion/paquetes`. `probar` usa un perfil desechable y la plataforma verificada. La compilación de referencia fija la fecha de exportación. Los archivos 1.0 definitivo y 1.0.1 usan el empaquetador de Debian 13 sin modificar, con XZ. Los archivos históricos 1.0 inicial y 1.0.1 de desarrollo utilizan partes internas de tipo 0, sin compresión. Para obtener esa representación se usó `flatpak build-bundle` 1.16.6 con una compilación aislada de libostree 2025.2. El SHA-256 del archivo fuente de libostree se cotejó con el índice de Debian firmado, `f244a408c909998a778e127fcc22c1b502b4d013f15f26948f47cc72ffe2eef4`. La única modificación en el código de la herramienta afecta a la serialización de `finish_part` en `src/libostree/ostree-repo-static-delta-compilation.c`. Los bytes de `delta_part_content` se guardan directamente con identificador 0 y se calculan las sumas habituales. Véase el fragmento de construcción al final. El empaquetador predeterminado emplea XZ y genera otra suma externa. Compara entonces la revisión y las sumas instaladas. La instalación de prueba utiliza las herramientas de Debian sin modificaciones. La biblioteca de construcción queda fuera de la aplicación. Las operaciones de construcción no forman parte del programa instalado.

### Límites y decisiones pendientes

- Verifica la firma o la procedencia de cada entrada. El archivo de aplicación carece de firma de editor. Una suma solo permite cotejar bytes con una referencia que ya consideres auténtica.
- [Avisos de dependencias](AVISOS.md) y [segundo cotejo de Debian](RESULTADOS.md#segundo-cotejo-de-seguridad-del-31-de-diciembre). El recuento por familias de paquetes requiere determinar la aplicabilidad de cada aviso al componente distribuido. Esta edición no acredita ausencia de vulnerabilidades. Usa medios locales de confianza y un escritorio privado. X11 comparte recursos con otras aplicaciones de la sesión.
- Prueba en tu propio equipo con una carpeta pequeña y respaldada. Un destino con otra resolución temporal o sin atributos extendidos puede generar avisos aunque los bytes coincidan. Revisa cada resultado. Nunca descartes originales basándote en una clasificación o en un contador.
- Los [informes A–K](RESULTADOS.md) y [estado de desarrollo](ESTADO.md) son históricos. Los números de precisión corresponden a sus conjuntos de ensayo. No se ha certificado GNOME físico, cada variante de Arch o Debian, el funcionamiento de Windows ni una colección concreta. La edición experimental anterior sigue identificada como `1.0-dev`.

## English

### Identity and scope

- [Usage and requirements](USO.md#english) · [Bundle SHA-256](../terceros/flatpak-1.0.sha256) · [SPDX inventory](../terceros/flatpak-1.0.spdx.json) · [Internal checksums](../terceros/publicacion-1.0.sha256).
- Application `local.pfsorter.PenguinFrameSorter` on branch `1.0`. OSTree commit `4168351b4fc1e315bd598c71489236baa037a7282241e60a8e488be38ab63dac`. The commit identifies installed content. The bundle checksum also covers its compressed representation.
- The Linux application includes the program, models, readers, guide and licenses. The shared Freedesktop 26.08 Flatpak runtime is required. The program runs on the CPU and never downloads models.
- Pick the source in the app or grant it by hand with `:ro`. This single folder is sufficient for search. Exporting needs another private and separate one. Existing catalogs and exported directories contain private information. Exclusions filter traversal within the source and operate at the application level. For kernel-level separation keep sensitive folders outside the entire granted tree.

### Checks for 1.0.1

Text had a fixed size and was unreadable on high density screens. The interface now follows the scale the desktop reports to X11 and can be adjusted with buttons or the keyboard. **Choose…** opens the desktop folder window. Package permissions, models and the catalog format are unchanged. A first 1.0.1 build without this picker is kept in the [archive](../terceros/historico/flatpak-1.0.1-previa.sha256). Results come from the same lab with synthetic data. No physical desktop was used.

| Check | Observed result |
|---|---|
| Comparison with 1.0 | 930 of 948 files are identical and one is new, `portal.py`. The guide, 14 Python modules, the filters in `barrera.so`, the launcher and the component list changed. [1.0](../terceros/historico/flatpak-1.0-definitiva.sha256) is kept in the archive. |
| Interface size | Fourteen cases on virtual screens from 1024 × 700 to 3840 × 2160, with and without a reported scale. Correct starting size, a full pass with real X11 clicks, shortcuts, lists, dialogs, language change and previews in real pixels. |
| Installed package | The payload and Flatpak audits pass. Installation and copying on Debian and Arch were tested with 1.0 and have not been repeated. |
| Instrumented lab | 24 tests passed on the code of this build, including containment, Flatpak permissions, exclusions, search, privacy, catalog, resume and `gui --sonda` in both languages. The full suite was not repeated. New probes check that neither the catalog nor the exporter can change modes, dates or attributes of an original. |
| Folder picker | Real Flatpak 1.16.6 and xdg-desktop-portal 1.20.3, with a simulated folder window that returns the path. Pick, analyze seven synthetic files, export 7 of 7 identical copies, change destination after a simulation, forced exit and reopening with **Resume**. Source contents, modes, modification times and file access times intact. Home, hidden and system folders refused. |
| Pending | The folder window of GNOME, KDE and other desktops, and a large collection through the portal. A physical desktop, including GNOME and KDE fractional scaling, and several monitors with different densities. |

### Checks for 1.0

Its OSTree commit is `1531c38bb4bfb4095b0358e70bf6d3d76d8d1cbac2b0305d1d1b27ab2e370125`. This edition keeps every feature of the 1.0.1 development build, which was never published. It also runs more processes at once, prepares OCR only once, carries on past an unreadable file and recognizes the catalog when Linux renumbers the disk. The results below apply to the package identified above or to its instrumented build, in a Debian 13 x86_64 lab with Linux 6.18, Landlock ABI 7, Flatpak 1.16.6, virtual X11 and synthetic data. No physical desktop or private collection was used.

| Check | Observed result |
|---|---|
| Inputs | 160 of 160 external files match in size and SHA-256. |
| Reproducing the 1.0.1 development build | An unmodified clean clone produced the same payload and the same OSTree commit `f1f3cfeb43a5705483ada93db83167efbc87196e6eb67e1faf9a638b6ed44b54`. |
| Comparison with the previous build | 932 of 948 files are identical. The guide, 13 Python modules, the launcher and the component list changed. Models, readers and native libraries did not. The [previous build](../terceros/historico/flatpak-1.0-previa.sha256) had been compared with the 1.0.1 development build. |
| Speed | 48 synthetic 12 MP JPEG photos on a 4-thread server, Balanced profile with OCR. 12.1 s with the former two processes, 6.8 s with three and 5.4 s with four. The result digest was identical in every case. It was also identical with 12 and 16 processes forced in a lab variant, with no gain on only four threads. This does not predict times on other machines. |
| Unexpected exit | The program was killed halfway through 120 photos. On reopening, 64 saved results were reused and the other 56 were analyzed. Source intact. |
| Unreadable files | Simulated read errors. Isolated ones become issues, eight in a row stop the work and a healthy copy replaces the unreadable one. |
| Large collection | 100,000 independent synthetic files holding 1,000 distinct PNG images, on the same server. First pass in 211 s and catalog reopening in 39 s. Source intact and excluded branch never opened. These images are small and heavily repeated. A library with tens of thousands of distinct photos takes much longer. |
| Offline installation | Bundle installed in a disposable profile. All 951 files and their metadata, the OSTree commit and Freedesktop 26.08 match. The only permanent permission is `x11`. |
| Organizing with the installed package | 7/7 copies with correct names, SHA-256 and modification times, 4 primary and 3 duplicates. Source intact, no access to exclusions, optional summary with mode 0600, exit 0. Only local display connections. |
| Searching with the installed package | Only the read-only source and two exclusions. Two consecutive topics in the same session, both completed, with 5 photos and 2 videos. No writes or network, exit 0. This settles the question left open in the first 1.0. |
| Arch Linux | The same three checks, installation, organizing and searching, passed with Arch user space and its Flatpak 1.18.6 on the same kernel and virtual X11. This is not a physical Arch desktop. |
| Instrumented lab | Passed the `basicas`, `flatpak`, `privacidad`, `busqueda`, `contenidos`, `interfaz`, `ingles` and `etiquetas` groups, plus `tecnologia`, `geometria`, `superficies` and `superficies --nuevo`. |
| Pending | A physical desktop with its compositor, a physical GPU, other distributions, speed on more than four threads, tens of thousands of distinct items, the `escenas` and `escala` groups, and an independent audit. `superficies --ajuste` and `--pequenas` do not start because the bench requests a `familia` scene that `pruebas/arte.py` does not define. This test defect predates the edition. |

The build from scratch exposed two undeclared builder dependencies, `libjsoncpp26` and `librsvg2-common`. Both are now listed in [constructor.tsv](../terceros/constructor.tsv).

### Record for the 1.0.1 development build

That revision added the optional `Ctrl+I` summary. The [guide](USO.md#save-an-optional-local-summary) explains the two access choices. The UI sends no queries, images or paths to the report writer. Ranges give approximate figures that can still say something about the session. Review the text before sharing.

| Check | Observed result |
|---|---|
| Comparison with 1.0 | Eight Python modules, the bundled guide, the core manifest and its launcher changed. All six model and vocabulary files, readers and native libraries stayed identical. |
| Payload | 948 entries in `SHA256SUMS` and 780 in `componentes.sha256`. All 33 Python modules matched the source. The SPDX inventory of 137 entries was reproduced. |
| Offline installation | Installed the bundle with Flatpak 1.16.6 in a disposable profile. Verified 951 application files and their metadata. The OSTree commit, Freedesktop 26.08 and `x11` permission matched. No permanent folder, network or graphics device grants. |
| Access controls | Accepted 14 test configurations and rejected 105. Detected ten path identity changes. The search test found neither synthetic marker in monitored writes and observed no network sockets or access to exclusions. |
| Summary | `pruebas/resumen_local.py` covers substitution of synthetic sensitive fields, thresholds, invalid indices, authorization, three independent 0600 writes, links and a collision during publication. The occupied file survived unchanged. |
| Copies on emulated Linux | Flatpak 1.16.6, Linux 6.12.123, Landlock ABI 6 and virtual X11. Verified summary saving, a write-free preview and 7/7 copies with matching sizes, names, SHA-256 and timestamps. No events in excluded folders. The source stayed intact. Exit status 0. Only local display connections were observed. |
| Instrumented UI | Both Spanish and English runs verified preview, disabled saving without authorization, seven protected results, a second query with two videos, and another search with expanded exclusions. All three test directories remained unchanged. |
| Scale | The ranking and index test used 200,000 synthetic entries and 320,000 numerical descriptors. This excludes media decoding and inference. |

### GPU and isolation

The Flatpak uses the CPU. The experimental desktop implementation sets up an AMD Vulkan driver through a render device and a private mount namespace. Flatpak startup rejects device grants, withholds device `ioctl` rights under Landlock and blocks root and namespace changes. Adding `--device=dri` is incompatible with this edition. Keep the controls enabled and avoid `--device=all`.

In a separate test under concurrent load, a four-second Vulkan fence timeout with Mesa lavapipe on the CPU triggered CPU fallback. The test required active Vulkan and failed. No physical GPU performance was measured. An optional GPU path needs an isolated process without media access, CPU parity checks, device loss tests, containment checks and end-to-end measurements on real hardware.

**Reference measurement.** On a shared x86_64 server with a single thread, a synthetic 12 MP JPEG took about 55 ms to decode, 85 ms to resize, 241 ms for OCR, 25 ms for face detection and 146 ms for CLIP. OCR has since been prepared only once and takes less. A GPU would only speed up the last part. Even if it were instant, full analysis would gain about 35% at most, and direct search, which skips OCR and faces, about twofold. This does not predict times on other machines. The proposed design is in [CONTINUAR.md](../CONTINUAR.md#isolated-gpu-engine-as-the-next-step).

### Historical results for the first 1.0

The following results and search incident apply to the [original edition](https://github.com/CyberDi3go/PenguinFrameSorter/tree/v1.0) with [its own checksum](../terceros/historico/flatpak-1.0-inicial.sha256). The update has its own checks above.

The checks used generated files, exit codes and independent readers. No personal collections were used. A small fixture cannot cover every combination of files, storage devices, drivers or desktops.

| Check | Observation |
|---|---|
| Permissions | 14 accepted profiles and 105 denials before access in `pruebas/contexto_flatpak.py`. Network access, writable source and an extra directory were rejected in the guest. |
| Startup | Simulated CLIP, OCR and face detection failures blocked inventory. Hard links, unrelated files in workspaces and unsafe permissions were rejected. |
| Integrity | An independent reader verified 7 of 7 copies in the instrumented run. Sizes, SHA-256, nanosecond access and modification times and the tested extended attributes matched. Original files, cancellation, interruption and resumption were checked. |
| Exclusions | No open, read or change events in watched excluded directories. Inventory changes were detected at final review. |
| Formats | The 53-entry fixture produced 41 media and 5 associated files, exported and independently checked. 3 media items lacked analysis and 8 issues were recorded. The control document stayed unopened. |
| Installation | The bundle was installed offline in a fresh test profile with Debian Flatpak. The OSTree commit, permissions, runtime and application content matched. |
| Installed application | The dry run did not write files. All 7 copies were verified, with 4 primary files and 3 duplicates. No paths in analysis failure folders, unchanged source and exit code 0. Only local display connections were observed, with no additional application files in the checked temporary directories. |
| Privacy | After an initial timeout under load, the instrumented OCR rerun completed all seven cases with zero persisted matches for the control phrases. This check excludes the system journal. |

The installation check compares the 949 application files and their metadata with the audited tree. The GUI test uses that same commit installed directly from the local repository in a Linux 6.12.123 virtual machine with Landlock ABI 6, Flatpak 1.16.6 and Freedesktop 26.08. This is separate from the bundle installation test. Fault injection uses an instrumented build that is kept out of the application.

### Installed search limitation in the first 1.0

The first query on the read-only source with two exclusions displayed seven masked cards. When switching topics the virtual machine checker waited 600 seconds without confirming both seven cards and the completion indicator. That run ended before its post-exit checks. The cause is unresolved. The evidence cannot distinguish between a visual test detection issue and an application issue.

Separately, `pruebas/gui.py --buscar` in the instrumented laboratory completed a topic change, two videos and a new query after expanding exclusions, with exit code 0 and all three directories intact. In `pruebas/privacidad_busqueda.py` the query left no control phrases in monitored writes. The checker observed no network sockets or accesses to exclusions. If results stop refreshing, start a new read-only session and review exclusions again. The copy workflow was verified separately.

### Rebuild

**For a clean checkout**, use [RECONSTRUIR.md](RECONSTRUIR.md#english). The commands in this section assume an existing kit.

The GitHub tree includes code and manifests. Offline preparation requires the source kit with verified Debian and FFmpeg inputs and a model directory matching the inventory. Use disposable Debian 13 amd64, system Python 3.13 and an unprivileged user. See [builder requirements](BUILD.md) and [test platform](BUILD.md#verified-runtime-for-the-installation-test). Use a fresh extraction with a simple path. In this example the models are next to the source directory.

```sh
umask 077
/usr/bin/python3 -B util/reconstruir.py --flatpak --modelos ../modelos --procesos 2
/usr/bin/python3 -B util/paquetes.py sellar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
(cd build/flatpak/actualizacion/paquetes && sha256sum --strict --check SHA256SUMS)
/usr/bin/python3 -B util/paquetes.py probar
```

Outputs go to `build/flatpak/actualizacion/paquetes`. The `probar` subcommand uses a disposable profile and a verified runtime. The reference build fixes the export date. The definitive 1.0 and 1.0.1 files use the unmodified Debian 13 packager, with XZ. The historical first 1.0 and 1.0.1 development files use standard uncompressed inline parts of type 0. To obtain that representation, `flatpak build-bundle` 1.16.6 used an isolated build of libostree 2025.2. The libostree source archive SHA-256 verified against the signed Debian index was `f244a408c909998a778e127fcc22c1b502b4d013f15f26948f47cc72ffe2eef4`. The only tool source change affects serialization in `finish_part` in `src/libostree/ostree-repo-static-delta-compilation.c`. The bytes of `delta_part_content` are stored directly with identifier 0 and checksummed as usual. See the build snippet below. The default packager uses XZ and produces a different bundle checksum. Compare the commit and installed file checksums in that case. The installation test uses unmodified Debian tools. The build library stays outside the application. The installed application does not run build operations.

### Limitations and remaining work

- Check the signature or provenance of every input. The application bundle has no publisher signature. A checksum only compares bytes against a reference you already trust.
- Review [dependency notices](AVISOS.md) and [Debian checks](RESULTS.md). Package-family counts require a separate applicability decision for the shipped component. This edition has no independent security certification. Use trusted local media and a private desktop. X11 shares resources with other applications in the session.
- First try a small backed-up folder on your own system. A destination with different timestamp precision or missing extended attributes can produce warnings even when bytes match. Review every result. Never discard an original based on a classification or counter.
- The [A–K reports](RESULTS.md) and [development status](STATUS.md) are historical. Accuracy measurements refer to their individual fixtures. Physical GNOME desktops, all Arch and Debian variants, Windows and individual collections remain unverified. Earlier experimental builds remain identified as `1.0-dev`.

## Empaquetado sin compresión / Uncompressed packaging

**ES** Solo en la copia desechable del constructor de libostree 2025.2. El siguiente bloque sustituye desde el comentario `Hardcode xz for now` hasta antes de `if (!glnx_open_tmpfile_linkable_at`. Omite las cuatro variables locales ya sin uso, `part_payload_in`, `part_payload_out`, `part_payload_compressor` y `compressor`. Compila `libostree-1.la` para el proceso de construcción aislado. No sustituyas la biblioteca del equipo.

**EN** Only in the disposable libostree 2025.2 builder. The following block replaces the section starting at the `Hardcode xz for now` comment and ending just before `if (!glnx_open_tmpfile_linkable_at`. Omit the four unused local variables `part_payload_in`, `part_payload_out`, `part_payload_compressor` and `compressor`. Build `libostree-1.la` for the isolated packaging process. Leave host libraries untouched.

```c
  compression_type_char = 0;
  {
    g_autoptr (GBytes) payload = g_variant_get_data_as_bytes (delta_part_content);
    delta_part = g_variant_ref_sink (
        g_variant_new ("(y@ay)", compression_type_char, ot_gvariant_new_ay_bytes (payload)));
  }
  g_clear_pointer (&delta_part_content, g_variant_unref);
```
