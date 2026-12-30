# Primera comprobación en el equipo · First check on this PC

**PenguinFrameSorter 1.0-dev está pendiente de validación. Usa únicamente la muestra desechable.** Este proyecto es independiente de Arch Linux. Carece de firma oficial y de auditoría independiente. Si necesitas esas garantías, no abras el programa. Puedes leer el paquete `PenguinFrameSorter-1.0-dev-revision.tar.zst` sin ejecutar su código.

## Lista breve en español

Consulta [Empezar](EMPEZAR.md), [Seguridad](SEGURIDAD.md) y [Avisos de dependencias](AVISOS.md). Cada prueba utiliza una extracción nueva de `Muestra-PenguinFrameSorter.tar.zst` en un directorio local privado, fuera de servicios de sincronización. No es necesario guardar ni enviar los resultados. No anotes nombres de archivos, rutas, contraseñas ni datos del equipo.

| Paso | Resultado que debes observar |
|---|---|
| 1. Antes de abrir | Las sumas SHA-256 del portátil y de la muestra coinciden con una referencia que hayas podido verificar. El paquete se extrae completo, sin instalar nada ni solicitar permisos de administrador. |
| 2. Inicio | Solo se abre el lanzador **PenguinFrameSorter**. Se ve **Red bloqueada**, sin carpeta seleccionada. Revisa motores y memoria. Si el arranque se bloquea, déjalo así y consulta la guía. |
| 3. Sesión desechable | En **Solo en memoria**, abre `1 Recuento/origen` y excluye **Familia** y **Privado** en una sola operación. Conserva **Familia antigua**. El análisis completo debe contar siete rutas, cuatro contenidos y tres copias adicionales. Si la protección de memoria no está disponible, esta prueba queda pendiente. |
| 4. Cierre | Cierra la aplicación. En la prueba en memoria, las carpetas `catalogo` y `copias` siguen vacías. No debe quedar un proceso de PenguinFrameSorter. El escritorio y el propio sistema pueden mantener sus propios rastros. |
| 5. Reanudación opcional | Con otra muestra y un catálogo en disco, conserva las mismas exclusiones. Interrumpe el análisis desde la interfaz, vuelve a abrir el mismo catálogo y reanuda. Confirma la selección anterior y el recuento final. |
| 6. Copias opcionales | Antes de confirmar, `copias` está vacía. La rama privada pide autorización independiente. Si autorizas todo, comprueba **7 verificadas y 0 pendientes**. Sigue habiendo ocho medios y un documento en el origen. Si quedan privados sin autorizar, el informe indica una entrega incompleta. |
| 7. Atributos | Revisa la ficha de cada ruta. La igualdad de bytes se acredita por separado de las fechas y permisos de la copia. Un cambio de fecha de creación de la copia no sustituye la fecha de captura interna. |
| 8. GPU opcional | Con la misma muestra desechable, selecciona **Probar GPU AMD**. Solo cuenta como aceleración si la inferencia de comprobación termina bien y el motor activo indica Vulkan. Si indica CPU, no atribuyas el tiempo a la GPU. |

**Detente ante discrepancias.** No retires protecciones para completar la tabla. Conserva la muestra original y las salidas existentes, incluidas las incompletas. La pantalla de estado y esta revisión visual no demuestran por sí mismas el aislamiento de red. Las pruebas instrumentadas y los límites del laboratorio se describen en [Resultados](RESULTADOS.md). La validación en tu instalación y la revisión independiente de seguridad siguen pendientes.

## English checklist

**Pending validation. Use the disposable sample only.** This project has no official Arch signature or independent security review. If you require either, leave the launcher unopened. You can inspect the review archive as text.

Read [Start](START.md), [Safety](SAFETY.md) and [Dependency review](AVISOS.md). Extract the sample into a new local, private, unsynced directory for each run. You do not need to save or send a report. Keep file names, paths, passwords and device information private.

| Step | Expected result |
|---|---|
| 1. Before opening | Both archive hashes match a trusted reference. Extraction completes without installation or administrator privileges. |
| 2. Start | Open only **PenguinFrameSorter**. Select **English**. Check **Network blocked**, the empty source field, engines and memory. Leave a blocked startup blocked. |
| 3. Disposable session | Select **Memory only** and `1 Recuento/origen`. Exclude **Familia** and **Privado** together. Keep **Familia antigua**. Expect 7 media paths, 4 distinct contents and 3 additional copies. If the memory guard blocks the session, leave it pending. |
| 4. Close | In the memory-only run, `catalogo` and `copias` remain empty. No PenguinFrameSorter process should remain. System and desktop traces are outside the app’s control. |
| 5. Optional resume | With another sample and an on-disk catalog, interrupt the scan through the interface and reopen the same catalog. Check the exclusions and final counts. |
| 6. Optional copies | Preview leaves `copias` empty. Private output requires separate consent. With all copies authorized, expect 7 verified and 0 pending. All eight media paths and the document remain in the source. Withholding private files leaves the export incomplete. |
| 7. Attributes | Inspect the per-path report. Identical bytes and differences in file dates or permissions may coexist. A new copy creation time does not replace the embedded capture time. |
| 8. Optional GPU | Use only the disposable sample. Count Vulkan acceleration only after the inference check succeeds and the active engine confirms it. CPU results do not describe the GPU. |

**Stop on any discrepancy.** Keep protections enabled and retain the sample and any partial outputs. This visual check alone cannot establish network isolation. Instrumented laboratory tests are documented in Spanish in [Results](RESULTADOS.md). Validation on your system and independent security review are outstanding.
