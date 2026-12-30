# What Penguin Frame Sorter reads and what it copies

[Español](FORMATOS.md) · [Project](../README.en.md)

Seeing a preview means the decoder returned some pixels. Export uses a separate path. Image, video and metadata readers never supply the bytes for a copy.

## Lab coverage

The lab used generated files and verified public test cases, without personal libraries. This table combines `pruebas/matriz.py` with `pruebas/metadatos.py`, `pruebas/color.py`, `pruebas/animaciones.py`, `pruebas/archivo_historico.py`, `pruebas/camaras.py`, `pruebas/movimiento.py` and case B. **Yes** means at least one valid example in that family worked. **Partial** means selected fields, one view or sampled coverage. **NT** means untested. Results may differ with another variant, profile, camera or codec. Metadata checks include dimensions and type where EXIF is absent. Copy tests verify complete files.

| Input | Detection | Metadata | Preview | Decoding for analysis | Local AI | Copy |
|---|---|---|---|---|---|---|
| JPEG, JPG, JFIF | Yes | Partial, includes test EXIF | Yes | Image, using JPEG downscaling where applicable | Yes | Yes |
| JPEG with an MPF index in two MPO fixtures | Yes | Partial | Yes | Both images when complete, only the first if the second is absent. Partial analysis flagged and protected | Yes | Yes, each file kept whole |
| PNG, BMP, TIFF | Yes | Partial | Yes | Image, multiple frames if recognized | Yes | Yes |
| APNG, GIF and animated WebP | Yes | Partial | Yes | Sampled frames | Yes | Yes |
| Static WebP with the wrong extension | Yes | Partial | Yes | Image | Yes | Yes |
| HEIC and HEIF with HEVC | Yes | Partial | Yes | Primary image with libheif and libde265 | Yes | Yes |
| AVIF with AV1 | Yes | Partial | Yes | Primary image with libheif and dav1d | Yes | Yes |
| Static JPEG XL | Yes | Partial | Yes | First frame with libjxl | Yes | Yes |
| Animated JPEG XL | Yes | Partial | Yes | Timed frames with libjxl | Yes | Yes |
| Synthetic animated AVIF | Yes | Partial | Yes | AV1 timed track with FFmpeg and dav1d | Yes | Yes |
| Other HEIF or AVIF camera sequences | Code present | NT | NT | Sample decodable tracks. Protect a readable primary image when the track fails | NT | NT |
| Synthetic Bayer DNG | Yes | Partial | Yes | Developed with LibRaw | Yes | Yes |
| DNG, NEF and RW2 metadata fixtures | RAW candidates | Partial | Yes | LibRaw returned pixels for 4 of 4 small examples | Yes | Yes |
| CR2, CR3, RAF, MRW and generic RAW metadata fixtures | RAW candidates | Unreadable | No | Analysis failed on 6 of 6 paths, including a duplicate | No | Yes |
| Full CR2 from `rawtran-doc` | Yes | Partial, including EXIF | Yes | LibRaw, 3596 × 2360 without thumbnail fallback | Yes | Yes |
| Other full camera RAW including other CR2, CR3, NEF, ARW, RAF, ORF and RW2 | Candidates | NT | NT | Depends on camera and LibRaw | NT | NT |
| H.264 and HEVC MOV | Yes | Partial, including QuickTime | Yes | Sampled frames | Yes | Yes |
| H.264, 10-bit HEVC and MPEG-4 Part 2 MP4 | Yes | Partial | Yes | Sampled frames | Yes | Yes |
| H.264 M4V, H.263 or MPEG-4 Part 2 3GP | Yes | Partial | Yes | Sampled frames | Yes | Yes |
| FFV1 and AV1 Matroska MKV | Yes | Partial | Yes | Sampled frames | Yes | Yes |
| MJPEG AVI and VP9 WebM | Yes | Partial | Yes | Sampled frames | Yes | Yes |
| Cinepak, FFV1 and MSMPEG4v3 AVI | Yes | Partial | Yes | Seven samples per video | Yes | Yes |
| MPEG-2 MPEG and MPEG-1 MPG | Yes | Partial | Yes | Sampled frames | Yes | Yes |
| H.264 MTS and M2TS | Yes | Partial | Yes | Sampled frames | Yes | Yes |
| Synthetic Motion Photo with H.264 video appended to JPEG | Yes | Partial | Yes | Still and video moments within one file | Yes | Yes, one file |
| Directly matched XMP, AAE and JSON | Yes | Association | None | Never used as instructions | N/A | Yes |
| Truncated JPEG and MOV, random bytes labelled ARW | Candidates | Unreadable | None | Expected failure | Pending | Yes, identical bytes |
| Inaccessible, empty, link, FIFO, unknown | Incident | N/A | None | N/A | N/A | Pending |
| Documents and work files identified by extension | Skipped | Contents unopened | None | N/A | N/A | Outside export |

**Reference RAW and AVI files.** The `movimiento.txt` test used four contents from three official Debian packages listed in `terceros/movimiento-debian.tsv` and two duplicates. The reader distinguishes codec ID `msmpeg4v3` from decoder `msmpeg4`. Independent frame checks found 68 distinct images in the Cinepak file, 795 in MSMPEG4v3 and a single image repeated across the ten FFV1 frames. Authorised previews at separate times changed only for the first two. All six copies passed byte, access time and modification time checks. The test protected the originals and respected one exclusion. The repository excludes the samples.

**Limits.** Cases include vertical video, 3840 × 2160 H.264, 10-bit BT.2020 PQ HEVC and variable frame rate video from short patterns. The colour checks add PQ and HLG greyscales with display rotations. Untested cases include many-hour videos, all codecs from a given camera, Dolby Vision variants, dynamic HDR, depth HEIC and proprietary bursts. Sampling leaves parts of a video unexamined. The viewer is silent. Export preserves every byte, track and channel within the file.

## How identification works

1. The reader applies the profile, exclusions and path policy first. Links, special files and access problems are counted. The reader skips the contents of known document extensions such as PDF, ODT, DOCX and TXT. This can miss a photo deliberately renamed to one of these extensions. The priority is to avoid opening documents.
2. Candidates have up to 8192 header bytes checked against image and container signatures. Extensions are case insensitive. Unknown or absent extensions also qualify for checks. Misleading names, partial signatures and unsupported variants may need review. Never execute a copy on the strength of its name or extension.
3. Image readers have time, memory and dimension limits. The general ceiling is 120 million pixels. HEIF, RAW and JPEG XL limit contiguous reads to 384 MiB. If RAW development fails the reader may return a labelled embedded preview. Readable media files that fail analysis can still be copied in full with private authorisation.
4. FFmpeg has networking and protocols disabled at build time. Its demuxers and decoders come from explicit lists. One descriptor supplies bytes through `pread`. Secondary opens are rejected. The sampler covers timeline positions and refines around brightness changes. GIF, APNG, WebP and JPEG XL use individual frame durations where readable within limits. The first three allow exact tables through 2,048 frames and 160 million cumulative pixels. Missing timings or larger tables trigger an approximation notice. Readers cap Pillow formats at 20,000 frames and JPEG XL at 4,096. A short sequence with known timing can supply all frames within the analysis profile's budget. Timed formats receive privacy protection. A missing label cannot rule out a person or object elsewhere in the sequence.
5. Previews respect display rotation. LittleCMS attempts to convert supported ICC profiles to sRGB. Video uses recognised colour matrices and ranges. Previewing PQ or HLG on an SDR screen uses an approximate curve and cannot provide calibrated HDR playback. Export retains embedded colour data, profiles and metadata.

## Exact copies, variants and sidecars

The catalogue holds one entry per path. An exact match requires the same size, a full SHA-256 digest and a complete byte comparison in 1 MiB blocks. Resume can reuse a digest when an entry's filesystem signature remains stable. Export verifies copies again. The reader identifies hard links by device and inode and counts them separately. Logical size per inode may differ from physical usage with compression, sparse files or shared blocks.

Among allowed entries, a valid manual choice takes priority, followed by a path in a set and finally the lexicographically smallest path ID in the catalogue. Changing an EXIF tag changes the bytes. A bounded index proposes near matches using bands of a perceptual fingerprint. For possible bursts the app also checks up to 24 non-private photos in the same folder with matching device and dimensions, capture times within two seconds and the same UTC offset or both lacking a zone. The 64-bit visual fingerprints must differ in at most 12 bits. This time index lives in RAM. Strong crops, bursts and video variants can be missed. Visual suggestions never make two distinct files exact matches.

- Live Photos can be linked using the photo and QuickTime content IDs, preferring nearby companions in the same folder. The photo reader checks Apple tags or XMP. A similar name alone creates a question for review. The same still can belong to distinct sets with different videos.
- RAW and JPEG association checks the shared name stem in one folder, device and timestamp. A name match alone is insufficient. A file containing a photo and a video is checked for motion indicators and an ISO BMFF range within the same bytes. External references never supply input.
- Matching XMP or AAE files with an unambiguous link stay with their set. A shared XMP can accompany the only RAW among the candidates. A JSON qualifies when removing `.json` or `.supplemental-metadata.json` leaves the complete media filename in the same folder. Ambiguous JSON is flagged without opening. Uncertain XMP or AAE files remain separate sidecars. Review ambiguous matches and candidate lists cut short by limits.
- Sidecars retain names and bytes with no rewriting of internal references. When an extra copy and its set need separate branches, the catalogue and manifest preserve the logical relationship. The dry run counts these splits. Review them before approving.
- Privacy flags propagate to duplicates and associations. Detected animations, videos, partial views and unevaluated content receive private treatment. Detection can be wrong. Review sensitive items explicitly.

## Three preservation checks

**Additional camera cases.** The `camaras.txt` run used 21 Exiv2 and ExifTool reference files and three duplicates with distinct names and times. Eleven ordinary image and video cases produced pixels, previews and inference. Thirteen metadata cases produced four previews and nine read errors. Several tiny fixtures cannot represent a full camera RAW. All 24 paths required permission. Every copy retained all bytes. Two EXIF model fields pointed to the same phone family. A field cannot authenticate a device. Tests on complete iOS and Android originals of known provenance remain pending.

**Multi-image HEIC.** The reader requests the primary image and the number of top-level images from libheif. More than one triggers private review of the partial result. Authorised copies retain the entire container, including internal thumbnails. Test `ejemplos.txt` covers two names and two top-level images. Counts may miss vendor-specific auxiliary images.

**Inside the file.** The provisional and published copies are compared in full with the original by size, SHA-256 and byte comparison. Depending on the reader, individual checks include dimensions, orientation, date with fractions and zone, device, duration, codec, ICC, GPS, EXIF, IPTC, XMP, ID, motion, HDR and frame count. A reader may fail to interpret fields even with identical bytes. Dates are presented as read when validated. Otherwise the app shows an unknown date. Organising never sets the capture date to today.

**Companions.** Each included sidecar has a separate file, signature and complete verification. The catalogue retains the association. Manifest IDs are opaque. Differences between sidecar versions are preserved per path.

**Filesystem.** The app attempts to reproduce access and modification times with nanosecond precision and safe, supported user extended attributes. It reads back final values. It restricts copies to the owner, removing execution, special modes and shared write access. It excludes capabilities and known desktop trust markers. Attribute reads have limits. ACLs, ownership, group and special attributes are outside the guarantee. Status change time and usually birth time belong to the new file. The filesystem may round timestamps. Another program reading output may update access time. Catalogue reports separate observed fields and differences. All bytes may verify while filesystem attributes still differ.
