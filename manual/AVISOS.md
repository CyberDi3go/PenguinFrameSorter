# Revisión de dependencias · Dependency review

**Pendiente de validación. Solo material desechable.** Este proyecto no acredita ausencia de vulnerabilidades. Una firma válida identifica una publicación de origen y permite cotejar sus bytes. El proveedor puede tener incidencias abiertas en esa misma versión.

El 30 de diciembre de 2026 se descargó para desarrollo el listado público completo de [Debian Security Tracker](https://security-tracker.debian.org/tracker/data/json) a las 09:50 UTC. La cabecera de última modificación indicó las 09:16:32 UTC. El documento tenía 105.927.006 bytes y SHA-256 `64ce5968fc7353005e813bb0ea42e91f565a3e23a2fae17077a3b19ec20e733e`. Se obtuvo mediante HTTPS. La firma de los índices Debian se comprueba por separado y no autentica este JSON. Ningún inventario local salió del laboratorio durante el cotejo. El programa de escritorio no contiene este comprobador ni un actualizador.

## Lectura del resultado

Se relacionaron los 125 paquetes de referencia del portátil con 89 familias de paquetes fuente. El informe `pruebas/evidencia/avisos.txt` del kit desglosa las coincidencias por fuente y versión. Para los casos clasificados como resueltos se comparó la versión del inventario con la de corrección mediante la semántica de versiones de Debian.

| Observación en la rama trixie | Cantidad |
|---|---:|
| Registros abiertos | 334 |
| Estado sin determinar | 1 |
| De esos 335, con urgencia sin asignar | 262 |
| De esos 335, con urgencia baja | 1 |
| De esos 335, con urgencia clasificada por Debian como `unimportant` | 72 |
| De esos 335, con anotación `nodsa` | 175 |
| Registros resueltos en la rama | 2.160 |
| Resueltos cuya referencia de versión requería revisión adicional | 0 |
| Paquetes fuente sin entradas para la rama | 26 |

Una fila puede afectar a subprogramas, pruebas o configuraciones ausentes. Un registro abierto en una familia requiere estudiar su aplicabilidad. No es un recuento de vulnerabilidades confirmadas en PenguinFrameSorter. La falta de una urgencia o de un anuncio específico de Debian tampoco permite descartar el riesgo. Las fuentes nombradas incluyen intérprete, procesamiento de imágenes, SQLite, Qt y bibliotecas de sistema.

Se incluyen menos componentes de los que proporciona cada paquete. La lista positiva de lectores de Pillow está limitada a BMP, GIF, JPEG, MPO, PNG, TIFF y WebP. No se distribuyen `urllib.request`, `socketserver`, `ssl.py`, `ImageGrab` ni `ImageShow`. Se conserva `urllib.parse` por compatibilidad y `socket` para los canales UNIX anónimos. Los lectores de medios no reciben una carpeta del usuario y no tienen acceso al catálogo. Los controles reducen exposición, sin certificar la ausencia de fallos.

Las compilaciones propias de Tesseract y ZBar parten de archivos originales, con opciones específicas. Los registros de distribución son referencias para la revisión. El listado de Debian no cubre por sí solo el código propio, los pesos, el FFmpeg compilado desde el proyecto original, las opciones de enlace, el entorno de ejecución del usuario, su GPU, Windows ni todos los componentes de construcción. Las dependencias siguen requiriendo seguimiento.

## Referencias individuales

El fichero `pruebas/evidencia/pendientes.txt` del kit de revisión relaciona 37 familias de fuentes con 329 referencias CVE y seis identificadores provisionales de Debian. No contiene descripciones de incidentes ni aporta un dictamen de aplicabilidad. La única entrada de urgencia baja y la única sin determinar figuran bajo `openjpeg2`. En esta distribución, Leptonica enlaza con la biblioteca OpenJPEG. La interfaz de OCR recibe píxeles en memoria con `TessBaseAPISetImage`. No se le entrega el archivo de imagen original para que lo abra. Esto delimita una ruta de entrada, pero no descarta defectos de otras funciones.

## Cómo repetir el cotejo en el constructor

Con la instantánea exacta disponible fuera de la aplicación, ejecuta desde las fuentes en Debian 13 lo siguiente.

```sh
/usr/bin/python3 -B util/avisos.py build/avisos/informe.json > build/cotejo-avisos.txt
cmp build/cotejo-avisos.txt pruebas/evidencia/avisos.txt
/usr/bin/python3 -B util/avisos.py build/avisos/informe.json --pendientes > build/detalle-avisos.txt
cmp build/detalle-avisos.txt pruebas/evidencia/pendientes.txt
```

El JSON completo queda fuera del paquete. La URL del proveedor cambia con el tiempo. Para una revisión nueva proporciona el archivo local obtenido y verificado por separado y añade `--otra-instantanea`. La salida con código 2 indica discrepancias de versiones que requieren revisión. Un código 0 solo acredita que se pudo contrastar la tabla en los términos anteriores. Antes de una publicación, comprueba los avisos originales, las correcciones disponibles, la parte del código distribuida y el riesgo residual. Repite los ensayos después de cualquier actualización.

## English summary

**Pending validation. Use disposable files only.** A local comparison of the public Debian tracker snapshot against the distribution inventory found 334 open entries and one undetermined entry across related source packages. Debian had assigned no urgency to 262, low urgency to one and `unimportant` to 72. Of the 2,160 entries marked resolved for trixie, none showed a reference version below the recorded fix. Twenty-six source packages had no tracker data for that release.

This is package-level evidence. It does not establish how many issues affect the shipped code paths. Source builds, model weights, user environments, hardware drivers and additional tools require separate review. Signatures and hashes help verify provenance. They cannot certify safety. See `pruebas/evidencia/avisos.txt` for per-package data and `pruebas/evidencia/pendientes.txt` for 329 CVE references and six provisional identifiers linked to 37 source packages in the review kit. Use the commands above with an independently obtained local snapshot. No package list is uploaded. Recheck advisories and distribution rights before any public release.

