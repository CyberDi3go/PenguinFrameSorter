<p align="center"><img src="assets/PenguinFrameSorter.svg" width="128" alt="Penguin Frame Sorter logo"></p>
<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Sorts your photos and videos into folders by topic.<br>On your computer, offline, without touching the originals.</strong></p>
<p align="center"><a href="README.md">Español</a> · <strong>English</strong> · <a href="manual/USO.md#english">Guide</a> · <a href="manual/MODELOS.md#english">Accuracy</a> · <a href="manual/SEGURIDAD.md#english">Security</a> · <a href="NOTICE.md">Licenses</a></p>

<p align="center"><img src="assets/carpetas.en.webp" width="820" alt="Topic folders, each with a cover photo"></p>

Choose a folder, press **Start**, and an AI built into the app looks at each photo and puts it in its topic. Animals, people, landscapes, astrophotography, vehicles, computers, video games, screenshots, documents, food and more. There are **38 topics in 12 folders**.

- **Simple.** Three sections, Folders, Duplicates and To review. GNOME look in light, dark and OLED black.
- **Private.** No connection, accounts, telemetry or servers. The AI models are included.
- **Safe for your photos.** Originals are opened read-only. They are never moved, changed or deleted.
- **Two AIs to choose from.** A fast one and a slower one with high accuracy.
- **Processor and graphics card.** The AI uses a compatible AMD card when there is one. Turn it off in Preferences.
- **True duplicates.** Exact copies only, compared by SHA-256 and byte by byte.
- **Keeps your progress.** If it closes halfway, it carries on where it was.
- **Search in your own words.** Type "dog on the beach" to see the closest matches.
- **Spanish and English.** The size adapts to 4K screens.

## How accurate it is

| | Filed correctly | Filed wrongly | Unsure |
|---|---:|---:|---:|
| AI in 1.0.1 | 37.5% | 4.4% | 58.1% |
| **2.0, fast AI** | **94.6%** | 1.1% | 4.3% |
| **2.0, high accuracy** | **95.9%** | 1.6% | 2.5% |

Measured with 2,198 public images that were not used to tune the app. **Results with your photos may vary.** Unsure ones go to **To review** so you decide. [Results by topic and method](manual/MODELOS.md#english).

<p align="center"><img src="assets/animales.en.webp" width="410" alt="Animals folder with two selected photos"> <img src="assets/claro.en.webp" width="410" alt="The same window in the light theme"></p>
<p align="center"><sub>Screenshots use test drawings and made-up counts.</sub></p>

## Install

Linux x86_64 with Flatpak, X11 or Xwayland and kernel **6.10 or later**. 8 GB of RAM for the fast AI, 16 GB or more for high accuracy. It works on any 64-bit processor. With a compatible AMD graphics card, [it uses it to go faster](manual/SEGURIDAD.md#the-graphics-card).

1. Download every file of the [latest release](https://github.com/CyberDi3go/PenguinFrameSorter/releases) into the same folder and open a terminal there.

2. Join the parts. The script checks the result.

```sh
bash unir.sh
```

3. Add Flathub, used only to download the shared Flatpak platform.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

4. Install. A previous version is updated in place.

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Open it from the application menu. The source ZIP offered by GitHub does not install the app.

## Use

1. **Choose** your photo and video folder and confirm that you have another copy.
2. **Start.** Keep using the computer, or close it and continue another day.
3. **Look and correct.** Select photos and press **Move to…** if something is in the wrong place.
4. **Create the copies.** They go to a new folder with one subfolder per topic. Each is compared with its original.

[Full guide](manual/USO.md#english) · [Supported formats](manual/FORMATOS.md#english)

## Why you can trust it

- Flatpak only grants the window, the graphics card and its own `~/.penguinFrameSorter` folder. No network, microphone or camera.
- A single confined process handles the card. It sees no files, names or paths.
- Photos are opened in separate processes with [Landlock](https://docs.kernel.org/userspace-api/landlock.html) and seccomp. If a protection is missing, it does not start.
- Everything is open source, from official sources and verified by SHA-256. [Where each piece comes from](manual/PROCEDENCIA.md#english).
- You can [build it yourself](manual/RECONSTRUIR.md#english) and [see what was tested](manual/EDICION.md#english).

No program is infallible and this one has no independent audit. [What it protects and what it does not](manual/SEGURIDAD.md#english).

> [!WARNING]
> **No warranty or liability.** The program is provided as is. To the extent permitted by law, CyberDi3go and contributors are not liable for data loss or other damage. Make a backup first and check that it opens. Full terms in sections 15 and 16 of the [GPL-3.0](COPYING).

## Development

Start with [CONTINUAR.md](CONTINUAR.md#english). Rules and the code map, also for AI assistants, are in [AGENTS.md](AGENTS.md). Report security problems as described in [SECURITY.md](SECURITY.md).

A **CyberDi3go** project · [GPL-3.0-or-later](COPYING) · Code generated entirely by AI · [Components and licenses](NOTICE.md)
