<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="Pingüino en un marco fotográfico">
</p>

<h1 align="center">Penguin Frame Sorter</h1>

<p align="center"><strong>Organiza fotos y vídeos por temas con IA local.</strong><br>
Un proyecto de <strong>CyberDi3go</strong> · Código propio creado íntegramente por IA</p>

<p align="center"><strong>Español</strong> · <a href="README.en.md">English</a> · <a href="NOTICE.md">Autoría y licencias</a></p>

> [!WARNING]
> **En desarrollo · Solo para pruebas con archivos desechables.** La primera versión estable prevista es **1.0**. Todavía no hay un lanzamiento. Se están validando el aislamiento, las copias y la clasificación.

Una foto de un escritorio puede mostrar también un perro. Una grabación de una partida puede ser una captura y un vídeo de un juego. Penguin Frame Sorter permite encontrar cada archivo por varios temas y elegir una sola carpeta para su copia principal.

### Cómo funciona

1. **Delimita el origen.** Elige una carpeta local y excluye las ramas que quieras mantener al margen.
2. **Revisa las sugerencias.** El análisis se ejecuta en el equipo. Las coincidencias dudosas y los fallos de lectura se muestran por separado. Identificar a una persona o una mascota requiere confirmación.
3. **Simula la salida.** Revisa destinos, repeticiones y espacio necesario. El material protegido requiere autorización adicional.
4. **Crea copias verificadas.** Los originales permanecen en su sitio. La aplicación contrasta tamaños, SHA-256 y bytes. Las repeticiones exactas conservan su propia copia.

![Siete rutas incluidas, cuatro contenidos distintos, tres repeticiones exactas y siete copias verificadas](assets/workflow.es.svg)

Al elegir un tema, usa **Por confirmar** para ver solo las dudas de ese tema. Así puedes revisar, por ejemplo, las posibles fotos de perros sin mezclar las ya aceptadas por una duda sobre otra etiqueta. Antes de corregir un grupo, comprueba el contador de la selección.

### Buscar en una carpeta al momento

En **[Buscar con IA](manual/BUSCAR.md)** escribe *playa al atardecer* o *vídeos de un perro*. Elige la ruta, pulsa **Revisar exclusiones** y marca las carpetas que quieras dejar fuera, incluidos sus descendientes. También puedes pulsar **Añadir rutas** y pegar varias carpetas, una por línea. Solo al confirmar empieza el recorrido. Los resultados se ordenan a medida que llegan. Puedes cambiar de tema sin crear un catálogo en disco y abrir un vídeo en el fotograma que más se parece a tu descripción.

Con la búsqueda abierta, el selector [solo puede navegar dentro del origen](pfsorter/control.py). El programa [comprueba las exclusiones](pruebas/evidencia/exclusiones.txt) antes de empezar, al cambiar la consulta y antes de preparar o crear copias. Si descubre una sustitución, bloquea la operación. Al reabrir un catálogo, una exclusión desaparecida o sustituida [requiere revisión por separado](pruebas/evidencia/alcance.txt). No basta con confirmar el inicio.

Por privacidad, las imágenes permanecen ocultas hasta que elijas una o autorices **Mostrar página**. Si el resultado tiene varias muestras, usa **Anterior** y **Siguiente** o las flechas del teclado. **Mejor parecido** te devuelve al instante que eligió la IA. Pulsa **Editar exclusiones** para descartar los resultados y volver a delimitar la búsqueda. El buscador no guarda un historial. El índice temporal necesita memoria sin intercambio a disco. El [manual](manual/BUSCAR.md) explica los límites y qué ocurre si se llena.

Prueba con una descripción breve. Si ves pocos resultados, activa **Incluir parecidos débiles** y revisa la lista completa. El modelo puede confundir escenas. El parecido no confirma la identidad de una persona o de un animal.

### Qué IA usa

El modelo visual [CLIP ViT-B/32 de OpenAI](https://github.com/openai/CLIP) compara cada imagen y los fotogramas seleccionados con descripciones de temas preparadas de antemano. Se combinan señales visuales, texto y reglas locales. **Tesseract** busca indicios de contenido sensible en español e inglés. Al activar **Agrupar rostros**, **YuNet** detecta caras y **SFace** permite comparar parecidos sin asignar nombres. La agrupación omite los contenidos privados. No se requiere cuenta, clave de API ni conexión al usar el programa.

### Qué sale en el disco

Una simulación enseña las rutas antes de escribir las copias. Por defecto, una captura de un juego al que asignas como tema principal *Videojuegos* puede quedar en `Organizadas/Videojuegos/partida.png`. Si eliges **Carpetas en inglés**, será `Organized/Video games/partida.png`. Se conserva el nombre del archivo. La fecha es opcional. Para que la carpeta de un vídeo u otro medio protegido muestre el tema, hace falta autorizar la copia privada y activar la opción de mostrar temas. Las copias conservan también los datos sensibles incrustados.

La [tabla de formatos](manual/FORMATOS.md) distingue entre detectar, analizar y copiar. Un [ensayo con un CR2 completo y tres AVI](pruebas/evidencia/movimiento.txt) comprobó las seis copias, incluidas dos repeticiones. En las [pruebas de interrupción](pruebas/evidencia/cortes.txt) se protegieron las salidas ya verificadas y se rechazó heredar permisos o cambiar de idioma al reanudar el plan.

### Qué encontró en las pruebas

En un [ensayo de búsqueda con 81 imágenes](pruebas/evidencia/buscar-equipos.txt), «capturas de pantalla» recuperó 31 de los 32 casos conocidos y añadió seis coincidencias incorrectas. «Equipos informáticos» devolvió 27 de 37 junto con una coincidencia incorrecta. «Videojuegos» omitió los cuatro casos y devolvió dos imágenes equivocadas.

En la [prueba de clasificación](pruebas/evidencia/monitores.txt) con esas mismas imágenes, el clasificador acertó con 21 de las 28 fotos nuevas de aparatos y propuso revisar las otras siete. Dos fotos recibieron además una etiqueta incorrecta de videojuego. La [búsqueda y las etiquetas](manual/BUSCAR.md#qué-encontró-la-búsqueda-directa) siguen criterios distintos. La muestra es pequeña. Revisa los resultados antes de copiar.

### Encontrar una escena en un vídeo

Al filtrar por un tema, el visor puede abrir el vídeo en la primera muestra que coincide con ese tema, una vez que autorizas la vista. En [16 clips de prueba](pruebas/evidencia/cortes-fauna.txt), el motor muestreó los 48 tramos y las 16 vistas coincidieron con la consulta directa por tiempo. Los clips se construyeron con fotos. El muestreo puede omitir escenas breves y confundir temas.

### Revisar el código

| Componente | Dónde empezar |
| --- | --- |
| Ventana, idioma y temas | [Interfaz](pfsorter/interfaz.py) · [Inglés](pfsorter/ingles.py) |
| Inventario y contenido | [Recorrido](pfsorter/inventario.py) · [Análisis](pfsorter/medios.py) · [Privacidad](pfsorter/privacidad.py) |
| Operaciones sobre archivos | [Rutas](pfsorter/rutas.py) · [Simulación](pfsorter/planes.py) · [Copias](pfsorter/exportar.py) |
| Barreras de Linux | [Lanzador](seguridad/lanzar.c) · [Filtros](seguridad/barrera.c) · [Flatpak](plataformas/flatpak/recinto.py) |

Este primer avance permite revisar el núcleo. El empaquetado, los ensayos y las guías de construcción se incorporan por etapas. No ejecutes módulos sueltos. El aislamiento depende del lanzador y de la compilación completa.

### Límites de la prueba

La precisión depende del contenido y del equipo. Las copias mantienen los datos incrustados, incluida la ubicación si existe. El destino queda sin cifrar. La selección de un catálogo persistente conserva los datos de trabajo entre sesiones. Usa únicamente almacenamiento local sin sincronización y un escritorio de confianza.

[GPL-3.0-or-later](COPYING) · Sin garantía en la medida permitida por la ley. Consulta [los avisos de terceros](NOTICE.md).
