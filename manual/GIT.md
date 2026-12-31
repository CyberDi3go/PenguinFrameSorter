# Penguin Frame Sorter · Revisión de código / Source review

[Español](#español) · [English](#english) · [GitHub](https://github.com/CyberDi3go/PenguinFrameSorter)

## Español

El proyecto de **CyberDi3go** publica código en desarrollo en `main`. La etiqueta `v1.0` identifica la primera edición de Linux, sustituida después por la 1.0 definitiva construida desde `main`. `1.0-dev` identifica el trabajo de desarrollo. Ni el nombre de una rama ni el hecho de estar en GitHub acreditan la seguridad de un ejecutable.

### Revisar una copia sin red

Un `.bundle` contiene objetos e historial de Git. No es el programa ni el kit de dependencias. Usa Git actualizado y una carpeta de revisión nueva, sin material personal. Compara primero la suma del archivo y el identificador esperado de `main` con valores recibidos por un canal de confianza. Estos pasos locales no realizan ninguna publicación. Ajusta el nombre del archivo a la copia recibida.

```sh
git bundle list-heads PenguinFrameSorter-desarrollo.bundle
git -c core.hooksPath=/dev/null clone --no-checkout --no-tags --single-branch --branch main ./PenguinFrameSorter-desarrollo.bundle revision
git -C revision bundle verify ../PenguinFrameSorter-desarrollo.bundle
git -C revision fsck --full --strict
git -C revision rev-parse refs/heads/main
git -C revision log --oneline --decorate main
git -C revision ls-tree -r --name-only main
git -C revision show main:README.md
```

El repositorio de revisión queda sin archivos de trabajo. Examina el contenido como texto antes de hacer un `checkout`, compilar o ejecutar código. Una suma solo detecta diferencias frente al valor comparado. El identificador de Git tampoco autentica al autor.

### Preparar cambios

1. Revisa `git status --short` y `git diff`. Trabaja con datos sintéticos o insumos de prueba públicos seleccionados y comprobados. Separa los archivos generados del código.
2. Actualiza `manual/codigo.lista` y `manual/evidencias.lista` cuando cambie el conjunto de distribución. Añade solo rutas concretas. Comprueba `git diff --cached --stat` y `git diff --cached --check` y lee el contenido completo del cambio.
3. Tras confirmar los cambios localmente, revisa toda la historia de `main` con una copia conocida del verificador. Desde la raíz de fuentes de confianza, ejecuta `/usr/bin/python3 -B util/revisar_git.py --repositorio RUTA`. La opción `--entrega-inicial` comprueba además la identidad genérica empleada por el proyecto en su primera entrega. Se reserva para esa entrega.
4. Si aparece algo sensible, detente antes de compartir. Comprueba también mensajes, autores, direcciones de correo, recursos gráficos, rutas, permisos y contenido de informes. Un archivo borrado en un cambio posterior puede seguir en el historial.
5. Comprueba el propietario, el destino autorizado, la visibilidad y la punta remota antes de un envío normal. No fuerces cambios, ni envíes todas las ramas o etiquetas. Un avance del código no autoriza a crear lanzamientos, añadir binarios ni cambiar la visibilidad.

El verificador revisa listas explícitas, tamaños, modos, texto UTF-8 y varias señales de datos sensibles. Las únicas excepciones binarias son ocho firmas separadas de paquetes de Arch verificadas por suma. El control de procedencia de esos paquetes se describe en `COMPILAR.md`. Esta comprobación local no sustituye a la revisión humana, a la validación de las firmas ni al análisis de licencias. No publiques bibliotecas personales, ejemplos de identificación, volcados, credenciales, catálogos, pesos de modelos, texto extraído, rutas personales ni hashes privados.

## English

**CyberDi3go** publishes work in progress on `main`. The `v1.0` tag identifies the first Linux edition, later superseded by the definitive 1.0 built from `main`. `1.0-dev` is a development identifier. A branch name or a GitHub listing conveys no security assurance about a binary.

### Review a copy offline

A `.bundle` contains Git objects and history. The application and build dependencies are separate. Use an updated Git installation and a fresh review directory away from personal data. First compare the file checksum and expected `main` identifier with values received through a trusted channel. Run the command block above with the name of the bundle you received. All operations are local. To inspect the English README, use `git -C revision show main:README.en.md`.

The review repository has no checked-out working files. Inspect the contents as text before checking out, building or running any code. A checksum only detects differences from the reference value. A Git object ID does not authenticate the author.

### Prepare changes

1. Inspect `git status --short` and `git diff`. Use synthetic fixtures or selected and verified public test inputs. Keep generated files separate.
2. Update `manual/codigo.lista` and `manual/evidencias.lista` when the distribution set changes. Stage explicit paths only. Check `git diff --cached --stat` and `git diff --cached --check` and read the complete change.
3. After committing locally, check the full history of `main`. From a trusted source tree run `/usr/bin/python3 -B util/revisar_git.py --repositorio PATH`. The optional `--entrega-inicial` flag also checks the generic contributor identity used for the initial handoff. Use it only for that handoff.
4. Stop before sharing if you encounter sensitive material. Check commit messages, author names, emails, graphics, paths, permissions and report contents. A file removed in a later commit can still be present in history.
5. Check the owner, authorized destination, visibility and remote tip before a normal push. Avoid force pushes, pushing all branches or pushing all tags. Sharing a source update grants no authority to create releases, upload binaries or change visibility.

The verifier checks explicit file lists, sizes, modes, UTF-8 text and some patterns associated with sensitive data. The only binary exceptions are eight detached Arch package signatures pinned by checksum. See `BUILD.md` for package provenance. This local guard still requires manual review, signature verification and license checks. Keep personal collections, identification examples, dumps, credentials, catalogs, model weights, extracted text, personal paths and private hashes out of the repository.
