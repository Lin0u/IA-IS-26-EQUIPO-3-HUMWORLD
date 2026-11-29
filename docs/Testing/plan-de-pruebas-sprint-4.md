# Plan de Pruebas — Sprint 4 (Administración y modelo ML)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** EPIC-ADMIN y EPIC-SENT ML
**Alcance:** HU-ADMIN-001-v2, HU-ADMIN-002, HU-ADMIN-003,
HU-ADMIN-004, HU-SENT-006-v2 y HU-SENT-010
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Suites aprobadas; entrenamiento, barrido con modelo activo y estados visuales del modelo verificados; queda revalidar el downgrade cuando se corrija el bug conocido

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

**Ejecución inicial nativa en Windows (bloqueada por spaCy; nota de entorno)**

- Python: 3.11.9.
- Archivos ejecutados: `test_purgado.py`, `test_modelo_ml.py`,
  `test_configuracion_periodicidad.py` y `test_relevancia_noticias.py`.
- Resultado: 81 pruebas aprobadas, 0 fallidas y 4 con error.
- Cobertura de la ejecución dirigida: 63,61 %.
- Este intento no representa el resultado funcional del sprint: cuatro errores
  de setup se debieron al bloqueo de carga de modelos spaCy en Windows.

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

**Resultado final de la suite — contenedor Linux aislado**

- Backend: 393/393 aprobadas; cobertura global 94,24 %.
- Frontend: 132/132 aprobadas; `npm run lint` y `npm run build` aprobados.
- El bloqueo de spaCy de Windows se conserva como nota de entorno y no como
  defecto de producto.

**Estado del sprint**

Purgado, modelo ML local, exclusiones y la regresión completa están aprobados
en la ejecución local Linux aislada; la CI de PR #37 también pasó para el commit
publicado en ese momento. Los cuatro errores del intento Windows corresponden
al bloqueo de DLL de spaCy, no a defectos del sistema. El downgrade Alembic
sigue pendiente únicamente por el bug MySQL descrito en Sprint 2.

### Entrenamiento ML desde el panel — Docker aislado — 2026-11-28 (UTC-03)

Los registros del contenedor están fechados 2026-11-29 en UTC.

- Proyecto Compose y volumen MySQL exclusivos para QA; se sembraron 11
  canales, 20 fuentes RSS y 3.798 términos. No se descargaron feeds.
- Con 0 noticias elegibles, `POST /trainings` respondió 409
  `DATOS_INSUFICIENTES` y `GET /trainings/active` respondió 404
  `MODELO_NO_ACTIVO`.
- Se generaron 1.000 noticias sintéticas en inglés y sus valores se calcularon
  con el servicio real de diccionario. El panel entrenó TF-IDF + Ridge local:
  1.000 noticias, representación `tfidf-1-2`, MAE 0,009 frente a 5,251 de la
  referencia de adivinar la media.
- El probador del panel evaluó texto negativo como -5,3 por diccionario y -4,8
  por ML. El total de noticias permaneció en 1.000: la predicción no persistió
  una noticia.
- Tras entrenar una segunda versión, la anterior quedó inactiva, la nueva
  quedó activa y solo hubo un modelo activo; ambos archivos `.joblib` existían.
- Con 999 noticias elegibles, `POST /trainings` respondió 409 y conservó la
  versión activa anterior.

Los datos son sintéticos y repetitivos: validan el flujo, las métricas y la
persistencia, no la calidad del modelo con noticias representativas o
etiquetadas por personas. No se usó Gemini ni otro servicio ML externo.

La suite automatizada que pasó ya cubre preservación del modelo activo con
datos insuficientes, versionado, fallback para representación incompatible,
archivo ilegible y timeout del servicio. No hace falta duplicar esas pruebas
como pendientes manuales. La auditoría de configuración no encontró claves ni
dependencias Gemini activas; solo quedan referencias históricas/comentarios y
casos de compatibilidad en pruebas.

### Barrido real con modelo activo y panel — 2026-11-28 (UTC-03)

- En la base QA aislada, con un modelo TF-IDF activo, se insertó una sola
  `Noticia` sintética pendiente y se ejecutó el callback real del job
  `_ejecutar_barrido_humor`.
- La lectura posterior, desde una sesión independiente, confirmó
  `metodo_calculo=ml`, `modelo_sentimiento_id=2` (modelo activo) y cero noticias
  pendientes. El valor predicho fue 3,52337. La noticia temporal se eliminó
  después de verificar el resultado; no se llamó a ningún feed externo.
- La ruta HTTP de captura con timeout ML y fallback está cubierta por
  `test_timeout_ml_en_captura_http_responde_con_fallback_sin_bloquear_router`.
  La regresión completa del worktree pasó 393/393 pruebas.
- En el navegador se comprobó el estado de modelo activo y, con un 404
  `MODELO_NO_ACTIVO` simulado, el mensaje de que aún no hay modelo y el fallback
  al diccionario. La vista del modelo activo volvió a cargarse desde la API
  real. Administración también presentó el error de Fuentes RSS ante un 500
  simulado sin alterar la base.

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

## 6. Checklist de verificaciones complementarias

- [x] Entrenamiento desde el panel hasta el barrido real de noticia pendiente
  con el modelo activo.
- [x] Timeout y fallback ML comprobados desde TestClient a través de la ruta
  HTTP de captura.
- [x] Estados visuales de modelo sin versión activa y con versión activa
  comprobados; error de Fuentes RSS simulado y mensaje visible.
- [x] Repetir el downgrade Alembic después de corregir el error MySQL 1553
  documentado en el plan del Sprint 2.
  **Revalidado el 2026-11-29 (PO, PR #39):** con la corrección de los downgrade de `e5a1c7d3f9b2` y `b7d41e2a9c3f` (que tenía el mismo problema), el ciclo `upgrade head` → `downgrade base` → `upgrade head` termina sin errores en MariaDB 10.11.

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
