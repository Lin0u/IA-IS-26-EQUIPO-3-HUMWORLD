# Modelo de Clases / Entidad-Relación — HumWorld (sistema completo)

**Proyecto:** HumWorld — Equipo 3
**Origen:** PDF de especificaciones, sección 4.7.3.b ("Documentación UML de diseño → Modelo Entidad/Relación o diagrama de clases").
**Alcance:** modelo de datos completo del sistema, cubriendo las cuatro épicas (EPIC-RSS, EPIC-SENT, EPIC-DASH, EPIC-ADMIN). Decisiones de modelado en `ADR-002` (composición CanalNoticias→FuenteRSS), `ADR-003` (algoritmo de sentimiento) y `ADR-007` (modelo de ML local; reemplaza parte de ADR-004).
**Formato elegido:** diagrama de clases UML (el PDF ofrece E/R y clases como equivalentes); permite expresar directamente composición y agregación, que `ADR-002` exige modelar.
**Estado:** refleja el código implementado en `src/app/models/` y las migraciones de `alembic/versions/`.

> **Nota de organización (2026-10-29):** este diagrama consolida en un solo modelo las entidades de todas las épicas. Antes, el modelo estaba repartido entre `diagrama-clases.md` (EPIC-RSS) y `diagrama-clases-sentimiento.md` (EPIC-SENT). La separación por épica no estaba documentada como decisión del equipo en ningún ADR ni steering; se unifica aquí porque el modelo de datos es transversal (p. ej. `Noticia` nace en EPIC-RSS y la extiende EPIC-SENT; `Configuracion` es de EPIC-ADMIN pero la usa el cron de EPIC-RSS).

## Diagrama

![Diagrama de clases de HumWorld (Archify)](archify/diagrama-clases.svg)

**Versión interactiva:** [`archify/diagrama-clases.html`](archify/diagrama-clases.html). Ábrela en el navegador: permite acercar, cambiar a tema oscuro, ver la explicación de cada elemento y, en clases y componentes, saltar al código fuente de GitHub.

<details>
<summary>Versión en Mermaid (texto, se conserva para revisar cambios en los PR)</summary>

```mermaid
classDiagram
    class CanalNoticias {
        +int id
        +string nombre
        +string continente
        +string pais
        +string descripcion
    }

    class FuenteRSS {
        +int id
        +int canal_id
        +string url
        +string categoria_iptc
        +bool activo
        +datetime fecha_ultima_captura_exitosa
        +EstadoCircuitBreaker estado_circuit_breaker
        +int fallos_consecutivos
        +datetime circuito_abierto_desde
    }

    class Noticia {
        +int id
        +int fuente_rss_id
        +string identificador_item_rss
        +string titulo
        +Text contenido
        +string enlace_original
        +datetime fecha_publicacion
        +datetime fecha_registro
        +string idioma_detectado
        +string categoria_iptc
        +float valor_humor
        +string metodo_calculo
        +int cantidad_terminos_evaluados
        +float polarizacion_terminos
        +int modelo_sentimiento_id
        +string motivo_exclusion
    }

    class TerminoDiccionario {
        +int id
        +string palabra
        +string idioma
        +int valor
    }

    class CoincidenciaTermino {
        +int noticia_id
        +int termino_id
    }

    class ModeloSentimiento {
        +int id
        +string version
        +string ruta_archivo
        +string modelo_embeddings_usado
        +float mae_evaluacion
        +int cantidad_noticias
        +float mae_referencia
        +datetime fecha_entrenamiento
        +bool activo
    }

    class PalabraExclusion {
        +int id
        +string palabra
    }

    class Configuracion {
        +string clave
        +int valor
    }

    class EjecucionCaptura {
        +int id
        +string origen
        +datetime fecha_inicio
        +datetime fecha_fin
        +int fuentes_consultadas
        +int fuentes_con_error
        +int noticias_nuevas
    }

    class EstadoCircuitBreaker {
        <<enumeration>>
        CERRADO
        ABIERTO
        SEMI_ABIERTO
    }

    CanalNoticias "1" *-- "0..*" FuenteRSS : composición
    FuenteRSS "1" *-- "0..*" Noticia : composición (HU-RSS-005-v2)
    FuenteRSS --> EstadoCircuitBreaker : usa
    Noticia "1" *-- "0..*" CoincidenciaTermino : composición
    TerminoDiccionario "1" <-- "0..*" CoincidenciaTermino : referencia
    ModeloSentimiento "0..1" o-- "0..*" Noticia : calculó (agregación)
```

</details>

## Entidades por épica

- **EPIC-RSS:** `CanalNoticias`, `FuenteRSS` (con el enum `EstadoCircuitBreaker`), `Noticia` (campos base de captura) y `EjecucionCaptura` (historial de capturas, HU-RSS-011; entidad independiente, sin relaciones persistidas).
- **EPIC-SENT:** extensión de `Noticia` (`valor_humor`, `metodo_calculo`, `cantidad_terminos_evaluados`, `polarizacion_terminos`, `modelo_sentimiento_id`), `TerminoDiccionario`, `CoincidenciaTermino` (tabla `noticia_termino`) y `ModeloSentimiento`.
- **EPIC-ADMIN:** `Configuracion` (parámetros clave-valor: periodicidad del cron y caducidad de noticias).
- **EPIC-DASH:** no introduce entidades propias; consume agregaciones sobre `Noticia`, `CanalNoticias` y `CoincidenciaTermino`.

## Justificación de las relaciones (ver ADR-002, ADR-003, ADR-007)

- **`CanalNoticias` ◆── `FuenteRSS` (Composición):** una `FuenteRSS` no tiene existencia independiente de su `CanalNoticias`. Coherente con la sección 8 del proyecto (usa este par como caso de referencia de composición) y con el código (`app/models/canal.py`, `cascade="all, delete-orphan"`).
- **`FuenteRSS` ◆── `Noticia` (Composición, desde HU-RSS-005-v2):** hasta el 2026-11-29 era agregación, porque eliminar una fuente solo la desactivaba y sus noticias seguían existiendo. Con HU-RSS-005-v2 (decisión de la PO, checklist de validación punto 5), eliminar una fuente borra todas sus noticias, así que el ciclo de vida de la `Noticia` depende por completo de su fuente. La cascada se aplica en el repositorio (`FuenteRSSRepository.eliminar_logicamente`), no con `cascade` del ORM, porque la fila de la fuente se conserva con `activo=false` para auditoría. Desactivar con `PATCH` (HU-RSS-004) es solo una pausa y no borra noticias. Esto cierra el punto abierto de `ADR-002` ("Negativas y deuda aceptada").
- **`Noticia` ◆── `CoincidenciaTermino` (Composición, HU-SENT-008):** una coincidencia no tiene sentido sin su noticia; al eliminarse la noticia (purgado) se eliminan sus coincidencias (`ON DELETE CASCADE`, migración `e5a1c7d3f9b2`).
- **`TerminoDiccionario` ──< `CoincidenciaTermino` (Referencia, HU-SENT-008):** al eliminarse un término, sus coincidencias se borran en cascada. La tabla de unión `noticia_termino` (clave compuesta `noticia_id`+`termino_id`) alimenta la nube de palabras (HU-DASH-003-v2, `GET /api/v1/dashboards/word-cloud`): registra qué términos coincidieron en cada noticia sin reprocesar el texto en cada lectura.
- **`ModeloSentimiento` ──o `Noticia` (Agregación):** una `Noticia` calculada con un modelo referencia su versión (`modelo_sentimiento_id`, nullable, `ON DELETE SET NULL`), pero ambos tienen ciclos de vida independientes: la noticia conserva su `valor_humor` aunque el modelo desaparezca, y un modelo recién entrenado puede existir con cero noticias.
- **`estado_circuit_breaker`** es un atributo de `FuenteRSS`, no una entidad propia; modela el Circuit Breaker por fuente (regla de resiliencia de `docs/architecture.md`, sección 9). Lo acompañan `fallos_consecutivos` (contador que dispara la apertura al llegar al umbral) y `circuito_abierto_desde` (marca temporal para medir la espera antes del intento semiabierto), ambos agregados en la migración `c9a1f3b7e2d5` (R1).
- **Unicidad de `identificador_item_rss` en `Noticia`:** compuesta por `(fuente_rss_id, identificador_item_rss)` (migración `d4b8e1f6a2c9`), no global. La deduplicación efectiva es **por canal** y se resuelve en el servicio de captura (HU-RSS-006-v2; ver `docs/architecture.md`, sección 5).

## Notas de los campos de sentimiento en `Noticia`

- **`valor_humor`** (float, nullable): promedio de los valores de los términos únicos coincidentes (ADR-003, HU-SENT-007-v4); NULL si no hubo términos evaluables.
- **`metodo_calculo`** (`"diccionario"` | `"ml"` | NULL): NULL = la noticia aún no fue procesada; es la marca que usa el barrido de respaldo (HU-SENT-002-v4), no `valor_humor` (que también es NULL cuando hubo 0 coincidencias).
- **`cantidad_terminos_evaluados`** (int): términos únicos del diccionario que coincidieron (divisor `n` del promedio).
- **`polarizacion_terminos`** (float, nullable): desviación estándar poblacional de los valores de los términos coincidentes (HU-SENT-003, migración `a7c3e9b5d1f4`); NULL si no hubo términos, 0.0 con un solo término.
- **`modelo_sentimiento_id`** (int, nullable): versión del modelo usada cuando `metodo_calculo="ml"` (HU-SENT-006-v2, migración `d8b2f6a4c7e3`).
- **`motivo_exclusion`** (`"minimo_terminos"` | `"palabra_exclusion"` | NULL): por qué la noticia quedó sin humor aunque se evaluó (HU-SENT-007-v4, HU-SENT-009, migración `a9d3f1c7e5b2`). NULL si tiene humor o si no tiene ningún término.

**`PalabraExclusion`** (tabla `palabras_exclusion`, HU-SENT-009): palabra o frase que, si aparece completa en el título, deja la noticia fuera del cálculo de humor. Entidad independiente, sin relación persistida con `Noticia`: la regla se aplica al calcular y el resultado queda en `Noticia.motivo_exclusion`. El mínimo de términos (HU-SENT-007-v4) se guarda en `Configuracion` con la clave `minimo_terminos_humor`.

## Correspondencia con el código implementado

| Elemento del diagrama | Fichero real en el repositorio |
|---|---|
| `CanalNoticias` | `src/app/models/canal.py` |
| `FuenteRSS`, `EstadoCircuitBreaker` | `src/app/models/fuente.py` |
| `Noticia` | `src/app/models/noticia.py` |
| `TerminoDiccionario` | `src/app/models/termino_diccionario.py` |
| `CoincidenciaTermino` (`noticia_termino`) | `src/app/models/coincidencia_termino.py` |
| `PalabraExclusion` (`palabras_exclusion`) | `src/app/models/palabra_exclusion.py` |
| `EjecucionCaptura` (`ejecuciones_captura`) | `src/app/models/ejecucion_captura.py` |
| `ModeloSentimiento` | `src/app/models/modelo_sentimiento.py` |
| `Configuracion` | `src/app/models/configuracion.py` |

## Historial de revisión

| Versión | Fecha | Motivo del cambio |
|---|---|---|
| v1.0 | 2026-09-02 | Creación como modelo de EPIC-RSS (CanalNoticias, FuenteRSS, Noticia, EstadoCircuitBreaker). |
| v2.0 | 2026-10-29 | Consolidación en el modelo del sistema completo (rol Documentación): se integran las entidades de EPIC-SENT (TerminoDiccionario, CoincidenciaTermino, ModeloSentimiento y la extensión de Noticia) antes en `diagrama-clases-sentimiento.md`, y se agrega `Configuracion` (EPIC-ADMIN). Fiel al código y las migraciones. Reemplaza y absorbe a `diagrama-clases-sentimiento.md`. |
| v2.1 | 2026-11-11 | Se agrega `PalabraExclusion` (HU-SENT-009) y el atributo `Noticia.motivo_exclusion` (HU-SENT-007-v4, HU-SENT-009). |
| v2.2 | 2026-11-28 | Agrega `cantidad_noticias` y `mae_referencia` a `ModeloSentimiento` (HU-SENT-010) y sincroniza referencias activas a HU-SENT-002-v4, HU-SENT-006-v2 y HU-SENT-007-v4. |
| Archify | 2026-11-29 | Decisión de la PO: el diagrama se genera con la skill Archify (tt-a1i/archify, licencia Apache-2.0) en `docs/UML/archify/diagrama-clases.svg` (imagen) y `.html` (interactivo), a partir de `diagrama-clases.json`. El Mermaid queda como versión de texto. |
