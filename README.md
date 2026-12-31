<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="Pingüino en un marco fotográfico">
</p>

<h1 align="center">Penguin Frame Sorter</h1>

<p align="center"><strong>Organiza fotos y vídeos por temas con IA local.</strong><br>
Un proyecto de <strong>CyberDi3go</strong> · Código propio creado íntegramente por IA</p>

<p align="center"><strong>Español</strong> · <a href="README.en.md">English</a> · <a href="NOTICE.md">Autoría y licencias</a></p>

> [!WARNING]
> **En desarrollo · Solo para pruebas con archivos desechables.** La primera versión estable prevista es **1.0**. Todavía no hay un lanzamiento. Se están validando el aislamiento, las copias y la clasificación.
>
> El portable de Arch completó las pruebas de búsqueda, exclusiones y copias con datos sintéticos. En Flatpak hubo [dos cierres anómalos en emulación](manual/RESULTADOS.md#cierres-en-el-invitado-debian), uno con código 107. Aún se investiga la causa. Lee la [última revisión de dependencias](manual/RESULTADOS.md#segundo-cotejo-de-seguridad-del-31-de-diciembre) antes de probar.

[Probar en Linux](#probar-en-linux) · [Buscar](#buscar-en-una-carpeta-al-momento) · [Mediciones](#qué-encontró-en-las-pruebas) · [Seguridad](manual/SEGURIDAD.md) · [Desarrollo](CONTINUAR.md)

Una foto del mar puede formar parte de un viaje y mostrar también a varias personas. Un vídeo de una partida puede ser una grabación de pantalla. Encuentra cada archivo por varios temas y elige una sola carpeta para su copia principal. El orden inicial es por **contenido**. Añadir la fecha es opcional.

| Quiero… | Dónde empezar | Qué queda al cerrar |
| --- | --- | --- |
| Encontrar fotos o vídeos ahora | [Buscar con IA](manual/BUSCAR.md) | La aplicación descarta la consulta y su índice en memoria |
| Ensayar sin crear un catálogo | [Solo en memoria](manual/EMPEZAR.md) | Se descartan el perfil y las decisiones de esa sesión |
| Retomar otro día, revisar dudas o comparar repetidas | [Biblioteca](manual/EMPEZAR.md) | Un catálogo en la carpeta elegida, con contraseña opcional |
| Ver las fotos ordenadas desde mi gestor de archivos | [Simular y exportar copias](manual/EMPEZAR.md) | Una carpeta nueva de copias verificadas y su manifiesto |

Empieza en español y modo oscuro. Elige **English** antes de abrir la biblioteca. Puedes cambiar al tema claro durante la sesión. Los nombres de tus archivos no se traducen.

### Cómo funciona

1. **Delimita el origen.** Elige una carpeta local y excluye las ramas que quieras mantener al margen.
2. **Revisa las sugerencias.** El análisis se ejecuta en el equipo. Las coincidencias dudosas y los fallos de lectura se muestran por separado. Identificar a una persona o una mascota requiere confirmación.
3. **Simula la salida.** Revisa destinos, repeticiones y espacio necesario. El material protegido requiere autorización adicional.
4. **Crea copias verificadas.** Los originales permanecen en su sitio. La aplicación contrasta tamaños, SHA-256 y bytes. Las repeticiones exactas conservan su propia copia.

![Siete rutas incluidas, cuatro contenidos distintos, tres repeticiones exactas y siete copias verificadas](assets/workflow.es.svg)

Al elegir un tema, usa **Por confirmar** para ver solo las dudas de ese tema. Así puedes revisar, por ejemplo, las posibles fotos de perros sin mezclar las ya aceptadas por una duda sobre otra etiqueta. Antes de corregir un grupo, comprueba el contador de la selección.

### Probar en Linux

Esta rama contiene código en desarrollo. GitHub no distribuye una versión instalable. Las [instrucciones de construcción](manual/COMPILAR.md) indican las entradas verificadas necesarias para preparar los archivos sin red. No ejecutes archivos Python sueltos. El aislamiento requiere la compilación completa y su lanzador.

| Variante | Permisos y requisitos |
| --- | --- |
| [Flatpak x86_64](manual/FLATPAK.md) | CPU. Necesita Landlock ABI 5 o superior, seccomp y X11 local o Xwayland. Instala el entorno base y la aplicación desde dos archivos locales. Sin acceso general al directorio personal |
| [Portable x86_64](manual/EMPEZAR.md) | Sin instalación. Permite indicar carpetas locales independientes. Necesita las funciones de aislamiento descritas en la guía. Se ha probado en entornos de laboratorio de Arch, Debian 13 y Ubuntu 24.04 |
| [Windows](plataformas/windows/README.md) | Investigación de aislamiento y rutas. No existe todavía una aplicación para instalar en Windows |

**Prueba de Flatpak sin descargas.** Sigue primero la [guía de verificación](manual/COMPROBAR.md) y comprueba la procedencia de ambos archivos y sus sumas por un canal de confianza. Si la protección falla, detente. Los paquetes de desarrollo carecen de firma de un editor reconocido y no se publican en Flathub. Las [sumas de ensayo](terceros/ensayo.sha256) permiten contrastar las descargas con esta revisión. La [guía del archivo conjunto](manual/LEEME-FLATPAK.txt) explica cómo probar ambos paquetes y la muestra con una sola descarga.

```sh
flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-Base-1.0-dev-x86_64.flatpak
flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-1.0-dev-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev
```

Flatpak expone tres directorios dedicados **antes** de que se elija una subcarpeta. Crea los tres en una cuenta de prueba. El primero es de solo lectura y los otros dos admiten escritura. El lector del programa se restringe además al origen elegido. Usa la muestra artificial, sin mover tu archivo personal.

```text
~/PenguinFrameSorter/
├── Originales/       ← solo el contenido de «1 Recuento/origen»
├── Catalogos/        ← vacío al empezar
└── Copias/           ← vacío al empezar
```

Abre la aplicación desde el menú. Comprueba el aislamiento. En la prueba de recuento excluye `Familia` y `Privado` y deja incluida `Familia antigua`. Deben aparecer siete rutas, cuatro contenidos principales y tres copias exactas adicionales. **Simular** no inicia la exportación. Si confirmas las copias de esta muestra, [comprueba los siete nombres, tamaños y sumas](manual/RESULTADOS.md#verificar-las-siete-copias-de-la-muestra). La [guía de Flatpak](manual/FLATPAK.md) explica los permisos, las limitaciones y la desinstalación.

### Buscar en una carpeta al momento

En **[Buscar con IA](manual/BUSCAR.md)** escribe *playa al atardecer* o *vídeos de un perro*. Elige la ruta, pulsa **Revisar exclusiones** y marca las carpetas que quieras dejar fuera, incluidos sus descendientes. También puedes pulsar **Añadir rutas** y pegar varias carpetas, una por línea. Solo al confirmar empieza el recorrido. Los resultados se ordenan a medida que llegan. Puedes cambiar de tema sin crear un catálogo en disco y abrir un vídeo en el fotograma que más se parece a tu descripción.

Con la búsqueda abierta, el selector [solo puede navegar dentro del origen](pruebas/evidencia/buscador.txt). El programa [comprueba las exclusiones](pruebas/evidencia/exclusiones.txt) antes de empezar, al cambiar la consulta, antes de una vista previa y antes de preparar o crear copias. Si descubre una sustitución, bloquea la operación. Al reabrir un catálogo, una exclusión desaparecida o sustituida [requiere revisión por separado](pruebas/evidencia/alcance.txt). No basta con confirmar el inicio.

Por privacidad, las imágenes permanecen ocultas hasta que elijas una o autorices **Mostrar página**. Si el resultado tiene varias muestras, usa **Anterior** y **Siguiente** o las flechas del teclado. **Mejor parecido** te devuelve al instante que eligió la IA. Pulsa **Editar exclusiones** para descartar los resultados y volver a delimitar la búsqueda. El buscador no guarda un historial. El índice temporal necesita memoria sin intercambio a disco. El [manual](manual/BUSCAR.md) explica los límites y qué ocurre si se llena.

Prueba con una descripción breve. Si ves pocos resultados, activa **Incluir parecidos débiles** y revisa la lista completa. El modelo puede confundir escenas. El parecido no confirma la identidad de una persona o de un animal.

### Qué IA usa

El modelo visual [CLIP ViT-B/32 de OpenAI](https://github.com/openai/CLIP) compara cada imagen y los fotogramas seleccionados con descripciones de temas preparadas de antemano. Se combinan señales visuales, texto y reglas locales. **Tesseract** busca indicios de contenido sensible en español e inglés. Al activar **Agrupar rostros**, **YuNet** detecta caras y **SFace** permite comparar parecidos sin asignar nombres. La agrupación omite los contenidos privados. No se requiere cuenta, clave de API ni conexión al usar el programa.

### Qué sale en el disco

Una simulación enseña las rutas antes de escribir las copias. Por defecto, una captura de un juego al que asignas como tema principal *Videojuegos* puede quedar en `Organizadas/Videojuegos/partida.png`. Si eliges **Carpetas en inglés**, será `Organized/Video games/partida.png`. Se conserva el nombre del archivo. La fecha es opcional. Para que la carpeta de un vídeo u otro medio protegido muestre el tema, hace falta autorizar la copia privada y activar la opción de mostrar temas. Las copias conservan también los datos sensibles incrustados.

La [tabla de formatos](manual/FORMATOS.md) distingue entre detectar, analizar y copiar. Un [ensayo con un CR2 completo y tres AVI](pruebas/evidencia/movimiento.txt) comprobó las seis copias, incluidas dos repeticiones. En las [pruebas de interrupción](pruebas/evidencia/cortes.txt) se protegieron las salidas ya verificadas y se rechazó heredar permisos o cambiar de idioma al reanudar el plan.

### Qué encontró en las pruebas

**Buscar con IA.** En un [lote de 70 imágenes](pruebas/evidencia/buscar-juegos.txt), «videojuegos» encontró **16 de 20** capturas de juegos que se habían reservado para probar el buscador. Incluyó por error una imagen y dejó fuera cuatro. Los otros ejemplos eran diez capturas de programas y cuarenta controles compartidos con la prueba siguiente.

En [81 imágenes](pruebas/evidencia/buscar-equipos.txt), «capturas de pantalla» recuperó **31 de 32** y añadió seis coincidencias incorrectas. «Equipos informáticos» devolvió **27 de 37** y una coincidencia incorrecta. Para «videojuegos», el ajuste de la descripción del tema mejoró los resultados de la [prueba inicial](pruebas/evidencia/buscar-equipos-previo.txt) de cero a tres aciertos sobre cuatro. Ambas pruebas devolvieron dos imágenes equivocadas.

**Etiquetado de la biblioteca.** El clasificador usa otros criterios. Esta tabla muestra las [etiquetas automáticas de esas mismas 81 imágenes](pruebas/evidencia/monitores.txt). Una imagen puede tener varios temas. La última columna reúne todas las sugerencias pendientes. La columna anterior muestra cuántas de esas sugerencias eran correctas.

| Tema | Aciertos automáticos | Falsos positivos | Aciertos posibles al revisar | Dudas totales |
| --- | ---: | ---: | ---: | ---: |
| Capturas | 27/32 | 0 | 3 | 4 |
| Equipos | 29/37 | 0 | 8 | 9 |
| Juegos | 3/4 | 2 | 1 | 11 |

En concreto, el clasificador acertó con 21 de las 28 fotos nuevas de aparatos y propuso revisar las otras siete. Dos fotos recibieron además una etiqueta incorrecta de videojuego. Son ensayos pequeños. Consulta el [informe completo](manual/RESULTADOS.md) y [cómo se mide el buscador](manual/BUSCAR.md#qué-encontró-la-búsqueda-directa) antes de extrapolar los resultados.

**¿Qué cambia al usar la biblioteca?** Probamos las dos funciones con las [mismas 70 imágenes](pruebas/evidencia/juegos.txt) del primer ensayo de búsqueda. Un juego cuenta también como captura. FP significa falsos positivos. Las dudas requieren revisión antes de aceptar la etiqueta.

| Tema | Aciertos de búsqueda | FP de búsqueda | Aciertos automáticos | FP automáticos | Positivas en duda | Dudas totales |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Capturas | 29/30 | 6 | 28/30 | 0 | 2 | 3 |
| Equipos | 20/28 | 1 | 21/28 | 0 | 7 | 10 |
| Juegos | 16/20 | 1 | 13/20 | 2 | 3 | 12 |

Para encontrar la captura de una partida, empieza por **Buscar con IA**. En este lote, el buscador encontró tres juegos más que el etiquetado automático. Al revisar las doce dudas de la biblioteca se podían recuperar tres aciertos. Cuatro juegos quedaron fuera de ese filtro incluso contando las dudas. Si falta un resultado, prueba otra descripción o amplía la lista del buscador.

### Encontrar una escena en un vídeo

Al filtrar por un tema, el visor puede abrir el vídeo en la primera muestra que coincide con ese tema, una vez que autorizas la vista. En [16 clips de prueba](pruebas/evidencia/cortes-fauna.txt), el motor muestreó los 48 tramos y las 16 vistas coincidieron con la consulta directa por tiempo. Los clips se construyeron con fotos. El muestreo puede omitir escenas breves y confundir temas.

En otra [prueba con apariciones de medio segundo](pruebas/evidencia/breves.txt), el buscador llegó a muestrear la escena buscada en **4/8** vídeos positivos con el perfil Equilibrado y en **6/8** con Máxima precisión. Que la escena esté en una muestra no garantiza que la IA la reconozca.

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

**La precisión en una colección privada y la ausencia de vulnerabilidades no están acreditadas.** Quedan pendientes la revisión de avisos de seguridad, una auditoría independiente y pruebas en escritorios reales. Mantén una copia de seguridad independiente.

[GPL-3.0-or-later](COPYING) · Sin garantía en la medida permitida por la ley. Consulta [los avisos de terceros](NOTICE.md).
