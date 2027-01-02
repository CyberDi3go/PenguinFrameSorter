# Continuar el proyecto / Continue development

[Español](#español) · [English](#english) · [Reglas y mapa / Rules and map](AGENTS.md) · [Inicio / Home](README.md)

## Español

### En un minuto

Penguin Frame Sorter ordena fotos y vídeos por temas en el propio equipo. Proyecto de **CyberDi3go**, GPL-3.0-or-later, código generado íntegramente con IA. La versión actual es la **2.0**, un único Flatpak para Linux x86_64 con los modelos dentro.

- **Qué hace.** Lee una carpeta, clasifica en 41 temas dentro de 13 carpetas y separa las copias exactas. Después ordena esa misma carpeta o crea copias ordenadas y verificadas en otra. Un asistente entiende peticiones escritas para buscar, mover y corregir.
- **Qué no hace nunca.** Conectarse, borrar, sobrescribir o modificar un original, moverlo sin que la persona lo confirme, abrir una carpeta excluida.
- **Dónde está todo.** [AGENTS.md](AGENTS.md) tiene las reglas, el mapa de módulos y cómo probar. [RECONSTRUIR.md](manual/RECONSTRUIR.md) explica cómo compilar desde un clon limpio.

### Prioridades, por orden

1. Conservar los originales y respetar las exclusiones.
2. Mantener el aislamiento. Si falla, no se abre.
3. Contar cada archivo y verificar cada copia.
4. Acertar con los temas sin ocultar las dudas.
5. Ser simple de usar.
6. Ser rápido.

### Decisiones de diseño de la 2.0

- **Tres secciones.** Carpetas, Personas y Repetidas. Toda foto está siempre en una carpeta y no hay lista de dudosas. Lo que no se pudo abrir sale como una carpeta más, solo si lo hay. Las opciones raras están plegadas en **Opciones avanzadas** o en el menú. No añadas secciones sin una razón fuerte.
- **Sin carpeta privada aparte.** Los documentos y lo delicado van a su tema. Al crear copias se pregunta una vez si se incluyen. Hay una opción para taparlos en pantalla.
- **Repetidas son solo copias exactas.** Las parecidas van en otra lista y nunca se apartan solas. Las copias de más se guardan en **Repetidas apartadas**, no se pierden.
- **El progreso vive en `~/.penguinFrameSorter`.** Es la única carpeta con permiso fijo en el Flatpak.
- **Una IA para las fotos y otra para hablar.** SigLIP 2 so400m clasifica y busca. Qwen3-VL 4B entiende lo que se le pide y mira fotos concretas. Se cargan una vez y los procesos comparten esa memoria.
- **Segunda mirada.** Al terminar, otra red comprueba el resultado. Con la tarjeta, la grande mira todas las fotos, de menos a más seguras. En el procesador, solo las de 0,92 o menos. La grande ve siempre todas las carpetas, con lo que va en cada una, y reparte su respuesta entre ellas. `asistente.juntar` suma lo que reparten las dos, con un peso para cada mirada. Si queda por debajo de `FIRME` (0,95), describe la foto y contesta otra vez, y en una segunda vuelta mira solo el centro con las carpetas al revés. La ligera elige entre los tres temas más probables y solo en las dudas. Toda foto acaba en una carpeta, y si ninguna sabe qué es, en **Otros objetos**. Las reglas están en `asistente.juntar` y `asistente.decidir`. Los pesos se ajustaron con fotos públicas. Si cambian los textos, las carpetas o un modelo, hay que volver a ajustarlos y medir con fotos nuevas. Una foto pequeña se le da con un mínimo de detalle (`image_min_tokens` en `seguridad/charla.cpp`), porque con menos se inventa lo que ve. De un vídeo se le da una hoja con varios momentos. Va por detrás mientras se usa la biblioteca, y una tarea nueva la detiene.
- **Dos modelos para la segunda mirada.** Gemma 4 12B es el preciso y pide unos 9 GB libres en la tarjeta. Qwen3-VL 4B es el ligero y el del asistente. El grande va en partes de menos de 2 GB que hace [util/partir.py](util/partir.py) sin cambiar un solo peso.
- **Ordenar la misma carpeta es una elección.** Hace falta elegirlo, decir que hay otra copia y confirmar el resumen. Cada archivo se renombra con `RENAME_NOREPLACE`, se anota antes en un diario y se puede devolver a su sitio.
- **El asistente propone y el código decide.** La red contesta con una forma fija. `asistente.py` quita todo lo que no esté en la frase y arregla sus descuidos con reglas escritas, que se comprueban en `pruebas/ordenes.py`. Los cambios se enseñan antes de aplicarse.
- **Abrir sin repetir.** Una carpeta terminada se abre desde lo guardado. Se recorre para ver qué cambió, pero solo se leen las fotos nuevas o distintas, y solo si se pide.
- **Personas.** `caras.py` junta caras por parecido medio y nunca dos de la misma foto. Los nombres y las correcciones de la persona mandan y sobreviven a otro análisis.
- **Un tema por foto.** La red da una lista de números y una capa lineal propia elige el tema. La foto va siempre al más probable, y la seguridad solo decide cuáles mira la segunda IA. Detalles y cifras en [MODELOS.md](manual/MODELOS.md).
- **Aspecto de GNOME.** Colores de Adwaita, iconos de Papirus, letra Inter, listas con tarjetas y botones grandes. Se dibuja con Qt dentro del paquete, sin servicios del escritorio.

### La tarjeta gráfica

Flatpak da la tarjeta a toda la aplicación o a nadie. Por eso el resto de procesos pierde ese acceso antes de abrir una sola foto y solo quedan dos motores que pueden usarla, uno por cada IA.

1. **Programas aparte.** `seguridad/grafica.c` lleva la red que clasifica y `seguridad/repaso.c` la segunda IA. Comparten las barreras de `tarjeta.h`. Usan ggml con Vulkan, de Debian, y los controladores abiertos de AMD, Intel y NVIDIA (nouveau) que trae la plataforma de Flatpak. Cada uno tiene su lista cerrada de órdenes en `grafica.h`. `lanzar.c` crea los motores dormidos antes de limitar al resto, y solo los despierta cuando ha comprobado el paquete entero. La segunda IA recibe en cada turno una foto reducida, una pregunta corta y las respuestas que valen. Así sirve para las dudosas y para comprobar búsquedas (`asistente.miradas`, `encargos.cotejar`).
2. **No sabe nada.** Recibe píxeles ya reducidos y devuelve números, o el nombre de un tema de una lista cerrada. No tiene carpetas, red ni nombres. Lee los modelos, prepara la tarjeta y después pierde el permiso de abrir archivos o crear procesos.
3. **No se le cree.** `pfsorter/grafica.py` compara con el procesador un dibujo de control, seis imágenes de prueba, las 20 primeras fotos y una de cada 50. Si algo no coincide, se cierra y sigue el procesador con los mismos resultados. La segunda IA ligera se compara en las 12 primeras dudosas y en una de cada 100, y admite hasta una distinta de cada cuatro, porque son fotos en el límite y el cálculo no es idéntico. La grande se comprueba con dibujos de respuesta conocida.
4. **Encendida de serie, con interruptor en Preferencias.** Sin una tarjeta compatible, con un fallo o con el permiso quitado, trabaja el procesador.

**Riesgo que queda.** El motor habla con el controlador de la tarjeta en el núcleo, que es código enorme. El filtro admite solo las órdenes necesarias, pero un fallo grave de ese controlador podría saltarse el aislamiento. Quien no lo quiera puede retirar el permiso. Está explicado en [SEGURIDAD.md](manual/SEGURIDAD.md#la-tarjeta-gráfica).

**Lo que falta.** Se ha probado con una tarjeta simulada dentro del paquete instalado. Los controladores de AMD, Intel (i915) y nouveau de Mesa preparan la red y responden con tarjetas simuladas, usando solo las órdenes permitidas. Intel con `xe` tiene su lista sacada del código de Mesa, sin simular. El motor de la segunda IA arrancó y respondió con una tarjeta AMD simulada. Con las simuladas de Intel y nouveau no llegó a arrancar, y en ese caso sigue el procesador. Hacen falta ensayos en tarjetas físicas, y el modo de matrices cooperativas solo se acepta si pasa la comprobación. Una gráfica integrada se usa solo si no es más lenta que el procesador. El controlador oficial de NVIDIA queda fuera, porque es cerrado, pide otros dispositivos y sus órdenes no se pueden filtrar una a una.

### Cómo mejorar la IA

- Los temas y sus frases están en `pfsorter/temas.py` y `pfsorter/clases.py`. Los números de tema no cambian nunca de significado.
- La capa propia es `pfsorter/temas-preciso.f16`. Si cambias los temas o el modelo, ajústala de nuevo, actualiza su suma en `util/kit.py` y sube `conceptos.VERSION` para que los catálogos se vuelvan a analizar.
- Ajusta con imágenes públicas de licencia abierta. Mide con otras distintas, separadas antes de empezar. Publica también los errores y las dudas.
- Lo que más falla son objetos sueltos, fotos diminutas o muy borrosas y las que enseñan dos cosas a la vez, como una persona delante de un mural. Las cifras están en [MODELOS.md](manual/MODELOS.md).
- Cuenta igual todas las versiones. Da siempre la cifra según la etiqueta y, aparte, la que sale de mirar los fallos uno a uno.
- Una segunda red más grande no acertó más. Con las mismas reglas y 449 fotos públicas al azar, Gemma 4 26B acertó 424 según la etiqueta y la de 12B, 427. Esas fotos ya se habían usado para ajustar las reglas con la de 12B, así que es un empate. Ocupa el doble y va más lenta. Pedirle que razonara antes de contestar tampoco mejoró las dudosas. Casi todos los fallos que quedan son fotos que caben en dos carpetas.
- Si el asistente entiende mal una frase, añádela primero a `pruebas/ordenes.py` con lo que contestó la red y lo que debía salir. Mide después con frases nuevas que no hayas usado para arreglarlo.

### Pendiente

- Repetir la instalación y los recorridos en más escritorios y distribuciones reales.
- Medir con fotos personales cedidas con permiso, más variadas que las públicas.
- Revisar uno a uno los [avisos de dependencias](manual/AVISOS.md) y una auditoría independiente.
- Probar el motor en tarjetas físicas de AMD, Intel y NVIDIA con nouveau.
- Ideas para acertar más, todas sin medir. Aprender mejor de las correcciones, revisar las dudosas por bloques parecidos, señalar las ya colocadas que no encajan en su carpeta y volver a mirar los vídeos, que es donde más falla.
- Windows. Lo de `plataformas/windows/` es solo un experimento y no abre fotos.

## English

### In one minute

Penguin Frame Sorter organizes photos and videos by topic on the user's own computer. A **CyberDi3go** project, GPL-3.0-or-later, with code generated entirely by AI. The current version is **2.0**, a single Flatpak for Linux x86_64 with its models inside.

- **What it does.** Reads one folder, sorts it into 41 topics in 13 folders and separates exact duplicates. It then organizes that same folder or creates organized, verified copies elsewhere. An assistant understands written requests to search, move and correct.
- **What it never does.** Go online, delete, overwrite or modify an original, move one without the person's confirmation, open an excluded folder.
- **Where things are.** [AGENTS.md](AGENTS.md) holds the rules, module map and tests. [RECONSTRUIR.md](manual/RECONSTRUIR.md#english) covers building from a clean clone.

### Priorities, in order

1. Preserve originals and honor exclusions.
2. Keep the containment. If it fails, do not open.
3. Account for every file and verify every copy.
4. Get topics right without hiding doubts.
5. Be simple to use.
6. Be fast.

### Design decisions in 2.0

- **Three sections.** Folders, People and Duplicates. Every photo is always in a folder and there is no list of unsure ones. What could not be opened shows as one more folder, only if there is any. Rare options are folded under **Advanced options** or in the menu. Do not add sections without a strong reason.
- **No separate private folder.** Documents and delicate items go to their topic. Creating copies asks once whether to include them. A preference covers them on screen.
- **Duplicates are exact copies only.** Similar photos have their own list and are never set aside automatically. Extra copies are kept in **Duplicates set aside**.
- **Progress lives in `~/.penguinFrameSorter`.** It is the only folder with a permanent Flatpak grant.
- **One AI for photos and one for talking.** SigLIP 2 so400m sorts and searches. Qwen3-VL 4B understands requests and looks at specific photos. Loaded once and shared between processes.
- **Second look.** When done, another network checks the result. With the card, the large one looks at every photo, from least to most certain. On the processor, only those at 0.92 or less. The large one always sees every folder, with what goes in each, and spreads its answer among them. `asistente.juntar` adds up what both spread, with a weight for each look. Below `FIRME` (0.95) it describes the photo and answers again, and in a second round it looks only at the center with the folders reversed. The light one chooses among the three most likely topics, only when in doubt. Every photo ends up in a folder, and if neither can tell what it is, in **Other objects**. The rules are in `asistente.juntar` and `asistente.decidir`. The weights were adjusted with public photos. If the texts, the folders or a model change, they must be adjusted again and measured with new photos. A small photo is given to it with a minimum of detail (`image_min_tokens` in `seguridad/charla.cpp`), because with less it makes up what it sees. Of a video it gets a sheet with several moments. It runs in the background while the library is in use, and a new job stops it.
- **Two models for the second look.** Gemma 4 12B is the precise one and needs about 9 GB free on the card. Qwen3-VL 4B is the light one, also used by the assistant. The large one is split into parts under 2 GB by [util/partir.py](util/partir.py) without changing a single weight.
- **Organizing the same folder is a choice.** It has to be chosen, the person states there is another copy and confirms the summary. Each file is renamed with `RENAME_NOREPLACE`, logged first in a journal and can be put back.
- **The assistant proposes and the code decides.** The network answers in a fixed shape. `asistente.py` removes anything that is not in the phrase and repairs its slips with written rules, checked in `pruebas/ordenes.py`. Changes are shown before they are applied.
- **Opening without repeating.** A finished folder opens from what is saved. It is walked to see what changed, but only new or different photos are read, and only when asked.
- **People.** `caras.py` joins faces by average similarity and never two from the same photo. The person's names and corrections rule and survive another analysis.
- **One topic per photo.** The network returns numbers and our own linear layer picks the topic. The photo always goes to the most likely one, and the confidence only decides which ones the second AI looks at. See [MODELOS.md](manual/MODELOS.md#english).
- **GNOME look.** Adwaita colors, Papirus icons, Inter font, card lists and large buttons. Drawn with Qt inside the package, with no desktop services.

### The graphics card

Flatpak gives the card to the whole app or to nobody. So every other process loses that access before opening a single photo, and only two engines are left able to use it, one for each AI.

1. **Separate programs.** `seguridad/grafica.c` runs the network that classifies and `seguridad/repaso.c` the second AI. They share the barriers in `tarjeta.h`. They use ggml with Vulkan, from Debian, and the open AMD, Intel and NVIDIA (nouveau) drivers shipped by the Flatpak platform. Each one has its closed list of commands in `grafica.h`. `lanzar.c` creates the engines asleep before restricting everything else, and only wakes them once the whole package has been verified. In each turn the second AI gets a reduced photo, a short question and the allowed answers. That serves both the unsure photos and the checking of searches (`asistente.miradas`, `encargos.cotejar`).
2. **It knows nothing.** It receives already reduced pixels and returns numbers, or the name of a topic from a closed list. It has no folders, network or names. It reads the models, prepares the card and then loses the right to open files or create processes.
3. **It is not trusted.** `pfsorter/grafica.py` compares a control drawing, six test images, the first 20 photos and one in every 50 against the processor. If anything differs it is closed and the processor carries on with the same results. The light second AI is compared on the first 12 unsure photos and one in every 100, and up to one in four may differ, because these are borderline photos and the computation is not identical. The large one is checked with drawings of known answer.
4. **On by default, with a switch in Preferences.** Without a supported card, after a failure or with the permission removed, the processor does the work.

**Remaining risk.** The engine talks to the card's kernel driver, which is a huge amount of code. The filter only allows the commands it needs, but a serious flaw in that driver could bypass the isolation. Anyone who prefers not to take it can remove the permission, as explained in [SEGURIDAD.md](manual/SEGURIDAD.md#the-graphics-card).

**What is missing.** It was tested with a simulated card inside the installed package. Mesa's AMD, Intel (i915) and nouveau drivers prepare the network and answer with simulated cards, using only the allowed commands. Intel with `xe` has its list taken from Mesa's source, not simulated. The second AI's engine started and answered with a simulated AMD card. With the simulated Intel and nouveau ones it did not start, and then the processor carries on. It needs tests on physical cards, and the cooperative matrix mode is only accepted if it passes the check. Integrated graphics are used only if they are not slower than the processor. NVIDIA's official driver is left out, because it is closed, needs other devices and its commands cannot be filtered one by one.

### Improving the AI

- Topics and their phrases are in `pfsorter/temas.py` and `pfsorter/clases.py`. Topic numbers never change meaning.
- Our own layer is `pfsorter/temas-preciso.f16`. If you change topics or the model, fit it again, update its checksum in `util/kit.py` and raise `conceptos.VERSION` so catalogs are analyzed again.
- Fit with openly licensed public images. Measure with different ones, set aside before starting. Publish errors and doubts too.
- The weakest cases are single objects, tiny or very blurry photos and those showing two things at once, such as a person in front of a mural. Figures are in [MODELOS.md](manual/MODELOS.md#english).
- Count every version the same way. Always give the figure going by the label and, separately, the one that comes from looking at each failure.
- A larger second network was not more accurate. With the same rules and 449 random public photos, Gemma 4 26B got 424 right going by the label and the 12B one 427. Those photos had already been used to adjust the rules with the 12B one, so it is a tie. It takes twice the space and is slower. Asking it to reason before answering did not improve the doubtful ones either. Most of the remaining failures are photos that fit in two folders.
- If the assistant misunderstands a phrase, first add it to `pruebas/ordenes.py` with the network's answer and the expected result. Then measure with new phrases you did not use to fix it.

### Open work

- Repeat installation and journeys on more real desktops and distributions.
- Measure with consented personal photos, more varied than the public ones.
- Review [dependency advisories](manual/AVISOS.md) one by one and obtain an independent audit.
- Test the engine on physical AMD and Intel cards, and NVIDIA with nouveau.
- Ideas for better accuracy, none measured yet. Learn more from corrections, review doubtful photos in similar groups, point out filed photos that do not fit their folder, and look again at videos, which is where it fails the most.
- Windows. `plataformas/windows/` is only an experiment and opens no photos.
