# Instrucciones de desarrollo para HumWorld — sistema completo

Antes de proponer, diseñar, implementar o revisar:
1. Lee docs/architecture.md.
2. Lee los ADR vigentes relacionados con la tarea (ADR-001 a ADR-007).
3. Lee los artefactos OpenSpec del cambio.
4. Comprueba que la petición no contradice la arquitectura ni los ADR vigentes.
5. Si existe una contradicción, detente e informa antes de modificar código.

## Arquitectura obligatoria
- Python 3.11+, FastAPI, SQLAlchemy 2.x + Alembic sobre MySQL, Pydantic v2.
- httpx async + feedparser para RSS; APScheduler para los jobs internos.
- spaCy para lematización/detección de idioma; scikit-learn + joblib para ML local TF-IDF + Ridge.
- Frontend React + Vite, Chart.js y globo D3 (`d3-geo`, `world-atlas`, `topojson-client`); pruebas con Vitest + Testing Library.
- Separar API (routers), Servicios (lógica de negocio) y Repositorios
  (acceso a datos).
- Los routers no acceden a MySQL ni contienen SQL.
- Los servicios no dependen del framework web.
- Toda llamada a una fuente RSS externa aplica Timeout explícito, Retry
  acotado con backoff exponencial y Circuit Breaker por fuente (ADR-002).
  Nunca reintentos infinitos.
- El modelo ML es local y no llama a Gemini ni a otro servicio externo;
  mantener timeout de predicción y fallback al diccionario.
- No borrar ni sustituir registros históricos de ADR o historias deprecadas.
- Los listados paginados (GET /channels, GET /sources) devuelven un
  objeto con `items`, `pagina`, `tamanio_pagina` y `total` (tamaño de
  página por defecto 10, máximo 50) — convención acordada por el equipo
  el 2026-08-30. No introducir un formato de paginación distinto sin
  aprobación del equipo.
- No añadir tecnologías sin aprobación humana.

## Terminología
- Las entidades se denominan CanalNoticias y FuenteRSS (no "canal"/
  "fuente" genéricos en el código).
- El actor de las historias administrativas se denomina "administrador
  del sistema".

## Desarrollo con OpenSpec
- No implementar sin especificación revisada.
- Seguir proposal.md, spec.md, design.md y tasks.md.
- El repositorio implementa EPIC-RSS, EPIC-SENT, EPIC-DASH y EPIC-ADMIN.
- Cada cambio debe especificar sus historias aprobadas y su alcance; no asumir
  que se limita a Sprint 1 ni incorporar historias no aprobadas.
- No añadir funcionalidades fuera del alcance aprobado.
- No cambiar la especificación sin informar al equipo.
- Marcar tareas solo después de verificarlas.

## Calidad
- Generar pruebas para cada historia (mocks para llamadas HTTP externas)
  y ejecutar pytest.
- Cobertura de pruebas ≥80%, verificada en GitHub Actions.
- Utilizar códigos HTTP coherentes con
  los contratos OpenAPI vigentes de `docs/Contratos/`.
- No exponer trazas internas al usuario.
- SonarQube sin issues críticos.