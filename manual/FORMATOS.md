# Formatos / Formats

[Español](#español) · [English](#english) · [Inicio / Home](../README.md)

## Español

Ver una foto y copiarla son cosas distintas. La copia es siempre el archivo entero, byte a byte, aunque la aplicación no sepa abrirlo por dentro.

| Material | Se ve y se clasifica | Se copia |
|---|---|---|
| JPEG, PNG, BMP, TIFF, WebP | Sí | Sí |
| GIF, APNG y WebP animados | Sí, varios cuadros | Sí |
| HEIC, HEIF y AVIF | Sí, la imagen principal | Sí |
| JPEG XL, fijo o animado | Sí | Sí |
| DNG y RAW que entienda LibRaw (CR2, NEF, ARW, RW2…) | Según la cámara. Si no se puede revelar, se usa su vista previa | Sí |
| MP4, MOV, M4V, 3GP, MKV, WebM, AVI, MPEG, MTS y M2TS | Sí, varios momentos | Sí |
| Motion Photo, foto con vídeo dentro | Sí, las dos partes | Sí, en una pieza |
| Live Photo, RAW con JPEG | Sí, como conjunto | Sí, juntos cuando van al mismo tema |
| XMP, AAE y JSON que acompañan a una foto | No se interpretan | Sí, junto a su foto |
| Archivos dañados o sin lector | Van a **No se abrieron** | Sí, si se pueden leer los bytes |
| PDF, Office, texto, programas | No se abren | No |

- **Extensiones falsas.** El tipo se decide por el contenido, no por el nombre.
- **Límites.** 120 millones de píxeles por imagen. Un archivo que los supera aparece en **No se abrieron**.
- **Repetidas.** Mismo tamaño, mismo SHA-256 y comparación completa. Una foto editada, o con otra fecha dentro, no es una repetida.
- **Fechas.** Las copias conservan la fecha de modificación y los atributos compatibles. Las diferencias aparecen en **Informes**.
- **Color.** La vista HDR se adapta a una pantalla normal. El archivo no cambia.

Estos casos se prueban con archivos sintéticos y muestras públicas. No se han probado todas las cámaras.

## English

Viewing a photo and copying it are separate things. A copy is always the whole file, byte for byte, even if the app cannot decode it.

| Material | Viewed and sorted | Copied |
|---|---|---|
| JPEG, PNG, BMP, TIFF, WebP | Yes | Yes |
| Animated GIF, APNG and WebP | Yes, several frames | Yes |
| HEIC, HEIF and AVIF | Yes, the main image | Yes |
| JPEG XL, still or animated | Yes | Yes |
| DNG and RAW supported by LibRaw (CR2, NEF, ARW, RW2…) | Depends on the camera. The embedded preview is used if it cannot be developed | Yes |
| MP4, MOV, M4V, 3GP, MKV, WebM, AVI, MPEG, MTS and M2TS | Yes, several moments | Yes |
| Motion Photo, photo with video inside | Yes, both parts | Yes, as one file |
| Live Photo, RAW plus JPEG | Yes, as a set | Yes, together when they share a topic |
| XMP, AAE and JSON companions | Not interpreted | Yes, next to their photo |
| Damaged files or files with no reader | Shown in **Could not be opened** | Yes, if the bytes can be read |
| PDF, office files, text, programs | Never opened | No |

- **Wrong extensions.** The type is decided by content, not by name.
- **Limits.** 120 million pixels per image. Larger files appear in **Could not be opened**.
- **Duplicates.** Same size, same SHA-256 and a full comparison. An edited photo, or one with another embedded date, is not a duplicate.
- **Dates.** Copies keep modification dates and compatible attributes. Differences are listed in **Reports**.
- **Color.** HDR previews are adapted to a normal screen. The file does not change.

These cases are tested with synthetic files and public samples. Not every camera has been tested.
