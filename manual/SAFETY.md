# Safety and privacy · Penguin Frame Sorter 1.0-dev

[Start a trial](START.md) · [Guía de seguridad en español](SEGURIDAD.md)

**Validation pending. Disposable samples only.** PenguinFrameSorter is new, independently developed software without an established reputation, a trusted publisher signature, an independent security audit or official Arch approval. It is not antivirus software. A byte-preserving copy can carry malicious data from a source. The program and its dependencies may have vulnerabilities. If you require only accredited applications, leave it closed and read the text review package.

## Check the files without opening the app

Use a trusted system, offline storage, a local display, a standard account and a separate test directory. Keep backups of irreplaceable files away from it. Never weaken OS protections. The following optional checks use standard utilities. The first assumes that all items listed in the delivery are present. You can also check an individual archive in your file manager before extracting it.

```sh
sha256sum --check SHA256SUMS
(cd 'PenguinFrameSorter 1.0-dev' && sha256sum --check --quiet SHA256SUMS)
(cd 'PenguinFrameSorter 1.0-dev/nucleo' && sha256sum --check --quiet ../componentes.sha256)
(cd 'Prueba PenguinFrameSorter' && sha256sum --check --quiet SHA256SUMS)
```

An independent trusted reference is essential. If a third party replaces both an archive and its hashes, a match can be misleading. A compromised launcher, host or desktop is outside the protection boundary. See `PROVENANCE.md` for upstream versions and verification scope, `AVISOS.md` for outstanding package advisories, and `BUILD.md` for rebuilding and independently checking ELF files. Never execute a modified package to see whether it is safe.

## Package scope

The table below describes the **portable** build. Only run the launcher from a complete, verified folder. The **[Flatpak build](FLATPAK.md#english)** adds package isolation, the Freedesktop runtime and role-specific Landlock restrictions. It is CPU-only. There is no initial permission to access personal folders. A folder picked in the desktop window is protected by Landlock and call filters, without a read-only mount. [Differences](FLATPAK.md#choosing-the-folder-in-the-app). For manual access, grant at most one read-only source and separate writable locations for the catalog and export. Keep the roles separate and unrelated data outside the granted folders.

Each granted Flatpak path is exact. For a test with a subfolder, grant only that subfolder. The selector only serves directory requests under the confirmed source. The reader is further confined by Landlock. Exclusions within the source are enforced in the application. For kernel-level separation keep data outside the granted roots. Both builds need access to their own code, system resources and the information needed to check the environment. These restrictions do not extend to other desktop applications.

Opening the picker or editing the path does not enumerate folders. **Open**, Enter or an explicit navigation action requests one level. The exclusions tree also expands on demand.

## Who can access what

| Process | Inputs and permitted effects |
|---|---|
| Static launcher | Validates the local core, filters system calls, closes inherited descriptors, clears the environment and redirects standard streams. No media access |
| Supervisor and picker | Inspect local mount information, resources and directory names needed to navigate. Check identities and reserve installation, model, display and shortcut paths |
| Qt interface | Uses the local X display and anonymous IPC channels. Does not write the catalog or open files by their original names |
| Source reader | Receives a read-only mount. Walks permitted branches using directory descriptors and `O_NOATIME`, rejects aliases and unexpected mounts. Denies writes |
| Catalog and allocator | The disk catalog stores progress, labels and reports privately in the chosen work area. In memory-only mode the catalog worker has an empty root, write restrictions and no export support |
| Decoder | Handles one authorized read-only descriptor in a short-lived process with resource limits. Video protocols and external references are disabled |
| Model, classifier and OCR workers | Pinned weights, prepared pixels and short-lived local channels. No shared OCR transcripts. Sensitive signals override ordinary suggestions |
| Optional GPU worker | A single AMD render device, limited synthetic device information and prepared 224 × 224 RGB data. A real inference and a CPU comparison must succeed before use |
| Exporter | Reads a source descriptor, creates exclusive new files in the authorized destination, verifies and publishes without overwriting existing names |
| Menu shortcut | Created or removed only on request. The removal path checks the expected shortcut and contents |

Open only `PenguinFrameSorter`. The static launcher and the fixed internal entry point are position-independent executables. Actual address randomization depends on the kernel. The second stage rejects extra arguments, checks for `no_new_privs` and syscall filtering, restores the core dump restrictions and reapplies the filter before loading the Python library. It has no interactive interpreter or choice of script.

The launcher restricts sockets before Python starts. Linux namespaces separate the processes from the host network, including loopback and LAN services. GNU libc lookups are limited to local files. The Qt startup exception is the local X11 display, including Xwayland. New named sockets and external execution are then denied. Internal IPC uses anonymous connected pairs. There is no local web server, telemetry, account, update check or on-demand download. If a required protection fails, the program refuses access. It offers no unsafe mode.

The local display remains trusted. Other software monitoring that display, indexing or syncing folders, running with the same account or controlling the kernel may see data. The program cannot block other programs from uploading files. Use local filesystems you control. Do not select a directory managed by sync, backup software or network mounts. Never let another program change the source, catalog, program, model or output trees during a test.

The picker accepts a batch of literal folder paths inside the source. It checks all roots without listing their contents. Between selection and start the supervisor remembers the source and excluded directory identities. A switch from the open collection to direct search carries a digest of those identities. A detected replacement after selection blocks the scan even if an earlier change was acknowledged. The reader checks path components and rejects the identities of excluded directories even after a rename during the scan. When browsing a branch within the source, the picker checks the source root using the same descriptor chain that opens the directory. A blocked identity is allowed only as the last component of its own structural check (`O_PATH`), never on the way to a descendant. A fresh query over the RAM index, copy simulation and starting or resuming a copy recheck the excluded roots. A conflict stops the active reader and invalidates the previously issued results page or plan.

Avoid concurrent changes. Identity checks cannot provide an atomic filesystem snapshot.

## Data retained and limits

Both OCR and the in-memory catalog require a verified absence of disk swap. Only no swap or verified `/dev/zramN` devices with `backing_dev` set to `none` qualify. Missing information disables the affected features. The app rechecks the policy when starting work and periodically during use. A detected change blocks the session. This cannot protect against a privileged administrator making changes between checks or hibernating the system.

- The source is not rewritten, renamed, moved or cleaned. The copy operation reads every byte for verification against both the source and SHA-256. It checks readable metadata separately. A verified byte stream can still have different file permissions, timestamp precision, creation or status-change times and extended attributes. No potentially dangerous permissions are intentionally propagated.
- A saved catalog is private to the account. Optional encryption uses libsodium Argon2id with a random salt, three iterations and 64 MiB, and SecretBox with a random nonce per protected record. It covers paths, full metadata, names, profiles, vectors, file hashes and mappings. SQLite schema, counts, sizes, timestamps, identifiers, relationships, some attributes, scores, public face coordinates and similarity data can still be visible. Password recovery is unavailable. Neither originals nor copies are encrypted by PenguinFrameSorter.
- OCR uses pinned Spanish and English models in memory, irrespective of interface language. Its normal output consists of three flags. The UI cannot search transcripts. Protection may have false negatives. Private items have neutral placeholders. Explicit disclosure on a private screen is temporary. Movies are sampled and conservatively hidden. When disk swap cannot be ruled out OCR and memory-only trials are restricted. Hibernation, snapshots and physical memory are controlled by the operating system.
- Memory-only trials discard the catalog on exit. A saved catalog, recovery journal after a crash, confirmed copies, incomplete provisionals and an optional menu shortcut are intentional user data. Do not delete them to recover from an error. Reopen the same catalog and repeat the preview. If an unknown file appears or a source changes, stop and preserve both versions.
- The program does not need persistent logs, thumbnails, search history, settings files or a background service. Filesystem journals, desktop recent items, system diagnostics, GPU drivers and unrelated services are outside the app's control.

## Direct visual search

When reopening a catalog, any missing or replaced excluded root locks folder navigation, analysis and the switch to search. Each root is checked without walking its contents. General confirmation cannot unlock this state. Removing the flagged entries requires selecting them and approving a separate action. If a folder moved, exclude its current location before starting. Check exclusions from scratch in an independent search or a new session without a catalog.

**AI search** runs in a separate session without a disk catalog. The source must pass the same checks as a collection, with the same read-only reader and exclusions. The session asks the model server for a private channel to the text encoder. This child receives the query without media access. Decoders get read-only media descriptors without the query. Visual search skips OCR and face identification. Its temporary visual descriptors come directly from pixels. The index lives only in RAM. The app blocks this mode when it cannot rule out disk-backed swap. Hibernation is outside its control.

All direct results are protected. The window receives opaque indices and file types. Revealing a sample requires an explicit request and a current page token. The reader rechecks identity and exclusions before disclosing pixels. Editing exclusions, closing search or changing the source discards the previous index and viewing permissions. Search history is not saved. This mode has no export feature. See the [search guide](BUSCAR.md#english) for limits and how to view weaker matches.

## If startup fails

| Exit | Meaning |
|---|---|
| 100 | Privileged launch or required initial protection unavailable |
| 101 | Descriptor cleanup or null output unavailable |
| 102–103 | Unsupported path, ownership, permissions or filesystem |
| 104–105 | Environment reset or core verification failed |
| 106 | The internal second stage could not start |
| 107 | The interface exited unexpectedly and workers were closed |
| 108 | The internal entry point rejected the invocation, location or protection state. Open the main launcher only |
| 109 | The verified Python library or its entry point could not be loaded |

A very early failure can prevent any window from opening. Stop the test. Do not use root privileges or disable isolation. For a report, use only a self-contained synthetic reproduction, an error code and a program version. Never attach a private catalog, a screenshot of personal files, media, paths, OCR output, biometric data or a memory dump.
