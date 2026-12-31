# Penguin Frame Sorter 1.0-dev · Verification status

[Español](ESTADO.md) · [Test report](RESULTS.md) · [Formats](FORMATS.md) · [Safety](SAFETY.md) · [Security notices](AVISOS.md)

**Validation pending. Use disposable files only.** This project has no prior reputation as a published application, distribution endorsement or independent security audit. If your policy requires those assurances, keep the program closed and review the source as text. No tests used a personal collection.

| Status | Meaning |
|---|---|
| Tested | Implemented and exercised successfully at least once within the stated scope |
| Untested | Implemented, specific path or condition still untested |
| Pending | Part of the feature or its assessment is incomplete |
| Blocked | Requires unavailable resources or independent authority |

Each row applies to its stated scope. Test identifiers A through K correspond to the [evidence report](RESULTS.md). The public repository carries development source. Trademark clearance and distribution of public binaries remain open.

## 01 · Originals and metadata

| Requirement | Status | What was verified and where the limit lies |
|---|---|---|
| OS-level read-only access | Tested | Private read-only mounts and cumulative system call filters. Supports an already read-only source. The reader supplies descriptors. A, B and C |
| Names, contents, timestamps and attributes at source | Tested | Independent comparisons before and after each exercise. No-atime reads, cancellation and forced termination. The app has no action to delete, convert, repair or edit originals |
| Separation and aliases | Tested | Checks every component, mount identity, device, inode and ancestry. Rejects symlinks, nested mounts and overlaps among source, catalog and output. Reserves program, model, display authorization and menu locations |
| Embedded metadata | Tested | A new output gets two full SHA-256 and byte-for-byte comparisons, before and after publication. The app compares readable fields and flags unavailable readers. No re-encoding. E and I |
| Sidecars and associations | Tested | XMP, AAE, full-name JSON, DNG with JPEG, Live Photos and embedded motion examples retain their bytes and names. Ambiguous links require review |
| Destination attributes | Tested | Reports modification, access, creation and status-change times, permissions and additional attributes separately. Restricts unsafe attributes. Copies can have different creation and status-change times. F and I |
| Volumes in a virtual Arch system | Tested | Verified and rechecked 12 of 12 paths across Btrfs, XFS, exFAT and ext4. exFAT served only as a source. The subvolume alias was rejected. Exclusions held. I |
| Every file and disk combination in a real collection | Blocked | Physical media and personal files were outside the test scope. Lower time precision was tested in a simulation and on virtual ext4 with 128-byte inodes. Insufficient capacity or precision may leave incidents or differences |

## 02 · Selection and progress

| Requirement | Status | Scope |
|---|---|---|
| Local startup and folder picker | Tested | Reports engines and isolation. No personal library discovery, desktop history or automatic previews. The picker waits for an explicit open request |
| Spanish and English, dark and light | Tested | Starts in Spanish and dark mode. Change language before opening a catalog. Preferences last for the session. Both graphical exercises and evaluation panels at widths of 740 and 1,060 pixels were checked |
| Optional RAM-only catalog | Tested | SQLite in memory. No workspace, menu changes or copies. Profile and decisions expire at exit. Limits of 5,000 entries and 128 MiB for this catalog. Write denial, forced exit and refusal with disk-backed swap were exercised |
| Folder tree and exclusions | Tested | Check boxes, Ctrl and Shift, batch actions, direct path input and filtering of loaded names. The tree loaded 2,013 siblings in three explicit pages in each language. Counts marked roots without counting their contents. C |
| Profile, resume and representative changes | Tested | The catalog retains progress for its source. A changed or missing excluded root locks the scan and the switch to search pending explicit review. Changing scope discards old filters, previews and view data. Existing copies remain intact. A and C |
| Diverse sample or full scan | Tested | Up to 96 distinct contents selected from up to 192 candidates across folders, camera metadata, dates and visual patterns. Complete and resumed scans run without per-image approval |
| Sample coverage | Tested | Kept two device categories, two time periods and eleven visual combinations in 105 synthetic images. Some scenes or cameras may be missed. File time used for sampling never becomes a capture date |
| Progress, pause and cancellation | Tested | Phase, counts, bytes, rate, memory, space and an estimate when observations permit. Cancelled with two active decoders and resumed after excluding a branch. Partial catalog records stay hidden until privacy review |

## 03 · Security and privacy

| Requirement | Status | Scope |
|---|---|---|
| Inbound and outbound network | Tested | Launcher filters and private namespaces with further socket restrictions once Qt starts. Active denial tests and separate observation on a closed virtual network. D and J |
| Workers and local communication | Tested | Anonymous UNIX socket pairs, file descriptors, ephemeral processing and separate catalog and output roots. Normal display access is local X11. The source field did not claim the X11 clipboard or primary selection on either synthetic display |
| Network paths, special resources, links and automounts | Tested | Synthetic mount tables and real aliases in the lab. No remote resource mounted. Use only known local disks outside synchronized folders |
| Untrusted input and limits | Tested | Bounded messages, plain text, per-component checks, execution restrictions, memory, dimension and time limits. Isolated codecs do not follow external references. Native matrix bindings check byte counts, shapes, alignment and overlap. E |
| Missing protection | Tested | Refusal before access to media. Some early native failures precede the graphical warning. See [exit codes](SAFETY.md) |
| OCR, barcodes and logs | Tested | Tesseract and ZBar in memory. No retained marker matches in the failure or journal tests. OCR is disabled if swap safety cannot be established. K |
| Catalog encryption | Tested | Argon2id and field-level SecretBox, private permissions and rejection of incorrect passphrases. Structural fields remain visible. Copies and originals are outside this encryption |
| Opening a catalog | Tested | Structure, permissions and header checks. Fourteen invalid inputs rejected without overwrite. Normal encrypted reopening verified. A valid-looking database can still contain untrusted data |
| Model files and hashes | Tested | Packaged resources checked against the inventory. Portable replacement requires the complete matching model set from a local directory, then uses CPU. Weights load without object deserialization |
| Host, display, hibernation, hardware and external services | Blocked | Outside app control. The app cannot guarantee that another program leaves no traces or neutralize pre-existing malware |

## 04 and 05 · Formats, sets and duplicates

| Requirement | Status | Scope |
|---|---|---|
| Signatures and accounting | Tested | Randomized names, mixed case, Unicode, misleading or missing extensions, empty inputs and permissions. An image deliberately named like a skipped document may be omitted |
| Photos, animations, DNG, video and HDR | Tested | Specific cases in the [format matrix](FORMATS.md). Sampling and refinement. HDR previews are SDR approximations. The program can miss short scenes and does not provide professional color proofing |
| RAW metadata samples | Tested | Preserved ten paths. LibRaw supplied previews for two DNG, one NEF and one RW2. Six CR2, CR3, RAF, MRW or generic RAW samples failed visual analysis. E and I |
| One full RAW file and three AVIs | Tested | Developed a 3596 × 2360 CR2. Seven frames per Cinepak, FFV1 and MSMPEG4v3 clip. Verified six copies including two additional occurrences, with one exclusion. E and I |
| Other full RAW camera variants | Untested | LibRaw and embedded previews where available. More full sensor files with documented provenance are needed |
| Sets and versions | Tested | Uses recognized identifiers and metadata. Names are weak evidence. Separate physical files from logical relationships and keep variants. E and I |
| Hard links and exact duplicates | Tested | Separate path and inode counts. Compare size, complete digest and bytes. One primary and N−1 additional occurrences. Stable initial choice with manual override. B and H |
| Similarity, comparison and zoom | Tested | Bounded approximate visual index for eligible items. Burst candidates use capture context. Exact and similar matches have separate views. **View group** shows alternatives. Nothing is discarded automatically |
| Complete coverage of bursts, crops, transcoded video and private files | Pending | The catalog similarity index can miss variants and excludes protected items. Sampled video stays under private review |

## 06 · Topics, people and uncertainty

| Requirement | Status | Scope |
|---|---|---|
| Local recognition | Tested | OpenAI CLIP ViT-B/32, Spanish and English OCR, file and capture evidence. Eleven initial topics plus general dog, parrot and other bird categories. Can show multiple labels, reasons and internal scores |
| Screenshots and crops | Tested | Visual evidence, aligned controls and text cues. Weak cases remain for review. A photo of a monitor can still be mistaken for a screenshot or contain text too small for OCR. G includes screens, crops, hardware and synthetic monitors |
| Custom topics, thresholds and batch corrections | Tested | Renaming a label does not retrain the model. Eligible local positive and negative examples are reused, up to 48 per topic and sign. Manual decisions prevail. Tested groups of 26, cancellation, training exclusions and undo in both languages with and without a disk catalog |
| Individual pets | Tested | Requires species evidence and at least two eligible positive references. Individual matches remain suggestions. Functional test only. G |
| People and faces | Tested | Optional YuNet and SFace on eligible items. Approximate grouping, naming, split, merge, false-positive corrections and undo. No automatic kinship or identity claim |
| Preventive shielding | Tested | Placeholders and explicit access, page review, protection of copies and components, separate destination consent. No persistent thumbnails. Sampled video stays private. All items stay private when OCR is off |
| Jump to a topic in a video | Tested | After authorization, the viewer and page review use the first matching catalog sample. Sixteen of sixteen matched direct timestamp previews on photo sequences. All sixteen unauthorized requests failed. Manual tags never invent a timestamp |
| Sensitive document coverage | Pending | Text, barcode, document and visual signals may miss a risk or flag an ordinary image. All twelve items in one external set needed private review, reducing face grouping coverage. Document subtypes are not certified |
| Separate quality measurements | Tested | Per-topic reports distinguish development sets, held-out samples and related variants. In the twelve-image set, both photographs with people were among five candidates. Neither was accepted automatically. See [measurements](RESULTS.md) and [retrieval](BUSCAR.md#english) |
| Accuracy on private collections | Blocked | The public and synthetic tests cannot establish it |

## 07 · Review, search and copies

| Requirement | Status | Scope |
|---|---|---|
| Independent visual search and exclusions | Tested | Local CLIP and in-memory ranking by the best sampled frame. No OCR, face analysis or disk catalog in this mode. The search picker refused five external paths and three access changes. Seven identity changes were tested. Tested live results, new phrases, stopping, changed exclusions, expiry of access, both languages and simulated collections of 200,000 records with 200,000 or 320,000 vectors. [Details](BUSCAR.md#english) |
| Gallery and combined filters | Tested | Adjustable grid, counts, months, directories and eligible camera metadata. Filters combine known English or Spanish terms, labels and group names. Eight paired queries compared. Limited free text comprehension. No search history or searchable transcripts |
| Rapid review | Tested | Batch actions on selections or filters, comparison, zoom, keyboard arrows, reversible flags, page position and undo. Setting an item aside leaves it in the copy plan |
| Video and animation | Tested | Local frame viewer without audio and with limited refresh rate. Sampled timestamps and review points. Full audiovisual playback is outside scope |
| Planning and consent | Tested | Preview before creating outputs. Tree and pages, conflicts, outstanding paths, block allocation, margin of at least 16 MiB or 5% and separate consent for private copies |
| Physical organization | Tested | New output tree, original names, duplicate groups, optional dates, one primary per content and assigned sidecars. Secondary tags stay as IDs in the catalog and manifest. Built-in folder names or custom topic IDs. Spanish or English output independent of UI language |
| No replacement, resume and reporting | Tested | Exclusive partial files, synchronization, `renameat2` without replacement, verification after publication and attribute checks on resume. Private map on request. Long paths, control characters and non-UTF-8 names tested. B, E, F and I |
| Simulated power interruption | Tested | Stopped an Arch guest after writing a first block. Rechecked the completed output, copied the outstanding item and retained the incomplete file without counting it as a success. F |
| Physical power loss or unrecoverable device failure | Untested | Injected I/O failures and device identity changes. No destructive physical test |

## 08 · Resources and resume

| Requirement | Status | Scope |
|---|---|---|
| CPU, RAM, space and costs | Tested | Estimates based on actual progress. Reports the engine, component RSS and available space. Aggregate lab peak RSS and current GUI memory measure different things |
| Resource profiles | Tested | Low resource use, Balanced and High accuracy profiles. Low resource use runs one worker. The others allow up to 16 depending on CPU threads and RAM, tested with 1 to 4. Image sides up to 672, 1,024 and 1,536 pixels. Up to 3, 5 and 9 initial video samples plus refinements, subject to resource and format limits. All profiles use the same copy checks |
| Optional AMD GPU | Untested | amdgpu device checks, VRAM and Vulkan inference code exist in the portable build. Physical AMD verification is blocked by lack of hardware. Software Vulkan, worker loss and CPU fallback were exercised separately |
| Bounded reads, paging, reuse and transactions | Tested | Blocks, bounded queues, on-demand views, similarity indexes, SQLite and writer locks. Rechecks inventory before reuse. Separate tests with 100,000 files, 200,000 files containing 2,000 distinct items, 200,000 paths sharing eight images and 200,000 distinct simulated records. H |
| Video size and length | Tested | Two separate MP4 cases. A sparse file larger than 4 GiB was copied and verified in full. A three-hour repeated color pattern tested seeking and private copying |
| Mechanical disks, long real videos and 200,000 unique real contents | Pending | No personal storage benchmarks. Test timings are unsuitable as estimates for a different archive |

## 09 and 10 · Verification and distribution

| Requirement | Status | Scope |
|---|---|---|
| Cases A through K and guided sample | Tested | Independent synthetic comparisons, controlled exercises and graphical runs. Outstanding subtests are identified in the [report](RESULTS.md) |
| Portable x86_64 | Tested | ELF launcher from a path with spaces. X11 lab runs and emulated Arch kernel. In the emulated run the vision check timed out, so classification was unavailable. No first-run installation or download. See [requirements](START.md) |
| Linux Flatpak x86_64 | Implemented, validation pending | One file including the CPU models. Requires Freedesktop 26.08 and Landlock. The installer may need network access for the shared runtime. No default media access. The reader is confined to the exact read-only source. Saving a catalog and exporting require separate grants. Previous emulated trials had visual failures and abnormal exits. See `FLATPAK.md` and the report for the specific build |
| Debian 13 and Ubuntu 24.04 x86_64 | Tested | Portable with the respective runtime libraries in minimal roots on Linux 6.18.64 and a synthetic Xorg session. Seven verified copies for each. Full desktops, host-specific policy and other distributions need testing |
| Windows x86_64 | Pending | Experimental path, isolation and in-memory inventory code. Checked 41 path tests, ten drive assignments and synthetic data on Linux, deterministic cross-build and test PE imports. Native Windows verification is blocked. No Windows GUI, secure production reader, classification, copying or Windows executable delivered |
| Xwayland | Tested | End-to-end virtual display using Weston 14.0.2 and rootful Xwayland 24.1.6. Integrated KDE and GNOME sessions and desktop-specific double-click behavior remain untested. No native Wayland client |
| Application menu | Tested | Optional user entry creation and exact entry removal in a pre-existing directory. The portable folder stays in place. No personal desktop menu used |
| Sources, dependencies, licenses and inventory | Tested | Build and review kits, third-party sources, hashes, model and component verification. [Build](BUILD.md) and [provenance](PROVENANCE.md) contain the procedure |
| Development continuity | Tested | Bilingual handover, local history checks, starter guides, private reporting policy, SPDX, GPL-3.0-or-later with no warranty and version control |
| Third-party advisories | Pending | Debian snapshot with 334 open entries and one undetermined in related source packages. Applicability to bundled functionality needs separate assessment. Other components also require review |
| Name, licensing and publication | Pending | Working name needs formal clearance. Includes licenses, manifests and corresponding sources. Review redistribution, model, codec and jurisdiction-specific obligations before distributing binaries |
| Official status and independent assurance | Blocked | Authenticating upstream components does not give a new application official recognition |

## Before considering an irreplaceable archive

An official distribution and a completed independent audit are unavailable. Keep the launcher closed if those are prerequisites.

Use an isolated, trusted environment with disposable local copies to check startup and exit, network denial, absence of synchronization, swap, desktop permissions, folder exclusions, the seven-file count, metadata for each format, out-of-space handling and resume. Check actual GPU hardware separately. Never disable host protections to get a passing result. Keep verified backups apart from all tests.
