<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="A penguin inside a photo frame">
</p>

<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Find photos and videos by what they show.</strong><br>
Organize copies by topic in folders you can open in your file manager.</p>
<p align="center">A project by <strong>CyberDi3go</strong> · Original project code generated entirely by AI</p>
<p align="center"><a href="README.md">Español</a> · <strong>English</strong> · <a href="manual/USO.md#english">Flatpak</a> · <a href="manual/EDICION.md#english">Test results</a> · <a href="NOTICE.md">Licensing</a></p>

> [!IMPORTANT]
> **1.0 · Linux x86_64** · [User guide](manual/USO.md#english) · [What was tested](manual/EDICION.md#english) · [Checksums](terceros/flatpak-1.0.sha256)
>
> Work on a local copy with an independent backup outside the app’s reach. The source opens read-only. Exports create new files in the destination you authorize. Review uncertain predictions and check the copy report.
>
> **Still untested.** Installation, search with a topic change, exclusions and copies were verified with synthetic data in Debian 13 and Arch Linux labs with virtual X11. No physical desktop was tested. Analysis runs on the CPU, including on machines with a GPU. [Test details](manual/EDICION.md#english).

> [!WARNING]
> **No warranty, no liability.** This program is provided as is, without warranty of any kind. To the extent permitted by law, CyberDi3go and contributors are not liable for data loss, damage or any other problem arising from its use. You use it at your own risk. Make an independent backup first and check that it can be read. Full terms are in sections 15 and 16 of the [GPL-3.0](COPYING).

### Three steps

1. **Choose a folder.** The desktop launcher has no default media access. Grant only the path you need for this session. The first screen shows the effective grants.
2. **Search or classify.** Review all exclusions before starting. The bundled models run on your CPU. If a required engine cannot start, the app stops before collecting an inventory.
3. **Review and export.** Simulate the output and check counts, space and warnings. Browse the exported folders with your file manager. Catalog and export locations have separate permissions.

**Large collections.** Analysis runs in up to 16 isolated processes, depending on CPU threads and free RAM. When you organize with a catalog folder, progress is saved every 32 files and can be resumed after a crash. An unreadable file is recorded and the rest continues. [Tips for large collections](manual/USO.md#large-collections).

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

### Install and open on Linux

**Version 1.0.1.** It adds an [adjustable interface size](manual/USO.md#window-and-text-size) for high density screens and keeps every 1.0 feature, including the [optional local summary](#report-a-test-without-sharing-your-library). The **Choose…** button opens [your desktop's folder window](manual/USO.md#install-and-open) and the start page says what is missing before you can begin. Catalogs from 1.0 remain valid if you grant the same folders by hand. **Choose…** starts a new one. If an earlier build is installed, close the app and add `--reinstall` to the install command. The [`v1.0` tag](https://github.com/CyberDi3go/PenguinFrameSorter/tree/v1.0) still points to the first edition’s source. [Earlier checksums](terceros/historico) are retained.

This x86_64 release uses **one application bundle** containing the models, OCR, image and video readers, user guide and licenses. You need your distribution’s Flatpak, a trusted local X11 or Xwayland session, seccomp and Landlock ABI 5 or later. The package manager may fetch the shared Freedesktop 26.08 platform from Flathub during installation. The app runs offline. [Offline installation and requirements](manual/USO.md#install-and-open).

**Distribution.** This repository revision publishes the source, build recipe and checksums. GitHub’s automatic source archives do not install the application. If you have the bundle, verify its origin and checksum before installation. This independent project lacks a trusted publisher signature. Stop if your policy requires one.

```sh
printf '%s\n' '6872a3f52b48ed748f9ff01abf60ee38024e1a6e67fce136e56896969b8545ff  PenguinFrameSorter-1.0.1-x86_64.flatpak' | sha256sum --check --strict -
```

On Arch Linux install Flatpak first and add Flathub for your user. It only provides the shared platform.

```sh
sudo pacman -S --needed flatpak
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

Once verification succeeds, install for your user account and check the permissions.

```sh
flatpak install --user --bundle ./PenguinFrameSorter-1.0.1-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0
```

Expect only the local `x11` socket. Open the app from the menu and click **Choose…** to find your photo folder. Confirm that you keep another copy and continue. The catalog is stored for you and the copies folder is requested when exporting. Nothing else is needed.

A folder picked this way is opened read-only inside the app, using Landlock and system call filters. If you also want Flatpak to mount it read-only, or your desktop has no such window, grant the paths by hand. See the [differences](manual/FLATPAK.md#choosing-the-folder-in-the-app). To **search** one folder, substitute the path to your copy and keep the `:ro` suffix.

```sh
flatpak run --user '--filesystem=~/Working media:ro' local.pfsorter.PenguinFrameSorter//1.0
```

To **organize by topic**, first create two empty private folders named `Catalogos` and `Copias`, separate from each other and the source. The program checks names and permissions. If both names are available in your home directory, create the folders once with the following command.

```sh
mkdir -m 700 -- "$HOME/Catalogos" "$HOME/Copias"
```

If either folder exists, check its contents before continuing. Avoid synchronized directories. These grants apply to one run only.

```sh
flatpak run --user \
  '--filesystem=~/Working media:ro' \
  '--filesystem=~/Catalogos' \
  '--filesystem=~/Copias' \
  local.pfsorter.PenguinFrameSorter//1.0
```

On external drives use the absolute path of the exact subfolder. See [supported mounts](manual/USO.md#install-and-open). Never grant a whole drive, `home` or `host`. If a required safeguard is missing, access stays blocked.

### From sample files to verified folders

1. **Check the source.** Start with a few backed-up files. Select multiple folders to exclude, review their names and leave a similarly named sibling included. For a reproducible check, see the [seven-file fixture](manual/COMPROBAR.md).
2. **Review suggestions.** A picture can have more than one topic. The **To confirm** filter shows uncertain suggestions. Read or analysis failures require attention and remain protected.
3. **Preview the output.** Review paths, duplicate groups, storage requirements and warnings. Leave year and month unchecked to sort by topic alone.
4. **Approve the copies.** Confirm the destination separately. Existing files are never intentionally overwritten. Verification compares sizes, SHA-256 and bytes. Check the attribute report as well.

![Seven included paths, four distinct items, three exact duplicates and seven verified copies](assets/workflow.en.svg)

A landscape photo might appear in `Organizadas/Paisajes y viajes/lago.png` or `Organized/Landscapes and travel/lago.png`. Each distinct item has one main path. **Duplicates** keeps one copy per additional path. Protected items require separate approval and remain in their own branch. Copies retain potentially sensitive metadata and are unencrypted.

### Search a folder on demand

Enter `mountains at sunset` or `barcos en un lago`, review exclusions and confirm the scope. You can change the phrase or include weaker matches while the search runs. Samples stay hidden until you choose to view them. Editing exclusions discards the index and lets you review the new scope. Direct search runs in memory without OCR or facial identification. It is disabled if the application cannot rule out disk-backed swap.

The [installed search test](manual/EDICION.md#english) checks the read-only workflow separately from relevance. A successful query does not guarantee every match is useful.

**Videos.** Search uses selected frames. A brief appearance can fall between samples. In a [half-second appearance test](pruebas/evidencia/breves.txt), the Balanced profile sampled the scene in 4 of 8 positive videos. Maximum precision sampled it in 6 of 8. Use a visual match as a starting point for reviewing the video.

### Report a test without sharing your library

After a task finishes, press **Ctrl+I** or open **Reports → Local summary (.txt)**. In search, **Reports** opens the preview directly. It shows ranges for time, memory, media processed and issues. Photos and queries stay out of the text. Keep the separate per-path catalog report private.

A read-only source grant allows preview. To save, add only a private `Catalogos` folder outside the source. Keep the profile in memory if the option is available. [How to grant access and read the figures](manual/USO.md#save-an-optional-local-summary).

**Save .txt** creates a new file under `Catalogos/Informes PenguinFrameSorter/`. Read it before sharing. The ranges reveal approximate session figures. Precision and recall use independent label judgments only. Each rate is withheld below 20 eligible cases.

### Which AI runs here

[OpenAI CLIP ViT-B/32](https://github.com/openai/CLIP) compares images with text locally. The classifier combines visual signals, rules and, when enabled, Spanish and English OCR with Tesseract. Optional face grouping uses OpenCV YuNet and SFace. Identity decisions require human review. See [model and library provenance](manual/PROVENANCE.md) and [supported formats](manual/FORMATS.md).

### What the tests found

These measurements describe an earlier evaluation of the same model and topic rules. Search orders results by resemblance. The classifier may accept a tag, suggest it for review or abstain. This comparison shows two topics on the same public set of 70 images. Hits count how many of the relevant images were found.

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

### Building, checking and contributing

- [Flatpak 1.0 build and verification](manual/EDICION.md#english) · [Component provenance](manual/PROVENANCE.md) · [SPDX inventory](terceros/flatpak-1.0.spdx.json)
- [Earlier development reports](manual/RESULTS.md) · [Dependency notices](manual/AVISOS.md) · [Archived status](manual/STATUS.md)
- [Review Git history](manual/GIT.md#english) · [Report a security issue](SECURITY.md)

For both human contributors and coding assistants, start with **[CONTINUAR.md](CONTINUAR.md#continue-development)** and follow the [developer instructions](AGENTS.md). To build the installer, use the [clean checkout guide](manual/RECONSTRUIR.md#english). Use verifiable synthetic or public fixtures. Keep photos, catalogs, personal screenshots, names and real paths out of issue reports.

### Safety and limitations

The app has no telemetry and never downloads models. Its launcher confines processes and blocks networking before media processing starts. The [isolation tests](pruebas/evidencia/aislamiento.txt) cover specific cases. The operating system, desktop and storage must be trusted. Other X11 clients in the same session might observe the screen. A folder synchronized by another application could expose your copies.

A persistent library retains private data. If you choose a password at creation, fields such as paths and embeddings are encrypted. Other fields, including file sizes, counts and category numbers, remain visible. Review [which fields are protected](manual/SAFETY.md). Copies keep embedded metadata, including location where present, and remain unencrypted. Flatpak retains its installation and can keep runtime data. Use the in-memory mode for a trial without a saved library.

See the [1.0 checks and their scope](manual/EDICION.md#english). The [earlier exit incident](CONTINUAR.md#exit-status-still-under-investigation) remains documented. The previous build sometimes finished copies with visual analysis unavailable under slow CPU emulation. The new Flatpak checks a synthetic inference before listing media.

The [Windows work](plataformas/windows/README.md) is exploratory. The archived portable and development builds are for disposable fixtures only. Linux tests do not certify every distribution, codec, filesystem or desktop.

The [second Debian check](manual/RESULTS.md#second-security-check-on-31-december) found 337 open advisories and one undetermined record across 38 source package families. These figures update the previous day’s snapshot in the bundled guides. Applicability to the application remains under review.

**Accuracy on private collections and freedom from vulnerabilities are unverified.** Review of security advisories, independent auditing and real desktop testing remain open. Keep a separate backup.

[GPL-3.0-or-later](COPYING) · No warranty or liability to the extent allowed by law. See [third-party notices](NOTICE.md).
