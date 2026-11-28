# Plan de Pruebas — Sprint 5 (Estabilización y cierre QA)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** Sistema integrado HumWorld
**Alcance:** HU-RSS-006-v2, HU-RSS-007, HU-RSS-008, HU-RSS-009-v2,
regresión EPIC-SENT, EPIC-DASH y EPIC-ADMIN
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Ejecución parcial completada; bloqueada en Docker y spaCy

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

### Resultado de ejecución — 2026-11-28

**Suite backend completa**

- Python: 3.11.9.
- Comando: `pytest --cov=app --cov=scripts --cov-fail-under=80`.
- Pruebas recopiladas: 390.
- Resultado: 275 aprobadas, 15 fallidas, 100 con error.
- Cobertura: 85,74 %.
- Cobertura: cumple el umbral, aunque el resultado funcional no está verde.

**Diagnóstico observado**

- El bloqueante principal sigue siendo `es_core_news_sm`/`en_core_web_sm`:
  las DLL de spaCy no pueden cargarse por una directiva de Control de
  aplicaciones en Windows y generan `ModelosNoDisponiblesError`.
- Las pruebas de API que dependen del arranque completo quedan con error
  durante setup.
- Las fallas observadas deben separarse entre bloqueo de entorno, defectos
  reales y pruebas auxiliares; no deben considerarse aprobadas sin ejecutar
  el diagnóstico completo en Linux/CI.

**Suite frontend completa**

- Resultado: 13 archivos y 132 pruebas aprobadas.
- Cobertura: sentencias 97,65 %, ramas 93,81 %, funciones 96,38 %,
  líneas 97,97 %.

**Infraestructura no ejecutada**

- Docker no está disponible en el entorno actual; no se pudo ejecutar
  `docker compose up -d --build`, seeds, healthcheck ni smoke test.
- No se ejecutaron pruebas E2E frontend–API real ni carga con Docker.

**Estado del sprint**

No cerrado. Requiere reejecución del backend completo en Linux/CI con los
modelos spaCy cargables, Docker disponible y cobertura ≥80 % en el pipeline,
además de E2E, carga y revisión de SonarQube.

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
