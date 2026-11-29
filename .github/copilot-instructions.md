# Instrucciones para GitHub Copilot — HumWorld (Equipo 3, UNAB)

HumWorld captura noticias por feeds RSS, calcula su "humor" (diccionario de
términos y un modelo de ML local opcional) y lo muestra en dashboards: globo
con el humor por continente, evolución temporal, nube de palabras y listado de
noticias, con un panel de administración.

## Reglas obligatorias

- Nunca usar `docker compose down -v` ni borrar volúmenes de Docker. Tampoco
  sugerir "Clean / Purge data" ni "Reset to factory defaults" de Docker
  Desktop: borran la base de noticias capturadas.
- No mostrar, copiar ni registrar en logs el contenido de `.env`.
- Nunca hacer push directo a `main`: todo cambio va por pull request con revisión.
- Mensajes de commit, descripciones de PR, comentarios y documentación en español.
- No agregar líneas de atribución a herramientas de IA (por ejemplo,
  `Co-Authored-By`) en commits ni en PR.
- No añadir tecnologías, dependencias ni servicios externos sin aprobación del
  equipo y un ADR que lo justifique.
- No inventar umbrales, cifras ni alcance. Los valores nuevos van en
  `src/app/core/config.py`, marcados como `TODO(equipo): valor propuesto,
  pendiente de ratificación`.

## Antes de proponer, diseñar, implementar o revisar

1. Lee `docs/architecture.md` y los ADR vigentes en `docs/Adr/` (índice en
   `docs/Adr/README.md`).
2. Lee la historia de usuario en `docs/Backlog/` (siempre la versión vigente,
   nunca una marcada como **Deprecada**) y su contrato en `docs/Contratos/`.
3. Si hay artefactos OpenSpec del cambio en `openspec/`, síguelos
   (`proposal.md`, `spec.md`, `design.md`, `tasks.md`). Cada cambio declara
   sus historias aprobadas y su alcance; no incorporar historias no aprobadas.
4. Si la petición contradice la arquitectura, un ADR o una historia vigente,
   detente e informa antes de modificar código.

## Stack

- **Backend:** Python 3.11, FastAPI, SQLAlchemy 2.x + Alembic sobre MySQL,
  Pydantic v2, httpx async + feedparser (RSS), APScheduler (cron interno),
  spaCy (lematización es/en), scikit-learn (modelo de ML local).
- **Frontend:** React 19 + Vite, Chart.js, `d3-geo` + `topojson-client` +
  `world-atlas` para el globo (ADR-006). Pruebas con Vitest + Testing Library.
- **Infraestructura:** Docker Compose (MySQL + API; volúmenes `db_data` y
  `modelos_ml`). CI en GitHub Actions (`.github/workflows/ci.yml`): `test` y
  `test-frontend` → `sonarqube` → `build-and-deploy`, encadenados con `needs`.

## Estructura del repositorio

- `src/app/`: `core` (config), `models`, `repositories`, `routers`, `schemas`,
  `services`, `jobs` (scheduler). `src/scripts/`: seeds y herramientas.
  `src/tests/`: pytest.
- `frontend/src/`: `pantallas` (incluye `pantallas/admin`), `componentes`,
  `api` (cliente HTTP), `utilidades`.
- `alembic/versions/`: migraciones. `docs/`: `Backlog`, `Adr`, `Contratos`,
  `UML`, `Testing`. `openspec/`: propuestas y specs de cambios.

## Arquitectura obligatoria

- Separar API (routers), servicios (lógica de negocio) y repositorios (acceso a
  datos). Los routers no acceden a MySQL ni contienen SQL; los servicios no
  dependen del framework web.
- API REST bajo `/api/v1`, documentada en Swagger/OpenAPI y coherente con
  `docs/Contratos/*.yaml`: rutas con sustantivos en plural, sin verbos en la
  URL, y el verbo HTTP según la acción.
- Errores con cuerpo uniforme `{codigo, mensaje}`; 400 para validación (código
  `DATOS_INVALIDOS`) y 404 para recursos inexistentes. Nunca exponer trazas
  internas.
- Listados paginados: objeto con `items`, `pagina`, `tamanio_pagina` y `total`
  (10 por defecto, máximo 50). No introducir otro formato.
- Toda llamada a una fuente RSS externa aplica Timeout explícito, Retry acotado
  con backoff exponencial y Circuit Breaker por fuente (`docs/architecture.md`
  §9). Nunca reintentos infinitos.
- Deduplicación de noticias **por canal** (HU-RSS-006-v2): unicidad
  `(fuente_rss_id, identificador_item_rss)` en la base y exclusión por canal en
  el servicio de captura. Si falta el `guid`, se usa el enlace; los
  identificadores de más de 255 caracteres se guardan como `sha256:<hex>`.
- El cálculo de humor tras la captura corre en un hilo con su propia sesión de
  base de datos: la `Session` de SQLAlchemy no se comparte entre hilos.
- Cada cambio de esquema lleva su migración de Alembic, con `upgrade()` y
  `downgrade()`, encadenada a la última `head` (nunca dos heads).

## Cálculo del humor

- Escala de -10 a +10 por término del diccionario. El humor de una noticia es
  el **promedio simple** de sus términos únicos coincidentes, agrupados por lema
  (ADR-003).
- Una noticia necesita un mínimo configurable de términos
  (`minimo_terminos_humor`, 2 por defecto); si no lo alcanza, queda sin humor
  por diccionario.
- Si el título contiene una palabra de la lista de exclusión (lotería,
  horóscopo…), la noticia no se evalúa.
- Los términos políticos se evalúan por la **conducta** descrita (corrupción,
  censura, autoritarismo…), nunca por el actor ni la ideología: no se agregan
  partidos, políticos ni etiquetas como "izquierda" o "derecha".
- Modelo de ML (ADR-007): TF-IDF + Ridge entrenados y ejecutados localmente,
  sin servicios externos ni claves. Se entrena con `POST /api/v1/trainings`
  usando solo noticias calculadas por diccionario (mínimo 1.000) y se evalúa
  con MAE contra el diccionario. Gemini y `GEMINI_API_KEY` ya no se usan.
- Toda historia que toque el cálculo debe indicar qué variante del algoritmo usa.

## Convenciones de documentación

- Historias: `HU-[MÓDULO]-[NÚMERO]`, con criterios Gherkin cuantitativos y
  Definition of Done. ADR: `ADR-NNN`, correlativos.
- Al modificar una historia publicada: la original se conserva marcada como
  **Deprecada** con su ID intacto, se crea una nueva con sufijo `-vN` y se
  registra el cambio en la tabla de control de versiones del documento.
- No borrar ni sustituir registros históricos de ADR ni historias deprecadas.
- Las decisiones de la Product Owner se registran como "Decisión de la PO del
  AAAA-MM-DD".
- Las estimaciones son orientativas y se validan con Planning Poker.

## Frontend

- Reutilizar los tokens de `frontend/src/index.css` (colores, tipografías,
  radios, sombras) en vez de valores sueltos.
- Accesibilidad: roles y etiquetas ARIA, foco visible y textos en español claro.
- Formatear con Prettier **solo los archivos modificados** en la tarea:
  `npx prettier --write <archivos> --print-width 120 --no-semi --single-quote --end-of-line auto`.

## Calidad

- Pruebas para cada historia y escenario Gherkin. Las pruebas unitarias aíslan
  los servicios externos (feeds RSS) con mocks (`respx`); nunca llaman a la red.
- Cobertura ≥ 80 % en backend y frontend, verificada en GitHub Actions.
  SonarQube sin issues críticos ni deuda técnica sin justificar.
- Backend: `cd src && pytest --cov=app --cov=scripts --cov-fail-under=80`
  (igual que el CI). En Windows, si spaCy queda bloqueado por el sistema,
  ejecutar dentro del contenedor:
  `docker compose run --rm -e COVERAGE_FILE=/tmp/.coverage api python -m pytest -q -p no:cacheprovider --cov=app --cov=scripts --cov-fail-under=80`.
- Frontend: `cd frontend && npm run lint && npm run coverage`.

## Comandos útiles

```bash
docker compose up -d --build                                   # MySQL + API (aplica migraciones)
docker compose exec api python -m scripts.seed                  # canales y fuentes iniciales
docker compose exec api python -m scripts.seed_diccionario      # diccionario base
cd frontend && npm ci && npm run dev                           # frontend en http://localhost:5173
```
