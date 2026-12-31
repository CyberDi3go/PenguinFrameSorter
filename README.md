<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="Pingüino en un marco fotográfico">
</p>

<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Encuentra fotos y vídeos por lo que aparece en ellos.</strong><br>
Organiza copias por temas en carpetas que puedes abrir con tu gestor de archivos.</p>
<p align="center">Un proyecto de <strong>CyberDi3go</strong> · Código propio generado íntegramente por IA</p>
<p align="center"><strong>Español</strong> · <a href="README.en.md">English</a> · <a href="manual/FLATPAK.md">Flatpak</a> · <a href="manual/RESULTADOS.md">Pruebas</a> · <a href="NOTICE.md">Licencias</a></p>

> [!WARNING]
> **1.0-dev · Desarrollo experimental.** Prueba únicamente con material sintético desechable. La primera versión estable prevista es **1.0**. Este repositorio publica el código en desarrollo. No hay un lanzamiento estable firmado. Revisa las [limitaciones conocidas](manual/ESTADO.md), los [avisos de seguridad](manual/AVISOS.md) y el [informe de pruebas](manual/RESULTADOS.md).

Una imagen llamada `IMG_0427.JPG` puede mostrar una montaña al atardecer. Con **Buscar con IA** puedes describir la escena aunque no recuerdes el nombre ni la fecha. Con la **Biblioteca** puedes revisar temas y repeticiones, corregir las propuestas y preparar una carpeta de salida.

Los ejemplos son ficticios. Los ensayos emplean datos sintéticos o conjuntos públicos documentados. Los temas disponibles, las búsquedas de evaluación y los nombres de prueba no describen a ninguna persona.

### Elige cómo trabajar

| Objetivo | Función | Qué queda al cerrar |
| --- | --- | --- |
| Localizar una escena | [Buscar con IA](manual/BUSCAR.md) | Se descartan la consulta y el índice temporal |
| Explorar una muestra pequeña | [Solo en memoria](manual/EMPEZAR.md) | Se descartan el perfil y las decisiones de la sesión |
| Continuar otro día | Biblioteca con catálogo | Se conserva el catálogo local elegido. El cifrado de campos es opcional |
| Ver las fotos ordenadas fuera de la aplicación | Simular y exportar copias | Se conservan las copias nuevas y sus manifiestos |

La interfaz empieza en español y modo oscuro. Puedes elegir inglés y tema claro. El idioma de las carpetas exportadas se configura por separado.

### Probar en Linux

| Edición | Requisitos y alcance |
| --- | --- |
| [Flatpak x86_64](manual/FLATPAK.md) | Un archivo para la aplicación y sus modelos. CPU, Landlock ABI 5 o superior, seccomp y X11 local o Xwayland. Sin permisos de carpetas personales por defecto |
| [Portable x86_64](manual/EMPEZAR.md) | Variante de laboratorio sin instalación. El selector tiene una vista más amplia para validar rutas. Consulta el [aislamiento](manual/SEGURIDAD.md) |
| [Windows](plataformas/windows/README.md) | Investigación sobre aislamiento y rutas. No hay un instalador para Windows |

El repositorio incluye [instrucciones de construcción](manual/COMPILAR.md). Si dispones de un paquete de ensayo, autentica su procedencia y contrasta el SHA-256 con una referencia de confianza. Una suma que viaja con la descarga solo permite detectar daños o diferencias. La aplicación es independiente de las distribuciones y de Flathub.

**Comprueba el archivo.** Desde la carpeta de descarga, verifica el paquete con la [suma de esta revisión](terceros/ensayo.sha256). Si aparece un error o la procedencia no es de confianza, detente.

```sh
printf '%s\n' 'f16f3c7766ecf407c0f3992d3a9390c1616634535a7bc59a9330f4d70a406535  PenguinFrameSorter-1.0-dev-x86_64.flatpak' | sha256sum --check --strict -
```

**Instalación para tu usuario.** Abre el archivo con un gestor compatible o usa estas órdenes desde el directorio de descarga. El gestor puede necesitar descargar la plataforma compartida Freedesktop 26.08 desde Flathub. La aplicación funciona sin red. Para una [instalación sin conexión](manual/FLATPAK.md#si-necesitas-instalar-sin-conexión), comprueba primero que esa plataforma ya está instalada.

```sh
flatpak install --user --bundle ./PenguinFrameSorter-1.0-dev-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev
```

El único permiso esperado es el socket local `x11`. Para el primer ensayo, sigue la [guía de carpetas exactas](manual/FLATPAK.md#autorizar-la-carpeta-exacta). Puedes abrir la aplicación sin darle acceso a archivos personales. Para buscar concede solo lectura al origen exacto. Para guardar el catálogo o exportar, concede por separado cada carpeta de escritura necesaria. El ejemplo temporal de la guía no crea permisos permanentes.

### De una muestra a carpetas verificadas

1. **Comprueba el origen.** Usa la [muestra de siete medios](manual/COMPROBAR.md). Excluye `Lote` y `Reserva`. Deja incluida `Lote adicional`. Revisa las exclusiones antes del análisis.
2. **Revisa las sugerencias.** Una imagen puede tener varios temas. El filtro **Por confirmar** muestra las dudas. Los fallos de lectura o análisis requieren atención y quedan protegidos.
3. **Simula la salida.** Comprueba las rutas, los grupos de repetidas, el espacio y los avisos. Deja desmarcada la opción de año y mes para organizar solo por temas.
4. **Autoriza las copias.** El destino se confirma aparte. Un archivo existente no se sobrescribe. La verificación contrasta tamaños, SHA-256 y bytes. Comprueba también el informe de atributos antes de dar el trabajo por terminado.

![Siete rutas incluidas, cuatro contenidos distintos, tres repeticiones exactas y siete copias verificadas](assets/workflow.es.svg)

Una foto clasificada como paisaje puede salir en `Organizadas/Paisajes y viajes/lago.png` o en `Organized/Landscapes and travel/lago.png`. Solo hay una ruta principal para cada contenido. **Repetidas** conserva una copia por cada ruta adicional. Los contenidos protegidos requieren autorización expresa y se separan de los demás. Las copias conservan metadatos que pueden ser sensibles y se guardan sin cifrar.

### Buscar en una carpeta al momento

Escribe `montañas al atardecer` o `boats on a lake`, revisa las exclusiones y confirma el ámbito. Durante la búsqueda puedes cambiar la frase o ver parecidos más débiles. Las muestras permanecen ocultas hasta que elijas verlas. Editar las exclusiones descarta el índice y permite revisar el nuevo ámbito. La búsqueda directa usa memoria y prescinde del OCR y de la identificación facial. Se desactiva si no se puede descartar el intercambio de memoria a disco.

El [ensayo con el Flatpak instalado](manual/RESULTADOS.md#dos-búsquedas-con-un-solo-permiso) completó dos consultas seguidas con un único permiso de lectura. El verificador confirmó que se leyeron los siete medios permitidos y no detectó accesos en las dos exclusiones, el catálogo ni el destino.

**Vídeos.** Se analizan fotogramas seleccionados. Un instante corto puede quedar entre dos muestras. En una [prueba con apariciones de medio segundo](pruebas/evidencia/breves.txt), el perfil Equilibrado llegó a muestrear la escena en 4 de 8 vídeos positivos. Máxima precisión lo consiguió en 6 de 8. Un resultado visual es una pista para revisar el vídeo.

### Qué IA usa

[OpenAI CLIP ViT-B/32](https://github.com/openai/CLIP) compara imágenes y texto localmente. El clasificador combina señales visuales, reglas y, cuando se habilita, OCR de Tesseract en español e inglés. La agrupación facial opcional utiliza YuNet y SFace de OpenCV. Las decisiones de identidad requieren revisión humana. Revisa la [procedencia de modelos y bibliotecas](manual/PROCEDENCIA.md) y los [formatos admitidos](manual/FORMATOS.md).

### Qué encontró en las pruebas

La búsqueda ordena por parecido. El clasificador puede proponer una etiqueta, dejarla en duda o abstenerse. Esta comparación usa dos temas del mismo conjunto público de 70 imágenes. La columna de aciertos indica cuántas de las imágenes pertinentes aparecieron.

| Tema | Aciertos de búsqueda | Falsos positivos en búsqueda | Aciertos automáticos | Falsos positivos automáticos | Pendientes de revisión |
| --- | ---: | ---: | ---: | ---: | ---: |
| Capturas de pantalla | 29/30 | 6 | 28/30 | 0 | 3 |
| Equipos electrónicos | 20/28 | 1 | 21/28 | 0 | 10 |

Las siete fotos de equipos que quedaron sin etiqueta automática estaban entre las diez pendientes de revisión. Estos resultados describen esa muestra. Para ver todas las categorías, errores y condiciones de cada prueba, consulta las [mediciones de búsqueda](manual/BUSCAR.md#qué-encontró-la-búsqueda-directa) y el [informe del clasificador](manual/RESULTADOS.md).

### Colecciones grandes

Haz el primer ensayo con un lote pequeño. **Solo en memoria** tiene un límite de 5.000 entradas y 128 MiB de catálogo. Un catálogo persistente permite retomar el trabajo. Antes de exportar, reserva espacio para las copias, las repeticiones y los archivos asociados. El tiempo depende de los contenidos únicos, el disco, la resolución, la duración de los vídeos y el procesador. Los ensayos de recuento o de búsqueda sobre vectores ya preparados no miden cuánto tardará la primera clasificación.

En el [ensayo de 200.000 rutas](manual/RESULTADOS.md#prueba-de-200000-rutas-en-la-interfaz-actual) se comprobó el árbol completo al cerrar y al reanudar. Las dos carpetas excluidas no registraron accesos. Las rutas correspondían a ocho imágenes repetidas. Para estimar el tiempo de tu primera clasificación, usa una muestra desechable con imágenes y vídeos distintos.

### Revisar el código

| Componente | Dónde empezar |
| --- | --- |
| Ventana, idioma y temas | [Interfaz](pfsorter/interfaz.py) · [Inglés](pfsorter/ingles.py) |
| Inventario y contenido | [Recorrido](pfsorter/inventario.py) · [Análisis](pfsorter/medios.py) · [Privacidad](pfsorter/privacidad.py) |
| Operaciones sobre archivos | [Rutas](pfsorter/rutas.py) · [Simulación](pfsorter/planes.py) · [Copias](pfsorter/exportar.py) |
| Barreras de Linux | [Lanzador](seguridad/lanzar.c) · [Filtros](seguridad/barrera.c) · [Flatpak](plataformas/flatpak/recinto.py) |

### Desarrollo y revisión independiente

- [Compilación sin red](manual/COMPILAR.md) · [Procedencia de modelos y dependencias](manual/PROCEDENCIA.md) · [Inventario SPDX](terceros/inventario.spdx.json)
- [Estado por requisito](manual/ESTADO.md) · [Resultados y fallos observados](manual/RESULTADOS.md) · [Avisos de dependencias](manual/AVISOS.md)
- [Revisión del historial Git](manual/GIT.md) · [Comunicar un problema de seguridad](SECURITY.md)

Para continuar el proyecto, tanto si colaboras directamente como si utilizas un asistente de programación, empieza por **[CONTINUAR.md](CONTINUAR.md)**. Después lee las [reglas de desarrollo](AGENTS.md). Trabaja con ejemplos sintéticos o públicos que puedan verificarse. En una incidencia, evita subir fotos, catálogos, capturas personales, nombres o rutas reales.

### Límites de la prueba

El programa no incorpora telemetría ni descarga modelos. El lanzador limita los procesos y bloquea la red antes de procesar medios. Los [ensayos de aislamiento](pruebas/evidencia/aislamiento.txt) cubren casos concretos. Hay que confiar en el sistema, el escritorio y el almacenamiento. Los clientes X11 de la misma sesión podrían observar la pantalla. Una carpeta sincronizada por otra aplicación podría exponer las copias.

La biblioteca persistente conserva datos privados. Si eliges contraseña al crearla, se cifran campos como las rutas y los vectores. Otros datos como tamaños, recuentos y números de categoría quedan visibles. Consulta [qué campos se protegen](manual/SEGURIDAD.md). Las copias conservan los metadatos de origen, incluida la ubicación si existe, y quedan sin cifrar. Flatpak conserva su instalación y puede mantener datos de su entorno. El modo en memoria es la opción para probar sin guardar una biblioteca.

**Antes de probar el paquete**, consulta [qué ocurrió al cerrar](CONTINUAR.md#incidencia-pendiente-de-diagnóstico) y los [controles de esta entrega](manual/RESULTADOS.md#comprobaciones-tras-restringir-las-carpetas). Una compilación anterior de Flatpak terminó de forma anómala después de exportar. Los cambios de cierre superaron [96 pruebas de ventana](manual/RESULTADOS.md#96-cierres-de-la-ventana-con-los-componentes-de-esta-revisión) y necesitan validación en escritorios reales.

En los [dos ensayos del Flatpak instalado](manual/RESULTADOS.md#flatpak-instalado-en-máquinas-virtuales) se verificaron las siete copias de la muestra y el cierre fue correcto. **En cada prueba, cuatro rutas quedaron en fallo de análisis visual** con CPU emulada. El programa conservó esos archivos.

Con CPU nativa, el [Flatpak instalado en User-mode Linux](manual/RESULTADOS.md#flatpak-con-cpu-nativa-en-user-mode-linux) completó dos ensayos sobre la misma muestra. En ambos se verificaron **7/7 copias, cero fallos de análisis, cero eventos en exclusiones y cierre correcto**. El portable con X11 y Xwayland también dio cero fallos de análisis. Estos recuentos indican si el motor terminó su trabajo. Para valorar el acierto de las etiquetas, revisa las [mediciones por tema](#qué-encontró-en-las-pruebas).

El [segundo cotejo de Debian](manual/RESULTADOS.md#segundo-cotejo-de-seguridad-del-31-de-diciembre) registró 337 avisos abiertos y uno sin determinar en 38 familias de paquetes fuente. Estas cifras actualizan la instantánea del día anterior que figura en las guías incluidas. Su aplicabilidad al programa sigue en revisión.

**La precisión en una colección privada y la ausencia de vulnerabilidades no están acreditadas.** Quedan pendientes la revisión de avisos de seguridad, una auditoría independiente y pruebas en escritorios reales. Mantén una copia de seguridad independiente.

[GPL-3.0-or-later](COPYING) · Sin garantía en la medida permitida por la ley. Consulta [los avisos de terceros](NOTICE.md).
