# Penguin Frame Sorter 1.0.1 · Linux x86_64

[English](#english) · CyberDi3go · GPL-3.0-or-later

## Antes de elegir una carpeta

Esta edición trabaja con **una copia local** de tus fotos y vídeos. Conserva otro ejemplar verificado fuera de las carpetas autorizadas, preferiblemente en un volumen desconectado. Espera a que termine cualquier copia en curso. Cierra los editores y desactiva la sincronización de estas ubicaciones. Ninguna decisión de la IA autoriza modificar un original.

Usa un escritorio de confianza con X11 local o Xwayland. Otras aplicaciones X11 podrían observar la ventana o enviar pulsaciones. Evita las sesiones remotas y compartir pantalla. Elige un disco local, preferiblemente ext4. Evita rutas ocultas, enlaces, carpetas de red, montajes anidados y nombres con dos puntos, barra invertida o punto y coma. No des acceso a todo el disco ni a tu carpeta personal completa.

**Requisitos.** Linux x86_64, Flatpak de tu distribución, plataforma compartida Freedesktop 26.08, seccomp y Landlock ABI 5 o superior. La aplicación incluye el motor de CPU, OpenAI CLIP ViT-B/32, YuNet, SFace, Tesseract ES/EN y los lectores. Funciona sin red. El gestor puede necesitar descargar la plataforma durante la instalación. Comprueba la procedencia y el SHA-256 completo frente a una referencia independiente de confianza. El paquete del proyecto carece de firma de un editor acreditado. Si tu política requiere esa firma, detente.

En Arch Linux instala antes `flatpak` y `xorg-xwayland` con `pacman`. En Debian y Ubuntu, `flatpak` y `xwayland` con `apt`. Añadir Flathub a tu usuario permite que el gestor obtenga la plataforma compartida.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
sha256sum PenguinFrameSorter-1.0.1-x86_64.flatpak
flatpak install --user --bundle ./PenguinFrameSorter-1.0.1-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0
```

Si ya tienes instalada una compilación previa, todas usan la rama `1.0` y los catálogos siguen siendo válidos. Cierra las sesiones y añade `--reinstall` a la orden de instalación del paquete verificado. El único permiso de contexto esperado es el socket local `x11`. Para instalar sin red, comprueba primero `flatpak info --user org.freedesktop.Platform//26.08` y, si está disponible, utiliza `flatpak install --user --no-deps --no-related --bundle ./PenguinFrameSorter-1.0.1-x86_64.flatpak`. Sin la plataforma, detente. Nunca desactives protecciones para forzar el arranque.

## Abrir una sesión

Abre la aplicación desde el menú. Al principio no tiene acceso a tus medios.

1. Pulsa **Elegir…** junto a **Carpeta de origen**. Se abre la ventana de carpetas de tu escritorio. Elige una carpeta concreta con tus fotos. No se admiten la carpeta personal completa, las ocultas ni las del sistema.
2. El catálogo se guarda en la carpeta privada de la aplicación, uno por cada origen. Vuelve a elegir la misma carpeta para continuar donde lo dejaste.
3. Marca **Conservo otra copia fuera de la aplicación** y pulsa **Revisar carpetas**. Si el botón está apagado, el texto de su izquierda dice qué falta.
4. Al exportar, pulsa **Elegir…** y busca una carpeta vacía y privada para las copias, fuera del origen.

La aplicación solo abre la carpeta elegida y nunca escribe en el origen. El escritorio recuerda el permiso. [Cómo retirarlo y qué cambia frente a un permiso manual](FLATPAK.md#elegir-la-carpeta-en-la-aplicación).

**A mano.** Sirve si tu escritorio no ofrece la ventana o prefieres un montaje de solo lectura. Estas órdenes conceden permisos **solo para un arranque**. Sustituye la primera ruta por la carpeta exacta que contiene tu copia. Conserva las comillas y `:ro`. Los ejemplos no requieren privilegios de administrador.

**Buscar sin conservar el índice.** No necesita catálogo ni destino.

```sh
flatpak run --user '--filesystem=~/Fotos de trabajo:ro' local.pfsorter.PenguinFrameSorter//1.0
```

**Organizar en carpetas.** Prepara dos directorios vacíos y privados de tu usuario, fuera del origen, con los nombres exactos `Catalogos` y `Copias`. Puedes crearlos con el gestor de archivos. Los tres árboles deben estar separados. Para guardar el catálogo sin permitir exportar, omite la línea de `Copias`.

```sh
flatpak run --user \
  '--filesystem=~/Fotos de trabajo:ro' \
  '--filesystem=~/Catalogos' \
  '--filesystem=~/Copias' \
  local.pfsorter.PenguinFrameSorter//1.0
```

Se admiten subcarpetas de tu directorio personal y de un volumen local en `/run/media/USUARIO/VOLUMEN/`, `/media/USUARIO/VOLUMEN/` o `/mnt/VOLUMEN/`. Autoriza solo la subcarpeta. Las dos zonas de escritura admiten sistemas de archivos con permisos de Linux. Usa otro directorio de trabajo si aparece un aviso de archivos ajenos. Nunca borres lo que haya para pasar una comprobación.

## De la primera muestra a una copia verificada

1. Empieza con unos pocos duplicados de prueba, un vídeo y una subcarpeta que puedas excluir. Comprueba permisos y rutas en la ventana. Selecciona idioma y apariencia antes de abrir la colección.
2. En **Biblioteca**, elige una contraseña si quieres cifrar campos privados del catálogo. No hay recuperación. Para cambios de origen usa otro `Catalogos`. La búsqueda y las vistas solo en memoria se bloquean si no se puede descartar intercambio a disco. El análisis persistente puede proteger más medios al estar desactivado el OCR. No cambies la seguridad del sistema para evitar ese límite.
3. En **Revisar carpetas**, marca todas las excepciones en el árbol o añade varias rutas, una por línea. Se omiten todos sus descendientes. Antes de confirmar, comprueba la lista. No muevas ni edites los archivos mientras se trabaja.
4. Prueba **Buscar con IA** con una descripción visual breve. Los resultados se ordenan por parecido y empiezan ocultos. En el análisis hay una muestra opcional. Para exportar la colección entera selecciona el recorrido completo y espera a que termine. La aplicación verifica los modelos y prueba CLIP con una imagen sintética antes de enumerar los medios. Vuelve a cotejar el inventario antes de dar el análisis por terminado.
5. Revisa las sugerencias por tema, las dudas y las incidencias. Elige si quieres ver contenido privado en pantalla. El vídeo se analiza por muestras y un formato, códec o archivo dañado puede impedir la lectura. No se garantiza precisión perfecta.
6. Simula la exportación y deja desactivada la ordenación por fecha si prefieres solo temas. Comprueba espacio, conteos y ubicación. Autoriza por separado las copias privadas. Los medios repetidos se conservan. Se crea una carpeta nueva `PenguinFrameSorter-…`, sin sustituir el origen. Las copias conservan el contenido, incluidos los metadatos internos. El sistema de archivos puede cambiar fechas de creación, permisos y otros atributos.
7. Comprueba **Informes**, las incidencias y las copias en el gestor de archivos. Un resultado incompleto, un aviso de atributos o una copia sin verificar exige revisión. No uses el recuento de copias para decidir si puedes borrar algo. Si hay un corte, vuelve a abrir las mismas rutas y el mismo catálogo, revisa las exclusiones y reanuda. No manipules archivos parciales durante el proceso.

## Tamaño de la ventana y de la letra

Los botones **A−** y **A+**, abajo a la izquierda, cambian el tamaño de toda la interfaz entre 100 % y 300 %, según lo que quepa en tu pantalla. También puedes usar `Ctrl` `+`, `Ctrl` `-` y `Ctrl` `0`. No interrumpe el trabajo en curso. Las vistas privadas pueden volver a ocultarse. Al abrir se sigue la escala que tu escritorio comunica a X11. Si no la comunica o indica 100 %, una pantalla 4K empieza al 150 %. El tamaño no se guarda entre sesiones. Con una ventana de diálogo abierta, ciérrala antes de cambiarlo.

## Colecciones grandes

- **Conserva el progreso.** Organiza con `Catalogos`, no en memoria. El análisis se guarda en el catálogo cada 32 archivos. Si la aplicación o el equipo se cierran, ábrela con las mismas rutas y elige **Reanudar**. Se vuelve a comprobar el inventario y se reutiliza lo ya analizado con el mismo perfil y las mismas opciones. Cambiar de perfil, OCR o rostros obliga a repetir el análisis. **Buscar con IA** solo usa memoria y empieza de nuevo en cada sesión.
- **Velocidad.** **Equilibrado** y **Máxima precisión** usan hasta 16 procesos aislados. La ventana propone un máximo según los hilos y la RAM libre, y deja un hilo al escritorio. Baja **Procesos** si necesitas el equipo mientras tanto. **Ahorro** usa uno. La lectura inicial de todos los bytes y la copia verificada van archivo a archivo y dependen del disco.
- **No cambies el origen.** Añadir, editar o borrar archivos durante el trabajo detiene la operación. Detén sincronizaciones y descargas. Un archivo ilegible se anota como incidencia y el resto continúa. Ocho errores de lectura seguidos detienen el trabajo, porque suelen indicar un disco averiado.
- **Exporta al terminar.** Reserva espacio para una copia completa. Una exportación interrumpida continúa si no han cambiado el origen, las opciones ni el idioma de las carpetas. Si cambian, se prepara otra copia nueva.

## Guardar un resumen local opcional

Al terminar el análisis o la búsqueda, abre **Informes → Resumen local (.txt)** o pulsa **Ctrl+I**. En la búsqueda, **Informes** abre el resumen directamente. La vista previa muestra el texto completo. Si autorizaste solo la lectura, puedes revisarlo en pantalla sin escribir archivos.

Para guardar, usa un directorio dedicado `Catalogos` fuera del origen, vacío la primera vez y privado. Esta sesión de ejemplo no tiene permiso para exportar medios. Adapta el origen antes de ejecutar. Si el directorio ya existe, comprueba sus permisos y contenido antes de reutilizarlo.

```sh
mkdir -m 700 -- "$HOME/Catalogos"
flatpak run --user '--filesystem=~/Fotos de trabajo:ro' '--filesystem=~/Catalogos' local.pfsorter.PenguinFrameSorter//1.0
```

Elige **Solo en memoria** si quieres hacer la prueba sin una base persistente y esa opción está disponible. **Guardar .txt** crea únicamente el resumen pedido en `Catalogos/Informes PenguinFrameSorter/`. Es una escritura voluntaria, también en modo de memoria. El archivo queda allí cuando cierras la aplicación. Cada guardado verificado usa otro nombre y no se envía nada. Un corte puede dejar un provisional `.incompleto-…`.

El texto usa intervalos, omite nombres, rutas, fechas, temas, búsquedas, texto reconocido, identificadores y datos del equipo. Las cifras aproximadas aún describen la sesión. Léelo antes de decidir si lo compartes. **Evita compartir el catálogo, los informes privados o la carpeta completa**. La calidad de las etiquetas se calcula solo con valoraciones independientes. Cada tasa exige al menos 20 casos aplicables. Es una medida de esas etiquetas revisadas y no predice la exactitud para toda la colección. No se mantiene un registro después de un cierre inesperado.

## Sin garantía

Este programa se ofrece tal cual, sin garantía de ningún tipo. En la medida permitida por la ley, CyberDi3go y quienes colaboran no responden de pérdidas de datos, daños ni otros problemas derivados de su uso. Lo usas bajo tu responsabilidad. Mantén siempre una copia de seguridad independiente y comprobada. Las condiciones completas están en las secciones 15 y 16 de la licencia GPL-3.0.

## Privacidad y límites

Se conservan el catálogo elegido, las copias y sus informes. El cifrado del catálogo cubre determinados campos, no todas las tablas ni las copias. Protege las zonas de escritura y el disco. La aplicación no mantiene una caché de miniaturas ni historial de consultas. Flatpak y el escritorio pueden conservar datos de instalación, carpetas, caché del cargador o permisos anteriores. Una interrupción puede dejar archivos parciales en el destino. No se eliminan automáticamente archivos ajenos.

Para quitar la aplicación sin borrar datos usa `flatpak uninstall --user local.pfsorter.PenguinFrameSorter//1.0`. Omite las opciones de eliminación de datos. Los avisos y licencias están en `licencias/`. Los índices `modelos.json`, `componentes.tsv` y `archivos.tsv` identifican el material incluido. La distribución es independiente. El código original del proyecto se ha generado íntegramente por IA. Las dependencias y los modelos tienen sus propios autores.

## English

Use a **local working copy** of your media. Keep a separate verified backup outside every granted folder, preferably disconnected. Wait for any file transfers to finish. Close editors and keep these folders out of sync services. Work on a trusted local X11 or Xwayland desktop. Other X11 clients may observe your display or send keystrokes. Avoid remote sessions and screen sharing.

### Install and open

You need x86_64 Linux, your distribution’s Flatpak, Freedesktop Platform 26.08, seccomp and Landlock ABI 5 or later. This single application bundle includes CPU inference, OpenAI CLIP ViT-B/32, YuNet, SFace, English and Spanish Tesseract data, and media readers. The package manager may fetch the shared platform during installation. The app runs offline. Verify the source and compare the entire SHA-256 with a trusted independent reference. The project bundle lacks a trusted publisher signature. Stop if your policy requires one.

On Arch Linux first install `flatpak` and `xorg-xwayland` with `pacman`. On Debian and Ubuntu use `flatpak` and `xwayland` from `apt`. Adding Flathub for your user lets the package manager fetch the shared platform.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
sha256sum PenguinFrameSorter-1.0.1-x86_64.flatpak
flatpak install --user --bundle ./PenguinFrameSorter-1.0.1-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0
```

Earlier builds share the `1.0` branch and catalogs remain valid. If one is installed, close active sessions and add `--reinstall` to the verified bundle installation command. Expect only the local `x11` socket in the context. To install offline, first check `flatpak info --user org.freedesktop.Platform//26.08`. With the verified runtime already present use `flatpak install --user --no-deps --no-related --bundle ./PenguinFrameSorter-1.0.1-x86_64.flatpak`. Stop if unavailable. Never weaken protections to get past a blocked start.

Open the app from the menu. It starts with no access to your media.

1. Click **Choose…** next to **Source folder**. Your desktop's folder window opens. Pick one specific folder with your photos. A whole home, hidden folders and system folders are refused.
2. The catalog is kept in the app's private folder, one per source. Pick the same folder again to continue where you left off.
3. Confirm that you keep another copy and continue. If the button is disabled, the text to its left says what is missing.
4. When exporting, click **Choose…** and pick an empty private folder for the copies, outside the source.

The app only opens the chosen folder and never writes to the source. The desktop remembers the permission. [How to remove it and how it differs from a manual grant](FLATPAK.md#choosing-the-folder-in-the-app).

**By hand.** Use this if your desktop has no such window or you prefer a read-only mount. These commands apply to **one session**. Substitute the exact path of your working copy. Keep the quotes and `:ro`. Never grant the entire home or disk. For **search only**, use the first command. For **folder export**, create two empty private folders called `Catalogos` and `Copias`, separate from one another and the source. Then use the second command. Omit the `Copias` line to save a catalog without authorizing export.

```sh
flatpak run --user '--filesystem=~/Working media:ro' local.pfsorter.PenguinFrameSorter//1.0
```

```sh
flatpak run --user \
  '--filesystem=~/Working media:ro' \
  '--filesystem=~/Catalogos' \
  '--filesystem=~/Copias' \
  local.pfsorter.PenguinFrameSorter//1.0
```

Choose a local directory, preferably on ext4, under your home or below `/run/media/USER/VOLUME/`, `/media/USER/VOLUME/` or `/mnt/VOLUME/`. Avoid hidden paths, links, colons, semicolons, backslashes, nested mounts and network storage. Choose a fresh workspace if unrelated content is detected. Never delete existing files to pass a check.

### Review before export

1. Start small with duplicate test files, a video and a folder to exclude. Check the actual grants in the window. Choose English or the light theme before opening a collection.
2. In **Library**, consider password protection for private catalog fields. There is no password recovery. Use a separate catalog for each source. If disk swap cannot be ruled out, in-memory mode and search are blocked and OCR may be disabled. Keep the system safeguards enabled.
3. Select every folder to exclude in the tree or paste one path per line. All descendants are skipped. Review the exclusion list. Leave your source unchanged while working.
4. Try **AI search** with a short visual description. Results start hidden and are ranked by similarity. For a full export, run the complete analysis after the optional sample. The app verifies the models and tests CLIP on a synthetic pattern before listing media. It checks the inventory again before completing analysis.
5. Review topics, uncertain matches and issues. Choose when to reveal private previews. Video sampling can miss scenes. Unsupported and damaged media may be unreadable. Never assume perfect recognition.
6. Simulate the copy plan. Leave date grouping off for topic folders. Review space, counts and paths. Approve private copies separately. Duplicates are retained in a new `PenguinFrameSorter-…` tree. Byte verification includes embedded metadata. Creation times, permissions and other filesystem attributes may differ.
7. Check reports, issues and files in the exported tree. Investigate incomplete, unverified or limited results. Never use a copy count to decide what to delete. After interruption, open the same paths and catalog, review exclusions and resume. Leave partial files untouched.

### Window and text size

The **A−** and **A+** buttons at the bottom left resize the whole interface from 100% to 300%, depending on what fits your screen. `Ctrl` `+`, `Ctrl` `-` and `Ctrl` `0` work too. Running work continues. Private previews may be hidden again. At startup the app follows the scale your desktop reports to X11. If it reports 100% or nothing, a 4K screen starts at 150%. The size is not kept between sessions. Close any open dialog before changing it.

### Large collections

- **Keep your progress.** Organize with `Catalogos`, not in memory. Analysis is saved in the catalog every 32 files. If the app or computer closes, open the same paths and choose **Resume**. The app checks the inventory again and reuses finished analysis with the same profile and options. Changing the profile, OCR or faces repeats the analysis. **AI search** is memory only and starts over in each session.
- **Speed.** **Balanced** and **High accuracy** use up to 16 isolated processes. The window proposes a maximum from CPU threads and free RAM and leaves one thread for the desktop. Lower **Workers** if you need the computer meanwhile. **Low resource use** runs one. The first read of every byte and the verified copy work one file at a time and depend on the disk.
- **Leave the source unchanged.** Adding, editing or deleting files while working stops the operation. Pause syncing and downloads. An unreadable file is recorded as an issue and the rest continues. Eight read errors in a row stop the work because they usually mean a failing disk.
- **Export when done.** Reserve space for a complete copy. An interrupted export continues if the source, options and folder language are unchanged. Otherwise a fresh copy is prepared.

### Save an optional local summary

After analysis or search, open **Reports → Local summary (.txt)** or press **Ctrl+I**. In search, **Reports** opens the summary directly. The preview shows the entire text. With only a read-only grant, review it on screen without writing a file.

To save, use a dedicated private `Catalogos` directory outside the source, empty on first use. This example does not authorize media exports. Adapt the source before running. If the directory exists, verify permissions and contents before reusing it.

```sh
mkdir -m 700 -- "$HOME/Catalogos"
flatpak run --user '--filesystem=~/Working media:ro' '--filesystem=~/Catalogos' local.pfsorter.PenguinFrameSorter//1.0
```

Choose **Memory only** if available to test without a persistent database. **Save .txt** creates just the requested summary under `Catalogos/Informes PenguinFrameSorter/`. This is an explicit write even in memory mode. The file remains when the app closes. Each verified save uses a fresh name. The app transmits nothing. An interruption may leave an `.incompleto-…` file.

The text uses ranges and omits names, paths, dates, labels, queries, recognized text, identifiers and machine details. Approximate figures still describe your session. Read it before deciding whether to share it. **Keep the catalog, private reports and full folder private**. Label quality uses independent judgments only. Each rate requires at least 20 eligible cases. This measures reviewed labels and cannot predict accuracy across your collection. There is no persistent crash log.

### No warranty

This program is provided as is, without warranty of any kind. To the extent permitted by law, CyberDi3go and contributors are not liable for data loss, damage or any other problem arising from its use. You use it at your own risk. Always keep an independent, verified backup. Sections 15 and 16 of the GPL-3.0 license contain the full terms.

### Privacy and removal

Your selected catalog, exports and reports persist. Optional field encryption does not cover the whole database or the exported copies. Protect the disk. The app saves no thumbnail cache or search history. The desktop and Flatpak can retain installation data, directories, loader caches and prior grants. An interruption may leave partial output. The program does not clean up unrelated files.

To uninstall without requesting data removal use `flatpak uninstall --user local.pfsorter.PenguinFrameSorter//1.0`. See `licencias/` for notices and `modelos.json`, `componentes.tsv` and `archivos.tsv` for inventory. This is an independent project. Original project code was generated entirely by AI. Dependencies and models have their own authors.
