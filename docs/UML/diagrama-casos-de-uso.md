# Diagrama de Casos de Uso — HumWorld (sistema completo)

**Proyecto:** HumWorld — Equipo 3
**Origen:** PDF de especificaciones, sección 4.7.3.a ("Documentación UML de diseño → Diagrama de casos de uso").
**Alcance:** casos de uso de las cuatro épicas (EPIC-RSS, EPIC-SENT, EPIC-DASH, EPIC-ADMIN), con las historias vigentes del backlog.
**Estado:** refleja las funcionalidades implementadas en el sistema.

> **Nota de organización (2026-10-29):** este diagrama consolida en uno solo los casos de uso de todas las épicas. Antes estaban repartidos entre `diagrama-casos-de-uso.md` (EPIC-RSS) y `diagrama-casos-de-uso-sentimiento.md` (EPIC-SENT), y EPIC-DASH/EPIC-ADMIN no tenían diagrama. La separación por épica no estaba documentada como decisión del equipo; se unifica para cubrir el sistema completo en un único diagrama, como pide §4.7.3.a.

## Actores

| Actor | Rol |
|---|---|
| **Administrador del sistema** | Gestión de canales y fuentes (HU-RSS-001/002/004, HU-RSS-005-v2), captura manual (HU-RSS-008) e historial de capturas (HU-RSS-011), configuración (HU-RSS-007, HU-ADMIN-001-v2), diccionario y lista de exclusión (HU-SENT-001-v3, HU-SENT-009), entrenamiento y prueba del modelo (HU-SENT-006-v3, HU-SENT-010), purgado manual (HU-ADMIN-003) y eliminación de una noticia (HU-ADMIN-005). |
| **Analista de medios o usuario interesado** | Consultas de solo lectura: listado de canales y fuentes (HU-RSS-003-v2, HU-RSS-010), sentimiento agregado (HU-SENT-004), análisis de texto (HU-SENT-005-v2), y los dashboards (HU-DASH-001-v4, HU-DASH-002-v4, HU-DASH-003-v2). Grounded en PDF §4.1. |
| **Sistema HumWorld (procesos automáticos)** | Actor no humano: captura automática (HU-RSS-006-v2), cálculo de humor tras cada captura y barrido de respaldo (HU-SENT-002-v5), purgado automático (HU-ADMIN-002) y carga inicial por script (HU-RSS-009-v2, diccionario). |

## Diagrama

![Diagrama de casos de uso de HumWorld (Archify)](archify/diagrama-casos-de-uso.svg)

**Versión interactiva:** [`archify/diagrama-casos-de-uso.html`](archify/diagrama-casos-de-uso.html). Ábrela en el navegador: permite acercar, cambiar a tema oscuro, ver la explicación de cada elemento y, en clases y componentes, saltar al código fuente de GitHub.

<details>
<summary>Versión en Mermaid (texto, se conserva para revisar cambios en los PR)</summary>

```mermaid
flowchart LR
    Admin["🧑 Administrador\ndel sistema"]
    Analista["🧑 Analista de medios\no usuario interesado"]
    Sistema(("⚙️ Sistema HumWorld\n(procesos automáticos)"))

    subgraph RSS["EPIC-RSS — Captura y gestión de fuentes"]
        UC1(["Dar de alta un canal — HU-RSS-001"])
        UC10(["Consultar/listar canales — HU-RSS-010"])
        UC2(["Dar de alta una fuente RSS — HU-RSS-002"])
        UC3(["Consultar/filtrar fuentes — HU-RSS-003-v2"])
        UC4(["Modificar una fuente — HU-RSS-004"])
        UC5(["Eliminar una fuente y sus noticias — HU-RSS-005-v2"])
        UC8(["Disparar captura manual — HU-RSS-008"])
        UC6(["Captura automática — HU-RSS-006"])
        UC9(["Carga inicial de fuentes (seed) — HU-RSS-009-v2"])
        UC11(["Consultar historial de capturas — HU-RSS-011"])
        UCcapt(["Capturar y deduplicar noticias"])
    end

    subgraph SENT["EPIC-SENT — Motor de sentimiento"]
        UCS1(["Gestionar diccionario (CRUD) — HU-SENT-001-v3"])
        UCS9(["Gestionar lista de exclusión — HU-SENT-009"])
        UCS4(["Consultar sentimiento agregado — HU-SENT-004"])
        UCS5(["Analizar un texto arbitrario — HU-SENT-005-v2"])
        UCS6(["Entrenar el modelo ML y recalcular sus noticias — HU-SENT-006-v3"])
        UCS10(["Ver y probar el modelo ML activo — HU-SENT-010"])
        UCS2(["Calcular el humor de una noticia — HU-SENT-002-v5"])
        UCBarrido(["Barrido de respaldo — HU-SENT-002-v5"])
        UCDicc(["Calcular humor por diccionario — HU-SENT-007-v4"])
        UCML(["Calcular humor con modelo ML — HU-SENT-002-v5"])
    end

    subgraph DASH["EPIC-DASH — Dashboards"]
        UCD1(["Ver mapa mundial de humor — HU-DASH-001-v4"])
        UCD2(["Ver listado de noticias influyentes y por qué de su humor — HU-DASH-002-v4"])
        UCD3(["Ver nube de palabras — HU-DASH-003-v2"])
    end

    subgraph ADMIN["EPIC-ADMIN — Administración"]
        UCA1(["Configurar parámetros generales — HU-ADMIN-001 / HU-RSS-007"])
        UCA2(["Purgado automático de noticias — HU-ADMIN-002"])
        UCA3(["Purgado manual de noticias — HU-ADMIN-003"])
        UCA5(["Eliminar una noticia — HU-ADMIN-005"])
    end

    Admin --> UC1
    Admin --> UC2
    Admin --> UC4
    Admin --> UC5
    Admin --> UC8
    Admin --> UCS1
    Admin --> UCS6
    Admin --> UCA1
    Admin --> UCA3
    Admin --> UCA5
    Admin --> UC11
    Admin --> UCS9
    Admin --> UCS10
    Analista --> UC10
    Analista --> UC3
    Analista --> UCS4
    Analista --> UCS5
    Analista --> UCD1
    Analista --> UCD2
    Analista --> UCD3
    Sistema --> UC6
    Sistema --> UC9
    Sistema --> UCS2
    Sistema --> UCBarrido
    Sistema --> UCA2

    UC6 -. "«include»" .-> UCcapt
    UC8 -. "«include»" .-> UCcapt
    UCcapt -. "«include»" .-> UCS2
    UCS2 -. "«include»" .-> UCDicc
    UCS2 -. "«extend»\n(bajo el mínimo de términos,\nsi hay modelo y responde a tiempo)" .-> UCML
    UCS6 -. "«include»" .-> UCBarrido
    UCS5 -. "«include»\n(siempre diccionario)" .-> UCDicc
    UCBarrido -. "«include»" .-> UCS2
    UCD1 -. "usa" .-> UCS4
```

</details>

## Notas de diseño

- **Captura reutilizada (`«include»`):** la captura manual (HU-RSS-008) y el cron automático (HU-RSS-006) comparten el mismo procedimiento de captura y deduplicación (`UCcapt`), implementado en `captura_service.py`.
- **Cálculo de humor disparado por la captura:** tras capturar una noticia, el sistema calcula su humor (HU-SENT-002-v5). Se modela como `UCcapt «include» UCS2`.
- **Diccionario primero, ML para los huecos:** `UCS2 «include» UCDicc` (el diccionario decide cuando la noticia alcanza el mínimo de términos); `UCS2 «extend» UCML` (el modelo de ML solo calcula las noticias bajo el mínimo, si hay un modelo activo que responde dentro del timeout — HU-SENT-002-v5). Entrenar un modelo nuevo adelanta el barrido para recalcular esas noticias (`UCS6 «include» UCBarrido`, HU-SENT-006-v3). El análisis de texto arbitrario (HU-SENT-005-v2) usa siempre diccionario, nunca ML.
- **Barrido de respaldo:** el job periódico no reimplementa el cálculo; reutiliza `UCS2` sobre las noticias con `metodo_calculo IS NULL` (HU-SENT-002-v5).
- **Enabler Stories:** HU-RSS-006-v2, HU-RSS-009-v2, HU-SENT-002-v5 y HU-ADMIN-002 tienen al sistema como actor (no un usuario humano); se representan como casos de uso por describir comportamiento observable.
- **Historias sin caso de uso propio:** HU-SENT-003 (persistencia del resultado) y HU-SENT-008 (persistencia de coincidencias) extienden el modelo de datos sin comportamiento observable distinto del que ya modelan otros casos; se documentan en el diagrama de clases, no aquí. El panel de administración unificado (HU-ADMIN-004) no agrega casos de uso: es la interfaz desde la que el Administrador ejecuta los que ya figuran (gestión de fuentes y canales, captura manual, CRUD del diccionario, parámetros, purgado manual y entrenamiento).

## Historial de revisión

| Versión | Fecha | Motivo del cambio |
|---|---|---|
| v1.0 | 2026-09-06 | Creación como diagrama de casos de uso de EPIC-RSS (HU-RSS-001 a 010), con relaciones `«include»` para la captura. |
| v2.0 | 2026-10-29 | Consolidación en el diagrama del sistema completo (rol Documentación): se integran los casos de uso de EPIC-SENT (antes en `diagrama-casos-de-uso-sentimiento.md`) y se añaden EPIC-DASH y EPIC-ADMIN. Se actualizan las historias a sus versiones vigentes (HU-SENT-002-v3, HU-SENT-007-v3). Reemplaza y absorbe a `diagrama-casos-de-uso-sentimiento.md`. |
| v2.1 | 2026-11-04 | HU-ADMIN-004 implementada: se aclara que no introduce casos de uso nuevos. |
| v2.2 | 2026-11-04 | Se actualizan a HU-SENT-005-v2 y HU-DASH-002-v3 (explicación del valor de humor). Sin casos de uso nuevos. |
| v2.3 | 2026-11-28 | Actualiza las referencias del modelo de ML, cálculo híbrido y mapa a las historias vigentes HU-SENT-006-v2, HU-SENT-002-v4, HU-DASH-001-v4 y HU-SENT-007-v4. |
| v2.4 | 2026-11-29 | Checklist de verificación técnica (puntos 3 y 15): referencias a las historias vigentes (HU-RSS-005-v2, HU-SENT-001-v3, HU-SENT-002-v5, HU-SENT-006-v3, HU-DASH-002-v4) y nuevos casos de uso del Administrador: eliminar una noticia (HU-ADMIN-005), historial de capturas (HU-RSS-011), lista de exclusión (HU-SENT-009) y ver y probar el modelo (HU-SENT-010). El ML pasa a extender el cálculo solo bajo el mínimo de términos. |
| Archify | 2026-11-29 | Decisión de la PO: el diagrama se genera con la skill Archify (tt-a1i/archify, licencia Apache-2.0) en `docs/UML/archify/diagrama-casos-de-uso.svg` (imagen) y `.html` (interactivo), a partir de `diagrama-casos-de-uso.json`. El Mermaid queda como versión de texto. |
