<p align="center"><img src="assets/PenguinFrameSorter.svg" width="136" alt="Penguin Frame Sorter logo"></p>
<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Thousands of mixed photos and videos. Each one in its folder.<br>On your computer, offline, and it never deletes anything.</strong></p>
<p align="center"><a href="https://github.com/CyberDi3go/PenguinFrameSorter/releases"><strong>Download</strong></a> · <a href="#install">Install</a> · <a href="manual/USO.md#english">Guide</a> · <a href="manual/SEGURIDAD.md#english">Security</a> · <a href="README.md">Español</a> · <strong>English</strong></p>
<p align="center"><sub>Linux · Flatpak · Open source, GPL-3.0 · Version 2.0</sub></p>

<p align="center"><img src="assets/carpetas.en.webp" width="900" alt="Main screen with photos sorted into topic folders"></p>

Choose a folder and press **Start**. An artificial intelligence built into the app looks at every photo and video and sorts them by topic. Animals, landscapes, space, vehicles, technology, video games, documents, food and more. That is **41 topics in 13 folders**.

## What it does for you

| | |
|---|---|
| **Sorts on its own** | Puts each photo in the folder of its topic. When the first AI is unsure, a second one decides. Nothing is left for you to do |
| **Understands you** | An assistant searches, moves and corrects from what you type, in English or Spanish |
| **Finds things** | By what is in the picture, by the text in a document or from another photo |
| **Sets duplicates apart** | Identical copies only, compared byte by byte. It deletes none |
| **Keeps your progress** | Close it halfway. It carries on where it was |
| **Fits your desktop** | GNOME look in light, dark and OLED black. Adapts to 4K screens |

## Ask in your own words

<p align="center"><img src="assets/asistente.en.webp" width="900" alt="The assistant shows the cat photos and asks before moving two of them to the Pets folder"></p>

It shows what it is about to do and **waits for you to confirm**. Every change can be undone.

| Say something like | And it does this |
|---|---|
| "Find night photos with stars" | Shows the ones that match |
| "Create a Setup folder with the computer photos" | Selects them, shows them and waits for your yes |
| "From these, set the blurry ones aside" | Works only with the ones you selected |
| "Find this person" | Finds other photos they appear in |
| "Documents that mention the warranty" | Searches the text that appears in your photos |

With the assistant closed, you can also select photos and press **Move to…**.

<p align="center"><img src="assets/animales.en.webp" width="900" alt="Animals folder with dogs, cats, parrots and other birds, and two selected photos"></p>

## How accurate it is

<p align="center"><img src="assets/precision.en.svg" width="900" alt="In version 1.0, 37.5% filed correctly. In 2.0, 97.7% correct and 2.3% wrong"></p>

**With 600 random photos none of its AIs had seen, it got 99.0% right.** The margin goes from 97.8% to 99.5%. With videos it is around 95%.

The picture compares both versions with the same 2,176 public images, before the last adjustment. These are the project's own exams, with images that were not used to tune the app. Some topics are harder, such as drawings or very realistic video games. [Results for each topic and how it was measured](manual/MODELOS.md#english).

## Your photos are safe

- **It never deletes, overwrites or modifies a photo.** The app has no function to do so.
- **Looking touches nothing.** During analysis your photos are opened read-only.
- **You decide how to organize.** Move the files inside the same folder or create an organized copy somewhere else. You see a summary first and can undo it later.
- **Nothing leaves your computer.** It has no permission to use the network. There are no accounts, telemetry or servers either.

```text
Before                        After
Photos/                       Photos/
├── IMG_0412.jpg              ├── Animals/Cats/IMG_0412.jpg
├── IMG_0413.jpg              ├── Space/Astrophotography/IMG_0413.jpg
├── VID_0044.mp4              ├── Landscapes/Beach and sea/VID_0044.mp4
└── copy of IMG_0412.jpg      └── Duplicates set aside/…
```

## Install

**You need** Linux x86_64 with Flatpak, kernel **6.10 or later**, a desktop with X11 or Xwayland, 16 GB of RAM and about 15 GB of free space. Once installed it takes about 5 GB.

**1.** Download every file of the [latest release](https://github.com/CyberDi3go/PenguinFrameSorter/releases) into the same folder and open a terminal there.

**2.** Join the parts. It checks that everything arrived intact.

```sh
bash join.sh
```

**3.** Add Flathub. It is only used to download the shared Flatpak platform.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

**4.** Install. A previous version is updated in place.

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Open it from the application menu. The source code ZIP offered by GitHub does not install the app.

## Start in four steps

1. **Choose** your photo folder and confirm that you have another copy elsewhere.
2. **Start.** Keep using the computer while it works, or close it and continue another day.
3. **Review** whatever you like. Select and move, or tell the assistant.
4. **Organize.** Choose the same folder or a copy in another one.

<p align="center"><img src="assets/claro.en.webp" width="900" alt="The same screen in the light theme"></p>

## Frequently asked questions

<details>
<summary><strong>Do I need a graphics card?</strong></summary>

No. It works on any 64-bit Intel or AMD processor. If your card is supported, it is faster and more accurate, because it can use the large second AI. You can turn it off in **Preferences**.

| Card | What happens |
|---|---|
| AMD | Used from 2 GB of its own memory, for the light second AI from about 6 GB and for the accurate one with about 9 GB free |
| Intel | Used if it is faster than your processor |
| NVIDIA with the free driver (nouveau) | Used |
| NVIDIA with the official driver | The processor does the work. That driver is closed and cannot be isolated the same way |

The project's tests use simulated cards. If yours does not pass the initial check, the processor does the work with the same results. [How the card is isolated](manual/SEGURIDAD.md#the-graphics-card).
</details>

<details>
<summary><strong>Which files does it recognize?</strong></summary>

JPEG, PNG, WebP, HEIC, AVIF, JPEG XL, GIF, TIFF, RAW from many cameras, MP4, MOV, MKV, WebM, AVI and more. Live Photos and Motion Photos too. [Full list](manual/FORMATOS.md#english).
</details>

<details>
<summary><strong>Which AI does it use?</strong></summary>

Google's SigLIP 2 recognizes the photos. Gemma 4 12B, also from Google, then looks at them in more detail and both decide together. Alibaba Cloud's Qwen3-VL 4B understands your requests, and acts as the second AI if your computer has less memory. All three are open, included and run on your computer. [More about the models](manual/MODELOS.md#english).
</details>

<details>
<summary><strong>What if it gets one wrong?</strong></summary>

Move the photo where it belongs. Your decision overrides the AI, even if you analyze the folder again. `Ctrl+Z` undoes the last change.
</details>

<details>
<summary><strong>How do I uninstall it?</strong></summary>

With `flatpak uninstall --user local.pfsorter.PenguinFrameSorter`. Your photos stay where they are. Your progress stays in `~/.penguinFrameSorter` until you delete it.
</details>

## Isolated by design

Each task runs in a separate process with the minimum it needs. If a protection is missing, the app does not open.

| Who | What it can do |
|---|---|
| Photo and video readers | See one file that is already open. They write nothing |
| AI and assistant | See pixels and what you type. They touch no files |
| Graphics card | Receive reduced pixels. It sees no names, paths or files |
| The one that moves files | Change their folder when you confirm. It cannot read, write or delete them |

It uses the barriers of Flatpak, [Landlock](https://docs.kernel.org/userspace-api/landlock.html) and seccomp. Every component comes from its [official source](manual/PROCEDENCIA.md#english) and is checked by SHA-256. You can [build it yourself](manual/RECONSTRUIR.md#english) and see [what was tested](manual/EDICION.md#english).

No program is infallible and this one has no independent audit. [What it protects and what it does not](manual/SEGURIDAD.md#english).

> [!WARNING]
> **No warranty or liability.** The program is provided as is. To the extent permitted by law, CyberDi3go and contributors are not liable for data loss or other damage. Make a backup first and check that it opens. Full terms in sections 15 and 16 of the [GPL-3.0](COPYING).

## Development

Start with [CONTINUAR.md](CONTINUAR.md#english). The rules and code map, also for AI assistants, are in [AGENTS.md](AGENTS.md). To report a security problem, see [SECURITY.md](SECURITY.md).

<p align="center"><sub>A <strong>CyberDi3go</strong> project · <a href="COPYING">GPL-3.0-or-later</a> · Code generated entirely by AI · <a href="NOTICE.md">Components and licenses</a><br>Screenshots use <a href="manual/CAPTURAS.md#english">public domain photos</a> and sample counts.</sub></p>
