# Seguridad y privacidad / Security and privacy

[Español](#español) · [English](#english) · [Comunicar un problema / Report a problem](../SECURITY.md)

## Español

**En resumen.** La aplicación no tiene acceso a Internet, solo ve la carpeta que eliges y nunca borra ni modifica una foto. Solo las cambia de carpeta si tú lo pides y lo confirmas. Si falta una protección, no se abre.

No hay una auditoría independiente ni garantía de ausencia de fallos. Ten siempre una copia de seguridad.

### Qué permisos pide

| Permiso de Flatpak | Para qué |
|---|---|
| `x11` | Mostrar la ventana |
| `dri` | Usar la tarjeta gráfica. Solo dos programas pequeños conservan este acceso |
| `~/.penguinFrameSorter`, se crea si no existe | Guardar el progreso |
| Carpeta que eliges en la ventana del escritorio | Leer tus fotos, ordenarlas ahí mismo si lo pides o escribir las copias |

No pide red, cámara, micrófono ni acceso a tu carpeta personal. El escritorio recuerda las carpetas elegidas. `flatpak document-list` las muestra y `flatpak document-unexport` las retira.

### Cómo se aísla

Cada tarea corre en un proceso distinto, con lo mínimo que necesita.

| Proceso | Puede leer | Puede escribir |
|---|---|---|
| Ventana | Su propio código y la pantalla | Nada |
| Selector de carpetas | Solo habla con el escritorio | Nada |
| Lector | La carpeta elegida, sin las exclusiones | Nada |
| Lectores de imagen y vídeo | Un solo archivo ya abierto | Nada |
| IA y lectura de texto | Píxeles y modelos | Nada |
| Asistente | Lo que escribes, los nombres de tus carpetas y personas, y la foto por la que preguntas | Nada |
| Catálogo | Resultados | `~/.penguinFrameSorter` |
| Copias | El original ya abierto | Archivos nuevos en la carpeta de destino |
| Ordenar la misma carpeta | Nada. Ni siquiera el contenido de los archivos | Solo cambia de sitio archivos dentro de la carpeta elegida |

- **Flatpak** separa la aplicación del sistema y le quita la red.
- **Landlock** limita las carpetas de cada proceso desde el núcleo.
- **seccomp** bloquea las llamadas de red, de dispositivos, de modificación de archivos y de control de otros procesos que no hacen falta.
- **Integridad.** El lanzador comprueba cada archivo del programa y cada modelo antes de usarlo.

### Tus originales

- Se abren en solo lectura y sin cambiar la fecha de acceso. La aplicación no tiene ninguna función para borrarlos ni para cambiar su contenido.
- Solo cambian de carpeta si eliges **Ordenar esta misma carpeta**, dices que tienes otra copia y confirmas el resumen.
- No sigue enlaces simbólicos, carpetas de red ni discos montados dentro de la carpeta elegida.
- Las carpetas excluidas no se abren ni se cuentan.
- Si algo cambia la carpeta durante el trabajo, se detiene.

### Ordenar la misma carpeta

Lo hace un único proceso que solo existe en ese momento. El núcleo le impide leer, escribir, crear o borrar archivos, y salir de la carpeta elegida. Solo puede crear subcarpetas y cambiar un archivo de sitio, sin pisar nunca otro. Cada cambio se anota antes de hacerlo. Si se corta la luz, al volver sabe qué se movió y qué no. **Deshacer la última ordenación** devuelve cada archivo a donde estaba.

No se copia nada, así que no ocupa más, pero tampoco te sirve de copia de seguridad. Ten otra en otro sitio.

### El asistente

Es una IA que va dentro del programa y no se conecta a nada. No puede actuar por su cuenta. Su respuesta tiene una forma fija, el programa descarta lo que no esté en tu petición, te enseña las fotos a las que afecta y espera a que confirmes. No tiene ninguna orden para borrar. Lo que escribes no se guarda.

### Las copias

Se crean con un nombre provisional, se vuelven a leer, se comparan byte a byte y por SHA-256 con el original y solo entonces reciben su nombre. Nunca se sobrescribe un archivo. **Quedan sin cifrar** y conservan los metadatos, incluida la ubicación si la foto la lleva.

### Qué se guarda

El progreso está en `~/.penguinFrameSorter`, con permisos solo para tu usuario. Contiene rutas, fechas, temas y los números con los que la IA describe cada foto. De cada palabra leída en una imagen guarda solo un número calculado con una clave propia de tu catálogo, para poder buscarla después. No guarda fotos, miniaturas, el texto leído, tus búsquedas ni tus conversaciones. Las preferencias de aspecto van en un archivo aparte.

Con **contraseña** se cifran las rutas, los nombres, las huellas y los resultados (Argon2id y SecretBox de libsodium). Los recuentos, tamaños y números de tema quedan visibles. Si la pierdes no se puede recuperar.

**Documentos y contenido delicado.** Se colocan en su tema como el resto. La IA los señala para que decidas si entran en las copias, y puedes taparlos en pantalla con **Ocultar lo sensible**. Esa señal puede fallar.

### Hasta dónde llega

- Otros programas de tu sesión X11 podrían ver la ventana. Es una limitación de X11.
- No protege frente a un administrador, un núcleo comprometido o un disco averiado.
- Un fallo grave del controlador de la tarjeta gráfica podría saltarse el aislamiento. Puedes [quitarle el permiso](#la-tarjeta-gráfica).

### La tarjeta gráfica

Solo se usa con los controladores libres de AMD, Intel y NVIDIA (nouveau), y solo para la IA.

- La manejan dos programas aparte, uno por cada IA. Reciben píxeles reducidos y devuelven números o una respuesta de una lista cerrada. Cuando la segunda IA precisa duda, escribe antes una frase con lo que ve. Esa frase se descarta al leer la carpeta elegida, y no se guarda ni se enseña. No ven archivos, nombres ni rutas, y no tienen red. Cuando buscas algo con el asistente, a la segunda IA le llega solo qué cosa buscas, por ejemplo «un perro», para comprobar si sale en la foto. El resto de lo que escribes no.
- Cada controlador tiene su propia lista cerrada de órdenes. Lo demás se niega.
- El controlador oficial de NVIDIA no se admite. Es cerrado, necesita abrir otros dispositivos y sus órdenes no se pueden filtrar una a una. Con él trabaja el procesador.
- El resto de procesos pierde el acceso a la tarjeta antes de abrir tus fotos.
- Sus respuestas se comparan con las del procesador. Si no coinciden, deja de usarse. La segunda IA ligera puede variar en alguna foto dudosa, y solo se descarta si difiere en más de una de cada cuatro. La grande no se repite en el procesador, porque tardaría demasiado. Antes de usarla, y cada 100 fotos, tiene que acertar con mucha seguridad lo que hay en unos dibujos de respuesta conocida.

Se apaga en **Preferencias → Calcular con → Procesador**. Para retirar también el permiso de Flatpak:

```sh
flatpak override --user --nodevice=dri local.pfsorter.PenguinFrameSorter
```

Con el permiso retirado la aplicación funciona igual, en el procesador.

### Comprobar el paquete

Compara la suma del archivo con la publicada en `terceros/flatpak-2.0.sha256`.

```sh
sha256sum PenguinFrameSorter-2.0-x86_64.flatpak
```

Una suma detecta cambios, no identifica al autor. También puedes [construirlo tú](RECONSTRUIR.md) y comparar.

| Código de salida | Motivo |
|---|---|
| 100 | Privilegios de administrador o falta una protección inicial |
| 101 a 103 | Carpeta, permisos o sistema de archivos del programa no admitidos |
| 104 a 105 | El programa no coincide con su inventario |
| 106 a 109 | No pudo arrancar un componente interno |

## English

**In short.** The app has no Internet access, only sees the folder you choose and never deletes or modifies a photo. It only moves them between folders if you ask and confirm. If a protection is missing, it refuses to open.

There is no independent audit and no guarantee that it is free of bugs. Always keep a backup.

### Requested permissions

| Flatpak permission | Purpose |
|---|---|
| `x11` | Show the window |
| `dri` | Use the graphics card. Only two small programs keep this access |
| `~/.penguinFrameSorter`, created if missing | Save progress |
| Folder chosen in the desktop window | Read your photos, organize them in place if you ask, or write the copies |

It asks for no network, camera, microphone or home folder access. Your desktop remembers chosen folders. `flatpak document-list` shows them and `flatpak document-unexport` revokes them.

### Isolation

Each task runs in its own process with the least access it needs.

| Process | Can read | Can write |
|---|---|---|
| Window | Its own code and the display | Nothing |
| Folder picker | Only talks to the desktop | Nothing |
| Reader | The chosen folder, minus exclusions | Nothing |
| Image and video decoders | One file, already open | Nothing |
| AI and text reading | Pixels and models | Nothing |
| Assistant | What you type, the names of your folders and people, and the photo you ask about | Nothing |
| Catalog | Results | `~/.penguinFrameSorter` |
| Copies | The original, already open | New files in the destination |
| Organizing the same folder | Nothing. Not even file contents | Only moves files inside the chosen folder |

- **Flatpak** separates the app from the system and removes the network.
- **Landlock** restricts the folders of each process from the kernel.
- **seccomp** blocks network, device, file modification and process control calls that are not needed.
- **Integrity.** The launcher checks every program file and model before use.

### Your originals

- Opened read-only, without changing access times. The app has no function to delete them or change their contents.
- They only change folder if you choose **Organize this same folder**, state that you have another copy and confirm the summary.
- It does not follow symbolic links, network folders or disks mounted inside the chosen folder.
- Excluded folders are neither opened nor counted.
- If something changes the folder during the work, it stops.

### Organizing the same folder

A single process does it and only exists at that moment. The kernel stops it from reading, writing, creating or deleting files and from leaving the chosen folder. It can only create subfolders and move a file, never over another one. Every move is logged before it happens. After a power cut it knows what was moved and what was not. **Undo the last organizing** puts every file back where it was.

Nothing is copied, so it takes no extra space, but it is not a backup either. Keep another copy elsewhere.

### The assistant

It is an AI inside the app and connects to nothing. It cannot act on its own. Its answer has a fixed shape, the app drops anything that is not in your request, shows you the affected photos and waits for you to confirm. It has no command to delete. What you type is not stored.

### Copies

Each copy is created under a temporary name, read back, compared byte by byte and by SHA-256 with its original, and only then renamed. Files are never overwritten. **Copies are not encrypted** and keep their metadata, including location when present.

### What is stored

Progress lives in `~/.penguinFrameSorter`, readable only by your user. It holds paths, dates, topics and the numbers the AI uses to describe each photo. For each word read in an image it stores only a number computed with a key of your own catalog, so it can be searched later. It stores no photos, thumbnails, recognized text, searches or conversations. Appearance preferences use a separate file.

A **password** encrypts paths, names, fingerprints and results (libsodium Argon2id and SecretBox). Counts, sizes and topic numbers stay visible. A lost password cannot be recovered.

**Documents and delicate content** are filed in their topic like everything else. The AI flags them so you decide whether to include them in the copies, and **Hide sensitive content** covers them on screen. That flag can be wrong.

### Boundaries

- Other programs in your X11 session could see the window. This is a limitation of X11.
- It does not protect against an administrator, a compromised kernel or a failing disk.
- A serious flaw in the graphics driver could bypass the isolation. You can [remove the permission](#the-graphics-card).

### The graphics card

It is only used with the free drivers for AMD, Intel and NVIDIA (nouveau), and only for the AI.

- Two separate programs handle it, one for each AI. They receive reduced pixels and return numbers or one answer from a closed list. When the accurate second AI is unsure, it first writes a sentence with what it sees. That sentence is dropped once the chosen folder is read, and it is never stored or shown. They see no files, names or paths and have no network. When you search with the assistant, the second AI only gets the thing you are looking for, such as "a dog", to check whether it is in the photo. The rest of what you write never reaches it.
- Each driver has its own closed list of commands. Anything else is refused.
- NVIDIA's official driver is not supported. It is closed, needs other devices opened and its commands cannot be filtered one by one. With it the processor does the work.
- Every other process loses access to the card before your photos are opened.
- Its answers are compared with the processor's. If they differ it is no longer used. The light second AI may vary on an unsure photo, and it is only dropped if more than one in four differ. The large one is not repeated on the processor, because that would take too long. Before it is used, and every 100 photos, it has to tell with high confidence what some drawings with a known answer show.

Turn it off in **Preferences → Compute with → Processor**. To remove the Flatpak permission as well:

```sh
flatpak override --user --nodevice=dri local.pfsorter.PenguinFrameSorter
```

Without the permission the app works the same, on the processor.

### Verify the package

Compare the checksum with the one in `terceros/flatpak-2.0.sha256`. A checksum detects changes but does not identify an author. You can also [build it yourself](RECONSTRUIR.md#english).
