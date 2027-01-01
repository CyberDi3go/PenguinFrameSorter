# Origin, licenses and verification limits

[Español](PROCEDENCIA.md) · [Safety](SAFETY.md) · [Dependency review](AVISOS.md)

**Penguin Frame Sorter 1.0-dev is new development software. Validation is pending.** It has no established release history, trusted publisher signature, independent security audit or distribution endorsement. If your rules require officially endorsed executables, keep it closed. You can inspect the code, checksums and licensing information separately.

CyberDi3go directs this project. AI generated all original project code. Other components retain their authors and terms. Original contributions are offered under **GPL-3.0-or-later, without warranty** to the extent allowed by law. See sections 15–17 of `COPYING` in the source tree or `licencias/PenguinFrameSorter.txt` in the portable folder. The original third-party terms take precedence. Review source delivery, notices, model and data terms, trademarks, codec patents and local laws before distributing binaries.

## What was checked

- **Checksums.** SHA-256 compares the bytes with a known reference. A list shipped with a file cannot authenticate the publisher on its own. The launcher checks the core and the program verifies model data before use.
- **Debian packages.** The builder used `sqv` and its Debian archive keyring to verify `InRelease`. It checked the suite, lengths and SHA-256 of `Packages.xz` and `Sources.xz` against the signed text, then the versions, sizes and checksums of the referenced packages and source files. The toolkit extracts regular files without running package installation scripts or adding repositories to the user's system.
- **Local builds.** An authenticated upstream source can be built in many ways. Its signature only covers the signed material. The local program combines selected distribution files with locally compiled code. The resulting executable has no publisher signature.
- **Models.** The manifest uses project references, Git file identifiers, LFS object checksums and locally calculated SHA-256 values. A Git object ID identifies content. Establishing who published that content requires separate trust.
- **Security.** This project has no independent certificate of safety or comprehensive vulnerability assessment. Review library, codec, driver and OS updates before changing the build. There is no automatic updater, telemetry, runtime downloader or online rebuild step in the delivered code. No personal collection was used for development or evaluation.

## Runtime components

| Role | Reference components | Origin |
| --- | --- | --- |
| Runtime and desktop | CPython 3.13.5, Qt 5.15.15, PyQt5 5.15.11, DejaVu | Debian 13 main |
| Catalog and encryption | SQLite 3.46.1, libsodium 1.0.18 | Debian 13 |
| Native launcher and checksums | OpenSSL 3.5.10, static glibc 2.41-12+deb13u6, libgcc 14.2.0-19 | Verified package objects |
| Local vision | NumPy 2.2.4, ONNX Runtime 1.21.0 and project CLIP operations | Debian and local code. No custom model extensions or code imported from weights |
| Still images | Pillow 11.1.0, libheif 1.23.7, libde265 1.1.3, dav1d 1.5.1, LibRaw 0.21.4, libjxl 0.11.2 and image libraries | Debian 13 |
| Video | FFmpeg 8.1.4 and dav1d | Signed FFmpeg source and Debian library |
| OCR and barcodes | Tesseract 5.5.0, Leptonica 1.84.1 and ZBar 0.23.93 | Reduced Tesseract and ZBar builds from verified upstream archives indexed by Debian |
| Optional acceleration | Vulkan loader 1.4.309, Mesa RADV 25.0.7 and the project's compute shader | Debian 13 and local code. Portable build only. Requires a compatible amdgpu device |
| Portable host interface | ELF loader, glibc family, local X11 display or Xwayland | Host system. No system package installation |

`componentes.tsv` has 125 rows, including reference packages, linked code and license records. Only part of each package is used. Debian Tesseract and ZBar entries identify upstream source and licensing references. Consult `licencias/distribucion/`, `licencias/textos/` and the specific notices. The Microsoft header retains its MIT notice.

| Inventory | Coverage |
| --- | --- |
| `archivos.tsv` | 731 embedded files and their paths and checksums in verified packages |
| `textos.tsv` | 148 distribution license files, supplemented by individual notices |
| `componentes.sha256` | Core files. Its own digest is compiled into the static launcher |
| `SHA256SUMS` | Also covers the launcher, models, reference tables and manuals. Empty directories used for isolation must be preserved |
| `modelos.json` | Six model assets, also specified by `modelos/manifest.json` in the source |
| `terceros/portable/` and `terceros/laboratorio/` | Independent inventories. The test build includes QtTest, a test platform and software Vulkan. Test modes are excluded from the user build |
| `terceros/kit.tsv` and `terceros/constructor.tsv` | 137 reconstruction and test packages plus the builder's existing tool versions |
| `terceros/fuentes.tsv` and `terceros/fuentes-kit.tsv` | 89 source packages for the portable build. The separate corresponding-source archive covers 94 source packages in 308 files including distribution changes |

### Flatpak variant

The CPU application and models ship in a single `.flatpak`. The shared `org.freedesktop.Platform/x86_64/26.08` runtime comes from Flathub and the package manager installs it separately when needed. The runtime source does not authenticate the application or certify its safety. The lab pinned platform commit `55c0997eecae4eeeb6701b6f95c830388eee17280bb4d9e48f5e50368200188b` and checked the deployed tree. The application links its own Landlock barrier. `terceros/menu-flatpak.sha256` and `terceros/publicacion-flatpak.sha256` identify the app files. The shared runtime and host packaging components in `terceros/flatpak-laboratorio.tsv` are external. The app has no trusted publisher signature.

## CPython startup

`libpython3.13.so.1.0` comes from Debian 13 `libpython3.13` version `3.13.5-2+deb13u5`. The Debian package SHA-256 is `aa4cdb7e15f5f445ab268160d428518a4daf2a086ee3e6ea30f6082785236dea`. The extracted library SHA-256 is `362412239e5c87cbcd67c720f368ebf414632bfad3e0f30d1e3e95db9cc60b55`. The standard library and extensions are from matching packages. The corresponding distribution copyright files are included.

`seguridad/entrada.c` is a fixed-entry PIE executable. It reapplies the filter before loading the library and supplies a fixed Python startup sequence. `util/auditar.py` inspects permissions and ELF headers without running the inspected software. `LD_BIND_NOW` forces immediate binding. Objects originally linked with partial RELRO retain that limitation.

## Model sources

| File | Project and version | Reference check | Declared terms |
| --- | --- | --- | --- |
| `clip.f16` | OpenAI CLIP ViT-B/32 | Original weights match the published SHA-256. `util/pesos.py` concatenates 305 fixed numeric blocks and verifies the result | MIT |
| `bpe.gz` | OpenAI CLIP simple vocabulary 16e6 | Git blob `7b5088a527f720063f044eb928eee315f63b2fc0` and local SHA-256 | MIT |
| `yunet.onnx` | OpenCV Zoo YuNet, March 2023 | Project Git LFS SHA-256 | MIT |
| `sface.onnx` | OpenCV Zoo SFace int8, December 2021 | Project Git LFS SHA-256 | Apache-2.0 |
| `spa.traineddata` | Tesseract tessdata_fast Spanish | Git blob `72e901f13ca52cfe34cf239a368b9ed3c0ddaf26` and local SHA-256 | Apache-2.0 |
| `eng.traineddata` | Tesseract tessdata_fast English | Git blob `bbef4675053b5b468cdb477053e28b1c698ba08e` and local SHA-256 | Apache-2.0 |

The manifest lists official source locations and complete checksums. The original OpenAI weights have SHA-256 `40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af`. Conversion runs without PyTorch or pickle interpretation. The runtime includes only the numerical representation with SHA-256 `0615a2ecc7d967e4e95103f10bb0a7a984c64ab47766153ca5f2786a70301c8e`. The fixed CLIP concept embeddings are generated at build time using project text. Library filters use tags, known phrases and local decisions. Direct visual search uses the local text encoder and verified vocabulary to compare a phrase with visual descriptors derived from pixels. This index stays in session memory.

The ONNX C API header is `include/onnxruntime/core/session/onnxruntime_c_api.h` from `microsoft/onnxruntime`, tag `v1.21.0`, SHA-256 `7783e9664bdb0b1b36145b5c8587dd1bc9a399aa000edf2e3dd03003cafc6882`. The runtime library is from the signed Debian distribution. Only the expected model bytes are accepted for in-memory loading.

## Video and text recognition

`ffmpeg-8.1.4.tar.xz` from `https://ffmpeg.org/releases/` has SHA-256 `8155bdaf6640bfcec206d543a152832d1737a225eb64edf7d9e4f912f0f04bac`. `util/ffmpeg.sh` checks the archive and release key fingerprint `FCF986EA15E6E293A5644F10B4322F04D67658D8`. The source kit includes the signed source, signature and public key for rebuilding and relinking the video component. FFmpeg has a restricted set of components with network, protocols, devices, programs and automatic dependency detection disabled. Codec law varies by jurisdiction.

`util/ocr.py` rebuilds the original `tesseract_5.5.0.orig.tar.gz` and `zbar_0.23.93.orig.tar.gz` archives verified against Debian source indexes. Tesseract excludes cURL, libarchive, training programs, ScrollView and OpenMP. ZBar is limited to in-memory image reading. It has no camera or desktop bus component. The separate source kit includes the corresponding distribution changes.

## Laboratory provenance

The verified `InRelease` snapshots cover **trixie** from 21 November 2026, **trixie-security** from 29 December 2026 and **trixie-updates** from 30 December 2026. The latter two listed expiry on 5 and 6 January 2027 respectively, UTC. Verification took place during their validity period. Historical mode reproduces the pinned versions while retaining signature, index, suite, version and byte checks. Reassess currency before making a new build.

The following official Arch files were used separately for tests.

| File | SHA-256 | OpenPGP signing key fingerprint |
| --- | --- | --- |
| `archlinux-bootstrap-2026.12.01-x86_64.tar.zst` | `9aae9261f3cbbbec396f73ca0173834f0f451e33679ad753f1a80a0dec7eeb0c` | `3E80CA1A8B89F69CBA57D98A76A5EF9054449A5C` |
| `linux-7.3.11.arch1-2-x86_64.pkg.tar.zst` | `a26197d0d41e819ac89554e80f9383137c5e7e8441145ac5bd81e28d14beec82` | `05C7775A9E8B977407FE08E69D4C5AA15426DA0A` |

The initial comparison used the official bootstrap checksum, core package database and detached signatures. `util/preparar_arch.py` rechecks hashes, keyring and signature. Five certifications of each Arch signer's identity were checked against active master keys in that keyring. Trust still depends on the initial references and snapshot. An independent Arch installation can use its own current keyring. The kit includes detached signatures. Arch installations and test VMs are excluded.

The test QEMU, SeaBIOS, mke2fs and X11 environment came from verified Debian packages extracted into a disposable directory. `terceros/virtualizacion.tsv` records these inputs. The four Weston and Xwayland packages are in `terceros/pantalla.tsv`. No hardware virtualization accelerator, virtual network card, bridge, shared host folder or physical disk was attached. The test application ran as an unprivileged user inside the guest.

### Other environments

- **Debian 13.** The minimal runtime uses nine files from `libc6` version `2.41-12+deb13u6` in trixie-security. Package SHA-256 is `e9bb3497fa0def62266ef6300d07ce830ef52d52922352723417d3719ef87f0e`. `terceros/nucleo-debian.tsv` identifies the separate kernel test packages.
- **Ubuntu 24.04.** The noble-security index from 30 December 2026 at 03:33:54 UTC was checked using `sqv` and fingerprint `F6ECB3762474EDA9D21B7022871920D1991BC93C`. `libc6` version `2.39-0ubuntu8.14` matches the signed index with SHA-256 `d8a19cfaa7f524f8027ba84763c984c2ca1667cc73f22c8bf9b9f8160e1019b6`. The nine-file environment shares the builder's kernel. See `pruebas/glibc.py` and the build manual.
- **Synthetic disks.** `terceros/discos.tsv` records six Arch packages for disposable Btrfs, XFS and exFAT images, checked using master keys from the same bootstrap. Image tools used new regular files in an isolated environment with no disk devices. Filesystem modules came from the signed guest kernel package. The program does not install these tools or modules.
- **Windows.** Six MinGW-w64 packages were verified against Debian indexes and listed in `terceros/windows.tsv`. A standalone experiment was compiled twice. Execution and policy validation under Windows are pending. Only the experimental sources are included.

## Evaluation material

The source history and distributable kits exclude test photos and videos. `terceros/escenas.tsv` and `terceros/camaras.tsv` identify Debian source archives. Animal test records point to publicly licensed examples. The 111 wildlife images had CC0 declarations for both the observation and the photograph. The two software and hardware sets include 75 images from thirteen Debian packages. The full CR2 and three silent AVI files come from `rawtran-doc`, `mrpt-common` and `opencv-doc`. Package and member checks are recorded in `terceros/movimiento-debian.tsv` and `terceros/movimiento.tsv`. Tests verify local inputs and read only the required archive members. Test media remain subject to their own terms. Running the tests grants no redistribution rights.

## Public development source

The SPDX 2.3 inventory lists portable components and model references. `terceros/publicacion.sha256` pins three portable comparison points. `manual/codigo.lista` and `manual/evidencias.lista` separate reviewed material from local test data. Review the Git history and licensing terms before distribution.

**Penguin Frame Sorter** is the working name. The icon, a penguin holding a photo, was drawn from scratch for this project with geometric paths and simple gradients. The application draws `pfsorter/emblema.py` in memory. The static menu SVG uses no scripts, embedded images or external resources. The project offers the original icon on the same terms as the code. No third-party logo is included.

Preliminary searches of public software indexes did not find an exact match before the repository was created. Trademark, design, territorial and similar-name checks remain open. Arch Linux, OpenAI, OpenCV, Microsoft, Debian, Ubuntu and other suppliers do not endorse this project. A legal review remains necessary before a release.
