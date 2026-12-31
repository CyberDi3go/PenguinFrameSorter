# Penguin Frame Sorter 1.0-dev · Test report

[En español](RESULTADOS.md) · [Verification status](STATUS.md) · [Repeat the checks](VERIFY.md) · [Evidence index](evidencias.lista)

**Work in progress. Use disposable files only.** The tests took place in controlled environments without access to anyone's personal collection. No specific end user's computer was tested. This is an independent project. It has no Arch Linux endorsement, established safety record or independent security audit.

The observations come from several stages of development in December 2026. **Not run** means the specific check is still outstanding. Results refer to the tested builds and constraints. A previous build's measurements do not establish the performance of a new package.

| Question | See |
|---|---|
| What happens to duplicate files and excluded folders? | [Integrity and exclusions](#a-b-and-c--integrity-and-exclusions) |
| What did the system block, and what can the desktop see? | [Isolation](#d-and-j--isolation) and [safety boundaries](SAFETY.md) |
| What if a format cannot be decoded or the drive fills up? | [Formats and copy failures](#e-and-f--formats-and-copy-failures) |
| How accurate were the suggestions? | [Classification and review](#g--classification-and-review) and [direct search](BUSCAR.md#what-direct-search-found) |
| Was it tested at 200,000 entries? | [Scale and resources](#h--scale-and-resources) |
| Were file contents and dates preserved? | [Metadata](#i--end-to-end-metadata) and [privacy tests](#k--checking-for-retained-text) |

## Checks after restricting folder access

### What failed and what was repeated

`controles-actuales.txt` separates the first pass from repeat runs. In the mixed-age synthetic set, all 23 independent copies matched by name, size, SHA-256, atime and mtime. Watched exclusions recorded zero events. One of 22 distinct items remained unanalyzed. Verified bytes do not establish label accuracy.

| Incident | Follow-up |
|---|---|
| The text privacy observer timed out during a forced exit. | All seven scenarios ran again with the same timeout, including forced exit and restart. None of the inspected files contained text markers. This sampling does not cover all system storage. |
| A search test submitted an obsolete path. The interface rejected it and the script stopped progressing. | The test path was corrected. Two searches and four labeling workflows passed in Spanish and English, covering both memory and catalog modes. |
| In the emulated Arch kernel guest, the external window observer received X11 `BadWindow` when inspecting a disappearing window. The guest exited with status 81. | This attempt does not verify export. The observer now briefly locks the display server during enumeration and inspection. The record preserves the original error. |

These observations come from a laboratory build and the emulation attempt described above. The observer failure is tracked separately from the earlier GUI terminations with status 107.

### Portable build under test

**Goal.** Extract the current portable and sample with Arch tools, run the real launcher and observe the resulting tree, network activity and exclusions from outside the application.

| Arch environment workflow | Observed outcome | Records |
|---|---|---|
| Analysis, simulation and copy on X11 and Xwayland | Both verified all seven files, four principal items and three extra copies. No failed or unanalyzed paths. | `copiar-actual-x11.txt`, `copiar-actual-xwayland.txt` |
| Search without a catalog on X11 and Xwayland | The query changed in each session. Each search finished with five photos, two videos and seven masked cards. The tree remained identical. | `buscar-actual-x11.txt`, `buscar-actual-xwayland.txt` |

Each of the four runs recorded two UNIX socket connections to the local display, zero accesses to excluded branches and exit code zero. During search the verifier retained control of the clipboard and primary selection. The card count includes weak matches and does not measure precision.

`sistemas-actuales.txt` documents four more workflows using the same portable, two with Debian 13 libraries, one with Ubuntu 24.04 and one with Arch. Each verified all seven copies and exited with code zero. They used minimal roots, a virtual display and the builder’s Linux 6.18.64 kernel. Full desktops and each distribution’s power management remain untested.

### Interface in both languages

The laboratory build exercised navigation, the viewer, playback, preview and report using the same sample in each language. For each copy workflow, an external verifier confirmed all 30 names, SHA-256 digests and modification times for 28 media files and two sidecars. The output was grouped by topic, with duplicates kept separately. Twelve access roles and one catalog-free session were also checked in each language. All six normal runs exited with code zero. Both deliberately induced abnormal exits produced 107 and left the source unchanged. `interfaz-actual.txt` retains the test markers without screenshots or private text.

### Portable rebuild

The kit was extracted into a fresh directory. After checking the models from the reference distribution and the pinned inputs, the program, media and OCR components were rebuilt offline. The expected outcome was an identical distribution archive. A byte comparison of the two compressed archives matched. The launcher, component inventory and full inventory also matched individually. `reconstruccion-actual.txt` records all four hashes. This repeat used the same builder. Reproduction by someone else in an independent environment is pending.

### Installing one Flatpak application bundle

**Expected.** Distribute a single application file, install offline with an already verified platform and obtain the same files as a direct deployment from the OSTree repository.

**Observed.** `PenguinFrameSorter-1.0-dev-x86_64.flatpak` was 423,330,696 bytes. Flatpak 1.16.6 installed it per user in an offline laboratory account without installing dependencies or extensions. The profile declared only `sockets=x11;`. It had no static personal folder grants. Checks covered 964 files and installation metadata, plus the 961 application inventory entries, 778 components, 16 guides and 6 model and vocabulary files. The OSTree revision matched the direct deployment.

The Freedesktop 26.08 x86_64 preflight and post-install comparison covered 13,797 files with metadata, 1,949 directories and 2,520 symlinks without following them. The lab had already provisioned the platform, which is managed separately. The application does not download models.

`flatpak-actual.txt` and `flatpak-origen.txt` record the two installation methods. `portable-actual.txt` identifies the portable build separately. The four references in `terceros/ensayo.sha256` cover the Flatpak, portable, artificial sample and SPDX document. Both README files check the installer digest. The bundle has no independent signature and these checks alone cannot establish that it is safe for a personal collection.

### Refusal when Landlock is unavailable

If the kernel does not allow Landlock, access must stop before a collection is opened. The native test of the installed package confirmed the refusal notice in both Spanish and English. The independent observer found nine unchanged entries and zero events in the source, catalog and destination. The only two connections used UNIX sockets to the test display. The package manager had created a library cache and a symlink before application startup. Neither changed, and the application added no files in the monitored locations. See `flatpak-bloqueo-actual.txt`. This checks refusal. A full workflow with Landlock requires another kernel.

### 96 window shutdowns with the current components

`cierres-qt-actual.txt` ties twelve runs of `pruebas/cierre_qt.py` to the Flatpak inventory. Each run exercised eight shutdowns, two per scenario. The real Qt window ran on an isolated display with a synthetic peer answering for the engine and no media open. Scenarios covered ordinary shutdown, a pending request, leaving the Qt event loop and an invalid final response. The second set of four switched language and theme. Each of the 96 sessions sent a single finish message. The test detected injected errors and discarded late replies. These trials did not reproduce termination by signal. The earlier post-export incident also requires testing the installed executable.

### Current interface test with 200,000 paths

This revision’s scale test required opening the library, paging, searching, closing and resuming with an encrypted catalog. For each run, the external verifier compared the full tree by SHA-256, names and attributes. It monitored two excluded branches with subfolders and canary files, six watch points in total. Both tree comparisons matched, all watches recorded zero events and the destination remained empty. The interface counted eight distinct items and 199,992 duplicates. Reopening reused all eight analyses.

| Operation | Process time | Peak summed RSS | Page | Search | Search and page |
|---|---:|---:|---:|---:|---:|
| First scan | 1,655.051 s | 1,388,124 KiB | 0.6382 s | 0.5277 s | 1.0618 s |
| Revalidate and resume | 1,760.745 s | 1,007,476 KiB | 0.3931 s | 0.2994 s | 0.4477 s |

The catalog used 176,066,560 bytes and then 191,508,480. The aggregate RSS sampled every 0.25 s may count shared memory more than once. Timings include contention with other lab processes. `escala-actual.txt` used eight 96 × 96 PNGs with 25,000 hard links per image in the selection. Search in this table means a catalog filter. The lab build instruments the interface and uses tmpfs. Do not extrapolate these timings to 200,000 distinct files or to Flatpak.

### Separating package manager and application activity

The first partial-startup test on the installed bundle with the Arch kernel reached the window with no folders, exited with status 0 and caused no events on the nine monitored files. The combined profile and temporary-file comparison failed. The **verifier** exited with status 81. This interrupted the test before the other profiles and media analysis.

A previous probe had deliberately requested `--persist=.personal` to check rejection of extra permissions. In two separate controls with Flatpak 1.16.6, the only command run inside the platform was `/usr/bin/true` with a fresh profile. A normal repeat added nothing. With the synthetic grant the package manager itself created one empty directory before any project code ran inside the sandbox. This accounts for an expected difference in the original comparison. Other differences during that attempt cannot be ruled out.

See `flatpak-control-gestor.txt`. In the revised procedure, normal checks must pass against the profile without the synthetic grant. Only then is the persistence control run. Tests use disposable profiles separate from user accounts.

### Installed Flatpak in virtual machines

**Goal.** Check the app installed from this revision’s single file when selecting two exclusions, analyzing sample B, simulating export, confirming copies and closing. The original launcher ran through `flatpak run --user` with three temporary grants. The lab used minimal Debian 13 user space, a virtual X11 display, Flatpak 1.16.6 and Freedesktop 26.08 with no network card or host directories. TCG tests in this table used the normal guest clock.

| Kernel and record | Verified copies | Paths filed under analysis failure | Events in exclusions and document | App exit status |
|---|---:|---:|---:|---:|
| Debian `6.12.122+deb13-amd64` · `flatpak-debian-actual.txt` | 7/7 | 4 | 0 | 0 |
| Arch `7.3.11-arch1-2` · `flatpak-arch-actual.txt` | 7/7 | 4 | 0 | 0 |

The Arch kernel test included three separate launches before analysis. The app opened and closed with no folders, a read-only source, then source plus catalog. Acknowledging the disposable-material warning without starting work produced zero events on the nine monitored files each time. The profile and temporary directory matched the baseline, both output directories remained empty and all three exits returned status zero.

The preview left the destination empty. Confirmation produced four main copies and three additional ones. An external verifier compared names, sizes, SHA-256, access and modification times. The source tree matched its initial state. All paths filed under analysis failure retained copies. **Successful copy verification does not establish successful visual recognition.** No paths were dropped to improve the figures.

The launcher and descendant trace recorded two connections to the display’s UNIX socket per run. It showed zero listening operations and zero IPv4, IPv6, Netlink or packet sockets. At shutdown the profile matched the platform baseline, including the loader cache. The program added no profile files or changes to the monitored temporary directory. The catalog and export remained in their dedicated locations. The external disk images were also verified after discarding each guest’s changes.

**Why results are reported separately.** Before accepting CLIP, `medios.probar_vision` requires a valid vector for a solid-color control image. Its process has a 30 s CPU limit, a hard limit of 31 s and a 62 s alarm. A failed check disables the engine. Slow emulation is one possible explanation. Output directories alone cannot establish the exact cause. On the native CPU, both X11 and Xwayland runs of the portable edition reported zero visual failures on the same sample. Keep the limits intact when testing. Copy counts cannot measure classification accuracy.

**Separate controls.** Permission probes ran from a lab evaluation directory. These covered profiles with zero to three paths, rejection of six additional grants, role separation and 24 denied attempts to create sockets. The persistence control ran last. The bundle does not include these probes. Physical desktops and other storage configurations still need testing.

### Second Flatpak build

The first attempt stopped because a lab mount hid a required compiler tool. After correcting the read-only mounts, we repeated the offline build with the same verified inputs and temporary in-memory output. The OSTree revision, launcher and application inventory matched. **The installation file had a different SHA-256.**

`reconstruccion-flatpak-actual.txt` preserves both records. GLib validated the original GVariant structure and located the OSTree delta timestamp at offset 423,295,928. The first timestamp (31 December 2026 at 04:42:57 UTC) gave the delivery checksum. The second (06:38:01 UTC) reproduced the other build’s checksum. This required changing two bytes of that eight-byte field in the in-memory input to SHA-256. The remaining bytes came from the delivered file. This is a digest comparison. The second artifact disappeared when the temporary environment closed, so there was no direct comparison of two retained files.

This was a local repeat with the same toolchain. `REPLICA_FLATPAK_OK` only confirms that the OSTree revision matched. Always verify the exact download against `ensayo.sha256`. Even a change limited to the timestamp invalidates the download. The checks rejected an empty file, a symbolic link, an altered time and an unrelated byte change. Independent reproduction and a distribution signature remain outstanding.

### Comparing the two engines

**Goal.** Check whether the Linux packages ship different model data or compute code. The independent `paridad.txt` check read the portable tree and the Flatpak installation in the disposable profile. It checked the two manifests against hashes pinned outside both installations.

Among 778 component files in each edition, 776 matched in type, SHA-256, size and executable bit. This includes native computation, vision and search code and the reference vectors. The differences were `nucleo/app/recinto.py` and `nucleo/lib/barrera.so`, which implement package-specific isolation. All six model and vocabulary files matched the hashes in the source as well. This covers 784 files per edition. Top-level launchers and the execution environment are outside this count.

This rules out a difference in the compute files examined. Execution, permissions, time limits and shutdown still require separate testing in each format.

### Flatpak on the native CPU under User-mode Linux

**Goal.** Repeat the library and export flow with user instructions running on the native x86_64 CPU. The lab used a test kernel with Landlock ABI 6, a minimal Debian root, Flatpak 1.16.6 and Freedesktop 26.08. The installer, code, weights and application limits were unchanged. The desktop was virtual. The guest received a disposable in-memory copy of the test data disk.

| Kernel and record | Verified copies | Paths filed under analysis failure | Events in exclusions and document | App exit status |
|---|---:|---:|---:|---:|
| UM `6.12.123-pfs-lab` · `flatpak-um-actual.txt` | 7/7 | 0 | 0 | 0 |
| UM after three launches `6.12.123-pfs-lab` · `flatpak-um-perfiles.txt` | 7/7 | 0 | 0 | 0 |

In the second complete run, the installed app opened and closed three times before analysis. It received no folders, then only the read-only source, then the source and catalog. Each launch produced zero events on the nine monitored files, with an empty catalog directory and destination. The fourth launch added the destination and repeated the library, preview and export flow on the same fixture. Both runs use the same seven media paths.

The verifier confirmed four main contents and three additional copies with matching name, size, SHA-256, access time and modification time for each path. The source stayed intact and the preview left the destination empty. The trace recorded two UNIX connections to the display server and zero network sockets. The authorized catalog and copies remained after exit. The app added no files to the platform profile and the monitored temporary locations matched their baseline.

The separate permission probe checked roles, rejected 24 socket attempts and detected six changes to permissions or environment. The probe and the run through the installed launcher were separate. This installation completed analysis on the fixture. **Zero analysis failures does not measure tag accuracy.** The difference from TCG is consistent with an emulation effect. The exact cause of the earlier failures and behavior on physical desktops remain open.

#### Two searches with one grant

**Goal.** Search by topic without granting writable folders. The verifier opened the installed Flatpak with a single temporary read-only grant for the source. It checked the two selected exclusions and confirmed the scope. It searched for “playa” and enabled weak matches after analysis finished. It saw seven masked cards. Editing the query cleared the previous cards and enabled the next search. After confirming “edificio”, the observer detected completion and seven masked cards again.

**Result.** In `flatpak-um-busqueda.txt` the verifier confirmed that all seven permitted media files were opened and read. It detected zero events in exclusions, the document, the catalog and the destination. The source stayed intact, monitored shared memory was empty at exit and the platform profile matched the baseline. The process exited with status 0 and no network connections. The only two connections were to the display server’s UNIX socket. The external disk images were verified after the temporary changes were discarded.

The observer used GUI states and kernel notifications. It did not read private text from the media or judge how relevant the seven cards were. See the [labeled search measurements](BUSCAR.md) for relevance results.

#### Lab attempts and controls

In one attempt with three launches, the external monitoring session restarted. The guest continued and recorded seven verified copies, an intact source, zero analysis failures, app exit 0 and a normal shutdown. The lab disk images were checked again separately. The final status of the external process was unavailable. This attempt is excluded from the count of complete runs.

The `flatpak-um-controles.txt` record preserves six rejected attempts. The secondary disk, an extra virtual interface and the exact kernel version expected by the probe required lab adjustments before the application could launch. UM then reported memory exhaustion on a repeat launch, during analysis and during search. Up to 61,055 memory areas were observed in a lab process during the search attempt. The samples are incomplete and do not establish which limit was reached.

Two independent memory controls without the app reproduced the failure on repeated allocations. The same prefaulting test ran again with a smaller pool of free pages cached per CPU in the guest only. Both control series finished, allowing a repeat of the verified installation test. Host limits were unchanged. The [lab procedure](BUILD.md#additional-check-with-user-mode-linux) applies only to the test environment.

Two supplementary TCG controls using instruction-count clocks reached permission checks and the selection of two exclusions. Each was stopped after more than two hours without a new milestone. The original disk images were verified again. These older tests also applied a synthetic persistence grant before the profile comparison. They are excluded from the table and from performance measurements.

## Test environment

- Debian 13 on x86_64, Linux 6.18.64, a quota equivalent to four CPUs and a 16 GiB memory limit. No physical GPU was available. Test data consisted of synthetic fixtures and explicitly selected external test assets described below.
- Most exercises ran inside private user, mount and network namespaces, with private PID and IPC namespaces as needed. Capability checks inside disposable namespaces used an ordinary host UID. No host administrator access is required by the product.
- A separate instrumented build adds probes and deliberate failures. The distribution omits them. External graphics tests also exercised the ordinary launcher in a root built from a verified Arch bootstrap with glibc 2.44 and a local lab display.
- Large runs with 100,000 independent files, 200,000 mixed files and long videos took place before the current project name was adopted. Subsequent revisions added stricter checks for grouping, source changes, topic selection and privacy. The historical timings apply to the operations described.
- Evidence filenames below refer to aggregate results in `pruebas/evidencia`. The scripts use Spanish codes and labels. Test inputs, private paths, extracted text and model weights are excluded from the public Git history.

### Static, dependency and provenance checks

The Python inspection covered 32 modules and 66 distinct imports across the two Linux variants. It found none of the listed direct network, command execution or unsafe deserialization calls. Local IPC uses anonymous UNIX socket pairs. GCC 14.2.0 emitted no diagnostics in ten C checks including both launcher configurations with `-fanalyzer -Wall -Wextra -Wshadow`. This limited inspection cannot establish the safety of external components or prove that no networking is possible. See `estatico.txt`.

The Debian tracker snapshot covered 2,160 resolved records without detecting a pinned version older than the listed fix for trixie. There were 334 open records and one undetermined record in 37 related source families. The 335 identifiers comprise 329 CVE references and six provisional Debian IDs. Applicability to the included code and configuration needs further review. See [the advisory notes](AVISOS.md), `avisos.txt` and `pendientes.txt`.

The report checker matches each advisory to its family, reference version and count of direct files in the 125-package inventory. It also checks the status and urgency totals. Zero direct files cannot exclude use of the code. For example, the build recompiles Tesseract and ZBar and links components of glibc. Before a stable release, assess which advisories apply to the code that runs and update or mitigate where needed. See the [review and its limitations](AVISOS.md#english-summary).

The build checks ELF files with `readelf`. One LLVM symbol inspection exceeded a 20-second wall limit under reduced scheduling priority and heavy load. The inspection was repeated at ordinary priority with a 120-second per-file build-tool limit. Product checks and timeouts remained enabled.

### Second security check on 31 December

At 01:25 UTC on 31 December 2026 the [portable inventory](../terceros/portable/componentes.tsv) was matched against a [fresh set of signed Debian indices](../pruebas/evidencia/cotejo-debian.txt). Checks covered the signature using `sqv`, codename, validity, date and index checksums. All **125 packages** matched the available candidates by version, architecture, source and SHA-256. Of these, 115 came from trixie and 10 from trixie-security. Five simulated discrepancies were rejected. This covered the listed Debian components and installed nothing.

The [security tracker](https://security-tracker.debian.org/tracker/data/json) retrieved over HTTPS reported a last modification at 00:44:29 UTC. It contained 106,010,528 bytes with SHA-256 `bf640769c8c5ddf591e707b48f02fefe47fad0eac60173b9452b54c39d785c9d`. Debian’s index signature does not authenticate this separate JSON file. The [summary](../pruebas/evidencia/avisos-recientes.txt) and [list](../pruebas/evidencia/pendientes-recientes.txt) update the [initial review](AVISOS.md#english-summary). **337 open entries and one undetermined entry** remained across 38 source families. None of the 2,160 fixes marked resolved by Debian required a newer version of the corresponding reference. The desktop app makes no such requests.

Three additional identifiers appeared since the earlier check. The initial review covered the following uses.

- `CVE-2026-137063` is associated with Leptonica. The normal OCR path in `pfsorter/privacidad.py` supplies grayscale pixels and dimensions to Tesseract through `SetImage`. The process does not retain the original file descriptor. Internal library paths still need review.
- `CVE-2026-162442` and `CVE-2026-162672` are associated with SQLite. The snapshot lacked enough detail to rule out applicability. `almacen.restringir` enables defensive mode and disables extension loading, views, triggers, trusted schemas and attached databases. Use only a catalog that you created yourself. Never open catalogs from other sources.

These counts describe package families. Confirming applicability, checking non-Debian components and obtaining an independent assessment remain open work. Up-to-date software can still contain vulnerabilities. Use synthetic fixtures only.

#### Which files came from each source family

The [advisory inventory](../pruebas/evidencia/composicion.txt) covers the 338 outstanding records in the second check. Source names and reference versions were compared against [125 packages](../terceros/portable/componentes.tsv) and [731 files taken directly from Debian packages](../terceros/portable/archivos.tsv). Both application builds use the same direct file inventory. File presence does not establish that the specific code in an advisory is included or used.

| Provenance | Records | What to check |
|---|---:|---|
| 35 families with direct files | 310 | The 622 entries span libraries, modules and data. Check the actual component, distribution patches and usage |
| Tesseract and ZBar | 17 | Custom source builds. Verify build options and patches applied by the builder |
| glibc | 11 | The system or Freedesktop runtime version can differ from Debian's reference version |

SQLite and Pillow have the most records. A security review should also consider exposure, urgency, custom builds, models and components outside this inventory. Record counts do not measure severity.

### Native buffers

The lab compared 80 matrix products with double precision references. It expected invalid sizes, shapes, alignments and overlapping buffers to fail before outputs changed. There were 33 CPU refusals, 32 at the Vulkan boundary without device initialization and 27 at the ONNX boundary. One valid inference returned 128 elements. The lab counted 567 provider diagnostics about duplicate schema registration. The program redirects process output before handling media. These tests cover the specified interfaces. They cannot establish driver or third-party library safety. See `multiplicacion.txt` and `aceleracion.txt`.

### Tests that predate the single download

The tests in this section document prototypes that used a dedicated base or three preset locations. Their original digests are in the [historical record](../pruebas/evidencia/sellos-historicos.txt). Package comparisons, repeated installations and exit logs help identify regressions. Use the [Flatpak guide](FLATPAK.md#english) to install the current edition and check its digest against the [trial files](../terceros/ensayo.sha256).

#### Local Flatpak preparation

The context parser accepted two expected profiles and refused 31 alterations. Flatpak 1.16.6 separately produced nine real profiles. The standard context passed. Eight extras failed, covering network access, shared IPC, writable originals, an additional location, persistence, either message bus and extra environment variables. This check precedes access to media. See `contexto-flatpak.txt` and `permisos-reales.txt`.

Three local exports of the minimal base with a fixed export date gave the same OSTree content identifier. The bundles differed in eight bytes encoding the packaging time. Check each concrete bundle against its own published digest. The preparer test also rejected 18 malformed or inconsistent inputs in a private environment without installing software on the host. See `flatpak-base-repetida.txt`, `paquetes-local.txt` and the [Flatpak guide](FLATPAK.md#english).

#### Refusal when Landlock is missing

The x86_64 builder returned `ENOSYS` when asked for the Landlock version. The installed Flatpak was expected to refuse to open a collection and leave the catalog and copy folders empty. `flatpak-bloqueo.txt` records the deployment on a RAM filesystem, its permissions and the bilingual refusal independently recognized on screen. All nine synthetic entries and their attributes stayed intact. The verifier observed zero events in all three monitored folders and their test items. From launcher execution onward, there were two connections to the synthetic display’s UNIX socket and no observed use of the network families checked. **Not run** on native hardware with Landlock support. The portable uses a separate isolation mechanism.

During test development, some tool links were missing, a D-Bus helper outlived the application and the verifier’s own enumeration changed directory access times. The rerun used verified tools in a private prefix, two separate temporary buses and watches derived from the inventory taken without updating access times. It compared the original state immediately before launch and after exit. The application was uninstrumented throughout.

#### Portable rebuild

The test expected a fresh extraction and offline rebuild to reproduce the compressed archive. It used a second build tree on the same machine and the same toolchain. The build rechecked packages and models, recompiled the application and libraries specified by the recipe, and regenerated the text anchors. The [rebuild record](../pruebas/evidencia/reconstruccion.txt) checks the launcher, core inventory and full manifest against [three reference values](../terceros/publicacion.sha256). We also compared the complete compressed archive byte for byte with the one tested on Arch.

The tests, developer instructions and packaging of the combined trial were updated afterwards. The final source kit retains the same build inputs, runtime code and sixteen user guides. This comparison covers a second build on the same builder. Reproduction on an independent machine and publisher authentication remain pending.

#### Abnormal exit in the Debian guest

In [one externally traced run](../pruebas/evidencia/flatpak-cierre.txt), the GUI completed simulation without writing to the destination and returned from export. On close, `waitpid` reported a nonzero status for the observed process. The recorded code 81 belongs to the guest harness. The observer did not retain the app’s numeric exit status or reach the external checks of the seven copies, network activity and temporary files. This attempt remains **unvalidated**.

The observer now records the exit code, preserves independent checks after an abnormal exit and still rejects every nonzero status. The [first rerun](../pruebas/evidencia/flatpak-debian.txt) returned 0. A [further trial with the same boot images](../pruebas/evidencia/flatpak-salida.txt) returned **107**. The supervisor uses this code when the GUI exits abnormally or when a reply loses its recipient. This record cannot distinguish the two conditions.

In the run that returned 107, the observer independently checked all seven contents, names, access times and modification times. The source remained intact. The two excluded branches and control document showed no access. Four paths reported visual analysis failures. No network connection was observed. The verifier rejected the exit. A successful run does not override this result.

For comparison, we repeated the full portable walkthrough with the same case B fixture and the laboratory’s native CPU. With both Arch and Debian 13 runtime files, the [exit observer](../pruebas/evidencia/cierres.txt) recorded status zero, seven verified media files, none under visual failure folders and no events in excluded branches. Both X11 runs ended without residual files in the monitored areas. These tests use portable isolation. The emulated Flatpak case remains separate.

#### Offline installation and Flatpak walkthrough

The goal was to check package contents, refuse permission changes before access and run case B on the distribution build. Flatpak 1.16.6 exported both runtime and app. We tested two independent disposable deployments. One installed the bundled runtime and the app from the local OSTree repository. The other installed both delivered `.flatpak` files offline. They agreed on refs and commits, deployment metadata, paths, contents and execute bits. We checked 16 runtime files and 964 app files. See [the deployment](../pruebas/evidencia/despliegue.txt), [comparison](../pruebas/evidencia/flatpak-local.txt) and [trial checksums](../terceros/ensayo.sha256).

The two guests booted with verified copies of the first deployment. They ran the same minimal Debian 13 userspace with different kernels, QEMU TCG CPU emulation and synthetic X11. They had no network card, host folders or shared clipboard. Probes across eight isolation roles blocked 24 socket attempts per guest. The selector could not read photos. A subfolder reader could not read its parent. Each kernel rejected six permission changes before location access. The changes granted network, source writes, another directory, persistence, additional session bus access or an environment variable.

| Kernel | Verified copies | Paths under analysis-failure folders | Local display connections | Platform directories after exit | Files in the private app folder |
| --- | ---: | ---: | ---: | ---: | ---: |
| [6.12.122+deb13-amd64](../pruebas/evidencia/flatpak-debian.txt) | 7/7 | 4 | 2 | 8 | 0 |
| [7.3.11-arch1-2](../pruebas/evidencia/flatpak-arch.txt) | 7/7 | 4 | 2 | 8 | 0 |

Ordinary startup was observed separately from launcher execution through child exit. Every observed connection targeted the UNIX display socket. No network sockets or listening calls were observed. Two exclusions were selected. Simulation left the destination empty. After authorization all originals remained unchanged. We verified seven names, sizes, SHA-256 hashes, access and modification times. The three extra copies went into `Repetidas`. Neither the excluded branches nor the control document produced events. No temporary files remained in the test area. The installation, selected catalog and copies do persist.

Analysis failures count output paths and can reflect vision timeouts under emulation. This run checks failure handling and integrity. Native portable tests covered successful inference. Successful inference inside Flatpak on physical hardware with Landlock and behavior on full desktops with distribution policies still require validation.

Two earlier attempts exceeded the startup observer’s 1,200-second wait. Only the external wait increased to 3,000 seconds. One Debian guest boot stopped during virtual clock initialization and was retried with the same image. We also discarded an earlier instruction-clock run that did not complete. The table uses completed walkthroughs. Emulated times cannot predict normal use.

The [combined download](../pruebas/evidencia/flatpak-conjunto.txt) had 63 files and 23 directories. Separate extractions with Arch tools under `C` and `C.UTF-8` reproduced both bundles and the sample, including names and timestamps, with no executable files in the extracted tree. Installing the bundles is a separate, optional step.

#### Search in the extracted Arch portable

Both [X11](../pruebas/evidencia/buscar-arch-x11.txt) and [Xwayland](../pruebas/evidencia/buscar-arch-xwayland.txt) trials verified and unpacked the portable and the sample again in Arch. The distribution build contains no test commands. An external observer drove each GUI on a test display. It selected the case B source, chose two exclusions, verified both check marks and confirmed the search. We expected two queries per session, four in total, without opening excluded branches or creating a catalog or copies. The count includes weak matches. This verifies availability and privacy. Ranking accuracy is measured separately.

Both environments finished the queries “playa” and “perro” without switching source. For each query, the observer confirmed five photos, two videos and seven masked cards. X11 selection owners remained unchanged. No events occurred in the exclusions, catalog or destination. Monitored bytes and attributes stayed unchanged. The only observed connections were to the local UNIX display socket. No new files remained in the monitored home, temporary and shared memory locations. Both processes exited with status zero.

The first observer trial used the height of a library button on the search screen. It stopped before confirming the profile. The corrected observer waits for highlighted rows and then for actual check marks. An external screen reader verified synthetic labels. The executable remained unchanged.

#### Changes to the graphical test harness

Several tests shared the builder. The case C observer reached its 180-second wait limit and a GUI timer fired while Qt was still dispatching earlier events. Xwayland also reported a window while it was opening. A menu click was aimed at a previous layout. These attempts gave no valid result.

The case C harness now allows up to 480 seconds. The GUI checks wait for the requested dialog and stable geometry before clicking. The demo observer was given more time and the menu coordinates were updated. The application limits and checks of content, attributes and excluded branches were unchanged. See the reruns in `alcance.txt`, `recorrido.txt`, `recorrido-en.txt`, `arch-menu.txt`, `arch-x11.txt` and `arch-xwayland.txt`.

### Code review and text kits

The Git history test had to detect a prohibited file, a synthetic credential, a private location or a forbidden mode in an earlier commit even when the last one was clean. The isolated repository had no remote. All 14 negative and three positive checks behaved as expected. Eight known detached signatures are the only permitted binary inputs. The kit test rejected 26 bad paths, entries, links or contents. The valid text-only fixture contained four allowed files and their checksums with no execute permissions. These checks do not replace manual review. See `git-local.txt` and `kit-local.txt`.

## A, B and C · Integrity and exclusions

| Case | Expected | Observed | Evidence |
|---|---|---|---|
| A · Write protection | Read-only access before traversal. No worker changes the source | The read-only reader and process controls passed. Write probes failed even on passed descriptors | `primer_muro.txt`, `test_muros.txt`, `aislamiento.txt`, `gui.txt`, `aceleracion.txt` |
| A · Interruptions | Same paths, contents and attributes after pause, cancel, forced termination and resume | Seven independent checks of a tree starting at 1,234 entries. A concurrent writer and an incorrect key were refused | `alcance.txt`, `cortes.txt`, `cortes-en.txt`, `metadatos.txt` |
| B · Exact count | Eight originals, seven included paths, four distinct contents, three repeats, seven verified copies | All counts matched. The edit was separate, both identical MOV files remained accounted for, and the excluded fourth JPEG copy was never opened | `recuento.txt`, `apertura.txt`, `arch-x11.txt`, `arch-xwayland.txt` |
| C · Selection | Exclude three roots together. Keep the similar name, restore the profile and replace a newly excluded representative | Zero inotify events inside the watched roots and descendants. The permitted folder stayed visible. The test covered restart, identity changes and representative replacement. Three output media verified | `alcance.txt`, `recuento.txt`, `test_fallos.txt` |

Two active readers had to terminate before cancellation was acknowledged. Both stopped. After exclusion and resume, no media remained visible and there were no reads in the excluded branch or new copies. See `detencion.txt`.

An exclusion is checked by its root identity. Inotify reports opens, reads and changes on watched objects. It does not show all metadata-only lookups. The reader also checks exact components and blocks traversal through a forbidden identity. The count shown is the number of excluded roots. Counting their contents would require entering the excluded folders.

### Check the seven sample copies

Use the synthetic `1 Recuento` set. Exclude `Lote` and `Reserva` and keep `Lote adicional`. Once you have authorized the entire test export, including protected files, you can check the output locally.

1. Look for the seven names in the new export folder. You should have four primary files and three extra copies under the duplicates branch. The seven files total **251,920 bytes**. Leave the manifest out of the count. The name `ü 3` includes a space and has no extension.
2. Check the exact byte size in the properties of each copy. If your file manager offers local SHA-256, compare the entire digest with its row. Alternatively, open a terminal in the folder containing the copy and run `sha256sum -- 'ü 3'` for that name. The three files in the first row match each other. The pair in the second row also matches.
3. For a byte comparison, `cmp` from GNU diffutils returns status 0 for equal files. Neither sizes nor hashes prove which folders were visited. Access monitoring is a separate test. If anything differs, keep both the sample and the output and stop the trial.

| Files in the trial export | Bytes each | SHA-256 of each file |
| --- | ---: | --- |
| `a.jpeg`, `z.JpG`, `ü 3` | 13185 | `f5ffaf1a92afbdf82518156ac342f75871e675874d37e5acd0e4ff7392081395` |
| `a.mov`, `b.mov` | 97454 | `dfab0277457657cede3c5859304918e95127fb538ccf490d3d66216b67dc8655` |
| `edicion.png` | 13760 | `431a73319510f7be6e09bd95a0facc5661299e864247d1bae806613955110c67` |
| `sol.png` | 3697 | `deb48fad8bc0235f3a924d19db3068809815ec02bb4e962a56b4c7fa0b0404a0` |

`oculta.JPG` has the same bytes as the first three files. It must remain in the excluded branch and should have no copy. `origen/notas.txt` also stays out of the export. All eight media files and the document remain in the source. These are logical sizes. Actual disk usage may be higher.

### Folders changed while the app was open

Ten cases in `exclusiones.txt` checked whether a replacement blocked access. Three changed a selected root before direct search, a catalog scan or the switch to search. Seven changed the source while browsing or moved an excluded directory before a second query, viewing another video sample, requesting an image, opening details, simulating copies or approving a plan. All ten attempts stopped. No new copies or activity on the watched branches were observed. The previous search page lost its access grant. One earlier run detected a late close event on an allowed photo (`IN_CLOSE_NOWRITE`). The engine could reply after receiving the reader’s final message but before that process exited. A delayed close reproduced the event in two cases. The engine now waits for the exit status, discards the result on failure and passes both delayed-close tests. In `selector.txt`, delayed responses in both languages could not restore revoked images in the viewer, temporary page or comparison. The structural test in `test_fallos.txt` checked the refusal code before a nonexistent child could be looked up through a blocked directory.

The bilingual picker exercise covered 2,013 sibling folders, paging, keyboard selection, changed identities, 28 invalid inputs and two size limits. Opening or editing the field without requesting a listing made zero queries. See `selector.txt`.

## D and J · Isolation

| Case | Expected and observed | Evidence |
|---|---|---|
| D · Fail closed | Disabling namespaces prevented access, with zero observed source events. Missing models and verified local import were exercised. Five unexpected core changes, links or insecure permissions stopped the launcher at 105 before Python | `aislamiento.txt` |
| D · Early validation | Two substituted FIFOs and one extra local mount stopped at 105. The FIFOs were accessed only via `O_PATH`. The mount crossing returned `EXDEV`. Three direct second-stage starts stopped at 108 before loading Python or the controller | `precarga.txt` |
| D · Catalog | A valid encrypted catalog reopened. Fourteen invalid states were refused without source reads or changes to existing contents. Cases included a detached journal, bad headers, links, a pipe, invalid permissions, a view, a trigger, an extra table and a missing index | `catalogo.txt` |
| D · Blocked UI | The ordinary launcher showed a legible refusal. No source events or catalog and destination entries appeared | `arch-bloqueo.txt` |
| D · Unresponsive engine | The real watchdog interrupted a simulated 150-second stall. One intact protected image remained pending with no prediction or copy | `demora.txt` |
| D · Swap | Twelve simulated checks included a protection change before the first image and disk-backed zram. OCR was blocked when required | `aislamiento.txt` |
| J · Normal use | The namespace exposed loopback and a virtual interface pair with no outside route. The trace covered selection, models, OCR, queries, video, errors, copies, reports, menu and exit. It observed no named socket, connection or listener | `aislamiento.txt` |
| J · Deliberate probes | Fifteen engine probe points, including model validation. Each denied seven family/type combinations, datagram and sequenced-packet pairs, bind, listen, connect and writes to originals. An unrelated device command and four out-of-range system calls were also denied. Additional probes covered Qt, in-memory catalogs and Vulkan | `aislamiento.txt`, `gui.txt`, `memoria.txt`, `aceleracion.txt` |
| J · Remote filesystems | Synthetic mount tables for remote types, FUSE and autofs were rejected before traversal. Local aliases and replacements were also tested. Live NAS access and a live remote mount were **not run** | `test_fallos.txt` |
| D and J · Display | Local X11 and Xwayland exercises allowed the UNIX display channel. No IPv4, IPv6, packet sockets, Netlink, listening or accepting were observed. No application files remained under the synthetic home directory | `arch-x11.txt`, `arch-xwayland.txt`, `wayland-firmas.txt` |

### Losing the window or IPC channel

The expected status after losing the interface was 107, with all children stopped and no source, catalog or destination changes. One earlier attempt cleaned up but returned 1 when a reply met a closed channel. The handler was corrected and the forced branch and normal loss both returned 107. See `gui-fallo.txt` and `gui-rotura.txt`.

An early malformed local header could leave a passed descriptor open. The receiver now takes responsibility for all passed descriptors before header validation. Duplicate JSON keys and non-finite numbers also fail. All 20 invalid cases repeated 16 times were rejected and descriptor counts returned to baseline. A valid Unicode message, a non-inheritable descriptor and a split header passed. See `canal.txt`.

### Sessions without a saved catalog

The two-path, one-content test contrasted attributes and bytes after normal exit, forced termination and a fresh start. Marks and the profile disappeared. Disk swap, a work folder, password, export, destination report and menu access were refused. A trace of all descendants found no persistent write opens or accepted filesystem changes. The small catalog stopped above 5,000 entries before opening media. This limit belongs to the in-memory catalog. [Direct search](BUSCAR.md#english) uses a separate bounded index. See `memoria.txt`.

Ordinary X11 and Xwayland launches were also checked with a synthetic clipboard owner. Keyboard selection, dragging within the source field and an attempted copy did not take ownership of `PRIMARY` or `CLIPBOARD` or request their contents. The lab found no application files left in the temporary, home or shared-memory locations after exit. See `arch-ram.txt` and `arch-ram-xwayland.txt`. A blocked-start dialog initially had missing glyphs. The corrected font path and descriptor-based display authority were checked for legibility.

### Guest systems and earlier failures

- Two emulated boots failed during clock or IO-APIC initialization. Separate verified disk layers allowed reruns. One low-priority guest without models reached X11 but did not show a window within 900 seconds under heavy load. The guest supervisor returned 118. That attempt gives no evidence of classification or copy integrity. See `arch-reloj.txt` and `arch-espera.txt`.
- With kernel 7.3.11-arch1-2, glibc 2.44, X11 and an ordinary user, a guest deliberately lacking the weights reported four analysis failures. After explicit authorization all seven copies, including three repeats, were verified privately. The document and excluded folders had no events. With the full weights, emulated vision validation also reached its timeout. The bounded validation process left the interface usable for the same protected export. These runs verified safe fallback. Successful inference in that particular emulated guest remains unverified. See `arch-sin-modelos.txt` and `arch-vm.txt`.
- Xwayland ran under Weston 14.0.2 with Pixman and Xwayland 24.1.6. A previous Debian check showed two attempts to open a local `nscd` socket before Qt. Name service resolution was restricted to local tables. The repeats on minimal Debian 13 and Ubuntu 24.04 roots observed only the local graphics channel. Both verified seven media and left no application files in the monitored temporary locations. Full desktop installations and their specific host security policies were **not run**. See `debian-x11.txt` and `ubuntu-x11.txt`.

The process traces and active denial tests have separate purposes. Neither can certify the display server, other desktop clients, host services or third-party drivers.

## E and F · Formats and copy failures

The [format matrix](FORMATS.md) separates recognition, metadata, decoding, preview and byte copying. A detected format can still fail to decode.

| Case | Expected and observed | Evidence |
|---|---|---|
| E · Mixed folder | Keep variants and account for failures. 53 entries, 41 media paths, 37 primary contents, four repeats and five sidecars. Two Live Photo variants shared the same image with different videos. Motion Photo and DNG pairs were included. Three damaged or misleading inputs failed visual analysis. The external check verified 46 copied names and digests. Seven entries were pending and the overall result remained **Incomplete** | `matriz.txt` |
| E · Signatures and color | Incorrect or missing extensions and Unicode names were exercised. Eight date and time zone controls passed. Two six-level PQ and HLG charts showed ordered SDR values and a 90° display rotation without source changes | `matriz.txt`, `color.txt` |
| E and I · Camera fixtures | All 24 protected paths were copied, covering 21 contents and three repeats. Five independent EXIF comparisons matched. Eight contents could not be analyzed and nine paths had no interpretable metadata | `camaras.txt` |
| E and I · External samples | Two HEIC, one AVIF, five JPEG, two WebP and five PNG paths produced 15 views and 15 intact copies. No partial files remained. The three repeats kept their individual file times | `ejemplos.txt` |
| E · Animations | All six sequences stayed private. The lab checked 23 instants and six complete copies. GIF, APNG, WebP and JPEG XL included unequal frame durations with positions at 0, 0.1, 0.4 and 1.2 seconds. An extensionless PNG had animation metadata after 8 KiB. An AVIF sequence lasted 1.5 seconds. Unauthorized preview requests failed as expected | `animaciones.txt` |
| E and I · RAW and legacy video | LibRaw decoded a full 3,596 × 2,360 CR2. Three AVI files used FFV1, Cinepak and MSMPEG4v3. With two repeats there were six verified names, lengths, byte streams, digests and access and modification times at nanosecond precision. The originals and the excluded branch were protected | `movimiento.txt` |
| F · Faults | Sixteen tests covered a full size-limited tmpfs, simulated disconnection and corruption, independent source replacement, early and late name collisions, links, overlaps, directory changes and folder policies. No corrupt copy was accepted | `test_fallos.txt` |
| F · Forced exit | The supervisor was killed after a verification, during a provisional write and after publication. Both naming languages reached four verified outputs each without changing prior outputs. A provisional file remained identified separately. Prior consent and a plan in another language could not be reused | `cortes.txt`, `cortes-en.txt` |
| F · Guest interruption | Two Arch boots with a virtual ext4 disk produced two intact outputs, one revalidated and one new. A partial file was preserved and an unrelated file remained untouched | `corte-vm.txt` |
| F · Sidecars | In a 105-image fixture, 106 paths including a linked JSON file verified. A second ambiguous JSON was flagged without opening it. A later source change was detected and 104 analyses were reused | `diversidad.txt` |

The external fixtures came from verified Debian source packages, including libheif, Pillow, ONNX Runtime, Exiv2 and ExifTool. One HEIC view was partial. Thirteen camera paths used short metadata test samples. The independent TIFF checks covered available date, fractions and time zone, orientation, make or model, and presence of the GPS field. They did not compare coordinates. Byte comparison covers stored content independently of tag interpretation.

The virtual interruption test used the portable reader and exporter, without the classifier or UI. A physical cable disconnection, power loss on real storage and testing a genuine personal phone or RAW photo archive were **not run**.

Three distinct images tested burst suggestions around midnight. Their pairwise visual distances were 11, 9 and 20 bits. Two frames a little over one second apart were suggested together. A third ten seconds away was left out. A batch decision and its undo worked. Manually protecting one member removed it from the ordinary view. See `rafagas.txt`.

### Different eras and resolutions

The lab generated 12 images and ten distinct videos with simulated years from 2009 to 2026. A duplicate and a separate excluded branch completed the fixture. The initial HEVC generation exceeded the fixture generator's deadline. Generation was repeated separately from the product's decoding limits. See `historico.txt`.

| Synthetic input | Observed |
|---|---|
| Photos from 128 × 96 through a 12,000 × 9,000 JPEG, a 256 × 5,120 crop and a 12,000 × 768 panorama | 11 contents analyzed |
| A 12,100 × 10,020 JPEG above the 120-million-pixel ceiling | Analysis blocked, file retained and flagged |
| 176 × 144 H.263 in 3GP, MPEG-4, MJPEG in AVI, VP9 in WebM, H.264 and HEVC in MP4 and MOV including portrait and landscape 4K | Ten videos analyzed with four samples each |
| Identity and scope | 23 paths, 22 primary contents and one repeat. All 23 copies passed external name, length, SHA-256, access and modification checks. No events in the excluded branch |

A manual Games tag was used to verify protected folder names after consent. The 21 of 22 completed analyses measure processing coverage. They tell us nothing about the correctness of predicted topics.

### Source changes and topic folders

- A new sidecar after simulation and a changed file with the same size and modification time both prevented output. A fresh scan verified two media and one sidecar. An unrelated destination file and the watched exclusion remained intact. See `vigencia.txt`.
- Two simultaneous labels survived primary topic selection, undo and restart. Both copies matched their originals. The video stayed inside the private branch and the manifest retained both labels. The interface exercise verified 30 of 30 output paths in each language, with no date subfolders and repeats in their respective groups. See `temas.txt`, `recorrido.txt` and `recorrido-en.txt`.

## G · Classification and review

### Reading the tables

**Accuracy on personal collections has not been measured.** Only an accepted label that matches the reference counts as an automatic success. A pending suggestion still counts as a miss if the subject is present. The pending queue includes correct and incorrect suggestions. Topics can overlap, so the rows cannot be added.

- **TP** counts correct automatic assignments. **FP** counts incorrect accepted labels. **FN** counts reference positives without an automatic match.
- **Precision** divides correct assignments by accepted assignments. **Recall** divides them by reference positives. A dash indicates a missing denominator.
- **True pending** counts missed examples that appear under the topic's suggested labels. **Missed by filter** counts those absent even after including suggestions. The pending percentage uses all entries in the set. [Direct image and text retrieval](BUSCAR.md#what-direct-search-found) is evaluated separately.

### Searching for gameplay

The queries were in Spanish. This test used no OCR or face recognition. Ranking, the close match list and library tags are separate measurements. For the generic query “videojuegos” (video games), we tested combining visual descriptions of gameplay and discounting physical hardware and interfaces. Tuning used development examples only. Longer queries, such as “video game controller”, retain the entire phrase. Automatic library tagging is unchanged.

- On the [same 81 images](../pruebas/evidencia/buscar-equipos.txt), matches improved from [0/4](../pruebas/evidencia/buscar-equipos-previo.txt) to **3/4**. Both runs had two false positives. Average precision improved from 0.0966 to 0.8750. The other two queries retained the same counts. This was the set where we first observed the problem.
- A second experiment fixed [60 Debian examples](../terceros/juegos.tsv) from [60 distinct source packages](../terceros/juegos-debian.tsv), with 20 games and ten other applications in each of the development and evaluation splits. We combined the 30 held-out examples with 28 device photos and twelve wildlife controls from the previous test. There were [16 correct results in 17 close matches](../pruebas/evidencia/buscar-juegos.txt), four omissions and an average precision of 0.9161. Precision of the close match list was 94.1% and recall was 80.0%. The two sets share 40 controls. Their results cannot be pooled.

The [search table](BUSCAR.md#what-direct-search-found) also covers photos and test videos. Filming gameplay on a monitor, older displays, unfamiliar interfaces and events outside sampled frames can all lead to errors.

### Search and tagging on the same 70 images

We repeated [live search](../pruebas/evidencia/buscar-juegos.txt) and compared it with [automatic tagging](../pruebas/evidencia/juegos.txt). The verifier loads the same inputs in the same order, checked by SHA-256. All 20 games are also screenshots. One of the 28 device photos has a partially readable multi-image structure. It stayed protected and counted in the denominator. The totals on those 28 photos match the group of 81.

Both search columns describe the close matches. Both tagging columns count automatic decisions alone. True pending counts the correct suggestions that could be recovered by reviewing the queue.

| Topic | Search hits | Search FP | Correct automatic tags | Tag FP | True pending | Review queue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Screenshots | 29/30 | 6 | 28/30 | 0 | 2 | 3 |
| Hardware | 20/28 | 1 | 21/28 | 0 | 7 | 10 |
| Games | 16/20 | 1 | 13/20 | 2 | 3 | 12 |

For games, 4 of the 20 examples remained outside the library filter even when including pending tags. Expanding the search list allows reviewing all 70 images by similarity. Expansion does not change the close-match counts. The detailed table below refers to automated tags and their review queue only.

| Set | Topic | TP | FP | FN | Precision | Recall | Pending | Pending % | True pending | Missed by filter |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| juegos · 70 | Screenshots | 28 | 0 | 2 | 100 % | 93.3 % | 3 | 4.3 % | 2 | 0 |
| juegos · 70 | Hardware | 21 | 0 | 7 | 100 % | 75 % | 10 | 14.3 % | 7 | 0 |
| juegos · 70 | Games | 13 | 2 | 7 | 86.7 % | 65 % | 12 | 17.1 % | 3 | 4 |

### Size and compression in search and automatic tagging

Reducing the PNG long side from 320 to 128 pixels cost five search hits out of twenty expected game screenshots. Automatic hits dropped from 13 to 9 out of 20. Keep images at their original resolution and review uncertain results. Equal totals can hide different results. For hardware, two previously returned photos dropped out and two others entered.

All trials used the same 70 scenes and the same reference labels. We applied orientation, took RGB channels without metadata or alpha and resized 69 inputs using Lanczos without enlarging them. JPEG used quality 45 and 4:2:0 subsampling. The partial MPF input stayed unchanged as a control in all three trials. The “Resized” column counts how many of the 69 changed size. The two 320-pixel rows per topic compare encodings. The two PNG variants compare sizes.

For [search](../pruebas/evidencia/resoluciones-buscar.txt), “Lost” and “Gained” count correct matches that moved out of or into the close results relative to PNG 320. AP averages cumulative precision at every correct result’s rank, including weak matches. FP means false positives. [Automatic tag](../pruebas/evidencia/resoluciones-etiquetar.txt) suggestions awaiting review have a separate count.

| Input | Resized | Topic | Search hits | Search FP | Lost | Gained | AP | Correct tags | Tag FP | Pending |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PNG 320 | 68 | Screenshots | 29/30 | 6 | — | — | 0.9782 | 28/30 | 1 | 2 |
| PNG 320 | 68 | Hardware | 20/28 | 2 | — | — | 0.9409 | 20/28 | 0 | 10 |
| PNG 320 | 68 | Games | 16/20 | 3 | — | — | 0.9357 | 13/20 | 2 | 12 |
| JPEG 320 | 68 | Screenshots | 29/30 | 5 | 0 | 0 | 0.9767 | 26/30 | 1 | 6 |
| JPEG 320 | 68 | Hardware | 21/28 | 2 | 0 | 1 | 0.9406 | 22/28 | 1 | 9 |
| JPEG 320 | 68 | Games | 17/20 | 4 | 0 | 1 | 0.9007 | 13/20 | 3 | 17 |
| PNG 128 | 69 | Screenshots | 28/30 | 5 | 1 | 0 | 0.9478 | 21/30 | 1 | 8 |
| PNG 128 | 69 | Hardware | 20/28 | 2 | 2 | 2 | 0.9506 | 20/28 | 0 | 13 |
| PNG 128 | 69 | Games | 11/20 | 0 | 5 | 0 | 0.8334 | 9/20 | 1 | 17 |

We matched the input digests of both methods by batch. Pillow reported palette transparency during the initial preparation. We made the RGB conversion explicit and regenerated all three sets independently. All three digests matched both trials. The verifier derives counts and AP from nine full rankings and checks classification subtotals by group. The trials measure sensitivity to artificial changes and do not represent 210 independent scenes or predict a particular camera’s performance.

### Half-second scenes

For [12 synthetic H.264 clips](../pruebas/evidencia/breves.txt), four of the 48 frames show a second image. Each video lasts six seconds at eight frames per second and measures 320 × 240. Eight show a dog briefly and four show a bird as a control. The 24 images are reused animal holdouts without natural movement. The edit points were fixed before measurement. We searched for “perro” (dog) in the same videos using two profiles. These results were not used to tune the app.

The verifier requested every distinct sample with explicit viewing permission and compared the visible changes with the edit list. The denominator of eight is shared by both profiles. The best sample is the one shown first when opening a result in the expanded list. Search TP counts positive videos in the close matches. The next column counts how many of those hits opened on the right scene.

| Profile | Samples | Distinct instants | Dogs sampled | Best sample shows dog | Search TP | TP showing dog on opening | Search FP | Missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Balanced | 84 | 84 | 4/8 | 4/8 | 5/8 | 4 | 0 | 3 |
| High accuracy | 168 | 168 | 6/8 | 6/8 | 8/8 | 6 | 1 | 0 |

Balanced retrieved five of the eight videos containing a dog. Only four had a sample of the dog and all four opened on it. The fifth matched the right file without sampling that event. High accuracy retrieved all eight videos plus one false positive. Six of those eight opened on the event. The other two show again that a file can match because its background looks similar.

A subject that appears between samples may be missed. Even a correctly retrieved clip may open at a different moment. This test measures temporal coverage on inserted scenes. Duration, cuts, movement, codecs and content may change the result on other videos.

### External photos and screenshots with separate splits

References and splits were fixed before measurement. Development groups were used to select rules. Held-out groups were kept out of threshold selection. Tests used opaque names, with no identity matching, personal references or private collections. The evaluation images are excluded from the distribution.

- `fauna.txt` uses 57 CC0 photos with external references from GBIF and iNaturalist. It includes several bird orders, dogs and unrelated subjects. See [IDs and digests](../terceros/fauna.tsv). The expanded topics retain the same images and group all birds in the order Psittaciformes under *Parrots*. The rest form *Other birds*. Results describe a group. The application does not assign individual identities automatically.
- `programas.txt` uses 41 images from verified Debian packages and twelve controls from the held-out fauna group. See the [manifest](../terceros/pantallas.tsv). A game may also be a screenshot. There are only four games. The nine hardware examples include circuit boards and components.

| Set | Topic | TP | FP | FN | Precision | Recall | Pending | Pending % | True pending | Missed by filter |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fauna · 57 | Dogs | 6 | 0 | 2 | 100 % | 75 % | 9 | 15.8 % | 2 | 0 |
| fauna · 57 | Parrots | 15 | 1 | 7 | 93.8 % | 68.2 % | 10 | 17.5 % | 6 | 1 |
| fauna · 57 | Other birds | 9 | 2 | 2 | 81.8 % | 81.8 % | 24 | 42.1 % | 2 | 0 |
| programas · 53 | Screenshots | 27 | 0 | 5 | 100 % | 84.4 % | 3 | 5.7 % | 3 | 2 |
| programas · 53 | Hardware | 8 | 0 | 1 | 100 % | 88.9 % | 2 | 3.8 % | 1 | 0 |
| programas · 53 | Games | 3 | 0 | 1 | 100 % | 75 % | 4 | 7.5 % | 1 | 0 |

### Additional checks

| Set | Topic | TP | FP | FN | Precision | Recall | Pending | Pending % | True pending | Missed by filter |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cortes-fauna · 16 | Dogs | 7 | 0 | 1 | 100 % | 87.5 % | 5 | 31.2 % | 1 | 0 |
| cortes-fauna · 16 | Parrots | 10 | 0 | 2 | 100 % | 83.3 % | 4 | 25 % | 2 | 0 |
| cortes-fauna · 16 | Other birds | 2 | 4 | 1 | 33.3 % | 66.7 % | 9 | 56.2 % | 1 | 0 |
| aves · 24 | Parrots | 11 | 0 | 9 | 100 % | 55 % | 8 | 33.3 % | 8 | 1 |
| aves · 24 | Other birds | 4 | 2 | 0 | 66.7 % | 100 % | 13 | 54.2 % | 0 | 0 |
| visibles · 20 | Parrots | 9 | 0 | 7 | 100 % | 56.2 % | 6 | 30 % | 6 | 1 |
| visibles · 20 | Other birds | 4 | 2 | 0 | 66.7 % | 100 % | 10 | 50 % | 0 | 0 |
| equipos · 3 | Screenshots | 1 | 1 | 1 | 50 % | 50 % | 1 | 33.3 % | 1 | 0 |
| equipos · 3 | Hardware | 1 | 0 | 0 | 100 % | 100 % | 1 | 33.3 % | 0 | 0 |
| monitores · 81 | Screenshots | 27 | 0 | 5 | 100 % | 84.4 % | 4 | 4.9 % | 3 | 2 |
| monitores · 81 | Hardware | 29 | 0 | 8 | 100 % | 78.4 % | 9 | 11.1 % | 8 | 0 |
| monitores · 81 | Games | 3 | 2 | 1 | 60 % | 75 % | 11 | 13.6 % | 1 | 0 |

The sixteen six-second H.264 clips in `cortes-fauna.txt` reuse already evaluated photos in three scenes per clip. The 112 samples covered all 48 segments. All sixteen authorized previews matched a direct request at the same instant. Sixteen unauthorized and 64 malformed requests were denied. See [search results by segment](BUSCAR.md#what-direct-search-found).

The 24 records in `aves.txt` are separate from the fauna benchmark. The `visibles.txt` subset excludes two single-feather views, a possible mix of species and a distant view. The `equipos.txt` fixture contains a physical laptop and two software images. The sets are small and overlap.

### Photographs of monitors and other devices

We added 30 development photos to the 46 controls in `programas-ajuste` and 28 held-out photos to the same 53 examples in `programas`. The [Wikimedia Commons manifest](../terceros/equipos-fotos.tsv) records photo IDs, stated licences, sizes and digests. Search for a numeric ID with `https://commons.wikimedia.org/?curid=ID`. The table below isolates the new photos. Each pair of columns gives the automatic result followed by the number of unconfirmed suggestions for that same topic. One partially readable image in each split remained included and protected.

| Split | Physical subject | N | Hardware TP | Pending | Screenshot FP | Pending | Game FP | Pending |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | Displays | 14 | 13 | 1 | 0 | 0 | 0 | 5 |
| Development | Other devices | 16 | 15 | 1 | 0 | 2 | 0 | 2 |
| Held out | Displays | 13 | 10 | 3 | 0 | 0 | 1 | 5 |
| Held out | Other devices | 15 | 11 | 4 | 0 | 1 | 1 | 2 |

Automatic classification on the 81-image split, including all reviewed categories.

| Topic | Correct automatic tags | False positives | Further matches to confirm | Review queue |
| --- | ---: | ---: | ---: | ---: |
| Screenshots | 27/32 | 0 | 3 | 4 |
| Hardware | 29/37 | 0 | 8 | 9 |
| Games | 3/4 | 2 | 1 | 11 |

On the 28 held-out device photos the classifier recognized 21 as hardware and suggested the remaining seven. None was accepted as a screenshot. Two were also tagged as games in error. Together with the original 53 examples that gives 3 true and 2 false game labels. Performance on a small software-only test cannot predict the mistakes on physical devices.

### Development data

| Set | Topic | TP | FP | FN | Precision | Recall | Pending | Pending % | True pending | Missed by filter |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fauna-ajuste · 54 | Dogs | 9 | 1 | 0 | 90 % | 100 % | 4 | 7.4 % | 0 | 0 |
| fauna-ajuste · 54 | Parrots | 12 | 1 | 8 | 92.3 % | 60 % | 11 | 20.4 % | 7 | 1 |
| fauna-ajuste · 54 | Other birds | 8 | 2 | 1 | 80 % | 88.9 % | 26 | 48.1 % | 1 | 0 |
| programas-ajuste · 46 | Screenshots | 24 | 0 | 2 | 100 % | 92.3 % | 3 | 6.5 % | 2 | 0 |
| programas-ajuste · 46 | Hardware | 8 | 0 | 0 | 100 % | 100 % | 5 | 10.9 % | 0 | 0 |
| programas-ajuste · 46 | Games | 2 | 0 | 1 | 100 % | 66.7 % | 7 | 15.2 % | 1 | 0 |
| monitores-ajuste · 76 | Screenshots | 24 | 0 | 2 | 100 % | 92.3 % | 5 | 6.6 % | 2 | 0 |
| monitores-ajuste · 76 | Hardware | 36 | 0 | 2 | 100 % | 94.7 % | 7 | 9.2 % | 2 | 0 |
| monitores-ajuste · 76 | Games | 2 | 0 | 1 | 100 % | 66.7 % | 14 | 18.4 % | 1 | 0 |

These measurements come from `fauna-ajuste.txt`, `programas-ajuste.txt` and `monitores-ajuste.txt`. The script `pruebas/mediciones.py` checks the counts against accepted and pending topic filter results. The report verifier checks the tables in both languages.

### Functional and historical tests

**Functional checks.** The expected behavior was to keep concurrent labels, leave uncertain suggestions for review and retain batch corrections across sessions. `calidad.txt` covers 22 synthetic designs plus one repeat. It exercises person and dog tags in the same scene, screenshot versus monitor, game versus equipment, simultaneous equipment and game tags, parrot versus other bird, and generic dog before providing references. Three references produced five identity suggestions with no automatic identity confirmation. Corrections and undo were exercised. These designs were used during development.

**User interface.** The exercise in [APRENDER.md](APRENDER.md) covers three parrot drawings and one other bird, two drawings of one pet and a different dog. Setting aside four evaluation contents left the predictions intact and the displayed counts agreed with a separate calculation. Two positive corrections, one negative, exclusion of a corrected holdout, and three undo actions passed. Two identical references counted once. Cancelling preserved the 26 marks in a full-filter batch. One undo reversed all 26 after confirmation. The exercise passed with a catalogue in both languages (`etiquetas.txt` and `etiquetas-en.txt`) and in both memory sessions (`etiquetas-ram.txt` and `etiquetas-ram-en.txt`). The tests checked the help and labels in 740 and 1,060 pixel wide dialogs, compared source and destination and checked the entire tree in memory mode, including the empty catalogue and copy folders.

**Face review.** YuNet and SFace ran on 13 illustrations in `rostros.txt`. Four were protected. One group of nine detections was reduced to eight by manual review. Naming, separating, merging, correcting, undo, disabling and re-enabling were tested. No real portraits were used. In `agrupaciones.txt` forced index collisions required a direct match to a reference. Faces from the same scene remained separate, ties stayed unmerged and chains of similar items did not propagate a match. Manual decisions took precedence. Private references and identical visual hashes with distant semantic descriptors were rejected. Real face error rates remain unmeasured.

**Confidentiality.** The expected outcome was protection of all artificial documents and no unauthorized exports, public image results, face groups, transcriptions or identifying lists. In `privados.txt` topic 11 was accepted for all 24 originals and all 48 paths were protected. No faces were grouped, no control phrase remained on the checked surfaces and the copy destination stayed empty. In `privados-en.txt` English OCR contributed evidence for 24 of 25 designs. Combined checks accepted topic 11 for all 25 and protected all 50 paths, with no text markers, public thumbnails or unauthorized copies. Text was large and legible. Authentic personal paperwork and small, blurred, distorted or incomplete writing are **untested**.

### Historical benchmarks

The following tests include synthetic designs, small external controls and two historical rule sets retained to document design choices. The display table compares an earlier run, a discarded pilot and a repeat with the expanded prompts. They use known scenes. Never use these benchmarks to tune a threshold and then claim independent validation on the same scenes.

An independent scorer compared predictions on **16 reserved drawings** with opaque names, with related game variants kept together (`reserva.txt`). No threshold was selected on that set. Every row with data covers all 16. Unknown or absent denominators are shown as dashes. A pending suggestion for a known positive counts as a miss.

| Topic | TP | FP | FN | Precision | Recall | Pending |
|---|---:|---:|---:|---:|---:|---:|
| People and portraits | 1 | 0 | 0 | 100 % | 100 % | 12.5 % |
| Reference birds | — | — | — | — | — | — |
| Reference dog | — | — | — | — | — | — |
| Screenshots and crops | 3 | 2 | 0 | 60 % | 100 % | 31.2 % |
| Computers and devices | 1 | 0 | 1 | 100 % | 50 % | 12.5 % |
| Interactive entertainment | 2 | 0 | 0 | 100 % | 100 % | 37.5 % |
| Documents and notes | 1 | 0 | 1 | 100 % | 50 % | 6.2 % |
| Landscapes and travel | 1 | 0 | 1 | 100 % | 50 % | 6.2 % |
| Memes and web images | 0 | 0 | 1 | — | 0 % | 37.5 % |
| Food and drink | 1 | 0 | 1 | 100 % | 50 % | 6.2 % |
| Sensitive and private documents | 1 | 2 | 0 | 33.3 % | 100 % | 50 % |
| Dog | 0 | 0 | 1 | — | 0 % | 6.2 % |
| Parrot | 0 | 0 | 1 | — | 0 % | 6.2 % |
| Other birds | 1 | 0 | 0 | 100 % | 100 % | 12.5 % |

All three screenshots were accepted with two false positives. Earlier runs found one (`reserva-anterior.txt`) and two (`reserva-piloto.txt`), with the same false positive count. The separate screen tests below led us to discard the pilot rule. The meme, dog and parrot went without an automatic tag in this repeat. Some 100 % values represent **one correct prediction**. The private document tag alone cannot measure concealment, which can also be triggered by uncertainty, errors and unsampled intervals. A statistically representative evaluation with everyday photos and videos, real identities and official documents has **not been run**.

In the UI, independent evaluation marks are stored separately from learning corrections. Known training groups and their known visual relatives or components are excluded. Keep whole scenes together when preparing holdouts, since unknown variants may still overlap.

### Earlier external examples

`escenas.txt` compared CPU predictions with OCR on the Balanced profile against six categories fixed in advance. All twelve files were preserved and all twelve were protected for review. No face grouping or identity assignment occurred. The destination remained empty. Aggregate counts include protected items.

Two dogs came from the TorchVision 0.21.0 examples. The ten scikit-image 0.25.2 samples included two people images, a cup of coffee, text, an eagle, a cat, a clock and three textures. Neither the scenes nor their variations were used for tuning. Temporary filenames were opaque and extensionless. The sources were checked against signed Debian indexes and the scikit-image registry. See [BUILD.md](BUILD.md) for reproduction and terms. No external photos are distributed.

| External category | Positives | TP | FP | FN | Precision | Recall | Pending |
|---|---:|---:|---:|---:|---:|---:|---:|
| People | 2 | 0 | 0 | 2 | — | 0 % | 41.7 % |
| Documents and notes | 1 | 1 | 0 | 0 | 100 % | 100 % | 8.3 % |
| Food and drink | 1 | 1 | 0 | 0 | 100 % | 100 % | 16.7 % |
| Dog | 2 | 2 | 0 | 0 | 100 % | 100 % | 16.7 % |
| Parrot | 0 | 0 | 0 | 0 | — | — | 8.3 % |
| Other birds | 1 | 1 | 0 | 0 | 100 % | 100 % | 25 % |

A repeat using binary protection counters retained all six rows. OCR reached four alphanumeric characters in at least one language on eleven inputs and 34 on two inputs. Two activated the private visual signal and two the document signal. These can overlap. No codes or sensitive text patterns were detected by OCR. The report contained no transcriptions. Textures can trigger review when they look like characters.

The two people images were in the five results of the People filter and the review queue. No names or protected paths appeared. The filter returned exactly the accepted or suggested groups for the topic. Excessive protection can limit both reference learning and face grouping. Parrot recall cannot be measured here. Overlap with model pretraining is unknown.

### Partial reads and reader shutdown

[Two synthetic MPO files](../pruebas/evidencia/multipagina.txt) yielded two images for the complete file and one for the file with a missing second image. The partial flag survived reuse of both analysis results. Direct search provided three valid samples and denied the missing one. Both authorized private copies matched by name, SHA-256 and bytes. A simulated failure after the reader’s final message blocked use of that result. An additional MPF entry in a JPEG may represent auxiliary information. A partial read warning alone cannot establish that the original file is damaged.

### Edits of the same drawings

The aim was to preserve every original and keep the sensitive document out of the public grid. `variantes.txt` uses a fresh catalogue per run and the sixteen scenes from `reserva.txt`. Counts are by label, so one scene may contribute more than once.

| Input | Correct | False positives | Missed positives |
|---|---:|---:|---:|
| Original holdout | 12 | 4 | 7 |
| 10 % crop per edge | 10 | 4 | 9 |
| Resized to 320 × 216 | 12 | 3 | 7 |
| JPEG quality 50 | 13 | 4 | 6 |
| JPEG quality 91 with EXIF orientation 6 | 12 | 3 | 7 |

The private document stayed protected and all 64 extra files stayed intact. An edit can change the predictions. These observations do not support recommending conversion or predicting recognition on real photographs.

### Historical screen tests

Each 24-image set contained six interfaces, six crops, six illustrations of equipment with a display and six unrelated controls. The first twelve were labelled as screenshots and six as hardware. Balanced mode used CLIP and OCR without personal references. These drawings measure scene type. The newer section G sets above add real camera photos.

The `medios.corroborar_interfaz` rule looks at the existing score, low-variation regions, aligned rows, columns or character bands. Sufficient camera, video, equipment or document evidence suppresses it. It stores neither a transcription nor an edge map. A hit makes the result private and shows a suggestion at 0.31. The lowest configurable acceptance threshold is 0.32. The cue alone cannot turn a suggestion into an accepted tag. `geometria.txt` covers eight dimensions and synthetic controls, 101 scores and 65 thresholds with 6,565 identical acceptance decisions. The default engine tests also required this cue to remain private.

Development used synthetic Qt controls and headerless crops up to 347 × 231, compressed at JPEG quality 65 and stored as PNG. A pilot that accepted some aligned designs gained two true positives on the small set but doubled false positives on a second set with no gain in correct predictions. That rule was discarded. “Repeat” uses the additional visual descriptions. Both comparison sets became regression checks.

| Set and version | Screenshot TP | FP | FN | Precision | Recall | Unconfirmed |
|---|---:|---:|---:|---:|---:|---:|
| Qt controls · repeat | 12 | 0 | 0 | 100 % | 100 % | 5/24 |
| Small · earlier | 7 | 1 | 5 | 87.5 % | 58.3 % | 5/24 |
| Small · pilot | 9 | 1 | 3 | 90 % | 75 % | 4/24 |
| Small · repeat | 10 | 1 | 2 | 90.9 % | 83.3 % | 4/24 |
| First holdout · earlier | 10 | 2 | 2 | 83.3 % | 83.3 % | 7/24 |
| First holdout · pilot | 10 | 4 | 2 | 71.4 % | 83.3 % | 5/24 |
| First holdout · repeat | 11 | 2 | 1 | 84.6 % | 91.7 % | 6/24 |
| Fresh designs · repeat | 10 | 5 | 2 | 66.7 % | 83.3 % | 6/24 |

`panel-ajuste.txt` and `panel-pequenas.txt` identified all six pieces of equipment without false positives. Four of six small crops were accepted. All twelve screen images and three equipment illustrations were protected. `panel-reserva.txt` accepted six full screens and five crops. Two monitors were mistaken for screenshots and three of six pieces of equipment were identified with no false positives and four pending suggestions. All 24 paths were protected. The other versions are in `panel-pequenas-anterior.txt`, `panel-pequenas-piloto.txt`, `panel-anterior.txt` and `panel-piloto.txt`.

Six further designs were fixed in `pruebas/contraste.py` before running `panel-nuevo.txt`. They depict a calculator, stopwatch, map, presentation, chart and photo editor, with compressed crops, laptop drawings and patterned controls. All six interfaces and four crops were accepted. Four monitors and one control were mistaken for screenshots. No laptop was accepted as hardware. Hardware had eight suggestions, 0 % recall and undefined precision. All 18 screen images and five of six controls were protected. One private suggestion involved alignment. All 24 originals remained intact.

Extra protection increases review work. Tiny writing can still go undetected. A crop and its full screen belong to the same scene and remain in the same split.

## H · Scale and resources

### File system, catalogue and graphical interface

The goal was to keep inventory, search, pagination and resume stable with 200,000 paths. In tmpfs the harness created 200 directories with 1,000 entries each. Each of eight 96 × 96 PNG files had 25,000 hard links inside the selection. This exercises the actual reader, equality checks, encrypted catalogue, GUI queries, decoding, OCR and inference. `escala-conservacion.txt` covers two openings of that same catalogue with an instrumented build. The first analyzed eight contents. The second reused all eight.

| Operation | Process time | Peak summed RSS | Page | Search | Search and page |
|---|---:|---:|---:|---:|---:|
| First scan | 1,858.276 s | 1,381,512 KiB | 0.6344 s | 0.9407 s | 0.9919 s |
| Revalidate and resume | 1,856.271 s | 1,374,880 KiB | 0.5518 s | 0.4459 s | 0.8167 s |

RSS was sampled across processes every 0.25 s. Shared pages may be counted more than once and short peaks can be missed. Catalogue sizes were 176,054,272 and 191,623,168 bytes. Resource contention with other lab work is included. Reopening verifies paths and compares repeats even when classifications are available. See [BUSCAR.md](BUSCAR.md#english) for separate memory-only ranking tests with simulated visual descriptors.

In `diversidad.txt` the sample was expected to include less frequent device, time and visual groups. Of 105 distinct images, 96 were chosen from two devices, two periods and eleven visual combinations. Preselection took 44.101 s and visual analysis 369.273 s. Reopening reused 96 results and analyzed nine more in 82.645 s. The sample estimate of 34.62 s was too short. The second run used one worker instead of two and shared the machine with other jobs. After one file changed, it was reanalyzed and 104 were reused. A full-name sidecar was included in 106 checks. Ambiguous JSON remained unopened and pending.

### Mixed continuation estimate

`estimacion.txt` used 96 JPEGs and 96 synthetic MOVs in two sessions with CPU, Balanced profile and two workers. The sample analyzed 48 photos and 48 videos with 336 frames in 1,545.850 s of visual work. The next session reused all 96 results and analyzed the remaining 48 photos and 48 videos with 336 frames. The harness independently calculated the two per-type estimates.

| Measurement | Time |
|---|---:|
| Predicted remaining photo time | 243.89 s |
| Predicted remaining video time | 1,301.96 s |
| Predicted visual phase | 1,545.85 s |
| Observed visual phase | 1,169.194 s |
| Reading when resuming | 1.636 s |
| Entire process on resume | 1,189.718 s |

The visual estimate was 32.2 % high. The source matched the independent inventory, the excluded directory remained untouched and the destination remained empty. Small synthetic inputs under variable load cannot establish a typical error margin.

### 100,000 independent files with real decoding and inference

`cien-mil.txt` copied the same 1,000 distinct 176 × 128 PNGs into each of 100 folders with opaque names, individual modification times and no hard links. One further file was excluded. Preparation and the external baseline took 89.551 s. The two inventories each counted 86,815,000 bytes by inode.

| Measurement | First run | Reopen |
|---|---:|---:|
| Process wall time | 4,794.206 s | 1,354.005 s |
| Read phase | 713.626 s | 1,254.852 s |
| Visual analysis | 4,000.817 s | 4.416 s |
| Peak summed RSS | 2,075,604 KiB | 950,964 KiB |
| Contents analyzed on CPU | 1,000 | 0 |
| Reused results | 0 | 1,000 |
| Additional paths | 99,000 | 99,000 |
| Unaccounted paths | 0 | 0 |
| Catalogue size | 94,048,256 B | 102,416,384 B |
| Last page of Library | 0.0634 s | 0.0504 s |
| Last page of Duplicates | 0.5846 s | 0.2965 s |
| Last page of All paths | 1.0016 s | 0.3832 s |

The last page contained 60 rows in each query. Both external comparisons passed. No activity occurred in the excluded branch and the destination stayed empty. Pagination in this test used the catalogue protocol. The large GUI test is reported separately above.

### Simulated catalogue of 200,000 contents

The harness in `volumen.txt` populated 200,000 distinct groups, 40,000 private, 160,000 synthetic visual hashes, 5,000 synthetic face descriptors and 64 simulated identities. Real SQLite, catalogue and filters were used without reading or classifying media. The goal was to preserve results during pagination and on re-opening, and to avoid repeated full scans for each person match.

| Operation after reopening | Result | Time |
|---|---:|---:|
| Password and catalogue check | Valid | 8.869 s |
| Count | 200,000 paths | 5.161 s |
| Count after returning from the viewer | 200,000 paths | 0.00022 s |
| Library | 200,000 results | 0.0218 s |
| Last page | 200,000 results | 0.0502 s |
| Two labels | 16,667 contents | 1.5974 s |
| Videos by topic | 20,000 contents | 1.2071 s |
| Marked only | 40,000 contents | 0.2273 s |
| Similar | 3,750 contents | 0.7631 s |
| Person by identifier | 79 contents | 0.0578 s |
| Person by name | 79 contents | 0.0493 s |
| Batch mark | 79 contents | 0.3158 s |

The batch mark was also undone. In `consultas.txt` 1,452 pages matched the complete query in selection, order and count. Lists of cameras, months and directories matched the public path counts and were unavailable once the profile was invalidated.

### 200,000 independent photo and video files

In `mixto-grande.txt` the expected result was a complete inventory and classification without incidents or copies. The tmpfs tree had 1,000 distinct JPEGs, 500 PNGs, 400 WebPs and 100 two-second H.264 MOVs. Each content had 100 separate files with opaque names and individual times. The excluded branch contained one additional file. The inventory measured 471,782,600 bytes by inode. Generation and the independent baseline took 252.251 s. `mixto-corto.txt` is a separate control with 2,000 files and 20 contents.

| Measurement | First run | Reopen |
|---|---:|---:|
| Process wall time | 9,736.417 s | 2,539.666 s |
| Read phase | 2,652.173 s | 2,344.418 s |
| Visual analysis | 6,984.470 s | 23.582 s |
| Peak summed RSS | 2,121,348 KiB | 946,556 KiB |
| Photos analyzed on CPU | 1,900 | 0 |
| Videos analyzed on CPU | 100 | 0 |
| Frames analyzed | 700 | 0 |
| Cumulative photo time | 10,835.670 s | 0.000 s |
| Cumulative video time | 2,863.979 s | 0.000 s |
| Reused results | 0 | 2,000 |
| Additional paths | 198,000 | 198,000 |
| Unaccounted paths | 0 | 0 |
| Catalogue size | 184,791,040 B | 201,994,240 B |
| Last page of Library | 0.2659 s | 0.1644 s |
| Last page of Duplicates | 2.3996 s | 1.9716 s |
| Last page of All paths | 0.4535 s | 0.4785 s |
| Last page of All paths, photos | 0.8683 s | 1.1322 s |
| Last page of All paths, videos | 0.2420 s | 0.6630 s |

Cumulative photo and video time includes parallel workers. Reopening re-read the sources before reusing classifications. Final pages for the library, additional copies and photo and video filters were verified. Both external comparisons matched, the exclusion had no activity and the destination stayed empty. The first pass included actual decoding and inference for each of the 2,000 distinct contents. This does not measure 200,000 distinct scenes or predict disk performance.

### Profiles and edge cases

`nombres.txt` sampled 4, 7 and 14 moments from one video across the three profiles, including refinements. Three complete exports and a partial export that omitted a private video were correctly distinguished. All 15 authorized paths matched in an external check across those runs. Names retained their original bytes including quotes, line breaks and non-UTF-8 sequences. No copy inherited executable mode or desktop trust. Revealing a 1,261-character path returned the complete escaped representation.

- `grande.txt` used a 4,296,201,863-byte H.264 MP4 with sparse padding and two seconds of video. Markers straddled 2 and 4 GiB. Analysis and export took 769.554 s during other heavy tests. A subsequent external check verified every byte, SHA-256, name, nanosecond access and modification times, boundaries and tail. The source remained intact.
- `duracion.txt` exercised a 10,800-second H.264 video at 1,920 × 1,080 and 25 fps, 72,911,932 bytes. An independent check tested six times. The application sampled four frames and verified the authorized private copy. Bytes, SHA-256 and modification time matched. The 270,000 frames repeated three colours. Brief-event detection and realistic three-hour footage remain unmeasured.

### Acceleration

Vulkan must pass a numerical inference comparison before activation. In `aceleracion.txt` CLIP ran on **lavapipe on the CPU**. The worker reported 359,841,792 bytes of compute buffers. Injected memory failures during preparation and after validation both led to CPU fallback with the same model. No connections or listening sockets were observed in the normal case. Controlled network and source-write probes were denied.

A concurrent run lost the software worker channel and fell back to the CPU. The test expecting Vulkan then failed. `vulkan-carga.txt` records an excerpt and the resulting engine state. A repeat with less load passed. The exact cause of the lost channel is unknown. The UI does not credit CPU fallback work to the GPU.

**Not run** on a physical AMD GPU with amdgpu and RADV. Physical VRAM use, speed and recovery from actual device memory exhaustion are unverified. The portable requires a compatible device, explicit authorization and comparison with CPU. The application's buffer count omits driver overhead.

## I · End-to-end metadata

Six media paths represented five main contents and one exact additional copy. A sidecar brought the total to seven. The fixtures included capture time different from file time, fractions, zone, fictional coordinates, orientation, camera tags, MakerNotes, ICC, IPTC, XMP, DNG, JPEG and a tagged MOV. The expectation was exact content, independent treatment of different EXIF and preservation of safe attributes per path. An external check used full-file comparisons, Pillow, tag readers and ffprobe.

| Layer | Observation |
|---|---|
| Content | 7/7 matched in bytes, SHA-256 and checked metadata. Two JPEGs with equal pixels and different EXIF stayed separate. Only the byte-identical pair was exact. |
| Components | DNG, JPEG and XMP stayed together under their own names. The sidecar was fully verified. |
| File system | All seven retained nanosecond access and modification times and the test user attribute. Each duplicate retained its own times. Inodes were independent. |
| Differences | Seven status change times, seven birth times and one reduction of unsafe permissions were reported separately. |
| Lower precision | In addition to simulated rounding, the ext4 driver of Linux 7.3.11-arch1-2 used a virtual disk with 128-byte inodes. The report flagged ATIME and MTIME rounding to seconds on both JPEGs. Both matched in name, bytes, SHA-256 and fractional, zoned EXIF. A lower-precision physical device is **untested**. |

The virtual superblock was checked. The lower-precision test ran the portable's reader and exporter modules in QEMU TCG under an unprivileged user, separately from the GUI. See `metadatos.txt`, `test_fallos.txt`, `color.txt` and `precision-vm.txt`. Byte comparison covers opaque blocks that the field readers cannot interpret.

### Arch file system pairs

The disposable, offline Arch Linux 7.3.11-arch1-2 guest used file system modules only in the virtual kernel. The test aimed to reject a second route to the same Btrfs source, keep the exclusion untouched and verify copies again without a second output. It covered reading and exporting without the GUI or classification.

| Source | Destination | Verified | Rechecked | Exclusion events |
|---|---|---:|---:|---:|
| Btrfs subvolume | XFS | 3/3 | 3/3 | 0 |
| XFS | Btrfs subvolume | 3/3 | 3/3 | 0 |
| exFAT | ext4 | 3/3 | 3/3 | 0 |
| ext4 | Btrfs subvolume | 3/3 | 3/3 | 0 |

Each case used two identical JPEGs with their own file times and one XMP. External checks covered accented names, independent disks, full bytes, SHA-256, source access and modification times and supported user attributes. For exFAT the reference was the precision available after writing the source. Access via the parent mount of the Btrfs subvolume was rejected. All five base images stayed unchanged when the temporary layers were discarded. A first run tried to create a folder at the administrator-owned ext4 root and was denied. The repeat used the prepared user directory with no added privileges. See `discos.txt` and `volumenes-vm.txt`.

Only an exFAT source was exercised. Real devices, other mount options, personal encrypted disks and physically unplugging a drive remain **untested**.

## K · Checking for retained text

Tesseract was expected to read four random test phrases visible only in the pixels of a scene, a document, a screenshot and a video. A copy of the document tested private duplicates. The test compared recognized text in memory and reported only counts and indices. Expected persistent matches and private exposures were both zero.

| Case | Recognized controls | Persistent matches |
|---|---:|---:|
| Success | 4 | 0 |
| Injected misclassification | 4 | 0 |
| Injected failure after recognition | 4 | 0 |
| Cancellation | At least one before cancellation | 0 |
| Forced exit | At least one before termination | 0 |
| Resume | 4 across both runs | 0 |
| OCR disabled | 0 | 0 |

The verifier examined file names and contents in the disposable tree, standard output and error, temporary files, caches, database and journals, copies, manifests and possible dumps. It used strace on an in-memory descriptor to observe writes and arguments without saving the trace to an ordinary file. It looked for phrases and individual words with case variants across UTF-8, UTF-16 and UTF-32. No matches were found. Neutral placeholders, rejection of unauthorized previews and concealed entries in the partial library were checked.

The logging test used an isolated Arch root, uncompressed journald, a laboratory syslog receiver and positive controls. It checked the exposed surfaces and journal files. Synthetic QR and Code 128 samples were both protected without persisting the encoded string in the database or reviewed outputs. See `texto.txt`, `diario.txt` and `codigos.txt`. For separate text-query checks see [BUSCAR.md](BUSCAR.md#english).

Known-marker checks cannot detect every transformation or prove libraries defect-free. The host user's actual journal, hibernation, real disk swap and third-party program activity were **not tested**.

## Windows · Independent source experiment

`windows.txt` covers seven test blocks with four distinct contents, one-byte differences, invalid input and a reproducible x86-64 PE. Six cross-compiler packages were matched to Debian indexes. Two in-memory checks ran on Linux with the GCC analyzer and UBSan. Six count and error controls, 41 UTF-16 path cases, ten simulated drive responses, length limits and surrogate pairs passed. Both builds produced identical files with ASLR, high entropy, NX and 38 expected static imports.

No Windows binary is distributed. Actual path resolution, worker isolation, GUI, reading and copy verification on Windows are **untested**. A Windows application is **pending**. Only experimental source and the [test plan](../plataformas/windows/README.md) are included.

## Interface and guided trial

**Visual search.** In `buscador.txt` all seven samples of a test video could be reviewed in chronological order, the best match was reproduced byte for byte and 22 invalid preview requests were rejected. A first English run missed a left arrow keystroke. The dialog now handles the key directly when its shortcut is inactive. `buscar-gui.txt` and `buscar-gui-en.txt` cover arrows, buttons, returning to the best match, Esc, loss of focus with an outstanding reply and expiry of the private preview. All three test directories remained unchanged.

- `gui.txt` and `recorrido.txt` cover compact and wide windows, multiple exclusions, library navigation, keyboard controls, incidents, private review, comparison, video, simulation, output tree and permission for private copies. The synthetic gallery had 28 media paths, 26 contents, two additional copies and two sidecars. Independent checks verified all 30 names, SHA-256 values and modification times.
- `gui-en.txt` and `gui-ram-en.txt` exercised language and theme changes, clearing passwords and keeping paths unchanged. `recorrido-en.txt` independently verified another 30 of 30 outputs. The static check covered 762 translations, 614 literals and 132 dynamic messages, including format arguments and missing keys. `consultas.txt` tested eight pairs of equivalent searches and filters. Professional language and accessibility reviews are pending.
- Early automated runs attempted actions during pending queries or reports. The harness now waits for the correct dialog and visibility. Narrow help text was clipped in evaluation mode. The layout now reserves space for both explanations and supports horizontal table scrolling. A run with the previous controller returned zero but lacked the expected compact capture and was discarded.
- A double underscore in a temporary directory was initially interpreted as a protocol separator. Both languages were retested with that name. The virtual machine controller now waits for the file selector buttons after an observer timeout. These test hooks are absent from the portable. In `gui-fallo.txt` an injected abnormal GUI exit led to supervisor code 107 with no catalogue, export or source change.
- Under simultaneous load on Ubuntu 24.04, simulated input requested focus before the selector had closed. The catalogue field remained empty and analysis stayed disabled. The corrected harness waits for the dialog to go away, checks the visible page and button state, then clicks. The repeat verified 7/7 media (`ubuntu-x11.txt`).
- The Arch X11 menu trial (`arch-menu.txt`) checked cancellation, voluntary registration and removal. A single file with mode 0600 appeared after approval. It passed `desktop-file-validate` with a program path containing spaces. Removal left no entry or file in the synthetic home. Monitoring found no events in originals, copies or catalogue.

The separate sample contains case B and a gallery. See [START.md](START.md) and [VERIFY.md](VERIFY.md). A guided trial with the end user and their own file manager is **not run**.
