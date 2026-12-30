# Offline build and packaging · Penguin Frame Sorter 1.0-dev

[Español](COMPILAR.md) · [Independent checks](VERIFY.md) · [Provenance](PROVENANCE.md) · [Status](STATUS.md) · [Testing](RESULTS.md)

**Builder instructions only.** Use a disposable, offline Debian 13 amd64 environment. Review the inputs before executing any code. All tests use generated files or separately verified public examples. Never point a test, a tool or a debugger at personal media, a working catalog or an existing export.

## Which files you need

| Input | Purpose |
|---|---|
| `PenguinFrameSorter-1.0-dev-revision.tar.zst` | Text-only review tree, no execution bits |
| `PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst` | Portable reference, including its `modelos` directory |
| `PenguinFrameSorter-1.0-dev-fuentes.tar.zst` | Full project kit, tools, evidence, pins, authenticated package inputs and build sources |
| `PenguinFrameSorter-1.0-dev-terceros.tar.zst` | Corresponding sources of packaged third-party components, for audit and further rebuilding |
| `PenguinFrameSorter-1.0-dev.spdx.json` | Machine-readable inventory, also in `terceros/inventario.spdx.json` |
| `Muestra-PenguinFrameSorter.tar.zst` | Two disposable collections with their own checklist |
| `SHA256SUMS` | Transport checksums. Compare with a separately trusted reference |

A Git checkout contains project source, tests and manifests. Large upstream inputs, models and compiled packages are intentionally absent. A checkout alone is insufficient for the following offline build. In a source kit, `build/debian/debs` must already be populated. No build step below fetches missing files. Inspect [the source map](../CONTINUAR.md#continue-development) and [the trust boundaries](PROVENANCE.md) first.

Use a new private workspace with an ordinary unprivileged user, ample free space and no network or synchronized folders. Keep the **build tree** in a plain path without spaces, shell punctuation or exotic separators. The **portable program** is specifically tested from a path with spaces. Never change host-wide policy for a test.

The reference toolchain includes GCC and G++ 14, GNU Make 4.4.1, binutils 2.44, system Python 3.13, NumPy, Pillow and the development tools pinned in `terceros/constructor.tsv`. Use the distribution packages whose versions are recorded there. Keep Python assertions enabled. Use a clean environment with no injected libraries, package paths, compiler wrappers or build flags. Separate builder tools from end-user dependencies. See [runtime requirements](START.md).

## 1. Validate the delivery and rebuild the portable reference

Follow [the pre-execution checklist](VERIFY.md) first. Review archive paths, types, permissions, hashes and expected root names before extraction. Begin in a fresh directory containing the verified archives. If any verification fails, stop and investigate before continuing.

```sh
umask 077
tar -xf PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst
tar -xf PenguinFrameSorter-1.0-dev-fuentes.tar.zst
tar -xf PenguinFrameSorter-1.0-dev-terceros.tar.zst
(cd "PenguinFrameSorter 1.0-dev" && sha256sum --check --quiet --strict SHA256SUMS)
(cd PenguinFrameSorter && sha256sum --check --quiet --strict SHA256SUMS)
(cd Fuentes-PenguinFrameSorter && sha256sum --check --quiet --strict SHA256SUMS)
cd PenguinFrameSorter
/usr/bin/python3 -B util/inventario.py
/usr/bin/python3 -B util/auditar.py "../PenguinFrameSorter 1.0-dev"
/usr/bin/python3 -B util/reconstruir.py --modelos "../PenguinFrameSorter 1.0-dev/modelos" --procesos 2
/usr/bin/python3 -B util/auditar.py "dist/PenguinFrameSorter 1.0-dev"
/usr/bin/python3 -B util/fuentes.py terceros/kit.tsv build/cotejo.tsv --carpeta ../Fuentes-PenguinFrameSorter --comprobar
cmp terceros/fuentes-kit.tsv build/cotejo.tsv
```

`util/reconstruir.py` refuses root, an existing destination, an existing extracted dependency tree or the wrong Python version. It checks model data, uses package indexes and authenticated inputs, compiles the native modules, derives text anchors and builds the distribution. `util/auditar.py` reads inventories, sources, executable permissions and ELF metadata without launching the program. The independent reference is `terceros/publicacion.sha256`. The [byte comparison](VERIFY.md) also checks the compressed portable archive.

Toolchain versions, linked libraries, CPU arithmetic and locale can affect the build. Preserve the external pins while checking a reproduction. For an intentional change, review differences in a separate tree and repeat the evidence checks before approving new pins. Updating reference digests from an unchecked build defeats their purpose.

## 2. Make both offline Flatpak bundles

Continue in the same freshly rebuilt tree without the lab flag. The builder also needs the official Flatpak command, Bubblewrap, `desktop-file-validate` and `dbus-daemon`. The reference builder used Flatpak 1.16.6. No remote or SDK download is configured. See [installation and permissions](FLATPAK.md#english) for the actual desktop requirements.

```sh
/usr/bin/python3 -B util/paquetes.py preparar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
/usr/bin/python3 -B util/paquetes.py probar
(cd build/flatpak/paquetes && sha256sum --check --strict SHA256SUMS)
```

| Stage | Output and checks |
|---|---|
| `preparar` | Stages a minimal runtime with nine libc6 objects, its inventory and licenses. Builds the application with the Flatpak launcher, Landlock controls and desktop entry. Validates the desktop file and exports only the declared permissions |
| `cotejar` | Checks runtime and both copies of the desktop entry and icon against `terceros/base-flatpak.sha256` and `terceros/menu-flatpak.sha256`. Audits the binary tree against `terceros/publicacion-flatpak.sha256` |
| `exportar` | Repeats the audit. Produces a local OSTree repository, both bundles and their transport hashes in `build/flatpak/paquetes` |
| `probar` | Rechecks the transport hashes. Deploys both files to a disposable profile. `pruebas/despliegue.py` checks installed metadata, execution permissions and file data independently. It never starts the app |

`todo` runs the complete sequence including the audit. Generated stages reject pre-existing output directories. Each Flatpak command group is contained by Bubblewrap with private namespaces, an isolated bus and temporary settings. Only the stage output is mounted writable. It never mounts the builder's home or real Flatpak profile. The test deployment in `build/flatpak/verificacion` remains available for examination and guest testing.

The two files are `PenguinFrameSorter-Base-1.0-dev-x86_64.flatpak` and `PenguinFrameSorter-1.0-dev-x86_64.flatpak`. Both are required. OSTree export times are pinned. The Flatpak container also records its own creation time. Three builds of the base produced the same OSTree ID and differed only within that time field. Verify the precise delivery with its own file hashes. Compare deployed contents and metadata when assessing independent builds. Never patch timestamps inside the bundle.

## 3. Run the developer tests

Keep the directory name `PenguinFrameSorter`. The instrumented build can use a software graphics adapter and synthetic probes. It must remain separate from any distributable. Use only a disposable builder with user namespaces, private mount, network and PID namespaces, adequate tmpfs and the test tools listed in the [full builder notes](COMPILAR.md). Run each group separately on resource-constrained systems.

```sh
make build/vulkan-qa.so
/usr/bin/python3 -B util/portable.py --laboratorio build/Ensayo
/usr/bin/python3 -B pruebas/estatico.py
/usr/bin/python3 -B pruebas/serie.py basicas
/usr/bin/python3 -B pruebas/serie.py privacidad
/usr/bin/python3 -B pruebas/serie.py interfaz ingles etiquetas
/usr/bin/python3 -B pruebas/serie.py contenidos pantallas variantes
/usr/bin/python3 -B pruebas/serie.py flatpak
/usr/bin/python3 -B pruebas/serie.py vulkan
```

`pruebas/serie.py` creates a new results directory below `build`. A missing input, denied kernel feature, timeout, failure or interrupted run never counts as success. Do not copy raw diagnostic output into public records. Redact personal paths and never publish pixels, transcripts, query strings, biometric data or catalogs.

| Additional suite | Scope and dependencies |
|---|---|
| `busqueda` | RAM-only search, exclusions, transient phrases and both interfaces. Requires the controlled public image inputs for the reader test |
| `recuperacion` | Held-out retrieval, best-frame checks on synthetic clips, devices, software and games. Some controls are shared |
| `monitores` | Classifier results for photographed displays and other devices. One development group and a separate evaluation group |
| `fauna`, `programas`, `clips` | Classifier results, review candidates and authorized jumps. Preserve the development and hold-out boundaries |
| `escenas`, `aves` | Small independent visual sets. The provenance files list input identifiers. No photos are shipped in Git |
| `camaras`, `movimiento` | Additional camera fixtures, full RAW and historical AVI. Require the exact external archives identified by the manifests |
| `escala`, `ficheros`, `grande`, `mixto` | Distinct stress tests with different input counts, file layouts and workloads. Allow substantial space and time. Never interpret simulated timing as actual media throughput |
| `paquetes`, `wayland` | Minimal Arch userspace and synthetic Xorg or Xwayland. Requires the separately verified Arch environment |
| `git` | Disposable repository controls without contacting a remote |

For a sealed guest, use the additional verified Arch packages, QEMU, SeaBIOS and filesystem inputs listed in [the provenance map](PROVENANCE.md). The [guest command sequences](COMPILAR.md#pruebas-externas-con-arch) cover different time precision, missing weights, cut power and cross-volume tests. Guests run without host disks, shared folders, clipboard or a network adapter. CPU emulation can cause vision timeouts. Any instruction-clock run tests functionality only and cannot measure elapsed performance. The [Windows experiments](../plataformas/windows/README.md) remain source-only.

Run `/usr/bin/python3 -B pruebas/informe.py` to check consistency of the evidence provided with this kit. This command checks existing records. For new evidence, rerun the relevant workloads and review the results separately.

### External benchmark inputs

Building the app does not require these optional test images. The runners accept verified local files only. Keep the manifests intact if an input is unavailable and mark the corresponding test as pending. Do not use a private collection.

- `terceros/fauna.tsv` records taxonomic orders, IDs and SHA-256. Place the exact JPEGs under `build/aves-banco/<sha256>.jpg`. For `terceros/aves.tsv` use `build/aves/<sha256>.jpg`.
- `terceros/equipos-fotos.tsv` records Wikimedia Commons page IDs. Verify the licence and original at `https://commons.wikimedia.org/?curid=ID`. Place it in `build/commons/<ID>.jpg`. A thumbnail will fail validation.
- `terceros/pantallas.tsv` and `terceros/juegos.tsv` list members of official Debian packages. The companion `-debian.tsv` files pin package versions and hashes. Use the verified build cache at `build/debian/debs`. The reader checks package metadata against the manifest and reads individual members in memory. Do not install those packages for the tests.
- The game benchmark splits sixty packages by source into twenty games and ten other applications per group before measurement. Avoid combining tests that share controls.

## 4. Recreate archives

The portable and Flatpak carry sixteen user guides. `util/manuales.py` renders links to repository-only files as inert paths within the source kit. The complete technical reports, build instructions and Git review guide remain in that kit. This lets lab results for a sealed binary be added without modifying the binary to include its own report. `util/auditar.py` compares each installed guide against the prepared text.

Use new, empty output locations. The source and review kits are based on explicit path lists. Keep binary models, media and build output out of source control. The separate third-party source tree requires the complete authenticated input set.

```sh
/usr/bin/python3 -B util/distribuir.py "dist/PenguinFrameSorter 1.0-dev" dist/PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst
/usr/bin/python3 -B util/kit.py build/revision/Revision-PenguinFrameSorter --revision
/usr/bin/python3 -B util/distribuir.py build/revision/Revision-PenguinFrameSorter dist/PenguinFrameSorter-1.0-dev-revision.tar.zst
/usr/bin/python3 -B util/kit.py build/kit/PenguinFrameSorter
/usr/bin/python3 -B util/distribuir.py build/kit/PenguinFrameSorter dist/PenguinFrameSorter-1.0-dev-fuentes.tar.zst
/usr/bin/python3 -B util/crear_muestra.py
/usr/bin/python3 -B util/distribuir.py "build/guiada/Prueba PenguinFrameSorter" dist/Muestra-PenguinFrameSorter.tar.zst --fechas
```

The visual guide requires reviewed images of the synthetic UI exercises in both languages and the builder's ReportLab and font packages. Only use the designated synthetic fixtures. The application does not invoke build or reporting tools. For responsible disclosure and contribution rules read [SECURITY.md](../SECURITY.md) and [AGENTS.md](../AGENTS.md).
