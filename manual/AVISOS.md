# Avisos de dependencias / Dependency advisories

[Procedencia / Provenance](PROCEDENCIA.md) · [Seguridad / Security](SEGURIDAD.md)

**ES** El 31 de diciembre de 2026 se cotejaron los paquetes de Debian 13 que usa el programa con el [registro público de Debian](https://security-tracker.debian.org/tracker/). Había **337 avisos abiertos** y uno sin determinar en 38 familias de paquetes fuente. Un aviso abierto no significa que el programa sea vulnerable. Muchos afectan a herramientas o funciones que no se incluyen. Su aplicabilidad caso por caso sigue sin estudiar.

La 2.0 usa las mismas versiones, quita Vulkan y Mesa y añade la letra Inter. El cotejo no se ha repetido después.

Qué reduce el riesgo: los lectores de fotos y vídeo trabajan en procesos sin red, sin acceso a carpetas, con un solo archivo abierto y con límites de memoria y tiempo. FFmpeg se compila solo con los formatos necesarios. Las funciones de red de Python no se incluyen.

Para repetirlo, guarda el JSON público del registro en `build/avisos/informe.json` y ejecuta:

**EN** On 31 December 2026 the Debian 13 packages used by the app were compared with the [public Debian tracker](https://security-tracker.debian.org/tracker/). There were **337 open advisories** and one undetermined across 38 source families. An open advisory does not mean the app is vulnerable. Many affect tools or features that are not included. They have not been assessed one by one.

Version 2.0 uses the same versions, drops Vulkan and Mesa and adds the Inter font. The comparison has not been repeated since.

What lowers the risk: photo and video decoders run in processes with no network, no folder access, a single open file, and memory and time limits. FFmpeg is built with only the needed formats. Python networking modules are not included.

To repeat it, save the public JSON from the tracker as `build/avisos/informe.json` and run:

```sh
/usr/bin/python3 -B util/avisos.py build/avisos/informe.json
```
