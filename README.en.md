<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="A penguin inside a photo frame">
</p>

<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Find photos and videos by what they show.</strong><br>
Organize copies by topic in folders you can open in your file manager.</p>
<p align="center">A project by <strong>CyberDi3go</strong> · Original project code generated entirely by AI</p>
<p align="center"><a href="README.md">Español</a> · <strong>English</strong> · <a href="manual/FLATPAK.md#english">Flatpak</a> · <a href="manual/RESULTS.md">Test results</a> · <a href="NOTICE.md">Licensing</a></p>

> [!WARNING]
> **1.0-dev · Experimental development.** Use disposable synthetic fixtures only. **1.0** is reserved for the first stable release. This repository publishes development code. There is no signed stable release. Read the [known limitations](manual/STATUS.md), [dependency advisories](manual/AVISOS.md) and [test report](manual/RESULTS.md).

A picture named `IMG_0427.JPG` might show mountains at sunset. With **AI search**, describe the scene even if you have forgotten the name and date. Use the **Library** to review topics and duplicates, correct suggestions and plan a folder export.

Examples are fictional. Tests use synthetic fixtures or documented public datasets. Available topics, benchmark queries and test names do not describe anyone.

### Choose a workflow

| Goal | Feature | What remains after closing |
| --- | --- | --- |
| Find a scene | [AI search](manual/BUSCAR.md#english) | The query and temporary index are discarded |
| Explore a small sample | [Memory only](manual/START.md) | The scope and session decisions are discarded |
| Continue another day | Library with a catalog | A local catalog in the chosen folder. Field encryption is optional |
| Browse organized files outside the app | Preview and export copies | New copies and their manifests |

The app starts in Spanish with a dark theme. You can switch to English and a light theme. The language of new export folders is a separate choice.

### Try on Linux

| Build | Requirements and scope |
| --- | --- |
| [Flatpak x86_64](manual/FLATPAK.md#english) | One file for the app and its models. CPU, Landlock ABI 5 or later, seccomp and local X11 or Xwayland. No personal folder grants by default |
| [Portable x86_64](manual/START.md) | Laboratory build without installation. Its picker has wider visibility for path validation. Review [containment](manual/SAFETY.md) |
| [Windows](plataformas/windows/README.md) | Research on path handling and isolation. No Windows installer |

This repository provides [build instructions](manual/BUILD.md). If you have a test bundle, authenticate its source and compare its SHA-256 with a trusted reference. A checksum delivered with the file can detect damage or differences. The app is independent of Linux distributions and Flathub.

**Check the file.** In your downloads directory, verify the package against [this revision’s checksum](terceros/ensayo.sha256). Stop if verification fails or the source is untrusted.

```sh
printf '%s\n' 'f16f3c7766ecf407c0f3992d3a9390c1616634535a7bc59a9330f4d70a406535  PenguinFrameSorter-1.0-dev-x86_64.flatpak' | sha256sum --check --strict -
```

**Per-user installation.** Open the file with a compatible software center or run these commands from the download directory. The package manager may need to download the shared Freedesktop 26.08 platform from Flathub. The app runs offline. For [offline installation](manual/FLATPAK.md#english), check first that the platform is already installed.

```sh
flatpak install --user --bundle ./PenguinFrameSorter-1.0-dev-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev
```

Only the local `x11` socket is expected. Follow the [exact folder guide](manual/FLATPAK.md#english) for the first trial. You can open the app without granting any personal folders. To search, grant only the exact source folder read-only. To save a catalog or export, grant each necessary writable folder separately. The one-run examples in the guide do not create persistent grants.

### From sample files to verified folders

1. **Check the source.** Use the [seven-item sample](manual/COMPROBAR.md). Exclude `Lote` and `Reserva`. Keep `Lote adicional`. Review exclusions before starting.
2. **Review suggestions.** A picture can have more than one topic. The **To confirm** filter shows uncertain suggestions. Read or analysis failures require attention and remain protected.
3. **Preview the output.** Review paths, duplicate groups, storage requirements and warnings. Leave year and month unchecked to sort by topic alone.
4. **Approve the copies.** Confirm the destination separately. Existing files are never intentionally overwritten. Verification compares sizes, SHA-256 and bytes. Check the attribute report as well.

![Seven included paths, four distinct items, three exact duplicates and seven verified copies](assets/workflow.en.svg)

A landscape photo might appear in `Organizadas/Paisajes y viajes/lago.png` or `Organized/Landscapes and travel/lago.png`. Each distinct item has one main path. **Duplicates** keeps one copy per additional path. Protected items require separate approval and remain in their own branch. Copies retain potentially sensitive metadata and are unencrypted.

### Search a folder on demand

Enter `mountains at sunset` or `barcos en un lago`, review exclusions and confirm the scope. You can change the phrase or include weaker matches while the search runs. Samples stay hidden until you choose to view them. Editing exclusions discards the index and lets you review the new scope. Direct search runs in memory without OCR or facial identification. It is disabled if the application cannot rule out disk-backed swap.

The [installed Flatpak test](manual/RESULTS.md#two-searches-with-one-grant) completed two consecutive queries with a single read-only grant. The verifier confirmed reads of the seven permitted media files and detected no access in either exclusion, the catalog or the destination.

**Videos.** Search uses selected frames. A brief appearance can fall between samples. In a [half-second appearance test](pruebas/evidencia/breves.txt), the Balanced profile sampled the scene in 4 of 8 positive videos. Maximum precision sampled it in 6 of 8. Use a visual match as a starting point for reviewing the video.

### Which AI runs here

[OpenAI CLIP ViT-B/32](https://github.com/openai/CLIP) compares images with text locally. The classifier combines visual signals, rules and, when enabled, Spanish and English OCR with Tesseract. Optional face grouping uses OpenCV YuNet and SFace. Identity decisions require human review. See [model and library provenance](manual/PROVENANCE.md) and [supported formats](manual/FORMATS.md).

### What the tests found

Search orders results by resemblance. The classifier may accept a tag, suggest it for review or abstain. This comparison shows two topics on the same public set of 70 images. Hits count how many of the relevant images were found.

| Topic | Search hits | Search false positives | Automatic hits | Automatic false positives | Awaiting review |
| --- | ---: | ---: | ---: | ---: | ---: |
| Screenshots | 29/30 | 6 | 28/30 | 0 | 3 |
| Electronic equipment | 20/28 | 1 | 21/28 | 0 | 10 |

All seven equipment photographs missing the automatic label appeared among the ten suggestions for review. These results describe that sample. See the [search measurements](manual/BUSCAR.md#english) and [classifier report](manual/RESULTS.md) for all topics, errors and test conditions.

### Large collections

Start with a small test batch. **Memory only** is capped at 5,000 entries and a 128 MiB catalog. A saved catalog supports resuming. Before export, allow room for all copies, repetitions and associated files. Time depends on unique content, storage, resolution, clip duration and processor. File counting and search over precomputed vectors do not measure first-pass classification time.

The [200,000-path test](manual/RESULTS.md#current-interface-test-with-200000-paths) checked the whole tree after closing and resuming. Neither excluded folder recorded access. The paths represented eight repeated images. To estimate the time for a first classification, use a disposable sample of different images and videos.

### Explore the code

| Component | Where to start |
| --- | --- |
| Window, language and themes | [Interface](pfsorter/interfaz.py) · [English](pfsorter/ingles.py) |
| Inventory and content | [Scanning](pfsorter/inventario.py) · [Analysis](pfsorter/medios.py) · [Privacy](pfsorter/privacidad.py) |
| File operations | [Paths](pfsorter/rutas.py) · [Preview](pfsorter/planes.py) · [Copies](pfsorter/exportar.py) |
| Linux isolation | [Launcher](seguridad/lanzar.c) · [Filters](seguridad/barrera.c) · [Flatpak](plataformas/flatpak/recinto.py) |

### Development and independent review

- [Offline build](manual/BUILD.md) · [Model and dependency provenance](manual/PROVENANCE.md) · [SPDX inventory](terceros/inventario.spdx.json)
- [Requirement status](manual/STATUS.md) · [Results and observed failures](manual/RESULTS.md) · [Dependency advisories](manual/AVISOS.md)
- [Review Git history](manual/GIT.md#english) · [Report a security issue](SECURITY.md)

For both human contributors and coding assistants, start with **[CONTINUAR.md](CONTINUAR.md#continue-development)** and follow the [developer instructions](AGENTS.md). Use verifiable synthetic or public fixtures. Keep photos, catalogs, personal screenshots, names and real paths out of issue reports.

### Test limitations

The app has no telemetry and never downloads models. Its launcher confines processes and blocks networking before media processing starts. The [isolation tests](pruebas/evidencia/aislamiento.txt) cover specific cases. The operating system, desktop and storage must be trusted. Other X11 clients in the same session might observe the screen. A folder synchronized by another application could expose your copies.

A persistent library retains private data. If you choose a password at creation, fields such as paths and embeddings are encrypted. Other fields, including file sizes, counts and category numbers, remain visible. Review [which fields are protected](manual/SAFETY.md). Copies keep embedded metadata, including location where present, and remain unencrypted. Flatpak retains its installation and can keep runtime data. Use the in-memory mode for a trial without a saved library.

**Before testing the package**, review [the exit incident](CONTINUAR.md#exit-status-still-under-investigation) and [the checks for this build](manual/RESULTS.md#checks-after-restricting-folder-access). An earlier Flatpak build terminated unexpectedly after export. The shutdown changes passed [96 window tests](manual/RESULTS.md#96-window-shutdowns-with-the-current-components) and need validation on real desktops.

In [two installed Flatpak tests](manual/RESULTS.md#installed-flatpak-in-virtual-machines), all seven sample copies were verified and the program exited cleanly. **Four paths per run were filed under visual analysis failure** on the emulated CPU. The application kept the files.

On the native CPU, the [Flatpak installed under User-mode Linux](manual/RESULTS.md#flatpak-on-the-native-cpu-under-user-mode-linux) completed two tests on the same fixture. Both verified **7/7 copies, zero analysis failures, zero events in exclusions and a clean exit**. The portable edition also recorded zero analysis failures on X11 and Xwayland. These counts show whether analysis completed. See the [measurements by topic](#what-the-tests-found) for tag accuracy.

The [second Debian check](manual/RESULTS.md#second-security-check-on-31-december) found 337 open advisories and one undetermined record across 38 source package families. These figures update the previous day’s snapshot in the bundled guides. Applicability to the application remains under review.

**Accuracy on private collections and freedom from vulnerabilities are unverified.** Review of security advisories, independent auditing and real desktop testing remain open. Keep a separate backup.

[GPL-3.0-or-later](COPYING) · No warranty to the extent allowed by law. See [third-party notices](NOTICE.md).
