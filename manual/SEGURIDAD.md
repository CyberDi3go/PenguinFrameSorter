# Seguridad y privacidad / Security and privacy

[Español](#español) · [English](#english) · [Comunicar un problema / Report a problem](../SECURITY.md)

## Español

**En resumen.** La aplicación no tiene acceso a Internet, abre tus fotos en solo lectura y solo ve la carpeta que eliges. Si falta una protección, no se abre.

No hay una auditoría independiente ni garantía de ausencia de fallos. Ten siempre una copia de seguridad.

### Qué permisos pide

| Permiso de Flatpak | Para qué |
|---|---|
| `x11` | Mostrar la ventana |
| `dri` | Usar la tarjeta gráfica. Solo un proceso conserva este acceso |
| `~/.penguinFrameSorter`, se crea si no existe | Guardar el progreso |
| Carpeta que eliges en la ventana del escritorio | Leer tus fotos o escribir las copias |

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
| Catálogo | Resultados | `~/.penguinFrameSorter` |
| Copias | El original ya abierto | Archivos nuevos en la carpeta de destino |

- **Flatpak** separa la aplicación del sistema y le quita la red.
- **Landlock** limita las carpetas de cada proceso desde el núcleo.
- **seccomp** bloquea las llamadas de red, de dispositivos, de modificación de archivos y de control de otros procesos que no hacen falta.
- **Integridad.** El lanzador comprueba cada archivo del programa y cada modelo antes de usarlo.

### Tus originales

- Se abren en solo lectura y sin cambiar la fecha de acceso. La aplicación no tiene ninguna función para borrarlos, moverlos ni cambiarlos.
- No sigue enlaces simbólicos, carpetas de red ni discos montados dentro de la carpeta elegida.
- Las carpetas excluidas no se abren ni se cuentan.
- Si algo cambia la carpeta durante el trabajo, se detiene.

### Las copias

Se crean con un nombre provisional, se vuelven a leer, se comparan byte a byte y por SHA-256 con el original y solo entonces reciben su nombre. Nunca se sobrescribe un archivo. **Quedan sin cifrar** y conservan los metadatos, incluida la ubicación si la foto la lleva.

### Qué se guarda

El progreso está en `~/.penguinFrameSorter`, con permisos solo para tu usuario. Contiene rutas, fechas, temas y los números con los que la IA describe cada foto. No guarda fotos, miniaturas, texto leído ni búsquedas. Las preferencias de aspecto van en un archivo aparte.

Con **contraseña** se cifran las rutas, los nombres, las huellas y los resultados (Argon2id y SecretBox de libsodium). Los recuentos, tamaños y números de tema quedan visibles. Si la pierdes no se puede recuperar.

**Documentos y contenido delicado.** Se colocan en su tema como el resto. La IA los señala para que decidas si entran en las copias, y puedes taparlos en pantalla con **Ocultar lo sensible**. Esa señal puede fallar.

### Hasta dónde llega

- Otros programas de tu sesión X11 podrían ver la ventana. Es una limitación de X11.
- No protege frente a un administrador, un núcleo comprometido o un disco averiado.
- Un fallo grave del controlador de la tarjeta gráfica podría saltarse el aislamiento. Puedes [quitarle el permiso](#la-tarjeta-gráfica).

### La tarjeta gráfica

Solo se usa con tarjetas AMD compatibles y solo para la IA.

- La maneja un programa aparte que recibe píxeles reducidos y devuelve números. No ve archivos, nombres ni rutas, y no tiene red.
- El resto de procesos pierde el acceso a la tarjeta antes de abrir tus fotos.
- Sus respuestas se comparan con las del procesador. Si no coinciden, deja de usarse y los resultados no cambian.

Se apaga en **Opciones → Usar la tarjeta gráfica**. Para retirar también el permiso de Flatpak:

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

**In short.** The app has no Internet access, opens your photos read-only and only sees the folder you choose. If a protection is missing, it refuses to open.

There is no independent audit and no guarantee that it is free of bugs. Always keep a backup.

### Requested permissions

| Flatpak permission | Purpose |
|---|---|
| `x11` | Show the window |
| `dri` | Use the graphics card. Only one process keeps this access |
| `~/.penguinFrameSorter`, created if missing | Save progress |
| Folder chosen in the desktop window | Read your photos or write the copies |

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
| Catalog | Results | `~/.penguinFrameSorter` |
| Copies | The original, already open | New files in the destination |

- **Flatpak** separates the app from the system and removes the network.
- **Landlock** restricts the folders of each process from the kernel.
- **seccomp** blocks network, device, file modification and process control calls that are not needed.
- **Integrity.** The launcher checks every program file and model before use.

### Your originals

- Opened read-only, without changing access times. The app has no function to delete, move or modify them.
- It does not follow symbolic links, network folders or disks mounted inside the chosen folder.
- Excluded folders are neither opened nor counted.
- If something changes the folder during the work, it stops.

### Copies

Each copy is created under a temporary name, read back, compared byte by byte and by SHA-256 with its original, and only then renamed. Files are never overwritten. **Copies are not encrypted** and keep their metadata, including location when present.

### What is stored

Progress lives in `~/.penguinFrameSorter`, readable only by your user. It holds paths, dates, topics and the numbers the AI uses to describe each photo. It stores no photos, thumbnails, recognized text or searches. Appearance preferences use a separate file.

A **password** encrypts paths, names, fingerprints and results (libsodium Argon2id and SecretBox). Counts, sizes and topic numbers stay visible. A lost password cannot be recovered.

**Documents and delicate content** are filed in their topic like everything else. The AI flags them so you decide whether to include them in the copies, and **Hide sensitive content** covers them on screen. That flag can be wrong.

### Boundaries

- Other programs in your X11 session could see the window. This is a limitation of X11.
- It does not protect against an administrator, a compromised kernel or a failing disk.
- A serious flaw in the graphics driver could bypass the isolation. You can [remove the permission](#the-graphics-card).

### The graphics card

It is only used with compatible AMD cards and only for the AI.

- A separate program handles it. It receives reduced pixels and returns numbers. It sees no files, names or paths and has no network.
- Every other process loses access to the card before your photos are opened.
- Its answers are compared with the processor's. If they differ it is no longer used, and results do not change.

Turn it off in **Preferences → Use the graphics card**. To remove the Flatpak permission as well:

```sh
flatpak override --user --nodevice=dri local.pfsorter.PenguinFrameSorter
```

Without the permission the app works the same, on the processor.

### Verify the package

Compare the checksum with the one in `terceros/flatpak-2.0.sha256`. A checksum detects changes but does not identify an author. You can also [build it yourself](RECONSTRUIR.md#english).
