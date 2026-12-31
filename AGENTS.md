# Penguin Frame Sorter · Cómo continuar el proyecto / Developer and AI handoff

## Primero / Read first

**ES** Empieza con [CONTINUAR.md](CONTINUAR.md). Conserva cada original y respeta las exclusiones antes que nada. Después vienen el aislamiento local, la contabilidad exacta y la verificación de copias, la precisión visual y el rendimiento. Usa datos inventados o los ejemplos públicos verificados y separados para las pruebas de calidad. La colección de una persona queda fuera de las tareas de desarrollo. [Estado](manual/ESTADO.md), [resultados A–K](manual/RESULTADOS.md), [seguridad](manual/SEGURIDAD.md), [formatos](manual/FORMATOS.md) y [construcción](manual/COMPILAR.md) son la referencia técnica.

**EN** Start with [CONTINUAR.md](CONTINUAR.md). Preserve every original and honor exclusions first. Then prioritize containment, exact accounting and copy verification, visual quality and performance, in that order. Use synthetic fixtures or the separate verified public samples for quality tests. Personal collections are out of scope. See [status](manual/STATUS.md), [results A–K](manual/RESULTS.md), [safety](manual/SAFETY.md), [formats](manual/FORMATS.md) and [build instructions](manual/BUILD.md).

### Propiedad y publicación / Ownership and publication

[Revisión del código y del historial / Code and history review](manual/GIT.md)

- **ES** Proyecto de CyberDi3go. La rama de desarrollo es `main`. El Flatpak **1.0.1** tiene su propia [receta y comprobaciones](manual/EDICION.md). El identificador `1.0-dev` distingue las pruebas. Comprueba los permisos, la visibilidad y el destino antes de subir cambios autorizados. No fuerces el historial, crees etiquetas o lanzamientos ni cambies la visibilidad sin autorización específica.
- **EN** A CyberDi3go project. The development branch is `main`. The **1.0.1** Flatpak has a dedicated [build and test record](manual/EDICION.md#english). `1.0-dev` identifies test builds. Verify permissions, visibility and destination before an authorized push. Force pushes, tags, releases and visibility changes each require separate authorization.
- **ES / EN** Solo código, documentación, licencias, inventarios y resultados revisados de laboratorio. / Only reviewed project code, documentation, licenses, manifests and laboratory results belong in Git. Never include personal paths, media, OCR samples extracted from user files, hashes of private files, models, catalogs, tokens, crash dumps, local logs, build outputs or chat history. Keep development tools and tests out of the production runtime.

- **ES** Usa ejemplos impersonales y de alcance general. No atribuyas consultas, categorías ni material de prueba al autor. No transcribas conversaciones. Conserva el nombre público del proyecto y la atribución solicitada. El paquete instalable no incluye material de ensayo.
- **EN** Use general-purpose, impersonal examples. Never attribute queries, labels or test fixtures to the author. Do not copy chat transcripts. Preserve the public project name and attribution. Test fixtures do not belong in the installable app.

## Recorrido del programa / Runtime map

Las rutas de Python de la tabla son relativas a `pfsorter/`. Las claves internas están en español. / Python paths below are relative to `pfsorter/`. Internal identifiers use Spanish.

| Entrada / Entry | ES | EN |
|---|---|---|
| `seguridad/lanzar.c`, `entrada.c`, `filtro.h`, `barrera.c` | Lanzador ELF estático, integridad, entorno reducido, límites, filtros y espacios de nombres. Coteja el núcleo completo. La segunda etapa PIE restaura los límites y carga la biblioteca Python con un único guion fijo | Static ELF entry, integrity checks, minimal environment, resource limits, syscall filters and namespaces. The static launcher verifies the core. The PIE second stage restores limits and loads the Python library with one fixed script |
| `inicio.py` → `control.ejecutar` | El supervisor crea la interfaz, el asignador y el analista. `Control.resolver` controla las transiciones y la autorización de rutas. `base.py` proporciona IPC y descriptores | Supervisor creates UI, allocator and analysis service. `Control.resolver` mediates state transitions and path access. `base.py` provides bounded IPC and file descriptor handling |
| `interfaz.Ventana`, `estilo.Puente`, `seleccion.py` | Portada, selector local, árbol bajo demanda, perfiles, exclusiones y progreso de Qt | Qt start page, local picker, lazy tree, profiles, exclusions and progress |
| `rutas.py`, `control.Control.validar` | Verifica montajes, ancla ubicaciones, comprueba ascendencia y evita solapamientos. `lector` limita la navegación al ámbito autorizado | Validate mounts, anchor locations, check ancestry, reject overlaps. `lector` confines traversal to the authorized scope |
| `almacen.py`, `motor.Motor` | Un solo escritor de SQLite. `Cofre` protege campos privados. El modo en RAM carece de destino. El motor gestiona la sesión y delega operaciones | Single SQLite writer. `Cofre` protects private fields. Memory-only sessions have no export destination. The engine manages the session and dispatches operations |
| `inventario.Inventario`, `formatos.py` | Registra rutas y omisiones, confirma igualdad, identifica componentes, analiza, elige representantes y propaga privacidad | Inventory paths and omissions, confirm equality, associate components, analyze, choose representatives and propagate privacy |
| `medios.py`, `decodificar.py`, `seguridad/video.c` y `jxl.c` | Hijos con recursos limitados. Los lectores de medios reciben descriptores autorizados. Se distinguen firma, lectura parcial, metadatos y análisis | Resource-limited children. Media readers use authorized descriptors. Detection, partial decoding, metadata and analysis are distinct states |
| `vision.py`, `gpu.py`, `seguridad/redes.c`, `calculo.c` y `vulkan.c` | CLIP, detección y descriptores faciales opcionales. La aceleración debe superar la prueba de inferencia. `redes.c` implementa el puente de redes neuronales | CLIP and optional face detection and embeddings. Acceleration must pass a real inference check. `redes.c` is the neural network bridge |
| `privacidad.py`, `conceptos.py`, `revision.Revision` | OCR, códigos, etiquetas, referencias, similitud, personas, evaluación, consultas y correcciones por lote | OCR, codes, tags, references, similarity, people, evaluation, queries and bulk corrections |
| `busqueda.py`, `frases.py`, `explorar.py` | Búsqueda con CLIP en RAM, exclusiones y orden por instantes. No guardar historial ni exponer vistas sin autorización | In-memory CLIP search with exclusions and best-frame ranking. No search history or implicit previews |
| `estadisticas.py`, `control.Control.cifras`, `guardar_txt.py` | [Resumen local voluntario](CONTINUAR.md#resumen-voluntario-de-la-101). Solo intervalos y un guardado explícito por vista previa. Sin rutas ni texto libre | [Optional local summary](CONTINUAR.md#optional-summary-in-101). Only ranges, one explicit save per preview. No paths or free text |
| `galeria.py`, `visor.py`, `dialogos.py` | Páginas, miniaturas efímeras, revisión privada, comparación, vídeo, etiquetas e informes | Pages, ephemeral thumbnails, private review, comparison, video, tags and reports |
| `planes.Planes` y `exportar.Exportador` | Separa simulación y autorización de la escritura en destino. Verifica antes y después de publicar cada copia | Separates planning and authorization from destination writes. Verifies each copy before and after publication |
| `idioma.py`, `ingles.py`, `paleta.py`, `estilo.py` | Traducciones y temas de sesión. El español y el tema oscuro son iniciales | Session-only translation and theme. Spanish and dark are the defaults |
| `plataformas/flatpak/` | Variante de Linux sin carpetas predeterminadas. Autorizaciones por ruta exacta, Landlock y seccomp. Mantén separados el selector de directorios, el lector acotado y las áreas de escritura. Sin acceso general al directorio personal | Linux backend with no default folder grants. Exact paths, Landlock and seccomp. Keep directory listing separate from the scoped reader and the writing roles. Never request blanket home access |
| `plataformas/windows/` | Prueba C separada de aislamiento, sin acceso a colecciones. Solo fuentes | Separate C containment lab with no collection access. Source only |

## Reglas que debe conservar cada cambio / Invariants for every change

1. **Origen / Source.** Los procesos que manejan la colección jamás modifican el origen, incluidos auxiliares, metadatos y fechas de acceso. Rechaza solapamientos, alias, rutas dudosas, recursos remotos, montajes internos y enlaces simbólicos en cada punto de entrada. / Keep source access read-only at the OS level. Use anchored descriptors, no-atime reads, identity and stability checks. Never restore timestamps by writing back. Never remove originals, rejected items, exports or interrupted copies.
2. **Exclusiones / Exclusions.** Aplica las exclusiones por componentes antes del descenso. Los resultados parciales, perfiles, cachés, representantes y planes deben respetar el alcance actual. / Reject excluded branches before enumeration, guessing a pair, opening a file or counting. Changing the scope invalidates affected work and views. Test sibling names with a common prefix.
   - **ES** Al editar se invalida el lector anterior incluso si el lote nuevo es incorrecto. Comprueba también los cambios de identidad entre sesiones y conserva la lista anterior si falla una entrada. Ejecuta las pruebas de `exclusiones`, `buscador` y `privacidad_busqueda` dentro del laboratorio.
   - **EN** Retire the old reader on an edit, even if a new path is invalid. Check for identity changes across handovers and keep the previous list when an entry fails. Run `exclusiones`, `buscador` and `privacidad_busqueda` in the isolated lab.
3. **Aislamiento / Containment.** Si falta una protección, bloquea el acceso. No añadas un modo sin aislamiento, servidores locales, telemetría, consultas de red, complementos del usuario, portales de escritorio o descarga automática. / Fail closed. Keep the local X11 channel separate from the workers. Use private anonymous IPC with bounded messages. Preserve per-role filesystem and syscall restrictions. Never interpret media data as instructions or pass it to a shell.
4. **Privacidad / Privacy.** Haz las comprobaciones antes de mostrar vistas previas o habilitar caras. Las dudas y los fallos pasan a revisión privada y se propagan a duplicados y conjuntos. / No OCR or barcode data in logs, files, vectors, IPC responses, screenshots or crash reports. Keep OCR and code handling ephemeral. Use predefined codes and aggregate counts. No thumbnail cache on disk. A password protects selected catalog fields only. Assume exports contain sensitive data.
5. **Identidad / Identity.** Una ruta, un contenido, una relación y una etiqueta son conceptos separados. Los parecidos siguen visibles. / Confirm exact matches by size, full SHA-256, full byte comparison and stability. Preserve each path's attributes and relationships. Never infer that a whole set is duplicated from one matching member. Family and pet identity require human judgment.
6. **Exportación / Export.** Primero simula, después solicita autorización separada para la rama privada. Los planes se invalidan si cambia el alcance. / Publish only into a new local tree. Create exclusively, re-read, compare bytes and SHA-256, sync, publish atomically without replacement and verify again. Resume by rechecking existing outputs. Report attribute limitations separately. Missing or unverified paths keep the export incomplete.
7. **Interfaz / UI.** Usa `tr` con plantillas literales y parámetros separados. No traduzcas rutas, valores personales, claves de protocolo o nombres personalizados. / Keep UI text separate from stored values. Extend `ingles.INGLES` and the locale tests. Check Spanish and English, light and dark, standard and wide displays. Keep theme and language session-local.
8. **Distribución / Distribution.** Nunca entregues la variante de laboratorio como aplicación. Conserva licencias, inventarios, avisos y fuentes correspondientes. / No debug probes or hidden launch modes in production. Review source, version, license and checksum for every new component. Model loading must not execute downloaded code. Software signatures, reputation and recognition accuracy are separate claims.

## Cómo trabajar / How to work

**ES** Para conocer el contexto sin ejecutar la aplicación, revisa `git status --short` y `git log -5 --oneline`, el requisito afectado en los manuales y su prueba en `pruebas/`. El repositorio de código no descarga dependencias. Se necesita el kit completo de reconstrucción, los seis archivos de `modelos` del portable y el entorno de construcción de `manual/COMPILAR.md`. Usa una carpeta nueva `PenguinFrameSorter` en un sistema de prueba aislado, sin privilegios, sin colecciones y sin red. No uses `python -O`, `sudo` ni el Python de la aplicación para construir.

**EN** Start with `git status --short`, `git log -5 --oneline`, the relevant requirement and its regression test. The Git tree contains source and pins. The separate offline reconstruction kit supplies external build inputs. Obtain the six verified model and vocabulary files from the companion portable folder. Follow `manual/COMPILAR.md` for the pinned builder. Work in a fresh directory named `PenguinFrameSorter` as an unprivileged user in a disposable offline lab with no personal files. Avoid optimized Python, elevated privileges and the bundled interpreter for build commands.

### Reconstruir el Flatpak 1.0.1 / Rebuild Flatpak 1.0.1

[Preparación y verificación](manual/EDICION.md) · [Build and verification](manual/EDICION.md#english)

```sh
umask 077
/usr/bin/python3 -B util/reconstruir.py --flatpak --modelos ../modelos --procesos 2
/usr/bin/python3 -B util/paquetes.py sellar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
/usr/bin/python3 -B util/paquetes.py probar
```

**ES** Para los ensayos instrumentados usa el mismo entorno desechable del constructor. No incluyas esa variante en la distribución.

**EN** Use the same disposable builder for instrumented tests. Keep that variant out of the distribution.

```sh
make build/vulkan-qa.so
/usr/bin/python3 -B util/portable.py --laboratorio build/Ensayo
/usr/bin/python3 -B pruebas/estatico.py
/usr/bin/python3 -B pruebas/serie.py flatpak basicas privacidad interfaz ingles contenidos etiquetas busqueda
```

**ES** Las comprobaciones de aislamiento requieren espacios de nombres de usuario habilitados. Ante una denegación, conserva la configuración y documenta el bloqueo. Los ensayos extendidos `escala`, `ficheros`, `grande`, `vulkan` y los de compatibilidad tienen condiciones de recursos adicionales. Los tiempos de una máquina virtual no predicen el rendimiento de otro equipo.

**EN** The isolation suite needs user namespaces. If denied, leave protections in place and record the block. The extended `escala`, `ficheros`, `grande`, `vulkan` and platform tests have additional resource requirements. A virtual machine's timings do not predict performance elsewhere. The test runner saves a fresh log under `build/`. Only publish reviewed, non-identifying aggregates.

**ES** `pantallas` añade lotes aislados de interfaces, recortes y monitores de prueba. En `ejemplos` se requieren tres paquetes del complemento de fuentes colocado junto a la raíz del proyecto. Se leen ejemplos concretos de los propios proyectos después de comprobar el archivo comprimido. No añadas imágenes ni metadatos de los ejemplos al historial. `pruebas/informe.py` comprueba cifras del informe contra los registros incluidos en el kit completo. No sustituye una repetición independiente.

**EN** The `pantallas` group uses separate batches of test interfaces, crops and monitor illustrations. The `ejemplos` group needs three upstream archives from the companion source pack next to the project root. Only specifically named test fixtures from verified archives are read. Keep sample images and their metadata out of the history. `pruebas/informe.py` checks the release report against the included evidence in the complete kit. An independent rerun is still needed.

**ES** El grupo `etiquetas` recorre los controles de `manual/APRENDER.md` con los dos idiomas y en memoria y disco. Espera al diálogo activo durante las peticiones del catálogo. Prueba las dos descripciones y la tabla en ventanas pequeñas y grandes. El grupo opcional `camaras` usa dos paquetes de ejemplos externos definidos en `terceros/camaras.tsv`. La prueba necesita los archivos locales ya verificados en `build/camaras` y los índices de fuentes de Debian. No distribuyas las imágenes. Distingue la verificación de bytes de la capacidad para revelar un RAW.

**EN** The `etiquetas` group drives the controls in `manual/APRENDER.md` in both languages and both catalog modes. Wait for the active dialog while the catalog responds. Test both descriptions and the report on compact and regular screens. The optional `camaras` group uses two external fixture archives pinned in `terceros/camaras.tsv`. Supply the verified local archives in `build/camaras` and Debian source indexes. Keep the pictures out of all distributions. Report byte preservation separately from the ability to develop a RAW image.

**ES** El ensayo `escenas` usa doce imágenes de ejemplo separadas del ajuste, con seis categorías fijadas en `pruebas/cliente_qa.py` antes de medir. Los insumos de `terceros/escenas.tsv` y el águila identificada en `manual/COMPILAR.md` quedan en el laboratorio. Si se usan los resultados para cambiar el clasificador, documenta el cambio y reserva escenas distintas para la evaluación siguiente.

**EN** The `escenas` group holds out twelve upstream fixtures. Its six evaluation classes were fixed in `pruebas/cliente_qa.py` before measurement. Keep the inputs from `terceros/escenas.tsv` and the eagle described in `manual/COMPILAR.md` in the lab. If you tune the classifier using these results, document that change and reserve different scenes for the next evaluation.

### Cambiar una función / Change a feature

- **ES** Añade primero un caso sintético reproducible. Trabaja en una copia de desarrollo separada de la referencia. Para cambios de Python o interfaz, con los ensayos detenidos, reconstruye la variante de pruebas con `/usr/bin/python3 -B util/portable.py --laboratorio --rapido build/Ensayo`. Para cambios nativos o de dependencias, crea un árbol limpio y sigue el procedimiento completo. Repite los grupos afectados y las pruebas de aislamiento, integridad, privacidad y reanudación.
- **EN** Add a reproducible synthetic case first. Keep an untouched baseline. With all tests stopped, Python-only changes may refresh the instrumented build using `/usr/bin/python3 -B util/portable.py --laboratorio --rapido build/Ensayo`. Native or dependency changes need a clean build. Run the affected groups plus containment, integrity, privacy and resume tests.
- **ES** Si modificas el catálogo, define una migración comprobable en datos desechables o rechaza limpiamente versiones desconocidas. Si cambia un modelo o un umbral de análisis, revisa la invalidación de resultados, la propagación privada y la conservación de decisiones explícitas.
- **EN** Schema changes require a tested migration on disposable data or a clean refusal of unknown versions. Model or threshold changes require checking invalidation, private propagation and preservation of confirmed decisions. Never use holdout data to tune the model whose score is reported.
- **ES** Revisa `manual/codigo.lista` y `manual/evidencias.lista` cuando cambie la distribución. Incluye solo los nombres aprobados, ordenados y sin repeticiones. Contrasta el inventario SPDX, los anclajes y los tres resúmenes de publicación. Una diferencia frente a la versión anterior se investiga antes de publicar sumas nuevas.
- **EN** Maintain the sorted allowlists in `manual/codigo.lista` and `manual/evidencias.lista`. Verify SPDX metadata, pinned inputs and all three publication hashes. Investigate changes before replacing trust references. Rebuild independently from the final kit, check both archives after extraction and update expected, observed and untested cases in the manuals.

## Prioridades abiertas / Open priorities

**ES** Revisa los avisos pendientes de cada dependencia, el arranque en escritorios reales de Arch, los sistemas de archivos y fallos de disco, las barreras del escritorio, la GPU física y la evaluación independiente de precisión con material cuya procedencia y licencia permitan su uso. Mantén Windows como investigación separada hasta validar en Windows la topología de procesos, rutas, restricciones, red, integridad, recuperación y cierre. Verifica permisos de redistribución, marca y criterios de seguridad antes de lanzar una versión pública.

**EN** Review outstanding dependency advisories, real Arch desktops, storage and failure behavior, display trust, physical GPU operation and independent accuracy evaluation with appropriately licensed, consented fixtures. Keep Windows work separate until process boundaries, path rules, network restrictions, integrity, recovery and shutdown have been validated on Windows. Check redistribution rights, naming and security readiness before a public launch.
