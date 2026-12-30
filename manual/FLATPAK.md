# Penguin Frame Sorter 1.0-dev · Flatpak para Linux x86_64

[English below](#english) · [Pruebas](RESULTADOS.md) · [Límites](SEGURIDAD.md) · [Avisos de dependencias](AVISOS.md)

**Versión de desarrollo, pendiente de validación. Usa únicamente la muestra artificial.** Este proyecto es independiente. Los paquetes carecen de firma de un editor de confianza. No están en Flathub ni están avalados por Arch, Debian o Flatpak. Si exiges una publicación oficial verificada, conserva el programa cerrado y revisa primero la documentación y los fuentes.

## Qué necesitas

- Linux x86_64 de escritorio con Flatpak de los repositorios oficiales de tu distribución. Se usa una instalación por usuario. El laboratorio utiliza Flatpak 1.16.6.
- Un núcleo reciente con Landlock ABI 5 o superior habilitado, seccomp y espacios de nombres disponibles para Flatpak. La versión del núcleo por sí sola no acredita estas funciones. Algunos núcleos antiguos o configuraciones endurecidas no las ofrecen. Si falla la comprobación, mantén las protecciones del equipo.
- X11 local o Xwayland y una sesión de confianza. Los clientes X11 de la misma sesión podrían observar la pantalla o enviar eventos. Evita la pantalla remota y la compartición de escritorio.
- Almacenamiento local, sin enlaces, automontajes, carpetas de red o sincronización. Prueba en ext4 con carpetas privadas de tu usuario. La edición Flatpak utiliza CPU y no solicita acceso a la GPU. El menú y los modelos se incluyen. No requiere añadir un repositorio remoto.

## Antes de instalar

Verifica el origen de la entrega y los dos archivos. Compara las sumas con una referencia recibida por un canal de confianza. Una lista entregada junto al paquete sirve para detectar errores de transporte. Quien pueda cambiar ambos también puede cambiar las sumas.

```sh
sha256sum PenguinFrameSorter-Base-1.0-dev-x86_64.flatpak PenguinFrameSorter-1.0-dev-x86_64.flatpak
```

El primer paquete contiene el entorno mínimo de ejecución. El segundo contiene el programa, los modelos, la interfaz en español e inglés, las licencias y las instrucciones. Evita combinar versiones. Si ya hay instalaciones, permisos personalizados o una procedencia distinta bajo los mismos identificadores, detente y compruébalos primero.

## Instalación por usuario sin descargas

Desconecta la red para la prueba si quieres comprobar todo el recorrido sin servicios externos. La aplicación puede trabajar sin red. El gestor de software del escritorio funciona por separado y puede consultar repositorios por su cuenta. Algunos gestores gráficos no admiten instalar un entorno local con doble clic. Estas órdenes desde la carpeta verificada evitan la búsqueda de dependencias y aplicaciones relacionadas. Lee cada confirmación antes de aceptar.

```sh
flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-Base-1.0-dev-x86_64.flatpak
flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-1.0-dev-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev
```

Debe figurar el socket `x11` y únicamente las tres ubicaciones indicadas a continuación. La red, los dispositivos, el acceso a la carpeta personal completa y los permisos generales sobre el equipo deben estar ausentes. Si algo no coincide, no continúes ni añadas permisos.

## Prueba de siete medios

1. Con el gestor de archivos, crea `PenguinFrameSorter` en tu carpeta personal y, dentro, estas tres carpetas. El nombre **Catalogos** va sin tilde. No uses enlaces ni cambies de sitio tus originales.
2. Descomprime la muestra **fuera** de las tres carpetas. Copia únicamente el contenido de `1 Recuento/origen` dentro de `Originales`. Incluye los subdirectorios. Deja vacías las otras dos carpetas. Si ya contienen algo, conserva su contenido y prepara el ensayo en otra cuenta de prueba.
3. Abre **Penguin Frame Sorter** desde el menú. También puedes ejecutar `flatpak run --user local.pfsorter.PenguinFrameSorter//1.0-dev`. Si has creado las carpetas con la aplicación abierta, ciérrala y vuelve a abrirla. Comprueba **Flatpak · Sin red · Landlock activo** antes de empezar.
4. Selecciona las carpetas respectivas. Para el ensayo de copias deja desmarcado **Solo en memoria**. Confirma la prueba, pulsa **Revisar carpetas** y excluye **Familia** y **Privado**. Conserva **Familia antigua**. Comprueba las dos exclusiones antes de iniciar el análisis completo.
5. Espera 7 rutas incluidas, 4 contenidos principales y 3 repeticiones. En **Exportar copias** elige `Copias`, permite el grupo protegido únicamente para esta prueba artificial y pulsa **Simular**. Todavía no debe existir una salida. Revisa y confirma aparte el destino. Deben verificarse 7 medios y quedar 0 pendientes. Si el motor visual falla, los medios afectados deben quedar protegidos y señalarse en la interfaz.
6. Las categorías se aplican sin fecha por defecto. La opción **Carpetas en inglés** solo cambia los nombres de las carpetas nuevas de la exportación. Los tres directorios de acceso siguen teniendo los nombres fijados en la tabla. El contenido privado permanece en su propia rama y las copias se guardan **sin cifrar**. Para hacer visibles sus temas se requiere otra autorización. La [guía del portable](EMPEZAR.md) explica cómo interpretar el informe y sus diferencias de atributos.

| Ubicación | Uso dentro del recinto |
|---|---|
| `~/PenguinFrameSorter/Originales` | Lectura, sin modificaciones. Se puede elegir una subcarpeta |
| `~/PenguinFrameSorter/Catalogos` | Datos privados de reanudación, salvo sesiones en memoria |
| `~/PenguinFrameSorter/Copias` | Salidas nuevas tras simular y confirmar |

### Buscar sin guardar un catálogo

En **[Buscar con IA](BUSCAR.md)** elige `Originales` o una de sus subcarpetas. Escribe una descripción visual, pulsa **Revisar exclusiones** y marca las carpetas que quieras dejar fuera. Con **Añadir rutas** puedes pegar varias rutas literales, una por línea, relativas al origen elegido. Comprueba la lista antes de empezar. Cambia la frase mientras se analiza el contenido o pulsa **Editar exclusiones** para descartar el índice y revisar el alcance.

La consulta y las representaciones visuales de esta sesión son temporales. Si el programa no puede descartar que el sistema intercambie memoria con el disco, desactiva la búsqueda directa. Admite zram solo si puede verificar que no tiene almacenamiento de respaldo. Mantén las protecciones del equipo. No cambies la configuración del intercambio para probar la aplicación.

### Qué permisos concede realmente

Antes de examinar las carpetas, la aplicación comprueba el perfil efectivo de Flatpak. Rechaza los permisos adicionales de red, IPC compartido, dispositivos, rutas, acceso de escritura al origen, persistencia, variables en el perfil y reglas del bus de sesión o sistema. Un formato de permisos que el programa no reconozca también puede bloquear el arranque. No añadas excepciones para evitar la comprobación.

Flatpak prepara los tres directorios dedicados **antes de la selección**. Al arrancar, el programa comprueba sus montajes, permisos y posibles solapamientos. No se concede acceso general al directorio personal. El recinto también contiene su propio entorno, bibliotecas y recursos de escritorio, la conexión local a X11 y datos del núcleo necesarios para las protecciones. Leer el estado de montajes, memoria y aislamiento forma parte de estas comprobaciones.

Abrir el selector o escribir una ruta no enumera archivos. Pulsa **Abrir** o Intro para listar las subcarpetas de un nivel. El selector puede enumerar los directorios concedidos. Landlock le impide leer el contenido de fotos y vídeos. Un proceso separado, limitado al montaje de origen, crea un lector después de confirmar el alcance. El lector queda limitado también por Landlock a la carpeta elegida. No puede abrir los archivos del padre ni los de otras ramas fuera de esa carpeta. Las exclusiones dentro del origen se imponen en el recorrido por nombre e identidad. **No son montajes independientes.** Para el compromiso de seguridad más estricto, deja fuera de los tres directorios cualquier dato que no deba quedar expuesto al recinto.

Un proceso distinto delega el acceso al catálogo y a la salida. El primero puede crear y mantener datos de sesión al pulsar **Revisar carpetas**. Las copias requieren simulación y confirmación. En una sesión en memoria no se abre el catálogo persistente. Al cerrar, el gestor de Flatpak puede conservar directorios propios y datos de instalación. El escritorio, los indexadores y las herramientas de sincronización pueden acceder al disco por su cuenta. No utilices carpetas sincronizadas.

Si la colección está en otro lugar, evita moverla o duplicarla entera para hacer la prueba. La edición portátil admite elegir directamente otras rutas locales. El selector del portable tiene visibilidad más amplia para validar rutas. No amplíes los permisos del Flatpak para intentar imitarla.

## Qué queda al cerrar y cómo desinstalar

- En **Solo en memoria** no se crea un catálogo en disco, no se puede exportar y se descarta la sesión al salir. Esta opción requiere memoria segura y admite hasta 5.000 entradas. Si no está disponible, los datos de una sesión persistente se guardarán en el catálogo elegido.
- Una sesión persistente conserva `Catalogo PenguinFrameSorter/memoria.sqlite` dentro de la ubicación elegida. Puede quedar su diario de recuperación si se interrumpe una operación. Conserva también las copias solicitadas, sus manifiestos y los provisionales de una interrupción.
- Flatpak mantiene archivos de instalación, entradas del menú y metadatos propios. Puede crear directorios en `~/.var/app/local.pfsorter.PenguinFrameSorter`. La aplicación no incorpora un servicio permanente ni un limpiador. Los metadatos del gestor y los rastros del escritorio quedan fuera del control de la aplicación.

Para retirar solo esta instalación, cierra la aplicación. Retira primero el programa. Retira el entorno solo si ninguna otra instalación lo necesita. No uses opciones de eliminación de datos ni de limpieza general.

```sh
flatpak uninstall --user --no-related local.pfsorter.PenguinFrameSorter//1.0-dev
flatpak uninstall --user --no-related local.pfsorter.Base//1.0-dev
```

## English

**Development build, validation pending. Use disposable synthetic material only.** This project has no trusted publisher signature, prior public track record or independent certification. The two local bundles are independent of Flathub and distribution repositories. Read the [safety notes](SAFETY.md) before running anything. If you require an independently verified official release, keep the application closed.

### Permission boundaries

The app checks the effective Flatpak profile before inspecting directories. Additional network or IPC sharing, devices, paths, write access to the source, persistence, profile environment settings and session or system bus permissions are rejected. An unfamiliar permission format can also block startup. Keep these checks in place.

Flatpak mounts the three dedicated directories **before the user chooses a subfolder**. The app checks mount identities, permissions and overlaps at start. It uses its runtime, desktop resources, local X11 display and kernel information about mounts, memory and isolation. It requests no blanket home access. Opening the picker or typing a path does not list any folder. Choose **Open** or press Enter to list one level. Landlock allows the picker to list directories but denies reading media. A separate service confined to the source mount starts a reader after confirmation. The reader receives a second restriction to the chosen subtree. Exclusions inside that subtree are enforced during traversal by name and identity. They have no separate kernel mount. For the strictest assurance, keep unrelated private material outside the three directories.

A separate service delegates catalog and copy access. Reviewing folders may create a persistent catalog. A memory-only session skips it. Export needs a preview and confirmation. The desktop, indexers and sync services run independently. Use local storage without sync. The portable picker has wider visibility for path validation. Avoid expanding Flatpak permissions to access other folders.

### Search without a saved catalog

In **[AI search](BUSCAR.md#english)** choose `Originales` or a subfolder. Enter a short visual description and select **Review exclusions**. Tick the folders you want to exclude or use **Add paths** to paste several literal paths relative to the selected source, one per line. Check the list before starting. Change the phrase during analysis, or use **Edit exclusions** to discard the index and review the scope.

Query text and visual descriptors are temporary. If the app cannot rule out disk-backed swap, direct search is unavailable. It accepts zram only when it can verify that the device has no backing storage. Keep system protections enabled. Leave your swap configuration unchanged for the trial.

### Installation and trial

Use a trusted x86_64 Linux desktop with your distribution's Flatpak package, seccomp, namespaces and Landlock ABI 5 or later enabled. X11 or Xwayland must be local and trusted. Other X11 clients may observe windows or inject events. This build uses the CPU and includes the models. Keep system protections in place if any prerequisite fails.

1. Authenticate the delivery and check the two SHA-256 digests against a trusted reference. Use the commands above to install the Base bundle first, then the app, for the current user only. These commands do not fetch dependencies. Desktop software centers have separate network policies. There is no need to add a remote. Stop if unexpected installations, overrides or permissions are present.
2. Create the three directories listed in the table under `~/PenguinFrameSorter` before launch. The three access directories keep their Spanish names in both languages. **English folder names** applies only to newly generated export folders. Use private directories on a local disk without sync or symbolic links. Copy only the contents of `1 Recuento/origen` from the synthetic sample into `Originales` and use empty `Catalogos` and `Copias` directories. The app sees the source read-only. Leave real collections where they are.
3. Open the menu entry or run `flatpak run --user local.pfsorter.PenguinFrameSorter//1.0-dev`. Switch to **English**. Check the Flatpak, offline and Landlock indicators. If a folder is missing, close and reopen the application after preparing the test folders. Keep the memory-only option off for this export exercise.
4. Exclude **Familia** and **Privado**, keeping **Familia antigua**. Confirm the scope, analyze the full sample and check for seven paths, four main items and three extra copies. Simulate a copy to `Copias`. Include protected items for this artificial exercise only. Review the destination separately and confirm. Expect seven verified items with none pending. See [Start](START.md) for the rest of the workflow.
5. Copies follow topics by default. Protected copies are separated and **unencrypted**. Their topic names require separate approval. Closing the program preserves a persistent catalog, authorized copies, manifests and any incomplete output. Memory-only sessions discard their state at exit and cannot export. Flatpak may keep per-user installation metadata and application directories. Other desktop software is outside the app's control.
6. To uninstall, close the application and use the two uninstall commands above. Remove Base only if no other application needs it. Keep the three dedicated directories and never request deletion of data. The [build guide](BUILD.md) explains how the laboratory packages were produced.
