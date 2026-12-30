<p align="center">
  <img src="assets/PenguinFrameSorter.svg" width="116" alt="Penguin in a photo frame">
</p>

<h1 align="center">Penguin Frame Sorter</h1>

<p align="center"><strong>Organize photos and videos by topic with on-device AI.</strong><br>
A project by <strong>CyberDi3go</strong> · Original project code written entirely by AI</p>

<p align="center"><a href="README.md">Español</a> · <strong>English</strong> · <a href="NOTICE.md">Credits and licensing</a></p>

> [!WARNING]
> **In development · Disposable test files only.** The first planned stable version is **1.0**. There is no release yet. Isolation, copying and classification are under validation.

A photo of a desk can also show a dog. A screen recording can be both a capture and a game video. Penguin Frame Sorter lets you find a file under several topics and choose a single folder for its primary copy.

### How it works

1. **Choose the scope.** Select a local folder and exclude the branches you want to keep out.
2. **Review suggestions.** Analysis runs on your computer. Uncertain suggestions and technical failures are separate. Identifying a person or a pet requires your confirmation.
3. **Preview the output.** Review destinations, duplicates and storage needs. Protected material requires additional authorization.
4. **Create verified copies.** Originals stay in place. The application compares sizes, SHA-256 and file bytes. Exact duplicates retain their own copies.

![Seven included paths, four distinct items, three exact repeats and seven verified copies](assets/workflow.en.svg)

Select a topic and choose **To confirm** to limit the view to suggestions for that topic. If you are reviewing possible dog photos, a confirmed dog photo stays out of the list even when another tag is uncertain. Check the selection count before correcting a group.

### Search a folder on demand

In **[AI search](manual/BUSCAR.md#english)** enter *beach at sunset* or *videos of a dog*. Pick the source folder, click **Review exclusions** and check the branches to leave out, including their descendants. You can also click **Add paths** and paste several folders, one per line. The scan starts only after confirmation. Results are ranked as they arrive. You can try another topic without creating a disk catalog and open a video at the frame closest to your description.

During a search the picker [can only browse within the source](pfsorter/control.py). The app [checks excluded roots](pruebas/evidencia/exclusiones.txt) before starting, when the query changes and before planning or making copies. A detected replacement blocks the operation. When reopening a catalog, any missing or replaced excluded folder [needs a separate review](pruebas/evidencia/alcance.txt). A general confirmation cannot start the scan.

Images stay hidden until you select one or approve **Show page**. When a result has multiple samples, use **Previous** and **Next** or the arrow keys. **Best match** returns to the moment selected by the AI. Use **Edit exclusions** to discard results and change the scope. There is no search history. The temporary index requires memory without disk-backed swap. The [guide](manual/BUSCAR.md#english) explains the limits and what happens if the index fills up.

Use a short description of the image. If the results are sparse, enable **Include weak matches** and check the whole list. The local model can misinterpret a scene. A similarity score does not confirm the identity of a person or animal.

### Which AI runs here

[OpenAI CLIP ViT-B/32](https://github.com/openai/CLIP) compares images and selected video frames with prepared topic descriptions. The classifier combines visual signals, text and local rules. **Tesseract** looks for sensitive content in English and Spanish. When you enable **Group faces**, **YuNet** detects faces and **SFace** compares their appearance without assigning names. Face grouping skips private items. Running the program requires no account, API key or connection.

### What gets written to disk

The dry run shows the proposed paths before copying. A game screenshot with *Video games* as its primary topic might go to `Organized/Video games/partida.png` with **English folder names** selected. The default Spanish layout uses `Organizadas/Videojuegos/partida.png`. The original filename stays intact. Dates are optional. Including the topic in a folder for a video or other protected item needs permission to copy private items and a separate choice to show topics. Copies retain embedded sensitive data.

The [format table](manual/FORMATS.md) separates detection, analysis and copying. A [full CR2 and three AVI files](pruebas/evidencia/movimiento.txt) passed all six copy checks, including two duplicates. [Interruption tests](pruebas/evidencia/cortes-en.txt) preserved verified output and rejected inherited consent and folder language changes on resume.

### What the tests found

In an [81-image search test](pruebas/evidencia/buscar-equipos.txt), the Spanish query for screenshots returned 31 of 32 known examples with six false matches. For computer equipment it returned 27 of 37 with one false match. For video games it missed all four and incorrectly returned two images.

A [separate check of automatic tags](pruebas/evidencia/monitores.txt) on the same images recognized 21 of 28 new hardware photos and suggested the remaining seven. Two photos also received incorrect video game tags. [Search and automatic tags](manual/BUSCAR.md#what-direct-search-found) use different criteria. This is a small development sample. Check your own results before copying.

### Finding a scene in a video

When filtering by topic, the viewer can open a video at the first matching sample once you allow viewing. In [16 test clips](pruebas/evidencia/cortes-fauna.txt), the engine sampled all 48 segments and all 16 previews matched direct time queries. The clips were made from still images. Sampling can miss brief events and assign incorrect topics.

### Explore the code

| Component | Where to start |
| --- | --- |
| Window, language and themes | [Interface](pfsorter/interfaz.py) · [English](pfsorter/ingles.py) |
| Inventory and content | [Scanning](pfsorter/inventario.py) · [Analysis](pfsorter/medios.py) · [Privacy](pfsorter/privacidad.py) |
| File operations | [Paths](pfsorter/rutas.py) · [Preview](pfsorter/planes.py) · [Copies](pfsorter/exportar.py) |
| Linux isolation | [Launcher](seguridad/lanzar.c) · [Filters](seguridad/barrera.c) · [Flatpak](plataformas/flatpak/recinto.py) |

This first snapshot covers the core. Packaging, tests and build instructions are being added in stages. Do not run individual modules directly. Isolation depends on the launcher and the complete build.

### Test limitations

Accuracy varies by content and hardware. Copies retain embedded information, including location when present. Output files are unencrypted. Choosing a persistent catalog keeps work data between sessions. Use local, unsynced storage and a trusted desktop.

[GPL-3.0-or-later](COPYING) · No warranty to the extent allowed by law. See [third-party notices](NOTICE.md).
