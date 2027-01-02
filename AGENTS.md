# Penguin Frame Sorter · Guía para desarrollo e IAs / Developer and AI guide

**ES** Lee primero [CONTINUAR.md](CONTINUAR.md), que explica qué es, las decisiones tomadas y lo pendiente. Aquí están las reglas, el mapa y cómo probar.

**EN** Read [CONTINUAR.md](CONTINUAR.md#english) first. It explains the project, past decisions and open work. This file holds the rules, the map and how to test.

Proyecto de **CyberDi3go** · A **CyberDi3go** project · Rama / branch `main` · Versión / version **2.0**

## Reglas que no se rompen / Invariants

1. **Originales / Originals.** Nada puede borrar, sobrescribir ni modificar un archivo de la colección, ni su fecha de acceso. Solo `mover.py` puede cambiarlos de carpeta, y solo cuando la persona elige **Ordenar esta misma carpeta**, dice que tiene otra copia y confirma el resumen. Cada cambio se anota antes y se puede deshacer. El resto del programa los abre en solo lectura. / Nothing may delete, overwrite or modify a file in the collection, or its access time. Only `mover.py` may change their folder, and only when the person chooses **Organize this same folder**, states they have another copy and confirms the summary. Every move is logged first and can be undone. Everything else opens them read-only.
2. **Exclusiones / Exclusions.** Se comprueban antes de abrir o listar nada. Cambiar el alcance invalida lo calculado. / Checked before opening or listing anything. Changing the scope invalidates earlier work.
3. **Aislamiento / Containment.** Si falta una protección, no se abre. Sin modo inseguro, red, telemetría, servidores, complementos ni descargas. El selector del escritorio (`portal.py`) es el único portal. Entrega una carpeta, o una foto suelta para el asistente. / Fail closed. No unsafe mode, network, telemetry, servers, plugins or downloads. The desktop picker (`portal.py`) is the only portal. It hands over one folder, or one single photo for the assistant.
4. **Permisos / Permissions.** Solo `x11`, `dri` y `~/.penguinFrameSorter`. Nunca `home`, `host`, red ni otros dispositivos. Solo los motores de `grafica.c` y `repaso.c` pueden abrir la tarjeta, y nunca ven archivos, nombres ni rutas. / Only `x11`, `dri` and `~/.penguinFrameSorter`. Never `home`, `host`, network or other devices. Only the `grafica.c` and `repaso.c` engines may open the card, and they never see files, names or paths.
5. **Privacidad / Privacy.** El texto leído, las rutas y las búsquedas no salen a registros, mensajes ni archivos. Sin miniaturas en disco. Lo sensible se copia solo si la persona lo incluye. / Recognized text, paths and searches never reach logs, messages or files. No thumbnails on disk. Sensitive items are copied only if the person includes them.
6. **Repetidas / Duplicates.** Solo tamaño, SHA-256 y bytes iguales. Lo parecido nunca se trata como repetido. / Only equal size, SHA-256 and bytes. Similar is never a duplicate.
7. **Copias / Copies.** Primero un resumen sin escribir. Después crear en exclusiva, releer, comparar y publicar sin reemplazar. Lo no verificado queda como incompleto. / Dry run first. Then create exclusively, read back, compare and publish without replacing. Anything unverified stays incomplete.
8. **Decisiones / Decisions.** Lo que corrige la persona manda sobre la IA y sobrevive a un nuevo análisis. El asistente solo propone: `asistente.py` descarta lo que no esté en la petición y nada cambia sin confirmar. / A person's correction overrides the AI and survives a new analysis. The assistant only proposes: `asistente.py` drops anything that is not in the request and nothing changes without confirmation.
9. **Interfaz / Interface.** Simple, con tres secciones. Textos cortos con `tr("…")` y su traducción en `ingles.py`. Comprueba español, inglés, claro, oscuro, negro y tamaños del 100 % al 300 %. / Simple, three sections. Short texts through `tr("…")` with the translation in `ingles.py`. Check Spanish, English, light, dark, black and sizes from 100% to 300%.
10. **Dependencias / Dependencies.** Oficiales, fijadas por SHA-256 y con licencia compatible. Un modelo no puede ejecutar código al cargarse. / Official, pinned by SHA-256 and license compatible. Loading a model must not execute code.
11. **Integridad / Integrity.** No cambies una suma para que algo pase. Averigua la diferencia, regenérala con `util/renovar.py` y guarda la anterior en `terceros/historico/`. / Never change a checksum to make something pass. Find the difference, renew it with `util/renovar.py` and keep the old one in `terceros/historico/`.
12. **Pruebas / Tests.** Solo datos sintéticos o públicos con licencia. Nunca una colección personal. No borres ni relajes una prueba para que salga bien. Si cambia lo esperado, dilo en el commit. / Only synthetic or licensed public data, never a personal collection. Never delete or relax a test to make it pass. If expectations change, say so in the commit.

## Qué entra en Git / What belongs in Git

**ES** Código, documentación, licencias, inventarios y resultados revisados. Nunca fotos, modelos, catálogos, registros, claves, rutas personales, datos del propietario ni conversaciones. La única excepción son las capturas de `assets/`, con fotos CC0 anotadas en [CAPTURAS.md](manual/CAPTURAS.md) y sin caras reconocibles. El único nombre público es CyberDi3go. Los ejemplos son genéricos. Forzar el historial, crear etiquetas o lanzamientos y cambiar la visibilidad necesita permiso expreso. Mira [GIT.md](manual/GIT.md).

**EN** Code, documentation, licenses, inventories and reviewed results. Never photos, models, catalogs, logs, keys, personal paths, owner details or conversations. The only exception is the screenshots in `assets/`, with CC0 photos listed in [CAPTURAS.md](manual/CAPTURAS.md#english) and no recognizable faces. The only public name is CyberDi3go. Examples stay generic. Force pushes, tags, releases and visibility changes need explicit permission. See [GIT.md](manual/GIT.md).

## Mapa / Map

Los nombres internos están en español. Rutas relativas a `pfsorter/` salvo que se indique. / Internal names are Spanish. Paths are relative to `pfsorter/` unless noted.

| Archivo / File | ES | EN |
|---|---|---|
| `seguridad/lanzar.c`, `entrada.c` | Arranque. Comprueba el programa y limita el entorno antes de cargar Python | Startup. Verifies the program and restricts the environment before loading Python |
| `seguridad/filtro.h`, `barrera.c` | Filtros seccomp y Landlock | seccomp filters and Landlock |
| `seguridad/redes.c`, `video.c`, `jxl.c` | Puentes a ONNX Runtime, FFmpeg y libjxl | Bridges to ONNX Runtime, FFmpeg and libjxl |
| `seguridad/charla.cpp` | Puente a llama.cpp para el asistente | Bridge to llama.cpp for the assistant |
| `seguridad/grafica.c`, `repaso.c`, `tarjeta.h`, `grafica.h` | Motores de la tarjeta gráfica, uno por IA, y sus barreras. Programas aparte | Graphics card engines, one per AI, and their barriers. Separate programs |
| `grafica.py` | Reparte imágenes al motor y comprueba sus respuestas | Feeds the engine and checks its answers |
| `plataformas/flatpak/recinto.py` | Permisos y reglas por proceso en Flatpak | Per-process permissions and rules in Flatpak |
| `inicio.py`, `control.py`, `base.py` | Supervisor, autorizaciones y mensajes entre procesos | Supervisor, authorization and messages between processes |
| `rumbo.py` | Avance y tiempo del trabajo entero | Progress and time of the whole job |
| `portal.py` | Ventana de carpetas del escritorio | Desktop folder window |
| `rutas.py`, `inventario.py` | Comprobación de carpetas, recorrido, exclusiones y repetidas | Folder checks, traversal, exclusions and duplicates |
| `medios.py`, `decodificar.py`, `formatos.py` | Lectura de fotos y vídeos en procesos limitados | Photo and video decoding in limited processes |
| `vision.py`, `clasificador.py` | Modelos de IA y capa de temas | AI models and topic layer |
| `nombres.py` | Corrige un nombre mal escrito si ya existe uno casi igual | Corrects a misspelled name when a nearly equal one exists |
| `caras.py` | Junta las caras de cada persona | Groups the faces of each person |
| `temas.py`, `clases.py`, `temas-*.f16` | Temas, carpetas, frases y pesos de la capa | Topics, folders, phrases and layer weights |
| `privacidad.py` | Lectura de texto y códigos, solo como señal | Text and code reading, only as a signal |
| `busqueda.py`, `frases.py`, `explorar.py` | Búsqueda con palabras en memoria | In-memory word search |
| `almacen.py`, `motor.py`, `revision.py` | Catálogo SQLite con un solo escritor, trabajos, filtros y correcciones | SQLite catalog with one writer, jobs, filters and corrections |
| `faltas.py`, `reales.py` | Corrige faltas en las peticiones, y palabras que no lo son | Fixes typos in requests, and words that are not typos |
| `asistente.py`, `conversar.py`, `encargos.py`, `conversacion.py` | Asistente: reglas de las órdenes, proceso de la red, búsqueda y panel | Assistant: order rules, model process, search and panel |
| `planes.py`, `exportar.py` | Resumen previo y copias verificadas | Dry run and verified copies |
| `ordenar.py`, `mover.py` | Ordenar en la misma carpeta: plan y diario, y el único proceso que mueve | Organize in place: plan and journal, and the only process that moves |
| `estadisticas.py`, `guardar_txt.py` | Informe voluntario en intervalos, sin datos personales | Optional report in ranges, no personal data |
| `interfaz.py`, `seleccion.py`, `carpetas.py`, `galeria.py`, `visor.py`, `dialogos.py`, `ajustes.py` | Ventana, inicio, cuadrícula, visor, diálogos y opciones | Window, start page, grid, viewer, dialogs and settings |
| `puntero.py` | Punteros del ratón propios, con el tamaño del escritorio | Own mouse pointers, at the size the desktop sets |
| `estilo.py`, `paleta.py`, `simbolos.py`, `papirus.py`, `emblema.py` | Colores, tamaños, iconos y logotipo | Colors, sizes, icons and logo |
| `idioma.py`, `ingles.py` | Traducción | Translation |
| `util/insumos.py`, `reconstruir.py`, `portable.py`, `paquetes.py` | Preparar, compilar y empaquetar | Stage, build and package |
| `util/charla.sh` | Compilar llama.cpp desde el código de Debian | Build llama.cpp from the Debian source |
| `util/pesos.py`, `papirus.py`, `icono.py` | Convertir modelos, iconos y logotipo | Convert models, icons and logo |
| `util/partir.py` | Repartir el modelo grande en partes, sin cambiar pesos | Split the large model into parts, weights unchanged |
| `util/auditar.py`, `inventario.py`, `renovar.py`, `revisar_git.py` | Comprobar paquete, SPDX, sumas e historial | Check package, SPDX, checksums and history |

## Cómo trabajar / How to work

**ES**

1. Mira `git status --short` y `git log -5 --oneline`. Compila con [RECONSTRUIR.md](manual/RECONSTRUIR.md).
2. Escribe primero un caso sintético que falle.
3. Haz el cambio más pequeño que lo arregle. Sin dependencias nuevas salvo que no haya otra forma.
4. Reconstruye la variante de laboratorio, pasa los grupos afectados y además `privacidad` y `flatpak`.
5. Actualiza la guía si cambia algo visible, las listas de `manual/` y las sumas si cambia el paquete.

**EN**

1. Check `git status --short` and `git log -5 --oneline`. Build with [RECONSTRUIR.md](manual/RECONSTRUIR.md#english).
2. Write a failing synthetic case first.
3. Make the smallest change that fixes it. No new dependencies unless there is no other way.
4. Rebuild the lab variant, run the affected groups plus `privacidad` and `flatpak`.
5. Update the guide for visible changes, the lists in `manual/`, and the checksums if the package changes.

**Cuidado con / Watch out for**

- Cambiar el esquema del catálogo exige una migración probada o un rechazo limpio. / Schema changes need a tested migration or a clean refusal.
- Cambiar un modelo o un umbral exige subir `conceptos.VERSION`. Las decisiones de la persona se conservan. / Changing a model or threshold requires raising `conceptos.VERSION`. Personal decisions are kept.
- `conceptos.tope_procesos` limita los procesos por hilos y RAM. El resultado debe ser idéntico con cualquier número. / `conceptos.tope_procesos` limits workers by threads and RAM. Results must be identical for any number.
- Los números de tema y los nombres de carpeta de las copias son estables. Hay planes guardados que dependen de ellos. / Topic numbers and copy folder names are stable, since saved plans depend on them.

## Pruebas / Tests

**ES** En el constructor de Debian, con una cuenta normal. La variante de laboratorio lleva sondas y nunca se entrega.

**EN** Inside the Debian builder with an unprivileged account. The lab variant contains probes and is never shipped.

```sh
/usr/bin/python3 -B util/portable.py --laboratorio build/Ensayo
/usr/bin/python3 -B pruebas/estatico.py
/usr/bin/python3 -B pruebas/serie.py basicas contenidos carpetas interfaz ingles privacidad flatpak grafica busqueda temas etiquetas
/usr/bin/python3 -B pruebas/serie.py preciso
/usr/bin/python3 -B pruebas/serie.py asistente
```

- Con solo cambios de Python, `--rapido` ahorra tiempo al rehacer la variante. / For Python-only changes, `--rapido` speeds up the rebuild.
- `aislamiento` copia todos los modelos a `/dev/shm`. Necesita unos 16 GB de RAM libres, o el sistema corta el análisis. / `aislamiento` copies every model to `/dev/shm`. It needs about 16 GB of free RAM, or the system kills the analysis.
- No recorras `/dev/shm` ni uses `find /` mientras se prueba. Los ensayos comparan fechas de acceso. / Do not walk `/dev/shm` or run `find /` during tests. They compare access times.
- `ejemplos`, `camaras`, `movimiento`, `breves` y `busqueda` usan muestras públicas que se preparan aparte y se identifican en `terceros/`. / These groups use public samples prepared separately and identified in `terceros/`.
- `ordenes` comprueba las reglas del asistente sin la red. `panel` comprueba su ventana y que un cambio espera a la comprobación y a la persona. `mudanza` y `ordenar` comprueban que mover nunca borra ni pisa y que se puede volver atrás. / `ordenes` checks the assistant rules without the model. `panel` checks its window and that a change waits for the check and the person. `mudanza` and `ordenar` check that moving never deletes or overwrites and can be undone.
- `guardado` comprueba que una carpeta ya terminada se abre sin volver a leer las fotos. / `guardado` checks that a finished folder opens without reading the photos again.
- `progreso` mata el programa a mitad y comprueba que sigue donde estaba. `protecciones` cubre memoria, disco y archivos ilegibles. `tamanos` recorre la interfaz en pantallas de distintas densidades. / `progreso` kills the program halfway and checks it resumes. `protecciones` covers memory, disk and unreadable files. `tamanos` walks the interface at several densities.
- Resultados de la 2.0 en [EDICION.md](manual/EDICION.md). / 2.0 results in [EDICION.md](manual/EDICION.md#english).
