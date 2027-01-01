# Continuar el proyecto / Continue development

[Español](#español) · [English](#english) · [Reglas y mapa / Rules and map](AGENTS.md) · [Inicio / Home](README.md)

## Español

### En un minuto

Penguin Frame Sorter ordena fotos y vídeos por temas en el propio equipo. Proyecto de **CyberDi3go**, GPL-3.0-or-later, código generado íntegramente con IA. La versión actual es la **2.0**, un único Flatpak para Linux x86_64 con los modelos dentro.

- **Qué hace.** Lee una carpeta en solo lectura, clasifica en 38 temas dentro de 12 carpetas, separa las copias exactas y crea copias ordenadas y verificadas.
- **Qué no hace nunca.** Conectarse, borrar, mover o cambiar un original, abrir una carpeta excluida.
- **Dónde está todo.** [AGENTS.md](AGENTS.md) tiene las reglas, el mapa de módulos y cómo probar. [RECONSTRUIR.md](manual/RECONSTRUIR.md) explica cómo compilar desde un clon limpio.

### Prioridades, por orden

1. Conservar los originales y respetar las exclusiones.
2. Mantener el aislamiento. Si falla, no se abre.
3. Contar cada archivo y verificar cada copia.
4. Acertar con los temas sin ocultar las dudas.
5. Ser simple de usar.
6. Ser rápido.

### Decisiones de diseño de la 2.0

- **Tres secciones.** Carpetas, Repetidas y Por revisar. Las opciones raras están plegadas en **Opciones avanzadas** o en el menú. No añadas secciones sin una razón fuerte.
- **Sin carpeta privada aparte.** Los documentos y lo delicado van a su tema. Al crear copias se pregunta una vez si se incluyen. Hay una opción para taparlos en pantalla.
- **Repetidas son solo copias exactas.** Las parecidas van en otra lista y nunca se apartan solas. Las copias de más se guardan en **Repetidas apartadas**, no se pierden.
- **El progreso vive en `~/.penguinFrameSorter`.** Es la única carpeta con permiso fijo en el Flatpak.
- **Dos modelos.** Rápido y máxima precisión. Se cargan una vez y los procesos comparten esa memoria.
- **Un tema por foto.** La red da una lista de números y una capa lineal propia elige el tema. Los umbrales separan seguro, dudoso y sin tema. Detalles y cifras en [MODELOS.md](manual/MODELOS.md).
- **Aspecto de GNOME.** Colores de Adwaita, iconos de Papirus, letra Inter, listas con tarjetas y botones grandes. Se dibuja con Qt dentro del paquete, sin servicios del escritorio.

### Por qué no usa la gráfica

Se estudió a fondo y se descartó para la 2.0. El motivo es de seguridad, no de velocidad.

1. **El permiso es de toda la aplicación.** Flatpak no puede dar la tarjeta a un solo proceso. Con `--device=dri` la tendrían también los que abren fotos y vídeos, que son la parte más expuesta. Desde Flatpak 1.18 ese permiso incluye además `/dev/kfd`.
2. **El controlador es código enorme en el núcleo.** El filtro actual bloquea todas las órdenes de dispositivos. Habría que abrir decenas.
3. **El diseño de prueba tenía agujeros.** Si fallaba el arranque, la ventana de aviso se quedaba con la tarjeta abierta. Las barreras adicionales rompían los montajes privados del laboratorio. El canal único no soportaba el análisis en paralelo.
4. **No se ha probado en una tarjeta real.** Vulkan por software no demuestra nada sobre AMD, Intel o NVIDIA.

Para retomarlo haría falta un proceso que solo reciba números, no fotos ni rutas, creado antes que los demás, con su propio filtro y sus reglas de Landlock, cierre de la tarjeta en todos los otros procesos también en el camino de fallo, un canal por trabajo, límites de memoria y tiempo, comparación de cada lote con el procesador y pruebas en hardware físico. Debe ir apagado hasta pasar esa comprobación en cada equipo.

### Cómo mejorar la IA

- Los temas y sus frases están en `pfsorter/temas.py` y `pfsorter/clases.py`. Los números de tema no cambian nunca de significado.
- La capa de cada modelo es `pfsorter/temas-<modelo>.f16`. Si cambias los temas o el modelo, ajústala de nuevo, actualiza su suma en `util/kit.py` y sube `conceptos.VERSION` para que los catálogos se vuelvan a analizar.
- Ajusta con imágenes públicas de licencia abierta. Mide con otras distintas, separadas antes de empezar. Publica también los errores y las dudas.
- Lo que más falla son objetos sueltos, cajas, dibujos y juegos frente a capturas.

### Pendiente

- Repetir la instalación y los recorridos en más escritorios y distribuciones reales.
- Medir con fotos personales cedidas con permiso, más variadas que las públicas.
- Revisar uno a uno los [avisos de dependencias](manual/AVISOS.md) y una auditoría independiente.
- Motor de tarjeta gráfica, con las condiciones de arriba.
- Windows. Lo de `plataformas/windows/` es solo un experimento y no abre fotos.

## English

### In one minute

Penguin Frame Sorter organizes photos and videos by topic on the user's own computer. A **CyberDi3go** project, GPL-3.0-or-later, with code generated entirely by AI. The current version is **2.0**, a single Flatpak for Linux x86_64 with its models inside.

- **What it does.** Reads one folder read-only, sorts it into 38 topics in 12 folders, separates exact duplicates and creates organized, verified copies.
- **What it never does.** Go online, delete, move or change an original, open an excluded folder.
- **Where things are.** [AGENTS.md](AGENTS.md) holds the rules, module map and tests. [RECONSTRUIR.md](manual/RECONSTRUIR.md#english) covers building from a clean clone.

### Priorities, in order

1. Preserve originals and honor exclusions.
2. Keep the containment. If it fails, do not open.
3. Account for every file and verify every copy.
4. Get topics right without hiding doubts.
5. Be simple to use.
6. Be fast.

### Design decisions in 2.0

- **Three sections.** Folders, Duplicates and To review. Rare options are folded under **Advanced options** or in the menu. Do not add sections without a strong reason.
- **No separate private folder.** Documents and delicate items go to their topic. Creating copies asks once whether to include them. A preference covers them on screen.
- **Duplicates are exact copies only.** Similar photos have their own list and are never set aside automatically. Extra copies are kept in **Duplicates set aside**.
- **Progress lives in `~/.penguinFrameSorter`.** It is the only folder with a permanent Flatpak grant.
- **Two models.** Fast and maximum precision. Loaded once and shared between processes.
- **One topic per photo.** The network returns numbers and our own linear layer picks the topic. Thresholds separate sure, unsure and no topic. See [MODELOS.md](manual/MODELOS.md#english).
- **GNOME look.** Adwaita colors, Papirus icons, Inter font, card lists and large buttons. Drawn with Qt inside the package, with no desktop services.

### Why it does not use the graphics card

It was studied in depth and left out of 2.0 for security reasons, not speed.

1. **The permission covers the whole app.** Flatpak cannot give the card to a single process. With `--device=dri` the photo and video decoders, the most exposed part, would have it too. Since Flatpak 1.18 that permission also includes `/dev/kfd`.
2. **The driver is a huge amount of kernel code.** The current filter blocks every device command. Dozens would have to be allowed.
3. **The trial design had holes.** On a failed start, the warning window kept the card open. The extra barriers broke the lab's private mounts. A single channel could not serve parallel analysis.
4. **It has not been tested on a real card.** Software Vulkan proves nothing about AMD, Intel or NVIDIA.

Resuming it needs a process that only receives numbers, never photos or paths, created before the others, with its own filter and Landlock rules, the card closed in every other process including the failure path, one channel per job, memory and time limits, comparison of each batch against the processor, and tests on physical hardware. It must stay off until that check passes on each computer.

### Improving the AI

- Topics and their phrases are in `pfsorter/temas.py` and `pfsorter/clases.py`. Topic numbers never change meaning.
- Each model's layer is `pfsorter/temas-<model>.f16`. If you change topics or models, fit it again, update its checksum in `util/kit.py` and raise `conceptos.VERSION` so catalogs are analyzed again.
- Fit with openly licensed public images. Measure with different ones, set aside before starting. Publish errors and doubts too.
- The weakest cases are single objects, boxes, drawings and games versus screenshots.

### Open work

- Repeat installation and journeys on more real desktops and distributions.
- Measure with consented personal photos, more varied than the public ones.
- Review [dependency advisories](manual/AVISOS.md) one by one and obtain an independent audit.
- A graphics card engine, under the conditions above.
- Windows. `plataformas/windows/` is only an experiment and opens no photos.
