# Penguin Frame Sorter 2.0 · Guía de uso / User guide

[Español](#español) · [English](#english) · CyberDi3go · GPL-3.0-or-later

## Español

### Instalar

Necesitas Linux x86_64 con Flatpak, un escritorio con X11 o Xwayland y un núcleo con Landlock ABI 5 o superior (Linux 6.10 o posterior). Hacen falta 16 GB de RAM y unos 15 GB libres para instalarlo, que luego se quedan en 5.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Flathub solo se usa para descargar la plataforma compartida de Freedesktop. Si tenías la 1.0, se actualiza en el mismo sitio.

### Ordenar tus fotos

1. Abre la aplicación y elige la carpeta donde están tus fotos y vídeos. Al analizarla solo se lee.
2. Marca **Tengo otra copia de estas fotos** y pulsa **Continuar**. Ten siempre una copia de seguridad aparte.
3. Si hay carpetas que no quieres tocar, márcalas. No se abrirán.
4. Pulsa **Empezar**. Al acabar entras en tus carpetas. Mientras las usas, una segunda IA coloca lo que la primera no tenía claro. El círculo de arriba muestra cuánto lleva. Púlsalo para pausarla o pararla.
5. Cada foto está en la carpeta de su tema. Haz clic para entrar y doble clic para verla en grande. Hasta aquí no se ha tocado ningún archivo.
6. Pulsa **Ordenar** y elige una de las dos formas.

| | Qué hace |
|---|---|
| **Ordenar esta misma carpeta** | Mueve cada archivo a la subcarpeta de su tema, ahí mismo. No ocupa más. Antes ves un resumen y después puedes pulsar **Deshacer la última ordenación** |
| **Crear copias ordenadas en otra carpeta** | Tus archivos se quedan como están. Las copias van a una carpeta nueva `PenguinFrameSorter-…` y cada una se compara byte a byte con su original |

En ningún caso se borra, se sobrescribe ni se modifica una foto. Las copias exactas de más van a **Repetidas apartadas**.

### Las tres secciones

| Sección | Qué hay |
|---|---|
| **Carpetas** | Tus fotos por temas. Animales, Personas, Paisajes, Espacio, Ciudad, Vehículos, Tecnología, Videojuegos, Pantalla, Documentos, Comida, Objetos y **Hechas sin querer**, para las del bolsillo, un dedo delante y otras en las que no se distingue nada. No se borra ninguna |
| **Personas** | Una cara por persona. Ábrela para ver todas sus fotos y ponerle nombre |
| **Repetidas** | Solo copias exactas, comprobadas por SHA-256 y byte a byte. Al ordenar, una va a su tema y las demás a **Repetidas apartadas** |

**Corregir.** Elige una o varias fotos y pulsa **Cambiar de carpeta**. Las carpetas más probables salen primero, y al escribir un nombre nuevo se crea. `Ctrl+Z` deshace el último cambio. Los archivos no se mueven hasta que pulsas **Ordenar**.

**Nada por revisar.** Cada foto está siempre en una carpeta. Si alguna no se puede abrir, aparece al final una carpeta llamada **No se abrieron**.

**Personas.** Abre una cara y pulsa **¿Quién es?** para ponerle nombre. Si alguien sale en dos grupos, escribe el mismo nombre en los dos y se juntan. También puedes pulsar una cara o varias fotos con el botón derecho y elegir quién es entre los nombres que ya has puesto. Si te equivocas en alguna letra de un nombre que ya existe, se corrige solo. Si puede ser otra persona, te pregunta. Si una foto no es suya, elígela y pulsa **No es esta persona**. Solo cuentan las caras que se ven bien.

**Ver más fotos.** Baja con la rueda. `F9` encoge la barra lateral. `Ctrl+A` las elige todas, y lo elegido se mantiene al bajar.

**Buscar.** Escribe en la barra lo que aparece en la foto, en español o inglés. Por ejemplo, `perro en la playa`.

Solo sale lo que de verdad encaja. Si no hay nada, lo dice.

### El asistente

Pulsa **Asistente** o `Ctrl+K` para mostrarlo u ocultarlo. Escríbele como hablarías con alguien.

| Para | Ejemplos |
|---|---|
| Buscar | «fotos de astrofotografía con baja calidad», «vídeos donde salga un perro», «documentos que hablen de la garantía» |
| Por fecha | «selfies de 2022», «la playa del verano pasado», «las 10 fotos más recientes de mi perro», «la primera semana de agosto de 2022», «de 2024 en adelante», «navidades de 2021» |
| Por duración, tamaño o forma | «vídeos de más de 5 minutos», «fotos de más de 20 megas», «fotos verticales» |
| Sin algo | «playas sin gente», «perros pero que no salga nadie», «gatos que no estén borrosas» |
| Por persona | «Ana en la nieve», «Ana y Marcos juntos», «Ana o Marcos», «perros sin Ana», «Ana sola» |
| Mover | «pasa las fotos de ordenadores a Trabajo», «crea una carpeta Setup con estas» |
| Con fotos elegidas | Elige una o varias y pide «de estas aparta las borrosas», «pásalas a Viajes», «no son gatos, son perros», «¿qué pone aquí?» |
| Con una foto de ejemplo | «busca a esta persona», «búscame este ordenador exactamente». Con el clip puedes darle una foto que no esté en la biblioteca |
| Ordenar y deshacer | «ordena mis fotos», «deshaz lo último» |

Al buscar, primero salen las que se ven claras. Después comprueba una a una las que podrían serlo y añade al final las que sí. Puedes seguir usando la aplicación mientras tanto. Con la tarjeta gráfica hace esa misma comprobación antes de proponerte mover o apartar algo.

Las faltas de escritura corrientes se corrigen solas. Antes de cambiar algo te enseña las fotos y espera a que confirmes. No puede borrar fotos. Lo que le pides apartar va a la carpeta **Apartadas** al ordenar. Si te entiende mal, cancela y dilo de otra forma. **Borrar conversación** lo vacía y no queda nada de lo hablado.

**Parecidas.** Son fotos casi iguales, no copias exactas. Nunca se apartan solas.

### Dejarlo a medias

El progreso se guarda cada 32 archivos en `~/.penguinFrameSorter`. Puedes cerrar en cualquier momento. Al elegir la misma carpeta, sigue por donde iba.

Si ya estaba terminada, se abre directamente, sin volver a analizar las fotos. Cuando añadas más, pulsa **Buscar fotos nuevas** en el menú y solo se analizan esas.

En **Preferencias → Tus datos** puedes abrir la carpeta del progreso o pulsar **Borrar…** para empezar de cero. Se pierde la clasificación, no tus fotos.

### Aspecto

En el menú principal (`F10`) eliges tema claro, oscuro o negro para pantallas OLED, idioma y tamaño. El 100 % es el tamaño propio de cada pantalla, según su resolución y la escala de tu escritorio, también si es personalizada. Con `Ctrl` `+` y `Ctrl` `−` la haces más grande o más pequeña, y con `Ctrl` `0` vuelve al 100 %. Todo se recuerda.

### Atajos de teclado

| Atajo | Qué hace |
|---|---|
| `F1` · `F10` | Guía rápida · menú principal |
| `Ctrl` `,` · `Ctrl` `?` | Preferencias · lista de atajos |
| `Ctrl` `F` · `Ctrl` `K` | Buscar · asistente |
| `Ctrl` `I` · `F9` | Informes · encoger la barra lateral |
| `Alt` `←` | Atrás |
| `Espacio` · `←` `→` | Ver en grande · foto anterior o siguiente |
| `Ctrl` `A` · `Mayús` y clic | Elegir todas · elegir varias seguidas |
| `Ctrl` `Z` | Deshacer el último cambio |

### Opciones avanzadas

- **Procesos.** Cuántas fotos se analizan a la vez, hasta 16. Baja el número si quieres usar el equipo mientras tanto.
- **Contraseña.** Cifra rutas, nombres y resultados del progreso guardado. No se puede recuperar. No cifra las copias.
- **No guardar nada en el disco.** Para una prueba. Al cerrar se pierde todo y no se pueden crear copias.
- **Agrupar por personas.** Junta las fotos de cada persona en **Personas**. Solo tú pones nombres. Si no lo activas, puedes pedirlo después desde esa sección, sin repetir el análisis.
- **Recorrer las fotos** (Preferencias). Con la rueda, todas seguidas, o por páginas con botones.
- **Ocultar lo sensible** (Preferencias). Tapa documentos e imágenes delicadas hasta que pulses en ellas.
- **Repasar con la segunda IA** (Preferencias). Al terminar, una segunda IA decide dónde van las fotos menos claras. Con la tarjeta gráfica y la IA precisa mira también todas las demás, y al final vuelve a mirar las más difíciles. No tienes que hacer nada. Trabaja mientras usas la aplicación. Si creas copias u ordenas, se para, y sigue al volver a abrir la carpeta.
- **Segunda IA** (Preferencias). **Automática** usa la más precisa que quepa en tu tarjeta. **Precisa** usa siempre la grande, también en el procesador, donde tarda mucho. **Ligera** es para tarjetas con menos memoria y acierta algo menos.
- **Calcular con** (Preferencias). Elige **Tarjeta gráfica** o **Procesador**. Viene la tarjeta. Sirve con AMD, con Intel y con NVIDIA si usa el controlador libre, y se comprueba en cada análisis. Un análisis en marcha termina con lo que empezó. Abajo a la izquierda pone **GPU** o **CPU**. Mientras trabaja, es quien calcula de verdad. Púlsalo para cambiarlo.

### Si algo no va

| Qué pasa | Qué hacer |
|---|---|
| **Acceso bloqueado** | Falta una protección del sistema. Actualiza el núcleo. La aplicación no funciona sin ellas a propósito |
| No sale la ventana para elegir carpeta | Instala `xdg-desktop-portal` y el de tu escritorio, por ejemplo `xdg-desktop-portal-gnome` |
| Un disco externo no aparece | Conéctalo antes de abrir la aplicación y elige una carpeta dentro de él, no el disco entero |
| La lectura de texto está apagada | El equipo puede pasar memoria al disco. Los documentos se protegen por precaución |
| Se detuvo por cambios | Algo modificó la carpeta durante el trabajo. Para la sincronización y vuelve a empezar, sigue donde estaba |

Para dar la carpeta a mano, sin la ventana del escritorio:

```sh
flatpak run '--filesystem=~/Mis fotos:ro' local.pfsorter.PenguinFrameSorter//1.0
```

### Desinstalar

```sh
flatpak uninstall --user local.pfsorter.PenguinFrameSorter
```

Tus fotos y tus copias se quedan donde están, ordenadas o no. El progreso de `~/.penguinFrameSorter` también, hasta que lo borres.

## English

### Install

You need Linux x86_64 with Flatpak, a desktop with X11 or Xwayland, and a kernel with Landlock ABI 5 or later (Linux 6.10 or newer). It needs 16 GB of RAM and about 15 GB of free disk space to install it, 5 GB once installed.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Flathub is only used to fetch the shared Freedesktop platform. Version 1.0 updates in place.

### Organize your photos

1. Open the app and choose the folder that holds your photos and videos. Analyzing it only reads.
2. Check **I have another copy of these photos** and press **Continue**. Always keep a separate backup.
3. Check any folders you do not want touched. They will not be opened.
4. Press **Start**. When it ends you go into your folders. While you use them, a second AI files what the first one was unsure about. The circle at the top shows its progress. Press it to pause or stop it.
5. Each photo is in the folder of its topic. Click to enter, double click to view. No file has been touched so far.
6. Press **Organize** and choose one of the two ways.

| | What it does |
|---|---|
| **Organize this same folder** | Moves each file to the subfolder of its topic, right there. It takes no extra space. You see a summary first and can press **Undo the last organizing** later |
| **Create organized copies in another folder** | Your files stay as they are. Copies go to a new `PenguinFrameSorter-…` folder and each one is compared byte by byte with its original |

No photo is ever deleted, overwritten or modified. Extra exact copies go to **Duplicates set aside**.

### The three sections

| Section | What it holds |
|---|---|
| **Folders** | Your photos by topic. **Accidental photos** holds the ones taken in a pocket, with a finger in front or where nothing can be made out. None is deleted |
| **People** | One face per person. Open it to see all their photos and give it a name |
| **Duplicates** | Exact copies only, checked by SHA-256 and byte by byte. When organizing, one goes to its topic and the rest to **Duplicates set aside** |

**Correct.** Select one or more photos and press **Change folder**. The most likely folders come first, and typing a new name creates it. `Ctrl+Z` undoes the last change. Files do not move until you press **Organize**.

**Nothing to review.** Every photo is always in a folder. If one cannot be opened, a folder named **Could not be opened** shows at the end.

**People.** Open a face and press **Who is this?** to name it. If someone appears in two groups, type the same name in both and they are joined. You can also right-click a face, or several photos, and choose who it is among the names you have already given. A small typo in an existing name is corrected for you. If it could be someone else, you are asked. If a photo is not theirs, select it and press **Not this person**. Only clearly visible faces count.

**See more photos.** Scroll down. `F9` shrinks the sidebar. `Ctrl+A` selects them all, and the selection stays while you scroll.

**Search.** Type what appears in the photo, in Spanish or English, such as `dog on the beach`.

Only what really matches is shown. If there is nothing, it says so.

### The assistant

Press **Assistant** or `Ctrl+K` to show or hide it. Write to it as you would talk to someone.

| To | Examples |
|---|---|
| Search | "low quality astrophotography photos", "videos with a dog", "documents about the warranty" |
| By date | "selfies from 2022", "the beach last summer", "the 10 most recent photos of my dog", "from July 3 to 10 2023", "from 2021 to now", "Christmas 2021" |
| By length, size or shape | "videos longer than 5 minutes", "photos over 20 MB", "vertical photos" |
| Without something | "beaches without people", "dogs but not puppies", "cats that are not blurry" |
| By person | "Ana in the snow", "Ana and Marcos together", "Ana or Marcos", "dogs without Ana", "Ana alone" |
| Move | "move the computer photos to Work", "create a Setup folder with these" |
| With selected photos | Select one or more and ask "of these, set aside the blurry ones", "move them to Travel", "what does it say here?" |
| With an example photo | "find this person", "find this exact computer". The clip button takes a photo that is not in the library |
| Organize and undo | "organize my photos", "undo that" |

When searching, the clear matches come first. Then it checks the possible ones one by one and adds the right ones at the end. You can keep using the app meanwhile. With the graphics card it does the same check before it offers to move or set aside anything.

Ordinary typos are corrected for you. Before changing anything it shows you the photos and waits for you to confirm. It cannot delete photos. What you ask it to set aside goes to the **Set aside** folder when organizing. If it misunderstands you, cancel and say it another way. **Delete conversation** empties it and nothing you said is kept.

**Similar** photos are almost the same but not exact copies. They are never set aside automatically.

### Stop and resume

Progress is saved every 32 files in `~/.penguinFrameSorter`. Close at any time, choose the same folder again and it continues where it was.

If it had finished, it opens right away, without analyzing the photos again. When you add more, press **Look for new photos** in the menu and only those are analyzed.

In **Preferences → Your data** you can open the progress folder or press **Delete…** to start from scratch. You lose the classification, not your photos.

### Appearance

The main menu (`F10`) offers light, dark and OLED black themes, language and size. 100% is the right size for each screen, based on its resolution and your desktop scaling, custom scaling included. `Ctrl` `+` and `Ctrl` `−` make it bigger or smaller, and `Ctrl` `0` goes back to 100%. Everything is remembered.

### Keyboard shortcuts

| Shortcut | What it does |
|---|---|
| `F1` · `F10` | Quick guide · main menu |
| `Ctrl` `,` · `Ctrl` `?` | Preferences · list of shortcuts |
| `Ctrl` `F` · `Ctrl` `K` | Search · assistant |
| `Ctrl` `I` · `F9` | Reports · shrink the sidebar |
| `Alt` `←` | Back |
| `Space` · `←` `→` | View large · previous or next photo |
| `Ctrl` `A` · `Shift` and click | Select all · select several in a row |
| `Ctrl` `Z` | Undo the last change |

### Advanced options

- **Workers.** How many photos are analyzed at once, up to 16. Lower it to use the computer meanwhile.
- **Password.** Encrypts paths, names and results in the saved progress. It cannot be recovered. Copies are not encrypted.
- **Save nothing to disk.** For a quick try. Everything is lost on closing and no copies can be created.
- **Group by people.** Gathers each person's photos in **People**. Only you provide names. If it is off, you can ask for it later from that section, without repeating the analysis.
- **Browsing photos** (Preferences). By scrolling, all in a row, or by pages with buttons.
- **Hide sensitive content** (Preferences). Covers documents and delicate images until you click them.
- **Check with the second AI** (Preferences). At the end, a second AI decides where the less clear photos go. With the graphics card and the accurate AI it also looks at all the others, and finally it looks again at the hardest ones. You do not have to do anything. It works while you use the app. If you create copies or organize, it stops, and it goes on when you open the folder again.
- **Second AI** (Preferences). **Automatic** uses the most precise one that fits your card. **Accurate** always uses the large one, on the processor too, where it takes very long. **Light** is for cards with less memory and is a little less accurate.
- **Compute with** (Preferences). Choose **Graphics card** or **Processor**. The card is the default. For AMD, Intel, and NVIDIA with the free driver, and checked on every analysis. A running analysis ends with what it started. The bottom left corner shows **GPU** or **CPU**. While it works, that is what really does the computing. Press it to change it.

### Troubleshooting

| Problem | What to do |
|---|---|
| **Access blocked** | A system protection is missing. Update the kernel. The app refuses to run without them by design |
| No folder window | Install `xdg-desktop-portal` and the one for your desktop, such as `xdg-desktop-portal-gnome` |
| An external drive is missing | Connect it before opening the app and choose a folder inside it, not the whole drive |
| Text reading is off | The computer may move memory to disk. Documents are protected as a precaution |
| It stopped because of changes | Something modified the folder during the work. Pause syncing and start again, it resumes |

To grant the folder by hand, without the desktop window:

```sh
flatpak run '--filesystem=~/My photos:ro' local.pfsorter.PenguinFrameSorter//1.0
```

### Uninstall

```sh
flatpak uninstall --user local.pfsorter.PenguinFrameSorter
```

Your photos and copies stay where they are. So does the progress in `~/.penguinFrameSorter` until you delete it.
