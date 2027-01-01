# Windows · Laboratorio de aislamiento / Isolation lab

**Estado en español.** Solo se entrega código fuente experimental. La aplicación de escritorio sigue siendo para Linux x86_64. Se verificaron la compilación cruzada de una prueba PE x86-64 y un caso de recuento en RAM en Linux. La ejecución en Windows está sin probar. No se debe usar esta parte con una colección. No incluye selector, lectura o escritura de archivos personales, clasificación, exportación ni un instalador.

**English status.** This is an experimental source-only test. The desktop app targets Linux x86-64. The PE cross-build and the in-memory counting fixture on Linux were checked. No Windows run has been verified. This lab accepts no collection, opens no media path, and provides no organizer UI, real file operations, analysis, export or installer.

## Alcance

- `sample.h` genera siete bloques sintéticos en memoria. Tres son iguales entre sí, dos forman otro grupo y dos son distintos. Un cambio en el último byte y una longitud distinta cuentan. Los bloques no son fotos reales.
- `fixture.c` comprueba el recuento, los límites y el rechazo de un proveedor fallido. Un doble de prueba devuelve el mismo valor para todos los bloques. La comparación completa sigue siendo necesaria.
- `lab.c` solicita a Windows un trabajador en AppContainer de privilegios reducidos, sin capacidades, con identificador aleatorio efímero. No llama a la API de creación de perfiles. Solicita un Job Object desde la creación del proceso, límite de memoria y tiempo, prohibición de hijos, restricciones de bibliotecas y código dinámico. Comprueba el token y las políticas antes de reanudar el trabajador.
- Solo se incluye un identificador de sección anónima de lectura en la lista de herencia. El trabajador comprueba el rechazo de una vista de escritura, vuelve a comprobar el token y utiliza SHA-256 de Windows CNG y la comparación completa. Solo comunica un código de salida. Rechaza un lanzamiento elevado. El padre de laboratorio no es un servicio aislado de producción y la comprobación de unidad fija del ejecutable es preliminar.
- Las bibliotecas de carga dinámica se solicitan desde System32. Se requiere una versión actual y compatible de Windows. Que Linux genere el formato PE o que la tabla de importaciones sea reducida no demuestra aislamiento en tiempo de ejecución. La sección anónima podría pasar al archivo de paginación. No se crea un perfil persistente para resolver incompatibilidades del sistema.

## Rutas del propio laboratorio / Lab paths

**ES** `local_path.h` comprueba en memoria los nombres del programa y los directorios del sistema. Se exigen rutas absolutas UTF-16 con letra de unidad. Se rechazan UNC, espacios de nombres de dispositivos, componentes vacíos, puntos finales, controles de dirección, nombres reservados, secuencias inválidas y flujos alternativos. Antes de consultar el tipo de la unidad, `QueryDosDeviceW` debe indicar un único destino de volumen de disco ordinario. Las respuestas inesperadas bloquean la prueba. El código no recibe rutas a una colección.

El control sintáctico no acredita el almacenamiento físico subyacente ni excluye redirecciones en directorios. La comprobación de la propia ruta ocurre después de que Windows inicie el programa. Nunca abras una compilación desde una ubicación de red o que no sea de confianza. Los ensayos de `path_fixture.c` usan 41 rutas y diez destinos inventados, además de límites de longitud y pares sustitutos de UTF-16. Se ejecutan en Linux con datos en memoria. Faltan la validación del resultado real de las API, el análisis por identificador y las pruebas de aislamiento en Windows.

**EN** `local_path.h` screens the lab executable and system directory names without resolving them. It rejects UNC and device namespaces, invalid or ambiguous components, reserved names, alternate streams, directional controls and malformed UTF-16. The supervisor requires a single ordinary disk volume mapping from `QueryDosDeviceW` before checking the drive type. Unexpected results stop the test. The lab accepts no collection paths.

A string check cannot establish physical backing or rule out reparse points. Windows has already started the lab by the time it checks its own path. Never start it from an untrusted or network location. The in-memory host tests cover 41 paths, ten device targets, lengths and UTF-16 surrogate pairs. Testing native API results, pinning handles and proving containment in Windows are still outstanding.

## Compilación cruzada / Cross-build

Usa un constructor Debian 13 desechable y el material firmado descrito en [RECONSTRUIR.md](../../manual/RECONSTRUIR.md). Los seis paquetes de pruebas adicionales están fijados en [windows.tsv](../../terceros/windows.tsv). Aporta los archivos de los repositorios oficiales de Debian como `build/windows/<sha256>.deb`. Usa una extracción nueva. Los comandos no instalan nada ni consultan la red. El segundo compila dos veces, coteja los resultados y descarta los PE temporales.

In a disposable Debian 13 builder, provide the signed indexes described in the build guide and the six official archives listed in `terceros/windows.tsv` under `build/windows/<sha256>.deb`. Start from a clean directory. The following tools neither install software nor download anything. The second runs the Linux fixture, builds the PE twice, checks its headers and imports, and discards the temporary Windows files.

```sh
/usr/bin/python3 -B util/windows.py
/usr/bin/python3 -B pruebas/windows.py
```

El proyecto no incluye una ruta de ejecución para usuarios de Windows. En una estación de pruebas desechable sin red y con licencia de Windows válida, un responsable de validación puede conservar un resultado de compilación en un directorio de laboratorio auditado para ensayar el programa sin argumentos. No eleves privilegios, no desactives la protección de Windows y no concedas permisos a carpetas reales.

For a separate native validation, retain a build only in an audited lab directory on a disposable licensed offline Windows system. Run the lab without arguments and without elevation. Do not change host security settings, add loopback exemptions, or grant access to personal folders. A nonzero exit means stop. Never retry with fewer restrictions.

| Código / Exit | Interpretación / Meaning |
|---|---|
| 0 | El supervisor comprobó cuatro grupos en siete bloques / Supervisor verified four groups in seven blocks |
| 1–3 | Estado del lanzador o token rechazado / Launch state or token rejected |
| 10–16 | Preparación o restricciones ausentes / Setup or restrictions unavailable |
| 17–22 | No se pudo crear, verificar o terminar el trabajador / Worker creation, verification or completion failed |
| 31–37 | El trabajador rechazó la sección, su entorno o el cálculo / Worker rejected its section, environment or calculation |
| 77 | Señal interna de éxito del trabajador / Internal worker success signal |

## Requisitos para continuar / Before a Windows release

1. **Medir** los intentos de red y sus denegaciones, aislamiento de servicios y de la interfaz, herencia de identificadores, restricciones, registros del sistema, paginación, volcados y cierre forzado. Verificar el bloqueo previo al acceso. No compartir carpetas del anfitrión.
2. **Implementar** un intermediario mínimo por identificadores nativos que rechace UNC, redirecciones, reparse points, enlaces, montajes, flujos alternativos y archivos solo en la nube. Demostrar lectura de una instantánea realmente inmutable sin actualizar acceso, incluso tras renombrados y cambios concurrentes.
3. **Probar** identidad de volumen y archivo, colisiones por mayúsculas y Unicode, metadatos NTFS, ACL, fechas, publicación sin sustitución, recuperación, menú voluntario y las pruebas A–K. Verificar licencias de las dependencias nativas y volver a revisar la seguridad antes de ofrecer binarios.

1. Measure actual network attempts and blocked probes, service and UI isolation, handle inheritance, memory, system logs, paging, dumps and forced termination. Demonstrate refusal before opening data. Do not share host folders.
2. Implement a minimal native handle broker. Reject UNC paths, redirectors, reparse points, hard links, mounted volumes, alternate streams and cloud placeholders. Prove a true immutable view with no access time updates under concurrent changes.
3. Verify file and volume identity, case and Unicode collisions, NTFS metadata, ACLs, timestamps, no-replace publication, recovery, optional shortcuts and every A–K test. Recheck native dependency licenses and security before shipping.
