# Revisar y publicar código / Review and publish code

[Reglas de desarrollo / Development rules](../AGENTS.md)

**ES**

1. Mira `git status --short` y `git diff`. Solo código, documentación, licencias, inventarios y resultados revisados. Nunca fotos, modelos, catálogos, registros, claves ni datos personales.
2. Actualiza `manual/codigo.lista` y `manual/evidencias.lista` si añades o quitas archivos. Van ordenadas y sin repeticiones. Si quitas uno que ya estaba en el historial, añádelo a `terceros/historico/retirados.lista`.
3. Después del commit, revisa todo el historial con el verificador. Comprueba listas, tamaños, permisos, texto y señales de datos sensibles.
4. No fuerces el historial. Las etiquetas, los lanzamientos y los cambios de visibilidad necesitan permiso expreso.

**EN**

1. Check `git status --short` and `git diff`. Only code, documentation, licenses, inventories and reviewed results. Never photos, models, catalogs, logs, keys or personal data.
2. Update `manual/codigo.lista` and `manual/evidencias.lista` when files are added or removed. They are sorted with no repeats. If you remove a file that was already in the history, add it to `terceros/historico/retirados.lista`.
3. After committing, run the checker over the whole history. It checks lists, sizes, modes, text and signs of sensitive data.
4. Never force push. Tags, releases and visibility changes need explicit permission.

```sh
/usr/bin/python3 -B util/revisar_git.py --repositorio .
```
