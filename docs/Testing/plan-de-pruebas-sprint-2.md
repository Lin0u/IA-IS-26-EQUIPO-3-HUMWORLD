# Plan de Pruebas — Sprint 2 (Motor de sentimiento y diccionario)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** Motor de análisis de sentimiento (EPIC-SENT)
**Alcance:** HU-SENT-001-v3, HU-SENT-002-v4, HU-SENT-003, HU-SENT-004,
HU-SENT-005-v2, HU-SENT-007-v4, HU-SENT-008 y HU-SENT-009
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Ejecución parcial; bloqueada por el entorno local de Windows

## 1. Objetivo

Verificar el cálculo de humor, su persistencia y todas las reglas que afectan
el resultado: diccionario, lematización, idiomas, umbral mínimo, exclusiones,
polarización y agregados por región y tiempo.

## 2. Alcance

### Dentro de alcance

| Historia | Validación principal |
|---|---|
| HU-SENT-001-v3 | CRUD, paginación y filtros del diccionario |
| HU-SENT-002-v4 | Fallback, barrido y cálculo híbrido diccionario/ML |
| HU-SENT-003 | Persistencia de humor, método y polarización |
| HU-SENT-004 | Humor global, continental, por país y timeline |
| HU-SENT-005-v2 | Análisis de texto arbitrario sin persistencia |
| HU-SENT-007-v4 | Mínimo configurable y fallback determinista |
| HU-SENT-008 | Coincidencias término–noticia |
| HU-SENT-009 | Lista editable de palabras excluidas |

### Fuera de alcance

- Entrenamiento y activación completos del modelo: Sprint 4.
- Presentación visual: Sprint 3.
- Purgado y panel administrativo: Sprint 4.
- Captura RSS residual y prueba integral del sistema: Sprint 5.

## 3. Estrategia

- Backend con `TestClient`, SQLite en memoria y `dependency_overrides`.
- Servicios y repositorios probados sin FastAPI cuando el comportamiento sea
  unitario.
- Datos deterministas; sin llamadas HTTP externas ni modelos Gemini.
- Mockear el servicio ML únicamente en pruebas de fallback e integración.
- Verificar además persistencia real en SQLite y migraciones mediante
  downgrade/upgrade.
- Mantener comentarios con el identificador HU y el nombre del escenario
  Gherkin correspondiente.

## 4. Evidencia actual

| Archivo | Cobertura principal |
|---|---|
| `src/tests/test_dictionary.py` | CRUD, paginación, filtros y contrato |
| `src/tests/test_lematizacion.py` | Detección de idioma y comparación por lema |
| `src/tests/test_sentimiento.py` | Promedio, mínimo, fallback, barrido y recálculo |
| `src/tests/test_polarizacion_y_analisis.py` | Polarización y texto arbitrario |
| `src/tests/test_sentiment.py` | Agregados y rangos temporales |
| `src/tests/test_relevancia_noticias.py` | Mínimo, exclusión y cobertura |
| `src/tests/test_nube_palabras.py` | Coincidencias y persistencia |

### Resultado de ejecución — 2026-11-28

**Entorno ejecutado**

- Python: 3.11.9
- Pytest: 8.3.3
- pytest-cov: 5.0.0
- pytest-asyncio: 0.24.0
- respx: 0.21.1
- Entorno virtual: `.venv`
- Comando: suite backend indicada en la sección 7

**Resultado**

- 156 pruebas recopiladas.
- 116 aprobadas.
- 11 fallidas.
- 29 con error.
- Cobertura obtenida: 67,98 %.
- Resultado global: no aprobado.

**Diagnóstico principal**

Los modelos `es_core_news_sm` y `en_core_web_sm` no cargan en Windows:
la excepción reporta `Una directiva de Control de aplicaciones bloqueó
este archivo` al importar el módulo `morphology` de spaCy. El arranque del
servicio devuelve `ModelosNoDisponiblesError` y impide que las pruebas de API
abran el cliente cuando el modelo requerido no está disponible.

La causa observada afecta al entorno local y no demuestra por sí sola fallos
de negocio en las 11 pruebas de lematización/sentimiento ni en los 29 errores
de la API. Deben reejecutarse en un entorno Windows con permisos que permitan
cargar las DLL de los modelos, o en el entorno CI/Linux previsto por el
pipeline.

**Archivos afectados por el bloqueante**

- Las pruebas de API del diccionario quedan con error durante el setup.
- Las pruebas de lematización fallan en formas por lema, detección de idioma
  y carga de modelos.
- Una prueba de sentimiento por lema falla por la misma indisponibilidad.

**Ajuste de estado**

No se considera cerrado el Sprint 2. La verificación del código se mantiene
como pendiente hasta obtener una ejecución completa con los modelos spaCy
disponibles y cobertura ≥80 %.

## 5. Casos de prueba

### HU-SENT-001-v3 — Diccionario

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Alta, consulta, modificación parcial/completa y baja | 201/200/204 coherentes |
| Negativo | Valor fuera de -10/+10, payload vacío o inválido | 400 |
| Negativo | Palabra/idioma duplicado | 409 |
| Paginación | `pagina=0`, tamaño mayor a 50 o parámetro no numérico | 400 |
| Filtros | Idioma, rango de valores y búsqueda combinada | Solo coincidencias |
| Integración | CRUD seguido de recálculo de noticias por diccionario | Noticias recalculadas |

### HU-SENT-002-v4 y HU-SENT-007-v4

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Término repetido | Cuenta una sola vez por lema |
| Positivo | Texto con HTML, mayúsculas o tildes | Coincidencias normalizadas |
| Positivo | Noticias con más términos que el mínimo | Humor persistido |
| Positivo | Noticias bajo el mínimo | Sin humor y motivo trazable |
| Positivo | Barrido sobre pendientes | Procesa solo `metodo_calculo IS NULL` |
| Fallback | Modelo activo falla o excede timeout | Cae al diccionario |
| Integración | Captura → cálculo → persistencia | Noticia conserva método y modelo |

### HU-SENT-003

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Humor y polarización evaluados | Valores persistidos con precisión |
| Positivo | Caso neutral | `valor_humor=0.0` |
| Positivo | Sin términos | Humor y polarización nulos |
| Negativo | Fallo de persistencia | No se oculta ni revierte el error sin trazabilidad |

### HU-SENT-004

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Global, continente, país y timeline | Promedios coherentes |
| Negativo | Fechas inválidas o rango invertido | 400 |
| Negativo | Rango excesivo | 400 |
| Vacío | Sin datos en fecha/filtros | 200 con valores nulos |

### HU-SENT-005-v2

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Texto con términos en español/inglés | Humor y términos explicativos |
| Positivo | Texto sin términos | Resultado sin humor |
| Negativo | Texto vacío o con longitud inválida | 400 |
| Persistencia | Analizar texto | No crea ni modifica noticias |

### HU-SENT-008 y HU-SENT-009

| Tipo | Caso | Resultado esperado |
|---|---|---|
| Positivo | Cada lema se registra una vez | Una coincidencia por concepto |
| Positivo | Reproceso | Actualiza sin duplicar |
| Exclusión | Título contiene palabra/frase excluyente | No se evalúa |
| Configuración | Cambio del mínimo | Recalcula solo cuando corresponde |

## 6. Pruebas adicionales necesarias

- Auditoría Gherkin: comprobar que cada escenario vigente tiene al menos una
  prueba.
- Prueba cruzada diccionario–persistencia–sentiment para un conjunto fijo.
- Prueba de idioma desconocido con ambos diccionarios.
- Prueba de fallo de una noticia que no afecta a las restantes.
- Prueba de precisión y redondeo de agregados.
- Prueba de estado sin humor distinto de humor neutral.
- Añadir matriz con versión vigente, archivo de prueba y resultado.

## 7. Ejecución

```powershell
cd src
pytest tests/test_dictionary.py tests/test_lematizacion.py `
  tests/test_sentimiento.py tests/test_polarizacion_y_analisis.py `
  tests/test_sentiment.py tests/test_relevancia_noticias.py `
  tests/test_nube_palabras.py --cov=app --cov-fail-under=80
```

## 8. Criterios de aceptación del sprint

- Todas las historias vigentes tienen prueba positiva y negativa.
- No se realizan llamadas externas.
- Cobertura backend global ≥80 %.
- Códigos y cuerpos coinciden con los contratos OpenAPI.
- No se exponen trazas internas.
- Matriz HU–Gherkin–prueba aprobada por QA.
