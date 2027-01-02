<p align="center"><img src="assets/PenguinFrameSorter.svg" width="136" alt="Logotipo de Penguin Frame Sorter"></p>
<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Miles de fotos y vídeos mezclados. Cada uno, en su carpeta.<br>En tu ordenador, sin Internet y sin borrar nunca nada.</strong></p>
<p align="center"><a href="https://github.com/CyberDi3go/PenguinFrameSorter/releases"><strong>Descargar</strong></a> · <a href="#instalar">Instalar</a> · <a href="manual/USO.md">Guía</a> · <a href="manual/SEGURIDAD.md">Seguridad</a> · <strong>Español</strong> · <a href="README.en.md">English</a></p>
<p align="center"><sub>Linux · Flatpak · Código abierto, GPL-3.0 · Versión 2.0</sub></p>

<p align="center"><img src="assets/carpetas.es.webp" width="900" alt="Pantalla principal con las fotos repartidas en carpetas por temas"></p>

Eliges una carpeta y pulsas **Empezar**. Una inteligencia artificial que va dentro del programa mira cada foto y cada vídeo y los reparte por temas. Animales, paisajes, espacio, vehículos, tecnología, videojuegos, documentos, comida y más. En total, **41 temas en 13 carpetas**.

## Lo que hace por ti

| | |
|---|---|
| **Ordena sola** | Pone cada foto en la carpeta de su tema. Si la primera IA duda, decide una segunda. No te deja nada pendiente |
| **Te entiende** | Un asistente busca, mueve y corrige con lo que le escribes, en español o en inglés |
| **Encuentra** | Por lo que se ve, por el texto de un documento o a partir de otra foto |
| **Separa las repetidas** | Solo copias idénticas, comparadas byte a byte. No borra ninguna |
| **Guarda el progreso** | Puedes cerrarla a mitad. Sigue por donde iba |
| **Encaja en tu escritorio** | Aspecto de GNOME en claro, oscuro y negro OLED. Se adapta a pantallas 4K |

## Pídeselo con tus palabras

<p align="center"><img src="assets/asistente.es.webp" width="900" alt="El asistente enseña las fotos de gatos y pide permiso antes de mover dos a la carpeta Mascotas"></p>

Te enseña lo que va a hacer y **espera a que lo confirmes**. Todo cambio se puede deshacer.

| Dile algo como | Y hace esto |
|---|---|
| «Búscame fotos de noche con estrellas» | Enseña las que encajan |
| «Crea una carpeta Setup con las fotos de ordenadores» | Las elige, te las muestra y espera tu sí |
| «De estas, aparta las borrosas» | Trabaja solo con las que has seleccionado |
| «Busca a esta persona» | Encuentra otras fotos donde sale |
| «Documentos que hablen de la garantía» | Busca en el texto que aparece en las fotos |

Con el asistente cerrado, también puedes seleccionar las fotos y pulsar **Mover a…**.

<p align="center"><img src="assets/animales.es.webp" width="900" alt="Carpeta Animales con perros, gatos, loros y otras aves, y dos fotos seleccionadas"></p>

## Cuánto acierta

<p align="center"><img src="assets/precision.es.svg" width="900" alt="En la versión 1.0, 37,5 % bien colocadas. En la 2.0, 97,7 % bien y 2,3 % mal"></p>

**Con 600 fotos al azar que ninguna de sus IA había visto, acertó el 99,0 %.** El margen va del 97,8 % al 99,5 %. En los vídeos ronda el 95 %.

La imagen compara las dos versiones con las mismas 2.176 imágenes públicas, antes del último ajuste. Son exámenes propios, con imágenes que no se usaron para ajustar el programa. Algunos temas son más difíciles, como los dibujos o los videojuegos muy realistas. [Resultados de cada tema y cómo se midió](manual/MODELOS.md).

## Tus fotos están a salvo

- **Nunca borra, sobrescribe ni modifica una foto.** El programa no tiene ninguna función para hacerlo.
- **Mirar no toca nada.** Al analizar, tus fotos se abren en solo lectura.
- **Tú decides cómo ordenar.** Puedes mover los archivos dentro de la misma carpeta o crear una copia ordenada en otro sitio. Antes ves un resumen y después puedes deshacerlo.
- **Nada sale de tu ordenador.** No tiene permiso para usar la red. Tampoco hay cuentas, telemetría ni servidores.

```text
Antes                         Después
Fotos/                        Fotos/
├── IMG_0412.jpg              ├── Animales/Gatos/IMG_0412.jpg
├── IMG_0413.jpg              ├── Espacio/Astrofotografía/IMG_0413.jpg
├── VID_0044.mp4              ├── Paisajes/Playa y mar/VID_0044.mp4
└── copia de IMG_0412.jpg     └── Repetidas apartadas/…
```

## Instalar

**Necesitas** Linux x86_64 con Flatpak, núcleo **6.10 o posterior**, escritorio con X11 o Xwayland, 16 GB de RAM y unos 15 GB libres. Una vez instalado ocupa unos 5 GB.

**1.** Descarga todos los archivos de la [última versión](https://github.com/CyberDi3go/PenguinFrameSorter/releases) en una misma carpeta y abre una terminal en ella.

**2.** Une las partes. Comprueba que todo ha llegado bien.

```sh
bash join.sh
```

**3.** Añade Flathub. Solo se usa para descargar la plataforma común de Flatpak.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

**4.** Instala. Si tenías una versión anterior, se actualiza.

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Ábrela desde el menú de aplicaciones. El ZIP de código fuente que ofrece GitHub no instala el programa.

## Empezar en cuatro pasos

1. **Elige** la carpeta de tus fotos y confirma que tienes otra copia en otro sitio.
2. **Empieza.** Mientras trabaja puedes usar el ordenador, o cerrarla y seguir otro día.
3. **Repasa** lo que quieras. Selecciona y mueve, o díselo al asistente.
4. **Ordena.** Elige si en la misma carpeta o como copia en otra.

<p align="center"><img src="assets/claro.es.webp" width="900" alt="La misma pantalla con el tema claro"></p>

## Preguntas frecuentes

<details>
<summary><strong>¿Necesito una tarjeta gráfica?</strong></summary>

No. Funciona con cualquier procesador Intel o AMD de 64 bits. Si tu tarjeta sirve, va más deprisa y acierta más, porque puede usar la segunda IA grande. Puedes apagarla en **Preferencias**.

| Tarjeta | Qué hace |
|---|---|
| AMD | La usa a partir de 2 GB de memoria propia, para la segunda IA ligera a partir de unos 6 GB y para la precisa con unos 9 GB libres |
| Intel | La usa si va más rápido que tu procesador |
| NVIDIA con el controlador libre (nouveau) | La usa |
| NVIDIA con el controlador oficial | Trabaja el procesador. Ese controlador es cerrado y no se puede aislar igual |

Las pruebas del proyecto se hacen con tarjetas simuladas. Si la tuya no pasa la comprobación inicial, trabaja el procesador con los mismos resultados. [Cómo se aísla la tarjeta](manual/SEGURIDAD.md#la-tarjeta-gráfica).
</details>

<details>
<summary><strong>¿Qué archivos reconoce?</strong></summary>

JPEG, PNG, WebP, HEIC, AVIF, JPEG XL, GIF, TIFF, RAW de muchas cámaras, MP4, MOV, MKV, WebM, AVI y más. También las Live Photo y las Motion Photo. [Lista completa](manual/FORMATOS.md).
</details>

<details>
<summary><strong>¿Qué IA usa?</strong></summary>

SigLIP 2 de Google reconoce las fotos. Gemma 4 12B, también de Google, las mira después con más detalle y deciden entre las dos. Qwen3-VL 4B de Alibaba Cloud entiende lo que pides, y hace de segunda IA si tu equipo tiene menos memoria. Las tres son abiertas, van incluidas y trabajan en tu equipo. [Más sobre los modelos](manual/MODELOS.md).
</details>

<details>
<summary><strong>¿Y si se equivoca?</strong></summary>

Mueve la foto a su sitio. Tu decisión manda sobre la IA, también si vuelves a analizar la carpeta. Con `Ctrl+Z` deshaces el último cambio.
</details>

<details>
<summary><strong>¿Cómo la desinstalo?</strong></summary>

Con `flatpak uninstall --user local.pfsorter.PenguinFrameSorter`. Tus fotos se quedan donde están. El progreso se queda en `~/.penguinFrameSorter` hasta que lo borres.
</details>

## Aislada por diseño

Cada tarea corre en un proceso separado, con lo mínimo que necesita. Si falta una protección, el programa no se abre.

| Quién | Qué puede hacer |
|---|---|
| Lectores de fotos y vídeos | Ver un solo archivo ya abierto. No escriben nada |
| IA y asistente | Ver píxeles y lo que escribes. No tocan archivos |
| Tarjeta gráfica | Recibir píxeles reducidos. No ve nombres, rutas ni archivos |
| El que mueve los archivos | Cambiarlos de carpeta cuando tú lo confirmas. No sabe leerlos, escribirlos ni borrarlos |

Usa las barreras de Flatpak, [Landlock](https://docs.kernel.org/userspace-api/landlock.html) y seccomp. Cada componente viene de su [fuente oficial](manual/PROCEDENCIA.md) y se comprueba por SHA-256. Puedes [compilarlo tú](manual/RECONSTRUIR.md) y ver [qué se ha probado](manual/EDICION.md).

Ningún programa es infalible y este no tiene una auditoría independiente. [Qué protege y qué no](manual/SEGURIDAD.md).

> [!WARNING]
> **Sin garantía ni responsabilidad.** El programa se ofrece tal cual. En la medida permitida por la ley, CyberDi3go y quienes colaboran no responden de pérdidas de datos ni de otros daños. Haz antes una copia de seguridad y comprueba que se abre. Condiciones completas en las secciones 15 y 16 de la [GPL-3.0](COPYING).

## Desarrollo

Empieza por [CONTINUAR.md](CONTINUAR.md). Las reglas y el mapa del código, también para asistentes de IA, están en [AGENTS.md](AGENTS.md). Para avisar de un fallo de seguridad, mira [SECURITY.md](SECURITY.md).

<p align="center"><sub>Un proyecto de <strong>CyberDi3go</strong> · <a href="COPYING">GPL-3.0-or-later</a> · Código generado íntegramente con IA · <a href="NOTICE.md">Componentes y licencias</a><br>Las capturas usan <a href="manual/CAPTURAS.md">fotos de dominio público</a> y cantidades de ejemplo.</sub></p>
