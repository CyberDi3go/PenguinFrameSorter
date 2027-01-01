<p align="center"><img src="assets/PenguinFrameSorter.svg" width="128" alt="Penguin Frame Sorter logo"></p>
<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Sorts your photos and videos into folders by topic.<br>On your computer, offline, and it never deletes anything.</strong></p>
<p align="center"><a href="README.md">Español</a> · <strong>English</strong> · <a href="manual/USO.md#english">Guide</a> · <a href="manual/MODELOS.md#english">Accuracy</a> · <a href="manual/SEGURIDAD.md#english">Security</a> · <a href="NOTICE.md">Licenses</a></p>

<p align="center"><img src="assets/carpetas.en.webp" width="820" alt="Topic folders, each with a cover photo"></p>

Choose a folder, press **Start**, and an AI built into the app looks at each photo and puts it in its topic. Animals, people, landscapes, astrophotography, vehicles, computers, video games, screenshots, documents, food and more. There are **38 topics in 12 folders**.

- **Simple.** Three sections, Folders, Duplicates and To review. GNOME look in light, dark and OLED black.
- **Private.** No connection, accounts, telemetry or servers. The AI models are included.
- **You decide where.** Organize that same folder or create an organized copy somewhere else.
- **Never deletes or modifies a photo.** If you organize the same folder, files only change place. You see a summary first and can undo it later.
- **An assistant you can ask.** "Show me the invoices from 2023", "move these to Travel", "find this person". It shows what it is about to do and waits for your approval.
- **Search in your own words.** By what is seen in photos and videos, by the text of a document, or from an example photo.
- **As few doubts as possible.** When the AI is unsure it says so, and a second AI looks at those photos on its own.
- **Processor and graphics card.** The AI uses a compatible AMD card when there is one. Turn it off in Preferences.
- **True duplicates.** Exact copies only, compared by SHA-256 and byte by byte.
- **Keeps your progress.** If it closes halfway, it carries on where it was.
- **Spanish and English.** The size adapts to 4K screens.

## How accurate it is

| | Filed correctly | Filed wrongly | Unsure |
|---|---:|---:|---:|
| AI in 1.0.1 | 37.5% | 4.4% | 58.1% |
| **2.0 AI** | **95.5%** | 1.2% | 3.2% |

Measured with 2,198 public images that were not used to tune the app. **Results with your photos may vary.** Unsure ones go to **To review** so you decide. [Results by topic and method](manual/MODELOS.md#english).

<p align="center"><img src="assets/animales.en.webp" width="410" alt="Animals folder with two selected photos"> <img src="assets/claro.en.webp" width="410" alt="The same window in the light theme"></p>
<p align="center"><sub>Screenshots use test drawings and made-up counts.</sub></p>

## Install

Linux x86_64 with Flatpak, X11 or Xwayland and kernel **6.10 or later**. 16 GB of RAM and about 15 GB of free disk space to install it, 5 GB once installed. It works on any 64-bit processor. With a compatible AMD graphics card, [it uses it to go faster](manual/SEGURIDAD.md#the-graphics-card).

1. Download every file of the [latest release](https://github.com/CyberDi3go/PenguinFrameSorter/releases) into the same folder and open a terminal there.

2. Join the parts. The script checks the result.

```sh
bash join.sh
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
3. **Look and correct.** Select as many photos as you like and press **Move to…**, or tell the assistant.
4. **Organize.** Choose **Organize this same folder** or **Create organized copies in another folder**. Duplicates go to a separate folder and none is deleted.

[Full guide](manual/USO.md#english) · [Supported formats](manual/FORMATOS.md#english)

## Why you can trust it

- Flatpak only grants the window, the graphics card and its own `~/.penguinFrameSorter` folder. No network, microphone or camera.
- A single confined process handles the card. It sees no files, names or paths.
- A single process can move files. It cannot read, write or delete them, and it only exists when you ask for it.
- The assistant proposes and the app checks. Nothing changes until you confirm, and everything can be undone.
- Photos are opened in separate processes with [Landlock](https://docs.kernel.org/userspace-api/landlock.html) and seccomp. If a protection is missing, it does not start.
- Everything is open source, from official sources and verified by SHA-256. [Where each piece comes from](manual/PROCEDENCIA.md#english).
- You can [build it yourself](manual/RECONSTRUIR.md#english) and [see what was tested](manual/EDICION.md#english).

No program is infallible and this one has no independent audit. [What it protects and what it does not](manual/SEGURIDAD.md#english).

> [!WARNING]
> **No warranty or liability.** The program is provided as is. To the extent permitted by law, CyberDi3go and contributors are not liable for data loss or other damage. Make a backup first and check that it opens. Full terms in sections 15 and 16 of the [GPL-3.0](COPYING).

## Development

Start with [CONTINUAR.md](CONTINUAR.md#english). Rules and the code map, also for AI assistants, are in [AGENTS.md](AGENTS.md). Report security problems as described in [SECURITY.md](SECURITY.md).

A **CyberDi3go** project · [GPL-3.0-or-later](COPYING) · Code generated entirely by AI · [Components and licenses](NOTICE.md)
