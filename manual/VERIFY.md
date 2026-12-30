# Penguin Frame Sorter 1.0-dev · Independent checks and offline build

**Validation pending. Use disposable fixtures only.** PenguinFrameSorter is an independent project. It has no established release reputation, recognized publisher signature, official Arch endorsement or independent security audit. If any of these is a prerequisite, leave the executable closed. This guide separates reviewing the material from running the program.

[First check](COMPROBAR.md) · [Safety](SAFETY.md) · [Dependency review](AVISOS.md) · [Git history](GIT.md) · [Flatpak and portable builds](BUILD.md) · [Full build notes in Spanish](COMPILAR.md)

## 1. Review the delivery before running code

Use a disposable local environment you trust, with networking off, no shared folders, no personal data and a normal user account. Keep global security controls in place. Start in an empty private directory with only the files for this review. A file named `SHA256SUMS` also appears inside each archive. The outer one checks the compressed downloads.

1. Establish an independent reference for the expected hashes first. A checksum delivered next to an archive can detect corruption. An attacker who can replace both can generate a different matching pair.
2. With trusted system tools, compute the SHA-256 of each file you actually intend to use. Check every digit as well as each name. For a full delivery, `sha256sum --check --strict SHA256SUMS` must succeed. If reviewing a subset, compare the selected files individually against authenticated values. Do this before extracting anything.
3. For a code-only review, start with `PenguinFrameSorter-1.0-dev-revision.tar.zst`. Inspect the entries using your system archive viewer. Expect a single `Revision-PenguinFrameSorter` directory, regular UTF-8 files without execute permissions, and directories. Reject links, devices, parent traversals and absolute paths. Read sources as text. Disable automatic script execution and workspace extensions. See [Git checks](GIT.md) for reviewing the separate local history.
4. To inspect the Linux deliverable, also check `PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst`. The sample is separate. All trial media in `Muestra-PenguinFrameSorter.tar.zst` are generated for the exercises. Keep the sample outside the app directory. Do not mix different builds. Never extract over an existing directory.

For an already verified set of archives, these examples use GNU tools in the builder. Stop on any error or missing file. They do not invoke the launcher.

```sh
umask 077
export LC_ALL=C.UTF-8
tar -xf PenguinFrameSorter-1.0-dev-revision.tar.zst
tar -xf PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst
tar -xf Muestra-PenguinFrameSorter.tar.zst
(cd Revision-PenguinFrameSorter && sha256sum --check --quiet --strict SHA256SUMS)
(cd "PenguinFrameSorter 1.0-dev" && sha256sum --check --quiet --strict SHA256SUMS)
(cd "PenguinFrameSorter 1.0-dev/nucleo" && sha256sum --check --quiet --strict ../componentes.sha256)
(cd "PenguinFrameSorter 1.0-dev" && sha256sum --check --strict ../Revision-PenguinFrameSorter/terceros/publicacion.sha256)
(cd "Prueba PenguinFrameSorter" && sha256sum --check --quiet --strict SHA256SUMS)
```

The last comparison against `publicacion.sha256` covers the static launcher, the core manifest and the complete distribution manifest. Normal checksum tools verify listed contents. The later Python audit also checks the file set, required empty mount points, file types, permissions, model hashes, application sources and ELF properties. None of these checks alone establishes that the code is safe.

## 2. Repeat a reference build

The runtime targets Arch Linux x86_64 with a compatible kernel, glibc symbols through `GLIBC_2.39`, a trusted local X11 display or Xwayland, and unprivileged user namespaces. A system policy may block startup. Do not weaken that policy. The optional AMD path requires a successful inference on the actual device. The default CPU path can run without it.

The **builder** is a separate disposable Debian 13 amd64 environment. Check `terceros/constructor.tsv` and the `Makefile` for the toolchain. It includes GCC and G++ 14, GNU Make 4.4.1, binutils 2.44, system Python 3.13, NumPy, Pillow, pkgconf, the specified headers and link inputs, GNU tar, zstd, dpkg-deb, GnuPG and sqv. It needs the official Debian archive keyring at `/usr/share/keyrings/debian-archive-keyring.pgp`. No setup command below installs packages. The builder paths must be simple ASCII paths without spaces. The finished app supports spaces.

Use a fresh extraction. Verify both archives against the outer references first. The build kit carries source inputs and pinned development packages. `Fuentes-PenguinFrameSorter` contains the additional corresponding third-party sources. The six model and vocabulary files are reused from the checked portable folder. The source repository alone does not include them.

```sh
tar -xf PenguinFrameSorter-1.0-dev-fuentes.tar.zst
tar -xf PenguinFrameSorter-1.0-dev-terceros.tar.zst
(cd PenguinFrameSorter && sha256sum --check --quiet --strict SHA256SUMS)
(cd Fuentes-PenguinFrameSorter && sha256sum --check --quiet --strict SHA256SUMS)
cd PenguinFrameSorter
```

The following steps execute project code. Read it first, stay offline and use the isolated builder. Work without administrator privileges, Python optimization flags or library injection. Keep the original kit pins unchanged while reproducing the reference.

```sh
/usr/bin/python3 -B util/inventario.py
/usr/bin/python3 -B util/auditar.py "../PenguinFrameSorter 1.0-dev"
/usr/bin/python3 -B util/reconstruir.py --modelos "../PenguinFrameSorter 1.0-dev/modelos" --procesos 2
/usr/bin/python3 -B util/auditar.py "dist/PenguinFrameSorter 1.0-dev"
cmp "dist/PenguinFrameSorter 1.0-dev/PenguinFrameSorter" "../PenguinFrameSorter 1.0-dev/PenguinFrameSorter"
cmp "dist/PenguinFrameSorter 1.0-dev/componentes.sha256" "../PenguinFrameSorter 1.0-dev/componentes.sha256"
cmp "dist/PenguinFrameSorter 1.0-dev/SHA256SUMS" "../PenguinFrameSorter 1.0-dev/SHA256SUMS"
/usr/bin/python3 -B util/distribuir.py "dist/PenguinFrameSorter 1.0-dev" dist/PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst
cmp dist/PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst ../PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst
```

A successful `cmp` is silent. Investigate any discrepancy before updating pins. Toolchain changes, build paths and CPU arithmetic can affect a build. A match in one builder does not guarantee reproducibility elsewhere. To check the third-party source supplement against the pinned indices, use the following two commands once in that same fresh kit.

```sh
/usr/bin/python3 -B util/fuentes.py terceros/kit.tsv build/cotejo.tsv --carpeta ../Fuentes-PenguinFrameSorter --comprobar
cmp terceros/fuentes-kit.tsv build/cotejo.tsv
```

Source signatures and model digest checks cover different steps. See [Provenance](PROVENANCE.md) for each verification boundary. The [Debian advisory review](AVISOS.md) documents open entries for related source packages. It cannot determine which ones affect this subset of the code. Review other components and redistributable materials independently before planning a release.

## 3. Review the evidence and rerun tests

`pruebas/evidencia` contains aggregate records. Review them as text first. The following two commands work from the full kit. They read existing evidence and check internal consistency without launching the desktop application or reading a media collection.

```sh
/usr/bin/python3 -B pruebas/tablas.py
/usr/bin/python3 -B pruebas/informe.py
```

For a fresh run, allocate several GiB for disposable files. Some tests additionally need tmpfs space, test tools and user namespaces with private mount, PID and network namespaces. Check [the full lab notes](COMPILAR.md) before running each group. Run one group at a time to avoid interference. Never give a test build access to a personal collection. Its instrumentation and control channels belong only in the lab.

```sh
make build/vulkan-qa.so
/usr/bin/python3 -B util/portable.py --laboratorio build/Ensayo
/usr/bin/python3 -B pruebas/estatico.py
/usr/bin/python3 -B pruebas/serie.py basicas
/usr/bin/python3 -B pruebas/serie.py privacidad
/usr/bin/python3 -B pruebas/serie.py interfaz ingles etiquetas
/usr/bin/python3 -B pruebas/serie.py contenidos
```

Optional photographic trial · `/usr/bin/python3 -B pruebas/serie.py escenas` checks 12 held-out examples with no face grouping or identity classification. The builder needs four compressed inputs listed in `terceros/escenas.tsv` and the separate CC0 eagle example identified in [the full lab notes](COMPILAR.md). Keep them in `build/imagenes-publicas`. The test verifies the Debian source indices, pinned sample and archive digests. It never imports those projects or downloads examples. The lab records only aggregate results. The images are excluded from the delivery and Git.

See the [status matrix](STATUS.md), [format matrix](FORMATS.md) and [test results](RESULTS.md). The Spanish edition uses the following terms. **Implementado y probado** means tested in the specified scope. **Implementado sin probar** means a code path lacks a direct check. **Pendiente** indicates unfinished work. **Bloqueado** identifies an unavailable prerequisite. **No ejecutada** means a specific test was never run.

| Area | Evidence to inspect | What would invalidate a trial |
|---|---|---|
| A, B, C | `recuento.txt`, `alcance.txt`, `detencion.txt` | Any changed original, activity under an excluded root, or anything other than 7 included paths, 4 distinct contents, 3 extras and 7 verified media copies in B |
| D, J | `aislamiento.txt`, `arch-bloqueo.txt`, `arch-x11.txt`, `arch-xwayland.txt` | A network attempt, a successful controlled network probe, or access to media after a required protection fails |
| E, F, I | `metadatos.txt`, `camaras.txt`, `corte-vm.txt`, `precision-vm.txt`, `volumenes-vm.txt` | Lost bytes, an overwritten or wrongly reported file, or silent loss of timestamp precision |
| G | `reserva.txt`, `escenas.txt`, `panel-nuevo.txt`, `etiquetas-en.txt`, `etiquetas-ram-en.txt` | Manual corrections lost, related scenes counted as independent evaluation examples, or certainty claimed from toy data |
| H | `cien-mil.txt`, `mixto-grande.txt`, `escala-conservacion.txt`, `volumen.txt` | Confusing path count with distinct contents, or attributing simulated or CPU results to a physical Radeon |
| K | `texto.txt`, `diario.txt`, `memoria.txt` | A retained transcription, private thumbnails in general results or failure to enforce the swap policy |

The Arch tests include a virtual guest and a local graphical lab. Debian and Ubuntu checks use minimal runtime roots. No claim is made for all desktop configurations, real camera variants, every file system, power failure on real disks or physical GPU hardware. There is no Windows desktop release. The Windows work is an isolated source experiment. Keep these limitations visible in release notes.

## 4. Continue development safely

Read [AGENTS.md](../AGENTS.md), [CONTINUAR.md](../CONTINUAR.md#continue-development), [SECURITY.md](../SECURITY.md) and [Git checks](GIT.md) in the source kit. Keep all media, generated packages, model weights, credentials, application state and local paths out of commits. Never attach a real catalog to an issue. The project has a public development branch. Verify the target, owner, visibility and current parent before any authorized push. Publishing binaries or tagging the first stable version requires separate approval, rights and naming review, and a fresh assessment of security and test coverage. Original code is offered under GPL-3.0-or-later without warranty to the extent allowed by law.
