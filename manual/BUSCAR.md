# Buscar fotos y vídeos por tema

[English](#english) · [Proyecto](../README.md) · [Formatos](FORMATOS.md)

> **1.0-dev · Pendiente de validación.** Practica con copias desechables en una carpeta local sin sincronización. No uses documentos personales ni la única copia de un recuerdo.

## Dos maneras de encontrar algo

| Si quieres… | Elige | Qué utiliza |
| --- | --- | --- |
| Explorar una carpeta por lo que aparece en las imágenes, sin preparar un catálogo | **Buscar con IA** | Píxeles y una descripción escrita por ti. CLIP local ordena por parecido. |
| Combinar decisiones, temas, personas confirmadas y filtros de una colección ya analizada | **Biblioteca** | Etiquetas y datos del catálogo. Sirve para revisar lotes y preparar copias. |

En ambos casos se mantienen las exclusiones del perfil activo. Una búsqueda visual no asigna identidades, no modifica las etiquetas y no crea carpetas de salida.

## Prueba una búsqueda

1. Abre **Buscar con IA** en el lateral. Prueba `playa al atardecer`, `perro junto al ordenador` o `vídeos de paisajes`. Una descripción breve de lo visible funciona mejor que una pregunta. No incluyas datos confidenciales. El modelo visual entiende mejor el inglés. Un vocabulario local adapta expresiones frecuentes del español. Si obtienes pocos resultados, prueba otras palabras o una frase breve en inglés.
2. En **Buscar dentro de**, elige una carpeta concreta. En Flatpak debe estar dentro de `~/PenguinFrameSorter/Originales`. En el portable el selector comprueba la ruta local. Escribir una ruta no inicia la búsqueda.
3. Pulsa **Revisar exclusiones**. Expande solo las ramas necesarias. Marca una carpeta o selecciona varias con Ctrl o Mayús y elige **Excluir selección**. Cada raíz excluye todo su contenido, a cualquier profundidad. Revisa la lista de la derecha. Por ejemplo, excluir `Archivo` deja incluida `Archivo antiguo`. El filtro del árbol solo busca entre las carpetas que has mostrado.
4. Escoge el perfil de análisis y revisa el número de procesos. **Máxima precisión** examina más momentos por vídeo y puede añadir un encuadre central a las imágenes alargadas. Lleva más tiempo. Pulsa **Buscar** y confirma el alcance. Hasta ese momento solo se ha preparado la navegación, sin analizar imágenes.
5. Observa los contadores durante el recorrido. **Pausa** detiene el avance entre pasos. Un lector ya iniciado puede terminar. Al reanudar, las posiciones pueden cambiar según se descubran coincidencias mejores.
6. Selecciona **Solo fotos**, **Solo vídeos** o **Fotos y vídeos**. Los términos de tipo en la consulta pueden ajustar el filtro inicial. La aplicación analiza ambos tipos dentro del alcance autorizado para que después puedas cambiar de filtro sin repetir el trabajo.
7. Abre **Ver foto** o **Ver vídeo** para comprobar una coincidencia. El visor indica la ruta relativa al origen y, si existe, el instante de la muestra más cercana. Si hay varios instantes, **Anterior** y **Siguiente** recorren las muestras en orden temporal. También sirven las flechas izquierda y derecha. **Mejor parecido** vuelve a la muestra elegida por la IA. La lista cubre solo algunos fotogramas, sin sonido. Una escena breve puede quedar entre dos muestras.

### Excluir carpetas sin desplegar el árbol

Pulsa **Añadir rutas** y escribe o pega una carpeta por línea. Puedes indicar rutas relativas al origen o rutas absolutas dentro de él. Si otra aplicación guarda o sincroniza tu portapapeles, usa el teclado o las casillas del árbol. No uses comodines, enlaces ni rutas de red.

En el primer ejercicio de la muestra puedes escribir estas tres líneas.

```text
Familia
Privado
Familia/Fondo
```

Pulsa **Añadir a exclusiones**. Deben aparecer **dos raíces**. `Familia` ya protege `Familia/Fondo`. `Familia antigua` sigue incluida. Si quitas la exclusión superior, revisa y marca de nuevo las subcarpetas que quieras dejar fuera.

- Se comprueban las raíces sin enumerar su interior. Si falla una raíz, no se aplica el lote. El límite es de 65.536 caracteres por entrada y hasta 4.096 carpetas, sujeto al tamaño total del perfil. Usa el árbol para nombres con caracteres especiales.
- La lista final de la derecha determina las excepciones. En una búsqueda nueva sin catálogo debes revisarla en cada sesión. Al pasar directamente desde una colección abierta puedes conservar su origen y exclusiones. Se pide confirmación antes de cerrar la colección.
- Si se detecta que otra carpeta sustituyó a una raíz seleccionada, el programa detiene el inicio. Vuelve a elegir el origen y revisa qué rutas quieres excluir. El [ensayo de sustituciones](../pruebas/evidencia/exclusiones.txt) incluye diez cambios. Abarca la selección, el paso del catálogo al buscador, la navegación, una nueva consulta, la apertura de imágenes y detalles, el cambio de muestra de un vídeo y las dos fases de las copias.

En el árbol se muestran hasta 1.000 carpetas de cada nivel por petición. **Más carpetas** carga la siguiente página de esa rama. El filtro actúa sobre los nombres que ya has cargado. Si sabes la ruta exacta, puedes excluirla sin abrir sus carpetas superiores en el árbol.

Si al reabrir el catálogo aparece **Cambios por revisar**, se bloquean el árbol, el análisis y el paso al buscador. La opción más conservadora es cerrar y restablecer las carpetas en el disco. Para usar la nueva distribución, selecciona las entradas señaladas a la derecha y pulsa **Revisar seleccionadas**. Confirma **Retirar del perfil** solo si reconoces el cambio. La retirada afecta a las exclusiones. Los archivos siguen donde estaban. **Antes de iniciar**, vuelve a marcar todas las ubicaciones que deban quedar fuera, incluidas las antiguas si ahora tienen otro nombre.

### Por qué están ocultas las imágenes

La búsqueda directa no espera a terminar el inventario de duplicados ni comprueba qué conjuntos contienen información sensible. Por eso protege **todos** los resultados. Para ver un grupo pulsa **Mostrar página** y confirma. Se muestran hasta doce imágenes durante dos minutos como máximo en ese mosaico. Pulsa **Ocultar** antes de compartir pantalla. Cambiar de página, modificar la consulta o desactivar la ventana de la aplicación también oculta el grupo. La vista individual se cierra con **Ocultar**, con Esc, al desactivar la aplicación o cuando pasan dos minutos desde que la abriste. Si sigue activo el temporizador del mosaico, se aplica también el plazo más corto.

Una página revelada conserva sus elementos aunque entren más resultados. Usa **Actualizar** para volver al inicio del orden más reciente. Cualquier página nueva requiere permiso para mostrar sus imágenes. Una exclusión nueva invalida las vistas y los permisos anteriores.

### Afinar el resultado

El [vocabulario local](../pfsorter/frases.py) adapta 664 formas y 103 expresiones, entre ellas `capturas de pantalla`, `comida y bebida` y `equipos informáticos`. Los [controles de texto](../pruebas/evidencia/vocabulario.txt) comprueban qué palabras recibe el modelo. El buscador acepta temas fuera de esa lista, conserva las palabras desconocidas y puede interpretar mal un término ambiguo. Es una ayuda para el inglés de CLIP, con cobertura limitada.

- La primera lista muestra los parecidos más cercanos según un umbral de revisión. **Incluir parecidos débiles** amplía la lista al resto del material analizado, ordenado por similitud. Puede mostrar archivos que no tengan relación con el tema. El número de resultados no mide la precisión.
- Escribe otro tema y pulsa **Buscar** o Intro. Puede reordenar lo ya procesado durante el recorrido. Mantiene representaciones visuales de los píxeles en RAM, independientes del texto leído en las imágenes. Este modo no ejecuta OCR. Tampoco busca palabras en nombres, EXIF o subtítulos.
- Pulsa **Editar exclusiones** para detener la búsqueda, descartar los resultados y volver al árbol. Revisa la lista y confirma otra vez. Se vuelve a leer solo el nuevo alcance. **Cerrar búsqueda** descarta la sesión. Al empezar desde cero revisa de nuevo las excepciones. No hay un historial de sesiones de búsqueda.
- Si pasas desde una colección abierta, la aplicación avisa de que la va a cerrar y propone revisar ese mismo origen y sus exclusiones. Cerrar una colección solo en memoria pierde sus correcciones. Las decisiones guardadas en un catálogo de disco siguen en él.

Una vez elegido el origen para buscar, el selector solo permite navegar dentro de él. Para cambiar a otro origen, cierra la búsqueda. El [control de permisos](../pfsorter/control.py) también intenta salir del origen mediante solicitudes internas, sin pulsar los botones.

**Si otra aplicación cambia una carpeta**, vuelve a elegir el origen y comprueba la lista. El selector contrasta la identidad del origen al desplegar sus ramas. Al enviar otra frase, el programa comprueba las raíces excluidas antes de reutilizar el índice en memoria. Si detecta una sustitución, bloquea la operación y retira los resultados. La misma comprobación protege la simulación y el inicio de una copia. Mantén el árbol sin cambios durante toda la sesión.

## Alcance y límites técnicos

El proceso de texto recibe la consulta por un canal local y comprueba el vocabulario `bpe.gz` y los pesos de CLIP. Dos formulaciones del tema generan una dirección visual. Las consultas genéricas de capturas y equipos reciben además ejemplos de texto ya calculados. Las descripciones más largas mantienen sus propios detalles. El motor compara las muestras con esa dirección y descuenta el 60 % de su similitud media con 69 descripciones generales. El máximo de las muestras decide la posición de cada ruta. El corte indicativo es `0.125` en esa escala relativa. No representa una probabilidad. El muestreo puede saltarse escenas breves y una descripción compuesta puede encontrar solo uno de sus elementos. Los archivos repetidos pueden aparecer varias veces. El programa no decide si dos archivos son idénticos en este recorrido.

El origen sigue siendo de solo lectura y cada vista vuelve a comprobar la identidad del archivo. La búsqueda directa usa un lector aislado y no requiere un catálogo en disco. No se ofrece si no se puede descartar el intercambio de RAM a disco. El usuario debe tener en cuenta la hibernación, las capturas del escritorio y otros servicios ajenos al programa. Ningún modelo recibe acceso a una carpeta de medios.

| Límite | Comportamiento |
| --- | --- |
| 120 caracteres, hasta 32 palabras y capacidad del codificador | Una consulta excesiva requiere una frase más breve. |
| De 256 a 768 MiB para descriptores visuales, según perfil y memoria detectada | Si se agota, continúa el tema en curso. Para pedir otro hay que iniciar un nuevo recorrido desde las exclusiones. |
| 128 MiB de presupuesto para fichas y hasta 300.000 resultados | Si se rebasa, se interrumpe la búsqueda y se pide acotar el origen. |
| Memoria total del programa | Incluye además modelos, procesos, interfaz, buffers y estructuras del intérprete. Los contadores del índice no miden el consumo total. |

El límite que ves al elegir el perfil corresponde al índice de descriptores. El consumo crece según llegan las muestras. **Ahorro** usa hasta 256 MiB. Si al abrir el programa se detectan al menos 8 GiB disponibles teniendo en cuenta el grupo de control de Linux, **Equilibrado** y **Máxima precisión** admiten 512 MiB. **Máxima precisión** permite 768 MiB si se detectan al menos 12 GiB. La estimación inicial puede cambiar con la carga del equipo. Sin una medida adecuada se conservan los 256 MiB. La representación de cada imagen tiene la misma precisión en los tres tamaños.

Los [controles del lector](../pfsorter/control.py) y la [prueba de escala simulada](../pruebas/evidencia/buscar-ram.txt) miden aspectos distintos. En la prueba simulada se generaron fichas para 180.000 fotos y 20.000 vídeos. Con una muestra por vídeo se ordenaron 200.000 descriptores en 5,1 segundos. Con siete muestras por vídeo se ordenaron 320.000 en 7,9 segundos. Se midió el cambio de tema hasta obtener la primera página con los vectores en memoria. Los tiempos dependen del equipo y excluyen abrir los archivos, cargar CLIP, codificar la frase y analizar imágenes reales.

### Comprobaciones de privacidad

En el [ensayo de cierre y cancelación](../pruebas/evidencia/buscar-privacidad.txt) se enviaron frases aleatorias al motor, se cambió de consulta y se pidieron vistas de foto y vídeo. Otra sesión se pausó y canceló. Se vigilaron dos exclusiones y un descendiente. Se cotejaron contenido, atributos y estructura de los directorios. Una traza en memoria examinó las escrituras habituales, las llamadas para abrir archivos, crear procesos y usar sockets, además de las salidas del programa. Los canales privados entre procesos transportan la consulta.

También se usaron [un diario de Arch y un receptor syslog desechables](../pruebas/evidencia/buscar-diario.txt), con mensajes de control para confirmar la recepción. No se encontraron las frases en las salidas o escrituras examinadas ni en esos registros. Estas pruebas se realizaron en Linux con datos artificiales y un cliente de ensayo. No cubren aplicaciones que graben la pantalla o el teclado, el portapapeles del escritorio ni un sistema comprometido. No escribas contraseñas ni datos sensibles en el buscador.

## Qué encontró la búsqueda directa

| Material | Consulta | Aciertos / cercanos | FP | FN | Precisión | Exhaustividad | Primeros N | AP | Tramo |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Equipos | capturas de pantalla | 31/37 | 6 | 1 | 83,8% | 96,9% | 28/32 | 0,9711 | — |
| Equipos | equipos informáticos | 27/28 | 1 | 10 | 96,4% | 73,0% | 34/37 | 0,9816 | — |
| Equipos | videojuegos | 0/2 | 2 | 4 | 0,0% | 0,0% | 0/4 | 0,0994 | — |

El lote [Equipos](../pruebas/evidencia/buscar-equipos.txt) mezcla 28 fotos nuevas de aparatos, 41 ejemplos de paquetes de Debian y doce controles de fauna. Es la misma reserva que se utilizó para clasificar equipos. Entre los primeros 37 resultados de «equipos informáticos» acertó 34, pero con el corte inicial solo devolvió 27 correctos. En «videojuegos» no acertó con ninguno de los cuatro ejemplos y devolvió dos incorrectos. Una partida también puede ser una captura.

**Cercanos** utiliza el corte inicial. FP y FN cuentan los falsos positivos y los positivos omitidos. La precisión es la fracción correcta de la lista cercana. La exhaustividad mide cuántos positivos entraron en ella. **Primeros N** cuenta aciertos entre las primeras N posiciones de la lista completa, con N igual al número de positivos conocidos. **AP** es la media de la precisión acumulada en cada posición con un positivo, sin aplicar el corte. **Tramo** cuenta cuántos vídeos que contenían el tema se abrieron en un segmento correcto.

Las mediciones de búsqueda evalúan el orden ante una frase. Las mediciones de clasificación evalúan las etiquetas automáticas. Los dos usos tienen criterios distintos. Encontrar todas las fotos de un tema en una muestra pequeña no garantiza que estén todas las de otra colección.

## English

[Español](#buscar-fotos-y-vídeos-por-tema) · [Project](../README.en.md) · [Formats](FORMATS.md)

> **1.0-dev · Validation pending.** Practice on disposable copies in a local folder with synchronization disabled. Keep personal documents and irreplaceable files out of the trial.

### Two ways to search

| Goal | Choose | How it works |
| --- | --- | --- |
| Explore a folder by visual content without a saved catalog | **AI search** | Local CLIP ranks the pixels by similarity to a short description you type. |
| Combine previous decisions, topics, confirmed people and filters for an analyzed collection | **Library** | Uses catalog tags and fields for batch review and planning copies. |

Both respect exclusions in the active profile. Visual search leaves labels alone, assigns no identities and creates no output folders.

### Try a search

1. Select **AI search** in the sidebar. Try `beach at sunset`, `dog next to a computer` or `videos of landscapes`. Describe what you can see in a few words. Avoid confidential details. CLIP generally works best in English. A local vocabulary covers common Spanish expressions. Rephrase in English if necessary.
2. Under **Search within**, choose one folder. Flatpak uses folders under `~/PenguinFrameSorter/Originales`. The portable picker checks the local path. Typing a path does not start a search.
3. Click **Review exclusions**. Expand only the branches you need. Check a folder or select several with Ctrl or Shift and click **Exclude selected**. Each excluded root covers all its descendants. Check the list on the right. Excluding `Archive` leaves `Archive old` included. The tree filter looks only through folders you have displayed.
4. Choose an analysis profile and check the process count. **High accuracy** samples more video moments and can add a central crop to wide or tall images. It takes longer. Click **Search** and confirm the scope. Until then the program prepares navigation without analyzing media.
5. Watch the counters as the scan progresses. **Pause** takes effect between steps. Readers already running may finish. As more results arrive the order can change.
6. Choose **Photos only**, **Videos only** or **Photos and videos**. Media words in the query can set the initial filter. Search analyzes both kinds within the approved scope so you can switch filters without repeating work.
7. Select **View photo** or **View video** to check one result. The viewer shows the path relative to the source and, when available, the time of the closest sample. If there is more than one sample, use **Previous** and **Next** or the left and right arrow keys to step through them in time order. **Best match** returns to the sample chosen by the model. The viewer shows selected frames without sound. Short events can fall between samples.

### Exclude folders without expanding the tree

Click **Add paths** and type or paste one folder per line. Use paths relative to the source or full paths inside it. If other software saves or syncs your clipboard, type the names or use the tree checkboxes. Avoid patterns, links and network locations.

Try these three lines with the first sample.

```text
Familia
Privado
Familia/Fondo
```

Click **Add to exclusions**. You should see **two roots**. `Familia` already covers `Familia/Fondo`. `Familia antigua` remains included. If you remove a parent exclusion, review and reselect any children you still want to omit.

- The controller checks root identities without listing their contents. An invalid root prevents the entire batch from being applied. Enter up to 65,536 characters at once. The limit of 4,096 folders also depends on total profile size. Use the tree for names with special characters.
- Review the final list on the right. A fresh search without a catalog starts with a new list. If switching directly from an open collection, you can keep its source and exclusions. You must confirm before closing the collection.
- If the program detects a replacement directory at the same path, it blocks the scan. Select the source again and review exclusions. The [replacement test](../pruebas/evidencia/exclusiones.txt) covers ten changes during selection, switching from a catalogue to search, browsing, changing queries, opening images and details, stepping through a video and both copy stages.

The tree displays up to 1,000 folders per request at each level. **More folders** loads the next page of that branch. The filter only matches names already loaded. If you know the exact path, you can exclude it without expanding its parents in the tree.

If you see **Changes to review** when reopening a catalog, the tree, scan and switch to search are locked. The safest option is to close the app and restore the folders on disk. To use the new layout, select the flagged entries on the right and click **Review selected**. Confirm **Remove from selection** only if you recognize the change. This removes exclusions and leaves all files in place. **Before starting**, exclude every location to protect again, including any folders that have moved or been renamed.

### Why the images are hidden

Direct search does not wait for a complete duplicate inventory or check which sets contain sensitive items. It treats **all** results as private. Click **Show page** and confirm to view up to twelve previews for up to two minutes in the grid. Click **Hide** before sharing your screen. Changing pages, editing the query or switching away from the application also hides the grid. Click **Hide** or press Esc to close an individual preview. It also closes when you switch away from the application or two minutes after it opens. If the grid timer is running, the earlier deadline applies.

A revealed page keeps the same items as new results arrive. Click **Refresh** to return to the start of the latest ranking. A new page requires fresh permission to show images. Updating exclusions invalidates the previous results and viewing permissions.

### Refining the results

The [local vocabulary](../pfsorter/frases.py) handles 664 Spanish forms and 103 expressions, including `capturas de pantalla`, `comida y bebida` and `equipos informáticos`. [Text tests](../pruebas/evidencia/vocabulario.txt) check which words reach the model. You can also search for other subjects. Unknown words remain in the prompt and the model may misread ambiguous terms. This limited vocabulary is designed for the English text encoder in CLIP.

- The initial list uses a review threshold. **Include weak matches** extends the ranking to the rest of the analyzed files, which may be unrelated to the topic. The result count cannot measure accuracy.
- Enter another topic and press **Search** or Enter. Search can reorder material already processed while the scan continues. In-memory visual descriptors come directly from pixels. Search skips OCR and does not look up words in filenames, EXIF or subtitles.
- **Edit exclusions** stops the scan, discards results and returns to the tree. Review the list and confirm again to scan only the new scope. **Close search** discards the session. Review exclusions again when starting from scratch. There is no search session history.
- Switching from an open collection prompts you to close it and review the same source and exclusions. Closing a memory-only collection loses its corrections. Decisions saved in a disk catalog remain there.

After selecting a search source, the picker can only browse within it. Close the search to choose a different source. The [permission check](../pfsorter/control.py) also tries leaving that scope using internal requests, bypassing the buttons.

**If another application changes a folder**, choose the source again and check the list. When you expand a branch, the picker verifies the source identity. Before reusing the RAM index for another query, the app checks the excluded roots. If it detects a replacement, it blocks the operation and clears the results. The same check applies before planning or starting a copy. Keep the tree unchanged throughout the session.

### Technical scope and limits

A local channel sends the phrase to a text process that checks the `bpe.gz` vocabulary and CLIP weights. Two formulations produce a query vector. Short, generic queries for screenshots or hardware also use precomputed text examples. Longer descriptions keep their specific wording. The engine compares each sample with that vector and subtracts 60% of the sample's mean similarity to 69 general descriptions. The best sample ranks each path. The provisional cutoff is `0.125` on that relative scale. This is not a probability. Sampling can miss brief events. A compound description may match only one of its elements. Duplicate paths can appear separately. This pass does not check for byte identity.

The source is read-only. Each preview rechecks file identity. Direct search uses an isolated reader and requires no disk catalog. It is unavailable when disk-backed swap cannot be ruled out. Consider hibernation, desktop capture and unrelated services. No model is given access to a folder of media.

| Limit | Behavior |
| --- | --- |
| 120 characters, up to 32 words and the text encoder's capacity | Excessive input requires a shorter phrase. |
| 256 to 768 MiB for visual descriptors, based on the profile and detected memory | If exceeded, the current query continues. Another topic needs a new scan from the exclusions screen. |
| 128 MiB budget for records and up to 300,000 results | Exceeding either limit interrupts search and requests a narrower scope. |
| Total app memory | Includes models, workers, UI, buffers and interpreter data structures. The index counters cover only part of the total. |

The profile screen shows a descriptor budget. The index grows as samples arrive. **Low resource use** allows 256 MiB. If startup detects at least 8 GiB available after accounting for the Linux control group, **Balanced** and **High accuracy** allow 512 MiB. **High accuracy** allows 768 MiB with at least 12 GiB available. System load can change after startup. If measurement is unavailable the cap stays at 256 MiB. All three budgets use the same numerical precision per descriptor.

The [reader checks](../pfsorter/control.py) and the [simulated scale run](../pruebas/evidencia/buscar-ram.txt) measure different things. The simulation generated entries for 180,000 photos and 20,000 videos. Sorting 200,000 descriptors with one sample per video took 5.1 seconds. With seven samples per video, sorting 320,000 took 7.9 seconds. We timed a change of topic through the first page of results with vectors already in memory. Timings depend on the machine and exclude opening files, loading CLIP, encoding a phrase and processing real images.

### Privacy checks

The [close and cancel test](../pruebas/evidencia/buscar-privacidad.txt) sent random phrases to the engine, changed the query and requested photo and video previews. Another session was paused and cancelled. It monitored two excluded roots and a descendant, then compared directory structure, file contents and attributes. An in-memory trace checked common writes, file opens, process launches and socket calls alongside program output. The private interprocess channels carry the query by design.

[An isolated Arch journal and syslog receiver](../pruebas/evidencia/buscar-diario.txt) used control messages to verify reception. The checks found no phrase in the monitored output, writes or logs. These Linux tests used artificial data and a test client. They do not cover desktop clipboard managers, screen or keyboard recording software or a compromised system. Keep passwords and sensitive information out of search.

### What direct search found

| Input | Query | Correct / close | FP | FN | Precision | Recall | Top N | AP | Segment |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hardware | capturas de pantalla | 31/37 | 6 | 1 | 83.8% | 96.9% | 28/32 | 0.9711 | — |
| Hardware | equipos informáticos | 27/28 | 1 | 10 | 96.4% | 73.0% | 34/37 | 0.9816 | — |
| Hardware | videojuegos | 0/2 | 2 | 4 | 0.0% | 0.0% | 0/4 | 0.0994 | — |

The [Hardware test](../pruebas/evidencia/buscar-equipos.txt) combines 28 new device photos, 41 examples from Debian packages and twelve wildlife controls. This is the same holdout used for hardware classification. The queries mean screenshots, computer equipment and video games. For computer equipment 34 of the first 37 entries were correct, but only 27 correct matches met the default cutoff. For video games both close matches were incorrect and the search missed all four relevant examples. A game can also be a screenshot.

**Close** uses the initial cutoff. FP counts false positives and FN counts missed positives. Precision is the fraction correct among close matches. Recall is the fraction of all known positives in that group. **Top N** counts correct results within the first N ranks in the full list, where N is the number of known positives. **AP** is average precision across all ranks with a positive, before applying a cutoff. **Segment** counts positive videos whose best sample belonged to a correct scene.

Search tests evaluate how a phrase ranks results. Automatic labeling uses separate criteria. Finding every example in a small set offers no assurance of full recall on another collection.
