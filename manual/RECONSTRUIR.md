# Penguin Frame Sorter 1.0 · Desde GitHub / From GitHub

[Español](#español) · [English](#english) · [A](#a) · [B](#b) · [C](#c) · [D](#d) · [Contexto / Handoff](../CONTINUAR.md)

## Español

**Para quien compila la aplicación.** Empieza con un clon limpio de `main`. No uses la etiqueta `v1.0`, que apunta a la primera edición. La rama de instalación de Flatpak es `1.0`. Conserva el identificador de la revisión que realmente uses.

**Entorno.** Usa una máquina desechable Debian 13 amd64 sin colecciones ni credenciales. Necesitas una cuenta sin privilegios, una ruta sencilla sin espacios, Bash, Git, curl, el [constructor de referencia](../terceros/constructor.tsv), el llavero oficial de Debian, Flatpak 1.16.6, OSTree, Bubblewrap, dbus-daemon y desktop-file-utils. `librsvg2-common` es imprescindible para exportar el icono y `libjsoncpp26` para el CMake fijado. Clona con `umask 077`. Reserva varios GiB libres. Consulta los [requisitos detallados](COMPILAR.md#entorno-del-constructor). El empaquetado usa espacios de nombres de usuario incluso dentro de un contenedor. Si el entorno los bloquea, cambia a una máquina de laboratorio compatible. Mantén las protecciones. La máquina de compilación y el equipo que instala la aplicación pueden usar distribuciones diferentes.

**A y B usan la red** solo para obtener el código y los archivos públicos del constructor. Revisa antes el repositorio y las direcciones. El comando de preparación en Python trabaja solo con archivos locales. El programa instalado no incluye este proceso ni descarga modelos. Si ya tienes la caché verificada, copia el directorio `build/insumos` en el clon nuevo y pasa a C.

**C y D se hacen sin red.** El resultado de C es un único archivo `PenguinFrameSorter-1.0.1-x86_64.flatpak` con los modelos incorporados. D requiere además una copia de laboratorio de Freedesktop 26.08. Es una dependencia compartida del gestor. Al instalar en otro equipo, Flatpak puede solicitar la plataforma si falta. Sin D, informa de que falta probar la instalación.

## English

**For application builders.** Start with a clean checkout of `main`. Avoid the `v1.0` tag, which points to the first edition. The Flatpak installation branch is `1.0`. Record the revision you actually build.

**Environment.** Use disposable Debian 13 amd64 with no collections or credentials, an unprivileged user, a simple path without spaces, Bash, Git, curl, the [reference toolchain](../terceros/constructor.tsv), the official Debian keyring, Flatpak 1.16.6, OSTree, Bubblewrap, dbus-daemon and desktop-file-utils. `librsvg2-common` is required to export the icon and `libjsoncpp26` by the pinned CMake. Clone with `umask 077`. Allow several GiB of free space. See the [builder requirements](BUILD.md). Packaging needs user namespaces even in a container. If blocked, use a compatible test machine and preserve the safeguards. The build host and the installation target can use different distributions.

**A and B use the network** only to retrieve public sources and build inputs. Review the repository and addresses first. The Python staging tool is offline. The installed application contains no staging code or model downloader. If you have the verified cache, copy `build/insumos` into the fresh checkout and skip to C.

**Run C and D offline.** C produces a single `PenguinFrameSorter-1.0.1-x86_64.flatpak` with embedded models. D also requires a laboratory copy of Freedesktop 26.08. The platform is a shared dependency. On another machine Flatpak may request it if it is missing. Without D, report the installation test as pending.

## A

**ES** Obtén el código, registra la revisión y revisa los documentos y el plan antes de descargar nada más. Si ya tienes el clon, empieza en su raíz.

**EN** Get the code, record the revision and inspect the documents and plan before downloading anything else. If already cloned, start at the repository root.

```bash
umask 077
git clone --branch main --single-branch --no-tags https://github.com/CyberDi3go/PenguinFrameSorter.git
cd PenguinFrameSorter
git status --short --branch
git rev-parse HEAD
git fsck --full --strict
```

[CONTINUAR.md](../CONTINUAR.md) · [AGENTS.md](../AGENTS.md) · [Código / Source](../util/insumos.py) · [Inventario / Inventory](../terceros/insumos-1.0.tsv)

```bash
set -euo pipefail
umask 077
mkdir -m 700 build
/usr/bin/python3 -s -B util/insumos.py plan > build/plan.tsv
printf '%s\n' 'e2acebddba4d2c1e15e683c04d0fadb9eb110e8f7feddc485e7ddcfafe04cfce  build/plan.tsv' | sha256sum --strict --check
wc -l build/plan.tsv
cut -f3,4 build/plan.tsv
```

**ES** Revisa las 160 filas con 572.413.724 bytes en total. Son nueve índices y documentos firmados, 137 paquetes de [Debian](../terceros/kit.tsv), siete [archivos fuente](../terceros/fuentes-kit.tsv) para Tesseract y ZBar, el código de FFmpeg y seis [archivos de modelos y vocabulario](../modelos/manifest.json). El identificador de Snapshot localiza el archivo histórico. La integridad se comprueba con SHA-256 y durante la reconstrucción se cotejan los índices firmados. Para una edición nueva revisa [avisos de seguridad](AVISOS.md) e índices recientes por separado.

**EN** Check 160 rows totaling 572,413,724 bytes. They cover nine index and signed release files, 137 [Debian packages](../terceros/kit.tsv), seven [source files](../terceros/fuentes-kit.tsv) for Tesseract and ZBar, FFmpeg source and six [model and vocabulary inputs](../modelos/manifest.json). Snapshot IDs locate historical files. SHA-256 verifies content and the rebuild separately checks signed indices. Review [security advisories](AVISOS.md) and fresh indices separately for any new release.

## B

**ES** En el mismo clon privado de laboratorio, ejecuta este bloque de Bash una vez. Puedes repetirlo si la transferencia se corta. Solo admite HTTPS en los servidores indicados, sin redirecciones. Si falta un archivo o falla una suma, detente. Conserva los valores de referencia.

**EN** Run this Bash block in the same private lab checkout. Retry it if interrupted. It only accepts HTTPS on the listed hosts, with no redirects. Stop on a missing file or failed checksum. Preserve the reference values.

```bash
set -euo pipefail
umask 077
cache=build/insumos
mkdir -p "$cache"
test ! -L build && test ! -L "$cache" || exit 1
parcial=$(mktemp -d "$cache/.pfs-XXXXXXXX")
while IFS=$'\t' read -r sha bytes url alternativa; do
    [[ $sha =~ ^[0-9a-f]{64}$ && $bytes =~ ^[1-9][0-9]{0,8}$ ]] || exit 1
    salida="$cache/$sha"
    test ! -L "$salida"
    if [[ ! -e $salida ]]; then
        for origen in "$url" "$alternativa"; do
            case "$origen" in
                -) break ;;
                https://deb.debian.org/*|https://snapshot.debian.org/file/*|https://ffmpeg.org/releases/*|https://openaipublic.azureedge.net/clip/*|https://media.githubusercontent.com/media/opencv/*|https://raw.githubusercontent.com/tesseract-ocr/*) ;;
                *) exit 1 ;;
            esac
            tmp=$(mktemp "$parcial/pfs-XXXXXXXX")
            if /usr/bin/curl -q --proto '=https' --globoff --fail --silent --show-error \
                --max-filesize "$bytes" --connect-timeout 20 --max-time 1200 \
                --output "$tmp" "$origen" &&
                test "$(stat -c %s "$tmp")" = "$bytes" &&
                printf '%s  %s\n' "$sha" "$tmp" | sha256sum --strict --check --status; then
                mv --no-clobber "$tmp" "$salida"
                break
            fi
        done
    fi
    test -f "$salida" && test ! -L "$salida" || { echo "ERROR $sha" >&2; exit 1; }
    printf '%s  %s\n' "$sha" "$salida" | sha256sum --strict --check
done < build/plan.tsv
```

## C

**ES** Desconecta el constructor de la red. Trabaja desde la raíz del clon. `preparar` revisa toda la caché antes de crear los archivos de entrada. Solo lee los 305 bloques numéricos de los pesos de CLIP ya verificados. No cargues objetos de PyTorch ni de pickle. `reconstruir.py` comprueba las firmas e inventarios, compila el código y audita la aplicación. Usa `sellar` sobre esa carga. El paso `preparar` de `paquetes.py` pertenece a un flujo distinto.

**EN** Disconnect the builder from the network and work at the checkout root. `preparar` checks the entire cache before staging inputs. It reads only the 305 numeric blocks from the verified CLIP weights. Never load PyTorch or pickle objects. `reconstruir.py` checks signatures and manifests, builds the code and audits the application. Use `sellar` on that payload. The `preparar` operation in `paquetes.py` belongs to a different workflow.

```bash
set -euo pipefail
umask 077
/usr/bin/python3 -s -B util/insumos.py preparar
/usr/bin/python3 -s -B util/insumos.py comprobar
/usr/bin/python3 -s -B util/reconstruir.py --flatpak --procesos 2
/usr/bin/python3 -s -B util/paquetes.py sellar
/usr/bin/python3 -s -B util/paquetes.py cotejar
/usr/bin/python3 -s -B util/paquetes.py exportar
(
    cd build/flatpak/actualizacion/paquetes
    sha256sum --strict --check SHA256SUMS
    ostree --repo=repositorio rev-parse app/local.pfsorter.PenguinFrameSorter/x86_64/1.0 |
        grep -Fx 1d9cf469248fb12d177846df972198e308c68b029e374f5b7746d1be9738e473
    sha256sum PenguinFrameSorter-1.0.1-x86_64.flatpak
)
```

**ES** La salida está en `build/flatpak/actualizacion/paquetes/`. El archivo publicado usa el empaquetador de Debian sin modificar, que comprime con XZ. Su suma está en la [referencia publicada](../terceros/flatpak-1.0.sha256). El contenedor registra la hora del empaquetado, así que una repetición puede tener otra suma externa. Exige coincidencia del identificador OSTree anterior, del [inventario interno](../terceros/publicacion-1.0.sha256) y de las comprobaciones de instalación. Calcula la suma del archivo que entregues. El archivo carece de firma de editor. Si cambias el programa, usa `util/renovar.py` para comparar la carga con la anterior antes de renovar huellas. Consulta el [registro de la edición](EDICION.md).

**EN** Output is under `build/flatpak/actualizacion/paquetes/`. The published file uses Debian’s unmodified packager, which compresses with XZ. Its checksum is in the [recorded reference](../terceros/flatpak-1.0.sha256). The container records the packaging time, so a repeated build can have a different outer checksum. Require the OSTree ID above, [internal hashes](../terceros/publicacion-1.0.sha256) and installation checks to match. Calculate the checksum of the file actually delivered. The bundle lacks a publisher signature. If you change the program, use `util/renovar.py` to compare the payload with the previous one before renewing hashes. See the [edition record](EDICION.md#english).

## D

**ES** Usa el [perfil de pruebas de Freedesktop](COMPILAR.md#entorno-verificado-para-la-prueba-de-instalación) obtenido por separado. Prepara la copia y la marca del laboratorio y ejecuta una sola vez estas órdenes. Si el constructor ya hizo `probar` al seguir esa guía, conserva el resultado. No uses un perfil personal ni concedas acceso general al equipo.

**EN** Use the separately provisioned [Freedesktop lab profile](BUILD.md#verified-runtime-for-the-installation-test). Prepare the lab copy and marker and run these commands once. If you already ran `probar` while following that guide, retain that result. Keep personal profiles and broad filesystem grants out of this check.

```bash
set -euo pipefail
umask 077
/usr/bin/python3 -B -I pruebas/despliegue.py --plataforma
/usr/bin/python3 -s -B util/paquetes.py probar
```

**ES** Registra el commit de Git, el SHA-256 del archivo, la revisión de OSTree, los controles superados y los pendientes. Repite con material sintético la búsqueda, las exclusiones, el informe voluntario y la exportación a un destino vacío. Revisa la [guía de uso](USO.md) y el [alcance de las pruebas](EDICION.md). Entrega únicamente el archivo solicitado. No publiques registros, cachés ni claves. Conserva [licencias y obligaciones de distribución](../NOTICE.md).

**EN** Record the Git commit, actual file SHA-256, OSTree commit, checks passed and pending checks. With synthetic media, repeat search, exclusions, optional reporting and export to an empty destination. Read the [user guide](USO.md#english) and [test scope](EDICION.md#english). Return only the requested file. Keep logs, caches and keys private. Preserve [licenses and distribution obligations](../NOTICE.md).
