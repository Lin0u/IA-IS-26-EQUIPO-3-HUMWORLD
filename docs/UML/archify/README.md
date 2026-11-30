# Diagramas UML generados con Archify

**Origen:** decisión de la PO del 2026-11-29: los diagramas UML de `docs/UML/` se generan con la skill [Archify](https://github.com/tt-a1i/archify) (licencia Apache-2.0).

| Diagrama | Imagen | Interactivo | Fuente (Archify JSON) | Tipo Archify |
|---|---|---|---|---|
| Casos de uso | `diagrama-casos-de-uso.svg` | `diagrama-casos-de-uso.html` | `diagrama-casos-de-uso.json` | `architecture` (actores y casos de uso; Archify no tiene un tipo de casos de uso) |
| Clases | `diagrama-clases.svg` | `diagrama-clases.html` | `diagrama-clases.json` | `class` |
| Componentes | `diagrama-componentes.svg` | `diagrama-componentes.html` | `diagrama-componentes.json` | `architecture` |

- Los diagramas de clases y de componentes están respaldados por el código: cada elemento cita su archivo y líneas en el commit `2f9a343` de `main` (`meta.repository`), y Archify verificó esas referencias al generarlos.
- Los tres pasaron las comprobaciones automáticas de Archify (`finalize`: validación, entrega, verificación estricta y revisión en navegador).
- El `.html` es autocontenido: se abre directo en el navegador, sin servidor.

## Cómo regenerarlos

Con la skill instalada (`node` 18 o superior y Chrome):

```bash
node <ruta-archify>/bin/archify.mjs finalize class docs/UML/archify/diagrama-clases.json docs/UML/archify/diagrama-clases.html --repo-root . --quality showcase
node <ruta-archify>/bin/export-svg.mjs docs/UML/archify/diagrama-clases.html docs/UML/archify/diagrama-clases.svg light
```

Para casos de uso y componentes, cambia `class` por `architecture` y el nombre del archivo. Si cambia el código citado, actualiza `meta.repository.revision` y las líneas de `sources`.
