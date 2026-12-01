# ADR-002: Arquitectura del módulo de Captura RSS (composición Canal–Fuente, captura programada y resiliencia)

- Estado: Aceptado (ratificado por el equipo el 2026-08-19)
- Fecha: 2026-08-19
- Responsables: Equipo 3 (HumWorld)
- Relacionado con: PDF de especificaciones, secciones 4.2.1, 4.2.3, 4.2.4 y 4.3.2; instrucciones del proyecto, secciones 8 y 13; ADR-001
- Versión del documento: v2.0 (ver la tabla de control de versiones al final)

## Contexto

El módulo de Captura RSS (PDF §4.2.1, §4.2.3 y §4.2.4) debe:

1. Dar de alta, consultar, modificar y eliminar **canales de noticias** (medios) y **fuentes RSS** dentro de cada canal.
2. Recorrer de forma automática y periódica todas las fuentes activas y guardar las noticias nuevas.
3. Permitir la actualización manual de una fuente o de un conjunto de fuentes.
4. Guardar cada noticia con la fecha y hora de registro.
5. Disponer de una carga inicial de fuentes por continente.

Restricciones reales que condicionan la decisión:

- **Sin web scraping** (PDF §4.2.1): solo RSS/Atom estándar, sin extraer HTML fuera del feed.
- **Las fuentes son de terceros e inestables:** pueden caerse, responder lento, cambiar de formato o devolver errores. Están fuera del control del equipo.
- **MySQL como motor relacional** (instrucciones, sección 8), lo que define el diseño de `CanalNoticias`, `FuenteRSS` y `Noticia`.
- **Composición exigida:** las instrucciones (sección 8) piden modelar `CanalNoticias` → `FuenteRSS` como composición, porque una fuente no tiene sentido sin su canal.
- **Cobertura ≥ 80 % con dependencias externas simuladas:** ninguna prueba unitaria puede llamar a un feed real.
- **Plazo académico fijo:** el Sprint 1 se dedica a la captura y el almacenamiento (PDF §8.1), por lo que la arquitectura debe ser simple de implementar, sin sobreingeniería.
- **Stack decidido en ADR-001:** Python, FastAPI, SQLAlchemy, `httpx` asíncrono y `feedparser`.

## Decisión

### 1. Modelo de datos y relaciones UML

```
CanalNoticias (1) ◆──── (0..N) FuenteRSS (1) ◆──── (0..N) Noticia
                composición                    composición (desde HU-RSS-005-v2)
```

- **`CanalNoticias`** (medio): `id`, `nombre` (único), `continente`, `pais` (opcional), `descripcion` (opcional). El continente y el país se guardan una sola vez por canal.
- **`FuenteRSS`**: `id`, `canal_id` (FK), `url`, `categoria_iptc` (primer nivel de IPTC Media Topics), `activo`, `fecha_ultima_captura_exitosa`, `estado_circuit_breaker`, `fallos_consecutivos`, `circuito_abierto_desde`.
- **`Noticia`**: `id`, `fuente_rss_id` (FK), `identificador_item_rss`, `titulo`, `contenido`, `enlace_original`, `fecha_publicacion` (del feed), `fecha_registro` (momento de la captura, PDF §4.2.4), `idioma_detectado`, `categoria_iptc` (heredada de la fuente) y los campos de humor que agrega EPIC-SENT.

**`CanalNoticias` ◆── `FuenteRSS` (composición).** Una fuente no existe sin su canal. Normalizar el canal evita repetir y desalinear su continente y su país en cada fuente, y deja lista la agregación por continente y país de los dashboards.

**`FuenteRSS` ◆── `Noticia` (composición desde el 2026-11-29).** La versión original de este ADR la modelaba como agregación y dejaba abierta la política de borrado. La PO la resolvió con HU-RSS-005-v2: `DELETE /sources/{id}` da de baja la fuente (`activo = false`, visible con `?activo=false` para auditoría) y **borra sus noticias** y sus coincidencias término–noticia. Desactivar con `PATCH` (HU-RSS-004) solo pausa la captura y conserva las noticias. La cascada se hace en el repositorio, no en el ORM, porque la fila de la fuente se conserva.

**Deduplicación por canal (HU-RSS-006-v2).** Una noticia es duplicada si su canal ya tiene otra con el mismo identificador (`guid`, o el enlace si falta). Varias fuentes de un mismo medio pueden publicar el mismo ítem, y se guarda una sola vez. La base garantiza la unicidad de `(fuente_rss_id, identificador_item_rss)`; la regla por canal la aplica el servicio de captura.

### 2. Captura programada y manual

- **Scheduler interno** (`APScheduler`, `AsyncIOScheduler`) en lugar del cron del sistema operativo. La periodicidad se guarda en `/config` (HU-RSS-007) y se reprograma en caliente, sin reiniciar el contenedor.
- El job recorre las fuentes con `activo = true` en paralelo, con **concurrencia acotada** por un semáforo (`captura_concurrencia_maxima`, valor propuesto: 10), para no saturar la red ni a los medios.
- La **captura manual** (HU-RSS-008) usa el mismo procedimiento, sobre una fuente o una lista de fuentes.
- Cada ejecución, automática o manual, queda registrada en `ejecuciones_captura` (HU-RSS-011): origen, inicio, fin, fuentes consultadas, fuentes con error y noticias nuevas.
- El mismo scheduler ejecuta el barrido de humor (HU-SENT-002-v5) y el purgado (HU-ADMIN-002). No se agrega una cola de mensajes (ver Alternativa B).

### 3. Patrones de resiliencia (sección 13 de las instrucciones)

Las fuentes RSS son el único servicio externo del sistema. Se evalúan los 4 patrones:

| Patrón | ¿Aplica? | Decisión y valor vigente (`src/app/core/config.py`) |
|---|---|---|
| **Timeout explícito** | **Sí, en toda llamada** | Sin timeout, una fuente que no responde bloquearía la captura. Timeout de conexión de 5 s y de lectura de 10 s (valores propuestos). |
| **Retry con backoff exponencial acotado** | **Sí, solo para errores transitorios** | Un error de red o un 502/503 puntual no debe marcar la fuente como caída. Hasta 3 reintentos con espera de 0,5 s, 1 s y 2 s (tope de 5 s). Un feed inválido falla de inmediato, sin reintentos. Nunca reintentos infinitos. |
| **Circuit Breaker por fuente** | **Sí** | Una fuente caída de forma sostenida gastaría todos sus reintentos en cada vuelta del cron. Tras 5 fallos consecutivos la fuente pasa a ABIERTO y se omite durante 60 minutos; después se hace un único intento de prueba (SEMI_ABIERTO): si funciona, vuelve a CERRADO; si falla, vuelve a ABIERTO. La captura manual hace ese intento de prueba aunque la espera siga vigente (decisión de la PO del 2026-11-20). |
| **Bulkhead** | **Parcial** | El semáforo de concurrencia aísla las fuentes lentas del resto sin pools separados por fuente. Si una fuente lenta llegara a degradar la API, habría que mover la captura a un proceso aparte, en una nueva versión de este ADR. |

Los patrones viven en la capa de servicio (`captura_service.py`), no en los routers, y los usan por igual el cron y la captura manual. El fallo de una fuente nunca detiene la captura de las demás.

**Espera del Circuit Breaker en minutos.** La versión original medía la espera en "N ejecuciones del cron". Se implementó en minutos (`circuit_breaker_espera_minutos`) para que no dependa de la periodicidad configurada; la alternativa queda anotada.

### 4. Separación de capas

- **API:** routers FastAPI (`/channels`, `/sources`, `/sources/{id}/captures`, `/captures`), solo validación con Pydantic y delegación.
- **Lógica de negocio:** servicio de captura (recorrido, resiliencia, deduplicación), independiente del framework web.
- **Datos:** modelos SQLAlchemy y repositorios sobre MySQL.

## Alternativas consideradas

### Alternativa A — Cron del sistema operativo con un script aparte

Desacopla la captura de la API y aísla sus fallos. Pero la periodicidad editable en caliente (HU-RSS-007) obligaría a reescribir el crontab del contenedor en tiempo de ejecución, una operación poco idiomática y con permisos delicados en Docker. **Descartada** en favor de `APScheduler`, que lee la periodicidad de la base de datos.

### Alternativa B — Cola de mensajes (Celery con Redis o RabbitMQ)

Escala horizontalmente y aísla mejor la API del trabajo en segundo plano. Pero agrega un broker que el stack del proyecto no contempla y complica el despliegue con Docker Compose, sin que el volumen de fuentes de un prototipo lo justifique. **Descartada.** El módulo de sentimiento llegó a la misma conclusión para su barrido y reutiliza el scheduler interno.

### Alternativa C — Solo Retry, sin Circuit Breaker

Más simple, pero una fuente caída de forma sostenida consumiría todos sus reintentos en cada vuelta del cron, alargando la captura sin necesidad. **Descartada.**

### Alternativa D — "Canal" como texto libre dentro de `FuenteRSS`

Así lo simplificaba la planificación entregada en P3: una sola alta y menos pruebas. Pero repite y desalinea el nombre, el continente y el país del medio en cada fuente, rompe la agregación regional de los dashboards, no corresponde a las dos altas que describe el PDF (§4.2.1) y pierde el ejemplo de composición que piden las instrucciones. **Descartada.** El costo de modelar el canal aparte es bajo.

### Alternativa E — `FuenteRSS` ── `Noticia` como agregación (conservar las noticias al eliminar una fuente)

Era la decisión original: las noticias alimentan series históricas de humor. Se reemplazó el 2026-11-29 porque el checklist de validación funcional (punto 5) exige que las noticias de una fuente eliminada se borren. El caso "dejar de capturar sin perder historia" queda cubierto por **Desactivar**.

## Consecuencias

### Positivas

- El fallo de una o varias fuentes no afecta la disponibilidad de la API ni la captura del resto (criterio de HU-RSS-006-v2).
- La periodicidad se ajusta en caliente, sin reiniciar el contenedor (HU-RSS-007).
- La resiliencia está en un solo lugar y la comparten la captura automática y la manual.
- El canal normalizado deja lista la agregación por continente y país de los dashboards y la consulta de canales de HU-RSS-010.
- El historial de ejecuciones (HU-RSS-011) deja evidencia de que la captura automática corre.

### Negativas y deuda aceptada

- `estado_circuit_breaker` es un campo mutable de `FuenteRSS`: una captura manual simultánea con el cron sobre la misma fuente podría pisar su estado. No se implementó un bloqueo; el riesgo se acepta por el volumen bajo del prototipo.
- Los valores de timeout, reintentos, concurrencia, umbral y espera del Circuit Breaker son **propuestos** y configurables, pendientes de ratificación del equipo.
- Exponer `/channels` además de `/sources` suma superficie de API y de pruebas.
- **Eliminar un canal no está implementado:** los canales solo se crean y se consultan. Si se agrega, lo coherente con la composición es que borre en cascada sus fuentes y las noticias de esas fuentes (checklist de verificación técnica, punto 16).
- Las fuentes eliminadas se conservan como inactivas. El seed identifica las fuentes por URL, así que no vuelve a crear ni reactiva una fuente eliminada; para recuperarla se reactiva desde el panel.

## Historias de usuario relacionadas

HU-RSS-001, HU-RSS-002, HU-RSS-003-v2, HU-RSS-004, HU-RSS-005-v2, HU-RSS-006-v2, HU-RSS-007, HU-RSS-008, HU-RSS-009-v2, HU-RSS-010, HU-RSS-011; HU-SENT-002-v5 (reutiliza el scheduler interno para el barrido de humor).

## Trazabilidad y sincronización

Modelos `src/app/models/canal.py`, `fuente.py`, `noticia.py` y `ejecucion_captura.py`; `src/app/services/captura_service.py`; `src/app/jobs/scheduler.py`; `contrato-canales-fuentes-rss.openapi.yaml` (v1.10.0); `docs/architecture.md` §5 y §9; `docs/UML/diagrama-clases.md`.

## Tabla de control de versiones

| Versión | Fecha | Motivo del cambio |
|---|---|---|
| v1.0 | 2026-08-19 | Creación y aceptación. Composición `CanalNoticias` → `FuenteRSS`; Alternativa B (canal como texto) descartada. |
| v2.0 | 2026-11-30 | Revisión de los ADR. El archivo solo registraba la composición, pero `config.py`, `architecture.md` §9 y el diagrama de componentes citan ADR-002 por la captura programada y la resiliencia. Se reincorpora esa parte del ADR original de arquitectura de Captura RSS (scheduler interno, concurrencia acotada, Timeout, Retry acotado, Circuit Breaker y Bulkhead, con sus alternativas), con los valores vigentes del código. Se registran las decisiones posteriores: `FuenteRSS` ◆── `Noticia` como composición (HU-RSS-005-v2), deduplicación por canal (HU-RSS-006-v2), espera del Circuit Breaker en minutos y captura manual forzada (HU-RSS-008) e historial de ejecuciones (HU-RSS-011). Sigue pendiente la eliminación de canales. |
