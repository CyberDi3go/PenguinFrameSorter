# Seguridad y privacidad / Security and privacy

## Español

**Flatpak 1.0 para Linux x86_64.** Usa únicamente copias de trabajo respaldadas en un entorno local de confianza. Consulta el [alcance y los riesgos](manual/EDICION.md) antes de conceder permisos. Reserva `1.0-dev` para archivos desechables. No hay versiones certificadas ni una auditoría de seguridad independiente. Una firma del distribuidor de una dependencia no autentica el programa completo. Para conocer las limitaciones consulta [Seguridad](manual/SEGURIDAD.md), [Avisos](manual/AVISOS.md), [Estado](manual/ESTADO.md) y [Pruebas](manual/RESULTADOS.md).

Si falla el aislamiento o sospechas que se ha alterado el origen, interrumpe la prueba. Deja los originales, el catálogo y las copias donde están. No desactives protecciones del sistema, no abras el programa como administrador y no reanudes en una carpeta compartida. El programa no tiene telemetría ni un servicio de envío de errores.

### Comunicar una incidencia

1. Si el repositorio autorizado ofrece el canal privado de GitHub para vulnerabilidades, utiliza **Security → Report a vulnerability**. Si no está disponible, pide a los responsables un canal privado sin publicar los detalles. Este documento no presupone que el canal esté activado.
2. Describe versión, arquitectura, sistema de archivos, tipo de sesión gráfica, protecciones disponibles, fase y resultado esperado y observado. Utiliza únicamente datos de prueba inventados. Basta con los códigos y recuentos que no identifiquen a nadie.
3. No adjuntes medios personales, rutas, nombres, coordenadas, hashes de archivos privados, contraseñas, texto extraído, catálogos, vectores, trazas, volcados, registros del sistema ni capturas de la colección. Tampoco los pegues en asistentes, incidencias o solicitudes de cambios.

Una incidencia de integridad, acceso a exclusiones, fuga de datos, conectividad, ejecución inesperada o falta de verificación de una copia bloquea la recomendación de uso con material real. El equipo de desarrollo debe reproducir el caso en un laboratorio aislado, conservar una prueba de regresión mínima con datos ficticios y documentar el resultado y los entornos pendientes. El prototipo Windows carece de autorización técnica para abrir colecciones.

## English

**Flatpak 1.0 for Linux x86_64.** Only use backed-up working copies on a trusted local system. Review [scope and risks](manual/EDICION.md#english) before granting permissions. Use disposable files only with `1.0-dev`. No version is certified or independently audited. A distribution signature on a dependency does not authenticate the complete application. See [Safety](manual/SAFETY.md), [Advisories](manual/AVISOS.md), [Status](manual/STATUS.md) and [Results](manual/RESULTS.md).

If containment fails or a source file appears to have changed, stop testing. Leave originals, catalogs and copies in place. Keep system protections enabled. Do not run as an administrator or resume inside a shared location. The application has no telemetry or crash reporting service.

### Reporting a problem

1. If the authorized repository offers private vulnerability reporting, use **Security → Report a vulnerability** on GitHub. Otherwise ask the maintainers for a private channel without disclosing details publicly. This document does not assume the feature is enabled.
2. Provide the project version, architecture, filesystem, display session, available protections, phase, expected result and observed result. Use invented fixtures only. Non-identifying counters and fixed error codes are sufficient.
3. Never attach personal media, paths, names, locations, private file hashes, passwords, extracted text, catalogs, vectors, traces, dumps, system logs or screenshots of a collection. Keep them out of AI assistants, issues and pull requests as well.

Any failure involving integrity, access to excluded content, confidentiality, connectivity, unexpected code execution or unchecked copies blocks a recommendation for real-world use. Reproduce in an isolated lab with a minimal synthetic regression test, document the outcome and list unverified environments. The Windows containment experiment is unsuitable for opening collections.
