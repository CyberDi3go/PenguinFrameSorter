# Penguin Frame Sorter 1.0-dev · Flatpak para Linux x86_64

[English below](#english) · [Pruebas](RESULTADOS.md) · [Límites](SEGURIDAD.md) · [Avisos de dependencias](AVISOS.md)

**Versión de desarrollo, pendiente de validación. Usa únicamente la muestra artificial.** Este proyecto es independiente. El paquete carece de firma de un editor de confianza. No está en Flathub ni está avalado por Arch, Debian o Flatpak. Si exiges una publicación oficial verificada, conserva el programa cerrado y revisa primero la documentación y los fuentes.

## Qué necesitas

- Linux x86_64 de escritorio con Flatpak de los repositorios oficiales de tu distribución. Se usa una instalación por usuario. El laboratorio utiliza Flatpak 1.16.6.
- Un núcleo reciente con Landlock ABI 5 o superior habilitado, seccomp y espacios de nombres disponibles para Flatpak. La versión del núcleo por sí sola no acredita estas funciones. Algunos núcleos antiguos o configuraciones endurecidas no las ofrecen. Si falla la comprobación, mantén las protecciones del equipo.
- X11 local o Xwayland y una sesión de confianza. Los clientes X11 de la misma sesión podrían observar la pantalla o enviar eventos. Evita la pantalla remota y la compartición de escritorio.
- Almacenamiento local, sin enlaces, automontajes, carpetas de red o sincronización. Prueba en ext4 con carpetas privadas de tu usuario. La edición Flatpak utiliza CPU y no solicita acceso a la GPU. El menú y los modelos se incluyen. El programa no abre conexiones de red.

## Instalar un único archivo

Descarga solo `PenguinFrameSorter-1.0-dev-x86_64.flatpak` para instalar el programa. Incluye la interfaz, el motor, los modelos de IA, OCR en español e inglés, licencias y manuales. La muestra artificial es opcional y no forma parte del instalador. Antes de abrirlo, contrasta su procedencia y la suma SHA-256 con una referencia de confianza. Una lista recibida junto al archivo detecta errores de transporte. Por sí sola no acredita al remitente.

```sh
sha256sum PenguinFrameSorter-1.0-dev-x86_64.flatpak
```

Flatpak requiere la plataforma del sistema **Freedesktop 26.08 para x86_64**. Se comparte entre aplicaciones y se actualiza por separado. Si falta, el gestor de software puede ofrecer instalarla desde Flathub. Es una descarga inicial del gestor, sin enviar la colección. El paquete identifica la fuente oficial `https://dl.flathub.org/repo/flathub.flatpakrepo` para ese requisito. Si no reconoces la fuente, ya hay otra instalación bajo el mismo identificador o aparecen permisos inesperados, detente. Nunca desactives la verificación de firmas de la plataforma.

Puedes abrir el archivo con una tienda compatible con paquetes locales y elegir la instalación para tu usuario. También puedes abrir una terminal en la carpeta de descarga y usar esta orden. Lee cada petición antes de aceptar.

```sh
flatpak install --user --bundle ./PenguinFrameSorter-1.0-dev-x86_64.flatpak
```

### Si necesitas instalar sin conexión

Comprueba primero la plataforma. Si la primera orden no muestra la rama 26.08 ya instalada y verificada para tu usuario, detente. Si está disponible, utiliza la segunda orden **en lugar de** la instalación anterior. Desconecta la red si quieres excluir también las consultas del gestor de software.

```sh
flatpak info --user org.freedesktop.Platform/x86_64/26.08
flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-1.0-dev-x86_64.flatpak
```

### Comprobar los permisos antes de abrir

```sh
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev
```

Se espera únicamente `sockets=x11;`. **El paquete no concede ninguna carpeta personal por defecto.** Evita permisos generales como `home` o `host`, dispositivos, red y acceso a buses. Revisa también los permisos de tu escritorio. Si ves rutas o cambios que no autorizaste, detente. Los permisos del gestor y los del proceso son capas diferentes.

## Elegir la carpeta en la aplicación

El botón **Elegir…** pide al escritorio su propia ventana, a través de `xdg-desktop-portal`. La aplicación no ve la lista de tus carpetas, solo recibe la que eliges. No añade permisos al paquete. Requiere una versión del portal que comunique la ubicación real, comprobada con la 1.20.3. Con la 1.18 no funciona y hay que autorizar a mano.

- **Lectura.** El portal entrega la carpeta con escritura y no permite pedirla sin ella. La aplicación renuncia a escribir en todos los procesos que abren el origen, con Landlock y filtros de llamadas del núcleo. No existe la capa adicional del montaje de solo lectura, que sí tienes con el permiso manual `:ro`.
- **Fechas.** La fecha de acceso de los archivos no cambia. La de las **carpetas** puede cambiar al listarlas, porque las abre el portal. El contenido, los nombres y la fecha de modificación quedan igual.
- **Permiso guardado.** El escritorio recuerda las carpetas elegidas. En cada arranque la aplicación solo usa la que eliges entonces. Para olvidarlas todas, ciérrala y ejecuta `flatpak permission-reset local.pfsorter.PenguinFrameSorter`.
- **Disco.** El portal oculta el tipo de disco. Elige una carpeta de un disco local, no de red ni sincronizada.
- **Catálogo.** Está en `~/.var/app/local.pfsorter.PenguinFrameSorter/data/Catalogos`. Desinstalar con `--delete-data` lo borra.

## Autorizar la carpeta exacta

Alternativa manual, con la aplicación cerrada. Elige el acceso mínimo. Para cambiar el origen, cierra la sesión y vuelve a conceder el acceso con la nueva ruta.

| Qué quieres hacer | Acceso necesario |
|---|---|
| Ver la aplicación | Ninguna carpeta de medios |
| Buscar o probar solo en memoria | Una carpeta exacta de origen, en solo lectura `:ro` |
| Guardar el catálogo y poder continuar | El origen de solo lectura y una carpeta independiente llamada `Catalogos` con escritura |
| Exportar copias verificadas | Los dos permisos anteriores y una carpeta independiente llamada `Copias` con escritura |

El origen puede tener cualquier nombre admitido. Las dos carpetas opcionales deben tener los nombres indicados, sin tilde, para distinguir su función. Elige carpetas nuevas, privadas y vacías para el primer ensayo. **Nunca concedas escritura al origen, ni siquiera a través de otra ruta.** No elijas como origen el directorio que contiene el catálogo o la salida. No hay que cambiar de sitio la colección.

- **Opción gráfica.** Si tu escritorio permite editar los permisos de Flatpak por aplicación, busca Penguin Frame Sorter, introduce las rutas completas y elige el acceso de la tabla. Selecciona solo lectura para el origen. Comprueba los permisos, abre la aplicación y verifica las rutas que muestra. Estos permisos del escritorio pueden ser permanentes. Retíralos al terminar. No uses rutas globales ni concedas acceso a las carpetas superiores.
- **Opción temporal.** Para evitar permisos persistentes, usa una de las órdenes siguientes desde una cuenta sin permisos adicionales para esta aplicación. Cada `--filesystem` vale solo para ese arranque. En el ejemplo se ha extraído la [muestra](COMPROBAR.md) en la carpeta personal de la cuenta de prueba. El apóstrofo de cada extremo mantiene unido el argumento con espacios. No ejecutes texto procedente de archivos o metadatos.

Solo lectura para búsqueda o análisis en memoria, si el control de intercambio de memoria lo permite.

```sh
flatpak run --user \
  '--filesystem=~/Prueba PenguinFrameSorter/1 Recuento/origen:ro' \
  local.pfsorter.PenguinFrameSorter//1.0-dev
```

Ensayo con las tres rutas. Crea antes `Catalogos` y `Copias` en `~/Prueba PenguinFrameSorter` con el gestor de archivos. Para conservar un catálogo sin poder exportar, omite la línea de `Copias`.

```sh
flatpak run --user \
  '--filesystem=~/Prueba PenguinFrameSorter/1 Recuento/origen:ro' \
  '--filesystem=~/Prueba PenguinFrameSorter/Catalogos' \
  '--filesystem=~/Prueba PenguinFrameSorter/Copias' \
  local.pfsorter.PenguinFrameSorter//1.0-dev
```

Utiliza rutas locales existentes dentro de tu carpeta personal o dentro de un volumen local en `/mnt/volumen`, `/media/usuario/volumen` o `/run/media/usuario/volumen`. La raíz de un volumen se rechaza. Usa una carpeta específica en su interior. No uses rutas con apóstrofos en las órdenes de ejemplo. Se rechazan las rutas ambiguas, componentes ocultos, dos puntos, punto y coma, barras inversas, caracteres de control o espacios en los extremos. Estas reglas se aplican a las ubicaciones autorizadas. Los elementos internos se tratan como datos.

## Prueba de siete medios

1. Comprueba **Flatpak · Sin red · Landlock activo** y verifica el origen exacto y el catálogo. Usa solo la muestra desechable. Para exportar deja desmarcado **Solo en memoria**.
2. Pulsa **Revisar carpetas** y excluye **Lote** y **Reserva**. Mantén **Lote adicional**. Revisa ambas exclusiones y confirma el análisis de toda la selección.
3. Espera 7 rutas incluidas, 4 contenidos principales y 3 repeticiones. En **Exportar copias** comprueba la ubicación de `Copias`. Permite el grupo protegido únicamente para la muestra y pulsa **Simular**. Aún no debe existir una salida. Revisa y confirma el destino por separado. Espera 7 medios verificados y 0 pendientes. Si el motor visual falla, los medios afectados deben quedar protegidos y señalarse en la interfaz. Comprueba los fallos incluso si las copias están íntegras.
4. La organización por temas es la opción inicial. **Carpetas en inglés** cambia los nombres de las carpetas nuevas de exportación. El contenido protegido permanece en su propia rama y las copias se guardan **sin cifrar**. Para hacer visibles sus temas se requiere otra autorización. La [guía del portable](EMPEZAR.md) explica el informe de atributos.

### Buscar sin guardar un catálogo

En **[Buscar con IA](BUSCAR.md)** comprueba el origen de solo lectura que autorizaste al arrancar. Escribe una descripción visual, pulsa **Revisar exclusiones** y marca las carpetas que quieras dejar fuera. Con **Añadir rutas** puedes pegar varias rutas literales, una por línea, relativas al origen elegido. Comprueba la lista antes de empezar. Cambia la frase mientras se analiza el contenido o pulsa **Editar exclusiones** para descartar el índice y revisar el alcance.

La consulta y las representaciones visuales de esta sesión son temporales. Si el programa no puede descartar que el sistema intercambie memoria con el disco, desactiva la búsqueda directa. Admite zram solo si puede verificar que no tiene almacenamiento de respaldo. Mantén las protecciones del equipo. No cambies la configuración del intercambio para probar la aplicación.

### Qué permisos concede realmente

Antes de examinar las carpetas, la aplicación comprueba el perfil efectivo de Flatpak. Rechaza los permisos adicionales de red, IPC compartido, dispositivos, rutas, acceso de escritura al origen, persistencia, cambios en las siete variables previstas de la plataforma y reglas del bus de sesión o sistema. Un formato de permisos que el programa no reconozca también puede bloquear el arranque. No añadas excepciones para evitar la comprobación.

Flatpak prepara solo las rutas que le concedas para tus datos. La aplicación comprueba los montajes, el modo de lectura, la pertenencia de las ubicaciones de escritura y posibles solapamientos. Se rechaza elegir otra ruta, aunque sea una subcarpeta. También se requieren el entorno, las bibliotecas, la conexión local a X11 y datos del núcleo sobre montajes, memoria y aislamiento. El gestor, el escritorio y sus servicios son programas independientes.

La interfaz no puede leer por su cuenta la colección. Solo después de confirmar el origen puede pedir al supervisor que enumere carpetas, un nivel cada vez. Landlock impide al supervisor abrir el contenido de fotos y vídeos. Un lector separado queda limitado por Landlock a la raíz exacta de lectura y recibe las exclusiones. Estas se aplican por ruta e identidad en el recorrido. **Una exclusión de la aplicación no equivale a un montaje separado del sistema.** Si necesitas una frontera impuesta por el núcleo, concede un origen que ya contenga solo el material de prueba permitido.

Un proceso distinto delega el acceso al catálogo y a la salida. El primero puede crear y mantener datos de sesión al pulsar **Revisar carpetas**. Las copias requieren simulación y confirmación. En una sesión en memoria no se abre el catálogo persistente. Al cerrar, el gestor de Flatpak puede conservar directorios propios y datos de instalación. El escritorio, los indexadores y las herramientas de sincronización pueden acceder al disco por su cuenta. No utilices carpetas sincronizadas.

## Qué queda al cerrar y cómo desinstalar

- En **Solo en memoria** no se crea un catálogo en disco, no se puede exportar y se descarta la sesión al salir. Esta opción requiere memoria segura y admite hasta 5.000 entradas. Si no está disponible, los datos de una sesión persistente se guardarán en el catálogo elegido.
- Una sesión persistente conserva `Catalogo PenguinFrameSorter/memoria.sqlite` dentro de la ubicación elegida. Puede quedar su diario de recuperación si se interrumpe una operación. Conserva también las copias solicitadas, sus manifiestos y los provisionales de una interrupción.
- Flatpak mantiene archivos de instalación, entradas del menú y metadatos propios. También puede conservar una caché de bibliotecas en `.ld.so` y directorios en `~/.var/app/local.pfsorter.PenguinFrameSorter`. La aplicación no incorpora un servicio permanente ni un limpiador. Los metadatos del gestor y los rastros del escritorio quedan fuera del control de la aplicación.

Para retirar solo esta instalación, cierra la aplicación. La plataforma es compartida y se mantiene instalada. No uses opciones de eliminación de datos ni de limpieza general.

```sh
flatpak uninstall --user --no-related local.pfsorter.PenguinFrameSorter//1.0-dev
```

## English

**Development build, validation pending. Use disposable synthetic material only.** This project has no trusted publisher signature, prior public track record or independent certification. The application bundle is independent of Flathub. The standard Freedesktop runtime comes from Flathub. Read the [safety notes](SAFETY.md) before running anything. If you require an independently verified official release, keep the application closed.

### Permission boundaries

The app checks the effective Flatpak profile before inspecting directories. Additional network or IPC sharing, devices, paths, write access to the source, persistence, changes to the seven expected runtime environment settings and session or system bus permissions are rejected. An unfamiliar permission format can also block startup. Keep these checks in place.

The installed bundle grants **no personal folders**. A run with file permissions validates each mount, mode, owner of writable locations and possible overlaps. The program accepts only the granted roots, including their exact spelling. It rejects a different directory or subfolder as the selected root. The runtime, libraries, local X11 display and kernel information about mounts, memory and isolation are also required. The UI cannot independently open a collection. After source confirmation it can ask the supervisor to list folders one level at a time. Landlock prevents the supervisor from reading media and limits the separate reader to the exact read-only root. Exclusions are enforced during traversal by path and identity. They are **not kernel mount boundaries**. For a strict boundary give access only to a folder containing the permitted test material.

A separate service confined to the source mount starts a reader after confirmation. The reader receives a second restriction to the chosen subtree. Exclusions inside that subtree are enforced during traversal by name and identity. They have no separate kernel mount. For the strictest assurance, keep unrelated private material outside the three directories.

A separate service delegates catalog and copy access. Reviewing folders may create a persistent catalog. A memory-only session skips it. Export needs a preview and confirmation. The desktop, indexers and sync services run independently. Use local storage without sync. The portable picker has wider visibility for path validation. Avoid expanding Flatpak permissions to access other folders.

### Search without a saved catalog

In **[AI search](BUSCAR.md#english)** check the exact read-only folder granted for this run. Enter a short visual description and select **Review exclusions**. Tick the folders you want to exclude or use **Add paths** to paste several literal paths relative to the selected source, one per line. Check the list before starting. Change the phrase during analysis, or use **Edit exclusions** to discard the index and review the scope.

Query text and visual descriptors are temporary. If the app cannot rule out disk-backed swap, direct search is unavailable. It accepts zram only when it can verify that the device has no backing storage. Keep system protections enabled. Leave your swap configuration unchanged for the trial.

### Installation and trial

Use a trusted x86_64 Linux desktop with your distribution's Flatpak package, seccomp, namespaces and Landlock ABI 5 or later enabled. X11 or Xwayland must be local and trusted. Other X11 clients may observe windows or inject events. This build uses the CPU and includes the models. Keep system protections in place if any prerequisite fails.

1. Download one file, `PenguinFrameSorter-1.0-dev-x86_64.flatpak`. Verify its origin and SHA-256 against a trusted reference before opening it. The app includes the models, language data, licenses and guides. The shared Freedesktop 26.08 x86_64 runtime is a system requirement. A compatible software center can open the bundle or you can run `flatpak install --user --bundle ./PenguinFrameSorter-1.0-dev-x86_64.flatpak`. If the runtime is missing, the installer may offer to fetch it from Flathub. Review the source and prompts. For offline installation, first check `flatpak info --user org.freedesktop.Platform/x86_64/26.08`. Only with the verified runtime already installed, use the alternative command above with `--no-related --no-deps`. Check permissions before launch. Stop if unexpected installations, overrides or permissions are present. Desktop software centers have separate network policies.

2. Check `flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev`. Only `sockets=x11;` is expected. Check desktop overrides too. Open from the menu without folder permissions to inspect the controls and choose **English**. Close the app before changing grants. Never grant the entire home, host, a parent folder or a writable source.
3. **Choosing the folder in the app.** See [below](#choosing-the-folder-in-the-app). The rest of this step is the manual alternative. For search or memory-only trials grant one source folder read-only (`:ro`). To save a catalog grant a separate writable folder named `Catalogos`. For export also grant a separate writable folder named `Copias`. Use these exact names regardless of language. Start with empty private folders. There is no need to move the source. If your desktop supports per-app Flatpak permissions, use the full paths there and revoke them later. Desktop overrides may persist. For one run, use the [two launch examples above](#autorizar-la-carpeta-exacta). The first grants read-only access. The second assumes the [sample](VERIFY.md) was unpacked into the test account's home and you created `Catalogos` and `Copias` in `~/Prueba PenguinFrameSorter`. Omit the `Copias` line to disable export. Keep the quotes around paths with spaces. Never paste untrusted commands. Use folders inside the home or below a local volume in `/mnt/volume`, `/media/user/volume` or `/run/media/user/volume`. Avoid hidden components, control characters, apostrophes, colons, semicolons, backslashes and leading or trailing spaces in grant names. Check the Flatpak, offline and Landlock indicators and verify the paths before proceeding. Keep **Memory only** off for the export exercise.
4. Exclude **Lote** and **Reserva**, keeping **Lote adicional**. Confirm the scope, analyze the full sample and check for seven paths, four main items and three extra copies. Simulate a copy to `Copias`. Include protected items for this artificial exercise only. Review the destination separately and confirm. Expect seven verified items with none pending. See [Start](START.md) for the rest of the workflow.
5. Copies follow topics by default. Protected copies are separated and **unencrypted**. Their topic names require separate approval. Closing the program preserves a persistent catalog, authorized copies, manifests and any incomplete output. Memory-only sessions discard their state at exit and cannot export. Flatpak may keep per-user installation metadata, application directories and a loader cache in `.ld.so`. Other desktop software is outside the app's control.
6. To uninstall, close the application and use the single uninstall command above. Leave the shared platform installed. Keep your chosen directories and never request deletion of data. The [build guide](BUILD.md) explains how the laboratory packages were produced.

### Choosing the folder in the app

**Choose…** asks the desktop for its own window through `xdg-desktop-portal`. The app never sees a list of your folders, only the one you pick. No package permission is added. It needs a portal version that reports the real location, checked with 1.20.3. It does not work with 1.18, where folders have to be granted by hand.

- **Reading.** The portal hands the folder over as writable and cannot be asked otherwise. The app gives up writing in every process that opens the source, using Landlock and kernel call filters. The extra layer of a read-only mount is missing. The manual `:ro` grant does provide it.
- **Dates.** File access times do not change. Those of **folders** may change when listed, because the portal opens them. Contents, names and modification times stay the same.
- **Stored permission.** The desktop remembers chosen folders. On each start the app only uses the one you pick then. To forget them all, close it and run `flatpak permission-reset local.pfsorter.PenguinFrameSorter`.
- **Disk.** The portal hides the disk type. Pick a folder on a local disk, never a network or synced one.
- **Catalog.** It lives in `~/.var/app/local.pfsorter.PenguinFrameSorter/data/Catalogos`. Uninstalling with `--delete-data` removes it.
