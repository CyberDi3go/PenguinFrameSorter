# Penguin Frame Sorter 2.0 · Linux x86_64

[Español](#español) · [English](#english) · [CyberDi3go](https://github.com/CyberDi3go/PenguinFrameSorter)

## Español

### Qué es esta edición

- Aplicación `local.pfsorter.PenguinFrameSorter`, rama `1.0` para que se actualice encima de las anteriores. Revisión OSTree `1c7907ac25c93f32ea955de7931b4c3f71489549d08a70d40641ac44e897c2bd`.
- [Suma del archivo](../terceros/flatpak-2.0.sha256) · [Inventario SPDX](../terceros/flatpak-2.0.spdx.json) · [Huellas internas](../terceros/publicacion-2.0.sha256) · [Cómo reconstruirla](RECONSTRUIR.md).
- Usa el procesador y, si hay una compatible, la tarjeta gráfica. Permisos permanentes: `x11`, `dri` y `~/.penguinFrameSorter`.

### Qué se ha probado

Con imágenes sintéticas o públicas. Nunca con una colección personal.

| Comprobación | Resultado |
|---|---|
| Acierto de la IA | Examen de 2.176 imágenes públicas apartadas antes de ajustar y 600 fotos al azar juzgadas a ciegas. Cifras en [MODELOS.md](MODELOS.md), también por tema y con fotos estropeadas. |
| Asistente | `ordenes` y `encargos`, y seis listas de peticiones escritas antes de ver ninguna respuesta. Cifras en [MODELOS.md](MODELOS.md). |
| Ordenar en la misma carpeta | `mudanza` y `ordenar`. Mover nunca borra ni pisa, también si se corta a mitad, y se puede deshacer. |
| Compilación | Desde un clon limpio, con las 152 entradas externas cotejadas por tamaño y SHA-256. |
| Aislamiento | `aislamiento`, `test_muros`, `primer_muro`, `contexto_flatpak`, `protecciones` y `canal`. |
| Tarjeta gráfica | `grafica` con motores sintéticos que fallan de 18 formas. Motor real dentro del paquete instalado con una tarjeta simulada por software (llvmpipe), con los mismos resultados que el procesador. El controlador de AMD preparó el modelo y respondió con una tarjeta simulada, sin calcular de verdad. Ningún otro proceso pudo abrir la tarjeta. |
| Originales | Contenido, fechas y permisos intactos en todos los recorridos. Solo cambia la carpeta, y solo al ordenar en el mismo sitio. Las ramas excluidas no se abren. |
| Interfaz | Español e inglés, claro, oscuro y negro, del 100 % al 300 %. La ventana se ha movido, ampliado, minimizado y cerrado con ratón simulado en Mutter 46 con X11. |
| Cierre inesperado | Se mata el programa a mitad del análisis y al abrirlo sigue donde estaba. |
| Colección grande | 100.000 archivos sintéticos pequeños. |
| Formatos | Muestras públicas de cámaras, vídeos y formatos raros, identificadas en `terceros/`. |
| Paquete instalado | Instalado desde el mismo archivo `.flatpak` que se publica y probado en Debian 13 y Arch Linux. `flatpak_nativo` analiza, copia 7 de 7 archivos verificados, recupera el progreso al reabrir y no hace ninguna llamada de red. Con el selector de carpetas del escritorio se ordenaron 19 archivos en la misma carpeta, se deshizo y volvieron idénticos. El asistente buscó, movió a una carpeta nueva y deshizo. |

Resultados literales en [ensayos-2-0.txt](../pruebas/evidencia/ensayos-2-0.txt) y [examen-2-0.txt](../pruebas/evidencia/examen-2-0.txt).

### Corregido en la segunda compilación

La 2.0 se volvió a compilar antes de publicarla, con el mismo número. Las huellas de la primera están en `terceros/historico/` con el nombre `2.0-inicial`.

- **Catálogo anterior.** Al abrir una carpeta ya analizada con una compilación anterior salía el error PERMISO. El proceso que trae ese catálogo cambiaba el nombre de una carpeta y su propia barrera lo impide. Ahora solo cambia nombres de archivos. La barrera es la misma y lo comprueba `traslado`, que no existía.
- **Barra de GNOME.** La ventana y el acceso del menú comparten nombre y ya se puede fijar.
- **Puntero.** La app dibuja los suyos con el tamaño del escritorio. Sin los temas del equipo, que no puede leer, salían minúsculos.
- **Ventana de carpetas.** Empieza siempre en una que existe. Antes el escritorio avisaba de un error si la última ya no estaba.
- **Botones cortados** al abrir el asistente en una ventana estrecha. El puntero, el nombre de la ventana y estos botones los comprueba ahora `escritorio`.

### Cambios posteriores, pendientes de compilar

- **Tamaño.** La aplicación se ajusta sola a la resolución y a la escala de cada pantalla, también a las personalizadas, y eso es siempre el 100 %. Desde el menú se agranda o se reduce a partir de ahí. Medido en GNOME 48 con dos pantallas virtuales del 100 % al 200 %.
- **Textos.** Fuera los avisos sobre la privacidad y los vectores faciales, que ya no corresponden a nada, y unos cuarenta textos que se podían malinterpretar. El progreso dice «Paso 2 de 4» con palabras llanas.
- **Línea de progreso.** No se ensancha ni se encoge al cambiar las cifras.
- **Botones.** Los de icono son cuadrados con las esquinas redondeadas. El borde azul del foco sale al usar el teclado y no con el ratón.
- **Mosaicos y varios escritorios.** Al volver de otro escritorio, la ventana ya no se va al centro. Cabe también en media pantalla de 1920 puntos, con la barra lateral plegada en iconos.
- **Monitor apagado.** Al apagarlo y encenderlo con la aplicación abierta, todo quedaba descolocado y con otra escala. Ahora cada ventana recupera su tamaño y su sitio. Comprobado quitando y devolviendo la única pantalla de un GNOME 48, con la ventana normal, maximizada y con un diálogo abierto.
- **Más tarjetas gráficas.** Además de AMD, el motor admite Intel (i915 y xe) y NVIDIA con el controlador libre. Cada una tiene su lista cerrada de órdenes. Los controladores de AMD, i915 y nouveau prepararon la red y respondieron con tarjetas simuladas, sin calcular de verdad. Una integrada solo se usa si no es más lenta que el procesador. Con el controlador oficial de NVIDIA trabaja el procesador.
- **Más procesadores.** Las bibliotecas del paquete se cargaron y la red de caras dio el mismo resultado en 13 procesadores emulados de Intel y AMD, desde Core 2 y Opteron hasta Skylake y EPYC.
- **Final del análisis.** Los vídeos se reparten entre las fotos y los últimos archivos son fotos. Antes podían quedar varios vídeos para el final, con la tarjeta parada.
- **Barra de KDE y XFCE.** La ventana lleva también el nombre que miran ellos. En GNOME 48 se ha comprobado que deja fijarla. En KDE y XFCE no se ha probado.
- **Aviso al terminar.** Si estás en otra ventana, el escritorio te avisa. No lleva nombres ni rutas.
- **Detalles.** La fecha de una foto se lee como «9 ago 2024, 10:11» y el diálogo de ordenar ya no queda recortado por abajo. Las fechas del informe de copias también se leen, con la hora en UTC. La casilla de la otra copia dice lo mismo en todas las variantes.
- **Un solo permiso.** Al crear copias, los documentos y lo sensible se preguntan una sola vez, en el resumen y sin marcar. Si no lo marcas, puedes seguir sin ellos.
- **Progreso total.** La barra, el porcentaje y el tiempo son del trabajo entero, no de cada paso. Hay menos texto debajo, y ya no salen las cifras técnicas ni la ventana del recuento parcial. Los detalles son una lista con un dato por línea.
- **Nada queda pendiente.** Al acabar el análisis entras en tus carpetas. La segunda IA coloca por detrás todo lo que la primera no tenía claro, y arriba hay un círculo con su avance. Al pulsarlo se ven el porcentaje, el tiempo y los botones de pausar y parar. Con la tarjeta gráfica y la IA precisa comprueba después todas las demás, de menos a más seguras. Crear copias u ordenar la detiene, y se retoma al volver a abrir la carpeta.
- **Hechas sin querer.** Carpeta nueva para las fotos en las que no se distingue nada, como las del bolsillo o con un dedo delante. La decide la segunda IA y ninguna se borra.
- **Segunda IA más precisa.** Gemma 4 12B de Google, si la tarjeta tiene unos 9 GB libres. Con menos memoria se usa la ligera, Qwen3-VL 4B. Ve cada foto con más detalle que antes y con todas las carpetas delante. También comprueba los vídeos, con varios de sus momentos a la vez. Cuenta junto con la primera, y si no queda claro vuelve a mirar la foto de otra manera. En 600 fotos al azar nunca vistas acertó el 99,0 %. Se elige en **Preferencias → Segunda IA**.
- **Fotos pequeñas y vídeos.** Una foto pequeña le llega a la segunda IA con unas cuatro veces más detalle, así que ya no se inventa lo que no distingue. En un vídeo no cuentan los títulos ni los créditos. Al buscar se miran hasta cuatro momentos de cada vídeo y no uno solo.
- **Qué manda en cada foto.** Un paisaje claro con gente al fondo sigue en su paisaje. Si las dos IA ven a una persona, no cuenta la sala o el mural que tiene detrás, pero sí un coche o un animal que se ve claro. Un archivo que mide lo que una pantalla sigue en Capturas aunque enseñe un calendario o un reloj.
- **Segunda IA en la tarjeta.** Usa la tarjeta gráfica si tiene unos 6 GB de memoria propia. La lleva un segundo programa con las mismas barreras. Arrancó y respondió con una AMD simulada. Con las simuladas de Intel y nouveau no llegó a arrancar, y entonces trabaja el procesador.
- **Tarjeta o procesador.** Se elige en Preferencias. Abajo a la izquierda ya no pone «Sin conexión», solo **GPU** o **CPU**, y al pulsarlo se cambia.
- **Memoria.** Se midió una caché mayor del catálogo y pedir los archivos por adelantado. Ninguna aceleró nada, porque Linux ya usa la RAM libre para eso. No se han incluido.
- **Bajar con la rueda.** Las fotos salen todas seguidas y el desplazamiento es continuo. Lo elegido se mantiene al bajar. Las páginas siguen como opción.
- **Más sitio para las fotos.** La barra lateral se encoge a iconos con `F9`. Los botones están arriba y nada tapa las fotos por abajo. La barra de desplazamiento va pegada al borde.
- **Cambiar de carpeta.** Una ventana con las carpetas más probables delante y un solo clic. Al escribir un nombre nuevo, se crea.
- **Sin «Por revisar».** Toda foto está siempre en una carpeta, así que esa sección, los avisos de duda y los botones de confirmar desaparecen. Si un archivo no se pudo abrir, sale una carpeta llamada **No se abrieron**.
- **Personas.** Sección nueva con una cara por persona. Las caras se describen desde la foto a 1280 puntos y se juntan por parecido medio. En un conjunto público de 12.365 caras, el 99,7 % de las parejas juntadas eran de la misma persona y se encontró el 97,3 %. Antes se encontraba el 35,8 %. Con el botón derecho sobre una cara, o sobre varias fotos, se elige quién es entre los nombres ya puestos. Un nombre con una letra equivocada se corrige solo, y si puede ser otra persona se pregunta.
- **Abrir lo ya analizado.** Una carpeta terminada se abre al momento. **Buscar fotos nuevas** analiza solo las que faltan y **Borrar…** en Preferencias empieza de cero.
- **Filtros.** Fecha, carpeta y cámara se eligen de una lista con cuántas fotos tiene cada una. Antes había que escribirlas.
- **Visor.** Dice en qué carpeta está la foto. Solo ofrece ver sus copias si las hay, y ahí marca cuál es la buena.
- **Preferencias.** Antes se llamaban Opciones. Ordenadas en apariencia, inteligencia artificial y tus datos. **Abrir carpeta** funciona y la lista de modelos y formatos se ha rehecho.
- **Ventanas y textos.** Todas las ventanas comparten cabecera, márgenes y listas al estilo de GNOME. Los textos y los avisos de error se han reescrito en lenguaje corriente. **Empezar** queda siempre a la vista. Los cambios de carpeta avisan abajo un momento, con un botón para deshacer.
- **Apartadas y favoritas.** Lo que pides al asistente que aparte va a la carpeta **Apartadas** al ordenar. Antes solo llevaba una marca y volvía a su tema. Las «conservadas» se llaman ahora favoritas.
- **Atajos.** `F1` abre la guía, `Ctrl+,` las preferencias, `Ctrl+I` los informes y `Ctrl+?` la lista completa.
- **Asistente.** Ya no contesta que no sabe qué hacer con una palabra mal escrita. La conversación se puede borrar entera. La flecha de atrás vuelve al inicio y no a la búsqueda anterior. Las faltas corrientes se corrigen antes de buscar. Con 400 palabras estropeadas al azar arregló el 94 % y cambió mal una.
- **Búsquedas comprobadas.** El asistente enseña al momento lo que se ve con claridad. Lo que no está claro lo mira la segunda IA, una foto detrás de otra, y solo añade al final lo que confirma. Con la tarjeta mira hasta 400 por búsqueda y con el procesador 40. También comprueba lo que no debe salir, como en «playas sin gente», y con la tarjeta lo hace antes de proponer un cambio.
- **Órdenes más seguras.** Si la red del asistente se deja algo que la frase dice con claridad, como la cantidad, la calidad o el destino, lo ponen las reglas. Un nombre casi igual al de una persona que ya existe es esa persona. «Las más recientes» y «las más antiguas» van por fecha, y «Ana y Marcos» busca las fotos donde salen los dos.
- **Respuestas más rápidas.** Cuando la segunda IA o el asistente escriben una frase, ya no se repasa todo el vocabulario en cada palabra. Medido aparte con 262.144 palabras, ese repaso costaba 31 milésimas de segundo por palabra y ahora menos de una. Con las mismas fotos y preguntas, las nueve respuestas y su seguridad salieron idénticas a las de antes. Cada foto se lee una sola vez aunque haya que preguntar dos. Medido en el procesador con una foto, la segunda pregunta baja de 17 a 3 segundos y la respuesta es la misma.

### Expectativas que han cambiado

- **Documentos.** Un documento sensible va ahora a la carpeta de su tema, igual que los demás. Antes iba a una carpeta bloqueada. Sigue marcado como sensible.
- **Originales.** Antes no se podían mover nunca. Ahora se mueven dentro de la carpeta elegida, solo si lo pides y lo confirmas.
- **Dos temas a la vez.** El filtro muestra las fotos de cualquiera de los dos, porque ahora cada foto tiene un solo tema.
- **Permiso `dri`.** Antes se rechazaba cualquier dispositivo. Ahora se admite solo la tarjeta gráfica.
- **Permisos a mano.** Con la carpeta de progreso fija ya no hace falta conceder otra para el catálogo.
- **Recorridos con ventana.** `selector`, `interfaz`, `recorrido` y `flatpak_nativo` siguen los pasos y los textos de la interfaz nueva.
- **Contenido del paquete.** `despliegue` espera también los dos motores de la tarjeta gráfica y el asistente.
- **Memoria.** `busqueda_ram` usa los tamaños del modelo nuevo.
- **Asistente.** `encargos` exige las dos fotos y el vídeo del loro, porque una búsqueda en español encuentra ya lo mismo que en inglés.
- **Temas.** `clasificador` ya no exige que la primera IA proponga los 41. El de las fotos en las que no se distingue nada solo lo pone la segunda.
- **Secciones.** `interfaz` espera también Personas. Un grupo de caras sin nombre ya no recibe uno inventado, y `agrupaciones` lo comprueba así.
- **Repaso.** `interfaz` y `repaso` usan la biblioteca mientras la segunda IA trabaja, y comprueban que una corrección a mano se conserva. Antes esperaban a que terminara.

### Qué no se ha probado

- Un escritorio físico, Wayland sin XWayland y varios monitores físicos con escalas distintas.
- Una colección real de decenas de miles de fotos distintas.
- La importación de los modelos desde una carpeta, con el análisis de después. Guarda 11 GB en memoria y la máquina de pruebas no llega. La importación pasó y el análisis se quedó sin RAM.
- Tarjetas gráficas físicas de AMD, Intel y NVIDIA. Si no pasa la comprobación en tu equipo, trabaja el procesador.
- Los ensayos de la 1.0 en máquinas virtuales completas, los de Wayland y los de gráfica. Se han retirado porque dependían del modelo o de la interfaz anteriores. Siguen en el historial de Git.
- Nadie ajeno al proyecto ha auditado el programa. Estas pruebas no demuestran que no tenga fallos.

La IA se equivoca a veces. No borres un original por lo que diga la aplicación y conserva siempre una copia de seguridad.

## English

### What this edition is

- Application `local.pfsorter.PenguinFrameSorter`, branch `1.0` so it updates earlier versions in place. OSTree revision `1c7907ac25c93f32ea955de7931b4c3f71489549d08a70d40641ac44e897c2bd`.
- [File checksum](../terceros/flatpak-2.0.sha256) · [SPDX inventory](../terceros/flatpak-2.0.spdx.json) · [Internal checksums](../terceros/publicacion-2.0.sha256) · [How to rebuild it](RECONSTRUIR.md#english).
- It uses the processor and, with a supported one, the graphics card. Permanent permissions: `x11`, `dri` and `~/.penguinFrameSorter`.

### What was tested

With synthetic or public images. Never with a personal collection.

| Check | Result |
|---|---|
| AI accuracy | Exam with 2,176 public images set aside before tuning, plus 600 random photos judged blind. Figures in [MODELOS.md](MODELOS.md#english), also per topic and with degraded photos. |
| Assistant | `ordenes` and `encargos`, and six lists of requests written before seeing any answer. Figures in [MODELOS.md](MODELOS.md#english). |
| Organizing the same folder | `mudanza` and `ordenar`. Moving never deletes or overwrites, even if interrupted halfway, and can be undone. |
| Build | From a clean clone, with all 152 external inputs matched by size and SHA-256. |
| Isolation | `aislamiento`, `test_muros`, `primer_muro`, `contexto_flatpak`, `protecciones` and `canal`. |
| Graphics card | `grafica` with synthetic engines failing in 18 ways. Real engine inside the installed package with a software-simulated card (llvmpipe), with the same results as the processor. The AMD driver prepared the model and answered with a simulated card, without real computation. No other process could open the card. |
| Originals | Contents, dates and permissions intact in every journey. Only the folder changes, and only when organizing in place. Excluded branches are not opened. |
| Interface | Spanish and English, light, dark and black, from 100% to 300%. The window was moved, resized, minimized and closed with a simulated mouse in Mutter 46 on X11. |
| Unexpected exit | The program is killed halfway through the analysis and resumes where it was. |
| Large collection | 100,000 small synthetic files. |
| Formats | Public camera, video and uncommon format samples, identified in `terceros/`. |
| Installed package | Installed from the same published `.flatpak` file and tested on Debian 13 and Arch Linux. `flatpak_nativo` analyzes, copies 7 of 7 verified files, resumes saved progress when reopened and makes no network calls. Through the desktop folder picker, 19 files were organized in the same folder, undone and returned identical. The assistant searched, moved to a new folder and undid it. |

Literal results in [ensayos-2-0.txt](../pruebas/evidencia/ensayos-2-0.txt) and [examen-2-0.txt](../pruebas/evidencia/examen-2-0.txt).

### Fixed in the second build

2.0 was built again before being published, under the same number. The checksums of the first build are in `terceros/historico/` as `2.0-inicial`.

- **Earlier catalog.** Opening a folder already analyzed with an earlier build stopped with the PERMISO error. The process that brings that catalog over renamed a folder, which its own barrier forbids. Now it only renames files. The barrier is the same, and `traslado`, which did not exist, checks it.
- **GNOME dash.** The window and the menu entry share a name, so the app can be pinned.
- **Mouse pointer.** The app draws its own at the size the desktop sets. Without the computer's themes, which it cannot read, they were tiny.
- **Folder window.** It always starts in a folder that exists. The desktop used to show an error if the last one was gone.
- **Clipped buttons** when the assistant is open in a narrow window. `escritorio` now checks these buttons, the pointer and the window name.

### Later changes, not built yet

- **Size.** The app adjusts itself to the resolution and scale of each screen, custom scales included, and that is always 100%. The menu makes it bigger or smaller from there. Measured on GNOME 48 with two virtual screens from 100% to 200%.
- **Texts.** The notices about privacy and face vectors are gone, since they no longer matched anything, and so are some forty texts that could be misread. Progress says "Step 2 of 4" in plain words.
- **Progress line.** It no longer grows or shrinks as the digits change.
- **Buttons.** Icon buttons are squares with rounded corners. The blue focus border shows with the keyboard and not with the mouse.
- **Tiling and workspaces.** Coming back from another workspace no longer moves the window to the center. It also fits half of a 1920-point screen, with the sidebar folded to icons.
- **Monitor turned off.** Turning it off and on with the app open left everything out of place and at the wrong scale. Now each window gets its size and place back. Checked by removing and returning the only screen of a GNOME 48 desktop, with the window normal, maximized and with a dialog open.
- **More graphics cards.** Besides AMD, the engine supports Intel (i915 and xe) and NVIDIA with the free driver. Each one has its closed list of commands. The AMD, i915 and nouveau drivers prepared the network and answered with simulated cards, without real computation. Integrated graphics are used only if they are not slower than the processor. With NVIDIA's official driver the processor does the work.
- **More processors.** The package's libraries loaded and the face network gave the same result on 13 emulated Intel and AMD processors, from Core 2 and Opteron to Skylake and EPYC.
- **End of the analysis.** Videos are spread among the photos and the last files are photos. Before, several videos could be left for the end, with the card idle.
- **KDE and XFCE panels.** The window also carries the name they look at. Pinning was checked on GNOME 48. KDE and XFCE were not tested.
- **Notice when done.** If you are in another window, the desktop lets you know. It carries no names or paths.
- **Details.** A photo's date reads "Aug 9, 2024, 10:11" and the organize dialog is no longer cut off at the bottom. Dates in the copy report are readable too, with the time in UTC. The other-copy checkbox says the same in every variant.
- **A single permission.** When creating copies, documents and sensitive content are asked about only once, in the summary and unticked. If you leave it unticked, you can continue without them.
- **Overall progress.** The bar, percentage and time are for the whole job, not for each step. There is less text below, and the technical figures and the partial count window are gone. Details are a list with one item per line.
- **Nothing left to do.** When the analysis ends you go into your folders. The second AI files in the background everything the first one was unsure about, and a circle at the top shows its progress. Press it for the percentage, the time and the pause and stop buttons. With the graphics card and the accurate AI it then checks all the others, from least to most certain. Creating copies or organizing stops it, and it goes on when you open the folder again.
- **Accidental photos.** A new folder for photos where nothing can be made out, such as the ones taken in a pocket or with a finger in front. The second AI decides and none is deleted.
- **More precise second AI.** Google's Gemma 4 12B, if the card has about 9 GB free. With less memory the light one is used, Qwen3-VL 4B. It sees each photo in more detail than before, with every folder in front of it. It also checks videos, with several of their moments at once. It counts together with the first one, and if it is not clear it looks at the photo again in another way. On 600 random photos never seen before it was right 99.0% of the time. Choose it in **Preferences → Second AI**.
- **Small photos and videos.** A small photo reaches the second AI with about four times more detail, so it no longer makes up what it cannot see. Titles and credits do not count in a video. When searching it looks at up to four moments of each video instead of one.
- **What decides in each photo.** A clear landscape with people in the background stays a landscape. If both AIs see a person, the room or mural behind them does not count, but a car or an animal clearly seen does. A file that measures what a screen does stays in Screenshots even if it shows a calendar or a watch.
- **Second AI on the card.** It uses the graphics card if it has about 6 GB of its own memory. A second program with the same barriers runs it. It started and answered with a simulated AMD. With the simulated Intel and nouveau ones it did not start, and then the processor does the work.
- **Card or processor.** Chosen in Preferences. The bottom left corner no longer says "Offline", only **GPU** or **CPU**, and pressing it lets you change it.
- **Memory.** A larger catalog cache and requesting files ahead were measured. Neither sped anything up, because Linux already uses free RAM for that. They were left out.
- **Scrolling.** Photos are all in a row and scrolling is continuous. The selection stays while scrolling. Pages remain as an option.
- **More room for photos.** The sidebar shrinks to icons with `F9`. Buttons are at the top and nothing covers the photos at the bottom. The scroll bar sits next to the edge.
- **Change folder.** One window with the most likely folders first and a single click. Typing a new name creates it.
- **No “To review”.** Every photo is always in a folder, so that section, the doubt notices and the confirm buttons are gone. If a file could not be opened, a folder named **Could not be opened** shows up.
- **People.** A new section with one face per person. Faces are described from the photo at 1280 points and joined by average similarity. In a public set of 12,365 faces, 99.7% of the joined pairs were the same person and 97.3% of them were found. Before, 35.8% were found. Right-clicking a face, or several photos, lets you choose who it is among the names already given. A name with one wrong letter is corrected, and if it could be someone else you are asked.
- **Opening what was already analyzed.** A finished folder opens right away. **Look for new photos** analyzes only the missing ones and **Delete…** in Preferences starts from scratch.
- **Filters.** Date, folder and camera are picked from a list with how many photos each one has. They had to be typed before.
- **Viewer.** It says which folder the photo is in. It only offers its copies if there are any, and marks the main one there.
- **Preferences.** Grouped into appearance, artificial intelligence and your data. **Open folder** works and the list of models and formats was redone.
- **Windows and texts.** Every window shares the same GNOME-style header, margins and lists. Texts and error messages were rewritten in plain language. **Start** is always in view. Folder changes show a brief notice at the bottom with an undo button.
- **Set aside and favorites.** What you ask the assistant to set aside goes to the **Set aside** folder when organizing. It used to carry only a mark and went back to its topic. “Kept” photos are now called favorites.
- **Shortcuts.** `F1` opens the guide, `Ctrl+,` the preferences, `Ctrl+I` the reports and `Ctrl+?` the full list.
- **Assistant.** It no longer answers that it does not know what to do with a misspelled word. The whole conversation can be deleted. The back arrow returns to the start and not to the previous search. Ordinary typos are corrected before searching. With 400 words spoiled at random it fixed 94% and got one wrong.
- **Checked searches.** The assistant shows at once what is clearly there. The second AI looks at the unclear ones, one by one, and only adds at the end those it confirms. With the graphics card it checks up to 400 per search, and 40 with the processor. It also checks what must not appear, as in "beaches without people", and with the graphics card it does so before offering a change.
- **Safer orders.** If the assistant network leaves out something the phrase clearly says, such as how many, the quality or the destination, the rules fill it in. A name nearly equal to that of an existing person is that person. "The most recent" and "the oldest" go by date, and "Ana and Marcos" finds the photos with both of them.
- **Faster answers.** When the second AI or the assistant writes a sentence, the whole vocabulary is no longer checked at every word. Measured on its own with 262,144 tokens, that check took 31 thousandths of a second per token and now takes less than one. With the same photos and questions, all nine answers and their confidence were identical to the earlier ones. Each photo is read only once even if two questions are needed. Measured on the processor with one photo, the second question drops from 17 to 3 seconds and the answer is the same.

### Expectations that changed

- **Documents.** A sensitive document now goes to the folder of its topic, like any other. It used to go to a locked folder. It is still marked as sensitive.
- **Originals.** They could never be moved before. Now they are moved inside the chosen folder, only if you ask and confirm.
- **Two topics at once.** The filter shows photos from either one, because each photo now has a single topic.
- **`dri` permission.** Any device used to be refused. Now only the graphics card is accepted.
- **Manual permissions.** With the fixed progress folder, a separate catalog folder no longer has to be granted.
- **Window walkthroughs.** `selector`, `interfaz`, `recorrido` and `flatpak_nativo` follow the steps and texts of the new interface.
- **Package contents.** `despliegue` also expects both graphics card engines and the assistant.
- **Memory.** `busqueda_ram` uses the sizes of the new model.
- **Assistant.** `encargos` requires both parrot photos and the video, because a search in Spanish now finds the same as in English.
- **Topics.** `clasificador` no longer requires the first AI to propose all 41. Only the second one sets the topic for photos where nothing can be made out.
- **Sections.** `interfaz` also expects People. A group of faces without a name no longer gets a made-up one, and `agrupaciones` checks that.
- **Check.** `interfaz` and `repaso` use the library while the second AI works, and verify that a manual correction is kept. They used to wait for it to finish.

### What was not tested

- A physical desktop, Wayland without XWayland, and several physical monitors with different scales.
- A real collection with tens of thousands of different photos.
- Importing the models from a folder followed by an analysis. It keeps 11 GB in memory and the test machine falls short. The import passed and the analysis ran out of RAM.
- Physical AMD, Intel and NVIDIA graphics cards. If it does not pass the check on your computer, the processor does the work.
- The 1.0 tests on full virtual machines, and the Wayland and graphics tests. They were removed because they depended on the earlier model or interface. They remain in the Git history.
- Nobody outside the project has audited the program. These tests do not prove it is free of faults.

The AI is sometimes wrong. Never delete an original because of what the application says, and always keep a backup.
