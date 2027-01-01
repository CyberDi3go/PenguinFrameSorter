# Penguin Frame Sorter 2.0 · Guía de uso / User guide

[Español](#español) · [English](#english) · CyberDi3go · GPL-3.0-or-later

## Español

### Instalar

Necesitas Linux x86_64 con Flatpak, un escritorio con X11 o Xwayland y un núcleo con Landlock ABI 5 o superior (Linux 6.10 o posterior). La **IA rápida** funciona con 8 GB de RAM. Para la de **máxima precisión** es mejor tener 16 GB o más.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Flathub solo se usa para descargar la plataforma compartida de Freedesktop. Si tenías la 1.0 o la 1.0.1, se actualiza en el mismo sitio.

### Ordenar tus fotos

1. Abre la aplicación y elige la carpeta donde están tus fotos y vídeos. La aplicación solo puede leerla.
2. Marca **Tengo otra copia de estas fotos** y pulsa **Continuar**. Ten siempre una copia de seguridad aparte.
3. Si hay carpetas que no quieres tocar, márcalas. No se abrirán.
4. Elige **IA rápida** o **IA de máxima precisión** y pulsa **Empezar**.
5. Al terminar, cada foto está en la carpeta de su tema. Haz clic para entrar y doble clic para verla en grande.
6. Pulsa **Crear copias**, elige una carpeta vacía fuera de tus fotos y revisa el resumen antes de confirmar.

Las copias van a una carpeta nueva `PenguinFrameSorter-…`. Cada una se compara byte a byte con su original. Los originales no se mueven, no se cambian y no se borran.

### Las tres secciones

| Sección | Qué hay |
|---|---|
| **Carpetas** | Tus fotos por temas. Animales, Personas, Paisajes, Espacio, Ciudad, Vehículos, Tecnología, Videojuegos, Pantalla, Documentos, Comida y Objetos |
| **Repetidas** | Solo copias exactas, comprobadas por SHA-256 y byte a byte. Al crear las copias, una va a su tema y las demás a **Repetidas apartadas** |
| **Por revisar** | Las dudosas, las que no tienen tema y los archivos que no se pudieron abrir |

**Corregir.** Elige una o varias fotos y pulsa **Mover a…**. También puedes crear carpetas tuyas. `Ctrl+Z` deshace el último cambio. Esto solo cambia la clasificación, nunca el archivo original.

**Buscar.** Escribe en la barra lo que aparece en la foto, en español o inglés. Por ejemplo, `perro en la playa`.

**Parecidas.** Son fotos casi iguales, no copias exactas. Nunca se apartan solas.

### Dejarlo a medias

El progreso se guarda cada 32 archivos en `~/.penguinFrameSorter`. Puedes cerrar en cualquier momento. Al elegir la misma carpeta, sigue por donde iba. En **Opciones → Progreso guardado** puedes abrir esa carpeta. Si la borras, pierdes la clasificación, no tus fotos.

### Aspecto

En el menú principal (`F10`) eliges tema claro, oscuro o negro para pantallas OLED, idioma y tamaño. El tamaño sigue la escala de tu escritorio. También puedes usar `Ctrl` `+`, `Ctrl` `−` y `Ctrl` `0`. Todo se recuerda.

### Opciones avanzadas

- **Procesos.** Cuántas fotos se analizan a la vez, hasta 16. Baja el número si quieres usar el equipo mientras tanto.
- **Contraseña.** Cifra rutas, nombres y resultados del progreso guardado. No se puede recuperar. No cifra las copias.
- **No guardar nada en el disco.** Para una prueba. Al cerrar se pierde todo y no se pueden crear copias.
- **Agrupar rostros.** Junta caras parecidas. Solo tú pones nombres.
- **Ocultar lo sensible** (Opciones). Tapa documentos e imágenes delicadas hasta que pulses en ellas.
- **Usar la tarjeta gráfica** (Opciones). Viene activada. Solo sirve con AMD compatibles y se comprueba en cada análisis. Abajo a la izquierda pone **GPU** mientras se usa.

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

Tus fotos y tus copias se quedan donde están. El progreso de `~/.penguinFrameSorter` también, hasta que lo borres.

## English

### Install

You need Linux x86_64 with Flatpak, a desktop with X11 or Xwayland, and a kernel with Landlock ABI 5 or later (Linux 6.10 or newer). The **fast AI** works with 8 GB of RAM. 16 GB or more is better for the **high accuracy AI**.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Flathub is only used to fetch the shared Freedesktop platform. Versions 1.0 and 1.0.1 update in place.

### Organize your photos

1. Open the app and choose the folder that holds your photos and videos. The app can only read it.
2. Check **I have another copy of these photos** and press **Continue**. Always keep a separate backup.
3. Check any folders you do not want touched. They will not be opened.
4. Pick the **fast AI** or the **high accuracy AI** and press **Start**.
5. When it finishes, each photo is in the folder of its topic. Click to enter, double click to view.
6. Press **Create copies**, choose an empty folder outside your photos and check the summary before confirming.

Copies go to a new `PenguinFrameSorter-…` folder. Each one is compared byte by byte with its original. Originals are never moved, changed or deleted.

### The three sections

| Section | What it holds |
|---|---|
| **Folders** | Your photos by topic |
| **Duplicates** | Exact copies only, checked by SHA-256 and byte by byte. When copies are created, one goes to its topic and the rest to **Duplicates set aside** |
| **To review** | Unsure photos, those with no topic and files that could not be opened |

**Correct.** Select one or more photos and press **Move to…**. You can also create your own folders. `Ctrl+Z` undoes the last change. Only the classification changes, never the original file.

**Search.** Type what appears in the photo, in Spanish or English, such as `dog on the beach`.

**Similar** photos are almost the same but not exact copies. They are never set aside automatically.

### Stop and resume

Progress is saved every 32 files in `~/.penguinFrameSorter`. Close at any time, choose the same folder again and it continues where it was. **Preferences → Saved progress** opens that folder. Deleting it loses the classification, not your photos.

### Appearance

The main menu (`F10`) offers light, dark and OLED black themes, language and size. Size follows your desktop scaling. `Ctrl` `+`, `Ctrl` `−` and `Ctrl` `0` also work. Everything is remembered.

### Advanced options

- **Workers.** How many photos are analyzed at once, up to 16. Lower it to use the computer meanwhile.
- **Password.** Encrypts paths, names and results in the saved progress. It cannot be recovered. Copies are not encrypted.
- **Save nothing to disk.** For a quick try. Everything is lost on closing and no copies can be created.
- **Group faces.** Gathers similar faces. Only you provide names.
- **Hide sensitive content** (Preferences). Covers documents and delicate images until you click them.
- **Use the graphics card** (Preferences). On by default. Only for compatible AMD cards, and checked on every analysis. The bottom left corner shows **GPU** while it is in use.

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
