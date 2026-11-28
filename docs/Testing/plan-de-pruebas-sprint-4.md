# Plan de Pruebas — Sprint 4 (Administración y modelo ML)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** EPIC-ADMIN y EPIC-SENT ML
**Alcance:** HU-ADMIN-001-v2, HU-ADMIN-002, HU-ADMIN-003,
HU-ADMIN-004, HU-SENT-006-v2 y HU-SENT-010
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Ejecución parcial; configuración bloqueada por spaCy en Windows

## 1. Objetivo

Verificar el ciclo de vida administrativo: configuración, purgado, panel
unificado y entrenamiento/versionado del modelo TF-IDF + Ridge local.

## 2. Alcance

| Historia | Validación principal |
|---|---|
| HU-ADMIN-001-v2 | Configuración configurable y validada |
| HU-ADMIN-002 | Purgado automático por caducidad |
| HU-ADMIN-003 | Purgado manual bajo demanda |
| HU-ADMIN-004 | Panel unificado y operaciones administrativas |
| HU-SENT-006-v2 | Entrenamiento, métricas y versionado local |
| HU-SENT-010 | Modelo activo y probador de texto |

## 3. Estrategia

- Entrenamiento real con un dataset pequeño determinista.
- No usar Gemini, respx ni servicios externos para pruebas ML.
- SQLite en memoria para persistencia y migraciones.
- Verificar activación, desactivación y fallback.
- Mockear el scheduler únicamente para comprobar registro y disparo.
- Mantener la separación API, servicios y repositorios.

## 4. Evidencia actual

| Archivo | Cobertura principal |
|---|---|
| `src/tests/test_purgado.py` | Configuración, purgado y scheduler |
| `src/tests/test_modelo_ml.py` | Entrenamiento, MAE, versionado y fallback |
| `src/tests/test_configuracion_periodicidad.py` | Periodicidad del cron |
| `frontend/src/pantallas/Administracion.test.jsx` | Panel completo |
| `frontend/src/api/cliente.test.js` | Operaciones administrativas del cliente |

### Resultado de ejecución — 2026-11-28

**Backend**

- Python: 3.11.9.
- Archivos ejecutados: `test_purgado.py`, `test_modelo_ml.py`,
  `test_configuracion_periodicidad.py` y `test_relevancia_noticias.py`.
- Resultado: 81 pruebas aprobadas, 0 fallidas y 4 con error.
- Cobertura de la ejecución dirigida: 63,61 %.
- Resultado global: no aprobado por ejecución dirigida y por el bloqueante
  del modelo de spaCy.

Los cuatro errores corresponden a pruebas de configuración API y aparecen
durante el setup porque `en_core_web_sm` no puede cargar su módulo
`morphology`; el entorno Windows bloquea el archivo con una directiva de
Control de aplicaciones.

**Frontend**

- La suite completa del frontend, ejecutada como parte del Sprint 3, quedó
  verde con 132/132 pruebas.
- Incluye los casos de administración y modelo ML de
  `Administracion.test.jsx` y `cliente.test.js`.
- Cobertura: sentencias 97,65 %, ramas 93,81 %, funciones 96,38 %,
  líneas 97,97 %.

**Estado del sprint**

Purgado, modelo ML local y exclusiones están ejecutados con resultados
mayoritariamente verdes. Las pruebas de configuración requieren reejecución
cuando los modelos spaCy sean cargables en el entorno.

## 5. Casos de prueba

### Configuración y purgado

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Consultar y actualizar configuración válida | 200 y persistencia |
| Negativo | Caducidad o mínimo fuera de rango | 400 sin cambio |
| Automático | Job elimina solo noticias caducadas | No elimina recientes |
| Automático | Sin noticias caducadas | Sin error |
| Manual | Fecha válida | Resumen de eliminadas |
| Manual | Sin fecha | Usa caducidad configurada |
| Manual | Fecha futura o mal formada | 400 |
| Integridad | Borrado manual/automático | Borra coincidencias asociadas |

### Modelo ML

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Entrenamiento con datos suficientes | 201, versión activa y métricas |
| Negativo | Menos de 1000 noticias válidas | 409 y modelo previo intacto |
| Integridad | Nuevas versiones | Desactiva solo la versión anterior |
| Integridad | Fallo al registrar | Borra archivo y conserva activo |
| Persistencia | MAE y MAE de referencia | Valores coherentes y trazables |
| Compatibilidad | Modelo antiguo incompatible | Retorna a diccionario |
| Archivo | `.joblib` ilegible | Retorna a diccionario |
| Predicción | Predicción fuera de rango | Se limita a -10/+10 |
| Predicción | Falla o timeout | Retorna al diccionario |
| Probador | Texto válido | Resultado sin persistencia |

### Panel administrativo

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Navegación | Cambiar entre pestañas | Carga solo los datos correspondientes |
| Fuentes | Crear, desactivar, capturar y paginar | Resultado visible |
| Diccionario | Crear, editar, filtrar y eliminar | Confirmaciones y errores |
| Parámetros | Guardar mínimo/caducidad | Validación y aviso de recálculo |
| Exclusiones | Agregar/eliminar palabra | Actualiza cobertura |
| Purgado | Confirmar o cancelar | No purga si se cancela |
| Modelo | Entrenar y consultar activo | Métricas y estado visibles |
| Modelo | Datos insuficientes o 404 | Mensaje claro |

## 6. Pruebas adicionales necesarias

- Migración Alembic desde el head vigente y downgrade seguro.
- Entrenamiento de punta a punta desde el panel hasta el barrido posterior.
- Prueba de que el probador nunca crea noticias.
- Prueba de fallback al cambiar el modelo activo por una versión incompatible.
- Prueba de timeout local sin bloquear el router.
- Prueba visual de los estados vacío, error y éxito.
- Auditoría de variables de entorno obsoletas de Gemini.

## 7. Ejecución

```powershell
cd src
pytest tests/test_purgado.py tests/test_modelo_ml.py `
  tests/test_configuracion_periodicidad.py tests/test_relevancia_noticias.py `
  --cov=app --cov-fail-under=80

cd ..\frontend
npm run lint
npm run coverage
```

## 8. Criterios de aceptación del sprint

- Configuración y purgado cubren casos positivos y negativos.
- Entrenamiento ML es local y determinista.
- No existen dependencias activas de Gemini.
- Archivo, registro y activación mantienen la integridad del modelo previo.
- Panel completo cubierto por Vitest.
- Cobertura backend/frontend ≥80 %.
- Migraciones Alembic aplicadas sin dos heads.
