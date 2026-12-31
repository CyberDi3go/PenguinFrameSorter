# Penguin Frame Sorter 1.0 · Linux x86_64

[English](#english) · CyberDi3go · GPL-3.0-or-later

## Antes de elegir una carpeta

Esta edición trabaja con **una copia local** de tus fotos y vídeos. Conserva otro ejemplar verificado fuera de las carpetas autorizadas, preferiblemente en un volumen desconectado. Espera a que termine cualquier copia en curso. Cierra los editores y desactiva la sincronización de estas ubicaciones. Ninguna decisión de la IA autoriza modificar un original.

Usa un escritorio de confianza con X11 local o Xwayland. Otras aplicaciones X11 podrían observar la ventana o enviar pulsaciones. Evita las sesiones remotas y compartir pantalla. Elige un disco local, preferiblemente ext4. Evita rutas ocultas, enlaces, carpetas de red, montajes anidados y nombres con dos puntos, barra invertida o punto y coma. No des acceso a todo el disco ni a tu carpeta personal completa.

**Requisitos.** Linux x86_64, Flatpak de tu distribución, plataforma compartida Freedesktop 26.08, seccomp y Landlock ABI 5 o superior. La aplicación incluye el motor de CPU, OpenAI CLIP ViT-B/32, YuNet, SFace, Tesseract ES/EN y los lectores. Funciona sin red. El gestor puede necesitar descargar la plataforma durante la instalación. Comprueba la procedencia y el SHA-256 completo frente a una referencia independiente de confianza. El paquete del proyecto carece de firma de un editor acreditado. Si tu política requiere esa firma, detente.

```sh
sha256sum PenguinFrameSorter-1.0-x86_64.flatpak
flatpak install --user --bundle ./PenguinFrameSorter-1.0-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0
```

El único permiso de contexto esperado es el socket local `x11`. Para instalar sin red, comprueba primero `flatpak info --user org.freedesktop.Platform//26.08` y, si está disponible, utiliza `flatpak install --user --no-deps --no-related --bundle ./PenguinFrameSorter-1.0-x86_64.flatpak`. Sin la plataforma, detente. Nunca desactives protecciones para forzar el arranque.

## Abrir una sesión

Desde el menú se abre sin acceso a los medios, salvo permisos previos. Estas órdenes conceden permisos **solo para un arranque**. Sustituye la primera ruta por la carpeta exacta que contiene tu copia. Conserva las comillas y `:ro`. Los ejemplos no requieren privilegios de administrador.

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

## Privacidad y límites

Se conservan el catálogo elegido, las copias y sus informes. El cifrado del catálogo cubre determinados campos, no todas las tablas ni las copias. Protege las zonas de escritura y el disco. La aplicación no mantiene una caché de miniaturas ni historial de consultas. Flatpak y el escritorio pueden conservar datos de instalación, carpetas, caché del cargador o permisos anteriores. Una interrupción puede dejar archivos parciales en el destino. No se eliminan automáticamente archivos ajenos.

Para quitar la aplicación sin borrar datos usa `flatpak uninstall --user local.pfsorter.PenguinFrameSorter//1.0`. Omite las opciones de eliminación de datos. Los avisos y licencias están en `licencias/`. Los índices `modelos.json`, `componentes.tsv` y `archivos.tsv` identifican el material incluido. La distribución es independiente y se ofrece sin garantía en la medida permitida por ley. El código original del proyecto se ha generado íntegramente por IA. Las dependencias y los modelos tienen sus propios autores.

## English

Use a **local working copy** of your media. Keep a separate verified backup outside every granted folder, preferably disconnected. Wait for any file transfers to finish. Close editors and keep these folders out of sync services. Work on a trusted local X11 or Xwayland desktop. Other X11 clients may observe your display or send keystrokes. Avoid remote sessions and screen sharing.

### Install and open

You need x86_64 Linux, your distribution’s Flatpak, Freedesktop Platform 26.08, seccomp and Landlock ABI 5 or later. This single application bundle includes CPU inference, OpenAI CLIP ViT-B/32, YuNet, SFace, English and Spanish Tesseract data, and media readers. The package manager may fetch the shared platform during installation. The app runs offline. Verify the source and compare the entire SHA-256 with a trusted independent reference. The project bundle lacks a trusted publisher signature. Stop if your policy requires one.

```sh
sha256sum PenguinFrameSorter-1.0-x86_64.flatpak
flatpak install --user --bundle ./PenguinFrameSorter-1.0-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0
```

Expect only the local `x11` socket in the context. To install offline, first check `flatpak info --user org.freedesktop.Platform//26.08`. With the verified runtime already present use `flatpak install --user --no-deps --no-related --bundle ./PenguinFrameSorter-1.0-x86_64.flatpak`. Stop if unavailable. Never weaken protections to get past a blocked start.

The desktop launcher has no media access by default. These commands apply to **one session**. Substitute the exact path of your working copy. Keep the quotes and `:ro`. Never grant the entire home or disk. For **search only**, use the first command. For **folder export**, create two empty private folders called `Catalogos` and `Copias`, separate from one another and the source. Then use the second command. Omit the `Copias` line to save a catalog without authorizing export.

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

### Privacy and removal

Your selected catalog, exports and reports persist. Optional field encryption does not cover the whole database or the exported copies. Protect the disk. The app saves no thumbnail cache or search history. The desktop and Flatpak can retain installation data, directories, loader caches and prior grants. An interruption may leave partial output. The program does not clean up unrelated files.

To uninstall without requesting data removal use `flatpak uninstall --user local.pfsorter.PenguinFrameSorter//1.0`. See `licencias/` for notices and `modelos.json`, `componentes.tsv` and `archivos.tsv` for inventory. This independent project is offered without warranty to the extent allowed by law. Original project code was generated entirely by AI. Dependencies and models have their own authors.
