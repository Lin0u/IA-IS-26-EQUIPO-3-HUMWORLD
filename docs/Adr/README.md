# Índice de decisiones de arquitectura (ADR)

**Proyecto:** HumWorld — Equipo 3
**Origen:** PDF de especificaciones §4.7, punto 4 ("Decisiones de arquitectura en ficheros ADR") y checklist de verificación técnica, punto 13.
**Formato:** cada ADR registra contexto, decisión, alternativas consideradas, consecuencias (positivas, negativas y compromisos aceptados) e historias relacionadas. El historial de cambios de cada uno está al final de su archivo.

| ID | Título | Estado | Fecha | Responsables | Historias relacionadas |
|---|---|---|---|---|---|
| [ADR-001](ADR-001-framework-api-backend.md) | Framework de la API backend (FastAPI) | Aceptado | 2026-08-19 | Equipo 3 | HU-RSS-001 a HU-RSS-010 |
| [ADR-002](ADR-002-relacion-composicion-canal-fuente.md) | Arquitectura del módulo de Captura RSS (composición Canal–Fuente–Noticia, captura programada y resiliencia) | Aceptado | 2026-08-19 | Equipo 3 | HU-RSS-001 a HU-RSS-004, HU-RSS-005-v2, HU-RSS-006-v2 a HU-RSS-008, HU-RSS-009-v2 a HU-RSS-011 |
| [ADR-003](ADR-003-eleccion-algoritmo-agregacion-sentimiento.md) | Algoritmo de agregación de sentimiento (promedio simple, polarización, lematización y reglas de relevancia) | Aceptado | 2026-09-28 | Equipo 3 (PO y arquitectura) | HU-SENT-002-v5, HU-SENT-003, HU-SENT-005-v2, HU-SENT-007-v4, HU-SENT-009 |
| [ADR-004](ADR-004-arquitectura-modelo-ml-sentimiento.md) | Arquitectura original del modelo de ML (Gemini Embedding + Ridge; parcialmente reemplazada por ADR-007) | Deprecado parcialmente (puntos 1, 2 y 7; ver ADR-007) | 2026-09-28 | Equipo 3 (PO y arquitectura) | HU-SENT-002-v3 (histórica), HU-SENT-006-v2 |
| [ADR-005](ADR-005-stack-frontend-dashboards.md) | Stack del frontend (React, Vite, Chart.js; mapa original Leaflet, reemplazado por D3 en ADR-006) | Aceptado | 2026-10-03 | Equipo 3 (PO y frontend) | HU-DASH-001-v4, HU-DASH-002-v4, HU-DASH-003-v2, HU-DASH-004-v2, HU-ADMIN-004 |
| [ADR-006](ADR-006-globo-d3-mapa-humor.md) | Globo con D3 (d3-geo) para el mapa de humor, en lugar de Leaflet | Aceptado | 2026-11-16 | Equipo 3 (PO y frontend) | HU-DASH-001-v4, HU-DASH-005-v3 |
| [ADR-007](ADR-007-modelo-ml-local-tfidf.md) | Modelo de ML local (TF-IDF + Ridge) en reemplazo de los embeddings de Gemini | Aceptado | 2026-11-17 | Equipo 3 (PO y arquitectura) | HU-SENT-006-v3, HU-SENT-002-v5, HU-SENT-010 |

## Estados

- **Propuesto:** redactado y ya implementado en el código, pendiente de ratificación formal del equipo.
- **Aceptado:** ratificado por el equipo.
- **Rechazado** o **Deprecado:** se conserva el archivo, con el motivo, por trazabilidad.

**Ratificaciones registradas el 2026-11-28:** ADR-003, ADR-005, ADR-006 y ADR-007. Sus estados coinciden con los archivos individuales.

## Cómo agregar un ADR

1. Crea `ADR-NNN-titulo-corto.md` con el siguiente número correlativo.
2. Usa las secciones: Título, Estado, Contexto, Decisión, Alternativas consideradas, Consecuencias e Historias de usuario relacionadas.
3. Agrega una fila a la tabla de este índice en el mismo Pull Request.

## Coherencia con el resto de la documentación

- `docs/architecture.md` resume las decisiones de ADR-001 a ADR-007 (sección 2).
- Los contratos de `docs/Contratos/` y las historias de `docs/Backlog/` citan el ADR que los origina.

## Tabla de control de versiones

| Versión | Fecha | Motivo del cambio |
|---|---|---|
| v1.0 | 2026-11-11 | Creación del índice (checklist, punto 13). Estados tomados de cada ADR a esta fecha. |
| v1.1 | 2026-11-11 | ADR-003 v1.5 (reglas de relevancia): se actualizan su título y sus historias. |
| v1.2 | 2026-11-12 | ADR-005: su historia HU-DASH-004 pasa a HU-DASH-004-v2 (ayudas "?"). |
| v1.3 | 2026-11-16 | Se agrega ADR-006 (globo con D3 para el mapa de humor; reemplaza la sección 4 de ADR-005 en esa vista). |
| v1.4 | 2026-11-17 | Se agrega ADR-007 (modelo de ML local con TF-IDF + Ridge) y ADR-004 pasa a Deprecado parcialmente (puntos 1, 2 y 7). |
| v1.5 | 2026-11-28 | Actualiza historias vigentes relacionadas con ADR-003 y aclara en el índice las sustituciones parciales de ADR-004 y ADR-005 por ADR-007 y ADR-006. |
| v1.6 | 2026-11-28 | Registra como aceptados los ADR-003, ADR-005, ADR-006 y ADR-007, ratificados por el equipo. |
| v1.1 | 2026-11-29 | Checklist de verificación técnica (punto 15): la columna de historias relacionadas pasa a las versiones vigentes (HU-SENT-002-v5, HU-SENT-006-v3, HU-DASH-001-v4, HU-DASH-002-v4, HU-RSS-005-v2). |
| v1.2 | 2026-11-30 | Revisión de los ADR: ADR-002 (v2.0) recupera la arquitectura de captura y resiliencia que citan el código y `architecture.md`; ADR-001, ADR-003, ADR-005 y ADR-007 sincronizados con las historias vigentes. |
