# Corregir sugerencias y comprobar resultados · Reviewing suggestions

## Español

**Prueba pendiente de validación. Usa solo los dibujos desechables de la muestra.** Antes de empezar, lee la [lista de comprobación](COMPROBAR.md). Si necesitas una aplicación con firma oficial o una auditoría independiente, deja el programa cerrado. Puedes leer el ejercicio sin ejecutarlo.

### Prepara la galería

Usa una extracción nueva de `Muestra-PenguinFrameSorter.tar.zst`. En `Prueba PenguinFrameSorter/2 Galería` elige `origen`, activa **Solo en memoria** si está disponible y confirma que usas datos de prueba. En esta modalidad perderás los cambios al salir. Si necesitas repetir el análisis conservando las decisiones, elige en otra sesión la carpeta vacía `catalogo` situada junto a `origen`. Es un catálogo persistente.

Excluye **Lote** y **Reserva**. Conserva **Lote adicional**. Elige **Toda la selección** y **Ahorro**. El recuento debe mostrar 28 rutas de medios, 26 contenidos y 2 copias adicionales. Si no coincide, revisa las carpetas antes de continuar. **No necesitas exportar.**

Abre **Biblioteca**. Haz doble clic para comprobar el nombre y usa **Rutas y componentes** si hay varias copias. Cierra el visor antes de seleccionar varias entradas con Ctrl. Un marcador privado oculta el contenido. Ábrelo solo si estás en una pantalla privada. Algunos equipos pueden proteger más dibujos.

### 1 · Reserva cuatro escenas para comprobar la categoría Loro

1. En **Informes → Calidad por categoría**, comprueba que la fila **Loro** empieza con N igual a 0 y guiones en los resultados.
2. En la biblioteca, selecciona juntos `Alas de limón.png`, `Cielo.png` y `Sombra.png`. Pulsa **Etiquetar**, elige **Loro** y cambia la segunda lista a **Reservar para evaluar la IA**. Pulsa **Sí corresponde**.
3. Selecciona solo `Visita.png`, que muestra otra ave. Repite el paso anterior con **No corresponde**. Vuelve a elegir la opción de reserva cada vez que abras el cuadro.
4. Vuelve al informe. Espera **N = 4** y **Fuera = 0**. Las tres respuestas positivas se reparten entre **Aciertos** y **Omitidos**. Solo la otra ave puede aportar un falso positivo. Con **Filtros → Evaluación → Con ejemplos reservados** puedes encontrar los ejemplos. Retira ese filtro antes de continuar.

Las reservas dejan intactas las sugerencias. Cuatro dibujos permiten comprobar el recuento, aunque ofrecen muy poca información sobre el rendimiento con fotografías.

### 2 · Compara ilustraciones de referencia

- Selecciona `Figura A.png` y `Figura C.png`. La primera imagen puede aparecer representada por `Vista adicional.png`. Las dos rutas de esa imagen idéntica cuentan como un único ejemplo.
- En **Etiquetar**, elige **Perro de referencia → Corregir las sugerencias → Sí corresponde**. Selecciona después solo `Figura B.png`, el dibujo de otro perro, y usa **No corresponde** para la misma categoría. Una decisión sobre la identidad es distinta de una etiqueta general **Perro**.
- Para ensayar el descarte de referencias, reserva ahora `Figura A.png` como positivo de **Perro de referencia**. El informe de esa categoría debería mostrar **N = 0** y **Fuera = 1**. La corrección previa lo excluye de la medición.
- Pulsa **↶** una vez para retirar la última reserva, otra para deshacer la corrección negativa y una tercera para retirar juntas las dos positivas. Si no hiciste otros cambios, los cuatro ejemplos de **Loro** seguirán reservados.

Para probar referencias en un catálogo guardado, conserva las correcciones y vuelve a analizar. Hacen falta al menos dos contenidos positivos públicos distintos para sugerir una identidad de mascota. Añadir ejemplos negativos parecidos ayuda a descartar coincidencias dudosas. El ajuste utiliza referencias locales y mantiene las decisiones manuales. Las sugerencias de identidad quedan como candidatas hasta que las confirmes. Una corrección no retira por sí sola el bloqueo preventivo del contenido.

### 3 · Interpreta el informe

| Columna | Cómo leerla |
|---|---|
| N | Contenidos distintos evaluables de esta categoría, incluidos los negativos. |
| Aciertos, Falsos +, Omitidos | Positivos bien aceptados, negativos aceptados por error y positivos sin aceptar. |
| Precisión | De todo lo aceptado, qué parte era correcta. |
| Exhaustividad | De todos los positivos, qué parte se aceptó. |
| Pendientes | Proporción de candidatas o análisis incompletos. Si eran positivos también cuentan como omitidos. |
| Fuera | Correcciones, referencias ya usadas o escenas relacionadas detectadas que se excluyen del cálculo. |

Un guion indica que falta un denominador. Un cero es un resultado medido. Para evitar que el informe parezca mejor de lo que es, mantén todas las versiones, ráfagas y recortes de una escena en el mismo grupo, incluso si la aplicación no detecta la relación. Si cambias umbrales a partir del informe, utiliza otras escenas para la siguiente evaluación.

**Todo el filtro** abarca otras páginas y pide confirmación. **Decidir → Apartar** cambia una marca reversible. No borra ningún original ni excluye sus copias de una exportación completa. Cierra la prueba en memoria y confirma el descarte de la sesión. Las carpetas `catalogo` y `copias` de la muestra deben seguir vacías si nunca elegiste guardar ni exportar.

### Si solo ves marcadores privados

1. Entra en **Revisión privada** y escribe `personas`, `perro` o `loro` en el buscador. Pulsa **Buscar**. La consulta incluye las sugerencias pendientes, también cuando faltan nombres y no se ha activado la agrupación de rostros.
2. En un entorno donde nadie más pueda ver la pantalla, abre un resultado o pulsa **Revisar página** y lee la confirmación. **Abrir página** muestra el conjunto visible temporalmente. Cierra la revisión para volver a los marcadores. Si filtras por un tema concreto, la vista de vídeo intenta mostrar el primer instante muestreado con evidencia de ese tema. El tiempo de la miniatura es una pista. Revisa también el resto del vídeo.
3. Para buscar dudas en general, elige **Por revisar**. La detección de una posible persona y la identificación manual de alguien en la sección **Personas** son funciones distintas. Las imágenes protegidas quedan fuera de la agrupación facial.
4. Si hay demasiadas coincidencias, combina el término con el filtro de tipo o una categoría. Si faltan resultados, elimina los filtros y revisa también **Sin clasificar** y **No se pudo analizar**. Una textura puede parecer texto al OCR. No desactives protecciones para intentar sacar la foto de la vista privada.

## English

**Pending validation. Use the disposable drawings only.** Read the [first-run checklist](COMPROBAR.md) first. If you require an official signature or an independent audit, leave the program closed. You can read through this exercise without running the app.

### Prepare the gallery

Extract `Muestra-PenguinFrameSorter.tar.zst` to a fresh folder. Select **English** before opening a catalog. Under `Prueba PenguinFrameSorter/2 Galería` choose `origen` and enable **Memory only** if available. Confirm that you are using test data. Closing this session discards your changes. To keep decisions across scans, use a separate session with the empty `catalogo` folder next to `origen`. This creates a persistent catalog.

Exclude **Lote** and **Reserva**. Keep **Lote adicional**. Choose **Entire selection** and **Low resource use**. Expect 28 media paths, 26 distinct contents and 2 additional copies. Check your folders if the counts differ. **No export is needed.**

Open **Library**. Double-click to check a name. Use **Paths and components** for items with multiple copies. Close the viewer before selecting several items with Ctrl. Open private placeholders only on a private screen. Some systems may protect more drawings than others.

### 1 · Hold out four examples for Parrot

1. Open **Reports → Accuracy by category**. Find **Parrot**. Expect N to be 0 with dashes in the results.
2. In the library, select `Alas de limón.png`, `Cielo.png` and `Sombra.png` together. Click **Tag**, choose **Parrot** and change the second list to **Reserve for AI evaluation**. Click **Applies**.
3. Select only `Visita.png`, which shows a different bird. Repeat the previous step using **Does not apply**. Select the evaluation option each time you open the dialog.
4. Check the report again. Expect **N = 4** and **Excluded = 0**. **True +** and **Missed** should add up to three. Only the other bird can count as a false positive. Use **Filters → Evaluation → With held-out examples** to find them. Clear the filter before continuing.

These answers leave suggestions unchanged. Four drawings are enough to check the counts. They tell you little about accuracy with photographs.

### 2 · Compare reference illustrations

- Select `Figura A.png` and `Figura C.png`. The first image may appear as `Vista adicional.png`. Both paths to the same content count as one example.
- Click **Tag** and choose **Reference dog → Correct suggestions → Applies**. Then select only `Figura B.png`, the drawing of a different dog, and choose **Does not apply** for the same category. A decision about identity is separate from the general **Dog** label.
- To check that references are excluded, mark `Figura A.png` as a positive evaluation example for **Reference dog**. Expect **N = 0** and **Excluded = 1** in that row. The previous correction keeps it out of the measurement.
- Click **↶** once to remove the last evaluation answer, again to undo the negative correction and a third time to undo both positives together. If you made no other changes, the four **Parrot** evaluation examples remain.

To try references in a saved catalog, keep your corrections and run the analysis again. A pet identity suggestion requires at least two distinct public positive examples. Similar negative examples help rule out uncertain matches. Local references inform suggestions. Manual decisions remain in effect. Confirm each suggested identity yourself. A correction alone does not lift a precautionary privacy block.

### 3 · Read the report

| Column | Meaning |
|---|---|
| N | Distinct eligible examples in this category, including negatives. |
| True +, False +, Missed | Correctly accepted positives, incorrectly accepted negatives and positives that were not accepted. |
| Precision | Share of accepted items that were correct. |
| Recall | Share of all positives that were accepted. |
| Pending | Share of candidates or incomplete analyses. A pending positive also counts as missed. |
| Excluded | Corrections, previously used references or detected related scenes omitted from scoring. |

A dash means the denominator is missing. Zero is a measured result. Keep every version, burst and crop of a scene in the same group, even when the app misses the connection. If you change thresholds based on this report, evaluate again with fresh scenes.

**All results** includes other pages and asks for confirmation. **Decide → Set aside** changes a reversible catalog mark. It never deletes originals or excludes copies from a full export. Close the memory-only trial and confirm that the session should be discarded. The sample’s `catalogo` and `copias` folders should still be empty if you never saved or exported.

### If the gallery shows only private placeholders

1. Open **Private review**. Type `people`, `dog` or `parrot` and click **Search**. Search includes tentative suggestions even when names are missing and face grouping is disabled.
2. On a private screen, open an individual result or click **Review page** and read the confirmation. **Open page** shows the current set temporarily. Close the private review to return to the placeholders. With a topic filter applied, the video preview tries to show the earliest sampled moment supporting that topic. The time shown with the thumbnail is a hint. Review the rest of the video too.
3. Choose **To review** for uncertain items across the catalog. A suggestion that a person appears in an image is separate from the manual identification workflow in **People**. Face grouping excludes protected images.
4. For a narrower list, combine the search with a media type or a category. If results are missing, clear filters and check **Unclassified** and **Analysis failed** as well. Textures may trigger the OCR safeguard. Keep the protections enabled.
