# Construir desde GitHub / Build from GitHub

[Español](#español) · [English](#english) · [Continuar / Handoff](../CONTINUAR.md)

## Español

Para quien compila la aplicación. Necesitas una máquina o contenedor desechable con **Debian 13 amd64**, sin colecciones ni credenciales, una cuenta sin privilegios, una ruta sin espacios, unos 25 GB libres, los paquetes de [constructor.tsv](../terceros/constructor.tsv), Flatpak 1.16.6, OSTree, Bubblewrap, dbus-daemon y desktop-file-utils. Hacen falta espacios de nombres de usuario. Si están bloqueados, usa otra máquina y conserva las protecciones.

Los pasos A y B usan la red. C y D se hacen sin ella.

## English

For people building the app. Use a disposable **Debian 13 amd64** machine or container with no collections or credentials, an unprivileged account, a path without spaces, about 25 GB free, the packages in [constructor.tsv](../terceros/constructor.tsv), Flatpak 1.16.6, OSTree, Bubblewrap, dbus-daemon and desktop-file-utils. User namespaces are required. If they are blocked, use another machine and keep the protections.

Steps A and B use the network. C and D run offline.

## A · Código y plan / Source and plan

```bash
umask 077
git clone --branch main --single-branch --no-tags https://github.com/CyberDi3go/PenguinFrameSorter.git
cd PenguinFrameSorter
git rev-parse HEAD
git fsck --full --strict
```

```bash
set -euo pipefail
umask 077
mkdir -m 700 build
/usr/bin/python3 -s -B util/insumos.py plan > build/plan.tsv
printf '%s\n' '32ae7525e05498219ebb91b0a04b5b9a8b6a0410b62ba71051d35d38b4b0ea7b  build/plan.tsv' | sha256sum --strict --check
cut -f2,3,4 build/plan.tsv
```

**ES** Son 159 archivos, unos 15 GB. Casi todo son los tres modelos de IA. El resto son paquetes y fuentes de Debian, FFmpeg, OpenCV Zoo y Tesseract.

**EN** 159 files, about 15 GB, mostly the three AI models. The rest are Debian packages and sources, FFmpeg, OpenCV Zoo and Tesseract.

## B · Descarga / Download

**ES** Solo HTTPS y solo los servidores indicados. Hugging Face redirige a su propio servidor de archivos. Cada archivo se comprueba por tamaño y SHA-256. Se puede repetir si se corta. Si una suma falla, detente y no cambies la referencia.

**EN** HTTPS only, listed hosts only. Hugging Face redirects to its own file server. Every file is checked by size and SHA-256. Safe to repeat. If a checksum fails, stop and keep the reference unchanged.

```bash
set -euo pipefail
umask 077
cache=build/insumos
mkdir -p "$cache"
test ! -L build && test ! -L "$cache" || exit 1
parcial=$(mktemp -d "$cache/.pfs-XXXXXXXX")
while IFS=$'\t' read -r sha bytes url alternativa; do
    [[ $sha =~ ^[0-9a-f]{64}$ && $bytes =~ ^[1-9][0-9]{0,9}$ ]] || exit 1
    salida="$cache/$sha"
    test ! -L "$salida"
    if [[ ! -e $salida ]]; then
        for origen in "$url" "$alternativa"; do
            seguir=()
            case "$origen" in
                -) break ;;
                https://huggingface.co/google/siglip2-so400m-patch14-384/resolve/*|https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF/resolve/*|https://huggingface.co/google/gemma-4-12B-it-qat-q4_0-gguf/resolve/*)
                    seguir=(--location --max-redirs 3 --proto-redir '=https') ;;
                https://deb.debian.org/*|https://snapshot.debian.org/file/*|https://ffmpeg.org/releases/*|https://media.githubusercontent.com/media/opencv/*|https://raw.githubusercontent.com/tesseract-ocr/*) ;;
                *) exit 1 ;;
            esac
            tmp=$(mktemp "$parcial/pfs-XXXXXXXX")
            if /usr/bin/curl -q --proto '=https' "${seguir[@]}" --globoff --fail --silent --show-error \
                --max-filesize "$bytes" --connect-timeout 20 --max-time 7200 \
                --output "$tmp" "$origen" &&
                test "$(stat -c %s "$tmp")" = "$bytes" &&
                printf '%s  %s\n' "$sha" "$tmp" | sha256sum --strict --check --status; then
                mv --no-clobber "$tmp" "$salida"
                break
            fi
        done
    fi
    test -f "$salida" && test ! -L "$salida" || { echo "ERROR $sha" >&2; exit 1; }
done < build/plan.tsv
```

## C · Compilar sin red / Offline build

**ES** `preparar` convierte los modelos de Google con [util/pesos.py](../util/pesos.py) y comprueba el resultado. `reconstruir.py` compara las firmas e inventarios, compila y audita. `sellar` fija los archivos y `exportar` crea el `.flatpak`.

**EN** `preparar` converts Google's models with [util/pesos.py](../util/pesos.py) and verifies the output. `reconstruir.py` checks signatures and inventories, compiles and audits. `sellar` seals the files and `exportar` creates the `.flatpak`.

```bash
set -euo pipefail
umask 077
/usr/bin/python3 -s -B util/insumos.py preparar
/usr/bin/python3 -s -B util/insumos.py comprobar
/usr/bin/python3 -s -B util/reconstruir.py --flatpak --procesos 2
/usr/bin/python3 -s -B util/paquetes.py sellar
/usr/bin/python3 -s -B util/paquetes.py cotejar
/usr/bin/python3 -s -B util/paquetes.py exportar
```

```bash
cd build/flatpak/actualizacion/paquetes
sha256sum --strict --check SHA256SUMS
ostree --repo=repositorio rev-parse app/local.pfsorter.PenguinFrameSorter/x86_64/1.0
```

**ES** El identificador OSTree debe ser `1c7907ac25c93f32ea955de7931b4c3f71489549d08a70d40641ac44e897c2bd`. Identifica el contenido del paquete. La suma del archivo `.flatpak` puede variar porque guarda la hora de empaquetado. Si cambias el programa, `util/renovar.py` compara la carga nueva con la anterior y rechaza cambios sin declarar.

**EN** The OSTree ID must be `1c7907ac25c93f32ea955de7931b4c3f71489549d08a70d40641ac44e897c2bd`, which identifies the package content. The checksum of the `.flatpak` file may differ because it records the packaging time. If you change the program, `util/renovar.py` compares the new payload with the previous one and refuses undeclared changes.

## D · Instalar y probar / Install and test

**ES** Requiere una copia de laboratorio de Freedesktop 26.08 preparada aparte en `build/flatpak/plataforma`. Nunca uses un perfil personal.

**EN** Needs a separately prepared lab copy of Freedesktop 26.08 in `build/flatpak/plataforma`. Never use a personal profile.

```bash
/usr/bin/python3 -B -I pruebas/despliegue.py --plataforma
/usr/bin/python3 -s -B util/paquetes.py probar
```

**ES** Después repite con material sintético los recorridos de [EDICION.md](EDICION.md). Las pruebas instrumentadas están en [AGENTS.md](../AGENTS.md#pruebas--tests).

**EN** Then repeat the journeys in [EDICION.md](EDICION.md#english) with synthetic media. Instrumented tests are described in [AGENTS.md](../AGENTS.md#pruebas--tests).
