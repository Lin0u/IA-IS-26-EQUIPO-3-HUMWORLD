# Plan de Pruebas — Sprint 2 (Motor de sentimiento y diccionario)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** Motor de análisis de sentimiento (EPIC-SENT)
**Alcance:** HU-SENT-001-v3, HU-SENT-002-v4, HU-SENT-003, HU-SENT-004,
HU-SENT-005-v2, HU-SENT-007-v4, HU-SENT-008 y HU-SENT-009
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Suite completa del worktree actual aprobada; downgrade Alembic sigue bloqueado por un fallo reproducible en MySQL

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

### Ejecución inicial nativa en Windows — 2026-11-28 (nota de entorno)

**Entorno ejecutado**

- Python: 3.11.9
- Pytest: 8.3.3
- pytest-cov: 5.0.0
- pytest-asyncio: 0.24.0
- respx: 0.21.1
- Entorno virtual: `.venv`
- Comando: suite backend indicada en la sección 7

**Resultado observado en Windows (bloqueado por el entorno; no es el resultado
final del sprint)**

- 156 pruebas recopiladas.
- 116 aprobadas.
- 11 fallidas.
- 29 con error.
- Cobertura obtenida: 67,98 %.
- La ejecución quedó incompleta y no sirve para declarar fallidas las pruebas
  funcionales: los modelos spaCy requeridos no pudieron cargarse.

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

**Nota de entorno**

El bloqueo corresponde a la política de carga de DLL de spaCy en este Windows;
no es un defecto del sistema. La CI de PR #37 pasó en Ubuntu/Python 3.11 para
el commit publicado entonces. La verificación del worktree actual se detalla
abajo y es la que determina el estado local actual.

### Migraciones Alembic — Docker aislado — 2026-11-28 (UTC-03)

Los registros del contenedor están fechados 2026-11-29 en UTC.

- En una base MySQL nueva, `alembic current` confirmó `c4d9e7a1b2f5 (head)`.
- `alembic downgrade base` falló en la revisión `e5a1c7d3f9b2`: MySQL 8
  devolvió el error 1553 al intentar retirar
  `ix_noticia_termino_termino_id`, todavía requerido por una clave foránea.
  La operación está en
  [e5a1c7d3f9b2_create_noticia_termino.py](../../alembic/versions/e5a1c7d3f9b2_create_noticia_termino.py).
- Tras el fallo, `alembic upgrade head` completó desde la revisión donde se
  detuvo y volvió a dejar la base en `c4d9e7a1b2f5 (head)`.
- Resultado: instalación/upgrade aprobados; downgrade completo **no aprobado**.
  La prueba usó exclusivamente el proyecto y volumen QA aislados.

### Resultado de ejecución final — contenedor Linux aislado — 2026-11-28 (UTC-03)

- Se ejecutó la suite backend completa del worktree actual con Python 3.11.18
  en la imagen QA que incluye spaCy y sus modelos. El código se montó en modo
  solo lectura y el contenedor usó `--network none`, aislado de la base QA.
- Resultado: 393 aprobadas, 0 fallidas; cobertura total 94,24 % (umbral: 80 %).
- Se verificaron los casos de redondeo de mapa y sentimiento a dos decimales.
- Avisos: deprecación de Starlette/AnyIO y caché de pytest no escribible por
  el montaje de solo lectura. No afectaron las pruebas.
- **Resultado: aprobado.**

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

## 6. Matriz HU–Gherkin–prueba

Se contrastaron las historias vigentes con `docs/Backlog/HU-SENT-motor-sentimiento.md`.
Las historias deprecadas no se tratan como criterios activos.

| Historia / escenario Gherkin | Pruebas que lo verifican |
|---|---|
| HU-SENT-001-v3 — CRUD y contrato del diccionario | `test_dictionary.py::test_api_crud_completo_y_respuestas_contractuales`, `test_api_rechaza_duplicados_compuestos_y_permite_idioma_distinto`, `test_openapi_documenta_las_seis_operaciones_del_diccionario` |
| HU-SENT-001-v3 — filtro por idioma, rango, filtros combinados, inválidos y rango invertido | `test_dictionary.py::test_listado_filtra_por_idioma`, `test_listado_filtra_por_rango_de_valor`, `test_listado_combina_busqueda_idioma_y_valor`, `test_listado_rechaza_filtros_invalidos`, `test_listado_rechaza_rango_invertido` |
| HU-SENT-002-v4 — modelo local activo, versión y ausencia de llamadas externas | `test_sentimiento.py::test_modelo_ml_disponible_se_usa`, `test_modelo_ml.py::test_el_entrenamiento_no_usa_servicios_externos`, `test_noticia_calculada_con_ml_guarda_la_version_del_modelo` |
| HU-SENT-002-v4 — modelo ausente/incompatible, fallo y timeout con fallback | `test_sentimiento.py::test_sin_modelo_activo_usa_diccionario`, `test_modelo_activo_de_gemini_es_incompatible_y_se_usa_diccionario`, `test_fallo_del_modelo_activa_diccionario`, `test_timeout_del_modelo_activa_diccionario` |
| HU-SENT-002-v4 — aislamiento de fallo, barrido pendiente/límite y recálculo tras cambio de diccionario | `test_sentimiento.py::test_fallo_en_una_noticia_no_afecta_a_las_demas`, `test_barrido_procesa_solo_pendientes`, `test_barrido_respeta_el_limite`, `test_alta_de_termino_recalcula_noticias_de_diccionario`, `test_edicion_de_termino_recalcula`, `test_baja_de_termino_recalcula` |
| HU-SENT-002-v4 — timeout ML en la ruta HTTP de captura | `test_captura_manual.py::test_timeout_ml_en_captura_http_responde_con_fallback_sin_bloquear_router` |
| HU-SENT-003 — persistencia, precisión, neutral evaluado y ausencia de términos | `test_polarizacion_y_analisis.py::test_persiste_humor_y_polarizacion`, `test_un_termino_polarizacion_cero`, `test_sin_terminos_ambos_nulos` |
| HU-SENT-004 — agregado global, filtros regionales, timeline, fechas y vacío | `test_sentiment.py::test_global_sin_parametros`, `test_filtro_por_continente_sin_tilde`, `test_filtro_por_pais`, `test_timeline_incluye_todos_los_dias_del_rango`, `test_filtro_sin_datos_responde_200_con_null`, `test_desde_posterior_a_hasta_responde_400`, `test_rango_demasiado_largo_responde_400`, `test_fecha_con_formato_invalido_responde_400` |
| HU-SENT-004 — redondeo de agregados en la respuesta API | `test_sentiment.py::test_agregados_y_timeline_redondean_a_dos_decimales_en_la_respuesta_api`, `test_dashboards.py::test_mapa_redondea_promedios_a_dos_decimales_en_la_respuesta_api` |
| HU-SENT-005-v2 — análisis con términos, idioma, sin coincidencias, validación y no persistencia | `test_polarizacion_y_analisis.py::test_analisis_de_texto`, `test_analisis_usa_ambos_idiomas`, `test_texto_sin_terminos`, `test_analisis_no_persiste_noticias`, `test_texto_vacio_o_invalido_responde_400` |
| HU-SENT-007-v4 — lematización, idioma, coincidencia y mínimo configurable | `test_lematizacion.py::test_verbo_conjugado_coincide_con_su_infinitivo`, `test_idioma_ya_informado_no_se_vuelve_a_detectar`, `test_singular_y_plural_del_diccionario_cuentan_una_vez`; `test_sentimiento.py::test_plural_coincide_por_lema_y_cuenta_una_vez`, `test_idioma_desconocido_usa_ambos_diccionarios`; `test_relevancia_noticias.py::test_con_menos_terminos_que_el_minimo_queda_sin_humor_pero_guarda_coincidencias`, `test_con_el_minimo_de_terminos_se_calcula_el_promedio`, `test_el_minimo_no_aplica_al_modelo_de_ml`, `test_minimo_invalido_responde_400` |
| HU-SENT-008 — coincidencias únicas, idioma, reproceso y nube | `test_nube_palabras.py::test_registra_una_coincidencia_por_termino`, `test_respeta_el_idioma_de_la_noticia`, `test_reproceso_no_duplica_y_actualiza`, `test_con_modelo_ml_tambien_registra_coincidencias`, `test_nube_filtrada_por_continente_y_pais`, `test_nube_vacia_responde_200` |
| HU-SENT-009 — exclusión, CRUD, estadísticas y exclusión de la nube | `test_relevancia_noticias.py::test_titulo_con_palabra_de_exclusion_no_se_evalua`, `test_la_exclusion_aplica_tambien_con_el_modelo_de_ml`, `test_listar_y_crear_palabras_de_exclusion`, `test_palabra_duplicada_responde_409`, `test_palabra_invalida_responde_400`, `test_estadisticas_de_noticias`, `test_las_noticias_sin_humor_no_cuentan_en_la_nube` |

### Pendiente bloqueado por defecto conocido

- [x] Repetir `alembic downgrade base` después de corregir el error MySQL 1553
  de la revisión `e5a1c7d3f9b2`. La instalación y el upgrade a `head` sí están
  verificados; el downgrade fallido permanece registrado como bug abierto.
  **Revalidado el 2026-11-29 (PO, PR #39):** con la corrección de los downgrade de `e5a1c7d3f9b2` y `b7d41e2a9c3f` (que tenía el mismo problema), el ciclo `upgrade head` → `downgrade base` → `upgrade head` termina sin errores en MariaDB 10.11.

## 7. Ejecución

```powershell
cd src
pytest tests/test_dictionary.py tests/test_lematizacion.py `
  tests/test_sentimiento.py tests/test_polarizacion_y_analisis.py `
  tests/test_sentiment.py tests/test_relevancia_noticias.py `
  tests/test_nube_palabras.py --cov=app --cov-fail-under=80
```

## 8. Criterios de aceptación del sprint

- Todas las historias vigentes tienen pruebas automatizadas trazables; la suite
  completa del worktree actual pasó.
- No se realizan llamadas externas.
- Cobertura backend global ≥80 %.
- Códigos y cuerpos coinciden con los contratos OpenAPI.
- No se exponen trazas internas.
- Matriz HU–Gherkin–prueba revisada por QA; el downgrade sigue abierto como bug.
