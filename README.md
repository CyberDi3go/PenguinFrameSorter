<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="Pingüino en un marco fotográfico">
</p>

<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Encuentra fotos y vídeos por lo que aparece en ellos.</strong><br>
Organiza copias por temas en carpetas que puedes abrir con tu gestor de archivos.</p>
<p align="center">Un proyecto de <strong>CyberDi3go</strong> · Código propio generado íntegramente por IA</p>
<p align="center"><strong>Español</strong> · <a href="README.en.md">English</a> · <a href="manual/USO.md">Flatpak</a> · <a href="manual/EDICION.md">Pruebas</a> · <a href="NOTICE.md">Licencias</a></p>

> [!IMPORTANT]
> **1.0 · Linux x86_64** · [Guía de la edición](manual/USO.md) · [Qué se ha comprobado](manual/EDICION.md) · [Sumas de verificación](terceros/flatpak-1.0.sha256)
>
> Usa una copia local con un respaldo independiente fuera del alcance del programa. La aplicación abre el origen en solo lectura y crea archivos nuevos en el destino que autorices. Las etiquetas pueden fallar. Revisa las dudas y el informe de copias.
>
> **Qué falta por probar.** La instalación, la búsqueda con cambio de tema, las exclusiones y las copias se han comprobado con datos sintéticos en laboratorios Debian 13 y Arch Linux con X11 virtual. No se ha probado en un escritorio físico. El análisis usa la CPU, también en equipos con GPU. [Detalle de los ensayos](manual/EDICION.md).

> [!WARNING]
> **Sin garantía ni responsabilidad.** Este programa se ofrece tal cual, sin garantía de ningún tipo. En la medida permitida por la ley, CyberDi3go y quienes colaboran no responden de pérdidas de datos, daños ni otros problemas derivados de su uso. Lo usas bajo tu responsabilidad. Haz antes una copia de seguridad independiente y comprueba que se puede leer. Condiciones completas en las secciones 15 y 16 de la [GPL-3.0](COPYING).

### En tres pasos

1. **Elige una carpeta.** El menú arranca sin acceso a los medios por defecto. Concede temporalmente solo la ruta que necesitas. La pantalla inicial muestra los permisos efectivos.
2. **Busca o clasifica.** Revisa todas las exclusiones antes de comenzar. El análisis se ejecuta en tu CPU con modelos incluidos. Si un motor necesario no arranca, se detiene antes del inventario.
3. **Revisa y exporta.** Simula la salida. Comprueba los recuentos, el espacio y los avisos. Las carpetas de fotos y vídeos se pueden abrir con el gestor de archivos. El catálogo y las copias tienen autorizaciones independientes.

**Colecciones grandes.** El análisis reparte el trabajo entre hasta 16 procesos aislados, según los hilos y la RAM libre. Si organizas con una carpeta de catálogo, el progreso se guarda cada 32 archivos y se puede reanudar tras un cierre. Un archivo ilegible se anota y el resto continúa. [Consejos para colecciones grandes](manual/USO.md#colecciones-grandes).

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

### Instalar y abrir en Linux

**Versión 1.0.1.** Añade el [tamaño ajustable de la interfaz](manual/USO.md#tamaño-de-la-ventana-y-de-la-letra) para pantallas de mucha densidad y conserva todas las funciones de la 1.0, incluido el [resumen local opcional](#un-informe-sin-adjuntar-la-colección). El botón **Elegir…** abre la [ventana de carpetas de tu escritorio](manual/USO.md#abrir-una-sesión) y la pantalla de inicio dice qué falta para empezar. Los catálogos de la 1.0 siguen siendo válidos si autorizas las mismas carpetas a mano. Con **Elegir…** se crea uno nuevo. Si tienes una compilación anterior, cierra la aplicación y añade `--reinstall` a la orden de instalación. La [etiqueta `v1.0`](https://github.com/CyberDi3go/PenguinFrameSorter/tree/v1.0) apunta todavía al código de la primera edición. Las [sumas históricas](terceros/historico) se conservan.

La edición 1.0.1 para x86_64 utiliza **un único archivo de aplicación**. Incluye modelos de IA, OCR, lectores de imágenes y vídeo, guía y licencias. Se necesita Flatpak de tu distribución, una sesión local de confianza con X11 o Xwayland, seccomp y Landlock ABI 5 o superior. El gestor puede descargar la plataforma compartida Freedesktop 26.08 desde Flathub durante la instalación. La aplicación trabaja sin red. [Instalación sin conexión y requisitos](manual/USO.md#antes-de-elegir-una-carpeta).

**Distribución.** Esta revisión del repositorio publica el código, la receta y las sumas. Los archivos automáticos de código fuente de GitHub no instalan el programa. Si tienes el Flatpak, comprueba su procedencia y la suma antes de instalarlo. El proyecto es independiente de las distribuciones y carece de firma de un editor acreditado. Si necesitas esa firma, detente.

```sh
printf '%s\n' '6872a3f52b48ed748f9ff01abf60ee38024e1a6e67fce136e56896969b8545ff  PenguinFrameSorter-1.0.1-x86_64.flatpak' | sha256sum --check --strict -
```

En Arch Linux instala primero Flatpak y añade Flathub para tu usuario. Solo se usa para descargar la plataforma compartida.

```sh
sudo pacman -S --needed flatpak
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

Cuando la verificación sea correcta, instala para tu usuario y comprueba los permisos.

```sh
flatpak install --user --bundle ./PenguinFrameSorter-1.0.1-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0
```

Solo se espera el socket local `x11`. Abre la aplicación desde el menú y pulsa **Elegir…** para buscar tu carpeta de fotos. Marca que conservas otra copia y pulsa **Revisar carpetas**. El catálogo se guarda solo y la carpeta de las copias se pide al exportar. No hace falta nada más.

La carpeta elegida así se abre en solo lectura dentro de la aplicación, con Landlock y filtros de llamadas. Si además quieres que Flatpak la monte en solo lectura, o tu escritorio no ofrece esa ventana, concede las rutas a mano. Consulta las [diferencias](manual/FLATPAK.md#elegir-la-carpeta-en-la-aplicación). Para **buscar** en una carpeta concreta, sustituye el ejemplo por la ruta de tu copia sin cambiar `:ro`.

```sh
flatpak run --user '--filesystem=~/Fotos de trabajo:ro' local.pfsorter.PenguinFrameSorter//1.0
```

Para **organizar por temas**, crea primero dos carpetas privadas vacías llamadas `Catalogos` y `Copias`, separadas entre sí y fuera del origen. El programa comprueba sus nombres y permisos. Si vas a crearlas en tu carpeta personal y ambos nombres están libres, ejecuta una sola vez lo siguiente.

```sh
mkdir -m 700 -- "$HOME/Catalogos" "$HOME/Copias"
```

Si alguna ya existe, comprueba su contenido antes de continuar. Evita directorios sincronizados. Las siguientes autorizaciones duran un arranque.

```sh
flatpak run --user \
  '--filesystem=~/Fotos de trabajo:ro' \
  '--filesystem=~/Catalogos' \
  '--filesystem=~/Copias' \
  local.pfsorter.PenguinFrameSorter//1.0
```

En una unidad externa usa la ruta absoluta de la subcarpeta exacta. La [guía](manual/USO.md#abrir-una-sesión) detalla los montajes admitidos. Nunca otorgues acceso al disco entero, a `home` o a `host`. Si una protección no está disponible, el acceso queda bloqueado.

### De una muestra a carpetas verificadas

1. **Comprueba el origen.** Empieza con unos pocos archivos respaldados. Selecciona varias exclusiones y deja una carpeta de nombre parecido incluida. Para una prueba reproducible, consulta la [muestra de siete medios](manual/COMPROBAR.md).
2. **Revisa las sugerencias.** Una imagen puede tener varios temas. El filtro **Por confirmar** muestra las dudas. Los fallos de lectura o análisis requieren atención y quedan protegidos.
3. **Simula la salida.** Comprueba las rutas, los grupos de repetidas, el espacio y los avisos. Deja desmarcada la opción de año y mes para organizar solo por temas.
4. **Autoriza las copias.** El destino se confirma aparte. Un archivo existente no se sobrescribe. La verificación contrasta tamaños, SHA-256 y bytes. Comprueba también el informe de atributos antes de dar el trabajo por terminado.

![Siete rutas incluidas, cuatro contenidos distintos, tres repeticiones exactas y siete copias verificadas](assets/workflow.es.svg)

Una foto clasificada como paisaje puede salir en `Organizadas/Paisajes y viajes/lago.png` o en `Organized/Landscapes and travel/lago.png`. Solo hay una ruta principal para cada contenido. **Repetidas** conserva una copia por cada ruta adicional. Los contenidos protegidos requieren autorización expresa y se separan de los demás. Las copias conservan metadatos que pueden ser sensibles y se guardan sin cifrar.

### Buscar en una carpeta al momento

Escribe `montañas al atardecer` o `boats on a lake`, revisa las exclusiones y confirma el ámbito. Durante la búsqueda puedes cambiar la frase o ver parecidos más débiles. Las muestras permanecen ocultas hasta que elijas verlas. Editar las exclusiones descarta el índice y permite revisar el nuevo ámbito. La búsqueda directa usa memoria y prescinde del OCR y de la identificación facial. Se desactiva si no se puede descartar el intercambio de memoria a disco.

La [prueba de búsqueda instalada](manual/EDICION.md) comprueba por separado el recorrido en solo lectura y la relevancia de los resultados. Completar una búsqueda no garantiza que todas las coincidencias resulten útiles.

**Vídeos.** Se analizan fotogramas seleccionados. Un instante corto puede quedar entre dos muestras. En una [prueba con apariciones de medio segundo](pruebas/evidencia/breves.txt), el perfil Equilibrado llegó a muestrear la escena en 4 de 8 vídeos positivos. Máxima precisión lo consiguió en 6 de 8. Un resultado visual es una pista para revisar el vídeo.

### Un informe sin adjuntar la colección

Al acabar, pulsa **Ctrl+I** o abre **Informes → Resumen local (.txt)**. En la búsqueda, **Informes** abre la vista previa directamente. Se muestran intervalos de tiempo, memoria, medios procesados e incidencias. Ninguna foto ni consulta se incorpora al texto. El informe del catálogo que sí muestra rutas es privado.

Con el origen en solo lectura puedes ver el resumen. Para guardarlo, añade únicamente una carpeta privada `Catalogos` fuera del origen. Puedes mantener el perfil en memoria si la opción está disponible. [Cómo conceder ese permiso y leer las cifras](manual/USO.md#guardar-un-resumen-local-opcional).

**Guardar .txt** crea un archivo nuevo en `Catalogos/Informes PenguinFrameSorter/`. Léelo antes de compartirlo. Los intervalos revelan magnitudes de la sesión. La precisión y la exhaustividad proceden exclusivamente de valoraciones independientes de etiquetas. Una tasa con menos de 20 casos aplicables se muestra como insuficiente.

### Qué IA usa

[OpenAI CLIP ViT-B/32](https://github.com/openai/CLIP) compara imágenes y texto localmente. El clasificador combina señales visuales, reglas y, cuando se habilita, OCR de Tesseract en español e inglés. La agrupación facial opcional utiliza YuNet y SFace de OpenCV. Las decisiones de identidad requieren revisión humana. Revisa la [procedencia de modelos y bibliotecas](manual/PROCEDENCIA.md) y los [formatos admitidos](manual/FORMATOS.md).

### Qué encontró en las pruebas

Estas mediciones proceden de una evaluación anterior del mismo modelo y las mismas reglas temáticas. La búsqueda ordena por parecido. El clasificador puede proponer una etiqueta, dejarla en duda o abstenerse. Esta comparación usa dos temas del mismo conjunto público de 70 imágenes. La columna de aciertos indica cuántas de las imágenes pertinentes aparecieron.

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

### Construcción, comprobaciones y colaboración

- [Construcción y verificación de Flatpak 1.0](manual/EDICION.md) · [Procedencia de los componentes](manual/PROCEDENCIA.md) · [Inventario SPDX](terceros/flatpak-1.0.spdx.json)
- [Informes anteriores de desarrollo](manual/RESULTADOS.md) · [Avisos de dependencias](manual/AVISOS.md) · [Estado histórico](manual/ESTADO.md)
- [Revisión del historial Git](manual/GIT.md) · [Comunicar un problema de seguridad](SECURITY.md)

Para continuar el proyecto, tanto si colaboras directamente como si utilizas un asistente de programación, empieza por **[CONTINUAR.md](CONTINUAR.md)**. Después lee las [reglas de desarrollo](AGENTS.md). Para obtener el instalador a partir del código, sigue la [guía de compilación desde un clon limpio](manual/RECONSTRUIR.md). Trabaja con ejemplos sintéticos o públicos que puedan verificarse. En una incidencia, evita subir fotos, catálogos, capturas personales, nombres o rutas reales.

### Seguridad y límites

El programa no incorpora telemetría ni descarga modelos. El lanzador limita los procesos y bloquea la red antes de procesar medios. Los [ensayos de aislamiento](pruebas/evidencia/aislamiento.txt) cubren casos concretos. Hay que confiar en el sistema, el escritorio y el almacenamiento. Los clientes X11 de la misma sesión podrían observar la pantalla. Una carpeta sincronizada por otra aplicación podría exponer las copias.

La biblioteca persistente conserva datos privados. Si eliges contraseña al crearla, se cifran campos como las rutas y los vectores. Otros datos como tamaños, recuentos y números de categoría quedan visibles. Consulta [qué campos se protegen](manual/SEGURIDAD.md). Las copias conservan los metadatos de origen, incluida la ubicación si existe, y quedan sin cifrar. Flatpak conserva su instalación y puede mantener datos de su entorno. El modo en memoria es la opción para probar sin guardar una biblioteca.

Consulta el [alcance de las pruebas de la 1.0](manual/EDICION.md). Se mantiene el registro de la [incidencia de cierre anterior](CONTINUAR.md#incidencia-pendiente-de-diagnóstico). En emulación lenta, la edición anterior llegó a terminar copias sin análisis visual. El nuevo Flatpak comprueba la inferencia con una imagen sintética antes de enumerar los medios.

El [trabajo en Windows](plataformas/windows/README.md) es exploratorio. Reserva las antiguas compilaciones de desarrollo y el portable para pruebas desechables. No se han certificado todas las distribuciones, códecs, unidades o combinaciones de escritorio.

El [segundo cotejo de Debian](manual/RESULTADOS.md#segundo-cotejo-de-seguridad-del-31-de-diciembre) registró 337 avisos abiertos y uno sin determinar en 38 familias de paquetes fuente. Estas cifras actualizan la instantánea del día anterior que figura en las notas históricas. Su aplicabilidad al programa sigue en revisión.

**La precisión en una colección privada y la ausencia de vulnerabilidades no están acreditadas.** Quedan pendientes la revisión de avisos de seguridad, una auditoría independiente y pruebas en escritorios reales. Mantén una copia de seguridad independiente.

[GPL-3.0-or-later](COPYING) · Sin garantía ni responsabilidad en la medida permitida por la ley. Consulta [los avisos de terceros](NOTICE.md).
