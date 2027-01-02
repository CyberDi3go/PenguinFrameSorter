# Procedencia y licencias / Provenance and licenses

[Español](#español) · [English](#english) · [Modelos / Models](MODELOS.md) · [Avisos / Advisories](AVISOS.md)

## Español

El código propio es **GPL-3.0-or-later** y se ofrece sin garantía. Cada componente ajeno conserva su licencia, incluida en `licencias/` dentro del paquete y en [NOTICE.md](../NOTICE.md).

| Función | Componente | Origen |
|---|---|---|
| Ejecución | CPython 3.13.5, glibc y libgcc enlazadas en el lanzador, OpenSSL (solo sumas) | Debian 13 |
| Interfaz | Qt 5.15.15, PyQt5 5.15.11, letra Inter 4.1 | Debian 13 |
| Iconos | 27 iconos de [Papirus](../terceros/papirus), versión 20250501 | Papirus Development Team, GPL-3.0 |
| Catálogo | SQLite 3.46.1, libsodium 1.0.18 | Debian 13 |
| IA | NumPy 2.2.4, ONNX Runtime 1.21.0 | Debian 13 |
| Asistente | llama.cpp 1.1.0, solo su motor para el procesador, licencia MIT. Compilado desde el código de Debian sin red | Fuentes de Debian 13 backports |
| Tarjeta gráfica | ggml 1.1.1 con Vulkan, licencia MIT. El controlador Mesa es el de la plataforma de Flatpak | Debian 13 backports |
| Corrector del asistente | Lista de palabras parecidas a las que conoce, calculada con `hunspell-es` 26.8 y `wamerican` 2020.12. Los diccionarios no se incluyen | [Avisos](../licencias/Palabras.txt) |
| Fotos | Pillow 11.1.0, libheif, libde265, dav1d, LibRaw, libjxl | Debian 13 |
| Vídeo | FFmpeg 8.1.4, compilado sin red ni protocolos | ffmpeg.org, firma comprobada |
| Texto y códigos | Tesseract 5.5.0 y ZBar 0.23.93, recompilados | Fuentes de Debian 13 |
| Plataforma compartida | `org.freedesktop.Platform` 26.08, no incluida | Flathub |

**Qué se comprueba**

- **Paquetes de Debian.** Firma de `InRelease` con el llavero oficial y después tamaño y SHA-256 de cada archivo. No se ejecuta ningún guion de instalación.
- **Modelos.** Revisión fija y SHA-256 del archivo oficial, conversión reproducible con [util/pesos.py](../util/pesos.py) cuando hace falta, reparto en partes sin cambiar pesos con [util/partir.py](../util/partir.py) y SHA-256 del resultado en [modelos/manifest.json](../modelos/manifest.json). La aplicación repite esa comprobación al abrir.
- **Iconos.** Archivos sin cambios con sus sumas en `terceros/papirus.sha256`. [util/papirus.py](../util/papirus.py) los convierte en trazos.
- **Paquete final.** [publicacion-2.0.sha256](../terceros/publicacion-2.0.sha256) fija el lanzador y los dos inventarios internos. El [inventario SPDX](../terceros/flatpak-2.0.spdx.json) relaciona 131 elementos.

**Qué no se acredita.** No hay auditoría independiente ni firma de un editor reconocido. Una suma detecta cambios, no identifica al autor. Si distribuyes el programa, revisa las patentes de códecs y la normativa de tu país.

**Logotipo y nombre.** El pingüino se dibujó desde cero para este proyecto y comparte la licencia del código. El proyecto no está afiliado a Google, Alibaba Cloud, Debian, GNOME, Papirus, OpenCV ni a los demás proveedores.

**Material de pruebas.** Solo datos sintéticos e imágenes públicas con licencia abierta, fuera del repositorio y del paquete. Los conjuntos usados para ajustar y examinar los temas están en [MODELOS.md](MODELOS.md#material-de-ajuste-y-de-examen). Las fotos CC0 de los ensayos del buscador se identifican en `terceros/fauna.tsv`.

## English

Our own code is **GPL-3.0-or-later**, offered without warranty. Third-party components keep their licenses, included in the package under `licencias/` and in [NOTICE.md](../NOTICE.md). The table above lists each component and its source.

**What is verified**

- **Debian packages.** The `InRelease` signature against the official keyring, then size and SHA-256 of every file. No package install script ever runs.
- **Models.** Pinned revision and SHA-256 of the official file, reproducible conversion with [util/pesos.py](../util/pesos.py) where needed, splitting into parts with unchanged weights by [util/partir.py](../util/partir.py) and SHA-256 of the output in [modelos/manifest.json](../modelos/manifest.json). The app repeats the check on opening.
- **Icons.** Unmodified files with checksums in `terceros/papirus.sha256`, converted to strokes by [util/papirus.py](../util/papirus.py).
- **Final package.** [publicacion-2.0.sha256](../terceros/publicacion-2.0.sha256) pins the launcher and both internal inventories. The [SPDX inventory](../terceros/flatpak-2.0.spdx.json) lists 131 items.

**What is not claimed.** There is no independent audit or recognized publisher signature. A checksum detects changes but does not identify an author. Check codec patents and local regulations before redistributing.

**Logo and name.** The penguin was drawn from scratch for this project under the code's license. The project is not affiliated with Google, Alibaba Cloud, Debian, GNOME, Papirus, OpenCV or any other supplier.

**Test material.** Only synthetic data and openly licensed public images, kept out of the repository and the package. See [MODELOS.md](MODELOS.md) for the fitting and test sets.
