# Offline build and packaging · Penguin Frame Sorter 1.0-dev

> For 1.0 start with [the GitHub build guide](RECONSTRUIR.md#english) and [the release record](EDICION.md#english). This guide retains the historical instructions, builder dependencies and test runtime preparation. Earlier portable commands and `1.0-dev` identifiers refer to the development tree.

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
| `PenguinFrameSorter-1.0-dev-x86_64.flatpak` | One application with private dependencies, models, licenses and guides. The manager uses Freedesktop 26.08 |
| `PenguinFrameSorter-1.0-dev.bundle` | Git history of the public branch for review |
| `PenguinFrameSorter-1.0-dev-guia.pdf` | Illustrated bilingual trial guide |
| `SHA256SUMS` | Transport checksums. Compare with a separately trusted reference |

A Git checkout contains project source, tests and manifests. Large upstream inputs, models and compiled packages are intentionally absent. A checkout alone is insufficient for the following offline build. In a source kit, `build/debian/debs` must already be populated. No build step below fetches missing files. Inspect [the source map](../CONTINUAR.md#continue-development) and [the trust boundaries](PROVENANCE.md) first.

Use a new private workspace with an ordinary unprivileged user, ample free space and no network or synchronized folders. Keep the **build tree** in a plain path without spaces, shell punctuation or exotic separators. The **portable program** is specifically tested from a path with spaces. Never change host-wide policy for a test.

The reference toolchain includes GCC and G++ 14, GNU Make 4.4.1, binutils 2.44, system Python 3.13, NumPy, Pillow and the development tools pinned in `terceros/constructor.tsv`. Use the distribution packages whose versions are recorded there. Keep Python assertions enabled. Use a clean environment with no injected libraries, package paths, compiler wrappers or build flags. Separate builder tools from end-user dependencies. See [runtime requirements](START.md).

## 1. Validate the delivery and rebuild the portable reference

[The trial checksums](../terceros/ensayo.sha256) cover the portable archive, sample, single Flatpak bundle and SPDX file for this build. If you have an independently checked copy of that list named `ensayo.sha256`, run this command in the private download directory **before extracting anything**.

```sh
sha256sum --strict --check --ignore-missing ensayo.sha256
```

Look for an explicit `OK` on **each** file you intend to use. The command can succeed if some files are absent. An unsigned list cannot authenticate a publisher. The bundle checksums identify this specific export. Other exports may differ in timestamps and OSTree metadata. Compare their deployed contents, too.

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

## 2. Build the single offline Flatpak application

Use the same freshly rebuilt tree in a disposable builder environment. Leave `--laboratorio` off. The reference lab uses Debian Flatpak 1.16.6, Bubblewrap, OSTree, `desktop-file-validate` and `dbus-daemon`. Verified model files and dependencies must already be prepared for the portable build. The first three commands run offline and do not require a platform installation.

```sh
/usr/bin/python3 -B util/paquetes.py preparar
/usr/bin/python3 -B util/paquetes.py cotejar
/usr/bin/python3 -B util/paquetes.py exportar
(cd build/flatpak/individual/paquetes && sha256sum --strict --check SHA256SUMS)
```

`preparar` stages the app in `build/flatpak/individual/carga` with Landlock rules, menu entry and icon. The profile requests the local X11 socket and no folder access. `cotejar` checks menu data, icon, permissions, manifests and components against the kit references. `exportar` repeats the audit and creates the OSTree repository and one application bundle. The export includes Flathub's descriptor URL so the end user's software manager can resolve `org.freedesktop.Platform/x86_64/26.08`. It does not fetch the runtime during packaging. Flatpak commands run with network isolation, a private bus and only their stage output as a writable work folder.

### Compare the bundle and revision

`build-export` fixes the revision date. The bundle tool also writes a creation time into the OSTree static delta. In this test, the two full-file hashes differed. See the [second build comparison](RESULTS.md#second-flatpak-build). Always verify the entire download, including when the installed content matches.

After checking the downloaded file with `sha256sum`, you can inspect the copy in `dist/` from this revision’s source root. The second command is only for comparing local builder output under `build/flatpak/individual/paquetes/`.

```sh
/usr/bin/python3 -I -B pruebas/huella_paquete.py --entrega
/usr/bin/python3 -I -B pruebas/huella_paquete.py --reconstruccion
```

The comparator reads the fixed file in read-only mode and checks its length. It relies on the second field of the GVariant `(a{sv}tayay(a{sv}aya(say)sstayay)aya(uayttay)a(yaytt))`, a 64-bit integer in network byte order. The offset is specific to these records. Recheck the full structure with GLib when changing versions. No `--reconstruccion` result authorizes installing or publishing a file.

### Verified runtime for the installation test

The installation check needs a **lab-only** deployment provisioned separately. Prepare a clean disposable account or VM without personal data, and verify Flathub's key and URL against an independent trusted reference. The provisioning commands below use the network. Only run them in that separate environment if you need to obtain the platform.

```sh
flatpak remote-add --user flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user --no-deps --no-related flathub org.freedesktop.Platform/x86_64/26.08
flatpak info --user --show-commit org.freedesktop.Platform/x86_64/26.08
```

The reference used key `6E5C05D979C76DAF93C081354184DD4D907A7CAE` with signature verification for distribution summaries and commits. The deployment was `55c0997eecae4eeeb6701b6f95c830388eee17280bb4d9e48f5e50368200188b`. The branch can advance. Stop comparing if the commit differs and review and retest the new contents. Never downgrade an everyday installation to match a lab test.

Back on the offline builder, copy only that fresh test account's installation (`$XDG_DATA_HOME/flatpak`, usually `~/.local/share/flatpak`) to `build/flatpak/plataforma/data/flatpak`. Use a new tree of private directories under the unprivileged builder account. Preserve file modes, symlinks without following them and internal hard links. There must be no installed applications or other runtimes. Create the lab marker in the new directory. It does not replace content verification.

```sh
umask 077
(set -C && printf '%s\n' Freedesktop-26.08-PenguinFrameSorter > build/flatpak/plataforma/.ensayo-local)
/usr/bin/python3 -B -I pruebas/despliegue.py --plataforma
/usr/bin/python3 -B util/paquetes.py probar
/usr/bin/python3 -B -I pruebas/despliegue.py
```

`probar` first verifies the platform, copies it into an isolated test profile and installs with `--bundle --no-deps --no-related`. Post-install checks include manifests, executables, files, runtime links and deployment metadata. The test profile remains in `build/flatpak/individual/verificacion` for further tests. The builder's main account is untouched. Pre-existing output paths are rejected. `todo` runs all four stages and requires a prepared platform. Never regenerate trust references in the check that consumes them.

`util/conjunto.py` optionally archives a bundle with a sample for testing. The resulting archive is not required for installation. The former local base inventory is retained only for reviewing historical results.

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
| `breves` | Two search profiles with half-second inserts in the same 12 synthetic clips. The outer verifier checks visible changes against the edit list |
| `juegos` | Classifier results on the same 70 images as the `buscar-juegos` retrieval test. The report also checks the predictions for the 28 devices against `monitores` |
| `monitores` | Classifier results for photographed displays and other devices. One development group and a separate evaluation group |
| `fauna`, `programas`, `clips` | Classifier results, review candidates and authorized jumps. Preserve the development and hold-out boundaries |
| `escenas`, `aves` | Small independent visual sets. The provenance files list input identifiers. No photos are shipped in Git |
| `camaras`, `movimiento` | Additional camera fixtures, full RAW and historical AVI. Require the exact external archives identified by the manifests |
| `escala`, `ficheros`, `grande`, `mixto` | Distinct stress tests with different input counts, file layouts and workloads. Allow substantial space and time. Never interpret simulated timing as actual media throughput |
| `cierres` | Repeat the export workflow on the uninstrumented portable with Arch and Debian runtime files, one after the other. Check the exit code, copies, exclusions and temporary files. Requires the verified Arch environment and the pinned Debian runtime |
| `paquetes`, `wayland` | Minimal Arch userspace and synthetic Xorg or Xwayland. Requires the separately verified Arch environment |
| `git` | Disposable repository controls without contacting a remote |

For a sealed guest, use the additional verified Arch packages, QEMU, SeaBIOS and filesystem inputs listed in [the provenance map](PROVENANCE.md). The [guest command sequences](COMPILAR.md#pruebas-externas-con-arch) cover different time precision, missing weights, cut power and cross-volume tests. Guests run without host disks, shared folders, clipboard or a network adapter. CPU emulation can cause vision timeouts. Any instruction-clock run tests functionality only and cannot measure elapsed performance. The [Windows experiments](../plataformas/windows/README.md) remain source-only.

Run `/usr/bin/python3 -B pruebas/informe.py` to check consistency of the evidence provided with this kit. This command checks existing records. For new evidence, rerun the relevant workloads and review the results separately.

Run `/usr/bin/python3 -B pruebas/serie.py busqueda_arch` to drive the unpacked portable on X11 and Xwayland. The external test observer also needs `/usr/bin/tesseract` and its `eng` data to read synthetic UI labels. It uses case B with two queries and two exclusions. The app does not run library OCR during search.

### Flatpak on the builder CPU

After `util/paquetes.py probar`, this optional Debian 13 x86_64 builder test uses the verified disposable deployment. It needs Flatpak, Bubblewrap, util-linux, strace, D-Bus, Xorg with its dummy driver, xauth, xwininfo, ImageMagick, Python with Pillow, FFmpeg with libx264 and system Tesseract with English. Run in an isolated lab from the project root. The test only uses a synthetic display and fixtures.

```sh
/usr/bin/python3 -I -B pruebas/flatpak_nativo.py
```

Add `--buscar` to check installed search with the read-only source. The synthetic home lives under `/home`. Below `/tmp`, Flatpak adds a mount of its own and the app refuses the path with `SOLAPA`.

To isolate effects of the package manager, append `--solo-gestor` in a separate run. This control only executes `/usr/bin/true` inside Flatpak, repeats the normal profile, then measures the change after a synthetic persistence grant. It checks for exactly one empty directory and no events in the watched locations. `GESTOR_SOLO_OK` covers only this control.

The test stages the installation, two private buses and a display inside a temporary sandbox with no network. Use `--prefijo-local` only with an already verified copy of official tools mounted at `/usr/local`. It never searches for or installs dependencies. If Landlock is missing or its ABI is below 5, expect `BLOQUEO_FLATPAK_OK`. On a native machine with all protections, expect `FLATPAK_NATIVO_OK` after analyzing and copying seven items. Each result only covers the corresponding branch. Keep system protections enabled.

### Compare the two engines

After producing the portable tree at `dist/PenguinFrameSorter 1.0-dev` and the marked verification profile for the bundle, run `/usr/bin/python3 -B -I pruebas/despliegue.py --comparar` from the source root. The read-only check validates the deployment first. It checks each pinned manifest and requires that only the two isolation components differ in the core. Look for `PARIDAD_OK` and `DESPLIEGUE_OK`. The report checks all six model sizes and hashes against the record and the pins in `pfsorter/vision.py` without importing the engine.

### Two Flatpak guests

These optional tests require an isolated lab and the throwaway installation created by `util/paquetes.py probar` in `build/flatpak/individual/verificacion`. Never copy a real user's Flatpak profile.

1. Prepare the verified QEMU, SeaBIOS and Xvfb tools with `util/virtualizacion.py` as described in the [guest instructions](COMPILAR.md#pruebas-externas-con-arch). Use a normal test account with UID 1000. Allow space for two new ext4 images per guest and disposable copies. GCC and `mke2fs` are required. Guest names must be unused.
2. Place the additional [Flatpak lab packages](../terceros/flatpak-laboratorio.tsv) and [Debian boot inputs](../terceros/nucleo-debian.tsv) in `build/debian/debs` as `<sha256>.deb`. Check the original signed repository indexes. The builder checks the two manifests against the local indexes before extracting selected files. The tests never fetch packages.
3. For the second boot, the lab expects the verified Arch kernel at `build/autenticado2/vmlinuz`. Use `/usr/bin/python3 -B util/preparar_arch.py --kernel --extraer --destino build/autenticado2` with a fresh directory. Both guests otherwise use the same minimal Debian userspace.

```sh
/usr/bin/python3 -B -I pruebas/despliegue.py
/usr/bin/python3 -B -I pruebas/linux_debian.py
/usr/bin/python3 -B -I pruebas/maquina_flatpak.py vm-66 --debian --traza
/usr/bin/python3 -B -I pruebas/maquina_flatpak.py vm-65 --traza
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-66
unshare -cmfinp --mount-proc --keep-caps --propagation private /usr/bin/python3 -B pruebas/maquina.py probar vm-65
```

The [permission probe](../pruebas/cercas_flatpak.py) uses a separate staging directory inside the guest. The [end-to-end run](../pruebas/invitado.py) starts the installed app using `flatpak run --user`. The network trace starts at the application launcher. The virtual machine has no external network interface. This does not measure performance on a real desktop. Record missing inputs or emulation timeouts as outstanding checks or analysis failures. Keep all protections enabled.

#### Partial grants and analysis time

Add `--perfiles` when creating a fresh guest to test three additional launches of the installed Flatpak before the full run. The first has no folder grants, the second has only the read-only source and the third also has the catalog. For each launch the external observer checks the state of the main action after ticking the trial box, the exit code, nine watched files, the empty catalog and destination, and the manager's private state. It never clicks the action. The detailed network trace applies to the full run only.

Use `--traza --buscar` on a separate fresh guest to test direct search. This option is incompatible with `--perfiles`. The installed executable gets only a read-only source grant. The observer enters two synthetic queries on the 1340 × 855 display, keeps cards masked and verifies that all seven included media files were read. It monitors the document, both exclusions, catalog and destination separately. Unexpected geometry or font rendering can invalidate the observation. This checks access scope and UI behavior. See the report for separate relevance measurements.

To separate emulation timeouts from potential functional errors, repeat the boot on another disposable layer using `probar-instrucciones` in place of `probar`. QEMU uses one virtual CPU with its instruction clock. The program, its limits and the integrity checks remain unchanged. Record the result separately. Avoid inferring timings, accuracy or performance on an end user's machine. A run with analysis errors can verify the copies without establishing that classification works.

### Additional check with User-mode Linux

This optional lab compares emulated CPUs with a separate path that executes application instructions on the x86_64 CPU. The application's memory and time limits stay unchanged. These notes are for test maintainers. **The host kernel stays in place. Application users do not need to run these steps.**

1. Prepare the marked deployment and guest inputs described above. Create a fresh test disk with `pruebas/maquina_flatpak.py vm-77 --traza`. Record the SHA-256 of `datos.img`. This disk contains only the test installation, separate probe and synthetic fixtures.
2. On an offline, unprivileged builder, use Debian `linux-source-6.12` version `6.12.123-1`. Verify the package against the signed index and the checksum in `flatpak-um-controles.txt` before extraction. Use `ARCH=um`, `defconfig`, `CONFIG_LOCALVERSION="-pfs-lab"` and `CONFIG_LSM="landlock,yama"`. Enable Landlock, seccomp with filters, user, PID and network namespaces, UNIX sockets, inotify, ext4, tmpfs and UBD. Disable modules, HOSTFS, UML_NET, VIRTIO_UML and MCONSOLE. Run `olddefconfig`, recheck the options and build the `linux` target. Record the configuration and executable hashes. Different toolchains or configurations may produce other hashes.
3. In a disposable copy of the root generated by `poblar` in `pruebas/maquina_flatpak.py`, adapt only the **test guest** boot parameters to `6.12.123-pfs-lab` and `/dev/ubdb`. In `inicio_flatpak.c` query the Landlock ABI with `landlock_create_ruleset(NULL,0,LANDLOCK_CREATE_RULESET_VERSION)` and require at least 5 before starting the session. In the copy of `invitado.py` require the same exact kernel version as the boot code. Keep the `observar-red` marker and use a separate root with `consulta-lectura` for search. To repeat with three initial launches, use another root with `inicios-sin-analisis` and no search marker. Leave the installation under test unchanged.
4. Run the UM executable as an ordinary user in Bubblewrap with private namespaces and no external network, host home or user folders. Pass only the host loader and libc, the kernel and read-only boot image, and a private tmpfs copy of `datos.img`. Guest options included `mem=4096M`, `ubd0r=/inicio.img`, `ubd1=/tmp/datos.img`, `root=/dev/ubda ro rootfstype=ext4 init=/init` and `fb_tunnels=none`. After the failed attempts, `sysctl.vm.percpu_pagelist_high_fraction=1000` was added to the guest boot command only to reduce the pool of free pages retained per CPU. Leave host limits unchanged.
5. Compare GUI milestones, exit status, access checks and the network trace with `pruebas/informe.py`. Discard tmpfs and verify the two original disk images after each session. Record incomplete attempts and control processes separately. Timings in this environment cannot predict workstation throughput.

### External benchmark inputs

Building the app does not require these optional test images. The runners accept verified local files only. Keep the manifests intact if an input is unavailable and mark the corresponding test as pending. Do not use a private collection.

- `terceros/fauna.tsv` records taxonomic orders, IDs and SHA-256. Place the exact JPEGs under `build/aves-banco/<sha256>.jpg`. For `terceros/aves.tsv` use `build/aves/<sha256>.jpg`.
- `terceros/equipos-fotos.tsv` records Wikimedia Commons page IDs. Verify the licence and original at `https://commons.wikimedia.org/?curid=ID`. Place it in `build/commons/<ID>.jpg`. A thumbnail will fail validation.
- `terceros/pantallas.tsv` and `terceros/juegos.tsv` list members of official Debian packages. The companion `-debian.tsv` files pin package versions and hashes. Use the verified build cache at `build/debian/debs`. The reader checks package metadata against the manifest and reads individual members in memory. Do not install those packages for the tests.
- The game benchmark splits sixty packages by source into twenty games and ten other applications per group before measurement. Avoid combining tests that share controls.

For the size and compression comparison run `/usr/bin/python3 -B pruebas/serie.py resoluciones` on the same fixtures as `juegos`. The test prepares temporary batches for search and classification. Compare the batch digests and require every “Ranking” row to be a permutation of the indices 0 to 69. Keep the partial input in the set.

Keep the order of the 28 device photos, 30 software screenshots and 12 animal controls when comparing search with automatic labels.

```sh
/usr/bin/python3 -B pruebas/serie.py busqueda recuperacion
/usr/bin/python3 -B pruebas/serie.py fauna programas clips
/usr/bin/python3 -B pruebas/serie.py monitores juegos
/usr/bin/python3 -B pruebas/serie.py breves
```

### Compare fresh indices while preserving build inputs

The optional `/usr/bin/python3 -B pruebas/cotejo_debian.py` check needs three independently obtained pairs of Debian indices under `build/indices-actuales`. Provide `SUITE.InRelease` and `SUITE.Packages.xz` for `main/binary-amd64` for each of `trixie`, `trixie-updates` and `trixie-security`. Keep build indices separate under `build/debian`. Use an unprivileged account. If a signature is missing, a dated index has expired or a candidate changed, review the difference and rebuild in a fresh tree before replacing packages.

The report also uses `/usr/bin/python3 -B util/avisos.py --otra-instantanea build/indices-actuales/tracker.json` and the same command with `--pendientes` for a separate local copy of the Debian security tracker. See [Results](RESULTS.md#second-security-check-on-31-december) for dates and hashes. The checks work offline. Do not upload package lists.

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
