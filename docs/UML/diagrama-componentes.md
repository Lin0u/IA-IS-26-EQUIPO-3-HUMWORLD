# Diagrama de Componentes — HumWorld (sistema completo)

**Proyecto:** HumWorld — Equipo 3
**Origen:** PDF de especificaciones, sección 4.7.3.c ("Documentación UML de diseño → Diagrama de componentes"). Arquitectura en capas en `docs/architecture.md` y `ADR-001`/`ADR-002`; motor de sentimiento en `ADR-003`/`ADR-007`; frontend en `ADR-005`/`ADR-006`.
**Alcance:** componentes del sistema completo (las cuatro épicas), con los nombres de fichero reales del repositorio.
**Estado:** refleja el código implementado en `src/app/` y `frontend/src/`.

> **Nota de organización (2026-10-29):** este diagrama consolida los componentes de todas las épicas en uno solo. Antes solo existía un diagrama de componentes de EPIC-SENT (`diagrama-componentes-sentimiento.md`), con nombres de fichero "propuestos" que no coincidían con el código; EPIC-RSS no tenía diagrama de componentes pese a exigirlo §4.7.3.c. Este diagrama lo reemplaza y usa los ficheros reales.

## Diagrama

![Diagrama de componentes de HumWorld (Archify)](archify/diagrama-componentes.svg)

**Versión interactiva:** [`archify/diagrama-componentes.html`](archify/diagrama-componentes.html). Ábrela en el navegador: permite acercar, cambiar a tema oscuro, ver la explicación de cada elemento y, en clases y componentes, saltar al código fuente de GitHub.

<details>
<summary>Versión en Mermaid (texto, se conserva para revisar cambios en los PR)</summary>

```mermaid
flowchart TB
    subgraph FE["Frontend — SPA React (frontend/src/, ADR-005)"]
        FEapp["App.jsx\n(menú y fecha elegida)"]
        FEmapa["pantallas/MapaHumor.jsx (globo D3)\n+ GraficoEvolucion.jsx (HU-DASH-001-v4)"]
        FEnube["pantallas/NubePalabras.jsx (HU-DASH-003-v2)"]
        FEnoticias["pantallas/ListadoNoticias.jsx\n+ ExplicacionHumor.jsx (HU-DASH-002-v4)"]
        FEadmin["pantallas/Administracion.jsx\n+ admin/*Admin.jsx (HU-ADMIN-004)"]
        FEguia["componentes/Ayuda.jsx\n+ EscalaHumor.jsx (HU-DASH-004-v2)"]
        FEapi["api/cliente.js"]
    end

    subgraph API["Capa API — routers FastAPI (src/app/routers/)"]
        Rchannels["channels.py"]
        Rsources["sources.py"]
        Rcaptures["captures.py"]
        Rconfig["configuracion.py"]
        Rdict["dictionary.py"]
        Rsent["sentiment.py"]
        Rtrain["trainings.py"]
        Rdash["dashboards.py"]
        Rnews["news.py"]
        Rexcl["exclusions.py"]
        Rhealth["health.py"]
    end

    subgraph SVC["Capa de Servicios (src/app/services/)"]
        Scanal["canal_service.py"]
        Sfuente["fuente_service.py"]
        Scaptura["captura_service.py"]
        Sconfig["configuracion_service.py"]
        Sdict["dictionary_service.py"]
        Ssent["sentimiento_service.py\n(orquestador humor)"]
        Slema["lematizacion.py"]
        Sconsulta["consulta_sentimiento_service.py"]
        Sml["modelo_ml_service.py"]
        Sdash["dashboard_service.py"]
        Snoticia["noticia_consulta_service.py"]
        Spurgado["purgado_service.py"]
        Sejec["ejecucion_captura_service.py\n(historial, HU-RSS-011)"]
        Sexcl["exclusion_service.py (HU-SENT-009)"]
        Sseed["seed_service.py / seed_diccionario_service.py"]
    end

    subgraph REPO["Capa de Repositorios (src/app/repositories/)"]
        RepoCanales["canales.py"]
        RepoFuentes["fuentes.py"]
        RepoNoticias["noticias.py / noticias_consulta.py"]
        RepoConfig["configuracion.py"]
        RepoDict["dictionary.py"]
        RepoSent["sentimiento.py"]
        RepoDash["dashboards.py"]
        RepoModelos["modelos_sentimiento.py"]
        RepoEjec["ejecuciones_captura.py"]
        RepoExcl["palabras_exclusion.py"]
    end

    subgraph SCHED["Scheduler interno (src/app/jobs/scheduler.py, APScheduler)"]
        Jcaptura["Job captura automática (HU-RSS-006)"]
        Jbarrido["Job barrido de humor (HU-SENT-002-v5)"]
        Jpurgado["Job purgado (HU-ADMIN-002)"]
    end

    subgraph PERSIST["Persistencia"]
        MySQL[("MySQL (Alembic)")]
        Disco[["Disco / volumen Docker\n(.joblib, ADR-007)"]]
    end

    subgraph EXT["Servicios externos"]
        RSS[["Feeds RSS externos"]]
    end

    FEapp --> FEmapa
    FEapp --> FEnube
    FEapp --> FEnoticias
    FEapp --> FEadmin
    FEmapa --> FEguia
    FEnube --> FEguia
    FEnoticias --> FEguia
    FEadmin --> FEguia
    FEapp --> FEapi
    FEmapa --> FEapi
    FEnube --> FEapi
    FEnoticias --> FEapi
    FEadmin --> FEapi
    FEapi -- "HTTP/JSON /api/v1" --> API

    Rchannels --> Scanal
    Rsources --> Sfuente
    Rcaptures --> Scaptura
    Rconfig --> Sconfig
    Rdict --> Sdict
    Rsent --> Sconsulta
    Rsent --> Ssent
    Rtrain --> Sml
    Rdash --> Sdash
    Rnews --> Snoticia
    Rnews --> Spurgado
    Rcaptures --> Sejec
    Rexcl --> Sexcl
    Rtrain -. "adelanta el barrido (HU-SENT-006-v3)" .-> Jbarrido

    Scanal --> RepoCanales
    Sfuente --> RepoFuentes
    Scaptura --> RepoFuentes
    Scaptura --> RepoNoticias
    Scaptura -. "Timeout/Retry/Circuit Breaker" .-> RSS
    Scaptura --> Ssent
    Scaptura --> Sejec
    Sejec --> RepoEjec
    Sexcl --> RepoExcl
    Sexcl --> Ssent
    Sml --> Ssent
    Sconfig --> RepoConfig
    Sdict --> RepoDict
    Sdict --> Ssent
    Ssent --> Slema
    Ssent --> RepoDict
    Ssent --> RepoNoticias
    Ssent -. "Timeout; solo bajo el mínimo de términos" .-> Sml
    Sml --> RepoModelos
    Sml --> Disco
    Sconsulta --> RepoSent
    Sdash --> RepoDash
    Snoticia --> RepoNoticias
    Spurgado --> RepoNoticias

    RepoCanales --> MySQL
    RepoFuentes --> MySQL
    RepoNoticias --> MySQL
    RepoConfig --> MySQL
    RepoDict --> MySQL
    RepoSent --> MySQL
    RepoDash --> MySQL
    RepoModelos --> MySQL
    RepoEjec --> MySQL
    RepoExcl --> MySQL

    Jcaptura --> Scaptura
    Jbarrido --> Ssent
    Jpurgado --> Spurgado
    Sconfig -. "reprograma" .-> Jcaptura
```

</details>

## Reglas de dependencia (separación de capas de `docs/architecture.md`)

- Los routers validan la entrada (Pydantic, según los contratos de `docs/Contratos/`) y delegan a Servicios. No acceden a MySQL ni a servicios externos.
- Los servicios no dependen del framework web; toda sentencia de acceso a datos vive en los repositorios.
- `sentimiento_service.py` es el orquestador del cálculo de humor: el diccionario (`lematizacion.py` + términos) decide cuando la noticia alcanza el mínimo de términos; bajo el mínimo llama, con Timeout, a `modelo_ml_service.py`; si el modelo falla o excede el timeout, la noticia queda sin humor (HU-SENT-002-v5, ADR-007). Al activar un modelo, `modelo_ml_service.py` marca las noticias que decide el ML y `trainings.py` adelanta el barrido (HU-SENT-006-v3).
- El modelo de ML (`modelo_ml_service.py`) es local desde ADR-007: TF-IDF + Ridge en un solo `.joblib`, sin servicios externos (reemplaza a `embeddings_service.py` y Google Gemini Embedding de ADR-004).
- `captura_service.py` es el único que llama a los feeds RSS externos, con los mismos patrones de resiliencia (ADR-002); tras cada captura dispara el cálculo de humor y registra la ejecución, automática o manual, en `ejecucion_captura_service.py` (HU-RSS-011).
- El scheduler (`jobs/scheduler.py`) registra tres jobs (captura, barrido de humor, purgado) y reprograma el de captura cuando cambia la periodicidad en `/config`.
- El frontend (ADR-005) accede al backend solo a través de `api/cliente.js`; no calcula humor ni accede a MySQL. Las vistas de dashboards solo leen (`GET`); el panel de administración (HU-ADMIN-004) además crea, modifica y elimina mediante los endpoints existentes (`POST`, `PUT`, `PATCH`, `DELETE`).
- La explicación del humor de una noticia (`ExplicacionHumor.jsx`, HU-DASH-002-v4) muestra los términos que devuelve `GET /news/{id}`; no recalcula nada.
- `Ayuda.jsx` (ayudas "?"), `AyudaPasos.jsx` y `EscalaHumor.jsx` (HU-DASH-004-v2) son componentes de presentación compartidos por todas las vistas: no llaman a la API.

## Correspondencia con el código

Todos los nombres de fichero de este diagrama existen en el repositorio: routers en `src/app/routers/`, servicios en `src/app/services/`, repositorios en `src/app/repositories/`, scheduler en `src/app/jobs/scheduler.py`, modelos en `src/app/models/`, y el frontend en `frontend/src/`.

## Historial de revisión

| Versión | Fecha | Motivo del cambio |
|---|---|---|
| v1.0 | 2026-10-29 | Creación. Diagrama de componentes del sistema completo (las cuatro épicas + frontend), construido a partir del código real. Cubre el hueco de §4.7.3.c (no existía diagrama de componentes de EPIC-RSS) y reemplaza a `diagrama-componentes-sentimiento.md`, cuyos nombres de fichero eran propuestos y no coincidían con el código. |
| v1.1 | 2026-11-11 | El frontend se desglosa por vista: mapa, nube, noticias con su explicación del humor, panel de administración y componentes de la guía visual (HU-ADMIN-004, HU-DASH-002-v3, HU-DASH-004). Se corrige la regla que decía que el frontend solo hacía `GET`: el panel de administración también escribe. |
| v1.2 | 2026-11-12 | `GuiaPantalla.jsx` se reemplaza por `Ayuda.jsx` y `AyudaPasos.jsx` (HU-DASH-004-v2). Sin cambios en la arquitectura. |
| v1.3 | 2026-11-17 | ADR-007: se retiran `embeddings_service.py` y el servicio externo Google Gemini Embedding; el modelo de ML es local (TF-IDF + Ridge). |
| v1.4 | 2026-11-28 | Actualiza el globo D3 y las referencias vigentes al cálculo híbrido a HU-SENT-002-v4. |
| v1.5 | 2026-11-29 | Checklist de verificación técnica (puntos 3 y 15): se agregan `exclusions.py`, `exclusion_service.py`, `palabras_exclusion.py` (HU-SENT-009), `ejecucion_captura_service.py` y `ejecuciones_captura.py` (HU-RSS-011); el ML calcula solo bajo el mínimo de términos (HU-SENT-002-v5) y el entrenamiento adelanta el barrido (HU-SENT-006-v3). |
| Archify | 2026-11-29 | Decisión de la PO: el diagrama se genera con la skill Archify (tt-a1i/archify, licencia Apache-2.0) en `docs/UML/archify/diagrama-componentes.svg` (imagen) y `.html` (interactivo), a partir de `diagrama-componentes.json`. El Mermaid queda como versión de texto. |
