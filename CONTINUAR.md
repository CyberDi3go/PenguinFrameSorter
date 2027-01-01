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

### La tarjeta gráfica

Flatpak da la tarjeta a toda la aplicación o a nadie. Por eso el resto de procesos pierde ese acceso antes de abrir una sola foto y solo queda un motor que puede usarla.

1. **Un programa aparte.** `seguridad/grafica.c` usa ggml con Vulkan, de Debian, y el controlador abierto de AMD que trae la plataforma de Flatpak. `lanzar.c` crea los motores dormidos antes de limitar al resto, y solo los despierta cuando ha comprobado el paquete entero.
2. **No sabe nada.** Recibe cuadrados de píxeles ya reducidos y devuelve números. No tiene carpetas, red ni nombres. Lee los modelos, prepara la tarjeta y después pierde el permiso de abrir archivos o crear procesos.
3. **No se le cree.** `pfsorter/grafica.py` compara con el procesador un dibujo de control, seis imágenes de prueba, las 20 primeras fotos y una de cada 50. Si algo no coincide, se cierra y sigue el procesador con los mismos resultados.
4. **Encendida de serie, con interruptor en Opciones.** Sin una AMD compatible, con un fallo o con el permiso quitado, trabaja el procesador.

**Riesgo que queda.** El motor habla con el controlador amdgpu del núcleo, que es código enorme. El filtro admite solo las órdenes necesarias, pero un fallo grave de ese controlador podría saltarse el aislamiento. Quien no lo quiera puede retirar el permiso. Está explicado en [SEGURIDAD.md](manual/SEGURIDAD.md#la-tarjeta-gráfica).

**Lo que falta.** Se ha probado con una tarjeta simulada dentro del paquete instalado. Hacen falta ensayos en tarjetas AMD físicas, y el modo de matrices cooperativas solo se acepta si pasa la comprobación. Intel y NVIDIA no están admitidas.

### Cómo mejorar la IA

- Los temas y sus frases están en `pfsorter/temas.py` y `pfsorter/clases.py`. Los números de tema no cambian nunca de significado.
- La capa de cada modelo es `pfsorter/temas-<modelo>.f16`. Si cambias los temas o el modelo, ajústala de nuevo, actualiza su suma en `util/kit.py` y sube `conceptos.VERSION` para que los catálogos se vuelvan a analizar.
- Ajusta con imágenes públicas de licencia abierta. Mide con otras distintas, separadas antes de empezar. Publica también los errores y las dudas.
- Lo que más falla son objetos sueltos, cajas, dibujos y juegos frente a capturas.

### Pendiente

- Repetir la instalación y los recorridos en más escritorios y distribuciones reales.
- Medir con fotos personales cedidas con permiso, más variadas que las públicas.
- Revisar uno a uno los [avisos de dependencias](manual/AVISOS.md) y una auditoría independiente.
- Probar el motor de la tarjeta en varias AMD físicas.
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
- **Two models.** Fast and high accuracy. Loaded once and shared between processes.
- **One topic per photo.** The network returns numbers and our own linear layer picks the topic. Thresholds separate sure, unsure and no topic. See [MODELOS.md](manual/MODELOS.md#english).
- **GNOME look.** Adwaita colors, Papirus icons, Inter font, card lists and large buttons. Drawn with Qt inside the package, with no desktop services.

### The graphics card

Flatpak gives the card to the whole app or to nobody. So every other process loses that access before opening a single photo, and only one engine is left able to use it.

1. **A separate program.** `seguridad/grafica.c` uses ggml with Vulkan, from Debian, and the open AMD driver shipped by the Flatpak platform. `lanzar.c` creates the engines asleep before restricting everything else, and only wakes them once the whole package has been verified.
2. **It knows nothing.** It receives squares of already reduced pixels and returns numbers. It has no folders, network or names. It reads the models, prepares the card and then loses the right to open files or create processes.
3. **It is not trusted.** `pfsorter/grafica.py` compares a control drawing, six test images, the first 20 photos and one in every 50 against the processor. If anything differs it is closed and the processor carries on with the same results.
4. **On by default, with a switch in Preferences.** Without a compatible AMD card, after a failure or with the permission removed, the processor does the work.

**Remaining risk.** The engine talks to the kernel's amdgpu driver, which is a huge amount of code. The filter only allows the commands it needs, but a serious flaw in that driver could bypass the isolation. Anyone who prefers not to take it can remove the permission, as explained in [SEGURIDAD.md](manual/SEGURIDAD.md#the-graphics-card).

**What is missing.** It was tested with a simulated card inside the installed package. It needs tests on physical AMD cards, and the cooperative matrix mode is only accepted if it passes the check. Intel and NVIDIA are not supported.

### Improving the AI

- Topics and their phrases are in `pfsorter/temas.py` and `pfsorter/clases.py`. Topic numbers never change meaning.
- Each model's layer is `pfsorter/temas-<model>.f16`. If you change topics or models, fit it again, update its checksum in `util/kit.py` and raise `conceptos.VERSION` so catalogs are analyzed again.
- Fit with openly licensed public images. Measure with different ones, set aside before starting. Publish errors and doubts too.
- The weakest cases are single objects, boxes, drawings and games versus screenshots.

### Open work

- Repeat installation and journeys on more real desktops and distributions.
- Measure with consented personal photos, more varied than the public ones.
- Review [dependency advisories](manual/AVISOS.md) one by one and obtain an independent audit.
- Test the graphics engine on several physical AMD cards.
- Windows. `plataformas/windows/` is only an experiment and opens no photos.
