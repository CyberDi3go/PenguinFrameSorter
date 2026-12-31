# Qué se ha comprobado en Penguin Frame Sorter 1.0-dev

[Read in English](RESULTS.md) · [Estado por requisito](ESTADO.md) · [Cómo repetir los controles](COMPROBAR.md) · [Índice de registros](evidencias.lista)

**Trabajo en curso. Usa únicamente material desechable.** Se ha comprobado el funcionamiento en entornos de laboratorio. No se ha abierto ninguna colección personal ni se ha probado el equipo del destinatario. El programa es una creación independiente sin sello de Arch Linux, reputación previa ni auditoría de seguridad por un tercero.

Las observaciones corresponden al ciclo de desarrollo de diciembre de 2026. **No ejecutada** indica que falta la prueba señalada. Los ensayos de distintos momentos se identifican por el flujo probado. No atribuyas a un paquete nuevo las medidas de una compilación anterior.

| Pregunta | Dónde mirar |
|---|---|
| ¿Qué sucede con las copias idénticas y las carpetas excluidas? | [Integridad y exclusiones](#a-b-y-c--integridad-y-exclusiones) |
| ¿Qué se bloquea, qué se conserva en disco y qué puede ver el escritorio? | [Aislamiento](#d-y-j--aislamiento) y [límites](SEGURIDAD.md) |
| ¿Qué significan los fallos de lectura y qué pasa si falta espacio? | [Formatos e incidentes de copia](#e-y-f--formatos-e-incidentes-de-copia) |
| ¿Cuántas etiquetas acierta la IA? | [Clasificación y revisión](#g--clasificación-y-revisión) y [búsqueda por tema](BUSCAR.md#qué-encontró-la-búsqueda-directa) |
| ¿Se probó con 200.000 entradas? | [Escala y recursos](#h--escala-y-recursos) |
| ¿Se conservaron los datos de las fotos? | [Metadatos](#i--metadatos-de-extremo-a-extremo) y [pruebas de privacidad](#k--ausencia-de-transcripciones) |

## Comprobaciones tras restringir las carpetas

### Qué se repitió y qué salió mal

El registro `controles-actuales.txt` separa el primer intento de las repeticiones. En el ensayo sintético con archivos de distintas épocas se conservaron nombre, tamaño, SHA-256, atime y mtime de 23 copias independientes. Las exclusiones vigiladas registraron cero eventos. De 22 contenidos diferentes, uno quedó sin analizar. Verificar una copia no acredita el acierto de la etiqueta.

| Incidencia | Cómo se comprobó después |
|---|---|
| El observador agotó la espera durante un cierre forzado al probar la privacidad del texto. | Con el mismo límite de tiempo se repitieron siete escenarios, incluido el cierre forzado y el reinicio. No aparecieron marcadores de texto en los ficheros examinados. El muestreo no cubre todo el almacenamiento del sistema. |
| Una prueba de búsqueda indicó una ruta antigua. La interfaz la rechazó y el guion dejó de avanzar. | Se corrigió la ruta de prueba. Pasaron dos búsquedas y cuatro recorridos de etiquetado en español e inglés, con y sin catálogo. |
| En la máquina emulada con núcleo de Arch, el observador externo de ventanas recibió `BadWindow` de X11 al consultar una ventana que desapareció. El invitado terminó con estado 81. | Ese intento no verifica la exportación. El observador ahora agrupa la enumeración y la consulta bajo un bloqueo breve del servidor de pantalla. Se conserva el error original. |

Estos resultados proceden de una compilación de laboratorio y del intento de emulación indicado. El incidente del observador se investiga por separado de las terminaciones anteriores de la interfaz con estado 107.

### Portable de este ensayo

**Objetivo.** Extraer el portable publicado para la prueba y su muestra con herramientas de Arch, ejecutar el lanzador real y comprobar desde fuera el árbol resultante, la actividad de red y las exclusiones.

| Recorrido en el entorno de Arch | Resultado observado | Registros |
|---|---|---|
| Análisis, simulación y copia en X11 y en Xwayland | Ambos verificaron 7 de 7 medios, con cuatro principales y tres copias adicionales. Cero rutas con fallo visual o sin analizar. | `copiar-actual-x11.txt`, `copiar-actual-xwayland.txt` |
| Búsqueda sin catálogo en X11 y en Xwayland | En ambas sesiones se cambió de tema. Cada consulta acabó con cinco fotos, dos vídeos y siete tarjetas ocultas. El árbol quedó idéntico. | `buscar-actual-x11.txt`, `buscar-actual-xwayland.txt` |

En las cuatro ejecuciones se registraron dos conexiones al socket UNIX de la pantalla por sesión, cero accesos a las ramas excluidas y cierre con código cero. El ensayo de búsqueda mantuvo el portapapeles y la selección primaria bajo control del verificador. El número de tarjetas incluye las coincidencias débiles y no expresa precisión.

`sistemas-actuales.txt` documenta cuatro recorridos adicionales con el mismo portable, dos con bibliotecas de Debian 13, uno con Ubuntu 24.04 y uno con Arch. Los cuatro conservaron las siete copias correctas y cerraron con código cero. Se usaron raíces mínimas, pantalla virtual y el núcleo Linux 6.18.64 del constructor. Quedan sin comprobar los escritorios completos y el gestor de energía de cada distribución.

### Interfaz en ambos idiomas

En el programa de laboratorio, el objetivo era comprobar la navegación, el visor, la reproducción, la vista previa y el informe con la misma muestra en ambos idiomas. En cada recorrido de copia, un verificador externo confirmó los 30 nombres, contenidos por SHA-256 y fechas de modificación de 28 medios y 2 auxiliares. La salida se agrupó por temas, con las repeticiones aparte. Se comprobaron también doce funciones de acceso y una sesión sin catálogo en cada idioma. Los seis recorridos normales terminaron con código cero. Los dos cierres anómalos provocados expresamente devolvieron 107 y dejaron el origen sin cambios. `interfaz-actual.txt` conserva los marcadores del banco de pruebas, sin capturas ni texto privado.

### Reconstrucción del portable

Se extrajo el kit en un directorio nuevo. Tras verificar los modelos de la distribución de referencia y los insumos fijados se repitió la compilación, incluidos los componentes multimedia y OCR, sin conexión. Se esperaba reproducir el archivo distribuido completo. La comparación binaria de ambos archivos comprimidos resultó idéntica. También coincidieron por separado el lanzador, el inventario de componentes y el inventario completo. `reconstruccion-actual.txt` registra las cuatro sumas. Es una reproducción en el mismo constructor. Sigue pendiente una reproducción por otra persona en un entorno independiente.

### Instalación de la aplicación en un único Flatpak

**Qué se esperaba.** Distribuir un solo archivo de aplicación, instalar sin red con la plataforma ya verificada y reproducir los mismos archivos que al desplegar el repositorio OSTree directamente.

**Qué se observó.** El archivo `PenguinFrameSorter-1.0-dev-x86_64.flatpak` ocupó 423.330.696 bytes. Flatpak 1.16.6 lo instaló por usuario en una cuenta de laboratorio sin red ni instalación de dependencias o extensiones. El perfil declaró solo `sockets=x11;`. No hubo permisos fijos para carpetas personales. Se cotejaron 964 archivos y los metadatos de instalación. Se verificaron también las 961 entradas del inventario de la aplicación, 778 componentes, 16 guías y 6 archivos de modelos y vocabulario. El identificador de OSTree coincidió con el despliegue directo.

El control previo de Freedesktop 26.08 para x86_64 y el cotejo posterior abarcaron 13.797 archivos con metadatos, 1.949 directorios y 2.520 enlaces sin seguir. Se contrastó una copia ya aprovisionada en el laboratorio. Esa plataforma se gestiona por separado. El programa no descarga modelos.

`flatpak-actual.txt` y `flatpak-origen.txt` registran las dos vías de instalación. `portable-actual.txt` permite diferenciar las sumas del portable. Las cuatro referencias de `terceros/ensayo.sha256` corresponden al Flatpak, el portable, la muestra artificial y el documento SPDX. La suma del instalador es la que verifican las órdenes de ambos README. El paquete carece de firma independiente y estos cotejos por sí solos no autorizan el uso de una colección privada.

### Bloqueo si falta Landlock

Cuando el núcleo no permite utilizar Landlock se espera detener el acceso antes de abrir una colección. En la prueba nativa de la instalación se confirmó el aviso de bloqueo en español e inglés. El verificador independiente observó nueve entradas intactas y cero eventos en origen, catálogo y destino. Solo aparecieron dos conexiones UNIX a la pantalla de prueba. El gestor había creado una caché de bibliotecas y un enlace antes de ejecutar el programa. Ambos quedaron sin cambios y la aplicación no añadió archivos en los lugares vigilados. Véase `flatpak-bloqueo-actual.txt`. Es una prueba del bloqueo. El recorrido con Landlock activo requiere otro núcleo.

### 96 cierres de la ventana con los componentes de esta revisión

`cierres-qt-actual.txt` vincula al inventario del Flatpak doce pasadas de `pruebas/cierre_qt.py`. Cada pasada realizó ocho cierres, dos por escenario. Se utilizó la ventana de Qt en una pantalla aislada, con un interlocutor de prueba que respondía en lugar del motor y sin abrir medios. El ensayo incluyó la salida ordinaria, una petición aún pendiente, la salida del bucle de Qt y una respuesta final inválida. El segundo grupo de cuatro cambió de idioma y tema. En los 96 casos se observó un único mensaje de fin por sesión. La prueba detectó los errores inducidos y descartó las respuestas tardías. No se reprodujo una terminación por señal en estos ensayos. La incidencia tras una exportación completa exige verificar también el ejecutable instalado.

### Prueba de 200.000 rutas en la interfaz actual

La prueba de escala de esta revisión requería abrir la biblioteca, paginar y buscar, cerrar y reanudar con el catálogo cifrado. En cada apertura el verificador externo comparó el árbol completo mediante SHA-256, nombres y atributos. Vigiló dos ramas excluidas con subcarpetas y archivos testigo, seis puntos en total. Las dos veces el árbol coincidió, los puntos vigilados registraron cero eventos y el destino siguió vacío. La interfaz contó ocho contenidos principales y 199.992 repeticiones. La reapertura reutilizó los ocho análisis.

| Operación | Tiempo del proceso | Máx. suma RSS | Página | Búsqueda | Búsqueda y página |
|---|---:|---:|---:|---:|---:|
| Primera apertura y análisis | 1.655,051 s | 1.388.124 KiB | 0,6382 s | 0,5277 s | 1,0618 s |
| Revalidación y reanudación | 1.760,745 s | 1.007.476 KiB | 0,3931 s | 0,2994 s | 0,4477 s |

El catálogo ocupó 176.066.560 bytes y después 191.508.480. La suma de RSS observada cada 0,25 s puede contar memoria compartida más de una vez. Los tiempos incluyen la competencia con otros procesos de prueba. En `escala-actual.txt` se emplearon ocho PNG de 96 × 96 píxeles con 25.000 enlaces físicos por imagen en la selección. La búsqueda de la tabla es un filtro del catálogo. La compilación de laboratorio instrumenta la interfaz y usa tmpfs. No extrapoles estos tiempos a 200.000 archivos distintos ni al Flatpak.

### Separar la actividad del gestor de la aplicación

En el primer ensayo de arranques parciales con la instalación real y el núcleo de Arch, la aplicación abrió la ventana sin carpetas, cerró con estado 0 y no provocó eventos en los nueve archivos vigilados. Falló la comprobación conjunta del perfil y los temporales. El **verificador** terminó con estado 81. Ese ensayo quedó interrumpido antes de los demás perfiles y del análisis.

Una sonda previa había solicitado a propósito `--persist=.personal` para comprobar que la aplicación rechaza permisos adicionales. En dos controles externos con Flatpak 1.16.6 se ejecutó únicamente `/usr/bin/true` dentro de la plataforma, con un perfil nuevo. La repetición normal no añadió nada. El permiso ficticio hizo que el propio gestor creara un directorio vacío, antes de que hubiera código del proyecto ejecutándose en el recinto. Esto explica una diferencia esperable en la comparación antigua. No permite excluir otras diferencias en aquel intento.

Se conserva `flatpak-control-gestor.txt`. En el procedimiento revisado, las comprobaciones ordinarias deben pasar contra el perfil sin el permiso ficticio. Solo después se lanza el control de persistencia. Los ensayos se ejecutan en perfiles desechables independientes de los del usuario.

### Flatpak instalado en máquinas virtuales

**Objetivo.** Comprobar la aplicación instalada desde el único archivo de esta revisión al seleccionar dos exclusiones, analizar la muestra B, simular una exportación, confirmar las copias y cerrar. La aplicación se abrió con el lanzador original mediante `flatpak run --user` y tres permisos temporales. El laboratorio usó un sistema mínimo de Debian 13, pantalla virtual X11, Flatpak 1.16.6 y Freedesktop 26.08, sin tarjeta de red ni carpetas del equipo. Las pruebas TCG de esta tabla usan el reloj normal del invitado.

| Núcleo y registro | Copias verificadas | Rutas en fallo de análisis | Eventos en exclusiones y documento | Salida del programa |
|---|---:|---:|---:|---:|
| Debian `6.12.122+deb13-amd64` · `flatpak-debian-actual.txt` | 7/7 | 4 | 0 | 0 |
| Arch `7.3.11-arch1-2` · `flatpak-arch-actual.txt` | 7/7 | 4 | 0 | 0 |

Con el núcleo de Arch se ensayaron además tres arranques independientes antes del análisis. La aplicación se abrió y cerró sin conceder carpetas, con solo lectura del origen y con origen más catálogo. Al aceptar el aviso de material desechable sin empezar a trabajar, se registraron cero eventos sobre nueve archivos en los tres casos. El perfil y los temporales coincidieron con la referencia, las dos carpetas de escritura siguieron vacías y los tres cierres devolvieron cero.

La simulación dejó el destino vacío. Tras confirmar se obtuvieron cuatro principales y tres adicionales. El verificador independiente comparó nombres, tamaños, SHA-256, hora de acceso y hora de modificación. El árbol de origen coincidió con su estado inicial. Las rutas que acabaron en la categoría de fallo de análisis conservaron sus copias. **La verificación de una copia no acredita que el reconocimiento visual haya funcionado.** No se descartaron rutas para mejorar las cifras.

La traza del lanzador y de sus descendientes registró dos conexiones al socket UNIX de la pantalla en cada recorrido. Hubo cero operaciones de escucha y cero sockets IPv4, IPv6, Netlink o de paquetes. Al cerrar, el perfil coincidió con la referencia de la plataforma, incluida su caché de bibliotecas. El programa no añadió archivos al perfil ni dejó cambios en los temporales vigilados. El catálogo y la exportación permanecieron en sus ubicaciones autorizadas. Se verificaron también las imágenes externas tras descartar los cambios de cada invitado.

**Por qué se separan los resultados.** Antes de aceptar CLIP, `medios.probar_vision` exige un vector válido de una imagen uniforme de control. Ese proceso tiene un límite de CPU de 30 s, un límite duro de 31 s y una alarma a los 62 s. Si la comprobación falla, el motor se desactiva. La lentitud de la emulación es una posible explicación. El registro de carpetas por sí solo no identifica la causa exacta. En el portable con CPU nativa, X11 y Xwayland dieron cero rutas con fallo visual en la misma muestra. No amplíes los límites para hacer pasar una prueba y no uses el recuento de copias como medida de precisión.

**Controles separados.** Las sondas de permisos se ejecutaron con un directorio de evaluación de laboratorio. Comprobaron los perfiles de cero a tres rutas, el rechazo de seis permisos extra, la separación de funciones y 24 denegaciones de creación de sockets. El control de persistencia se ejecutó al final. No se instalaron estas sondas dentro del paquete. Falta repetir con escritorios físicos y configuraciones de almacenamiento distintas.

### Segunda construcción del Flatpak

El primer intento se detuvo porque un montaje ocultaba al compilador una herramienta necesaria. Tras corregir los montajes de solo lectura del laboratorio, se repitió la construcción con los mismos insumos verificados, sin red y con salida en memoria temporal. Coincidieron la revisión OSTree, el lanzador y el inventario de la aplicación. **El SHA-256 del archivo de instalación fue distinto.**

`reconstruccion-flatpak-actual.txt` conserva los dos registros. GLib validó el formato GVariant del original. Identificó la marca temporal del paquete OSTree en el desplazamiento 423.295.928. Con la primera hora (31 de diciembre de 2026 a las 04:42:57 UTC) se obtuvo la suma de la entrega. Con la segunda (06:38:01 UTC) se reprodujo la suma del otro ensayo. Solo hubo que variar dos bytes de ese campo de ocho en la entrada a SHA-256, en memoria. Los otros datos se tomaron del archivo entregado. Es un cotejo por sumas, sin comparación directa de dos archivos retenidos. La salida de la segunda ejecución desapareció al cerrar el entorno temporal.

Este resultado describe una repetición local, con las mismas herramientas. `REPLICA_FLATPAK_OK` solo expresa que coincidió la revisión OSTree. Para comprobar la descarga usa siempre el SHA-256 exacto de `ensayo.sha256`. Un cambio limitado a la hora también invalida la descarga. El control rechazó un archivo vacío, un enlace, una hora alterada y un cambio fuera de ese campo. Faltan una reproducción independiente y una firma de distribución.

### Coincidencia de los motores

**Objetivo.** Averiguar si los dos formatos de Linux distribuyen modelos o código de cálculo diferentes. El cotejo independiente `paridad.txt` leyó el portable y la instalación del Flatpak en el perfil desechable y contrastó los dos inventarios con sumas fijadas fuera de ambas instalaciones.

De 778 archivos de componentes en cada edición, 776 coincidieron en tipo, SHA-256, longitud y permiso de ejecución. Entre ellos están el cálculo nativo, el analizador visual, la búsqueda y los vectores de referencia. Los dos distintos fueron `nucleo/app/recinto.py` y `nucleo/lib/barrera.so`, que aplican las protecciones propias de cada formato. Los seis archivos de modelos y vocabulario coinciden también con las sumas del código fuente. Se compararon 784 archivos por edición. Los lanzadores externos y el entorno de ejecución quedan fuera de ese recuento.

El cotejo descarta una diferencia entre los archivos de cálculo examinados. La ejecución, los permisos, los límites de tiempo y el comportamiento al cerrar deben probarse por separado en cada formato.

### Flatpak con CPU nativa en User-mode Linux

**Objetivo.** Repetir el recorrido de biblioteca y exportación con las instrucciones de usuario en CPU x86_64 nativa. Se usó un núcleo de laboratorio con Landlock ABI 6, una raíz mínima Debian, Flatpak 1.16.6 y Freedesktop 26.08. El instalador, el código, los pesos y los límites del programa fueron los mismos. El escritorio fue virtual. El invitado tuvo acceso a una copia desechable del disco de datos de ensayo en memoria.

| Núcleo y registro | Copias verificadas | Rutas en fallo de análisis | Eventos en exclusiones y documento | Salida del programa |
|---|---:|---:|---:|---:|
| UM `6.12.123-pfs-lab` · `flatpak-um-actual.txt` | 7/7 | 0 | 0 | 0 |
| UM después de tres arranques `6.12.123-pfs-lab` · `flatpak-um-perfiles.txt` | 7/7 | 0 | 0 | 0 |

En la segunda ejecución completa, la aplicación instalada se abrió y cerró tres veces antes de analizar. Se concedieron sucesivamente cero carpetas, solo el origen de lectura y el origen más el catálogo. En cada caso hubo cero eventos en los nueve archivos vigilados, con catálogo y destino vacíos. La cuarta apertura añadió el destino y repitió la biblioteca, la simulación y la exportación sobre la misma muestra. Los dos recorridos son repeticiones de la misma prueba, con siete medios por recorrido.

El verificador confirmó cuatro contenidos principales y tres copias adicionales, con el nombre, tamaño, SHA-256, hora de acceso y hora de modificación de cada ruta. El origen permaneció intacto y la simulación dejó el destino vacío. La traza del recorrido registró dos conexiones UNIX al servidor de pantalla, sin sockets de red. Tras el cierre se conservaron el catálogo y las copias autorizadas. No se detectaron adiciones de la aplicación al perfil de la plataforma ni cambios en los temporales vigilados.

La sonda independiente de permisos comprobó los distintos roles, rechazó 24 aperturas de sockets y detectó seis cambios de permisos o entorno. Las pruebas sobre la sonda y el recorrido del lanzador instalado se ejecutaron por separado. El resultado demuestra que esta instalación completó el análisis de la muestra. **Cero fallos de análisis no mide el acierto de las etiquetas.** La diferencia frente a TCG es compatible con un efecto de la emulación. El origen exacto de los fallos anteriores y el comportamiento en escritorios físicos quedan pendientes.

#### Dos búsquedas con un solo permiso

**Objetivo.** Buscar por tema sin conceder carpetas de escritura. El verificador abrió el Flatpak instalado con una sola ruta de origen y el permiso temporal de solo lectura. En la pantalla de exclusiones comprobó las dos marcas y confirmó el ámbito. Buscó «playa» y, tras terminar el análisis, activó la inclusión de resultados débiles. Vio siete tarjetas protegidas. Al editar la consulta se retiraron las tarjetas anteriores y se habilitó la nueva búsqueda. Al confirmar «edificio», el observador detectó de nuevo el estado de finalización y siete tarjetas protegidas.

**Resultado.** En `flatpak-um-busqueda.txt` se verificaron la apertura y la lectura de los siete medios permitidos. Hubo cero eventos detectados en las exclusiones, el documento, el catálogo y el destino. El origen permaneció intacto, la memoria compartida vigilada quedó vacía y el perfil de plataforma se conservó. El proceso terminó con código 0, sin conexiones de red. Las únicas dos conexiones fueron al socket UNIX del servidor de pantalla. Se cotejaron las imágenes externas tras descartar los cambios de la sesión.

El observador usó los estados de la interfaz y las notificaciones de acceso del núcleo. No leyó el texto privado de los archivos ni calificó la pertinencia de las siete tarjetas. La relevancia se evalúa en las [pruebas de búsqueda con etiquetas](BUSCAR.md#qué-encontró-la-búsqueda-directa).

#### Intentos y controles de laboratorio

En un intento con tres arranques se reinició la sesión del observador externo. El invitado continuó y registró siete copias correctas, origen intacto, ningún fallo de análisis, cierre de la aplicación con estado 0 y apagado normal. Se volvieron a cotejar las imágenes del laboratorio por separado. Faltó la confirmación final del proceso externo. Este intento queda fuera del recuento de recorridos completos.

En `flatpak-um-controles.txt` se conservan seis intentos previos rechazados. El arranque del disco secundario, una interfaz virtual adicional y el nombre exacto de núcleo que esperaba la sonda exigieron ajustes en el banco antes de poder abrir la aplicación. Después, UM informó de memoria insuficiente al repetir un arranque, al analizar y al buscar. Se vieron hasta 61.055 áreas de memoria en un proceso del laboratorio durante el intento de búsqueda. El muestreo es parcial y no demuestra qué límite se alcanzó.

Dos controles de memoria sin la aplicación reprodujeron el fallo al repetir asignaciones. Se mantuvo la misma prueba con asignación anticipada y se redujo la reserva de páginas libres por CPU únicamente en el invitado. Las dos series del control terminaron y se pudo repetir la instalación ya verificada. Se conservaron los límites del equipo. Los [pasos de laboratorio](COMPILAR.md#comprobación-adicional-con-user-mode-linux) son exclusivos del banco de pruebas.

En paralelo se intentaron dos controles suplementarios TCG con reloj de instrucciones. Alcanzaron las barreras de permisos y la selección de dos exclusiones. Se detuvieron tras más de dos horas sin un nuevo hito en cada uno y se verificaron de nuevo las imágenes originales. Estos controles antiguos aplicaban además el permiso ficticio de persistencia antes de comparar el perfil. Quedan fuera de la tabla y de cualquier medida de rendimiento.

## Banco de pruebas

- Constructor x86_64 con Debian 13, Linux 6.18.64, cuota equivalente a cuatro CPU, límite de memoria de 16 GiB y sin GPU física disponible para las pruebas. Los ensayos generan material artificial. En `ejemplos.txt` se emplean además archivos de prueba de tres paquetes fuente verificados. El ensayo `camaras.txt` usa ejemplos de dos paquetes fuente adicionales de Debian sin incluirlos en la distribución. La medición `escenas.txt` utiliza material de referencia de TorchVision y scikit-image reservado para evaluar las categorías. Los casos con almacenamiento en tmpfs no miden el rendimiento de discos físicos.
- En la mayor parte del banco se usan espacios privados de usuario, montaje, red y, cuando se necesita, PID e IPC. Las pruebas que necesitan capacidades en el espacio de usuario mantienen el UID normal. El producto no requiere administrador. Los datos se crean en ubicaciones desechables independientes del árbol de construcción.
- Una versión de ensayo añade sondas, protocolos internos deterministas y controles de error. Se construye de forma separada. El producto no incluye estos canales. Los resultados con X11 externo comprueban también el lanzador de distribución sin instrumentar. Se utiliza una raíz de ensayo obtenida del bootstrap oficial de Arch y glibc 2.44. El servidor de pantalla es de laboratorio.
- El informe conserva resultados de varias etapas de desarrollo. Las medidas de 100.000 archivos independientes, del lote mixto de 200.000 y de duración se obtuvieron antes de adoptar el nombre Penguin Frame Sorter. Son datos históricos de las operaciones especificadas, no tiempos del paquete Flatpak. Se han añadido después controles de agrupación, vigencia de las copias, tema principal e integración de Flatpak. Las pruebas nuevas de esos controles se indican por separado. Los registros de la interfaz y de las máquinas distinguen una compilación instrumentada de un lanzamiento normal.
- Los nombres de evidencia se refieren a `pruebas/evidencia/` en el kit de fuentes. `COMPILAR.md` describe cómo repetir las pruebas. Los impresos de excepciones esperadas en algunos casos negativos proceden únicamente de las sondas. No se habilita esa salida en la aplicación.

### Inspección del código

Se esperaba que los 32 módulos Python examinados entre las dos variantes de la aplicación carecieran de importaciones y llamadas directas de la lista de exclusión, y que las diez comprobaciones de unidades de C, incluido el lanzador en sus dos variantes, se ejecutaran sin avisos de GCC 14.2.0 con `-fanalyzer -Wall -Wextra -Wshadow`. Se cumplieron los dos controles. El primero abarcó 66 importaciones distintas y comprueba clientes de red, intérpretes de comandos y determinadas cargas de objetos. La capa de comunicación local usa el módulo `socket` con pares UNIX anónimos. Esta inspección acotada no demuestra por sí sola el bloqueo de la red ni la seguridad de las dependencias externas. Evidencia en `estatico.txt`.

En el cotejo del rastreador público de Debian se esperaban versiones al menos iguales a las reparaciones registradas para trixie y un recuento separado de casos sin cerrar. Se comprobaron 2.160 registros resueltos sin observar una versión de referencia anterior a la corrección. Había 334 registros abiertos y uno sin determinar en los paquetes fuente relacionados. La aplicabilidad de cada uno al código incluido requiere análisis adicional. Véanse `AVISOS.md` y `avisos.txt`. En `pendientes.txt` figuran los 335 identificadores únicos asociados a 37 familias de fuentes. Son 329 referencias CVE y seis provisionales de Debian. No se asigna a PenguinFrameSorter una cifra de vulnerabilidades a partir de esos datos.

El verificador de resultados enlaza cada aviso con su familia, versión de referencia y recuento de archivos directos en el inventario de 125 paquetes. Comprueba también las distribuciones de estado y urgencia. Conservar cero archivos directos no descarta el uso del código. Por ejemplo, se recompilan Tesseract y ZBar y se enlazan componentes de glibc. Antes de una publicación estable se debe determinar qué avisos afectan a lo que se ejecuta y actualizar o mitigar lo necesario. Consulta [la revisión y sus límites](AVISOS.md).

El inventario de procedencia se regeneró a partir de las referencias fijadas. Se esperaba reproducir el JSON y contrastar su forma con el esquema del proyecto SPDX para la versión 2.3. Se comprobaron 137 entradas con SHA-256 y 137 relaciones alcanzables desde el documento. Se verificó la sintaxis de 135 ubicaciones con HTTPS sin consultarlas. Al retirar un campo obligatorio y al romper una relación en dos copias en memoria, los verificadores rechazaron ambas. `inventario.txt` y `spdx.txt` se refieren a esta comprobación. La licencia declarada de cada componente no queda acreditada por el formato del inventario.

El constructor verifica también cada archivo ELF con `readelf`. Con prioridad de ejecución baja y otros trabajos en curso, la consulta de símbolos de LLVM superó el límite de 20 segundos de pared. El control interrumpió la inspección. Se repitió completo con prioridad ordinaria y se amplió a 120 segundos el límite por archivo de la herramienta de construcción, manteniendo las comprobaciones y los límites de la aplicación.

### Segundo cotejo de seguridad del 31 de diciembre

A las 01:25 UTC del 31 de diciembre de 2026 se contrastó el [inventario del portable](../terceros/portable/componentes.tsv) con una [segunda consulta de los índices firmados](../pruebas/evidencia/cotejo-debian.txt) de Debian. Se comprobaron la firma con `sqv`, la rama, la vigencia, la fecha y las sumas del índice. Las versiones, las arquitecturas, el origen y los SHA-256 de los **125 paquetes** coincidieron con los candidatos disponibles. De ellos, 115 procedían de trixie y 10 de trixie-security. Se rechazaron cinco discrepancias simuladas. El cotejo cubre los componentes Debian indicados, sin instalar actualizaciones.

El [rastreador de seguridad](https://security-tracker.debian.org/tracker/data/json) obtenido por HTTPS indicó una última modificación a las 00:44:29 UTC. Su tamaño fue de 106.010.528 bytes y su SHA-256 fue `bf640769c8c5ddf591e707b48f02fefe47fad0eac60173b9452b54c39d785c9d`. Este JSON se obtuvo por separado. La firma de los índices no lo autentica. El [resumen](../pruebas/evidencia/avisos-recientes.txt) y el [detalle](../pruebas/evidencia/pendientes-recientes.txt) actualizan la fotografía de [AVISOS.md](AVISOS.md). Quedaban **337 registros abiertos y uno sin determinar** en 38 familias. Ninguna de las 2.160 correcciones registradas como resueltas por Debian exigió otra versión de las referencias correspondientes. El programa de escritorio no hace estas consultas.

Hay tres identificadores adicionales respecto al cotejo anterior. La revisión de uso en el proyecto distingue estas rutas.

- `CVE-2026-137063` pertenece a Leptonica. El flujo normal de OCR de `pfsorter/privacidad.py` envía a Tesseract los píxeles en escala de grises y sus dimensiones mediante `SetImage`. El descriptor del archivo original permanece fuera de ese proceso. Hace falta revisar también las vías internas de las bibliotecas.
- `CVE-2026-162442` y `CVE-2026-162672` corresponden a SQLite. La instantánea consultada carecía de una descripción suficiente para descartar su alcance. `almacen.restringir` activa el modo defensivo y deshabilita la carga de extensiones, las vistas, los disparadores, la confianza en el esquema y las bases adjuntas. El proyecto exige un catálogo propio. Nunca abras catálogos de terceros.

Los registros de familia no establecen que una ruta concreta esté afectada. Tampoco una versión al día demuestra que sea segura. La revisión de aplicabilidad, las dependencias ajenas a Debian y una evaluación independiente siguen pendientes. Usa solo las pruebas artificiales.

#### Qué se incluyó de cada familia

El [cruce de avisos con el inventario](../pruebas/evidencia/composicion.txt) parte de los 338 registros pendientes del segundo cotejo. Se compararon el paquete fuente y la versión de referencia de cada registro con los [125 paquetes](../terceros/portable/componentes.tsv) y los [731 archivos copiados directamente de Debian](../terceros/portable/archivos.tsv). Los dos paquetes de la aplicación usan ese mismo inventario. La presencia de un archivo no demuestra que incluya el código señalado en un aviso ni que esté en uso.

| Procedencia | Registros | Qué revisar |
|---|---:|---|
| 35 familias con archivos directos | 310 | Las 622 entradas de estas familias abarcan bibliotecas, módulos y datos. Examina el componente concreto, los parches de su distribución y las rutas de uso |
| Tesseract y ZBar | 17 | Compilaciones propias a partir de fuentes. Comprueba las opciones y parches aplicados en el constructor |
| glibc | 11 | La versión del sistema o de la plataforma Freedesktop puede diferir de la versión de referencia de Debian |

Los dos primeros grupos con más registros son SQLite y Pillow. La revisión de seguridad debe atender también la exposición, la urgencia, las compilaciones propias, los modelos y los componentes externos al inventario. El número de avisos no establece un orden de gravedad.

### Matrices y memoria nativa

Se compararon 80 productos de matrices con referencias de doble precisión. También se esperaba rechazar longitudes incorrectas, desalineaciones, solapamientos y formas incompatibles antes de escribir en las salidas. Se comprobaron 33 rechazos en CPU, 32 en la entrada de Vulkan sin activar el dispositivo y 27 en la interfaz ONNX. Una inferencia válida produjo 128 elementos. Los 567 avisos del proveedor por doble registro de esquemas se contaron en el banco. En la aplicación se redirigen las salidas antes de procesar medios. Este control de argumentos cubre las funciones ensayadas. No acredita la seguridad del código de terceros ni comprueba una tarjeta física. Evidencia en `multiplicacion.txt` y `aceleracion.txt`.

### Pruebas anteriores a la descarga individual

Los ensayos de este apartado documentan prototipos que incluían una base propia o tres ubicaciones predeterminadas. Las sumas originales están en [sellos históricos](../pruebas/evidencia/sellos-historicos.txt). Las diferencias entre esos paquetes, las repeticiones de instalación y los registros de cierres son útiles para detectar regresiones. Para instalar la edición actual sigue [Flatpak](FLATPAK.md) y comprueba su suma en [archivos de ensayo](../terceros/ensayo.sha256).

#### Preparación local de Flatpak

El comprobador aceptó dos contextos previstos y rechazó 31 alteraciones. Flatpak 1.16.6 generó por separado nueve perfiles reales. Pasó el perfil esperado y se rechazaron los ocho con red, IPC compartido, escritura en originales, otra ubicación, persistencia, permisos en uno de los dos buses o variables de entorno adicionales. La evaluación de un perfil es previa a abrir una colección. Véanse `contexto-flatpak.txt` y `permisos-reales.txt`.

Tres exportaciones locales de la base mínima con la misma fecha fijada produjeron el mismo identificador de contenido OSTree. Los archivos de paquete variaron en ocho bytes que codifican la hora de empaquetado. Las sumas se comprueban para cada entrega concreta. El preparador rechazó 18 entradas manipuladas o incoherentes en un perfil desechable. Véanse `flatpak-base-repetida.txt`, `paquetes-local.txt` y la [guía de Flatpak](FLATPAK.md).

#### Bloqueo cuando falta Landlock

El entorno de construcción x86_64 devolvió `ENOSYS` al consultar la versión de Landlock. Se esperaba que el Flatpak real no abriese una colección ni escribiese en la carpeta de catálogo o copias. `flatpak-bloqueo.txt` registra el despliegue de prueba sobre memoria temporal, los permisos y el diálogo bilingüe de bloqueo, reconocido por un verificador externo. Las nueve entradas artificiales y sus atributos quedaron intactos. Se observaron cero eventos en las tres carpetas vigiladas y sus elementos de prueba. Desde la ejecución del lanzador hubo dos conexiones al socket UNIX de la pantalla sintética y ningún uso observado de las familias de red examinadas. **No ejecutada** la ruta positiva con Landlock en CPU nativa. El portable utiliza otro aislamiento.

En el desarrollo del banco faltaron enlaces de utilidades del sistema, un proceso auxiliar de D-Bus sobrevivió al cierre y una enumeración del propio verificador cambió la hora de acceso de los directorios. La repetición usó herramientas verificadas en un prefijo privado, dos buses desechables independientes e instaló la vigilancia con el inventario obtenido sin actualizar la hora de acceso. Se comprobó el estado justo antes de iniciar el programa y nuevamente después de cerrarlo. La aplicación se mantuvo sin instrumentación.

#### Reconstrucción del portable

Se esperaba reproducir el archivo comprimido a partir de una extracción limpia, sin acceso a la red. Se usó un segundo árbol del kit de construcción en el mismo equipo y el mismo conjunto de herramientas. Se verificaron los paquetes y modelos, se recompilaron los componentes propios y las bibliotecas previstas por la receta y se regeneraron las anclas de texto. La [comprobación de reconstrucción](../pruebas/evidencia/reconstruccion.txt) compara el lanzador, el inventario del núcleo y la lista completa con [los tres valores de referencia](../terceros/publicacion.sha256). También se comparó el archivo comprimido entero byte por byte con el ensayado en Arch.

Después se actualizaron las pruebas, las instrucciones de desarrollo y la preparación del archivo de muestra conjunta. El kit final conserva los mismos insumos de compilación, código ejecutado y dieciséis guías del programa. La comparación cubre una reconstrucción con el mismo constructor. Repetirla en una máquina independiente y cotejar la identidad de quien distribuye los binarios sigue pendiente.

#### Cierres en el invitado Debian

En [un intento con traza externa](../pruebas/evidencia/flatpak-cierre.txt), la interfaz completó la simulación sin escribir en el destino y volvió de la exportación. Al pedir el cierre, el estado devuelto por `waitpid` para el proceso observado fue distinto de cero. El código 81 que figura en el registro es el del banco del invitado. El observador no conservó el estado numérico de la aplicación ni llegó al cotejo externo de las siete copias, la red y los temporales. Ese intento queda **sin validar**.

El observador se modificó para registrar el código de salida, conservar los cotejos independientes tras un cierre anómalo y mantener el rechazo de todo estado distinto de cero. En la [primera repetición](../pruebas/evidencia/flatpak-debian.txt) el proceso devolvió 0. En una [segunda ejecución con las mismas imágenes de arranque](../pruebas/evidencia/flatpak-salida.txt) devolvió **107**. El supervisor utiliza ese código cuando la interfaz no sale correctamente o se corta la comunicación mientras se responde. El registro por sí solo no distingue ambas posibilidades.

En la ejecución que devolvió 107 se comprobaron por separado los siete contenidos, nombres y tiempos de acceso y modificación. El origen permaneció intacto, sin accesos a las dos ramas excluidas ni al documento de control. Hubo cuatro rutas con fallo de análisis visual y ninguna conexión de red observada. El verificador rechazó el cierre. La ejecución con código cero no invalida este resultado.

Para comparar los cierres, se repitió el recorrido completo en dos entornos de ejecución del portable con la misma muestra B y la CPU nativa del laboratorio. Tanto en Arch como en Debian 13, el [observador de cierre](../pruebas/evidencia/cierres.txt) registró estado cero, siete medios verificados, ninguna ruta en carpetas de fallo visual y cero eventos en las exclusiones. Los dos usos de X11 terminaron sin restos en las zonas vigiladas. Estos controles usan el aislamiento del portable. El caso de Flatpak en emulación sigue separado.

#### Instalación local y recorrido de Flatpak

El objetivo era contrastar los paquetes, bloquear cambios de permisos antes del acceso y completar la prueba B con la aplicación de distribución. Se exportaron la base y la aplicación con Flatpak 1.16.6. Se probaron dos instalaciones desechables independientes. Una usó la base empaquetada y la aplicación desde el repositorio local OSTree. La otra instaló sin conexión ambos archivos `.flatpak` de esta entrega. Las dos dieron las mismas referencias y revisiones, metadatos de instalación, rutas, contenidos y permisos de ejecución. Se cotejaron 16 archivos de la base y 964 de la aplicación. Véanse [el despliegue](../pruebas/evidencia/despliegue.txt), [la comparación](../pruebas/evidencia/flatpak-local.txt) y [las sumas de ensayo](../terceros/ensayo.sha256).

Los dos invitados arrancaron con copias verificadas del primer despliegue. Usaron el mismo entorno mínimo de Debian 13 con dos núcleos distintos, CPU emulada con QEMU TCG y pantalla X11 sintética. Carecían de tarjeta de red, carpetas compartidas y portapapeles del anfitrión. Las sondas de ocho funciones de aislamiento denegaron 24 intentos de abrir sockets por invitado. El selector no pudo leer las fotos. El lector de una subcarpeta no pudo leer su carpeta superior. En cada núcleo se rechazaron seis cambios de permisos antes de autorizar ubicaciones. Se ensayaron red, escritura sobre el origen, otra carpeta, persistencia, acceso extra al bus de sesión y una variable de entorno.

| Núcleo | Copias verificadas | Rutas en carpetas de fallo de análisis | Conexiones a pantalla local | Directorios de plataforma al cerrar | Archivos en la carpeta privada de la aplicación |
| --- | ---: | ---: | ---: | ---: | ---: |
| [6.12.122+deb13-amd64](../pruebas/evidencia/flatpak-debian.txt) | 7/7 | 4 | 2 | 8 | 0 |
| [7.3.11-arch1-2](../pruebas/evidencia/flatpak-arch.txt) | 7/7 | 4 | 2 | 8 | 0 |

Se vigiló por separado el inicio ordinario desde la ejecución del lanzador, incluidos los hijos. Todas las conexiones observadas fueron al socket UNIX de la pantalla. No se observaron sockets de red ni escuchas. Se marcó un par de exclusiones. La simulación dejó vacío el destino. Tras la autorización se conservaron los originales y se verificaron los siete nombres, tamaños, sumas SHA-256 y tiempos de acceso y modificación. Las tres copias adicionales quedaron en `Repetidas`. Las ramas excluidas y el documento de control no registraron eventos. No quedaron restos en los temporales del ensayo. La instalación, el catálogo elegido y las copias sí persisten.

La columna de fallos cuenta rutas de salida, incluidas las limitaciones de tiempo de la visión bajo emulación. El recorrido comprueba el tratamiento del fallo y la integridad. Para comprobar la inferencia se usaron los ensayos nativos del portable. Quedan sin validar la inferencia satisfactoria dentro del Flatpak en una CPU física con Landlock y el comportamiento en escritorios completos con la política de cada distribución.

Dos intentos iniciales agotaron la espera de 1.200 segundos del observador de arranque. Se amplió a 3.000 segundos solo la espera externa. Un arranque del invitado Debian se detuvo durante la inicialización de su reloj virtual y se repitió con la misma imagen. Se descartó otro ensayo anterior con reloj por instrucciones que no completó la sesión. Los resultados de la tabla proceden de los recorridos completos. Los tiempos de la emulación no sirven como previsiones de uso.

En el [archivo de descarga conjunta](../pruebas/evidencia/flatpak-conjunto.txt) se comprobaron 63 archivos y 23 directorios. La extracción por separado con los entornos regionales `C` y `C.UTF-8` de Arch reprodujo ambos paquetes y la muestra, con sus nombres y fechas, sin archivos con permiso de ejecución en el árbol extraído. La instalación de los paquetes es un paso voluntario adicional.

#### Búsqueda con el portable de Arch extraído

Con [X11](../pruebas/evidencia/buscar-arch-x11.txt) y [Xwayland](../pruebas/evidencia/buscar-arch-xwayland.txt) se verificaron y extrajeron de nuevo el portable y la muestra en Arch. El ejecutable de distribución no lleva órdenes de ensayo. El observador externo manejó cada interfaz con una pantalla de laboratorio. Seleccionó la carpeta de la prueba B, marcó dos exclusiones, comprobó sus dos casillas y confirmó la búsqueda. Se esperaban dos consultas por sesión, en total cuatro, sin abrir las ramas excluidas ni crear bases o copias. Se verificó el recuento al incluir también las coincidencias débiles. Esta comprobación mide disponibilidad y privacidad. El acierto del orden se mide por separado.

En ambos entornos se completaron las consultas «playa» y «perro» sin cambiar de origen. Se observaron cinco fotos, dos vídeos y siete tarjetas ocultas en cada una. El titular de las selecciones X11 no cambió. Cero eventos en las exclusiones, catálogo y destino. Se conservaron todos los bytes y atributos vigilados. La única comunicación observada por conexión usó la pantalla local UNIX. Sin archivos nuevos en la carpeta personal, los temporales y la memoria compartida vigilados. Ambos procesos terminaron con código cero.

El primer intento del observador usó la altura de un botón de la biblioteca en la pantalla de búsqueda. Se detuvo antes de confirmar el perfil. Se corrigió el observador para esperar primero las filas seleccionadas y después las casillas efectivamente marcadas. Un lector externo de pantalla comprobó los rótulos del ejemplo sintético. No se modificó el ejecutable.

#### Qué cambió en las pruebas gráficas

La máquina de construcción estaba compartida por varias pruebas. El observador del caso C agotó su espera de 180 segundos y una comprobación gráfica usó un temporizador mientras Qt seguía procesando eventos previos. En Xwayland también se llegó a medir una ventana durante su apertura. En el menú, el punto de pulsación correspondía a una distribución anterior. Estos intentos quedaron sin resultado válido.

El banco de pruebas pasó a esperar hasta 480 segundos en el caso C. Ahora comprueba que el diálogo solicitado esté abierto y que la geometría se haya estabilizado antes de pulsar los controles. Se amplió la espera de la demostración, se corrigieron las coordenadas del banco y se repitieron los recorridos. Se conservaron los límites de la aplicación y las comprobaciones del contenido, los atributos y las ramas excluidas. Los registros `alcance.txt`, `recorrido.txt`, `recorrido-en.txt`, `arch-menu.txt`, `arch-x11.txt` y `arch-xwayland.txt` recogen las repeticiones.

### Revisión del código y de los paquetes de texto

En `git-local.txt` se esperaban rechazos incluso con un último commit correcto si la revisión precedente incluía un archivo no autorizado, una credencial sintética, una ruta privada o un modo prohibido. Se rechazaron 14 casos y tres controles válidos pasaron en un repositorio efímero sin conexión remota. Solo se admiten ocho firmas binarias fijadas de antemano. En `kit-local.txt` se probaron 26 rechazos con nombres, listas, enlaces y contenidos ficticios. El directorio de revisión válido contenía los cuatro textos autorizados y sus sumas sin permisos de ejecución. Estos controles no sustituyen una revisión manual de los cambios ni acreditan la visibilidad de un repositorio remoto.

## A, B y C · Integridad y exclusiones

| Caso | Esperado | Observado | Evidencia |
|---|---|---|---|
| A · Protección | Filtro de escritura y raíz de lectura verificados antes del recorrido. Ningún trabajador modifica el árbol | Lector de solo lectura y barreras comprobados. Los intentos de escritura fallaron en las sondas de trabajador, incluso sobre descriptores entregados | `primer_muro.txt`, `test_muros.txt`, `aislamiento.txt`, `gui.txt`, `aceleracion.txt` |
| A · Interrupciones | Mismas rutas, contenido y atributos tras pausar, cancelar, matar al supervisor y reanudar | 1.234 entradas en el árbol inicial. Siete cotejos íntegros por un verificador exterior al proceso. El segundo escritor y la clave errónea se rechazaron | `alcance.txt`, `cortes.txt`, `metadatos.txt` |
| B · Recuento | De ocho medios iniciales, incluir siete, obtener cuatro principales y tres adicionales. Copiar siete y conservar los ocho | Siete rutas incluidas, cuatro contenidos, tres adicionales y siete verificaciones. La edición se mantiene independiente. Sin apertura de la cuarta copia del JPEG en la rama excluida. Ambos MOV idénticos permanecen en la colección | `recuento.txt`, `apertura.txt`, `arch-x11.txt`, `arch-xwayland.txt` |
| C · Alcance | Excluir tres raíces en una operación, incluir la rama de nombre parecido, conservar las exclusiones tras reiniciar y sustituir un representante excluido | Cero eventos en las raíces y descendientes vigilados con inotify. La rama permitida se incluyó. Se comprobaron la reanudación, la revisión por cambio de identidad y el nuevo representante. Tres salidas de medios verificadas | `alcance.txt`, `recuento.txt`, `test_fallos.txt` |

En el ensayo de detención el criterio exigía que terminasen los lectores activos antes de dar por cancelado el trabajo. Se lanzó el análisis de dos vídeos distintos. Los dos decodificadores estaban activos al pedir la cancelación y habían terminado cuando se confirmó. Tras excluir la rama y reanudar, se observaron cero lecturas en ella y ningún medio visible. La prueba gráfica también comprobó que al cambiar de perfil se retiran los resultados, filtros, rutas y miniaturas de la sesión anterior. Evidencia en `detencion.txt` y `gui.txt`.

El verificador registra su propia referencia del material sintético antes de instalar los vigilantes, los retira al terminar la ejecución y vuelve a comprobar los datos sin actualizar la hora de acceso. La aplicación puede comprobar la **identidad de la raíz** de una exclusión. Inotify vigila aperturas, lecturas y modificaciones de los objetos observados. Una consulta de atributos mediante `stat` no genera por sí misma un evento de lectura. Se complementa el control con la comprobación de rutas y la denegación del lector a cualquier descendiente excluido. Para las rutas vetadas no se informa de un recuento obtenido entrando en ellas.

### Verificar las siete copias de la muestra

Usa solo `1 Recuento` de la muestra artificial. Excluye `Lote` y `Reserva` y conserva `Lote adicional`. Si has autorizado todas las copias de prueba, incluidas las protegidas, puedes comprobar el resultado sin entregar ningún dato a otra persona.

1. Busca los siete nombres en la carpeta nueva de la exportación. Hay cuatro copias principales y tres adicionales en `Repetidas`. Las siete suman **251.920 bytes** de contenido. Deja aparte el manifiesto. El nombre `ü 3` lleva un espacio y no tiene extensión.
2. En las propiedades de cada copia, consulta el tamaño exacto en bytes. Si tu gestor de archivos ofrece SHA-256 local, compara el valor completo con su fila. Como alternativa, abre una terminal en la carpeta que contiene la copia y usa `sha256sum -- 'ü 3'` para ese nombre. Los tres archivos de la primera fila coinciden entre sí y los dos de la segunda también.
3. En una comparación de bytes, `cmp` de GNU diffutils devuelve estado 0 para dos archivos iguales. Ni el tamaño ni las sumas acreditan por sí solos que se hayan leído únicamente los directorios permitidos. El control de accesos es otra prueba. Si algo difiere, conserva la muestra y el resultado y detén el ensayo.

| Archivos en la exportación de prueba | Bytes por archivo | SHA-256 por archivo |
| --- | ---: | --- |
| `a.jpeg`, `z.JpG`, `ü 3` | 13185 | `f5ffaf1a92afbdf82518156ac342f75871e675874d37e5acd0e4ff7392081395` |
| `a.mov`, `b.mov` | 97454 | `dfab0277457657cede3c5859304918e95127fb538ccf490d3d66216b67dc8655` |
| `edicion.png` | 13760 | `431a73319510f7be6e09bd95a0facc5661299e864247d1bae806613955110c67` |
| `sol.png` | 3697 | `deb48fad8bc0235f3a924d19db3068809815ec02bb4e962a56b4c7fa0b0404a0` |

`oculta.JPG` tiene los mismos bytes que las tres primeras copias. Debe permanecer en la rama excluida y no aparecer como copia. `origen/notas.txt` tampoco forma parte de la exportación. En el origen siguen existiendo los ocho medios y el documento. Los tamaños de la tabla son lógicos. El espacio ocupado en disco puede ser mayor.

### Cambios de carpeta con la aplicación abierta

Los diez controles de `exclusiones.txt` debían bloquear el acceso ante cambios de identidad. Tres pruebas sustituyeron una raíz entre la selección y el inicio, en búsqueda directa, catálogo y paso del catálogo a búsqueda. En las otras siete se cambió el propio origen mientras se navegaba, o se movió una exclusión después de indexar y antes de enviar otra frase, ver otra muestra de un vídeo, abrir una imagen, consultar sus detalles, simular la salida o confirmar un plan de copia. Se bloquearon los diez intentos. No hubo actividad en las ramas vigiladas ni copias nuevas. En la búsqueda, los permisos de la página anterior quedaron revocados. Un ensayo inicial de cambio de exclusión detectó un cierre tardío de una foto permitida (`IN_CLOSE_NOWRITE`). El motor esperaba el mensaje final del lector, pero podía contestar antes de que este saliera. Se reprodujo retrasando el cierre en dos casos. Ahora el motor recoge el estado de salida antes de responder, descarta el resultado si falla el proceso y pasa ambas pruebas con la demora forzada. En `selector.txt` se simularon respuestas tardías en los dos idiomas. Tras revocarse un permiso, el visor, la página temporal y la comparación descartaron las imágenes. En `test_fallos.txt` se comprobó además que una comprobación estructural de la raíz vetada no permitió llegar a un hijo de control inexistente.

El selector se ensayó en dos idiomas con 2.013 carpetas hermanas, una lista paginada, selección de teclado, errores de rutas e identidades conflictivas. Se rechazaron 28 entradas inválidas y se comprobaron dos límites. Abrir o editar el campo sin solicitar el listado generó cero consultas. Evidencia en `selector.txt`.

## D y J · Aislamiento

| Caso | Esperado | Observado | Evidencia |
|---|---|---|---|
| D · Inicio y modelos | Detener el acceso si faltan barreras. Informar de los modelos ausentes, verificar la importación local y rechazar un núcleo manipulado | Con espacios de nombres deliberadamente denegados, cero eventos de acceso al origen. Funcionaron los casos sin modelos y de importación. Cinco rechazos previos a Python con salida 105 para modificaciones, permisos o enlaces en el núcleo | `aislamiento.txt` |
| D · Verificación previa de tipos | Rechazar entradas anómalas sin abrir su contenido | Dos tuberías en lugar de un módulo o del inventario y un montaje local superpuesto dieron tres salidas 105 antes del intérprete. La traza de los ficheros especiales solo mostró aperturas `O_PATH` y el cruce se rechazó con `EXDEV`. Tres invocaciones directas de la segunda etapa terminaron con código 108 antes de abrir la biblioteca de Python o el guion de control | `precarga.txt` |
| D · Estructura del catálogo | Abrir de nuevo una base cifrada correcta y abstenerse de crear o sustituir archivos ante colisiones o estructuras ajenas | Catorce rechazos sin acceso al origen ni alteración de los contenidos. Se incluyeron archivo vacío, diario aislado, formato ajeno, cabecera parcial o inválida, enlaces, tubería, permisos, vista, disparador, tabla adicional e índice ausente. Reapertura correcta del catálogo válido | `catalogo.txt` |
| D · Interfaz sin aislamiento | Detener la entrada a la colección si se rechaza la creación de espacios de nombres | En el ejecutable ordinario solo se mostró el aviso «Acceso bloqueado». Origen vigilado íntegramente con cero eventos. Catálogo y destino sin entradas. El control de captura y la inspección visual confirmaron que el aviso estaba escrito y se podía cerrar | `arch-bloqueo.txt` |
| D · Motor sin respuesta | No declarar una predicción si el control numérico no responde | Se simuló un proceso de validación que no respondía durante 150 segundos. El temporizador real lo detuvo antes. Una imagen intacta y protegida, una pendiente, cero copias y cierre limpio | `demora.txt` |
| D · Memoria | Impedir que el OCR se use con intercambio a disco o cuando cambia la protección | Doce comprobaciones simuladas. El cambio se detectó antes de la primera foto y el respaldo de zram en disco desactivó OCR | `aislamiento.txt` |
| J · Uso normal | Cero intentos de red y de escucha, incluso con dispositivos visibles | En el laboratorio se habilitaron el bucle local y un par de interfaces virtuales en un espacio sin ruta exterior. La traza del recorrido de selección, carga, OCR, búsqueda, vídeo, error, copias, informe, menú y cierre registró cero sockets con nombre, conexiones o escuchas. Se usaron pares UNIX anónimos | `aislamiento.txt` |
| J · Denegación activa | El sistema debe bloquear los intentos expresos con las mismas políticas | Quince puntos de control en el flujo del motor, incluida la validación de CLIP. Por sonda se rechazaron siete combinaciones de familia y tipo, pares de datagramas y secuenciados, enlace, escucha, conexión y escritura al original. Se denegaron también un control de dispositivo no permitido y cuatro números de llamada al sistema externos al conjunto admitido. Sondas adicionales en Qt, el catálogo en RAM y el trabajador Vulkan | `aislamiento.txt`, `gui.txt`, `memoria.txt`, `aceleracion.txt` |
| J · Rutas remotas | Rechazo previo al recorrido de un sistema de archivos inseguro | Tablas de montaje sintéticas con tipos remotos, autofs y FUSE rechazadas. También se ensayaron alias de montaje locales y sustituciones. Conexión a un NAS real y montaje de un recurso remoto real · **No ejecutada** | `test_fallos.txt` |
| D y J · Sesión gráfica | Iniciar desde una ruta con espacios, analizar y exportar sin red, sin escribir en el origen y sin restos temporales | En las pruebas externas X11 y Xwayland se permite el canal UNIX local de pantalla. Se observaron cero usos de IPv4, IPv6, sockets de paquetes, Netlink, escucha y aceptación. Cierre limpio y ninguna creación observada en el directorio personal sintético | `arch-x11.txt`, `arch-xwayland.txt`, `wayland-firmas.txt` |

### Cierre de la interfaz y del canal local

Se esperaba cerrar todos los procesos y devolver 107 ante la pérdida de la interfaz, sin alterar el origen ni producir una base o una copia. En uno de los ensayos, el supervisor intentó responder cuando la ventana ya se había cerrado. Ejecutó la limpieza, pero devolvió 1. Se corrigió el tratamiento de la interrupción durante el envío y se añadió una prueba que obliga a tomar esa rama. En `gui-fallo.txt` y `gui-rotura.txt` ambos cierres devolvieron 107. El verificador contrastó primero el origen y los dos directorios vacíos. El segundo ensayo confirmó explícitamente la interrupción de la respuesta.

El control `canal.txt` envió mensajes truncados y datos no válidos por pares UNIX anónimos en un espacio de red aislado. En la primera versión del control, un mensaje incompleto podía dejar un descriptor abierto. Se amplió la protección al periodo anterior a la validación de la cabecera y a todos los descriptores entregados. También se rechazan claves repetidas y valores numéricos no finitos. Se repitieron 20 casos 16 veces. Los 320 mensajes se rechazaron y el número de descriptores volvió al valor inicial. Tras este control también funcionaron un mensaje permitido con datos Unicode, un descriptor no heredable y una cabecera enviada por partes.

### Sesión sin guardar

Se esperaba que **Solo en memoria** dejara intacta toda la carpeta de la prueba, incluidas las carpetas vacías de catálogo y destino. Se contrastaron atributos y contenido del árbol antes y después de un cierre ordinario, de matar al supervisor y de reiniciar. Se observaron dos rutas y un solo contenido, marcas descartadas, dos sondas del catálogo en RAM con denegación de escritura y red, rechazo de menú y exportación y ningún cambio en los archivos. La traza de todo el árbol de procesos registró cero aperturas de escritura persistente y cero modificaciones de archivos o directorios. Solo se admitieron el dispositivo nulo y la configuración inicial del espacio de usuario. Con intercambio persistente simulado se rechazó la sesión. Al superar 5.000 entradas el inventario se detuvo sin abrir los medios. En la prueba Qt se verificaron los controles desactivados, el recuento B y el cambio de origen sin residuos. Evidencias en `memoria.txt` y `gui-ram.txt`. Agotamiento físico de RAM y hibernación · **No ejecutada**.

Durante el ejercicio de corrección por lotes, una primera versión de la prueba de cierre enumeró el destino vacío con `iterdir()` antes de comparar sus atributos. Se reprodujo por separado el cambio de la fecha de acceso del propio directorio en tmpfs y en el directorio temporal del constructor. La comprobación externa utiliza ahora un descriptor con `O_NOATIME`, incluso en los directorios vacíos. Conserva la comparación completa de los atributos.

También se hizo el recorrido en memoria con el ejecutable ordinario de prueba y una pantalla X11 local. La interfaz mostró siete rutas, cuatro contenidos y tres copias adicionales. Se comprobó que no se abrían el catálogo ni el destino. Una ventana de control del servidor sintético conservó la titularidad de las selecciones `PRIMARY` y `CLIPBOARD` de X11 al seleccionar por teclado, arrastrar dentro del campo de origen e intentar copiar. No se pidieron los datos de las selecciones. Al cerrar, el árbol conservó sus atributos y bytes, y no quedaron archivos de aplicación en los temporales, el directorio de usuario ni la memoria compartida del ensayo. Se repitió el recorrido en Xwayland y se obtuvieron las mismas condiciones de cierre y titularidad. Evidencias en `arch-ram.txt` y `arch-ram-xwayland.txt`.

En el primer control de denegación del entorno aislado se comprobó que la colección seguía cerrada pero la ventana se pintaba sin letras. Se corrigió la localización de las fuentes, se fijó por descriptor la autoridad local de pantalla del aviso y se añadió una comprobación de visibilidad del texto. No existe ninguna acción de acceso sin aislamiento.

Dos inicios de la máquina emulada fallaron en la inicialización del reloj y el IO-APIC del núcleo invitado, uno al repetir el ensayo de recuperación de ext4. Los fragmentos iniciales están en `arch-reloj.txt`. El fallo no acredita ni refuta la conservación de los datos. Se repitieron ambos ejercicios desde imágenes de laboratorio verificadas, con las capas de cambios separadas y sin modificar los requisitos de la aplicación.

En una repetición sin modelos y con la emulación configurada con prioridad reducida (`nice` 4), coincidieron varios bancos intensivos. El invitado llegó a X11 pero no observó ninguna ventana de PenguinFrameSorter en los 900 segundos permitidos para la primera aparición. El intento falló y terminó con código 118 del supervisor del invitado. `arch-espera.txt` conserva el inicio, el límite alcanzado y el desenlace sin el detalle de la pila. Ese intento no verifica la clasificación ni las copias. Se conserva aunque otro arranque termine bien.

En el ensayo de la máquina virtual sin modelos se esperaba conservar todos los medios y señalar el fallo de análisis. El lanzador sin instrumentar se abrió en un invitado con kernel Linux 7.3.11-arch1-2, glibc 2.44, X11 sintético y usuario 1000. Se había omitido exclusivamente la carpeta externa de pesos. Se comunicaron cuatro fallos de análisis, las siete copias se exportaron bajo la rama privada tras autorizarla, tres como adicionales. Se comprobaron nombre, tamaño, SHA-256, acceso y modificación. Ni el documento ni las ramas excluidas registraron eventos. Sin residuos en los temporales del invitado ni cambios en las dos imágenes de disco después de descartar la capa de ensayo. Evidencia en `arch-sin-modelos.txt`.

Con la distribución completa en el mismo tipo de máquina virtual se esperaba que la validación del motor terminase o pasase de forma segura al estado inactivo. En los primeros ensayos el cálculo de control no concluyó en el plazo del observador bajo emulación de CPU. Se aisló la comprobación en un proceso acotado y se repitió. Se alcanzó el límite para la visión y la interfaz permitió completar el caso B, con cuatro contenidos en fallo de análisis, protección privada y siete medios verificados. Las ramas excluidas y el documento registraron cero eventos. Se verificaron también la salida y las imágenes de disco. Evidencia en `arch-vm.txt`. Esta prueba demuestra la gestión del fallo en ese entorno. La inferencia satisfactoria en ese invitado con CPU emulada sigue pendiente.

En la prueba de Xwayland se utilizó Weston 14.0.2 con Pixman y Xwayland 24.1.6 en una ventana raíz de 1.440 × 900. Se contrastaron los cuatro paquetes de prueba con el índice firmado. En ambas pruebas se completó el caso B, desde la selección hasta la comprobación de las siete copias, y se cotejaron al final el directorio personal sintético, los temporales y la memoria compartida. Este resultado no cubre los entornos gráficos con ventanas independientes de KDE o GNOME.

El recorrido adicional en las raíces mínimas de Debian 13 y Ubuntu 24.04 esperaba siete exportaciones verificadas por entorno y ningún acceso de red. En un ensayo previo con Debian se observaron dos intentos de consultar el socket local de `nscd` antes de abrir Qt. Se limitó la resolución de glibc a las tablas locales del proceso. Tras la corrección se observaron solo las aperturas del canal de pantalla local, sin uso de la red. Con las bibliotecas de ejecución de ambas distribuciones se verificaron los siete medios y permanecieron intactos el origen y las exclusiones. En el directorio de usuario, los temporales y la memoria compartida del ensayo quedaron cero archivos de la aplicación. Evidencias en `debian-x11.txt` y `ubuntu-x11.txt`. Arranque desde una instalación completa de cada distribución y validación de su política de escritorio · **No ejecutada**.

Las comprobaciones de red observan llamadas al sistema de los procesos y sus descendientes. Se comprueba el rechazo de los intentos controlados por separado. El ensayo no certifica el comportamiento de otros clientes gráficos, del servidor de pantalla, del escritorio, de los controladores ni de otros servicios del sistema.

## E y F · Formatos e incidentes de copia

| Caso | Esperado | Observado | Evidencia |
|---|---|---|---|
| E · Archivo mixto | Inventariar las entradas, conservar las variantes y señalar lo no interpretable o inaccesible sin perder el lote | 53 entradas, 41 rutas de medios, 37 principales, 4 adicionales y 5 auxiliares. Dos variantes de Live Photo con imagen idéntica y vídeo distinto, una Motion Photo y parejas con DNG. Tres fallos de lectura visual previstos por datos dañados o falsos. 46 copias con nombre y SHA-256 cotejados por fuera de la aplicación. Siete pendientes y estado **Incompleto** | `matriz.txt`, `FORMATOS.md` |
| E · Imagen y vídeo | Diferenciar firma y extensión, respetar el contenido, orientar la vista y conservar vídeo HDR | Se probaron extensiones erróneas o ausentes, Unicode, formatos y códecs de la matriz. Ocho controles de fechas y zona. Dos cartas de seis grises con PQ y HLG dieron valores ordenados en SDR, con giro visual de 90° y originales intactos | `matriz.txt`, `color.txt` |
| E e I · Archivos de cámara y controles de metadatos | Conservar todos los ejemplos, incluso los que no permitan extraer una imagen. Verificar los campos disponibles por otra vía | 24/24 rutas protegidas y copiadas. 21 contenidos y tres repeticiones. Cinco cotejos de EXIF sin diferencias. Ocho contenidos sin análisis y nueve rutas sin metadatos interpretables | `camaras.txt` |
| E e I · Ejemplos de proyectos externos | Leer archivos de referencia de paquetes verificados sin depender de la extensión, distinguir repeticiones e identificar cambios de contenido o tiempos | 15/15 vistas leídas y copias íntegras. Dos HEIC, un AVIF, cinco JPEG, dos WebP y cinco PNG. Cero provisionales. Los tres archivos repetidos conservaron tiempos propios | `ejemplos.txt` |
| E · Secuencias temporales | Identificar las animaciones incluso con una cabecera larga, buscar instantes distintos, mantener marcadores privados y copiar sin recodificación | Seis archivos privados, 23 instantes cotejados y seis nombres, hashes y contenidos completos conservados. GIF, APNG, WebP y JPEG XL de cuatro posiciones desiguales dieron tiempos de 0, 0,1, 0,4 y 1,2 s. Incluye PNG sin extensión con el bloque de animación después de los 8 KiB y una secuencia AVIF de 1,5 s. Se rechazó pedir vistas sin autorización, que es el origen de los códigos de fallo del banco | `animaciones.txt` |
| E e I · RAW y vídeo antiguo | Decodificar un RAW completo, leer vídeo de tres códecs anteriores y mantener las repeticiones | LibRaw reveló el CR2 de 3.596 × 2.360. Se comprobaron tres AVI con FFV1, Cinepak y MSMPEG4v3. Al incluir dos repeticiones se verificaron seis nombres, tamaños, contenidos, SHA-256 y tiempos de acceso y modificación en nanosegundos | `movimiento.txt` |
| F · Incidencias | Frenar operaciones afectadas. No sobrescribir ni presentar como verificada una copia corrupta | Dieciséis pruebas superadas. Se llenó un tmpfs limitado, se inyectaron desconexión y corrupción, se modificó el origen sintético desde el verificador y se provocaron colisiones previas y tardías, cambios de directorio, enlaces y solapamientos | `test_fallos.txt` |
| F · Terminación brusca | Volver a verificar, conservar resultados previos y señalar provisionales | Se mató al supervisor después de una verificación, durante una escritura provisional y después de publicar. Se alcanzaron 4/4 salidas verificadas en cada idioma sin alterar las anteriores. Quedó un provisional identificado y excluido del cómputo de copias válidas. Se rechazó reutilizar la autorización o reanudar el plan con nombres en otro idioma | `cortes.txt`, `cortes-en.txt` |
| F · Interrupción del invitado | Revalidar la primera salida completa, reconocer como incompleta la segunda y no cambiar archivos anteriores tras una interrupción de la máquina | Dos arranques de Arch con disco virtual ext4. Dos salidas íntegras, una revalidada y una nueva. Un provisional conservado y un archivo ajeno intacto | `corte-vm.txt` |
| F · Material pendiente | Conservar el auxiliar inequívoco, registrar el dudoso y respetar las copias anteriores | En el caso de 105 imágenes se verificaron 106 rutas con un JSON asociado. Se señaló un segundo JSON ambiguo sin abrirlo. Se detectó el cambio posterior de una fuente y se reutilizaron 104 análisis | `diversidad.txt` |

En `ejemplos.txt` se emplearon doce ejemplos de los paquetes fuente de libheif 1.23.7, Pillow 11.1.0 y ONNX Runtime 1.21.0 incluidos en el complemento de fuentes. Se crearon tres copias con fechas y nombres diferentes. Se usaron también extensiones incorrectas y una ruta sin extensión. Hubo 12 grupos, 3 copias adicionales, 0 pendientes y 15/15 verificaciones externas por nombre, bytes, SHA-256, acceso y modificación con precisión de nanosegundos. Un recuento independiente de la estructura del HEIC encontró dos imágenes principales y dos miniaturas. Tanto el archivo disfrazado de vídeo como la copia HEIF exigieron permiso para la vista, quedaron fuera de la simulación sin autorización y se verificaron en la rama privada al autorizarlas. La prueba comprueba la lectura de la vista principal y la copia del archivo íntegro. No mide la calidad de las predicciones, todas las imágenes de un contenedor ni la fidelidad del color.

**Muestras de Exiv2 y ExifTool.** El ensayo `camaras.txt` usa ejemplos de dos paquetes fuente de Debian verificados por tamaño, suma e índice firmado. Entre once rutas ordinarias se obtuvieron cinco vistas HEIC, tres AVIF, dos MOV y una MP4. Una vista HEIC era parcial. Otras trece rutas procedían de materiales breves de prueba de metadatos. Se pudieron mostrar dos DNG, una NEF y una RW2. Falló el análisis de dos CR2 idénticos y de una entrada por cada uno de los tipos CR3, RAF, MRW, RAW genérico, QuickTime, HEIC y MTS. Las 24 vistas quedaron bloqueadas hasta autorización. La simulación sin permiso las excluyó. La copia autorizada se verificó por nombre, contenido, SHA-256, acceso y modificación en nanosegundos.

El verificador recorrió los directorios TIFF de cuatro ejemplos con EXIF, sin utilizar el lector del programa. Los cinco cotejos, incluida una ruta duplicada, coincidieron en la fecha disponible con sus fracciones y zona cuando constaban, orientación, modelo o fabricante y presencia del campo GPS. No se compararon coordenadas decodificadas en este lote. Dos referencias tenían un nombre de modelo de la misma familia de teléfonos. El dato no demuestra la procedencia. No se conservaron las imágenes ni los valores de esos campos en los resultados. Es una prueba de lectura y conservación, sin medición de precisión semántica.

El banco `corte-vm.txt` utilizó el lector y el exportador del portable, sin el clasificador ni la interfaz. El verificador guardó un comprobante sintético para revalidar el primer archivo. Se interrumpió el proceso QEMU sin apagado ordenado tras sincronizar esa primera copia y escribir 1.048.576 bytes de la segunda. Se comprobó el bit de recuperación del superbloque ext4 antes de volver a arrancar. La escritura diferida dejó un provisional de cero bytes. Tras la recuperación, la segunda copia se creó por completo. Las dos salidas se compararon con las dos fuentes por nombre, contenido total, SHA-256, acceso y modificación. La primera conservó su identidad. La reanudación normal desde el catálogo se ensaya aparte en `cortes.txt`.

Desconexión eléctrica de un disco físico, corte de corriente y comprobación con material auténtico de teléfonos recientes o cámaras RAW · **No ejecutada**. Las pruebas de nombres y contenidos difíciles emplean solo archivos construidos para estos casos.

En `rafagas.txt` se esperaba distinguir una posible ráfaga de una repetición exacta y de una escena posterior. Se usaron tres imágenes distintas, con distancias visuales de 11, 9 y 20 bits entre sus parejas. Se propusieron juntas las dos tomas separadas por poco más de un segundo, a ambos lados de medianoche. Una tercera, a diez segundos, quedó fuera. Se aplicó y deshizo la marca de ambas. Al proteger manualmente una, dejó de mostrarse el grupo y se actualizó el recuento de imágenes públicas. La copia de una carpeta excluida no produjo eventos.

### Pruebas de colecciones de distintas épocas

En `historico.txt` se esperaba conservar **todas** las rutas incluidas, reconocer los contenidos aptos con independencia de su nombre y aislar una imagen que excedía el límite. Doce imágenes y diez vídeos diferentes se generaron en laboratorio con años simulados de 2009 a 2026. Se añadió una repetida y se vigiló por separado una rama excluida. La generación de HEVC 4K superó el plazo inicial del generador de pruebas. Para repetir la preparación se amplió únicamente su plazo. Se corrigió asimismo la expectativa del control negativo para exigir el único caso sin análisis previsto.

| Entrada sintética | Observación |
|---|---|
| Fotos desde 128 × 96 hasta un JPEG de 12.000 × 9.000, recorte de 256 × 5.120 y panorama de 12.000 × 768 | 11 contenidos analizados |
| JPEG de 12.100 × 10.020, por encima del límite de 120 millones de píxeles | Análisis bloqueado, conservado como incidencia |
| 3GP con H.263 de 176 × 144, MPEG-4, AVI con MJPEG, WebM con VP9, MP4 y MOV con H.264 o HEVC, incluidos horizontal y vertical 4K | 10 vídeos analizados con 4 fotogramas de muestra por vídeo |
| Rutas, grupos, integridad y alcance | 23 rutas, 22 principales, una adicional, 23 copias con nombre, tamaño, SHA-256, acceso y modificación verificados externamente. Cero eventos en la rama excluida |

En este ensayo se aplicó una etiqueta manual de Videojuegos para comprobar dónde se escribirían las copias protegidas al autorizar sus temas. El recuento 21 de 22 mide procesamiento, no acierto temático. Tampoco sustituye a una captura real en un teléfono.

### Cambios del origen y carpetas por tema

- En `vigencia.txt` se esperaba invalidar una simulación si aparecía un auxiliar entre la simulación y la confirmación, o si un proceso externo cambiaba un contenido y conservaba tamaño y fecha de modificación. En los dos casos se rechazó la orden sin crear salidas. Se repitió el análisis y se cotejaron dos medios y un auxiliar. Permanecieron intactos el fichero ajeno del destino y la exclusión vigilada.
- En `temas.txt` se exigió conservar dos temas simultáneos, elegir el principal, deshacer la elección y verificar su persistencia al reiniciar. Se obtuvieron dos copias idénticas a los originales. El vídeo se mantuvo en la rama privada y el manifiesto retuvo ambas etiquetas. Los recorridos de interfaz `recorrido.txt` y `recorrido-en.txt` comprobaron 30 de 30 salidas en cada idioma, sin subcarpetas de fecha y con las repeticiones en su rama.

## G · Clasificación y revisión

### Cómo interpretar las cifras

**La exactitud de una colección personal sigue sin medirse.** En estos ensayos, una etiqueta se considera acierto automático solo si se aceptó y coincide con la referencia. Una sugerencia pendiente cuenta como omisión si la imagen sí muestra el tema. El número de dudas incluye sugerencias correctas e incorrectas. Las categorías pueden superponerse, así que las filas no se suman.

- **VP** indica aciertos automáticos. **FP** cuenta etiquetas aceptadas incorrectamente. **FN** cuenta ejemplos positivos sin etiqueta automática.
- **Precisión** divide los aciertos entre las etiquetas aceptadas. **Exhaustividad** divide los aciertos entre los positivos reales. Un guion indica que falta denominador.
- **Positivas en duda** mide cuántas omisiones aparecen al filtrar por sugerencias del tema. **Fuera del filtro** cuenta las omisiones que tampoco aparecen ahí. El porcentaje de dudas usa todas las entradas de la fila. El buscador que compara texto e imagen directamente se [evalúa por separado](BUSCAR.md#qué-encontró-la-búsqueda-directa).

### Buscar partidas de videojuegos

Se usaron consultas en español, sin OCR ni reconocimiento de personas. El orden, la lista de coincidencias cercanas y las etiquetas de biblioteca son tres mediciones diferentes. Para la consulta genérica «videojuegos», se evaluó el efecto de combinar descripciones visuales de partidas y reducir el peso de equipos físicos e interfaces. El ajuste usó únicamente material de desarrollo. Las consultas más largas, por ejemplo «mando de videojuegos», conservan el significado de la frase completa. El cambio no altera el etiquetado automático.

- En las [mismas 81 imágenes](../pruebas/evidencia/buscar-equipos.txt), el buscador pasó de [0/4](../pruebas/evidencia/buscar-equipos-previo.txt) a **3/4** aciertos. Hubo dos falsos positivos en ambas ejecuciones. La precisión media de recuperación pasó de 0,0966 a 0,8750. Las otras dos consultas conservaron los mismos recuentos. Este lote permitió observar el fallo inicial.
- Para un segundo ensayo se fijaron [60 ejemplos de Debian](../terceros/juegos.tsv) de [60 paquetes fuente distintos](../terceros/juegos-debian.tsv), con 20 juegos y diez aplicaciones por grupo de ajuste o reserva. A los 30 de reserva se añadieron 28 fotos de aparatos y doce controles de fauna ya empleados en el ensayo anterior. Se obtuvieron [16 aciertos entre 17 coincidencias](../pruebas/evidencia/buscar-juegos.txt), cuatro omisiones y una precisión media de recuperación de 0,9161. La precisión de la lista fue 94,1 % y la exhaustividad 80,0 %. Las dos muestras comparten 40 controles. No se combinan sus resultados.

La [tabla de búsqueda](BUSCAR.md#qué-encontró-la-búsqueda-directa) incluye también los ensayos con fotos y con vídeos de prueba. Pueden surgir errores con partidas filmadas en monitores, pantallas antiguas, interfaces desconocidas o escenas que no aparecen en los fotogramas elegidos.

### Búsqueda y etiquetas sobre las mismas 70 imágenes

Repetimos la [búsqueda](../pruebas/evidencia/buscar-juegos.txt) y contrastamos sus resultados con la [clasificación](../pruebas/evidencia/juegos.txt). El verificador carga en el mismo orden las mismas fuentes identificadas por SHA-256. Los 20 juegos son también capturas de pantalla. Una de las 28 fotos de aparatos tiene una estructura de varias imágenes que solo se leyó parcialmente. Se protegió y permaneció en el denominador. Los recuentos de esas 28 fotos coinciden con los del lote de 81.

Las dos columnas de búsqueda corresponden a la lista de coincidencias cercanas. Las dos de etiquetado cuentan solo decisiones automáticas. «Positivas en duda» indica cuántas sugerencias pendientes se acertarían al revisarlas correctamente.

| Tema | Aciertos de búsqueda | FP de búsqueda | Aciertos automáticos | FP automáticos | Positivas en duda | Dudas totales |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Capturas | 29/30 | 6 | 28/30 | 0 | 2 | 3 |
| Equipos | 20/28 | 1 | 21/28 | 0 | 7 | 10 |
| Juegos | 16/20 | 1 | 13/20 | 2 | 3 | 12 |

Para juegos quedaron 4 de los 20 ejemplos fuera del filtro de biblioteca incluso incluyendo dudas. Al ampliar la lista del buscador se pueden revisar las 70 imágenes ordenadas por parecido. Esta posibilidad no cambia el recuento de coincidencias cercanas. El siguiente desglose corresponde solo a las etiquetas automáticas y su cola de revisión.

| Lote | Tema | VP | FP | FN | Precisión | Exhaustividad | Dudas | Dudas % | Positivas en duda | Fuera del filtro |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| juegos · 70 | Capturas | 28 | 0 | 2 | 100 % | 93,3 % | 3 | 4,3 % | 2 | 0 |
| juegos · 70 | Equipos | 21 | 0 | 7 | 100 % | 75 % | 10 | 14,3 % | 7 | 0 |
| juegos · 70 | Juegos | 13 | 2 | 7 | 86,7 % | 65 % | 12 | 17,1 % | 3 | 4 |

### Tamaño y compresión en la búsqueda y la biblioteca

Al reducir el lado mayor de 320 a 128 píxeles en PNG, el buscador perdió cinco de las veinte capturas de juegos que se esperaban. El etiquetado automático pasó de 13 a 9 aciertos sobre 20. Conviene conservar las imágenes a su resolución original y revisar las dudas. Las imágenes pequeñas pueden aparecer en posiciones distintas aunque el recuento final coincida. Por ejemplo, al buscar equipos se perdieron dos fotos y se recuperaron otras dos.

Se repitieron exactamente las mismas 70 escenas, con las etiquetas de referencia anteriores. En 69 imágenes se respetó la orientación, se tomaron los canales RGB sin metadatos ni transparencia y se limitó el lado mayor sin ampliar, con Lanczos. El JPEG usa calidad 45 y submuestreo 4:2:0. El caso MPF parcial se mantuvo sin convertir como control en los tres ensayos. La columna «Reducidas» indica cuántas de esas 69 cambiaron de tamaño. El cambio entre PNG y JPEG de 320 estudia la compresión, mientras que los dos PNG comparan tamaños.

En el [buscador](../pruebas/evidencia/resoluciones-buscar.txt), «Perdidos» y «Ganados» indican aciertos que salieron o entraron en los resultados cercanos respecto al PNG de 320. AP es la media de la precisión acumulada en cada posición con un resultado correcto, incluyendo las coincidencias débiles. FP son falsos positivos. Las dudas del [clasificador](../pruebas/evidencia/resoluciones-etiquetar.txt) se cuentan aparte.

| Entrada | Reducidas | Tema | Aciertos de búsqueda | FP de búsqueda | Perdidos | Ganados | AP | Etiquetas correctas | FP de etiquetas | Dudas |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PNG 320 | 68 | Capturas | 29/30 | 6 | — | — | 0,9782 | 28/30 | 1 | 2 |
| PNG 320 | 68 | Equipos | 20/28 | 2 | — | — | 0,9409 | 20/28 | 0 | 10 |
| PNG 320 | 68 | Juegos | 16/20 | 3 | — | — | 0,9357 | 13/20 | 2 | 12 |
| JPEG 320 | 68 | Capturas | 29/30 | 5 | 0 | 0 | 0,9767 | 26/30 | 1 | 6 |
| JPEG 320 | 68 | Equipos | 21/28 | 2 | 0 | 1 | 0,9406 | 22/28 | 1 | 9 |
| JPEG 320 | 68 | Juegos | 17/20 | 4 | 0 | 1 | 0,9007 | 13/20 | 3 | 17 |
| PNG 128 | 69 | Capturas | 28/30 | 5 | 1 | 0 | 0,9478 | 21/30 | 1 | 8 |
| PNG 128 | 69 | Equipos | 20/28 | 2 | 2 | 2 | 0,9506 | 20/28 | 0 | 13 |
| PNG 128 | 69 | Juegos | 11/20 | 0 | 5 | 0 | 0,8334 | 9/20 | 1 | 17 |

Las entradas de ambos métodos se cotejaron mediante una huella por lote. En la primera preparación Pillow avisó sobre la transparencia de una paleta. Se hizo explícita la conversión a RGB y se volvieron a generar los tres lotes por separado. Sus tres huellas coincidieron con las de ambas pruebas. El verificador calcula los recuentos y AP a partir de las nueve listas ordenadas y coteja los subtotales de clasificación por grupo. Este ensayo mide sensibilidad a transformaciones artificiales. No representa 210 escenas independientes ni predice el rendimiento de una cámara concreta.

### Escenas de medio segundo

En [12 clips H.264 sintéticos](../pruebas/evidencia/breves.txt) se intercalaron cuatro fotogramas de una segunda imagen entre 48 fotogramas totales. Cada vídeo dura seis segundos a ocho fotogramas por segundo y mide 320 × 240. Ocho contienen una breve aparición de un perro y los otros cuatro muestran un ave como control. Son 24 imágenes reutilizadas de la reserva de fauna, sin movimiento natural. Las posiciones se fijaron antes de medir. Se buscó «perro» en los mismos vídeos con dos perfiles. No se usaron estos resultados para ajustar la aplicación.

El verificador pidió todas las muestras distintas con autorización y comprobó los cambios visibles frente a los instantes de montaje. El denominador de ocho es el mismo en ambos perfiles. «Mejor muestra» se refiere a lo que se abre primero al revisar todos los resultados. «VP de búsqueda» cuenta los vídeos positivos en la lista de cercanos. La columna siguiente indica cuántos de esos aciertos abren justo en la escena buscada.

| Perfil | Muestras | Instantes distintos | Perros muestreados | Mejor muestra con perro | VP de búsqueda | VP con perro al abrir | FP de búsqueda | Omitidos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Equilibrado | 84 | 84 | 4/8 | 4/8 | 5/8 | 4 | 0 | 3 |
| Máxima precisión | 168 | 168 | 6/8 | 6/8 | 8/8 | 6 | 1 | 0 |

Con Equilibrado se recuperaron cinco de los ocho vídeos con perro. Solo cuatro tenían una muestra de la aparición y los cuatro se abrieron en ella. El quinto acertó el archivo sin haber muestreado esa escena. Con Máxima precisión hubo ocho vídeos correctos y un falso positivo. Seis de los ocho mostraron la aparición al abrirlos. Los otros dos son otro ejemplo de que un acierto por archivo puede deberse al parecido del fondo.

Si el tema aparece entre dos muestras puede quedar fuera de la búsqueda. Incluso un vídeo recuperado correctamente puede abrirse en otro momento. Es una prueba de cobertura temporal sobre escenas insertadas. La duración real, los cortes, el movimiento, los códecs y el contenido de otros vídeos pueden cambiar el resultado.

### Fotos y capturas externas con grupos separados

Se fijaron las referencias y las divisiones antes de medir. Los lotes de ajuste sirven para desarrollar reglas. Los de reserva no se usaron para elegir umbrales. El plan de pruebas usa archivos con nombres opacos, sin identificar personas, sin referencias individuales y sin extraer datos de ninguna colección privada. No se distribuye el material de evaluación.

- `fauna.txt` usa 57 fotos CC0 con referencia externa de GBIF e iNaturalist. Incluye distintos órdenes de aves, perros y controles de otros temas. Los identificadores y las sumas se conservan en [fauna.tsv](../terceros/fauna.tsv). Al ampliar las categorías se mantuvieron las mismas fotos y se agruparon todas las aves del orden Psittaciformes en *Loros*. Las demás aves forman *Otras aves*. Los resultados describen la detección del grupo. La aplicación no asigna automáticamente una identidad.
- `programas.txt` usa 41 imágenes de paquetes de Debian verificados y doce controles de la reserva de fauna, según [pantallas.tsv](../terceros/pantallas.tsv). Un juego puede ser también una captura. Los cuatro ejemplos de juego son muy pocos para generalizar. Las nueve fotos de equipos de este lote incluyen placas y componentes.

| Lote | Tema | VP | FP | FN | Precisión | Exhaustividad | Dudas | Dudas % | Positivas en duda | Fuera del filtro |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fauna · 57 | Perros | 6 | 0 | 2 | 100 % | 75 % | 9 | 15,8 % | 2 | 0 |
| fauna · 57 | Loros | 15 | 1 | 7 | 93,8 % | 68,2 % | 10 | 17,5 % | 6 | 1 |
| fauna · 57 | Otras aves | 9 | 2 | 2 | 81,8 % | 81,8 % | 24 | 42,1 % | 2 | 0 |
| programas · 53 | Capturas | 27 | 0 | 5 | 100 % | 84,4 % | 3 | 5,7 % | 3 | 2 |
| programas · 53 | Equipos | 8 | 0 | 1 | 100 % | 88,9 % | 2 | 3,8 % | 1 | 0 |
| programas · 53 | Juegos | 3 | 0 | 1 | 100 % | 75 % | 4 | 7,5 % | 1 | 0 |

### Comprobaciones adicionales

| Lote | Tema | VP | FP | FN | Precisión | Exhaustividad | Dudas | Dudas % | Positivas en duda | Fuera del filtro |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cortes-fauna · 16 | Perros | 7 | 0 | 1 | 100 % | 87,5 % | 5 | 31,2 % | 1 | 0 |
| cortes-fauna · 16 | Loros | 10 | 0 | 2 | 100 % | 83,3 % | 4 | 25 % | 2 | 0 |
| cortes-fauna · 16 | Otras aves | 2 | 4 | 1 | 33,3 % | 66,7 % | 9 | 56,2 % | 1 | 0 |
| aves · 24 | Loros | 11 | 0 | 9 | 100 % | 55 % | 8 | 33,3 % | 8 | 1 |
| aves · 24 | Otras aves | 4 | 2 | 0 | 66,7 % | 100 % | 13 | 54,2 % | 0 | 0 |
| visibles · 20 | Loros | 9 | 0 | 7 | 100 % | 56,2 % | 6 | 30 % | 6 | 1 |
| visibles · 20 | Otras aves | 4 | 2 | 0 | 66,7 % | 100 % | 10 | 50 % | 0 | 0 |
| equipos · 3 | Capturas | 1 | 1 | 1 | 50 % | 50 % | 1 | 33,3 % | 1 | 0 |
| equipos · 3 | Equipos | 1 | 0 | 0 | 100 % | 100 % | 1 | 33,3 % | 0 | 0 |
| monitores · 81 | Capturas | 27 | 0 | 5 | 100 % | 84,4 % | 4 | 4,9 % | 3 | 2 |
| monitores · 81 | Equipos | 29 | 0 | 8 | 100 % | 78,4 % | 9 | 11,1 % | 8 | 0 |
| monitores · 81 | Juegos | 3 | 2 | 1 | 60 % | 75 % | 11 | 13,6 % | 1 | 0 |

El lote de `cortes-fauna.txt` se creó a partir de las fotos ya evaluadas. Son dieciséis vídeos sintéticos H.264 de seis segundos con tres escenas por vídeo. En 112 muestras se cubrieron los 48 tramos. En los dieciséis vídeos, la vista autorizada coincidió con la obtenida directamente en el mismo instante. Los dieciséis intentos sin autorización y 64 peticiones inválidas se rechazaron. [Resultados de búsqueda por tramo](BUSCAR.md#qué-encontró-la-búsqueda-directa).

`aves.txt` usa 24 registros independientes del lote de fauna. El subconjunto `visibles.txt` descarta dos imágenes de una pluma, una posible mezcla de especies y una vista demasiado distante. `equipos.txt` contiene un portátil físico y dos imágenes de software. Los tamaños pequeños y el solapamiento impiden combinar estas medidas.

### Monitores fotografiados y otros aparatos

Añadimos 30 fotos de ajuste a los 46 controles de `programas-ajuste` y 28 de reserva a los mismos 53 ejemplos de `programas`. El [inventario de Wikimedia Commons](../terceros/equipos-fotos.tsv) recoge los identificadores, las licencias declaradas, el tamaño y las huellas. Se puede consultar cada ficha en `https://commons.wikimedia.org/?curid=ID` con su identificador numérico. La tabla siguiente aísla las fotos nuevas. Cada pareja de columnas muestra el resultado automático y las dudas de ese mismo tema. Se mantuvo una foto de lectura parcial en cada grupo y ambas quedaron protegidas.

| Lote | Motivo físico | N | Equipos VP | Dudas | Capturas FP | Dudas | Juegos FP | Dudas |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ajuste | Monitores | 14 | 13 | 1 | 0 | 0 | 0 | 5 |
| Ajuste | Otros equipos | 16 | 15 | 1 | 0 | 2 | 0 | 2 |
| Reserva | Monitores | 13 | 10 | 3 | 0 | 0 | 1 | 5 |
| Reserva | Otros equipos | 15 | 11 | 4 | 0 | 1 | 1 | 2 |

Clasificación automática del lote de 81 imágenes, con todas las categorías evaluadas.

| Tema | Aciertos automáticos | Falsos positivos | Aciertos posibles al revisar | Dudas totales |
| --- | ---: | ---: | ---: | ---: |
| Capturas | 27/32 | 0 | 3 | 4 |
| Equipos | 29/37 | 0 | 8 | 9 |
| Juegos | 3/4 | 2 | 1 | 11 |

De las 28 fotos de reserva, el clasificador reconoció 21 como equipos y propuso revisar las otras siete. No aceptó ninguna como captura. Dos recibieron además una etiqueta incorrecta de videojuego. Con los 53 ejemplos anteriores suman tres aciertos y dos errores automáticos de videojuegos. Las cifras de un ensayo pequeño con programas no permiten anticipar los errores en fotos de aparatos físicos.

### Datos usados en el desarrollo

| Lote | Tema | VP | FP | FN | Precisión | Exhaustividad | Dudas | Dudas % | Positivas en duda | Fuera del filtro |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fauna-ajuste · 54 | Perros | 9 | 1 | 0 | 90 % | 100 % | 4 | 7,4 % | 0 | 0 |
| fauna-ajuste · 54 | Loros | 12 | 1 | 8 | 92,3 % | 60 % | 11 | 20,4 % | 7 | 1 |
| fauna-ajuste · 54 | Otras aves | 8 | 2 | 1 | 80 % | 88,9 % | 26 | 48,1 % | 1 | 0 |
| programas-ajuste · 46 | Capturas | 24 | 0 | 2 | 100 % | 92,3 % | 3 | 6,5 % | 2 | 0 |
| programas-ajuste · 46 | Equipos | 8 | 0 | 0 | 100 % | 100 % | 5 | 10,9 % | 0 | 0 |
| programas-ajuste · 46 | Juegos | 2 | 0 | 1 | 100 % | 66,7 % | 7 | 15,2 % | 1 | 0 |
| monitores-ajuste · 76 | Capturas | 24 | 0 | 2 | 100 % | 92,3 % | 5 | 6,6 % | 2 | 0 |
| monitores-ajuste · 76 | Equipos | 36 | 0 | 2 | 100 % | 94,7 % | 7 | 9,2 % | 2 | 0 |
| monitores-ajuste · 76 | Juegos | 2 | 0 | 1 | 100 % | 66,7 % | 14 | 18,4 % | 1 | 0 |

Los resultados proceden de `fauna-ajuste.txt`, `programas-ajuste.txt` y `monitores-ajuste.txt`. Para repetir los cálculos, `pruebas/mediciones.py` coteja los recuentos de clasificación con las filas del filtro de temas aceptados y pendientes. El verificador de informes comprueba las tablas en ambos idiomas.

### Comportamiento y conjuntos históricos

**Prueba funcional.** Se esperaba distinguir las categorías generales, ofrecer varias etiquetas, admitir dudas y conservar correcciones por lote tras reabrir. En `calidad.txt` se probaron 22 diseños sintéticos y una repetición. Se observaron etiquetas de persona y perro en la misma escena, captura frente a monitor, equipo frente a partida, equipo y juego simultáneamente, loro frente a otra ave y perro genérico antes de aportar referencias. Tras tres referencias se produjeron cinco candidatos de identidad y ninguna identidad automática confirmada. Se ejercitaron las correcciones y deshacer. Este conjunto sirvió para desarrollo y ajuste.

**Ejercicio en la interfaz.** Se esperaba que reservar ejemplos dejara intactas las etiquetas y que corregir un grupo afectase a todas sus rutas. Se eligieron tres dibujos de loros y uno de otra ave, dos dibujos de la misma mascota y uno de otro perro. El recuento de la tabla coincidió con el cálculo previo a la reserva. Se comprobaron cuatro contenidos de evaluación, dos correcciones positivas, una negativa, una reserva excluida por haberse corregido y tres pasos de deshacer. Una referencia duplicada contó como un contenido. Al aplicar una decisión al filtro completo, cancelar dejó las 26 marcas como estaban y un solo deshacer revirtió las 26 decisiones confirmadas. El ejercicio de `APRENDER.md` se ensayó en español e inglés con el catálogo persistente (`etiquetas.txt` y `etiquetas-en.txt`) y en sesiones sin guardar (`etiquetas-ram.txt` y `etiquetas-ram-en.txt`). En los cuatro casos se compararon origen y destino y se verificó la lectura de la ayuda y los nombres en diálogos de 740 y 1.060 píxeles de ancho. En las dos sesiones en memoria se cotejó además el árbol entero, incluidas las carpetas vacías de catálogo y destino, con el estado anterior al arranque. Es una prueba de funcionamiento con dibujos del catálogo de demostración.

**Rostros.** Se esperaba ocultar casos privados y permitir la intervención humana. En `rostros.txt`, YuNet y SFace se ejecutaron sobre 13 ilustraciones. Cuatro quedaron protegidas. Se formó un grupo con nueve detecciones, reducido a ocho tras la corrección. Se probó poner nombre, separar, reunir, corregir, deshacer, desactivar y volver a activar. No se usaron retratos reales.

**Privacidad junto a las etiquetas.** Con 24 láminas inventadas y otras 24 copias se esperaba proteger todos los casos y no generar índices de rostros, resultados de parecido, listas públicas de cámaras, meses y carpetas ni copias no autorizadas. Se obtuvo la etiqueta 11 en los 24 contenidos, con sus 48 rutas protegidas, cero grupos de personas, cero coincidencias persistentes con las marcas de control y ninguna salida en disco de exportación. La prueba usa texto grande y legible. Detección de documentación real o de texto pequeño, parcial, deformado o borroso · **No ejecutada**. Evidencia en `privados.txt`.

En `privados-en.txt` se repitió el control con 25 diseños en inglés y sus 25 duplicados. Se esperaba protegerlos todos incluso si el OCR de un idioma no encontraba indicios. Se protegieron las 50 rutas. Hubo señales de la lectura en inglés en 24 de los 25 contenidos y se aceptó la etiqueta 11 en los 25 mediante la combinación de controles. No quedaron marcadores de texto en las superficies revisadas, imágenes en índices públicos ni copias no autorizadas.

### Pruebas históricas del clasificador

Las pruebas que siguen en esta sección G incluyen conjuntos sintéticos, controles externos pequeños y dos formulaciones históricas que se conservaron para explicar decisiones de diseño. La tabla de pantallas distingue el ensayo anterior, el piloto descartado y la repetición con el vocabulario ampliado. Son comparaciones sobre escenas conocidas. Una reserva que sirve para decidir un cambio deja de ser una prueba independiente para ese cambio.

**Medición separada.** `reserva.txt` compara el motor y un cálculo externo al sistema de puntuación sobre **16 dibujos reservados** con nombres opacos. No se ajustaron umbrales con esa reserva. Las variantes de una escena de juego se quedaron en el mismo subconjunto. Cada fila con datos considera las 16 imágenes. Los aciertos son verdaderos positivos (VP), los falsos positivos (FP) son etiquetas aceptadas incorrectamente y los omitidos (FN) incluyen casos positivos sin aceptación. La precisión es VP/(VP+FP) y la exhaustividad VP/(VP+FN). Pendientes cuenta candidatos aún no aceptados o errores sobre N. Un guion indica que falta denominador o referencia de identidad. Las etiquetas pueden coincidir.

| Categoría | VP | FP | FN | Precisión | Exhaustividad | Pendientes |
|---|---:|---:|---:|---:|---:|---:|
| Personas y retratos | 1 | 0 | 0 | 100 % | 100 % | 12,5 % |
| Aves de referencia | — | — | — | — | — | — |
| Perro de referencia | — | — | — | — | — | — |
| Capturas y recortes | 3 | 2 | 0 | 60 % | 100 % | 31,2 % |
| Tecnología y equipos | 1 | 0 | 1 | 100 % | 50 % | 12,5 % |
| Ocio interactivo | 2 | 0 | 0 | 100 % | 100 % | 37,5 % |
| Documentos y apuntes | 1 | 0 | 1 | 100 % | 50 % | 6,2 % |
| Paisajes y viajes | 1 | 0 | 1 | 100 % | 50 % | 6,2 % |
| Memes e imágenes de Internet | 0 | 0 | 1 | — | 0 % | 37,5 % |
| Comida y bebida | 1 | 0 | 1 | 100 % | 50 % | 6,2 % |
| Documentos sensibles y privados | 1 | 2 | 0 | 33,3 % | 100 % | 50 % |
| Perro | 0 | 0 | 1 | — | 0 % | 6,2 % |
| Loro | 0 | 0 | 1 | — | 0 % | 6,2 % |
| Otras aves | 1 | 0 | 0 | 100 % | 100 % | 12,5 % |

Se aceptaron las tres capturas con dos falsos positivos. En `reserva-anterior.txt` se acertó una de tres y en el piloto (`reserva-piloto.txt`) dos de tres, con los mismos falsos positivos. La comparación específica de pantallas llevó a descartar esa regla del piloto. El meme, el perro y el loro quedaron sin aceptación automática en esta repetición. Varios porcentajes del 100 % corresponden a **un único acierto**. El mecanismo que oculta imágenes también protege dudas, fallos e intervalos sin analizar. La fila de documentos sensibles mide la etiqueta y no permite inferir una tasa de seguridad del ocultamiento. Medición estadística representativa con fotografías, vídeos de uso cotidiano, identidades, DNI y documentos auténticos · **No ejecutada**.

En la interfaz, las marcas de evaluación independiente se guardan aparte de las correcciones de aprendizaje. Se excluyen del cálculo los grupos que participaron en el ajuste y sus relaciones de parecido o componentes conocidos. La aplicación no puede reconocer todas las variantes de una escena. Reserva escenas enteras cuando prepares una evaluación. No utilices estas mediciones de laboratorio como pronóstico personal.

### Agrupaciones sin encadenamiento

En `agrupaciones.txt` se forzaron colisiones en el índice mediante vectores sintéticos. Se exigió coincidencia directa con una referencia, respetar la separación entre dos rostros de la misma escena, evitar una unión automática ante un empate y no propagar una coincidencia por una cadena de similitudes. Se comprobó la prioridad de las decisiones manuales, el descarte de una referencia privada y el rechazo de huellas visuales iguales con evidencias semánticas distantes. Se cumplieron estas condiciones. El ejercicio comprueba las reglas de agrupación, sin medir la tasa de error entre rostros reales.

### Imágenes externas reservadas para evaluación

Se esperaba que las predicciones sobre doce ejemplos externos procesados con CPU, OCR y perfil Equilibrado se pudieran comparar por categoría con marcas fijadas antes de ejecutar el lote. Se conservaron todos los archivos. Se protegieron 12 de las 12 entradas para revisión. No se agruparon rostros, no se asignaron identidades y el destino siguió vacío. La evaluación incluye todos los contenidos, también los protegidos, en un catálogo de laboratorio. En `escenas.txt` se recogen únicamente recuentos.

La referencia de las seis categorías se fijó por adelantado. Se tomaron dos imágenes de perros de los ejemplos de TorchVision 0.21.0 y diez de scikit-image 0.25.2. En estas últimas se incluyeron dos imágenes de personas, una taza de café, una imagen de texto, un águila y cinco controles con un gato, un reloj y tres texturas. Todas las escenas y variantes de este conjunto quedaron fuera de los ajustes del proyecto. Los nombres se sustituyeron por identificadores sin extensión en el material desechable. El banco verificó el origen de los archivos mediante los índices firmados de Debian y el registro de scikit-image. Las rutas de reproducción y los avisos de licencia se describen en `COMPILAR.md`. Los medios externos no se distribuyen.

| Categoría externa | Positivos | VP | FP | FN | Precisión | Exhaustividad | Pendientes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Personas | 2 | 0 | 0 | 2 | — | 0 % | 41,7 % |
| Documentos y apuntes | 1 | 1 | 0 | 0 | 100 % | 100 % | 8,3 % |
| Comida y bebida | 1 | 1 | 0 | 0 | 100 % | 100 % | 16,7 % |
| Perro | 2 | 2 | 0 | 0 | 100 % | 100 % | 16,7 % |
| Loro | 0 | 0 | 0 | 0 | — | — | 8,3 % |
| Otras aves | 1 | 1 | 0 | 0 | 100 % | 100 % | 25 % |

Se repitió el lote con contadores binarios de los motivos de protección en la compilación instrumentada. La prueba conservó las seis filas de resultados. La lectura en uno de los dos idiomas llegó a cuatro caracteres alfanuméricos en once entradas y a 34 en dos. Dos activaron la señal visual de material privado y dos la de documento. Los factores se pueden solapar. No se detectaron códigos ni patrones sensibles mediante OCR, ni se persistieron transcripciones en el informe. El control es conservador. La lectura de formas que parecen caracteres en una textura puede enviar una fotografía común a revisión.

Las dos escenas con personas quedaron entre los cinco resultados de la búsqueda `personas` y en **Por revisar**, sin confirmación automática ni nombres expuestos. El banco verificó que el conjunto de la búsqueda coincidía con las candidatas o aceptadas de esa categoría y que la consulta no entregó la ruta de ningún resultado privado. En `APRENDER.md` se explica cómo buscar y revisar una página de estas coincidencias a petición. Las imágenes protegidas quedan fuera de la agrupación de rostros y del aprendizaje por referencias. Por ello, un exceso de protección puede limitar de forma importante ambas funciones.

Se contó como positivo automático solo una etiqueta aceptada. Una sugerencia que quedó pendiente también cuenta como omisión cuando la referencia es positiva. La raya indica que falta denominador. No hay un loro en este lote. Es posible observar falsos positivos de esa categoría, pero queda sin medir su exhaustividad. Los recuentos no certifican el reconocimiento de una mascota, la detección de documentación sensible ni la frecuencia de acierto en una colección personal. No se conoce el posible solapamiento con el preentrenamiento del modelo.

### Lecturas parciales y cierre del lector

En [dos archivos MPO de prueba](../pruebas/evidencia/multipagina.txt) se detectaron dos imágenes en el archivo completo y una en el que solo conservaba la primera. Se señaló la lectura parcial incluso tras reutilizar ambos resultados. El buscador ofreció tres muestras y rechazó la inexistente. Las dos copias privadas autorizadas coincidieron en nombre, SHA-256 y bytes. Una salida de error simulada después del mensaje final del lector impidió utilizar el resultado. En un JPEG con índice MPF, una entrada adicional puede representar información auxiliar. Una advertencia de lectura parcial no demuestra daños en el original.

### Cambios de encuadre, tamaño, compresión y orientación

Se esperaba mantener los 16 originales y evitar que el documento sensible apareciera en la biblioteca pública de cada ejercicio. La prueba adicional `variantes.txt` usa un catálogo nuevo en cada ejecución y repite las escenas de `reserva.txt` sin añadir referencias personales. Los resultados suman los aciertos y errores por etiqueta. Una escena puede contribuir a varias categorías.

| Presentación | Aciertos | Falsos positivos | Positivos omitidos |
|---|---:|---:|---:|
| Original de la reserva | 12 | 4 | 7 |
| Recorte del 10 % por borde | 10 | 4 | 9 |
| Reducción a 320 × 216 | 12 | 3 | 7 |
| JPEG, calidad 50 | 13 | 4 | 6 |
| JPEG, calidad 91 y orientación EXIF 6 | 12 | 3 | 7 |

El documento quedó protegido y los 64 archivos de las cuatro presentaciones adicionales se mantuvieron intactos. Siguen siendo las mismas 16 escenas sintéticas. La variación de resultados indica que una edición puede cambiar las sugerencias. No hay evidencia suficiente para recomendar una conversión, asegurar reconocimiento de una persona o calcular la precisión en fotografías reales.

### Capturas, recortes y monitores

Se quería separar capturas, fotos de un equipo y escenas sin pantalla. Cada lote contiene seis interfaces, seis recortes, seis ilustraciones de un equipo con pantalla y seis controles ajenos. El modelo visual y el OCR se ejecutaron con el perfil Equilibrado, sin referencias personales. La verdad de referencia considera capturas las doce primeras imágenes y equipos las seis ilustraciones. Un monitor fotografiado puede mostrar un juego u otra interfaz. Aquí se evalúa el tipo de escena. El banco no tiene fotografías de cámara.

**Decisión de seguridad.** La regla de `medios.corroborar_interfaz` usa una puntuación previa del modelo visual, zonas con poca variación y la alineación de filas, columnas o bandas de caracteres. Si hay indicios suficientes de cámara, vídeo, equipo o documento, no interviene. El motivo visible es **Controles de interfaz alineados**. La regla no transcribe nada ni almacena el mapa de bordes. Al activarse exige revisar la privacidad y muestra el candidato desde 0,31. El umbral mínimo configurable es 0,32. La pista por sí sola no cambia una aceptación. Se comprobaron 101 puntuaciones y 65 umbrales, con 6.565 decisiones idénticas antes y después, más ocho dimensiones y modelos de control sin inferencia en `geometria.txt`. Cada ensayo del motor con los parámetros iniciales comprobó además que todo indicio de este tipo quedara privado y sin confirmar.

**Desarrollo.** Se formaron los controles en memoria con Qt. En la misma familia de escenas se ensayaron fragmentos sin cabecera de hasta 347 × 231, comprimidos en JPEG con calidad 65 y guardados como PNG para evitar que la extensión aportase información. La dimensión final puede ser menor. La versión piloto admitía una etiqueta si se alineaban los controles y había otros indicios. En el lote pequeño mejoró dos aciertos. En otros diseños duplicó los falsos positivos sin ganar aciertos. Se descartó esa regla para la entrega. El banco conserva los resultados anteriores y el piloto para explicar la decisión. Los dos lotes utilizados en la comparación son pruebas de regresión.

| Lote y versión | VP de captura | FP | FN | Precisión | Exhaustividad | Candidatas sin confirmar |
|---|---:|---:|---:|---:|---:|---:|
| Controles Qt · repetición | 12 | 0 | 0 | 100 % | 100 % | 5/24 |
| Pequeñas · anterior | 7 | 1 | 5 | 87,5 % | 58,3 % | 5/24 |
| Pequeñas · piloto | 9 | 1 | 3 | 90 % | 75 % | 4/24 |
| Pequeñas · repetición | 10 | 1 | 2 | 90,9 % | 83,3 % | 4/24 |
| Reserva inicial · anterior | 10 | 2 | 2 | 83,3 % | 83,3 % | 7/24 |
| Reserva inicial · piloto | 10 | 4 | 2 | 71,4 % | 83,3 % | 5/24 |
| Reserva inicial · repetición | 11 | 2 | 1 | 84,6 % | 91,7 % | 6/24 |
| Escenas nuevas · repetición | 10 | 5 | 2 | 66,7 % | 83,3 % | 6/24 |

En `panel-ajuste.txt` y `panel-pequenas.txt` se detectaron los seis equipos sin falsos positivos. En la versión pequeña se aceptaron cuatro recortes de seis. Las doce capturas y recortes quedaron protegidos, así como tres de los seis equipos. En `panel-reserva.txt` se aceptaron seis pantallas completas y cinco recortes. Se confundieron dos monitores con capturas, y se detectaron tres equipos de seis sin falsos positivos y con cuatro dudas de equipo. Se protegieron las 24 rutas. Véanse también `panel-pequenas-anterior.txt`, `panel-pequenas-piloto.txt`, `panel-anterior.txt` y `panel-piloto.txt`.

**Prueba posterior a la elección de reglas.** Se fijaron seis diseños distintos en `pruebas/contraste.py` antes de ejecutar `panel-nuevo.txt`. Incluye calculadora, cronómetro, mapa, presentación, gráfico y editor de fotos. Hay también recortes comprimidos, dibujos de portátiles y objetos con patrones repetitivos. Se aceptaron las seis interfaces completas y cuatro recortes. Se confundieron cuatro monitores y un control con capturas. No se aceptó ninguno de los seis portátiles como equipo, con ocho dudas de equipo entre las 24 imágenes. La precisión de equipo no se puede calcular sin positivos predichos. La exhaustividad fue del 0 %. Las 18 imágenes con pantalla y cinco de los seis objetos quedaron protegidos. Se registró una pista de alineación en revisión privada. Los 24 originales permanecieron íntegros.

El nivel de protección puede causar trabajo manual de más y el texto diminuto de una pantalla puede pasar inadvertido. No se debe deducir seguridad ni precisión general de estos dibujos. Un recorte procede de la misma escena que su pantalla completa. Se mantienen juntos en las evaluaciones y sus resultados no son observaciones independientes.

## H · Escala y recursos

**Sistema de archivos y GUI.** Se esperaba mantener el inventario, la búsqueda, la paginación y la reanudación estables con 200.000 entradas. Se crearon en tmpfs 200 carpetas con mil rutas por carpeta. Cada una de ocho imágenes PNG de 96 × 96 píxeles aparece por 25.000 enlaces físicos dentro de la selección. Se ejecutaron el recorrido, la igualdad de bytes, el catálogo cifrado, las consultas de la interfaz, la decodificación, el OCR y la inferencia. `escala-conservacion.txt` registra las dos aperturas del mismo catálogo en una compilación instrumentada de Penguin Frame Sorter. En la primera se analizaron ocho contenidos y en la segunda se reutilizaron los ocho.

| Operación | Tiempo del proceso | Máx. suma RSS | Página | Búsqueda | Búsqueda y página |
|---|---:|---:|---:|---:|---:|
| Primera apertura y análisis | 1.858,276 s | 1.381.512 KiB | 0,6344 s | 0,9407 s | 0,9919 s |
| Revalidación y reanudación | 1.856,271 s | 1.374.880 KiB | 0,5518 s | 0,4459 s | 0,8167 s |

La suma de RSS se muestreó cada 0,25 s en los procesos del trabajo. Puede contabilizar varias veces las páginas compartidas y omitir picos más breves. El catálogo ocupó 176.054.272 bytes en la primera apertura y 191.623.168 al reanudar. Las mediciones incluyen la espera por recursos de otros ensayos del laboratorio. Al volver a abrir el origen se verifican las rutas y se comparan las repeticiones. Reutilizar la clasificación evita inferencias y mantiene esos controles. Los ensayos de ordenación en memoria con descriptores simulados del buscador directo se explican en [BUSCAR.md](BUSCAR.md).

La prueba de muestra de `diversidad.txt` usa 105 imágenes distintas. Se esperaba dar entrada también a las variantes con cámara, época y aspecto minoritarios, y reutilizar las observaciones válidas. De las 105 candidatas se seleccionaron 96 con dos dispositivos, dos épocas y once combinaciones visuales. Se emplearon 44,101 s en la preselección. La fase posterior de análisis visual duró 369,273 s. El segundo análisis reutilizó las 96 anteriores y completó las nueve restantes en 82,645 s. La estimación tras la muestra había sido de 34,62 s. Se quedó corta. La continuación se cronometró en otra apertura con un solo trabajador, frente a dos en la primera, y con otras tareas de laboratorio en curso. Al cambiar una imagen se analizaron de nuevo sus datos y se reutilizaron 104. El auxiliar vinculado por nombre completo se incluyó entre las 106 verificaciones. El JSON dudoso quedó pendiente sin abrirse. El estimador usa costes locales por tipo cuando hay datos suficientes. Los números de estos bancos no permiten extrapolar a una fototeca de 200.000 contenidos únicos y vídeos grandes.

### Estimación de una continuación mixta

Se esperaba que el cálculo de las dos estimaciones usara el coste observado por tipo y que se pudiera distinguir del tiempo real. En `estimacion.txt` se probaron 96 JPEG y otros tantos MOV sintéticos en dos aperturas con el perfil Equilibrado, dos procesos de análisis y CPU. La muestra analizó 48 fotos y 48 vídeos con 336 fotogramas en 1.545,850 s de fase visual. La reapertura reutilizó 96 resultados, analizó las 48 fotos y los 48 vídeos restantes con 336 fotogramas y verificó el inventario.

| Medición | Tiempo |
|---|---:|
| Pronóstico para las fotos restantes | 243,89 s |
| Pronóstico para los vídeos restantes | 1.301,96 s |
| Pronóstico conjunto de fase visual | 1.545,85 s |
| Fase visual observada al continuar | 1.169,194 s |
| Lectura al continuar | 1,636 s |
| Proceso de análisis al continuar, incluidas otras fases | 1.189,718 s |

La estimación de fase visual quedó un 32,2 % por encima del tiempo medido. El banco reconstruyó ambas cifras a partir de las observaciones iniciales. Se respetó la exclusión, el árbol se conservó íntegro y el destino siguió vacío. Un ensayo con miniaturas sintéticas y otros trabajos simultáneos no basta para calcular un margen de error general ni para estimar la duración de una colección real.

### Archivos independientes con decodificación e inferencia

En `cien-mil.txt` se esperaba contar 100.000 archivos de medios, sin enlaces físicos, y reutilizar el análisis al reabrir. Se escribieron 1.000 PNG distintos de 176 × 128 en cada una de 100 carpetas, con nombres opacos y fechas de modificación propias. Había un archivo más en una rama excluida. La preparación y la referencia inicial tardaron 89,551 s. El oráculo independiente repasó todos los bytes y atributos antes del arranque y tras cada cierre.

| Resultado | Primer proceso | Reapertura |
|---|---:|---:|
| Tiempo de pared del proceso | 4.794,206 s | 1.354,005 s |
| Fase de lectura | 713,626 s | 1.254,852 s |
| Fase de análisis visual | 4.000,817 s | 4,416 s |
| Suma máxima de RSS observada | 2.075.604 KiB | 950.964 KiB |
| Contenidos analizados en CPU | 1.000 | 0 |
| Resultados reutilizados | 0 | 1.000 |
| Rutas adicionales | 99.000 | 99.000 |
| Rutas sin justificar | 0 | 0 |
| Tamaño del catálogo | 94.048.256 B | 102.416.384 B |
| Última página de Biblioteca | 0,0634 s | 0,0504 s |
| Última página de Repetidas | 0,5846 s | 0,2965 s |
| Última página de Todas las rutas | 1,0016 s | 0,3832 s |

Se contabilizaron 86.815.000 bytes por inodo en las dos aperturas. Los resultados se consultaron mediante el protocolo del catálogo. La comprobación de la interfaz gráfica a gran escala corresponde al ensayo anterior. Se recuperaron 60 filas al final de cada consulta. Ambas comparaciones externas coincidieron. Se mantuvo la exclusión sin actividad y el destino vacío. Se ejecutó en una compilación instrumentada previa al cambio de nombre sobre tmpfs, con el perfil Equilibrado y otras tareas de laboratorio. La cuota de CPU, la resolución, la abundancia de duplicados y el tipo de almacenamiento afectan mucho al resultado. Este tiempo no permite predecir la duración en una colección real.

### Catálogo de 200.000 contenidos simulados

Se esperaba conservar los resultados al paginar y reabrir el catálogo cifrado, y evitar que el filtro de una persona recorriera todas las imágenes por cada coincidencia. En `volumen.txt` se poblaron 200.000 grupos distintos, 40.000 privados, 160.000 huellas visuales, 5.000 descriptores de caras sintéticos y 64 identidades simuladas. El motor y SQLite son reales. Este banco prescinde de medios, decodificación, inferencia e interfaz. Terminó en 670,520 s, con 313.597.952 bytes de catálogo al completar los índices y un pico RSS de 138.332 KiB en el proceso. Los tiempos dependen de la carga del banco.

| Operación tras reabrir | Resultado | Tiempo |
|---|---:|---:|
| Reapertura y comprobación con contraseña | Catálogo válido | 8,869 s |
| Recuento | 200.000 rutas | 5,161 s |
| Recuento al volver del visor | 200.000 rutas | 0,00022 s |
| Biblioteca | 200.000 resultados | 0,0218 s |
| Última página | 200.000 resultados | 0,0502 s |
| Dos etiquetas | 16.667 contenidos | 1,5974 s |
| Vídeos por categoría | 20.000 contenidos | 1,2071 s |
| Solo marcadores | 40.000 contenidos | 0,2273 s |
| Parecidos | 3.750 contenidos | 0,7631 s |
| Persona por identificador | 79 contenidos | 0,0578 s |
| Persona por nombre | 79 contenidos | 0,0493 s |
| Marca en lote | 79 contenidos | 0,3158 s |

También se deshizo la marca. Se comprobaron por separado 1.452 páginas cotejadas con la consulta completa. Cero discrepancias de selección, orden o cantidad en `consultas.txt`. Se cotejaron las listas de cámaras, meses y carpetas con el número de rutas públicas. El perfil invalidado dejó de ofrecer estas listas. No se utilizan estos tiempos para estimar la duración de analizar fotos y vídeos.

### Doscientos mil archivos de fotos y vídeos

En `mixto-grande.txt` se esperaba contar y clasificar 200.000 archivos físicos independientes en tmpfs, con una ruta adicional excluida, sin incidencias y sin escribir copias. Se generaron 1.000 JPEG, 500 PNG, 400 WebP y 100 MOV de dos segundos con vídeo H.264. Cada contenido de prueba tenía 100 archivos. Se usaron nombres opacos y fechas propias. El recuento por inodo fue de 471.782.600 bytes. La generación y la referencia externa ocuparon 252,251 s. `mixto-corto.txt` usa un control de 2.000 archivos y 20 contenidos.

| Resultado | Primer proceso | Reapertura |
|---|---:|---:|
| Tiempo de pared del proceso | 9.736,417 s | 2.539,666 s |
| Fase de lectura | 2.652,173 s | 2.344,418 s |
| Fase de análisis visual | 6.984,470 s | 23,582 s |
| Suma máxima de RSS observada | 2.121.348 KiB | 946.556 KiB |
| Fotos analizadas en CPU | 1.900 | 0 |
| Vídeos analizados en CPU | 100 | 0 |
| Fotogramas analizados | 700 | 0 |
| Tiempo acumulado de fotos | 10.835,670 s | 0,000 s |
| Tiempo acumulado de vídeos | 2.863,979 s | 0,000 s |
| Resultados reutilizados | 0 | 2.000 |
| Rutas adicionales | 198.000 | 198.000 |
| Rutas sin justificar | 0 | 0 |
| Tamaño del catálogo | 184.791.040 B | 201.994.240 B |
| Última página de Biblioteca | 0,2659 s | 0,1644 s |
| Última página de Repetidas | 2,3996 s | 1,9716 s |
| Última página de Todas las rutas | 0,4535 s | 0,4785 s |
| Última página de Todas las rutas fotos | 0,8683 s | 1,1322 s |
| Última página de Todas las rutas vídeos | 0,2420 s | 0,6630 s |

El tiempo de pared mide cada proceso completo. Las duraciones acumuladas por tipo suman trabajo de varios procesos que puede coincidir en el tiempo. Al reabrir el catálogo se releyeron las fuentes antes de reutilizar el análisis. Se contrastaron la última página de la biblioteca, las adicionales y los filtros de fotos y vídeos. Las dos verificaciones externas coincidieron. Se mantuvieron la rama excluida sin accesos y la carpeta de copias vacía.

Cada fotografía y cada vídeo diferente requirieron análisis en el primer recorrido. El ensayo usa escenas pequeñas y repeticiones deliberadas, CPU compartida con otras pruebas y un origen en memoria. Sigue sin medir 200.000 contenidos únicos ni predecir la duración en una unidad física.

### Perfiles y casos límite

Se esperaba mantener intacta la copia en los tres perfiles y mostrar un informe incompleto al omitir el vídeo privado. Se observaron 4, 7 y 14 instantes en un mismo vídeo según el perfil, incluyendo refinamientos. Hubo tres exportaciones completas y una parcial. Coincidieron externamente las 15 rutas autorizadas en las cuatro exportaciones. Se preservaron los nombres en bytes, incluidos comillas, saltos de línea y secuencias ajenas a UTF-8. Ninguna copia heredó el modo ejecutable ni la marca de confianza del escritorio. Al abrir el detalle privado de una ruta de 1.261 caracteres se recuperó la representación completa escapada. Evidencia en `nombres.txt`.

### Dos límites de vídeo diferentes

- En `grande.txt` se esperaba conservar un MP4 H.264 sintético de 4.296.201.863 bytes y sus marcas a ambos lados de los límites de 2 y 4 GiB. La entrada tenía una caja de relleno dispersa y dos segundos de vídeo. El análisis y la exportación tardaron 769,554 s con otros ensayos intensivos simultáneos. La comparación externa se hizo después y queda fuera de ese tiempo. Se verificaron los bytes completos, SHA-256, nombre, acceso y modificación en nanosegundos, los límites y el final. El origen permaneció intacto.
- En `duracion.txt` se esperaba leer instantes separados por horas y verificar la copia de un vídeo H.264 de 10.800 s, 1.920 × 1.080, 25 fotogramas por segundo y 72.911.932 bytes. La prueba independiente comprobó seis puntos temporales. La aplicación muestreó cuatro fotogramas y verificó la copia privada autorizada. Se cotejaron los bytes, SHA-256 y modificación. Los 270.000 cuadros se construyeron repitiendo tres colores. Estas pruebas no miden la precisión de detección de escenas breves ni el rendimiento de tres horas de material real.

## H · Aceleración

Se esperaba activar el motor solo tras una inferencia satisfactoria y volver a CPU ante un fallo sin cambiar de modelo. En `aceleracion.txt` se ejecutó el cálculo Vulkan de CLIP con el controlador **lavapipe sobre CPU** en el recinto de laboratorio. La comparación numérica de control fue satisfactoria. El trabajador declaró 359.841.792 bytes de búferes de cálculo. Se inyectaron fallos de memoria durante la preparación y tras la validación. En ambos casos se empleó CPU. En la ejecución ordinaria no se registraron conexiones ni escuchas. Las sondas de red y de escritura al original fueron rechazadas.

En una ejecución simultánea con otras cargas se perdió el canal del trabajador por software. El programa volvió a CPU y la prueba que esperaba Vulkan falló. Se conserva un extracto del fallo y del estado del motor en `vulkan-carga.txt`. Al repetir con menos carga se obtuvo el resultado anterior. No se ha demostrado una causa única para la pérdida del canal. Una vez en modo de respaldo no se atribuye la inferencia a la GPU.

**GPU AMD, amdgpu, RADV con hardware físico, VRAM real, rendimiento y recuperación ante agotamiento físico de memoria · No ejecutada.** La selección de esta vía en el producto requiere el dispositivo compatible, autorización por el usuario y la comparación con CPU. Los búferes del programa no representan el consumo total del controlador.

## I · Metadatos de extremo a extremo

Se esperaba igualdad de contenido, separación por EXIF y preservación de los atributos seguros de cada ruta. El ensayo procesó seis rutas de medios, cinco contenidos principales, una copia adicional y un auxiliar. Incluyó fecha de captura separada de la de archivo, fracciones, zona horaria, coordenadas inventadas, orientación, cámara, MakerNotes, ICC, IPTC, XMP, DNG, JPEG y vídeo MOV etiquetado. Se cotejaron desde fuera del proceso los archivos completos y los campos legibles mediante Pillow, lectura de etiquetas y ffprobe.

| Capa | Resultado observado |
|---|---|
| Contenido | 7/7 coincidieron en bytes, SHA-256 y metadatos comprobados. Los dos JPEG con píxeles iguales y EXIF diferente conservaron su independencia. Solo el par con bytes iguales fue exacto |
| Componentes | DNG, JPEG y XMP quedaron juntos con sus nombres. El auxiliar también se comprobó íntegramente |
| Sistema de archivos | 7/7 conservaron el acceso y la modificación con precisión de nanosegundos y el atributo de usuario del ensayo. Los duplicados conservaron sus tiempos respectivos. Se comprobaron inodos independientes |
| Diferencias | Siete cambios de fecha de estado, siete diferencias de nacimiento y una reducción de permisos inseguros en el entorno de este ensayo. Se informaron por separado |
| Precisión inferior | Además de simular un destino que redondea, se usó el controlador ext4 de Linux 7.3.11-arch1-2 sobre un disco virtual con inodos de 128 bytes. En dos JPEG idénticos con tiempos de archivo diferentes se detectó la reducción a segundos en acceso y modificación. El informe registró ATIME y MTIME en ambas rutas. Coincidieron 2/2 nombres, bytes, SHA-256 y EXIF con fracción y zona. En un dispositivo físico de precisión inferior · **No ejecutada** |

Se comprobó el superbloque del volumen virtual y se utilizaron el lector y el exportador del portable en un invitado QEMU TCG, como usuario 1000. Esta segunda prueba de precisión se ejecutó por los módulos, al margen de la interfaz. Evidencia en `metadatos.txt`, `test_fallos.txt`, `color.txt` y `precision-vm.txt`. La propiedad que preserva los bloques desconocidos es la comparación de todos los bytes. Los lectores de campos no interpretan toda la información específica de cada dispositivo.

### Copias entre sistemas de archivos de Arch

Se esperaba rechazar el doble acceso a un mismo origen Btrfs, mantener las exclusiones y volver a verificar cada copia sin crear una segunda salida. Se usaron los módulos de lectura y exportación de la distribución, con un usuario sin privilegios dentro de una máquina desechable de Arch Linux 7.3.11-arch1-2. Este ensayo específico no incluye la interfaz ni la clasificación. El invitado trabajó con imágenes virtuales y sin red. Los tres módulos de sistema de archivos se usaron exclusivamente dentro del núcleo virtual.

| Origen | Destino | Verificadas | Verificadas otra vez | Accesos detectados en la exclusión |
|---|---|---:|---:|---:|
| Subvolumen Btrfs | XFS | 3/3 | 3/3 | 0 |
| XFS | Subvolumen Btrfs | 3/3 | 3/3 | 0 |
| exFAT | ext4 | 3/3 | 3/3 | 0 |
| ext4 | Subvolumen Btrfs | 3/3 | 3/3 | 0 |

Cada prueba incluía dos JPEG de bytes iguales con fechas propias y un auxiliar XMP. Se comprobaron los nombres con caracteres acentuados, la independencia de los discos, los bytes completos, SHA-256, los tiempos de acceso y modificación leídos del origen y, donde se admitían, los atributos de usuario. Para exFAT se comparó la precisión disponible tras crear el original en el disco sintético. Se rechazó el alias del origen desde el montaje superior del subvolumen. Las cinco imágenes base quedaron intactas al desechar las capas temporales. En una primera pasada el banco de pruebas solicitó crear una carpeta en la raíz ext4 propiedad del administrador del invitado. El permiso fue denegado. La prueba repetida utilizó la carpeta de usuario ya preparada, sin conceder privilegios. Evidencias en `discos.txt` y `volumenes-vm.txt`.

exFAT solo se admite como origen en esta prueba. Los dispositivos reales, otras opciones de montaje, discos cifrados del usuario y la extracción física de una unidad siguen **sin probar**.

## K · Ausencia de transcripciones

Se esperaba que el OCR reconociera cuatro centinelas aleatorios visibles solo en los píxeles de una escena, un documento, una captura y un vídeo. Se añadió una copia del documento. Debía haber cero coincidencias persistentes y los duplicados privados debían mantenerse ocultos. Cada ejecución usa frases generadas en memoria. El banco coteja allí la lectura efectiva de Tesseract y comunica únicamente índices y recuentos.

| Prueba | Lecturas observadas | Coincidencias persistentes |
|---|---:|---:|
| Éxito | 4 | 0 |
| Clasificación errónea inyectada | 4 | 0 |
| Fallo inyectado tras la lectura | 4 | 0 |
| Cancelación durante el trabajo | Al menos 1 antes de cancelar | 0 |
| Cierre forzado | Al menos 1 antes del corte | 0 |
| Reanudación tras el corte | 4 entre el corte y la reanudación | 0 |
| OCR desactivado | 0 | 0 |

El verificador inspeccionó nombres y contenido de los archivos del árbol desechable, salida estándar y de error, temporales, cachés, base y diarios, copias, manifiestos y posibles volcados. Observó escrituras y argumentos mediante strace en un descriptor de memoria, sin guardar la traza en un archivo ordinario. Buscó las frases y palabras individuales con variantes de mayúsculas y codificación UTF-8, UTF-16 y UTF-32. No se hallaron coincidencias. Se comprobaron marcadores neutros y el rechazo de vistas sin autorización. En los cortes se añadió un control sobre las consultas de la biblioteca parcial, donde todavía no se permite pedir una vista legible.

El ensayo del diario se ejecutó en una raíz aislada con journald de Arch sin compresión y un receptor syslog del laboratorio, con controles positivos. Se comprobaron las superficies expuestas al ensayo y los archivos del diario. También se ensayaron dos códigos sintéticos, QR y Code 128. Ambos originaron protección y no dejaron su cadena en la base ni en las salidas revisadas. Evidencias en `texto.txt`, `diario.txt` y `codigos.txt`.

Se buscaban valores conocidos. Esta prueba no puede detectar toda transformación posible ni demostrar que una biblioteca carezca de defectos. Inspección del diario real del usuario, hibernación, intercambio real a disco y actividad de programas de terceros · **No ejecutada**.

## Windows · Ensayo independiente de código fuente

Se esperaba contar cuatro contenidos distintos en siete bloques de prueba, detectar diferencias de un byte, rechazar entradas inválidas y generar dos veces el mismo PE x86-64 sin incluirlo en la distribución. Se cotejaron los seis paquetes del compilador cruzado contra los índices de Debian. En Linux se ejecutaron los dos controles de datos en memoria con el analizador de GCC y UBSan. Pasaron los seis controles de recuento y errores, 41 ejemplos de rutas UTF-16 y diez respuestas de unidad simuladas, además de los límites de longitud y los pares sustitutos. Las dos compilaciones produjeron archivos iguales con banderas de ASLR, alta entropía y NX y 38 importaciones estáticas previstas. Evidencia en `windows.txt`.

No se ha probado el comportamiento de Windows al resolver las rutas ni se ha comprobado el aislamiento del trabajador en ese sistema. La ejecución de Windows, la interfaz de la aplicación en esa plataforma, la lectura del origen y la verificación de copias allí quedan **sin ejecutar**. La aplicación para Windows está pendiente. Solo se incluye el código de laboratorio y el plan de comprobación en `plataformas/windows/README.md` de las fuentes.

## Interfaz y prueba guiada

**Búsqueda visual.** En `buscador.txt` se recorrieron siete muestras de un vídeo de prueba por orden temporal, se recuperó la misma imagen para el mejor parecido y se rechazaron 22 solicitudes inválidas. En una pasada inicial en inglés la primera flecha izquierda no avanzó a la muestra anterior. Se incorporó el manejo directo de la tecla al diálogo además del atajo. En `buscar-gui.txt` y `buscar-gui-en.txt` se comprobaron las flechas, los botones, el retorno a la coincidencia inicial, Esc, la pérdida de foco con una respuesta en curso y la caducidad de la ventana privada. Al terminar quedaron intactos los tres directorios de prueba.

Se esperaba probar selección múltiple, biblioteca, vistas de datos privados, visor, comparación, vídeo, confirmación y verificación de copias. En `gui.txt` y `recorrido.txt` se ejercitaron la pantalla compacta y la panorámica, los atajos, la navegación, las incidencias, la simulación, el árbol de destino y la autorización privada. En la galería sintética se contaron 28 medios, 26 contenidos, dos adicionales y dos auxiliares. El cotejo externo comprobó 30/30 nombres, SHA-256 y fechas de modificación.

El segundo recorrido se hizo también en inglés. En `gui-en.txt` y `gui-ram-en.txt` se probó el cambio de idioma y tema, sin conservar la contraseña ni traducir las rutas. En `recorrido-en.txt` se verificaron otras 30 de 30 salidas por nombre, fecha y SHA-256. El cambio entre idiomas está disponible al elegir la biblioteca. Las pruebas estáticas comprobaron 762 traducciones, 614 literales y 132 mensajes dinámicos, con sus argumentos y sin claves ausentes en las listas comprobadas. Las ocho parejas de búsquedas equivalentes y los filtros se ensayan en `consultas.txt`. Una revisión profesional de estilo y accesibilidad sigue pendiente.

En un primer ejercicio de evaluación por lote el verificador reaccionó durante una consulta pendiente. Se modificó para esperar el título y la visibilidad del diálogo adecuado. Al revisar las capturas se observó que, al cambiar de corrección a reserva, se cortaba el texto de ayuda y que los nombres de categorías ocupaban muy poco en ventanas estrechas. Se reservó espacio suficiente para ambas explicaciones y se habilitó el desplazamiento horizontal de la tabla. Un ensayo intermedio en RAM que todavía usaba el controlador anterior terminó con código cero, pero no produjo la captura compacta que exigía el verificador actualizado. Ese recorrido se descartó.

En un ensayo inicial el verificador del informe intentó actuar antes de que terminara la respuesta. En otro, dos guiones bajos consecutivos en el directorio temporal se confundieron con un delimitador del protocolo de pruebas. Se modificaron las comprobaciones para esperar el diálogo y tratar el nombre de la prueba de Qt como una unidad. Se repitieron los recorridos y se forzó ese nombre en español e inglés. En la máquina virtual se añadió una espera del estado visible de los botones del selector después de que una ejecución agotara el plazo del observador. Ninguna de esas ayudas de prueba se incluye en la versión portable. En `gui-fallo.txt` se forzó el cierre anormal de la interfaz y el supervisor terminó con código 107 sin abrir un catálogo, exportar o alterar el origen.

En una pasada de Ubuntu 24.04 con bastante trabajo en paralelo el controlador de entrada simulada solicitó el foco antes de que terminara de cerrarse el selector. La captura externa mostró el campo del catálogo vacío y el botón inactivo. El programa no inició el análisis. Se corrigió `pruebas/recorrido.py` para esperar la retirada del diálogo y comprobar la página y el estado del botón en la pantalla sintética antes de enviar el siguiente clic. La repetición de principio a fin verificó siete de siete medios (`ubuntu-x11.txt`).

La prueba de menú en `arch-menu.txt` esperaba que se respetasen la cancelación, el alta voluntaria y la retirada del acceso. Se observó un único archivo con modo 0600 después de confirmar. Pasó `desktop-file-validate` con una ruta de programa con espacios. Al retirarlo quedaron cero accesos y ningún archivo en el directorio personal sintético. Se vigilaron originales, copias y catálogo sin eventos en ellos. Se realizó en una sesión local X11 en el banco.

La muestra separada contiene el caso B y la galería. Las instrucciones para repetirlos están en `EMPEZAR.md` y `START.md`. `COMPROBAR.md` resume los resultados esperados en ambos idiomas. Prueba guiada con la persona destinataria y su gestor de archivos · **No ejecutada**.
