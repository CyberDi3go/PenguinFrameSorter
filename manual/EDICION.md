# Penguin Frame Sorter 1.0 · Linux x86_64

[Español](#español) · [English](#english) · [CyberDi3go](https://github.com/CyberDi3go/PenguinFrameSorter)

## Español

### Identidad y alcance

- [Uso y requisitos](USO.md) · [Suma SHA-256 del archivo](../terceros/flatpak-1.0.sha256) · [Inventario SPDX](../terceros/flatpak-1.0.spdx.json) · [Huellas internas](../terceros/publicacion-1.0.sha256).
- Aplicación `local.pfsorter.PenguinFrameSorter`, rama `1.0`. Revisión OSTree `10a08f14d0efdcd471fe59697a0ac2ab4235f2c9bdbb2875d32d92e872ac3065`. La revisión identifica el contenido instalado. La suma del archivo identifica además su representación comprimida.
- El instalador para Linux reúne el programa, los modelos, los lectores, la guía y las licencias. La plataforma Freedesktop 26.08 es una dependencia compartida de Flatpak. Se necesita para ejecutar esta edición. El programa utiliza CPU y no descarga modelos.
- El origen se debe conceder con `:ro`. Para buscar basta esa carpeta. Para organizar hacen falta dos áreas de escritura privadas y separadas. Un catálogo existente y las carpetas exportadas contienen información personal. Las exclusiones del programa filtran el recorrido dentro del origen. No son permisos del núcleo para subcarpetas individuales. Para separar datos sensibles con el límite más estricto, colócalos fuera de todo el árbol concedido.

### Comprobaciones de esta edición

Pruebas con archivos generados, códigos de salida y verificadores externos. No se usaron colecciones privadas. No extrapoles un ensayo pequeño a todas las combinaciones de archivos, discos, controladores o escritorios.

| Comprobación | Resultado observado |
|---|---|
| Permisos | 14 perfiles admitidos y 105 rechazados antes del acceso en `pruebas/contexto_flatpak.py`. Red, escritura en el origen y acceso adicional denegados en el invitado. |
| Preparación | Fallos simulados de CLIP, OCR y detección de caras impidieron empezar el inventario. Se rechazaron enlaces físicos, espacios de salida ocupados por archivos ajenos y permisos inseguros. |
| Integridad | En el ensayo instrumentado, 7 de 7 copias verificadas por un lector independiente. Coincidieron tamaños, SHA-256, tiempos de acceso y modificación en nanosegundos y los atributos extendidos probados. Se comprobaron los originales y se ejercitaron cancelación, cortes y reanudación. |
| Exclusiones | Ningún evento de apertura, lectura o cambio en las carpetas vigiladas del ensayo. Los cambios de inventario se detectaron en el control final. |
| Formatos | De 53 entradas, se exportaron y cotejaron 41 medios y 5 archivos asociados. Hubo 3 medios sin análisis y 8 incidencias registradas. El documento de control quedó sin abrir. |
| Instalación | Archivo instalado sin red en un perfil de prueba limpio con Flatpak de Debian. Coincidieron la revisión OSTree, los permisos, la plataforma y el contenido de la aplicación. |
| Aplicación instalada | Simulación sin escritura. 7 de 7 copias verificadas, 4 principales y 3 repetidas. Cero rutas en carpetas de fallo de análisis, origen intacto y salida 0. Solo se observaron comunicaciones locales con la pantalla, sin archivos adicionales de la aplicación en los temporales inspeccionados. |
| Privacidad | Tras agotarse el tiempo en una ejecución bajo carga, la repetición instrumentada del OCR completó las siete situaciones con cero coincidencias persistentes de las frases de control. El diario del sistema queda fuera de este control. |

El ensayo de instalación compara el contenido y los metadatos de los 949 archivos de la aplicación con el árbol auditado. La prueba gráfica usa esa misma revisión instalada directamente desde el repositorio local en una máquina virtual Linux 6.12.123, Landlock ABI 6, Flatpak 1.16.6 y Freedesktop 26.08. Es una prueba independiente de la instalación del archivo. Los ensayos de fallos usan una compilación instrumentada aparte, sin distribución al usuario.

### Limitación de la búsqueda instalada

La primera consulta sobre el origen de solo lectura con dos exclusiones mostró siete tarjetas protegidas. Al cambiar de tema, el verificador de la máquina virtual agotó 600 segundos sin confirmar a la vez las siete tarjetas y el indicador de fin. El recorrido terminó antes de sus comprobaciones posteriores al cierre. La causa queda pendiente de diagnóstico. No se puede concluir si falló la detección visual del ensayo o la aplicación.

Por separado, `pruebas/gui.py --buscar` en el laboratorio instrumentado completó el cambio de tema, dos vídeos y una nueva consulta tras ampliar las exclusiones, con salida 0 y los tres directorios intactos. En `pruebas/privacidad_busqueda.py`, la consulta no dejó las frases de control en las escrituras vigiladas y no se observaron sockets de red ni accesos a exclusiones. Si una búsqueda deja de actualizarse, comienza otra sesión en solo lectura y vuelve a comprobar las exclusiones. La organización por copias se verificó en un recorrido independiente.

### Cómo reconstruir

El árbol de GitHub contiene el código y los manifiestos. La preparación sin red requiere el kit de fuentes con las entradas verificadas de Debian y FFmpeg y una carpeta de modelos cuyas sumas coincidan con el inventario. Usa un entorno desechable de Debian 13 amd64, Python 3.13 del sistema y una cuenta sin privilegios. Consulta [herramientas y procedencia](COMPILAR.md#entorno-del-constructor) y [plataforma de ensayo](COMPILAR.md#entorno-verificado-para-la-prueba-de-instalación). Usa el árbol recién extraído, sin resultados previos, en una ruta sencilla. En este ejemplo los modelos están junto al árbol.

```sh
umask 077
/usr/bin/python3 -B util/reconstruir.py --flatpak --modelos ../modelos --procesos 2
/usr/bin/python3 -B util/paquetes.py sellar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
(cd build/flatpak/estable/paquetes && sha256sum --strict --check SHA256SUMS)
/usr/bin/python3 -B util/paquetes.py probar
```

La salida está en `build/flatpak/estable/paquetes`. `probar` usa un perfil desechable y la plataforma verificada. La compilación de referencia fija la fecha de exportación. El archivo indicado en la suma utiliza partes internas de tipo 0, sin compresión. Para obtener esa representación se usó `flatpak build-bundle` 1.16.6 con una compilación aislada de libostree 2025.2. El SHA-256 del archivo fuente de libostree se cotejó con el índice de Debian firmado, `f244a408c909998a778e127fcc22c1b502b4d013f15f26948f47cc72ffe2eef4`. La única modificación en el código de la herramienta afecta a la serialización de `finish_part` en `src/libostree/ostree-repo-static-delta-compilation.c`. Los bytes de `delta_part_content` se guardan directamente con identificador 0 y se calculan las sumas habituales. Véase el fragmento de construcción al final. El empaquetador predeterminado emplea XZ y genera otra suma externa. Compara entonces la revisión y las sumas instaladas. La instalación de prueba utiliza las herramientas de Debian sin modificaciones. La biblioteca de construcción queda fuera de la aplicación. Las operaciones de construcción no forman parte del programa instalado.

### Límites y decisiones pendientes

- Verifica la firma o la procedencia de cada entrada. El archivo de aplicación carece de firma de editor. Una suma solo permite cotejar bytes con una referencia que ya consideres auténtica.
- [Avisos de dependencias](AVISOS.md) y [segundo cotejo de Debian](RESULTADOS.md#segundo-cotejo-de-seguridad-del-31-de-diciembre). El recuento por familias de paquetes requiere determinar la aplicabilidad de cada aviso al componente distribuido. Esta edición no acredita ausencia de vulnerabilidades. Usa medios locales de confianza y un escritorio privado. X11 comparte recursos con otras aplicaciones de la sesión.
- Prueba en tu propio equipo con una carpeta pequeña y respaldada. Un destino con otra resolución temporal o sin atributos extendidos puede generar avisos aunque los bytes coincidan. Revisa cada resultado. Nunca descartes originales basándote en una clasificación o en un contador.
- Los [informes A–K](RESULTADOS.md) y [estado de desarrollo](ESTADO.md) son históricos. Los números de precisión corresponden a sus conjuntos de ensayo. No se ha certificado GNOME físico, cada variante de Arch o Debian, el funcionamiento de Windows ni una colección concreta. La edición experimental anterior sigue identificada como `1.0-dev`.

## English

### Identity and scope

- [Usage and requirements](USO.md#english) · [Bundle SHA-256](../terceros/flatpak-1.0.sha256) · [SPDX inventory](../terceros/flatpak-1.0.spdx.json) · [Internal checksums](../terceros/publicacion-1.0.sha256).
- Application `local.pfsorter.PenguinFrameSorter` on branch `1.0`. OSTree commit `10a08f14d0efdcd471fe59697a0ac2ab4235f2c9bdbb2875d32d92e872ac3065`. The commit identifies installed content. The bundle checksum also covers its compressed representation.
- The Linux application includes the program, models, readers, guide and licenses. The shared Freedesktop 26.08 Flatpak runtime is required. The program runs on the CPU and never downloads models.
- Grant the source with `:ro`. This single folder is sufficient for search. Organizing also requires two private and separate writable areas. Existing catalogs and exported directories contain private information. Exclusions filter traversal within the source and operate at the application level. For kernel-level separation keep sensitive folders outside the entire granted tree.

### Checks for this edition

The checks used generated files, exit codes and independent readers. No personal collections were used. A small fixture cannot cover every combination of files, storage devices, drivers or desktops.

| Check | Observation |
|---|---|
| Permissions | 14 accepted profiles and 105 denials before access in `pruebas/contexto_flatpak.py`. Network access, writable source and an extra directory were rejected in the guest. |
| Startup | Simulated CLIP, OCR and face detection failures blocked inventory. Hard links, unrelated files in workspaces and unsafe permissions were rejected. |
| Integrity | An independent reader verified 7 of 7 copies in the instrumented run. Sizes, SHA-256, nanosecond access and modification times and the tested extended attributes matched. Original files, cancellation, interruption and resumption were checked. |
| Exclusions | No open, read or change events in watched excluded directories. Inventory changes were detected at final review. |
| Formats | The 53-entry fixture produced 41 media and 5 associated files, exported and independently checked. 3 media items lacked analysis and 8 issues were recorded. The control document stayed unopened. |
| Installation | The bundle was installed offline in a fresh test profile with Debian Flatpak. The OSTree commit, permissions, runtime and application content matched. |
| Installed application | The dry run did not write files. All 7 copies were verified, with 4 primary files and 3 duplicates. No paths in analysis failure folders, unchanged source and exit code 0. Only local display connections were observed, with no additional application files in the checked temporary directories. |
| Privacy | After an initial timeout under load, the instrumented OCR rerun completed all seven cases with zero persisted matches for the control phrases. This check excludes the system journal. |

The installation check compares the 949 application files and their metadata with the audited tree. The GUI test uses that same commit installed directly from the local repository in a Linux 6.12.123 virtual machine with Landlock ABI 6, Flatpak 1.16.6 and Freedesktop 26.08. This is separate from the bundle installation test. Fault injection uses an instrumented build that is kept out of the application.

### Installed search limitation

The first query on the read-only source with two exclusions displayed seven masked cards. When switching topics the virtual machine checker waited 600 seconds without confirming both seven cards and the completion indicator. That run ended before its post-exit checks. The cause is unresolved. The evidence cannot distinguish between a visual test detection issue and an application issue.

Separately, `pruebas/gui.py --buscar` in the instrumented laboratory completed a topic change, two videos and a new query after expanding exclusions, with exit code 0 and all three directories intact. In `pruebas/privacidad_busqueda.py` the query left no control phrases in monitored writes. The checker observed no network sockets or accesses to exclusions. If results stop refreshing, start a new read-only session and review exclusions again. The copy workflow was verified separately.

### Rebuild

The GitHub tree includes code and manifests. Offline preparation requires the source kit with verified Debian and FFmpeg inputs and a model directory matching the inventory. Use disposable Debian 13 amd64, system Python 3.13 and an unprivileged user. See [builder requirements](BUILD.md) and [test platform](BUILD.md#verified-runtime-for-the-installation-test). Use a fresh extraction with a simple path. In this example the models are next to the source directory.

```sh
umask 077
/usr/bin/python3 -B util/reconstruir.py --flatpak --modelos ../modelos --procesos 2
/usr/bin/python3 -B util/paquetes.py sellar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
(cd build/flatpak/estable/paquetes && sha256sum --strict --check SHA256SUMS)
/usr/bin/python3 -B util/paquetes.py probar
```

Outputs go to `build/flatpak/estable/paquetes`. The `probar` subcommand uses a disposable profile and a verified runtime. The reference build fixes the export date. The checksummed file uses standard uncompressed inline parts of type 0. To obtain this representation, `flatpak build-bundle` 1.16.6 used an isolated build of libostree 2025.2. The libostree source archive SHA-256 verified against the signed Debian index was `f244a408c909998a778e127fcc22c1b502b4d013f15f26948f47cc72ffe2eef4`. The only tool source change affects serialization in `finish_part` in `src/libostree/ostree-repo-static-delta-compilation.c`. The bytes of `delta_part_content` are stored directly with identifier 0 and checksummed as usual. See the build snippet below. The default packager uses XZ and produces a different bundle checksum. Compare the commit and installed file checksums in that case. The installation test uses unmodified Debian tools. The build library stays outside the application. The installed application does not run build operations.

### Limitations and remaining work

- Check the signature or provenance of every input. The application bundle has no publisher signature. A checksum only compares bytes against a reference you already trust.
- Review [dependency notices](AVISOS.md) and [Debian checks](RESULTS.md). Package-family counts require a separate applicability decision for the shipped component. This edition has no independent security certification. Use trusted local media and a private desktop. X11 shares resources with other applications in the session.
- First try a small backed-up folder on your own system. A destination with different timestamp precision or missing extended attributes can produce warnings even when bytes match. Review every result. Never discard an original based on a classification or counter.
- The [A–K reports](RESULTS.md) and [development status](STATUS.md) are historical. Accuracy measurements refer to their individual fixtures. Physical GNOME desktops, all Arch and Debian variants, Windows and individual collections remain unverified. Earlier experimental builds remain identified as `1.0-dev`.

## Empaquetado sin compresión / Uncompressed packaging

**ES** Solo en la copia desechable del constructor de libostree 2025.2. El siguiente bloque sustituye desde el comentario `Hardcode xz for now` hasta antes de `if (!glnx_open_tmpfile_linkable_at`. Omite las cuatro variables locales ya sin uso, `part_payload_in`, `part_payload_out`, `part_payload_compressor` y `compressor`. Compila `libostree-1.la` para el proceso de construcción aislado. No sustituyas la biblioteca del equipo.

**EN** Only in the disposable libostree 2025.2 builder. The following block replaces the section starting at the `Hardcode xz for now` comment and ending just before `if (!glnx_open_tmpfile_linkable_at`. Omit the four unused local variables `part_payload_in`, `part_payload_out`, `part_payload_compressor` and `compressor`. Build `libostree-1.la` for the isolated packaging process. Leave host libraries untouched.

```c
  compression_type_char = 0;
  {
    g_autoptr (GBytes) payload = g_variant_get_data_as_bytes (delta_part_content);
    delta_part = g_variant_ref_sink (
        g_variant_new ("(y@ay)", compression_type_char, ot_gvariant_new_ay_bytes (payload)));
  }
  g_clear_pointer (&delta_part_content, g_variant_unref);
```
