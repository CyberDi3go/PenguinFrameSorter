# Penguin Frame Sorter 1.0-dev · Offline trial

[Español](EMPEZAR.md) · **Validation pending. Use the disposable sample only.** This is an independent test build. It has no Arch endorsement, trusted publisher signature, established reputation or independent security audit. If you require those credentials, leave the launcher closed and inspect the text-only review kit. Read [the security notes](SAFETY.md) before running a test.

## Pick a package

- **Portable** runs from its extracted folder. You can choose separate local folders that pass the safety checks. This page describes that workflow.
- **[Flatpak](FLATPAK.md#english)** uses a single file for the application and models. The installer may need to download the shared Freedesktop 26.08 runtime once. This CPU build installs without personal folder permissions. Grant only the exact read-only source and, if saving results, the required writable folders. Use the examples in that guide to access the sample directly.

In either build, start with `1 Recuento`. Check that the home screen reports blocked networking. Stop if a source, network or path safety check fails.

## Before opening the app

1. Check the SHA-256 of `PenguinFrameSorter-1.0-dev-arch-x86_64.tar.zst` and `Muestra-PenguinFrameSorter.tar.zst` against a reference you trust. Your file manager may have a checksum tab. The hashes supplied with the files detect changes relative to that list. A hash alone cannot identify its publisher.
2. Extract both archives, preserving directories and permissions. Use a private, local, unsynced Linux disk such as ext4, XFS or Btrfs. Keep the two folders separate. Never place the program or its models inside the source, catalog or export folder. Avoid aliases, nested mounts, shared desktops and external indexing. Keep an independent backup of any irreplaceable files away from this trial.
3. You need x86-64 Linux, glibc with at least `GLIBC_2.39`, local X11 or Xwayland, unprivileged user namespaces, private mounts, seccomp and `openat2`. On Arch these come from the normal system and graphical session. Use an archive manager with Zstandard support and a UTF-8 locale. The portable folder already contains its other dependencies. Do not install Debian packages on Arch. If the system denies isolation, stop the test. Keep its security policy in place.
4. Open `PenguinFrameSorter 1.0-dev` and double-click **PenguinFrameSorter** as a normal user. Only allow execution after verifying the file. The program opens in Spanish and dark mode. Click **English** near the bottom left before opening a catalog. Select **Light** or **Dark** as needed. The language and theme reset on exit. To switch language later, return to **Selection** and choose **Change source**. Close any memory-only trial only when you are ready to lose its temporary decisions.

## Count seven files without saving

- Check **Network blocked**, **System status** and **Formats and engines** on the first screen. Files are never selected automatically. Detection of a GPU alone does not mean acceleration is active. The optional AMD path runs an inference check first.
- The folder picker initially lists nothing. Check or type an absolute path, then click **Open** or press Enter to list one level. Double-click to enter a folder. Editing the path clears the previous list. Check the open folder before selecting it.
- Under `Prueba PenguinFrameSorter/1 Recuento` choose `origen` as the source. Keep `Lote adicional` in scope. Use **Memory only** for a trial without a persistent catalog, menu changes or exports. This mode is limited to 5,000 entries and a 128 MiB catalog. It is unavailable if disk swap cannot be ruled out. Leave system protections enabled.
- To test saving, resuming or exporting, use a separate run. Leave **Memory only** clear and select the empty `catalogo` folder next to `origen`. Do not select the parent of both. For encryption use a fresh catalog and a unique test password of at least eight characters. Keep it safe. There is no password recovery.
- Confirm you selected disposable files, then choose **Review folders**. Ctrl-select `Lote` and `Reserva` and choose **Exclude selected**. The list must contain exactly two excluded roots. You can also check multiple folders with Shift or search branches you have already expanded.
- Choose **Entire selection**, leave OCR enabled when available, click **Start**, and review the confirmation. Expect **7 media paths, 4 distinct contents and 3 extra copies**. A text document is accounted for separately. The excluded JPEG remains outside the count. The edited photo is distinct. A lock marks private review.

If you know which folders to exclude, click **Add paths**. Enter one path per line. For the first sample, enter `Lote` and `Reserva` on separate lines. Choose **Add to exclusions** and review the list. AI search offers the same option. [Example and limits](BUSCAR.md#exclude-folders-without-expanding-the-tree).

If you see **Changes to review** when reopening a catalog, the tree, scan and switch to search are locked. The safest option is to close the app and restore the folders on disk. To use the new layout, select the flagged entries on the right and click **Review selected**. Confirm **Remove from selection** only if you recognize the change. This removes exclusions and leaves all files in place. **Before starting**, exclude every location to protect again, including any folders that have moved or been renamed.

## Search a folder without saving

In **[AI search](BUSCAR.md#english)** enter `mountains at sunset` and select a test folder. Choose **Review exclusions**, check every branch to leave out and confirm **Search**. The search profile stays in memory. Both photos and videos are scanned. Filter results by type or try another topic without creating a disk catalog. Open one sample or authorize **Show page**. If the results seem sparse, select **Include weak matches**. Use **Edit exclusions** to stop the scan, revise your choices and start again. Closing the search discards the index and query.

## Verify the copies

**The default is to sort by topic.** Keep year and month unchecked. A photo can appear in several categories in the library. One accepted topic determines the main copy’s folder, for example `Organizadas/Paisajes y viajes/lago.png`. Extra copies go to `Repetidas`. Protected files need separate permission and their own branch. Check the planned folder tree first. Capture dates remain in the file even when there are no date folders.

To choose the folder for a photo with several tags, use **Tag**, confirm the desired topic and select **Use as primary topic for copies**. This leaves the other tags in place. Custom topics get stable codes such as `Category 15` in the English layout so the names you entered remain in the catalog.

**Folder language.** New folder names default to Spanish. Select **English folder names** to use `Organized/Landscapes and travel/lago.png`, `Duplicates` for additional copies and `Private` for protected items. File names remain unchanged. The app language and export layout are independent. Use the same folder setting to resume an interrupted export. Changing this setting creates a separate plan that needs fresh approval.

With permission to copy protected items, the default destination for analyzed private media is `Privadas/Organizadas/Revisión privada`. If you also select **Show topics in its folder names**, folder names can reveal the topic. Inspect **View tree** before confirming. Videos are protected even when the sampled frames show no sensitive information. Their exact repeats go to `Privadas/Repetidas`. Omitting the private group leaves those items pending and the overall export incomplete.

1. With a saved catalog, click **Export copies** and select `1 Recuento/copias`. For this synthetic test leave the folder names in Spanish and choose **Include private copies separately**. Click **Preview**, then **View tree**. Verify that `copias` is still empty. Allow roughly the size of all selected bytes plus the safety margin.
2. Check the separate `Privadas` destination. Copies retain embedded metadata including GPS when present. They are unencrypted. Authorize this destination separately only if appropriate, then choose **Create copies**. Without that authorization, private paths stay pending.
3. Expect **7 verified and 0 pending**. The new `PenguinFrameSorter-…` folder contains four primary and three extra copies across all branches, plus a manifest. Check that the eight original media paths and the document remain in place. There should be no export of the JPEG below `Lote`.
4. Open **Reports** and authorize the private path report. Double-click a row to inspect the full result, including attributes. Identical bytes and limited filesystem fidelity can occur together. Copy creation time, status change time, permissions, extended attributes and timestamp precision may differ. If a file is missing, a source changed or the report shows an integrity issue, stop and preserve the test state for investigation.

## Try batch review

Use `2 Galería` and its own `origen`, `catalogo` and `copias` folders. Exclude `Lote` and `Reserva` again. The full selection should have **28 media paths, 26 distinct contents, 2 extra copies and 2 sidecars**. These drawings and generated clips are functional tests. Accuracy on a personal collection is unknown.

- **Library** shows one representative per content. **All paths** shows every included path. **Duplicates** requires size, SHA-256 and full byte equality. Use **View group** for duplicates or similar images. Select two to compare them with zoom. Similarity alone never establishes equality.
- Adjust tile size and try `portraits` or `videos of landscapes`. Search combines known English and Spanish terms, categories and confirmed names locally. Results can be empty. It does not search OCR transcripts. Filter by folder, date, device, media type, confidence, quality or person. The folder lists count public paths only.
- Select a topic to switch between **Whole topic**, **Accepted** and **To confirm**. These totals count the whole topic before applying the view or other filters. **To confirm** shows uncertainty about the selected topic only. The review queue can include uncertainty about any topic. The evidence filter refers to the selected topic.
- Select a batch with Ctrl or Shift. **All results** also covers other pages and asks for confirmation. Use **Tag** for positive or negative corrections. Keep separate examples for evaluation and keep variants of a scene together. **Ctrl+Z** undoes a supported batch action.
- Double-click or press Space to open the viewer. The left arrow sets an item aside, down defers it and right keeps it. All three are reversible catalog decisions. They never delete a file or exclude it from a full export. Space in the video viewer toggles sampled, silent playback. Sampling can miss a scene.
- To find a specific scene, select and apply **one topic** in the filter. After you allow viewing, the video viewer seeks to the earliest analysed sample with enough evidence for that topic. **Review page** shows a time under each thumbnail that jumped to a sample. Text search alone or a manual tag without a matching sample does not select a time. Use the timeline to return to the beginning.
- **Private review** requires an explicit action to show an item or a page. Check who can see your screen. Private items stay protected when renamed or retagged. Videos and other uncertain items are hidden conservatively.
- **Group faces** is optional. Only you can name or confirm a person. Face groups may need splitting, merging or correction. Animal categories describe a type. Assign the same reference label to at least two public images with different content. Add counterexamples if appropriate, then rerun the analysis to test possible matches. Suggestions still require review.
- **To review** includes uncertain predictions. **Unclassified** covers items with no accepted label. **Analysis failed** indicates technical problems. Confidence measures evidence, without promising an accuracy percentage.

## Resume and close

A diverse sample inventories the allowed tree and selects at most 96 distinct items from up to 192 candidates. The remaining items stay hidden until assessed. To finish or export, use **Entire selection** or **Resume**. Pause and cancel may take effect at the next safe point. Reopen the same source and catalog with the same encryption choice and password. Check the exclusions again. For existing exports, repeat the preview with the same options and destination and choose **Resume copies** when available.

**Memory only** discards temporary decisions at exit or source change. A saved catalog remains in `catalogo/Catalogo PenguinFrameSorter/memoria.sqlite`. A recovery journal may remain after an interruption. Leave it intact. Only authorized exports, their manifest and any interrupted provisional files are kept in the destination. They are never automatically cleaned up.

Before selecting a collection you can choose **Settings → Add to menu**. The existing `~/.local/share/applications` directory must belong to you. To remove the shortcut use **Settings → Remove shortcut** from the same portable folder. You can then remove only the application folder. Keep the catalog, originals and exports separate. No app cache, persistent thumbnails, diagnostic logs or background service are needed after a normal exit. Desktop services can keep their own records.
