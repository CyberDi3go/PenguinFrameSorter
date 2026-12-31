<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="Penguin in a photo frame">
</p>

<h1 align="center">Penguin Frame Sorter</h1>

<p align="center"><strong>Organize photos and videos by topic with on-device AI.</strong><br>
A project by <strong>CyberDi3go</strong> · Original project code written entirely by AI</p>

<p align="center"><a href="README.md">Español</a> · <strong>English</strong> · <a href="NOTICE.md">Credits and licensing</a></p>

> [!WARNING]
> **In development · Disposable test files only.** The first planned stable version is **1.0**. There is no release yet. Isolation, copying and classification are under validation.
>
> The Arch portable build passed the search, exclusions and copy tests on synthetic fixtures. Two emulated Flatpak runs had an [abnormal exit after export](manual/RESULTS.md#abnormal-exit-in-the-debian-guest), one with status 107. The cause is still under investigation. Read the [latest dependency review](manual/RESULTS.md#second-security-check-on-31-december) before testing.

[Try on Linux](#try-on-linux) · [Search](#search-a-folder-on-demand) · [Measurements](#what-the-tests-found) · [Safety](manual/SAFETY.md) · [Development](CONTINUAR.md#continue-development)

A photo by the sea may belong to a trip and also show a group of people. Gameplay footage may also be a screen recording. Find a file by more than one topic and choose one folder for the primary copy. **Content** is the default. Date folders are optional.

| My goal | Where to start | What remains after closing |
| --- | --- | --- |
| Find a photo or video now | [AI search](manual/BUSCAR.md#english) | The app discards the phrase and its in-memory index |
| Try a collection without a saved catalog | [Memory only](manual/START.md) | The session discards the scope and review decisions |
| Resume another day, review suggestions or compare duplicates | [Library](manual/START.md) | A catalog in the folder you chose, with an optional password |
| Browse organized files from my file manager | [Preview and export copies](manual/START.md) | A new folder of verified copies and its manifest |

The app starts in Spanish with a dark theme. Select **English** before opening the library. You can switch to light mode during the session. Your filenames stay in their original language.

### How it works

1. **Choose the scope.** Select a local folder and exclude the branches you want to keep out.
2. **Review suggestions.** Analysis runs on your computer. Uncertain suggestions and technical failures are separate. Identifying a person or a pet requires your confirmation.
3. **Preview the output.** Review destinations, duplicates and storage needs. Protected material requires additional authorization.
4. **Create verified copies.** Originals stay in place. The application compares sizes, SHA-256 and file bytes. Exact duplicates retain their own copies.

![Seven included paths, four distinct items, three exact repeats and seven verified copies](assets/workflow.en.svg)

Select a topic and choose **To confirm** to limit the view to suggestions for that topic. If you are reviewing possible dog photos, a confirmed dog photo stays out of the list even when another tag is uncertain. Check the selection count before correcting a group.

### Try on Linux

This branch is for development. There is no installer on GitHub. The [build guide](manual/BUILD.md) lists the verified inputs required for an offline build. Avoid running individual Python files. The full build and its launcher establish the isolation boundaries.

| Package | Requirements and permissions |
| --- | --- |
| [Flatpak x86_64](manual/FLATPAK.md#english) | CPU. Requires Landlock ABI 5 or later, seccomp and local X11 or Xwayland. Install the runtime and app from two local files. No broad access to your home directory |
| [Portable x86_64](manual/START.md) | No installation. Select separate local folders. Requires the isolation features described in the guide. Lab environments included Arch, Debian 13 and Ubuntu 24.04 |
| [Windows](plataformas/windows/README.md) | Isolation and path research only. No Windows application is ready to install |

**Offline Flatpak trial.** First read the [verification guide](manual/VERIFY.md) and authenticate both files and their checksums through a trusted channel. Stop if any protection fails. Development packages have no trusted publisher signature and are not on Flathub. Compare downloads against this revision’s [trial checksums](terceros/ensayo.sha256). The [combined archive guide](manual/LEEME-FLATPAK.txt) covers both packages and sample data in one download.

```sh
flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-Base-1.0-dev-x86_64.flatpak
flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-1.0-dev-x86_64.flatpak
flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev
```

Flatpak makes three dedicated folders available **before** you select a subfolder. Create all three in a test account. The first is read-only and the other two allow writes. The app further restricts its reader to the selected source. Use the synthetic test set and leave your personal archive where it is.

```text
~/PenguinFrameSorter/
├── Originales/       ← only the contents of “1 Recuento/origen”
├── Catalogos/        ← initially empty
└── Copias/           ← initially empty
```

Open the app from the menu. Check isolation. In the counting test exclude `Familia` and `Privado` and keep `Familia antigua` included. Expect seven paths, four primary items and three extra exact copies. **Preview** leaves the destination untouched. If you confirm this sample export, [check all seven names, sizes and hashes](manual/RESULTS.md#check-the-seven-sample-copies). The [Flatpak guide](manual/FLATPAK.md#english) covers permissions, limitations and uninstallation.

### Search a folder on demand

In **[AI search](manual/BUSCAR.md#english)** enter *beach at sunset* or *videos of a dog*. Pick the source folder, click **Review exclusions** and check the branches to leave out, including their descendants. You can also click **Add paths** and paste several folders, one per line. The scan starts only after confirmation. Results are ranked as they arrive. You can try another topic without creating a disk catalog and open a video at the frame closest to your description.

During a search the picker [can only browse within the source](pruebas/evidencia/buscador.txt). The app [checks excluded roots](pruebas/evidencia/exclusiones.txt) before starting, when the query changes, before a preview and before planning or making copies. A detected replacement blocks the operation. When reopening a catalog, any missing or replaced excluded folder [needs a separate review](pruebas/evidencia/alcance.txt). A general confirmation cannot start the scan.

Images stay hidden until you select one or approve **Show page**. When a result has multiple samples, use **Previous** and **Next** or the arrow keys. **Best match** returns to the moment selected by the AI. Use **Edit exclusions** to discard results and change the scope. There is no search history. The temporary index requires memory without disk-backed swap. The [guide](manual/BUSCAR.md#english) explains the limits and what happens if the index fills up.

Use a short description of the image. If the results are sparse, enable **Include weak matches** and check the whole list. The local model can misinterpret a scene. A similarity score does not confirm the identity of a person or animal.

### Which AI runs here

[OpenAI CLIP ViT-B/32](https://github.com/openai/CLIP) compares images and selected video frames with prepared topic descriptions. The classifier combines visual signals, text and local rules. **Tesseract** looks for sensitive content in English and Spanish. When you enable **Group faces**, **YuNet** detects faces and **SFace** compares their appearance without assigning names. Face grouping skips private items. Running the program requires no account, API key or connection.

### What gets written to disk

The dry run shows the proposed paths before copying. A game screenshot with *Video games* as its primary topic might go to `Organized/Video games/partida.png` with **English folder names** selected. The default Spanish layout uses `Organizadas/Videojuegos/partida.png`. The original filename stays intact. Dates are optional. Including the topic in a folder for a video or other protected item needs permission to copy private items and a separate choice to show topics. Copies retain embedded sensitive data.

The [format table](manual/FORMATS.md) separates detection, analysis and copying. A [full CR2 and three AVI files](pruebas/evidencia/movimiento.txt) passed all six copy checks, including two duplicates. [Interruption tests](pruebas/evidencia/cortes-en.txt) preserved verified output and rejected inherited consent and folder language changes on resume.

### What the tests found

**AI search.** In a [set of 70 images](pruebas/evidencia/buscar-juegos.txt), the Spanish query “videojuegos” (video games) found **16 of 20** held-out game screenshots. It included one incorrect result and missed four. The remaining examples were ten application screenshots and forty controls shared with the next test.

On [81 images](pruebas/evidencia/buscar-equipos.txt), “capturas de pantalla” (screenshots) found **31 of 32**, with six false positives. “Equipos informáticos” (computer equipment) found **27 of 37**, with one false positive. For “videojuegos”, adjusting the topic description improved on the [initial test](pruebas/evidencia/buscar-equipos-previo.txt) from zero to three matches out of four. Both runs also returned two incorrect images.

**Library tags.** The classifier uses different criteria. This table shows [automatic tags for those same 81 images](pruebas/evidencia/monitores.txt). An image can have several topics. The last column counts all suggestions awaiting review. The previous column counts the correct suggestions within that queue.

| Topic | Correct automatic tags | False positives | Further matches to confirm | Review queue |
| --- | ---: | ---: | ---: | ---: |
| Screenshots | 27/32 | 0 | 3 | 4 |
| Hardware | 29/37 | 0 | 8 | 9 |
| Games | 3/4 | 2 | 1 | 11 |

For example, the classifier recognized 21 of the 28 new hardware photos and suggested the other seven for review. It also tagged two hardware photos as games by mistake. The sets are small. See the [full report](manual/RESULTS.md) and [search measurements](manual/BUSCAR.md#what-direct-search-found) before drawing conclusions about your own collection.

**What changes in the library?** We tried both features on the [same 70 images](pruebas/evidencia/juegos.txt) as the first search test. Games also count as screenshots. FP means false positives. Check pending suggestions before accepting them.

| Topic | Search hits | Search FP | Correct automatic tags | Tag FP | True pending | Review queue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Screenshots | 29/30 | 6 | 28/30 | 0 | 2 | 3 |
| Hardware | 20/28 | 1 | 21/28 | 0 | 7 | 10 |
| Games | 16/20 | 1 | 13/20 | 2 | 3 | 12 |

To find a screenshot from a game, start with **AI search**. On this set, search found three more games than automatic tagging. Reviewing the twelve pending game suggestions in the library could recover three correct tags. Four games remained outside that filter even with pending tags included. If something is missing, try another description or expand the search list.

### Finding a scene in a video

When filtering by topic, the viewer can open a video at the first matching sample once you allow viewing. In [16 test clips](pruebas/evidencia/cortes-fauna.txt), the engine sampled all 48 segments and all 16 previews matched direct time queries. The clips were made from still images. Sampling can miss brief events and assign incorrect topics.

In a separate [test of half-second appearances](pruebas/evidencia/breves.txt), search sampled the target scene in **4/8** positive videos on Balanced and **6/8** on High accuracy. Sampling a scene does not guarantee the AI recognizes it.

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

**Accuracy on private collections and freedom from vulnerabilities are unverified.** Review of security advisories, independent auditing and real desktop testing remain open. Keep a separate backup.

[GPL-3.0-or-later](COPYING) · No warranty to the extent allowed by law. See [third-party notices](NOTICE.md).
