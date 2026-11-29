# Plan de Pruebas — Sprint 5 (Estabilización y cierre QA)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** Sistema integrado HumWorld
**Alcance:** HU-RSS-006-v2, HU-RSS-007, HU-RSS-008, HU-RSS-009-v2,
regresión EPIC-SENT, EPIC-DASH y EPIC-ADMIN
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Regresión actual aprobada; permanecen abiertos mapa, parada API y downgrade Alembic

## 1. Objetivo

Validar el sistema completo desde captura hasta visualización, incluyendo
resiliencia RSS, persistencia, trabajos internos, Docker, CI y flujos
administrativos.

## 2. Alcance

| Área | Validación |
|---|---|
| Captura automática | Scheduler, feeds activos, deduplicación y resiliencia |
| Captura manual | Fuente individual, lote y selección de fuentes |
| Configuración | Periodicidad configurable y persistida |
| Seed RSS | Carga inicial idempotente |
| Sentimiento | Barrido, persistencia y fallback |
| Dashboards | Datos agregados y frontend integrado |
| Administración | Configuración, purgado y modelo |
| Infraestructura | MySQL, Alembic, Docker y healthcheck |

## 3. Estrategia

1. Ejecutar suites unitarias y de API.
2. Ejecutar suites frontend y lint.
3. Levantar MySQL + API con Docker Compose.
4. Ejecutar seeds y realizar captura controlada.
5. Reprocesar el barrido de humor.
6. Ejecutar smoke tests de dashboards, noticias y administración.
7. Ejecutar regresión completa y casos E2E manuales.
8. Ejecutar prueba de carga acotada con fuentes mockeadas.
9. Revisar CI, cobertura y SonarQube.

No se realizan llamadas reales a feeds en pruebas automatizadas. Las pruebas
manuales del entorno Docker pueden usar feeds aprobados por el equipo.

## 4. Evidencia actual

| Área | Archivos principales |
|---|---|
| Captura automática | `test_captura_automatica.py` |
| Captura manual | `test_captura_manual.py` |
| Configuración | `test_configuracion_periodicidad.py` |
| Seed | `test_seed.py`, `test_seed_diccionario.py` |
| Sentimiento | Suite EPIC-SENT completa |
| Dashboards | Suite EPIC-DASH completa |
| Purgado | `test_purgado.py` |
| ML | `test_modelo_ml.py` |
| Health | `test_health.py`, `test_cors.py` |

### Ejecución inicial nativa en Windows — 2026-11-28 (nota de entorno)

**Suite backend completa**

- Python: 3.11.9.
- Comando: `pytest --cov=app --cov=scripts --cov-fail-under=80`.
- Pruebas recopiladas: 390.
- Resultado: 275 aprobadas, 15 fallidas, 100 con error.
- Cobertura: 85,74 %.
- Cobertura: cumple el umbral, aunque el resultado funcional no está verde.

**Diagnóstico observado (no representa el resultado final)**

- El bloqueante principal sigue siendo `es_core_news_sm`/`en_core_web_sm`:
  las DLL de spaCy no pueden cargarse por una directiva de Control de
  aplicaciones en Windows y generan `ModelosNoDisponiblesError`.
- Las pruebas de API que dependen del arranque completo quedan con error
  durante setup.
- Este resultado corresponde al entorno Windows. La ejecución posterior del job
  `test` en Ubuntu/CI pasó la suite completa con el umbral de cobertura
  configurado; no se reprodujeron allí las fallas ni errores observados localmente.

La regresión final del worktree actual, ejecutada en un contenedor Linux aislado,
se registra en «Continuación del checklist QA» y es la que determina el estado
actual del sprint.

**Suite frontend completa — ejecución local, 2026-11-28**

- Node.js 22.23.4; `npm run lint`: aprobado.
- Resultado: 13 archivos y 132 pruebas aprobadas.
- Cobertura: sentencias 97,65 %, ramas 93,81 %, funciones 96,38 %,
  líneas 97,97 %.

### Verificación posterior en CI — PR #37 — 2026-11-28

- `test`: aprobado en Ubuntu/Python 3.11; ejecutó la suite backend completa
  con cobertura exigida ≥80 %.
- `test-frontend`: aprobado; el workflow ejecuta lint y cobertura.
- `sonarqube` y SonarCloud Quality Gate: aprobados.
- `build-and-deploy`: aprobado; construyó la imagen Docker.
- La vista de checks confirma éxito, pero no expone aquí el conteo exacto ni el
  porcentaje final de cobertura del job backend.
- Estos resultados corresponden al último commit publicado; los cambios
  locales posteriores aún no han pasado por CI.

### Integración con Docker — ejecución local, 2026-11-28

- `docker compose up -d --build`: imagen construida; API y MySQL iniciaron.
  MySQL quedó `healthy`; se crearon volúmenes nuevos de prueba, sin volúmenes
  previos que preservar ni eliminación de datos.
- Al detener el stack, API terminó con código 137 incluso usando
  `docker compose stop --timeout 30`; Docker reportó `OOM=false`. MySQL terminó
  con código 0. La parada forzada de API queda como hallazgo; revisar el
  apagado del proceso antes de considerar validado el cierre del stack.
- Los contenedores quedaron detenidos; no se ejecutó `down` ni se borraron los
  volúmenes `equipo3-humworld_db_data` y `equipo3-humworld_modelos_ml`.
- Suite backend dentro de la imagen: 390/390 pruebas aprobadas, cobertura
  94,28 % (sobre el mínimo de 80 %), Python 3.11.18. Quedó una advertencia de
  deprecación de Starlette/AnyIO; no hubo fallas.
- Alembic alcanzó `c4d9e7a1b2f5 (head)`. `GET /api/v1/health` respondió HTTP
  200 con spaCy `es=ok` y `en=ok`.
- Seeds RSS: 11 canales y 20 fuentes. Seed del diccionario: 3.798 términos.
  Segunda ejecución: 0 nuevos canales/fuentes y 0 nuevos términos (3.798 ya
  existentes), verificando idempotencia. No se cargó el léxico propuesto,
  cuyos valores siguen pendientes de revisión del equipo.
- Smoke tests HTTP 200: `/health`, `/channels`, `/sources`, `/dictionary`,
  `/dashboards/map`, `/dashboards/word-cloud` y `/news/statistics`. Canales y
  fuentes respetaron la respuesta paginada; totales 11 y 20.
- Desde Administración se capturó manualmente una FuenteRSS aprobada (El
  Tiempo, economía): POST de captura HTTP 201 y 10 noticias nuevas. Estadística
  posterior: 10 totales, 1 con humor, 5 sin términos, 4 bajo el mínimo, 0
  excluidas y 0 pendientes.

### E2E manual frontend–API real

- Con Vite en `localhost:5173` y API/MySQL reales, el navegador cargó los
  canales/fuentes sembrados, lanzó la captura y mostró la noticia, la nube de
  palabras, la explicación del cálculo y el mapa. Tras recargar, el mapa mostró
  1 noticia evaluada en América y humor global `+1.0`.
- **Hallazgo:** al volver al mapa desde Administración inmediatamente después
  de capturar, la vista conservó su estado previo vacío; una recarga completa
  sí mostró los datos nuevos. Registrar como defecto y repetir este flujo tras
  corregir/decidir el comportamiento de actualización.

### Ejecución adicional en Docker aislado — 2026-11-28 (UTC-03)

Los registros del contenedor están fechados 2026-11-29 en UTC.

- Se verificó el flujo de entrenamiento local TF-IDF + Ridge desde el panel
  con 1.000 noticias sintéticas cuyos valores se calcularon con el diccionario
  real. La versión activa, métricas, archivo `.joblib`, versionado y probador
  quedaron comprobados; no se persistió una noticia al probar texto. El detalle
  está en el [plan del Sprint 4](./plan-de-pruebas-sprint-4.md).
- El smoke test posterior de mapa, evolución, filtros de Noticias, estado vacío
  de Nube y responsive está detallado en el
  [plan del Sprint 3](./plan-de-pruebas-sprint-3.md). La Nube vacía corresponde
  a que este fixture no tenía coincidencias persistidas; no se registra como
  defecto de producto.
- El intento de downgrade Alembic desde `head` falló en MySQL 8 al retirar un
  índice requerido por una clave foránea; el upgrade posterior volvió a
  `c4d9e7a1b2f5 (head)`. El detalle está en el
  [plan del Sprint 2](./plan-de-pruebas-sprint-2.md).
- Al detener el proyecto QA aislado, `docker compose stop --timeout 5` volvió
  a terminar la API con código 137 y MySQL con código 0. Se desactivó el
  reinicio automático solo para ese contenedor de prueba; no se modificó el
  `docker-compose.yml` ni se tocaron los volúmenes del proyecto anterior.
- En una comprobación operativa posterior, el contenedor `equipo3-humworld-api-1`
  apareció reiniciándose con la base detenida. Se desactivó su política de
  reinicio en tiempo de ejecución y quedó detenido; no se modificó el archivo
  `docker-compose.yml` ni se alteraron los volúmenes existentes.
- Al terminar el smoke test manual, se detuvieron los contenedores QA
  `humworld-qa-api-manual` (código 137) y `humworld-qa-s2-s4-db-1` (código 0),
  y se cerró Vite. Los volúmenes se conservaron; no se ejecutó `down` ni se
  eliminaron datos.
- La API y MySQL de esta ejecución usaron un proyecto y volúmenes QA nuevos,
  separados de los volúmenes de pruebas existentes.

### Carga simulada de captura RSS

Ejecutada en un proceso aislado del contenedor API: SQLite en memoria, todas las
respuestas HTTP mockeadas, análisis de sentimiento omitido. No mide carga sobre
MySQL ni el flujo completo de producción.

| Fuentes | Éxito / fallo (80/20) | Duración | Máximo HTTP simultáneo | Intentos por fallo |
|---:|---:|---:|---:|---:|
| 10 | 8 / 2 | 3,75 s | 10 | 4 |
| 50 | 40 / 10 | 4,24 s | 10 | 4 |
| 100 | 80 / 20 | 8,11 s | 10 | 4 |

En las tres escalas cada resultado quedó aislado, se guardó una noticia por
fuente exitosa y los fallos agotaron los 3 reintentos configurados (4 intentos
totales), sin reintentos infinitos. Pico RSS del proceso: 92.832 KiB al final
del caso de 100 fuentes. No existe un harness persistente para repetir esta
simulación; fue un ensayo puntual.

### Resultado de ejecución final y continuación del checklist QA — 2026-11-28 (UTC-03)

- El API QA `humworld-qa-api-manual` en `127.0.0.1:8002`, MySQL QA
  `humworld-qa-s2-s4-db-1` y Vite en `127.0.0.1:5176` respondieron. Health API
  y página Vite devolvieron HTTP 200; MySQL estaba `healthy`.
- La regresión del worktree actual se ejecutó en un contenedor temporal aislado
  y sin red: **393/393 pruebas backend aprobadas, cobertura 94,24 %**.
- Frontend: `npm run lint` aprobado; 132/132 pruebas aprobadas; cobertura
  97,65 % en sentencias, 93,81 % en ramas, 96,38 % en funciones y 97,97 % en
  líneas. `npm run build` aprobado; el bundle JS resultante fue de 588,95 kB.
- La revisión manual de estados, filtros, foco/teclado, responsive y valores
  consumidos de API quedó registrada en el
  [plan del Sprint 3](./plan-de-pruebas-sprint-3.md). El flujo real de modelo
  activo hasta el barrido está en el [plan del Sprint 4](./plan-de-pruebas-sprint-4.md).
- `git diff --check` se ejecutó después de registrar la evidencia y no reportó
  errores de whitespace.
- Tras la confirmación final de la usuaria se cerró el entorno QA: Vite se
  detuvo por su PID verificado; MySQL salió con código 0; la API quedó detenida
  con código 137 y `OOM=false`, reproduciendo el bug conocido. No se ejecutó
  `docker compose down` y no se tocaron los volúmenes.

**Estado del sprint**

La última regresión local del worktree quedó verde en backend (393 pruebas,
94,24 %) y frontend (132 pruebas; cobertura indicada arriba), con lint y build
aprobados. CI de PR #37 sigue validando solo el commit publicado. Docker,
migraciones, seeds, healthcheck, captura, ML y E2E manuales se verificaron en
sus respectivos planes. La carga sigue siendo una simulación puntual sobre
SQLite/mock HTTP. Sprint 5 conserva tres bugs conocidos: mapa obsoleto tras
captura, API con salida 137 y downgrade Alembic con error 1553. Los cambios
locales todavía no han pasado por CI; el entorno QA quedó cerrado después de
la verificación final, sin eliminar los volúmenes.

### Revalidaciones bloqueadas por bugs conocidos

- [ ] Repetir captura → volver al mapa sin recargar, después de corregir el
  refresco obsoleto.
  **Corregido el 2026-11-29 (PR #39):** el mapa vuelve a pedir los datos al regresar a la vista (prueba automática en `App.test.jsx`). Falta repetir el E2E manual para cerrar el punto.
- [x] Repetir parada controlada de la API y verificar salida limpia, después
  de corregir el código 137.
  **Revalidado el 2026-11-29 (PO, PR #39):** con `exec uvicorn` en el `Dockerfile`, `docker compose stop api` con la API ya iniciada termina en 0,7 s con `Exited (0)` y los logs muestran el apagado completo ("Finished server process [1]"). Detenerla durante el primer segundo de arranque (migraciones) todavía puede dar 137; queda como caso límite documentado.
- [x] Repetir `alembic downgrade base` y `upgrade head` en MySQL aislado,
  después de corregir el error 1553.
  **Revalidado el 2026-11-29 (PO, PR #39):** con la corrección de los downgrade de `e5a1c7d3f9b2` y `b7d41e2a9c3f` (que tenía el mismo problema), el ciclo `upgrade head` → `downgrade base` → `upgrade head` termina sin errores en MariaDB 10.11.

## 5. Casos de regresión integral

### Captura y resiliencia

| Caso | Resultado esperado |
|---|---|
| Feed válido | Noticias creadas y deduplicadas por canal |
| Duplicado | No crea fila adicional |
| Feed lento | Timeout controlado |
| HTTP 429/500 | Retry acotado con backoff |
| Feed malformado | Error sin detener otras fuentes |
| Circuito abierto | Omite llamadas hasta la espera |
| Semiabierto | Permite una prueba controlada |
| Captura manual abierta | Permite prueba forzada según HU-RSS-008 |
| Captura individual | 201 o error 404/409/422 conforme contrato |
| Captura masiva | Devuelve resultado por fuente |

### Seed

| Caso | Resultado esperado |
|---|---|
| Primera ejecución | Crea canales y fuentes aprobados |
| Segunda ejecución | No duplica ni modifica datos existentes |
| Cobertura continental | América, Europa, Asia, África y Oceanía |
| Sin datos aprobados | No sustituir feeds por URLs no verificadas |

### Flujo de punta a punta

| Caso | Resultado esperado |
|---|---|
| Seed → captura → humor | Las noticias quedan persistidas y evaluadas |
| Captura → barrido | Las pendientes reciben método y valor |
| Humor → mapa | Agregados coinciden con datos publicados |
| Humor → nube | Coincidencias disponibles y filtrables |
| Humor → listado | Noticias ordenadas y explicación visible |
| Purgado → regresión | Noticias y coincidencias desaparecen |
| Modelo activo → nuevas noticias | Usa ML y registra la versión |
| Modelo fallido → nuevas noticias | Cae al diccionario |

## 6. Pruebas no funcionales

| Tipo | Validación |
|---|---|
| Cobertura backend | `pytest --cov-fail-under=80` |
| Cobertura frontend | `npm run coverage` con umbral 80 % |
| CI | Test, lint, SonarQube y build pasan |
| SonarQube | Sin issues críticos; confirmar en dashboard |
| Docker | API y MySQL arrancan y las migraciones finalizan |
| Healthcheck | API informa estado y modelos spaCy disponibles |
| Resiliencia | Fallo de una fuente no detiene el lote |
| Carga | 10, 50 y 100 fuentes mockeadas con límites acotados |
| Seguridad | Sin credenciales ni `.env` en cambios/versionado |

## 7. Ejecución

```powershell
cd src
pytest --cov=app --cov=scripts --cov-fail-under=80

cd ..\frontend
npm run lint
npm run coverage

cd ..
docker compose up -d --build
docker compose exec api python -m scripts.seed
docker compose exec api python -m scripts.seed_diccionario
docker compose ps
docker compose logs api
```

Detener servicios al finalizar; no usar `down -v` ni limpiar volúmenes.

## 8. Prueba de carga propuesta

- 10 fuentes mockeadas: expectativa de finalización y aislamiento.
- 50 fuentes mockeadas: medir duración y memoria.
- 100 fuentes mockeadas: verificar semáforo y ausencia de colapsos.
- Mezcla 80 % exitosa y 20 % fallida.
- Objetivo: no reintentos infinitos, no bloqueo y resultados por fuente.
- Registrar resultado, duración, errores y recursos observados.

## 9. Criterios de aceptación del sprint

- Suite backend y frontend completa en verde.
- Cobertura ≥80 %.
- Migraciones aplicadas desde una instalación limpia.
- Flujos E2E documentados y sin datos reales ocultos.
- Prueba de carga registrada.
- SonarQube sin issues críticos.
- Docker build exitoso.
- Ningún defecto crítico o bloqueante abierto.
- Evidencia y defectos registrados fuera de la rama QA.
