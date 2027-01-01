<p align="center"><img src="assets/PenguinFrameSorter.svg" width="128" alt="Logotipo de Penguin Frame Sorter"></p>
<h1 align="center">Penguin Frame Sorter</h1>
<p align="center"><strong>Ordena tus fotos y vídeos en carpetas por temas.<br>En tu equipo, sin Internet y sin tocar los originales.</strong></p>
<p align="center"><strong>Español</strong> · <a href="README.en.md">English</a> · <a href="manual/USO.md">Guía</a> · <a href="manual/MODELOS.md">Precisión</a> · <a href="manual/SEGURIDAD.md">Seguridad</a> · <a href="NOTICE.md">Licencias</a></p>

<p align="center"><img src="assets/carpetas.es.webp" width="820" alt="Carpetas por temas con una foto de portada en cada una"></p>

Eliges una carpeta, pulsas **Empezar** y una IA que va dentro del programa mira cada foto y la pone en su tema. Animales, personas, paisajes, astrofotografía, vehículos, ordenadores, videojuegos, capturas de pantalla, documentos, comida y más. Son **38 temas en 12 carpetas**.

- **Simple.** Tres secciones, Carpetas, Repetidas y Por revisar. Aspecto de GNOME en claro, oscuro y negro OLED.
- **Privado.** Sin conexión, sin cuentas, sin telemetría y sin servidores. Los modelos de IA ya vienen incluidos.
- **Seguro para tus fotos.** Los originales se abren en solo lectura. Nunca se mueven, se cambian ni se borran.
- **Dos IA a elegir.** Una rápida y otra de máxima precisión, más lenta.
- **Procesador y tarjeta gráfica.** Con una AMD compatible la IA se apoya en ella. Se apaga en Opciones.
- **Repetidas de verdad.** Solo copias exactas, comparadas por SHA-256 y byte a byte.
- **No pierdes el trabajo.** Si se cierra a mitad, sigue donde estaba.
- **Búsqueda con tus palabras.** Escribe «perro en la playa» y te enseña lo que más se parece.
- **Español e inglés.** El tamaño se adapta a pantallas 4K.

## Cuánto acierta

| | Bien colocadas | Mal colocadas | En duda |
|---|---:|---:|---:|
| IA de la 1.0.1 | 37,5 % | 4,4 % | 58,1 % |
| **2.0, IA rápida** | **94,6 %** | 1,1 % | 4,3 % |
| **2.0, máxima precisión** | **95,9 %** | 1,6 % | 2,5 % |

Medido con 2.198 imágenes públicas que no se usaron para ajustar la aplicación. **Con tus fotos puede variar.** Las dudosas se apartan en **Por revisar** para que decidas tú. [Resultados por tema y cómo se midió](manual/MODELOS.md).

<p align="center"><img src="assets/animales.es.webp" width="410" alt="Carpeta Animales con dos fotos elegidas"> <img src="assets/claro.es.webp" width="410" alt="La misma ventana con el tema claro"></p>
<p align="center"><sub>Las capturas usan dibujos de prueba y cantidades inventadas.</sub></p>

## Instalar

Linux x86_64 con Flatpak, X11 o Xwayland y núcleo **6.10 o posterior**. 8 GB de RAM para la IA rápida, 16 GB o más para la de máxima precisión. Funciona en cualquier procesador de 64 bits. Si tienes una tarjeta gráfica AMD compatible, [la usa para ir más deprisa](manual/SEGURIDAD.md#la-tarjeta-gráfica).

1. Descarga todos los archivos de la [última versión](https://github.com/CyberDi3go/PenguinFrameSorter/releases) en una misma carpeta y abre una terminal en ella.

2. Une las partes. El programa comprueba que el resultado es correcto.

```sh
bash unir.sh
```

3. Añade Flathub, que solo se usa para descargar la plataforma común de Flatpak.

```sh
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

4. Instala. Si tenías una versión anterior, se actualiza.

```sh
flatpak install --user ./PenguinFrameSorter-2.0-x86_64.flatpak
```

Ábrela desde el menú de aplicaciones. El código fuente que GitHub ofrece como ZIP no instala el programa.

## Usar

1. **Elige** la carpeta de tus fotos y vídeos, y confirma que tienes otra copia.
2. **Empieza.** Puedes seguir usando el equipo o cerrar y continuar otro día.
3. **Mira y corrige.** Selecciona fotos y pulsa **Mover a…** si algo no está en su sitio.
4. **Crea las copias.** Van a una carpeta nueva con subcarpetas por tema. Cada una se compara con su original.

[Guía completa](manual/USO.md) · [Formatos compatibles](manual/FORMATOS.md)

## Por qué puedes fiarte

- Flatpak solo le da acceso a la ventana, a la tarjeta gráfica y a su carpeta `~/.penguinFrameSorter`. Sin red, sin micrófono, sin cámara.
- La tarjeta la maneja un único proceso encerrado que no ve archivos, nombres ni rutas.
- Las fotos se abren en procesos separados con [Landlock](https://docs.kernel.org/userspace-api/landlock.html) y seccomp. Si falta una protección, no arranca.
- Todo es código abierto, de fuentes oficiales y comprobado por SHA-256. [De dónde sale cada pieza](manual/PROCEDENCIA.md).
- Puedes [compilarlo tú](manual/RECONSTRUIR.md) y [ver qué se ha probado](manual/EDICION.md).

Ningún programa es infalible y este no tiene una auditoría independiente. [Qué protege y qué no](manual/SEGURIDAD.md).

> [!WARNING]
> **Sin garantía ni responsabilidad.** El programa se ofrece tal cual. En la medida permitida por la ley, CyberDi3go y quienes colaboran no responden de pérdidas de datos ni de otros daños. Haz antes una copia de seguridad y comprueba que se abre. Condiciones completas en las secciones 15 y 16 de la [GPL-3.0](COPYING).

## Desarrollo

Empieza por [CONTINUAR.md](CONTINUAR.md). Las reglas y el mapa del código, también para asistentes de IA, están en [AGENTS.md](AGENTS.md). Los fallos de seguridad se comunican como explica [SECURITY.md](SECURITY.md).

Un proyecto de **CyberDi3go** · [GPL-3.0-or-later](COPYING) · Código generado íntegramente con IA · [Componentes y licencias](NOTICE.md)
