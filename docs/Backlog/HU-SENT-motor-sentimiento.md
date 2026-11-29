# Historias de Usuario — Módulo Motor de Análisis de Sentimiento (EPIC-SENT, Sprint 2)
 
**Proyecto:** HumWorld — Equipo 3
**Origen:** PDF de especificaciones (`0 PROYECTO_FINAL_HUMWORLD 260714.pdf`), secciones 4.2.2 (Diccionario de palabras evaluables), 4.2.4 (Procesado de la información), 10.2 (Endpoints mínimos obligatorios: `/dictionary`, `/sentiment`) y 10.4 (Posible algoritmo para cálculo del humor). Algoritmo de agregación decidido y justificado en `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`, conforme a la sección 11 de las instrucciones del proyecto.
**Estado general:** Propuesto — historias generadas a partir de los títulos ya oficializados en la hoja "Backlog" de `HumWorld_Anexo_I_Planificacion_actualizado.xlsx` (entregable P3) y de la estimación en puntos ya realizada en Planning Poker (P3, `Anexo-I-Planificacion-entregado-P3.md`, Sprint 2 = 18 puntos). Pendiente de revisión crítica del equipo antes de iniciar Sprint 2.
**Versión del documento:** v1.21. Ver la Tabla de control de versiones al final del documento para el historial completo.
 
> **Nota de grounding general:** el PDF exige un algoritmo de análisis de sentimiento "basado en diccionario, LLM u otro método justificado" (Objetivos específicos, punto 2) y ofrece un algoritmo posible (§10.4) como referencia no vinculante ("Esta es solo una posible solución. Cada equipo puede determinar otra manera"). El backlog ya oficializado por el equipo eligió un enfoque **híbrido diccionario + ML** (HU-SENT-002-v4, HU-SENT-006-v2, HU-SENT-007-v4). La parte de diccionario está documentada en `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`; la decisión original de ML está en ADR-004 y su arquitectura vigente, TF-IDF + Ridge local, en `ADR-007-modelo-ml-local-tfidf.md`.
 
---
 
## HU-SENT-001 — Gestión CRUD del diccionario de términos

**Estado:** **Deprecada (2026-10-20)** — reemplazada por **HU-SENT-001-v2** (ver más abajo), que pagina el listado. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.
 
**Tipo:** Historia de Usuario
**Como** administrador del sistema,
**quiero** dar de alta, consultar, modificar y eliminar términos del diccionario de sentimiento (palabra, idioma, valor numérico),
**para** mantener actualizado el vocabulario que el sistema usa para calcular el humor de las noticias.
 
**Prioridad:** Alta
**Estimación (Planning Poker P3):** 5 puntos *(ya estimado formalmente en el Planning Poker de la Práctica P3 — ver `Anexo-I-Planificacion-entregado-P3.md`; no es un valor definitivo si el alcance cambia, debe revalidarse con el equipo)*
**Depende de contrato de API:** Sí — `GET /api/v1/dictionary`, `GET /api/v1/dictionary/{id}`, `POST /api/v1/dictionary`, `PUT /api/v1/dictionary/{id}`, `PATCH /api/v1/dictionary/{id}`, `DELETE /api/v1/dictionary/{id}` — ver `contrato-sentimiento-diccionario.openapi.yaml`, tag `dictionary`
 
### Criterios de aceptación (Gherkin)
 
```gherkin
Escenario: Alta exitosa de un término
  Dado que no existe un término con la misma palabra y el mismo idioma en el diccionario
  Cuando se envía POST a /api/v1/dictionary con palabra="guerra", idioma="es", valor=-8
  Entonces el sistema responde con código HTTP 201
  Y el término queda disponible en el diccionario con esos datos
 
Escenario: Rechazo por valor fuera de rango
  Dado que el diccionario usa una escala de -10 a +10 (instrucciones del proyecto, sección 11)
  Cuando se envía POST a /api/v1/dictionary con valor=11 o valor=-11
  Entonces el sistema responde con código HTTP 400
  Y no se crea ningún término
 
Escenario: Rechazo por término duplicado
  Dado que ya existe un término con palabra="guerra" e idioma="es"
  Cuando se envía POST a /api/v1/dictionary con la misma palabra="guerra" e idioma="es"
  Entonces el sistema responde con código HTTP 409
 
Escenario: Búsqueda de términos por palabra
  Dado que existen términos registrados
  Cuando se envía GET a /api/v1/dictionary?busqueda=guerr
  Entonces el sistema responde con código HTTP 200
  Y la lista incluye únicamente términos cuya palabra contiene "guerr"
 
Escenario: Eliminación de un término inexistente
  Cuando se envía DELETE a /api/v1/dictionary/{id} con un id que no existe
  Entonces el sistema responde con código HTTP 404
```
 
**Nota de grounding (idiomas):** el PDF (sección 3, Alcance, punto 2) exige que los idiomas soportados para el análisis sean **inglés y español** — el campo `idioma` del término es obligatorio por ese motivo, no es una adición arbitraria.
 
**Nota de grounding (escala):** el rango -10 a +10 proviene directamente de la sección 11 de las instrucciones del proyecto y coincide con el ejemplo del PDF (§10.4: "-10 palabra que indica mal humor, +10 palabra que indica muy buen humor").
 
### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto — código revisado, pruebas con mocks, cobertura ≥80%, SonarQube sin críticos, Swagger actualizado, build/deploy con `needs: [test, sonarqube]`.) Adicionalmente:
- Prueba unitaria específica de los valores límite de la escala: -10, 0, +10 aceptados; -11 y +11 rechazados con 400.
- Prueba del criterio de unicidad compuesta (palabra + idioma), no solo palabra.
---
 
## HU-SENT-001-v3 — Gestión CRUD del diccionario de términos (filtros de idioma y valor)

**Reemplaza a:** HU-SENT-001-v2 (Deprecada). **Qué cambia:** el listado `GET /api/v1/dictionary` agrega filtros opcionales de **idioma** (`es` o `en`) y de **rango de valor** (`valor_min` y `valor_max`, ambos incluidos, dentro de -10..+10), combinables con la búsqueda y la paginación. En el panel (HU-ADMIN-004), la pestaña Diccionario muestra arriba una barra de búsqueda con los selectores "Idioma" (Todos, Español, Inglés) y "Valor" (Todos, Negativos -10 a -1, Positivos +1 a +10, Muy negativos -10 a -6, Muy positivos +6 a +10), y a su derecha el botón "+ Agregar término", que abre debajo el formulario de alta con "Agregar" y "Cancelar". **Por qué:** con los ~4.100 términos del diccionario base y del léxico de noticias (`Dataset-lexico-noticias.md`), la PO no podía revisar los términos por idioma ni por valor. Además, los campos "Idioma" y "Valor" del formulario de alta se confundían con filtros del listado. Decisión de la PO del 2026-11-12.

**Tipo:** Historia de Usuario
**Como** administrador del sistema,
**quiero** filtrar el listado del diccionario por idioma y por rango de valor, además de buscar por palabra,
**para** revisar y ajustar los valores de los términos de un idioma o de una intensidad sin recorrer miles de filas.

**Origen:** PDF §4.2.2 ("operaciones CRUD para cada término con endpoints API REST e interface de usuario") y HU-SENT-001-v2.
**Prioridad:** Media
**Estimación:** S *(punto de partida, el equipo debe revalidarlo en Planning Poker)*.
**Depende de contrato de API:** Sí — `GET /api/v1/dictionary` según `contrato-sentimiento-diccionario.openapi.yaml` v1.5.0. Las otras 5 operaciones no cambian.
**Variante del algoritmo:** no calcula humor.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-SENT-001-v2. Se agregan:

```gherkin
Escenario: Filtro por idioma
  Dado los términos "guerra" (es, -8), "paz" (es, +6), "crisis" (es, -6), "war" (en, -8), "peace" (en, +6) y "good" (en, +2)
  Cuando se envía GET a /api/v1/dictionary?idioma=en
  Entonces el sistema responde con código HTTP 200
  Y total = 3 y todos los items tienen idioma "en"

Escenario: Filtro por rango de valor
  Dado los mismos términos
  Cuando se envía GET a /api/v1/dictionary?valor_max=-1
  Entonces items contiene "crisis", "guerra" y "war"
  Y con ?valor_min=6&valor_max=10 items contiene "paz" y "peace"

Escenario: Filtros combinados
  Dado los mismos términos
  Cuando se envía GET a /api/v1/dictionary?idioma=es&valor_max=-1&busqueda=gue
  Entonces items contiene solo "guerra"

Escenario: Filtros inválidos
  Cuando se envía GET a /api/v1/dictionary con idioma=fr, valor_min=-11, valor_max=11 o valor_min=abc
  Entonces el sistema responde con código HTTP 400

Escenario: Rango invertido
  Cuando se envía GET a /api/v1/dictionary?valor_min=5&valor_max=-5
  Entonces el sistema responde con código HTTP 400 y codigo "RANGO_VALOR_INVALIDO"

Escenario: Filtros en el panel
  Dado que el administrador está en la pestaña "Diccionario"
  Cuando elige "Inglés" en "Idioma" y "Negativos (-10 a -1)" en "Valor" de la barra de búsqueda
  Entonces el listado muestra solo términos en inglés con valor entre -10 y -1
  Y vuelve a la página 1

Escenario: Formulario de alta a pedido
  Dado que el administrador está en la pestaña "Diccionario"
  Entonces el formulario de alta no se muestra
  Cuando presiona "+ Agregar término"
  Entonces se abre el formulario "Nuevo término" debajo de la barra de búsqueda
  Y se cierra al presionar "Cancelar" o al crear el término
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas de los escenarios en `src/tests/test_dictionary.py`, del cliente en `frontend/src/api/cliente.test.js` y del panel en `frontend/src/pantallas/Administracion.test.jsx`.
- Documentación de los parámetros nuevos en Swagger/OpenAPI (generada por FastAPI) y en el contrato v1.5.0.

**Estado de implementación (2026-11-12):** implementada en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR.

---

## HU-SENT-001-v2 — Gestión CRUD del diccionario de términos (listado paginado)

**Estado:** **Deprecada (2026-11-12)** — reemplazada por **HU-SENT-001-v3** (ver arriba), que agrega los filtros de idioma y de rango de valor. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia de Usuario
**Como** administrador del sistema,
**quiero** dar de alta, consultar, modificar y eliminar términos del diccionario de sentimiento, recorriendo el listado por páginas,
**para** mantener el vocabulario del cálculo de humor aunque el diccionario tenga miles de términos.

**Prioridad:** Alta
**Estimación:** se mantienen los 5 puntos del Planning Poker de P3; la paginación agrega poco esfuerzo *(punto de partida, el equipo debe revalidarlo)*.
**Depende de contrato de API:** Sí — las mismas 6 operaciones de HU-SENT-001; `GET /api/v1/dictionary` cambia según `contrato-sentimiento-diccionario.openapi.yaml` v1.2.0.
**Estado:** Implementada el 2026-10-20 (rama `feature/diccionario-paginado`), pendiente de revisión en el PR.

**Qué cambia respecto de HU-SENT-001:** el contrato v1.0.0 dejaba explícito que la paginación debía agregarse como nueva versión si el volumen lo justificaba. Con la carga inicial (~3.800 términos, `Dataset-diccionario-inicial.md`) y el panel de administración (HU-ADMIN-004), lo justifica. `GET /dictionary` recibe `pagina` y `tamanio_pagina` (10 por defecto, máximo 50, la misma convención que `/channels` y `/sources`) y responde `{items, pagina, tamanio_pagina, total}`, ordenado alfabéticamente por palabra. El resto de las operaciones no cambia. Decisión de la PO del 2026-10-20.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-SENT-001; el de búsqueda se lee sobre `items`. Se agregan:

```gherkin
Escenario: Listado paginado por defecto
  Dado que existen 12 términos
  Cuando se envía GET a /api/v1/dictionary
  Entonces el sistema responde con código HTTP 200
  Y el cuerpo tiene pagina = 1, tamanio_pagina = 10, total = 12 y 10 items

Escenario: Orden alfabético y página siguiente
  Dado los términos "zeta", "alfa" y "media"
  Cuando se envía GET a /api/v1/dictionary?tamanio_pagina=2&pagina=2
  Entonces items contiene solo "zeta" y total = 3

Escenario: Búsqueda paginada
  Dado los términos "crisis", "crisol" y "paz"
  Cuando se envía GET a /api/v1/dictionary?busqueda=cris&tamanio_pagina=1
  Entonces total = 2 e items contiene solo "crisis"

Escenario: Paginación inválida
  Cuando se envía GET a /api/v1/dictionary con pagina=0, tamanio_pagina=0 o tamanio_pagina=51
  Entonces el sistema responde con código HTTP 400
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente: los consumidores del listado (el panel de HU-ADMIN-004) leen `items` y no el array directo.

---

## HU-SENT-002-v2 — Cálculo híbrido de humor (diccionario + ML)
 
**Estado:** **Deprecada (2026-10-18)** — reemplazada por **HU-SENT-002-v3** (ver más abajo), que cambia la marca de "pendiente" del barrido y agrega el recálculo tras cambios del diccionario. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema, según sección 4 de las instrucciones del proyecto)*
**Como** sistema HumWorld,
**quiero** calcular el valor de humor de cada noticia capturada usando el modelo de ML entrenado y versionado (HU-SENT-006) cuando esté disponible, o el método determinista de diccionario (HU-SENT-007) en caso contrario,
**para** asignar automáticamente un valor de sentimiento a toda noticia nueva sin intervención manual, mejorando progresivamente la precisión a medida que el modelo de ML esté disponible.
 
**Prioridad:** Alta
**Estimación (Planning Poker P3):** 5 puntos *(ya estimado en P3; dado que el alcance se detalló después con mayor profundidad, el equipo debería revalidar si 5 puntos sigue siendo representativo)*
**Depende de contrato de API:** No expone endpoint propio — es un servicio interno, disparado automáticamente tras cada captura exitosa de una noticia (ver HU-RSS-006/HU-RSS-008, `captura_service.py`).
 
**Mecanismo de disparo:** síncrono, con un timeout explícito sobre la llamada al modelo de ML y fallback automático al método de diccionario (HU-SENT-007) si se excede ese timeout — reutilizando el mismo patrón de resiliencia ya exigido como regla para las fuentes RSS en `docs/architecture.md`, sección 8 (Timeout explícito, sección 13 de las instrucciones del proyecto). Si el modelo de ML no responde a tiempo, el sistema no espera más y cae automáticamente al diccionario, que es instantáneo, garantizando que la captura nunca queda bloqueada esperando indefinidamente a un modelo de ML lento.
 
Como red de seguridad adicional, se reutiliza el mismo scheduler interno ya usado por EPIC-RSS (`APScheduler`/`AsyncIOScheduler`) para un job de barrido que recorre periódicamente las noticias con `valor_humor IS NULL` y les calcula el humor, cubriendo cualquier noticia que haya quedado sin valor por una causa no capturada por el fallback anterior (p. ej. un reinicio del sistema a mitad de cálculo). No requiere tabla de estado de trabajos ni endpoint nuevo: `valor_humor = NULL` (ya definido en HU-SENT-003) funciona como el indicador de "pendiente de cálculo". Se evaluó y descartó una cola de mensajes real (Celery/RQ + Redis/RabbitMQ) por el mismo motivo que ya se descartó para la captura RSS (criterio de proporcionalidad recogido en `docs/architecture.md`): introduce infraestructura no contemplada en el stack del proyecto (sección 8 de las instrucciones), un contenedor Docker adicional, una tabla de estado de trabajos y un endpoint nuevo de consulta de estado — sobre-ingeniería no justificada para el alcance de un prototipo de curso.
 
Con la arquitectura de `HU-SENT-006` ya definida (`ADR-004-arquitectura-modelo-ml-sentimiento.md`), el camino de ML de esta historia llama a un servicio externo real en cada cálculo: antes de usar el regresor propio, el sistema debe generar el vector de embeddings de la noticia llamando a la API de Google Gemini Embedding. El Timeout explícito y el fallback a diccionario descritos arriba son, por lo tanto, el mecanismo que efectivamente protege cada captura de la latencia y disponibilidad de ese servicio externo, aplicando los mismos patrones de resiliencia (Timeout, Retry acotado, Circuit Breaker) evaluados en detalle en `ADR-004`, sección "Patrones de resiliencia".
 
**Valores propuestos, pendientes de validación del equipo** (heurísticas de ingeniería general, no cifras tomadas del PDF — deben ajustarse con mediciones reales una vez integrado el servicio):
- Timeout de la llamada a Google Gemini Embedding: **3 segundos**.
- Periodicidad del job de barrido: **cada 30 minutos**.
### Criterios de aceptación (Gherkin)
 
```gherkin
Escenario: Cálculo con modelo de ML disponible
  Dado que existe un modelo de ML entrenado y versionado (ver HU-SENT-006)
  Cuando se captura una noticia nueva
  Entonces el sistema calcula su valor de humor usando ese modelo, dentro del timeout configurado
  Y persiste el resultado (HU-SENT-003) con metodo_calculo="ml" y el identificador de versión del modelo usado
 
Escenario: Cálculo sin modelo de ML disponible (fallback)
  Dado que no existe todavía un modelo de ML entrenado (estado inicial del proyecto, antes de Sprint 4)
  Cuando se captura una noticia nueva
  Entonces el sistema calcula su valor de humor usando el método determinista de diccionario (HU-SENT-007)
  Y persiste el resultado con metodo_calculo="diccionario"
 
Escenario: Fallo del modelo de ML durante el cálculo
  Dado que existe un modelo de ML disponible pero su ejecución lanza un error
  Cuando el sistema intenta calcular el humor de una noticia con ese modelo
  Entonces el sistema recae automáticamente en el método de diccionario para esa noticia
  Y la noticia no queda nunca sin un valor de humor calculado por causa de ese fallo
  Y el incidente queda registrado en el log del sistema
 
Escenario: Timeout excedido durante el cálculo con ML
  Dado que existe un modelo de ML disponible pero no responde dentro del timeout configurado
  Cuando el sistema intenta calcular el humor de una noticia con ese modelo
  Entonces el sistema no espera más allá del timeout configurado
  Y recae automáticamente en el método de diccionario para esa noticia, igual que en un fallo explícito
  Y el incidente (timeout excedido) queda registrado en el log del sistema
 
Escenario: Barrido de respaldo sobre noticias sin humor calculado
  Dado que existe al menos 1 noticia con valor_humor = NULL desde hace más tiempo del esperado (p. ej. por un reinicio del sistema durante el cálculo)
  Cuando se ejecuta el job periódico de barrido
  Entonces el sistema calcula y persiste el humor de esa noticia (usando ML si está disponible, o diccionario en caso contrario)
  Y ninguna noticia queda con valor_humor = NULL de forma indefinida por esta causa
```
 
**Nota de grounding (secuencia diccionario → ML):** la secuencia "diccionario primero, ML después" está grounded en la propia planificación oficial de Sprint 2 a 5 (`Anexo-I-Planificacion-entregado-P3.md` / hoja Historias-Estimacion): HU-SENT-006 (entrenamiento del modelo) recién se ubica en Sprint 4 "con data ya acumulada", y Sprint 5 registra explícitamente "cierre de HU-SENT-002-v2 (activar camino del modelo)" — confirmando que el camino de diccionario es el que se activa primero (Sprint 2) y el camino ML se activa más tarde, no al revés.
 
### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas unitarias del mecanismo de fallback con el modelo de ML **mockeado** (nunca cargar un modelo real en pruebas unitarias) — incluye el caso de fallo forzado del mock y el caso de timeout forzado (mock que no responde dentro del plazo simulado).
- Prueba de que, con el modelo de ML deshabilitado/ausente (estado esperado hasta Sprint 4), el 100% de las noticias capturadas terminan con un `metodo_calculo` registrado (diccionario o ml), nunca vacío.
- Prueba del job de barrido: dado un fixture con noticias `valor_humor = NULL`, tras ejecutar el job todas quedan con un valor calculado (mock del método de cálculo, sin llamadas reales).
---
 
## HU-SENT-002-v5 — Cálculo híbrido de humor (diccionario primero, ML para los huecos)

**Reemplaza a:** HU-SENT-002-v4 (Deprecada). **Qué cambia:** se resuelve la decisión pendiente de la v4 con la **opción (c)**. El diccionario decide siempre que la noticia alcanza el mínimo de términos (HU-SENT-007-v4); el modelo de ML local (HU-SENT-006-v2, ADR-007) **solo completa** las noticias que no lo alcanzan (0 o 1 término con el mínimo por defecto). Si no hay modelo, falla o excede el timeout, esas noticias quedan sin humor, igual que sin modelo. Los cambios del diccionario marcan para recálculo también las noticias calculadas con ML, porque con términos nuevos pueden volver al diccionario. **Por qué:** con la v4, un modelo activo reemplazaba al diccionario en todas las noticias, incluso donde el diccionario da un valor exacto y explicable, y el modelo solo lo aproxima (MAE 1,33). Además, agregar términos al diccionario dejaba de tener efecto. Decisión de la PO del 2026-11-29.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** calcular el humor de cada noticia con el diccionario cuando tiene términos suficientes, y con el modelo de ML local solo cuando el diccionario no alcanza a evaluarla,
**para** mantener los valores exactos y explicables del diccionario y, a la vez, dar humor a las noticias que hoy quedan fuera del mapa.

**Prioridad:** Alta
**Estimación relativa:** S *(orientativa; el equipo debe validarla con Planning Poker)*
**Depende de contrato de API:** No expone endpoint propio. Los contratos no cambian: `metodo_calculo` sigue tomando los valores `"diccionario"` y `"ml"`.
**Variante del algoritmo:** promedio simple de términos únicos agrupados por lema (HU-SENT-007-v4, ADR-003) cuando se alcanza el mínimo; regresor Ridge sobre TF-IDF local (ADR-007) solo bajo el mínimo.

Se mantienen sin cambios las demás decisiones de la v4: lista de exclusión antes de todo, timeout de la predicción (3 s), modelo incompatible ignorado, marca de pendiente `metodo_calculo IS NULL`, barrido de respaldo y cálculo en un hilo tras la captura.

**Orden del cálculo:**

| Noticia | Humor |
|---|---|
| Título con palabra de la lista de exclusión (HU-SENT-009) | Sin humor |
| Con al menos el mínimo de términos | Promedio del diccionario (`metodo_calculo = "diccionario"`) |
| Con menos términos que el mínimo y modelo activo | Valor del modelo (`metodo_calculo = "ml"`, con la versión en `modelo_sentimiento_id`) |
| Con menos términos que el mínimo, sin modelo o si el modelo falla | Sin humor (`motivo_exclusion = "minimo_terminos"` si tenía algún término) |

**Migración de datos:** `e7f2a9c1d3b4` marca como pendientes las noticias calculadas con ML (conservan su valor hasta el barrido), para que se recalculen con esta regla.

**Presentación (HU-DASH-002-v3):** en Noticias, las noticias calculadas por el modelo muestran una etiqueta "ML", y su explicación indica que el diccionario no alcanzaba a evaluarlas, con las palabras encontradas solo como referencia.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Con términos suficientes decide el diccionario aunque haya modelo
  Dado un modelo de ML activo y el mínimo de términos en 2
  Cuando se captura una noticia con "guerra" (es, -8) y "crisis" (es, -6)
  Entonces su humor es -7.0 con metodo_calculo = "diccionario"
  Y no se consulta al modelo

Escenario: El modelo completa una noticia sin términos del diccionario
  Dado un modelo de ML activo
  Cuando se captura una noticia sin ningún término del diccionario
  Entonces su humor es el valor del modelo, entre -10 y +10, con metodo_calculo = "ml"
  Y se guarda la versión del modelo usada

Escenario: El modelo completa una noticia bajo el mínimo
  Dado un modelo de ML activo y el mínimo de términos en 2
  Cuando se captura una noticia con un solo término del diccionario
  Entonces su humor es el valor del modelo con metodo_calculo = "ml"
  Y la coincidencia de ese término se registra igual (HU-SENT-008)

Escenario: Sin modelo, la noticia bajo el mínimo queda sin humor
  Dado que no hay un modelo de ML activo
  Cuando se captura una noticia con un solo término y el mínimo en 2
  Entonces queda sin humor, con metodo_calculo = "diccionario" y motivo_exclusion = "minimo_terminos"

Escenario: Fallo o timeout del modelo
  Dado un modelo de ML activo que falla o no responde dentro del timeout configurado
  Cuando se calcula una noticia bajo el mínimo
  Entonces el sistema no espera más allá del timeout
  Y la noticia queda sin humor, como sin modelo
  Y el incidente queda registrado en el log

Escenario: Un cambio del diccionario devuelve al diccionario las noticias que ahora alcanzan el mínimo
  Dado una noticia calculada con ML que tiene "guerra" (es, -8) y el mínimo en 2
  Cuando se da de alta el término "crisis" (es, -6), presente en su texto
  Entonces la noticia queda pendiente y conserva su valor
  Y tras el barrido su humor es -7.0 con metodo_calculo = "diccionario"

Escenario: La lista de exclusión aplica antes que el modelo
  Dado un modelo de ML activo
  Cuando se captura una noticia cuyo título contiene una palabra de la lista de exclusión
  Entonces queda sin humor y no se consulta al modelo
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas unitarias de cada escenario con el modelo simulado, y con un modelo TF-IDF real y pequeño en `test_modelo_ml.py`.
- Migración `e7f2a9c1d3b4` encadenada a `c4d9e7a1b2f5`, verificada con upgrade y downgrade en MySQL/MariaDB.
- Pruebas del frontend: etiqueta "ML" solo en las noticias del modelo y explicación con y sin palabras de referencia.
- Revisión del equipo de la lógica del algoritmo (sección 12 de las instrucciones del proyecto).

---

## HU-SENT-002-v4 — Cálculo híbrido de humor (diccionario + ML local)

**Estado:** **Deprecada (2026-11-29)** — reemplazada por **HU-SENT-002-v5** (ver arriba), que resuelve su decisión pendiente con la opción (c): el modelo de ML solo completa las noticias que el diccionario no alcanza a evaluar. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Reemplaza a:** HU-SENT-002-v3 (Deprecada). **Qué cambia:** el camino de ML predice con un modelo **local** (TF-IDF + Ridge, `ADR-007-modelo-ml-local-tfidf.md`) en lugar de llamar a Google Gemini Embedding por cada noticia. Desaparecen el Circuit Breaker y los reintentos del servicio de embeddings. Se conservan el timeout de la predicción, el fallback a diccionario y el barrido. Un modelo activo que no sea TF-IDF (entrenado con embeddings de Gemini) se ignora. **Por qué:** el 2026-11-17 la cuota gratuita de Gemini se agotó durante el entrenamiento (HTTP 429), y con una llamada por noticia la predicción tampoco era sostenible. Decisión de la PO del 2026-11-17.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** calcular el valor de humor de cada noticia capturada usando el modelo de ML local entrenado y versionado (HU-SENT-006-v2) cuando esté disponible, o el método determinista de diccionario (HU-SENT-007-v4) en caso contrario, y mantenerlo coherente con el diccionario vigente,
**para** asignar automáticamente un valor de sentimiento a toda noticia nueva sin intervención manual, sin depender de servicios externos y sin reprocesos innecesarios.

**Prioridad:** Alta
**Estimación relativa:** S *(orientativa: el cambio respecto de v3 es acotado al proveedor del modelo; el equipo debe validarla con Planning Poker)*
**Depende de contrato de API:** No expone endpoint propio. Se dispara tras cada captura (HU-RSS-006/HU-RSS-008) y tras cada cambio del diccionario (HU-SENT-001-v3).
**Variante del algoritmo:** promedio simple de términos únicos agrupados por lema (HU-SENT-007-v4, ADR-003) en el camino de diccionario; **regresor Ridge sobre TF-IDF local** (ADR-007) en el camino de ML.

Se mantienen sin cambios las decisiones de HU-SENT-002-v3: marca de pendiente `metodo_calculo IS NULL`, recálculo tras cambios del diccionario, cálculo síncrono tras la captura con fallback a diccionario, barrido de respaldo y descarte de una cola de mensajes.

**Parámetros configurables:**
- Timeout de la predicción local: **3 segundos**, ratificado en ADR-007 el 2026-11-28 (salvaguarda; una predicción normal tarda milisegundos).
- Periodicidad del barrido: **cada 30 minutos**; **500** noticias por ejecución (propuesta pendiente de validación).

**Decisión pendiente de la PO (antes de activar un modelo en la demostración):** con un modelo activo, el camino de ML calcula **todas** las noticias no excluidas por la lista de HU-SENT-009, incluidas las que el diccionario deja sin humor por no alcanzar el mínimo de términos de HU-SENT-007-v4. Opciones: (a) mantenerlo así; (b) usar ML solo en noticias con al menos el mínimo de términos; (c) usar ML solo en las que el diccionario no puede evaluar. Ver ADR-007, "Riesgo de producto". Hasta que la PO decida, rige (a), que es el comportamiento actual.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Cálculo con modelo de ML local disponible
  Dado que existe un modelo de ML activo con representación TF-IDF (ver HU-SENT-006-v2)
  Cuando se captura una noticia nueva
  Entonces el sistema calcula su valor de humor con ese modelo, sin realizar ninguna solicitud HTTP a servicios externos
  Y el valor queda recortado a la escala de -10 a +10
  Y persiste el resultado (HU-SENT-003) con metodo_calculo="ml" y el identificador de la versión del modelo usado

Escenario: Cálculo sin modelo de ML disponible (fallback)
  Dado que no existe un modelo de ML activo
  Cuando se captura una noticia nueva
  Entonces el sistema calcula su valor de humor con el método de diccionario (HU-SENT-007-v4)
  Y persiste el resultado con metodo_calculo="diccionario"

Escenario: Modelo activo incompatible (entrenado con embeddings de Gemini)
  Dado que el modelo activo registra una representación distinta de TF-IDF
  Cuando se captura una noticia nueva
  Entonces el sistema no carga ese modelo
  Y calcula el humor con el método de diccionario
  Y registra en el log que el modelo activo es incompatible

Escenario: Fallo del modelo de ML durante el cálculo
  Dado que existe un modelo de ML activo pero su predicción lanza un error (por ejemplo, un archivo .joblib corrupto)
  Cuando el sistema calcula el humor de una noticia
  Entonces recae automáticamente en el método de diccionario para esa noticia
  Y el incidente queda registrado en el log del sistema

Escenario: Timeout excedido durante la predicción
  Dado que existe un modelo de ML activo pero su predicción no termina dentro del timeout configurado
  Cuando el sistema calcula el humor de una noticia
  Entonces no espera más allá del timeout configurado
  Y recae en el método de diccionario para esa noticia
  Y el incidente queda registrado en el log del sistema

Escenario: Fallo del cálculo sin pérdida de la noticia capturada
  Dado que el cálculo de humor de una noticia recién capturada falla por un error inesperado
  Cuando termina el flujo de captura
  Entonces la noticia queda persistida con metodo_calculo = NULL
  Y el fallo no impide persistir ni calcular las demás noticias de la captura

Escenario: Barrido de respaldo sobre noticias pendientes
  Dado que existe al menos 1 noticia con metodo_calculo = NULL
  Cuando se ejecuta el job periódico de barrido
  Entonces el sistema calcula y persiste su humor (con ML si hay un modelo activo, o con diccionario en caso contrario)
  Y registra su metodo_calculo

Escenario: Noticia sin términos coincidentes no se reprocesa
  Dado que una noticia fue procesada con metodo_calculo = "diccionario" y 0 términos coincidentes (valor_humor = NULL)
  Cuando se ejecuta el job periódico de barrido
  Entonces la noticia no se vuelve a calcular

Escenario: Recálculo tras el alta de un término
  Dado una noticia calculada por diccionario con "guerra" (es, -8), cuyo texto también contiene "crisis", y valor_humor = -8.0
  Cuando se da de alta el término "crisis" (es, -6) mediante POST /api/v1/dictionary
  Entonces la noticia queda con metodo_calculo = NULL y conserva valor_humor = -8.0
  Y tras el siguiente barrido queda con valor_humor = -7.0 y cantidad_terminos_evaluados = 2

Escenario: Noticias calculadas con ML no se recalculan por cambios del diccionario
  Dado una noticia con metodo_calculo = "ml"
  Cuando se modifica cualquier término del diccionario
  Entonces la noticia conserva su metodo_calculo y su valor_humor
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas del camino de ML con un modelo TF-IDF **real y pequeño** entrenado en la propia prueba (dataset de fixture determinista), sin servicios externos ni mocks HTTP.
- Prueba del modelo incompatible (representación distinta de TF-IDF) y del `.joblib` ilegible: ambos caen al diccionario.
- Se mantienen las pruebas de fallo forzado, timeout forzado, barrido y recálculo de HU-SENT-002-v4.
- Revisión del equipo de la lógica del algoritmo (sección 12 de las instrucciones del proyecto).

---

## HU-SENT-002-v3 — Cálculo híbrido de humor (diccionario + ML)

**Estado:** **Deprecada (2026-11-17)** — reemplazada por **HU-SENT-002-v4** (ver arriba), que usa un modelo de ML local (TF-IDF + Ridge, ADR-007) en lugar de Google Gemini Embedding. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** calcular el valor de humor de cada noticia capturada usando el modelo de ML entrenado y versionado (HU-SENT-006) cuando esté disponible, o el método determinista de diccionario (HU-SENT-007) en caso contrario, y mantenerlo coherente con el diccionario vigente,
**para** asignar automáticamente un valor de sentimiento a toda noticia nueva sin intervención manual, sin reprocesos innecesarios y sin que los dashboards mezclen resultados de distintas versiones del diccionario.

**Prioridad:** Alta
**Estimación (Planning Poker P3):** 5 puntos *(heredada de HU-SENT-002-v2; el recálculo tras cambios del diccionario agrega poco esfuerzo, pero el equipo debe revalidar la cifra: es un punto de partida, no un valor definitivo)*
**Depende de contrato de API:** No expone endpoint propio. Se dispara tras cada captura (HU-RSS-006/HU-RSS-008) y tras cada alta, modificación o baja de un término (`/api/v1/dictionary`, HU-SENT-001). Las respuestas de `/dictionary` no cambian: `contrato-sentimiento-diccionario.openapi.yaml` no requiere una nueva versión.
**Variante del algoritmo:** promedio simple de términos únicos (HU-SENT-007, `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`) en el camino de diccionario; regresor sobre embeddings (`ADR-004-arquitectura-modelo-ml-sentimiento.md`) en el camino de ML.
**OpenSpec:** `openspec/changes/Cálculo híbrido de humor` (spec.md actualizado el 2026-10-18).

**Qué cambia respecto de HU-SENT-002-v2** (decisiones de equipo del 2026-10-18):

1. **Marca de "pendiente" del barrido: `metodo_calculo IS NULL`**, en vez de `valor_humor IS NULL`. Con la regla anterior, una noticia ya procesada sin términos coincidentes (resultado correcto: `valor_humor = NULL`) era indistinguible de una pendiente, y el barrido la habría recalculado en cada ejecución, indefinidamente. `metodo_calculo` ya existía en esta historia, por lo que no se agrega ningún campo de estado.
2. **Recálculo tras cambios del diccionario.** Toda alta, modificación o baja de un término marca como pendientes las noticias calculadas con `metodo_calculo = "diccionario"`; el barrido las recalcula en su próxima ejecución. Se conserva `valor_humor` mientras tanto, para que los dashboards nunca muestren un hueco, y varios cambios seguidos se resuelven con un único recálculo. Las noticias calculadas con ML no se marcan, porque no dependen del diccionario. Un fallo al marcar se registra y no revierte el cambio del diccionario. Cierra el punto pendiente 2 de HU-SENT-008.

Se mantienen sin cambios el resto de las decisiones de HU-SENT-002-v2: mecanismo síncrono con Timeout explícito y fallback a diccionario, barrido de respaldo sobre el scheduler de `ADR-002`, descarte de una cola de mensajes, y los patrones de resiliencia de `ADR-004-arquitectura-modelo-ml-sentimiento.md` para el servicio de embeddings.

**Valores propuestos, pendientes de validación del equipo:**
- Timeout de la llamada a Google Gemini Embedding: **3 segundos**.
- Periodicidad del job de barrido: **cada 30 minutos**. La primera ejecución ocurre 1 minuto después de arrancar la API.
- Noticias procesadas por ejecución del barrido: **500**. Con más noticias pendientes, el recálculo completo tras un cambio del diccionario toma varias ejecuciones.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Cálculo con modelo de ML disponible
  Dado que existe un modelo de ML entrenado y versionado (ver HU-SENT-006)
  Cuando se captura una noticia nueva
  Entonces el sistema calcula su valor de humor usando ese modelo, dentro del timeout configurado
  Y persiste el resultado (HU-SENT-003) con metodo_calculo="ml" y el identificador de versión del modelo usado

Escenario: Cálculo sin modelo de ML disponible (fallback)
  Dado que no existe todavía un modelo de ML entrenado
  Cuando se captura una noticia nueva
  Entonces el sistema calcula su valor de humor usando el método determinista de diccionario (HU-SENT-007)
  Y persiste el resultado con metodo_calculo="diccionario"

Escenario: Fallo del modelo de ML durante el cálculo
  Dado que existe un modelo de ML disponible pero su ejecución lanza un error
  Cuando el sistema intenta calcular el humor de una noticia con ese modelo
  Entonces el sistema recae automáticamente en el método de diccionario para esa noticia
  Y el incidente queda registrado en el log del sistema

Escenario: Timeout excedido durante el cálculo con ML
  Dado que existe un modelo de ML disponible pero no responde dentro del timeout configurado
  Cuando el sistema intenta calcular el humor de una noticia con ese modelo
  Entonces el sistema no espera más allá del timeout configurado
  Y recae automáticamente en el método de diccionario para esa noticia
  Y el incidente (timeout excedido) queda registrado en el log del sistema

Escenario: Fallo del cálculo sin pérdida de la noticia capturada
  Dado que el cálculo de humor de una noticia recién capturada falla por un error inesperado
  Cuando termina el flujo de captura
  Entonces la noticia queda persistida con metodo_calculo = NULL
  Y el fallo no impide persistir ni calcular las demás noticias de la captura

Escenario: Barrido de respaldo sobre noticias pendientes
  Dado que existe al menos 1 noticia con metodo_calculo = NULL
  Cuando se ejecuta el job periódico de barrido
  Entonces el sistema calcula y persiste el humor de esa noticia (usando ML si está disponible, o diccionario en caso contrario)
  Y registra su metodo_calculo

Escenario: Noticia sin términos coincidentes no se reprocesa
  Dado que una noticia fue procesada con metodo_calculo = "diccionario" y 0 términos coincidentes (valor_humor = NULL)
  Cuando se ejecuta el job periódico de barrido
  Entonces la noticia no se vuelve a calcular

Escenario: Recálculo tras el alta de un término
  Dado una noticia calculada por diccionario con "guerra" (es, -8), cuyo texto también contiene "crisis", y valor_humor = -8.0
  Cuando se da de alta el término "crisis" (es, -6) mediante POST /api/v1/dictionary
  Entonces la noticia queda con metodo_calculo = NULL y conserva valor_humor = -8.0
  Y tras el siguiente barrido queda con valor_humor = -7.0 y cantidad_terminos_evaluados = 2

Escenario: Recálculo tras la baja del único término coincidente
  Dado una noticia calculada por diccionario cuyo único término coincidente es "guerra" (es, -8)
  Cuando se elimina "guerra" mediante DELETE /api/v1/dictionary/{id} y se ejecuta el barrido
  Entonces la noticia queda con valor_humor = NULL, cantidad_terminos_evaluados = 0 y metodo_calculo = "diccionario"

Escenario: Noticias calculadas con ML no se recalculan por cambios del diccionario
  Dado una noticia con metodo_calculo = "ml"
  Cuando se modifica cualquier término del diccionario
  Entonces la noticia conserva su metodo_calculo y su valor_humor
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas unitarias del fallback con el modelo de ML **mockeado**, incluidos el fallo forzado y el timeout forzado; nunca se carga un modelo real.
- Pruebas del barrido: procesa solo noticias con `metodo_calculo = NULL`, respeta el límite por ejecución y aísla el fallo de una noticia.
- Pruebas del recálculo tras alta, modificación y baja de un término, y de que un fallo al marcar no revierte el cambio del diccionario.
- Migración de MySQL para `metodo_calculo` y `cantidad_terminos_evaluados`, encadenada después de `b7d41e2a9c3f`.
- Revisión del equipo de la lógica del algoritmo (sección 12 de las instrucciones del proyecto).

---

## HU-SENT-003 — Persistencia del resultado de humor y polarización
 
**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** persistir el valor de humor calculado y un indicador de polarización junto a cada noticia,
**para** que ambos valores estén disponibles para consultas agregadas y dashboards sin tener que recalcularlos en cada lectura.
 
**Prioridad:** Alta
**Estimación (Planning Poker P3):** 3 puntos
**Depende de contrato de API:** No expone endpoint propio — extiende el modelo de datos `Noticia` ya definido en `diagrama-clases.md` (EPIC-RSS). El campo `valor_humor` (float, nullable) **ya existe** en ese diagrama, dejado explícitamente reservado para este módulo. **Resuelto el 2026-10-19:** el indicador de polarización se persiste en `noticias.polarizacion_terminos` (float, nullable), nombre propuesto por `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`, calculado como desviación estándar poblacional de los valores de los términos coincidentes (migración `a7c3e9b5d1f4`, rama `feature/polarizacion-analisis`). Queda NULL cuando la noticia no tiene términos coincidentes. Modelado en `diagrama-clases.md`.
 
### Criterios de aceptación (Gherkin)
 
```gherkin
Escenario: Persistencia exitosa tras el cálculo
  Dado que HU-SENT-002-v3 calculó un valor de humor y un valor de polarización para una noticia
  Cuando el sistema persiste el resultado
  Entonces el valor_humor almacenado coincide exactamente con el valor calculado
  Y el indicador de polarización almacenado coincide exactamente con el valor calculado
  Y se registra el metodo_calculo usado ("diccionario" o "ml")
 
Escenario: Noticia sin términos evaluables coincidentes
  Dado que una noticia no contiene ningún término del diccionario (método diccionario, HU-SENT-007)
  Cuando el sistema intenta calcular y persistir su humor
  Entonces valor_humor se persiste como NULL (no como 0)
  Y esto permite distinguir "sin datos suficientes para evaluar" de "evaluado y resultó neutro" en las consultas agregadas (HU-SENT-004)
```
 
**Nota de grounding:** el PDF (sección 4.2.4) exige explícitamente que "la información de valor de 'humor' de cada RSS se persistirá junto con el propio RSS" — esta historia formaliza ese requisito para el caso de diccionario ("En el caso de utilizar diccionario de palabras", texto literal del PDF).
 
**Nota de uso adicional:** `valor_humor = NULL` representa solo "noticia sin términos evaluables". El indicador de "pendiente de cálculo" del barrido de respaldo es `metodo_calculo = NULL` (HU-SENT-002-v3, decisión de equipo del 2026-10-18), por lo que ambos casos ya se distinguen sin un campo de estado adicional.
 
### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Prueba de round-trip: calcular → persistir → leer, verificando que ambos valores (humor y polarización) sobreviven sin pérdida de precisión.
- Migración de base de datos (MySQL) documentada para el nuevo campo de polarización, revisada por el equipo antes de mergear.
---
 
## HU-SENT-004 — Consulta de análisis de sentimiento (global/continente/país/timeline)
 
**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global *(PDF, sección 4.1: "el sistema está pensado para ser utilizado por analistas de medios, investigadores o cualquier usuario interesado en la evolución del sentimiento global")*,
**quiero** consultar el valor de humor agregado a nivel global, por continente, por país, y su evolución en el tiempo,
**para** analizar cómo cambia el estado de ánimo del mundo y de sus regiones.
 
**Prioridad:** Alta *(aunque su estimación es la más baja de Sprint 2, es la historia que las dashboards de EPIC-DASH consumen directamente — bloquea el Sprint 3 si no está lista)*
**Estimación (Planning Poker P3):** 1 punto
**Depende de contrato de API:** Sí — `GET /api/v1/sentiment` con parámetros de query `continente`, `pais`, `desde`, `hasta` (PDF, §10.2: "GET (global, por continente, por país, timeline, detalle noticia)") — ver `contrato-sentimiento-diccionario.openapi.yaml`, tag `sentiment`
 
### Criterios de aceptación (Gherkin)
 
```gherkin
Escenario: Consulta del humor global
  Cuando se envía GET a /api/v1/sentiment sin parámetros
  Entonces el sistema responde con código HTTP 200
  Y el cuerpo incluye el humor agregado (promedio de valor_humor) de todas las noticias con valor_humor no nulo
 
Escenario: Consulta filtrada por continente
  Dado que existen noticias asociadas (vía FuenteRSS → CanalNoticias) a canales de distintos continentes
  Cuando se envía GET a /api/v1/sentiment?continente=Europa
  Entonces el sistema responde con código HTTP 200
  Y el agregado incluye únicamente noticias cuyo canal tiene continente="Europa"
 
Escenario: Consulta de timeline en un rango de fechas
  Cuando se envía GET a /api/v1/sentiment?desde=2026-09-01&hasta=2026-09-30
  Entonces el sistema responde con código HTTP 200
  Y el cuerpo incluye una serie de valores agregados por fecha dentro de ese rango
 
Escenario: Filtro sin datos disponibles
  Dado un continente o país sin ninguna noticia con valor_humor calculado
  Cuando se consulta /api/v1/sentiment con ese filtro
  Entonces el sistema responde con código HTTP 200 y un resultado vacío o nulo
  Y nunca responde con código HTTP 500 por ausencia de datos
```
 
**Nota de grounding:** esta historia reutiliza el modelo `CanalNoticias.continente`/`CanalNoticias.pais` ya definido en EPIC-RSS (`ADR-002-relacion-composicion-canal-fuente.md`) en vez de duplicar esos campos en `Noticia` — la agregación por continente/país se resuelve mediante el join `Noticia → FuenteRSS → CanalNoticias` ya existente.
 
### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas de agregación con datos fixture (no reales) cubriendo al menos dos continentes y un rango de fechas.
---
 
## HU-SENT-005-v2 — Análisis de sentimiento de un texto arbitrario, con sus términos (endpoint)

**Reemplaza a:** HU-SENT-005 (Deprecada). **Qué cambió:** la respuesta de `POST /api/v1/sentiment` agrega `terminos`: la lista de términos del diccionario encontrados en el texto, con palabra, idioma y valor. **Por qué:** en la revisión del 2026-11-04 el profesor no podía ver por qué un texto obtenía un valor determinado. Decisión de la PO del 2026-11-04, junto con HU-DASH-002-v3. El resto de la historia no cambia: sigue usando siempre el diccionario y no persiste nada.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario del sistema,
**quiero** enviar un texto arbitrario a la API y recibir su valor de humor junto con los términos que lo explican,
**para** probar el análisis de sentimiento y comprobar cómo se calculó, sin depender de que el texto provenga de una noticia ya capturada.

**Prioridad:** Media
**Estimación:** HU-SENT-005 tenía 2 puntos en P3; el cambio es acotado. A revalidar por el equipo en Planning Poker, no es un valor definitivo.
**Depende de contrato de API:** Sí — `POST /api/v1/sentiment` — ver `contrato-sentimiento-diccionario.openapi.yaml` (v1.3.0, campo `terminos` en `AnalisisTextoResultado`).
**Variante del algoritmo:** promedio simple de los términos únicos coincidentes (HU-SENT-007-v3, ADR-003). `terminos` son exactamente los términos promediados, ordenados del más negativo al más positivo y, a igual valor, por palabra.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Análisis exitoso con los términos que explican el valor
  Dado que el diccionario contiene "victoria" (es, +6) y "guerra" (es, -8)
  Cuando se envía POST a /api/v1/sentiment con texto="Gran victoria, aunque hubo momentos de guerra"
  Entonces el sistema responde con código HTTP 200
  Y valor_humor = -1.0, cantidad_terminos_evaluados = 2 y polarizacion_terminos = 7.0
  Y terminos = [{"palabra": "guerra", "idioma": "es", "valor": -8}, {"palabra": "victoria", "idioma": "es", "valor": 6}]

Escenario: Rechazo de texto vacío
  Cuando se envía POST a /api/v1/sentiment con texto=""
  Entonces el sistema responde con código HTTP 400

Escenario: Texto sin términos del diccionario coincidentes
  Cuando se envía POST a /api/v1/sentiment con un texto que no contiene ningún término del diccionario
  Entonces el sistema responde con código HTTP 200
  Y valor_humor es null, cantidad_terminos_evaluados = 0 y terminos es una lista vacía
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente: pruebas de los 3 escenarios en `src/tests/test_polarizacion_y_analisis.py` y Swagger actualizado.

**Estado de implementación (2026-11-04):** implementada en la rama `feature/explicacion-humor`, pendiente de revisión en el PR y de ratificación del equipo.

---

## HU-SENT-005 — Análisis de sentimiento de un texto arbitrario (endpoint)

**Estado:** **Deprecada (2026-11-04)** — reemplazada por **HU-SENT-005-v2** (ver arriba), que agrega a la respuesta los términos que explican el valor. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.
 
**Tipo:** Historia de Usuario
**Como** analista de medios o usuario del sistema,
**quiero** enviar un texto arbitrario a la API y recibir su valor de humor calculado,
**para** probar el análisis de sentimiento sin depender de que el texto provenga de una noticia ya capturada.
 
**Prioridad:** Media
**Estimación (Planning Poker P3):** 2 puntos
**Depende de contrato de API:** Sí — `POST /api/v1/sentiment` con body `{"texto": "..."}` (PDF, §10.2: "POST (para analizar un texto en concreto, devuelve su valor de humor)") — ver `contrato-sentimiento-diccionario.openapi.yaml`, tag `sentiment` (comparte tag con HU-SENT-004)
 
### Criterios de aceptación (Gherkin)
 
```gherkin
Escenario: Análisis exitoso de un texto con términos del diccionario
  Cuando se envía POST a /api/v1/sentiment con texto="Gran victoria, aunque hubo momentos de guerra"
  Entonces el sistema responde con código HTTP 200
  Y el cuerpo incluye un valor_humor calculado según el método determinista de diccionario (HU-SENT-007)
 
Escenario: Rechazo de texto vacío
  Cuando se envía POST a /api/v1/sentiment con texto=""
  Entonces el sistema responde con código HTTP 400
 
Escenario: Texto sin términos del diccionario coincidentes
  Cuando se envía POST a /api/v1/sentiment con un texto que no contiene ningún término del diccionario
  Entonces el sistema responde con código HTTP 200
  Y el valor_humor devuelto es NULL, con un indicador explícito de "0 términos evaluados" en la respuesta
```
 
**Nota de grounding (alcance del método):** a diferencia de HU-SENT-002-v4 (que puede usar ML), este endpoint de análisis puntual usa siempre el método determinista de diccionario (HU-SENT-007-v4) — el PDF no exige que el análisis de texto arbitrario pase por el camino de ML, y usar siempre diccionario aquí da una respuesta instantánea y 100% reproducible para pruebas. **Esto es una propuesta del agente PO/Arquitecto, no una decisión ya tomada por el equipo — a confirmar.** Implementada así el 2026-10-19 (rama `feature/polarizacion-analisis`): la respuesta expone `valor_humor`, `cantidad_terminos_evaluados` y `polarizacion_terminos`, según `AnalisisTextoResultado` del contrato; el endpoint no persiste nada. Pendiente de ratificación del equipo en la revisión del PR.
 
### Definition of Done
(Bloque general DoD, sección 14.)
 
---
 
## HU-SENT-006-v3 — Entrenamiento del modelo de ML con recálculo inmediato de sus noticias

**Reemplaza a:** HU-SENT-006-v2 (Deprecada). **Qué cambia:** al activarse un modelo nuevo, el sistema marca para recálculo las noticias que decide el modelo y adelanta el barrido para recalcularlas de inmediato. Además, el barrido de respaldo procesa todas las noticias pendientes en una ejecución, por lotes, en vez de un solo lote de 500 cada 30 minutos. **Por qué:** el 2026-11-29, tras reentrenar (MAE 1,33 → 1,23), las 2.260 noticias calculadas con ML conservaban el valor del modelo anterior y hubo que recalcularlas con un comando manual. Lo mismo pasó tras cargar 156 términos al diccionario: el barrido habría tardado horas. Decisión de la PO del 2026-11-29. El resto de HU-SENT-006-v2 (umbral, parámetros, versionado, evaluación) no cambia.

**Tipo:** Historia de Usuario *(disparo manual por el administrador del sistema)*
**Como** administrador del sistema,
**quiero** que al entrenar un modelo nuevo las noticias que calcula el modelo se recalculen solas con esa versión,
**para** que el mapa, el listado y la nube reflejen el modelo vigente sin correr comandos a mano.

**Prioridad:** Media
**Estimación relativa:** S *(orientativa, sujeta a Planning Poker)*
**Depende de contrato de API:** Sí — `POST /api/v1/trainings` (sin cambios de contrato: `contrato-sentimiento-diccionario.openapi.yaml` v1.7.0).
**Variante del algoritmo:** la de HU-SENT-002-v5. El diccionario decide desde el mínimo de términos; bajo el mínimo decide el modelo (Ridge sobre TF-IDF, ADR-007).

**Decisiones:**
1. **Qué se marca:** las noticias con `metodo_calculo = "ml"` y las calculadas por diccionario sin humor por falta de términos (sin términos o con `motivo_exclusion = "minimo_terminos"`), que el modelo nuevo puede completar. No se marcan las excluidas por la lista (HU-SENT-009) ni las que tienen humor por diccionario, que son los datos de entrenamiento. Igual que con el diccionario, `valor_humor` se conserva hasta el recálculo, para que los dashboards no queden vacíos.
2. **Barrido completo:** cada ejecución del barrido repite lotes de 500 hasta vaciar la cola, con un máximo configurable de 20 lotes (10.000 noticias, `sentimiento_barrido_maximo_lotes`) para no entrar en un bucle si algo falla.
3. **Recálculo inmediato:** `POST /trainings` exitoso adelanta el barrido para que corra ya. Con 409 no se adelanta nada.
4. **El modelo nuevo queda activo aunque falle el marcado:** el error se informa en el log y el barrido periódico lo retoma en su turno.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-SENT-006-v2. Se agregan:

```gherkin
Escenario: Activar un modelo marca lo que decide el ML
  Dado una noticia con metodo_calculo = "ml" y valor_humor 1.5, una sin términos, una bajo el mínimo y una excluida por la lista
  Cuando se entrena y activa un modelo nuevo
  Entonces las tres primeras quedan con metodo_calculo = NULL
  Y la calculada con ML conserva valor_humor = 1.5 hasta el recálculo
  Y la excluida por la lista y las 60 de entrenamiento no cambian

Escenario: El entrenamiento adelanta el barrido
  Cuando POST /api/v1/trainings responde 201
  Entonces el barrido de humor se ejecuta de inmediato
  Y con 409 no se adelanta

Escenario: El barrido vacía la cola
  Dado lotes pendientes de 500, 500 y 3 noticias
  Cuando corre el barrido
  Entonces procesa 1.003 noticias en esa ejecución
  Y con un máximo de 3 lotes, no procesa más de 3 lotes aunque sigan quedando pendientes

Escenario: Fallo al marcar
  Dado que el marcado para recálculo falla
  Cuando se entrena un modelo
  Entonces el modelo nuevo queda activo igual
```

### Definition of Done
(Bloque general DoD, sección 14.) Además de la DoD de HU-SENT-006-v2:
- Pruebas en `src/tests/test_modelo_ml.py` (marcado, fallo del marcado, adelanto del barrido en 201 y no en 409) y en `src/tests/test_sentimiento.py` (barrido completo y máximo de lotes).

**Estado de implementación (2026-11-29):** implementada en la rama `feature/lexico-y-recalculo-ml`, pendiente de revisión en el PR.

---

## HU-SENT-006-v2 — Entrenamiento y versionado del modelo de ML (local, TF-IDF + Ridge) (DEPRECADA)

> **Estado: Deprecada (2026-11-29).** Reemplazada por **HU-SENT-006-v3**. Se conserva sin cambios para trazabilidad. Motivo: activar un modelo no recalculaba las noticias que decide el modelo.

**Reemplaza a:** HU-SENT-006 (Deprecada). **Qué cambia:** el texto de cada noticia se representa con **TF-IDF calculado localmente** (`scikit-learn`) en lugar de embeddings de Google Gemini, y el vectorizador y el regresor se guardan juntos en un solo archivo. El entrenamiento ya no llama a ningún servicio externo: desaparecen las respuestas **502** (`SERVICIO_EMBEDDINGS_NO_DISPONIBLE`) y **503** (`ML_NO_CONFIGURADO`) y la variable `GEMINI_API_KEY`. **Por qué:** el 2026-11-17 el entrenamiento real con 1.467 noticias falló con HTTP 429 de Gemini (cuota gratuita agotada a cerca de un tercio del proceso), sin dejar modelo activo. Decisión de la PO del 2026-11-17; arquitectura en `ADR-007-modelo-ml-local-tfidf.md`.

**Tipo:** Historia de Usuario *(disparo manual por el administrador del sistema)*
**Como** administrador del sistema,
**quiero** disparar manualmente el entrenamiento de una nueva versión del modelo de aprendizaje automático para el cálculo de humor, con el histórico de noticias ya evaluadas por el método de diccionario y sin depender de servicios externos,
**para** contar con un modelo de humor propio, versionado y reentrenable en cualquier momento, incluida la demostración del proyecto.

**Prioridad:** Media
**Estimación relativa:** M *(orientativa: se reutilizan el endpoint, el versionado y la evaluación de HU-SENT-006; cambia la representación del texto y se retira el cliente de Gemini. El equipo debe validarla con Planning Poker)*
**Depende de contrato de API:** Sí — `POST /api/v1/trainings`, `contrato-sentimiento-diccionario.openapi.yaml` **v1.7.0** (tag `trainings`).
**Variante del algoritmo:** regresor `Ridge` sobre TF-IDF (ADR-007). Las etiquetas de entrenamiento son los valores del promedio simple de términos únicos (HU-SENT-007-v4, ADR-003).

Se heredan de HU-SENT-006 (y de ADR-004, puntos 3 a 6): disparo manual, umbral mínimo configurable (**1.000 noticias evaluadas por diccionario, ratificado en ADR-007 el 2026-11-28**), solo noticias con `metodo_calculo = "diccionario"` y `valor_humor` no nulo como datos de entrenamiento, versionado en `modelos_sentimiento` + `.joblib` en el volumen `modelos_ml`, y evaluación por MAE contra el diccionario sobre un 20 % de validación con semilla 42.

**Parámetros ratificados en ADR-007 el 2026-11-28** (configurables): `ngram_range` (1, 2), `min_df` 2, `max_df` 0,9, `max_features` 20.000, `sublinear_tf`, sin tildes ni mayúsculas; `Ridge(alpha=1.0)`. Tiempo máximo esperado de entrenamiento con unas 1.500 noticias: **60 s** (orientativo; ajustar con la medición real).

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Entrenamiento exitoso con datos suficientes
  Dado que existen al menos 1.000 noticias evaluadas por el método de diccionario (umbral configurable)
  Cuando el administrador envía POST a /api/v1/trainings
  Entonces el sistema responde con código HTTP 201 en menos de 60 segundos con 1.500 noticias
  Y entrena localmente un Pipeline TF-IDF + Ridge sin realizar ninguna solicitud HTTP a servicios externos
  Y la nueva versión queda registrada como activa en modelos_sentimiento con su identificador, fecha, representación ("tfidf-…") y MAE de validación
  Y la versión activa anterior, si existía, queda inactiva

Escenario: Entrenamiento con datos insuficientes
  Dado que el volumen de noticias evaluadas no alcanza el umbral mínimo configurado
  Cuando el administrador envía POST a /api/v1/trainings
  Entonces el sistema responde con código HTTP 409 y codigo DATOS_INSUFICIENTES, indicando las disponibles y las requeridas
  Y el modelo de ML activo (si existe) no se ve afectado

Escenario: Entrenamiento sin conexión a internet ni clave de API
  Dado que el contenedor de la API no tiene acceso a internet ni la variable GEMINI_API_KEY
  Y existen al menos 1.000 noticias evaluadas por diccionario
  Cuando el administrador envía POST a /api/v1/trainings
  Entonces el sistema responde con código HTTP 201

Escenario: Evaluación sin fuga de vocabulario
  Dado un conjunto de entrenamiento con partición de validación del 20 % y semilla 42
  Cuando se entrena el modelo
  Entonces el vectorizador TF-IDF se ajusta solo con la partición de entrenamiento
  Y el MAE se calcula sobre la partición de validación
  Y el log registra también el MAE de una predicción constante (media de entrenamiento) como referencia

Escenario: Fallo al guardar la nueva versión
  Dado que el entrenamiento termina pero el registro en modelos_sentimiento falla
  Cuando se procesa POST /api/v1/trainings
  Entonces el archivo .joblib recién creado se elimina
  Y el modelo activo previo no cambia
```

**Nota de grounding:** el PDF no exige un modelo de ML; lo permite como opción ("basado en diccionario, LLM u otro método justificado", Objetivos específicos punto 2). La arquitectura es decisión del equipo: ADR-004 (original) y ADR-007 (vigente).

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas del entrenamiento con un dataset de fixture pequeño y determinista y un modelo real (sin mocks de servicios externos, porque ya no existen), incluidas: datos insuficientes (409), registro fallido (se borra el `.joblib`) y la partición sin fuga de vocabulario.
- Se eliminan `embeddings_service.py`, sus pruebas, los parámetros `gemini_*` y `embeddings_*` y la variable `GEMINI_API_KEY` (compose, `.env.example`, README).
- Contrato `contrato-sentimiento-diccionario.openapi.yaml` v1.7.0 y Swagger sin 502 ni 503 en `POST /trainings`.
- Textos del panel Administración → Modelo ML sin referencias a Gemini ni a su cuota.
- La limitación metodológica (MAE contra diccionario; TF-IDF tiende a reaprender el diccionario) queda declarada en ADR-007.

---

## HU-SENT-006 — Entrenamiento y versionado del modelo de ML
 
**Estado:** **Deprecada (2026-11-17)** — reemplazada por **HU-SENT-006-v2** (ver arriba), que entrena con TF-IDF local en lugar de embeddings de Google Gemini (ADR-007). Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia de Usuario *(el entrenamiento se dispara manualmente por el administrador del sistema, no automáticamente — por lo que no se clasifica como Enabler Story, mismo criterio aplicado en HU-RSS-009)*
**Como** administrador del sistema,
**quiero** disparar manualmente el entrenamiento de una nueva versión del modelo de aprendizaje automático para el cálculo de humor, usando como datos de entrenamiento el histórico de noticias ya evaluadas por el método de diccionario,
**para** mejorar progresivamente la precisión del cálculo de humor más allá del método determinista de diccionario (HU-SENT-007), cuando el equipo considere que hay suficientes datos acumulados.
 
**Prioridad:** Media
**Estimación (Planning Poker P3):** 5 puntos *(estimado en P3 antes de que existiera este detalle — con la arquitectura ya resuelta, el equipo debería revalidar este número con Planning Poker real; sigue siendo un punto de partida, no un valor definitivo)*
**Depende de contrato de API:** Sí — `POST /api/v1/trainings` (sustantivo en plural sin verbo en la URL, sección 6 de las instrucciones del proyecto) — ver `contrato-sentimiento-diccionario.openapi.yaml`, tag `trainings`
 
La arquitectura del modelo de ML está definida en `ADR-004-arquitectura-modelo-ml-sentimiento.md`, que incluye el detalle completo de las alternativas evaluadas y sus trade-offs. En resumen:
 
- **Tipo de modelo y features:** embeddings externos + regresor propio entrenado localmente. El texto de cada noticia (título + contenido) se convierte en un vector numérico llamando a la API de Google Gemini Embedding (servicio externo); con esos vectores como entrada, se entrena localmente un regresor de `scikit-learn` (p. ej. `Ridge`) que predice `valor_humor` (-10 a +10). El modelo entrenado es un artefacto propio del equipo — coherente con el título "entrenamiento y versionado" de esta historia — no una llamada directa a un LLM en cada noticia.
- **Proveedor de embeddings:** Google Gemini Embedding, elegido por tener free tier permanente sin tarjeta de crédito (1.500 solicitudes/día, 10M tokens/min), a diferencia de OpenAI (crédito gratis que expira a los 3 meses) o Cohere (solo crédito de prueba). Verificado por búsqueda web — las condiciones de cuota/precio deben reconfirmarse antes de implementar, ya que pueden cambiar con el tiempo.
- **Mecanismo de disparo:** manual, vía `POST /api/v1/trainings` — el administrador decide cuándo reentrenar, evitando entrenamientos automáticos innecesarios o en mal momento.
- **Umbral mínimo de datos:** parámetro configurable del sistema. **Valor propuesto, pendiente de validación del equipo: 1.000 noticias evaluadas por diccionario** — con la estimación de ~50 fuentes RSS activas y un volumen típico de 500-1.000 noticias/día para ese número de fuentes, este umbral se alcanzaría en menos de una semana de captura real (ver `ADR-004` para la justificación completa).
- **Versionado:** tabla de metadatos en MySQL (`modelos_sentimiento`: id, versión/timestamp, ruta del archivo del regresor serializado, nombre y versión del modelo de embeddings usado al entrenar, métricas de evaluación, fecha de entrenamiento, `activo` booleano) + el archivo del regresor entrenado (`.joblib`) en disco/volumen Docker.
- **Criterio de evaluación:** comparación contra el método de diccionario (HU-SENT-007) en un conjunto de validación, usando **MAE** (error absoluto medio) como métrica. Limitación metodológica documentada en `ADR-004`: el diccionario es la única referencia de verdad disponible (no hay etiquetado humano de noticias en este proyecto), por lo que el modelo, en el mejor de los casos, aprende a generalizar el mismo tipo de señal que el diccionario — no puede conceptualmente "superarlo" con este criterio de evaluación.
- **Patrones de resiliencia:** al depender de un servicio externo real (Google Gemini Embedding), aplican Timeout explícito, Retry acotado con backoff exponencial y Circuit Breaker — evaluados en detalle en `ADR-004`, reutilizando los mismos patrones ya exigidos como regla para las fuentes RSS en `docs/architecture.md`, sección 8.
### Criterios de aceptación (Gherkin)
 
```gherkin
Escenario: Entrenamiento exitoso con datos suficientes
  Dado que existe un volumen mínimo de noticias ya evaluadas por el método de diccionario (umbral configurable — valor propuesto: 1.000 noticias, pendiente de validación por el equipo)
  Cuando el administrador envía POST a /api/v1/trainings
  Entonces el sistema responde con código HTTP 201
  Y el sistema genera los embeddings de las noticias de entrenamiento (Google Gemini Embedding), entrena el regresor localmente y genera una nueva versión del modelo
  Y esa versión queda registrada en la tabla de metadatos con un identificador único, la fecha de entrenamiento y las métricas de evaluación (MAE contra diccionario)
 
Escenario: Entrenamiento con datos insuficientes
  Dado que el volumen de noticias evaluadas no alcanza el umbral mínimo configurado
  Cuando el administrador envía POST a /api/v1/trainings
  Entonces el sistema responde con código HTTP 409
  Y el modelo de ML activo (si existe una versión previa) no se ve afectado
 
Escenario: Fallo del servicio externo de embeddings durante el entrenamiento
  Dado que el servicio de Google Gemini Embedding no responde o falla durante el proceso de entrenamiento
  Cuando el sistema intenta generar los vectores de embeddings para el conjunto de entrenamiento
  Entonces el sistema aplica Retry acotado con backoff exponencial (ver ADR-004)
  Y si el fallo persiste tras agotar los reintentos, el entrenamiento se cancela sin afectar el modelo activo previo
  Y el sistema responde con un código de error apropiado (p. ej. 502 o 503) indicando que el entrenamiento no pudo completarse
  Y el incidente queda registrado en el log del sistema
```
 
**Estado de implementación (2026-10-19):** implementada en la rama `feature/cierre-sprint`, pendiente de revisión en el PR y de ratificación del equipo. `POST /api/v1/trainings` responde 201, 409 (`DATOS_INSUFICIENTES`), 502 (`SERVICIO_EMBEDDINGS_NO_DISPONIBLE`, Gemini falló tras los reintentos) o 503 (`ML_NO_CONFIGURADO`, falta `GEMINI_API_KEY`). Los parámetros concretos están en `ADR-004`, punto 8. Las pruebas usan siempre un servicio de embeddings simulado (DoD). Para activar el camino de ML en el cálculo de humor (HU-SENT-002-v3) se necesitan la clave de Gemini del equipo y un primer entrenamiento.

**Nota de grounding:** el PDF no exige ni describe un modelo de ML en ningún punto; solo lo permite como una de las opciones válidas para el algoritmo de sentimiento ("basado en diccionario, LLM u otro método justificado", Objetivos específicos punto 2). La arquitectura completa de esta historia fue decidida por el equipo, con el detalle completo de alternativas evaluadas y trade-offs en `ADR-004-arquitectura-modelo-ml-sentimiento.md`.
 
### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas unitarias del entrenamiento usando un dataset de fixture pequeño y determinista, con el servicio de embeddings **mockeado** (nunca llamadas reales a Google Gemini Embedding ni entrenamiento con datos reales de producción en el pipeline de CI) — incluye el caso de fallo/timeout del servicio de embeddings mockeado.
- Documentación del criterio de evaluación (MAE contra diccionario) y de su limitación metodológica en el resultado de cada entrenamiento.
- Prueba de que un entrenamiento con datos insuficientes no afecta al modelo activo previo.
---
 
## HU-SENT-007 — Fallback determinista con diccionario
 
**Estado:** **Deprecada (2026-10-18)** — reemplazada por **HU-SENT-007-v2** (ver más abajo), que fija cómo se compara cada término con el texto. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** calcular el humor de una noticia mediante el método determinista de diccionario — promedio simple de los valores de los términos evaluables coincidentes, más un indicador de polarización — según lo definido en `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`,
**para** disponer siempre de un valor de humor calculable, incluso cuando el modelo de ML no esté disponible, no esté entrenado todavía, o falle (ver HU-SENT-002-v3).
 
**Prioridad:** Alta
**Estimación (Planning Poker P3):** 2 puntos
**Depende de contrato de API:** No expone endpoint propio — es un servicio interno invocado por HU-SENT-002-v3 (cálculo automático tras captura) y por HU-SENT-005 (endpoint de análisis de texto arbitrario).
 
### Criterios de aceptación (Gherkin)
 
```gherkin
Escenario: Cálculo con dos términos de signos opuestos (ilustra la limitación conocida del promedio simple)
  Dado que el diccionario contiene el término "guerra" con valor -8 y el término "victoria" con valor +6
  Y una noticia cuyo texto contiene exactamente esos dos términos evaluables y ningún otro
  Cuando el sistema calcula su humor
  Entonces valor_humor = (-8 + 6) / 2 = -1.0
  Y polarizacion_terminos = desviación estándar de [-8, 6] = 7.0
  Y este resultado documenta explícitamente la limitación conocida (instrucciones del proyecto, sección 11): un promedio casi neutro (-1.0) puede ocultar una noticia con términos fuertemente opuestos, señal que solo queda visible a través de polarizacion_terminos
 
Escenario: Noticia sin términos evaluables coincidentes
  Dado una noticia cuyo texto no contiene ningún término del diccionario
  Cuando el sistema calcula su humor
  Entonces valor_humor se registra como NULL
  Y cantidad_terminos_evaluados = 0
 
Escenario: Coincidencia de un único término
  Dado una noticia cuyo texto contiene exactamente el término "victoria" con valor +6 y ningún otro término evaluable
  Cuando el sistema calcula su humor
  Entonces valor_humor = 6.0
  Y polarizacion_terminos = 0.0 (desviación estándar de un único valor)
 
Escenario: Término que aparece más de una vez en el mismo texto
  Dado que el diccionario contiene el término "crisis" con valor -6
  Y una noticia cuyo texto contiene la palabra "crisis" tres veces y ningún otro término evaluable
  Cuando el sistema calcula su humor
  Entonces el término "crisis" se cuenta una única vez para el promedio (n=1), no tres
  Y valor_humor = -6.0 (no se pondera por la cantidad de apariciones en el texto)
```
 
**Nota de grounding (algoritmo):** la fórmula (promedio simple, no suma) y el indicador complementario de polarización (desviación estándar) están decididos y justificados en detalle en `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`, conforme a la sección 11 de las instrucciones del proyecto.
 
**Divisor "n" del promedio:** `n` cuenta **términos únicos distintos** del diccionario que aparecen en el texto, no cada aparición individual. Justificación: contar apariciones repetidas dejaría que una noticia que menciona muchas veces la misma palabra (algo común por estilo de redacción periodística, no necesariamente porque el evento sea más intenso) pesara desproporcionadamente en el promedio, distorsionando el resultado por frecuencia de mención en vez de por contenido real evaluado.
 
### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Prueba unitaria que reproduce exactamente el escenario numérico documentado (valor_humor=-1.0, polarizacion_terminos=7.0) — determinista, sin mocks de red ni de modelo ML, 100% verificable.
- Prueba del caso de cero términos coincidentes (valor_humor=NULL).
- Prueba del caso de término repetido varias veces en el mismo texto (ver Escenario 4): confirma que se cuenta como término único (n=1), no por cantidad de apariciones.
---
 
## HU-SENT-007-v2 — Fallback determinista con diccionario

**Estado:** **Deprecada (2026-10-19)** — reemplazada por **HU-SENT-007-v3** (ver más abajo), que incorpora la lematización. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** calcular el humor de una noticia mediante el método determinista de diccionario — promedio simple de los valores de los términos evaluables coincidentes, más un indicador de polarización — según lo definido en `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`, con una regla explícita para decidir cuándo un término coincide con el texto,
**para** disponer siempre de un valor de humor calculable y reproducible, incluso cuando el modelo de ML no esté disponible, no esté entrenado todavía, o falle (ver HU-SENT-002-v3).

**Prioridad:** Alta
**Estimación (Planning Poker P3):** 2 puntos *(heredada de HU-SENT-007; la regla de comparación agrega poco esfuerzo, pero el equipo debe revalidar la cifra: es un punto de partida, no un valor definitivo)*
**Depende de contrato de API:** No expone endpoint propio — es un servicio interno invocado por HU-SENT-002-v3 (cálculo automático tras captura) y por HU-SENT-005 (endpoint de análisis de texto arbitrario).
**Variante del algoritmo:** promedio simple de términos únicos (`ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`).

**Qué cambia respecto de HU-SENT-007** (decisión de equipo del 2026-10-18): HU-SENT-007 no fijaba cómo se decide que un término "aparece" en el texto. Se fija así:

1. **Palabra o frase completa.** "guerra" no coincide con "guerrilla" ni con "posguerra"; en inglés, "war" no coincide con "award" ni "toward". Se admiten términos de varias palabras ("acuerdo de paz").
2. **Sin distinguir mayúsculas.** Los títulos de los feeds en inglés usan mayúscula en cada palabra.
3. **Sin distinguir tildes, conservando la ñ.** "POLITICA" coincide con "política"; "pena" no coincide con "peña".
4. **Sin lematización.** Singular y plural son términos distintos: para contar "guerras" hay que cargarlo en el diccionario además de "guerra". Se descartó un lematizador (spaCy o NLTK) porque agrega una dependencia fuera del stack aprobado y requeriría su propio ADR.
5. **Texto evaluado:** título y contenido de la noticia, sin etiquetas HTML.
6. **Términos iguales al normalizar.** El diccionario permite cargar "política" y "politica" por separado (HU-SENT-001 compara la palabra literal). Si ambos existen en el mismo idioma, solo cuenta el de menor id, para no contar dos veces la misma palabra del texto.

### Criterios de aceptación (Gherkin)

Se mantienen los 4 escenarios de HU-SENT-007 (signos opuestos, sin coincidencias, un único término y término repetido) y se agregan:

```gherkin
Escenario: Palabra contenida dentro de otra
  Dado que el diccionario contiene "guerra" (es, -8)
  Y una noticia cuyo texto contiene "guerrilla" y no contiene "guerra"
  Cuando el sistema calcula su humor
  Entonces valor_humor = NULL y cantidad_terminos_evaluados = 0

Escenario: Mayúsculas y tildes
  Dado que el diccionario contiene "política" (es, -2) y "crisis económica" (es, -7)
  Y una noticia cuyo texto contiene "POLITICA y Crisis Economica"
  Cuando el sistema calcula su humor
  Entonces valor_humor = -4.5 y cantidad_terminos_evaluados = 2

Escenario: La ñ distingue palabras
  Dado que el diccionario contiene "peña" (es, 3)
  Y una noticia cuyo texto contiene "pena" y no contiene "peña"
  Cuando el sistema calcula su humor
  Entonces valor_humor = NULL

Escenario: Plural no cargado en el diccionario
  Dado que el diccionario contiene "guerra" (es, -8) pero no "guerras"
  Y una noticia cuyo texto contiene "guerras" y ningún otro término
  Cuando el sistema calcula su humor
  Entonces valor_humor = NULL

Escenario: Términos que resultan iguales al normalizar
  Dado que el diccionario contiene "política" (es, -2, creado primero) y "politica" (es, -4)
  Y una noticia cuyo texto contiene "política"
  Cuando el sistema calcula su humor
  Entonces valor_humor = -2.0 y cantidad_terminos_evaluados = 1

Escenario: Etiquetas HTML en el resumen del feed
  Dado que el diccionario contiene "acuerdo de paz" (es, 7)
  Y una noticia cuyo contenido es "<p>Hubo un <b>acuerdo de paz</b> histórico</p>"
  Cuando el sistema calcula su humor
  Entonces valor_humor = 7.0
```

**Nota de grounding:** la fórmula y el divisor `n` (términos únicos) no cambian; siguen `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md` y la sección 11 de las instrucciones del proyecto. El indicador de polarización sigue a cargo de HU-SENT-003.

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Las pruebas de HU-SENT-007 (escenario numérico -1.0 / 7.0, cero coincidencias, término repetido) siguen pasando.
- Una prueba unitaria por cada escenario nuevo, sin mocks de red ni de modelo ML.
- La carga del diccionario real incluye las formas plurales que el equipo considere necesarias.

---

## HU-SENT-007-v4 — Fallback determinista con diccionario (mínimo de términos)

**Reemplaza a:** HU-SENT-007-v3 (Deprecada). **Qué cambia:** una noticia necesita un mínimo de términos únicos del diccionario (parámetro `minimo_terminos_humor` de `/config`, valor inicial 2) para recibir humor por este método. Con menos, se guarda sin humor y con `motivo_exclusion = "minimo_terminos"`. El resto de la historia (comparación por forma y lema, idioma, frases, HTML) no cambia. **Por qué:** con los datos del 2026-11-11, 466 noticias se calculaban con un solo término y casos como *outstanding* (+10) decidían el humor de toda la noticia. Decisión de la PO del 2026-11-11; ADR-003, punto 7.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** calcular el humor de una noticia por el método de diccionario solo cuando contiene al menos N términos únicos del diccionario,
**para** que ningún término aislado, quizás usado en otro sentido, decida el humor de toda la noticia.

**Prioridad:** Alta
**Estimación relativa:** S *(punto de partida propuesto por el agente PO/Arquitecto, sujeto a Planning Poker)*
**Depende de contrato de API:** Sí, solo por el parámetro: `GET`/`PUT /api/v1/config` (`contrato-canales-fuentes-rss.openapi.yaml` v1.9.0, campo `minimo_terminos_humor`). La noticia expone `motivo_exclusion` en `GET /api/v1/news/{id}` (`contrato-noticias.openapi.yaml` v1.3.0).
**Variante del algoritmo:** promedio simple de términos únicos más polarización (ADR-003, puntos 1 y 2), con la comparación del punto 5 y el mínimo del punto 7.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-SENT-007-v3, evaluados con mínimo 1. Se agregan:

```gherkin
Escenario: Noticia con menos términos que el mínimo
  Dado que el mínimo de términos es 2 y el diccionario contiene "guerra" (es, -4)
  Y una noticia en español cuyo texto solo contiene "guerra"
  Cuando el sistema calcula su humor por diccionario
  Entonces valor_humor es null, cantidad_terminos_evaluados = 1 y motivo_exclusion = "minimo_terminos"
  Y se registra 1 coincidencia, que no cuenta en la nube de palabras

Escenario: Noticia que alcanza el mínimo
  Dado que el mínimo es 2 y el diccionario contiene "guerra" (es, -4) y "crisis" (es, -6)
  Cuando el sistema calcula el humor de "Guerra y crisis en la frontera"
  Entonces valor_humor = -5.0 y motivo_exclusion es null

Escenario: Noticia sin términos
  Dado que el mínimo es 2
  Cuando el sistema calcula el humor de una noticia sin ningún término del diccionario
  Entonces valor_humor es null y motivo_exclusion es null

Escenario: El mínimo no aplica al modelo de ML
  Dado que hay un modelo de ML activo que responde 3.0 y el mínimo es 2
  Cuando el sistema calcula el humor de una noticia con 1 término
  Entonces metodo_calculo = "ml" y valor_humor = 3.0

Escenario: Cambio del mínimo
  Cuando el administrador cambia minimo_terminos_humor de 2 a 3 con PUT /api/v1/config
  Entonces las noticias calculadas por diccionario quedan marcadas para recálculo
  Y si envía el mismo valor, no se marca ninguna

Escenario: Mínimo inválido
  Cuando se envía PUT /api/v1/config con minimo_terminos_humor = 0
  Entonces el sistema responde con código HTTP 400
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Migración `a9d3f1c7e5b2`: columna `noticias.motivo_exclusion`, parámetro inicial 2 y recálculo de las noticias calculadas por diccionario.
- Pruebas de los 6 escenarios en `src/tests/test_relevancia_noticias.py`, sin red ni modelo real.
- El campo se edita en el panel de Parámetros (HU-ADMIN-001-v2).

**Estado de implementación (2026-11-11):** implementada en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR y de ratificación del equipo.

---

## HU-SENT-007-v3 — Fallback determinista con diccionario (comparación por lema)

**Estado:** **Deprecada (2026-11-11)** — reemplazada por **HU-SENT-007-v4** (ver arriba), que agrega el mínimo de términos por noticia. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia Técnica / Enabler Story *(el actor es el propio sistema)*
**Como** sistema HumWorld,
**quiero** calcular el humor de una noticia por el método determinista de diccionario, comparando cada palabra del texto con los términos por su forma y, si ningún término tiene esa forma, por su lema,
**para** que las flexiones de un término (plurales, conjugaciones) cuenten sin tener que cargarlas una por una, manteniendo un valor de humor siempre calculable y reproducible.

**Prioridad:** Alta
**Estimación relativa:** M *(punto de partida propuesto por el agente PO/Arquitecto, sujeto a Planning Poker: agrega una dependencia nueva, la detección de idioma y el recálculo de las noticias)*
**Depende de contrato de API:** No expone endpoint propio. Servicio interno invocado por HU-SENT-002-v3 y HU-SENT-005; `POST /api/v1/sentiment` no cambia de contrato.
**Variante del algoritmo:** promedio simple de términos únicos más polarización (`ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`, puntos 1 y 2); regla de comparación del punto 5.

**Qué cambia respecto de HU-SENT-007-v2** (decisión de la PO del 2026-10-19, por sugerencia del profesor):

1. La regla 4 ("sin lematización") se reemplaza: se lematiza el texto de la noticia con spaCy y se compara cada palabra primero por forma y luego por lema. Los términos del diccionario no se lematizan; los nuevos se cargan en su forma base.
2. Cada palabra del texto aporta como máximo un término; la forma exacta tiene prioridad sobre el lema.
3. Las frases coinciden por forma o por la secuencia de lemas.
4. Si la noticia no trae idioma, se detecta y se guarda en `idioma_detectado`; con idioma conocido solo se evalúa su diccionario. Si no se puede decidir, se evalúan ambos.
5. Se mantienen las reglas 1, 2, 3, 5 y 6 de HU-SENT-007-v2: palabra completa, sin mayúsculas, sin tildes salvo la ñ, sin HTML y, ante formas iguales, el término de menor id.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-SENT-007 y de HU-SENT-007-v2, salvo "Plural no cargado en el diccionario", que se reemplaza por el primero de esta lista:

```gherkin
Escenario: Plural no cargado en el diccionario
  Dado que el diccionario contiene "guerra" (es, -8) pero no "guerras"
  Y una noticia cuyo texto contiene "guerras" y ningún otro término
  Cuando el sistema calcula su humor
  Entonces valor_humor = -8.0 y cantidad_terminos_evaluados = 1

Escenario: Verbo conjugado
  Dado que el diccionario contiene "morir" (es, -7)
  Y una noticia cuyo texto es "Murieron diez personas"
  Cuando el sistema calcula su humor
  Entonces valor_humor = -7.0 y cantidad_terminos_evaluados = 1

Escenario: Forma exacta con prioridad sobre el lema
  Dado que el diccionario contiene "abandon" (en, -2) y "abandoned" (en, -3)
  Y una noticia cuyo texto es "They abandoned the plan"
  Cuando el sistema calcula su humor
  Entonces solo coincide "abandoned" y valor_humor = -3.0

Escenario: Frase con palabras flexionadas
  Dado que el diccionario contiene "acuerdo de paz" (es, 7)
  Y una noticia cuyo texto es "Firmaron acuerdos de paz"
  Cuando el sistema calcula su humor
  Entonces valor_humor = 7.0

Escenario: Idioma detectado
  Dado que el diccionario contiene "crisis" (es, -6) y "crisis" (en, -4)
  Y una noticia sin idioma cuyo texto es "La crisis de los mercados se agrava en toda la región"
  Cuando el sistema calcula su humor
  Entonces idioma_detectado = "es"
  Y valor_humor = -6.0 y cantidad_terminos_evaluados = 1

Escenario: Idioma no decidible
  Dado una noticia sin idioma cuyo texto es "guerra and peace"
  Cuando el sistema calcula su humor
  Entonces idioma_detectado queda NULL y se evalúan los términos de ambos idiomas

Escenario: Lematizador no disponible con lematización obligatoria
  Dado que el modelo de spaCy de un idioma no está instalado
  Y LEMATIZACION_OBLIGATORIA = true (valor por defecto)
  Cuando arranca la API
  Entonces la API no arranca y el log indica qué modelo falta y cómo instalarlo

Escenario: Lematizador no disponible en modo de desarrollo
  Dado que el modelo de spaCy de un idioma no está instalado
  Y LEMATIZACION_OBLIGATORIA = false
  Cuando el sistema calcula el humor de una noticia en ese idioma
  Entonces la comparación es por forma exacta (HU-SENT-007-v2) y el cálculo no falla

Escenario: Estado del lematizador
  Cuando se envía GET a /api/v1/health
  Entonces el cuerpo incluye "lematizador": {"es": "ok", "en": "ok"} si ambos modelos están cargados
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas con los modelos reales de spaCy (son locales y deterministas, no requieren mocks de red) para cada escenario, más la prueba de degradación sin modelo.
- Migración `e1f4a8c2b6d9` que marca para recálculo las noticias calculadas por diccionario.
- Medición de rendimiento del barrido con el diccionario real (resultado en ADR-003, punto 5).
- Revisar con el equipo los términos del diccionario en español que estén en forma flexionada y podrían pasar a su forma base.

---

## HU-SENT-009 — Exclusión de noticias no relevantes para el humor

**Tipo:** Historia de Usuario
**Como** administrador del sistema,
**quiero** mantener una lista de palabras o frases que, si aparecen en el título de una noticia, la dejen fuera del cálculo de humor, y ver cuántas noticias quedan fuera y por qué,
**para** que noticias que no reflejan el ánimo del mundo (sorteos, horóscopo, pasatiempos) no distorsionen el mapa, la nube ni el listado.

**Origen:** caso observado el 2026-11-11 (resultados de una lotería con humor +8 por *ganador* y *ganó*). Se apoya en PDF §2, objetivo general ("determine el humor… predominante") y §4.2.2 (mantenimiento de los datos del cálculo desde la aplicación). Decisión de la PO del 2026-11-11; ADR-003, punto 7.
**Prioridad:** Media
**Estimación relativa:** M *(punto de partida propuesto por el agente PO/Arquitecto, sujeto a Planning Poker)*
**Depende de contrato de API:** Sí — `GET`/`POST /api/v1/exclusions` y `DELETE /api/v1/exclusions/{id}` (`contrato-sentimiento-diccionario.openapi.yaml` v1.4.0) y `GET /api/v1/news/statistics` (`contrato-noticias.openapi.yaml` v1.3.0).
**Variante del algoritmo:** no calcula humor; decide si una noticia se evalúa (ADR-003, punto 7). Aplica con diccionario y con ML.

**Decisiones:**
1. Se compara contra el **título**, por palabra o frase completa, sin mayúsculas ni tildes y sin lematizar ("sorteos" no coincide con "sorteo").
2. La noticia excluida se guarda, sin humor, sin coincidencias y con `motivo_exclusion = "palabra_exclusion"`.
3. Dos entradas que solo difieren en mayúsculas, tildes o espacios son la misma (409).
4. Lista inicial propuesta, a revisar por el equipo: lotería, sorteo, baloto, horóscopo, crucigrama, sudoku, lottery, powerball, mega millions, horoscope, crossword, wordle.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Noticia excluida por su título
  Dado que la lista contiene "lotería"
  Cuando el sistema calcula el humor de "LOTERIA del Quindío: número ganador"
  Entonces valor_humor es null, no se registran coincidencias y motivo_exclusion = "palabra_exclusion"

Escenario: La exclusión aplica también con el modelo de ML
  Dado que hay un modelo de ML activo y la lista contiene "horoscope"
  Cuando el sistema calcula el humor de "Your horoscope for today"
  Entonces valor_humor es null y motivo_exclusion = "palabra_exclusion"

Escenario: Palabra completa
  Dado que la lista contiene "sorteo"
  Cuando el título es "Los sorteos de la semana"
  Entonces la noticia no se excluye

Escenario: Alta y baja de una palabra
  Cuando el administrador envía POST /api/v1/exclusions con palabra = "  Mega   Millions "
  Entonces el sistema responde 201 con palabra = "mega millions"
  Y las noticias calculadas por diccionario quedan marcadas para recálculo
  Y al enviar DELETE /api/v1/exclusions/{id}, responde 204 y vuelve a marcarlas

Escenario: Palabra duplicada o inválida
  Dado que la lista contiene "lotería"
  Cuando se envía POST con "LOTERIA"
  Entonces el sistema responde 409 con codigo "PALABRA_DUPLICADA"
  Y con una palabra vacía, sin letras ni números o de más de 100 caracteres responde 400

Escenario: Cobertura de noticias
  Dado 5 noticias: 1 con humor, 1 sin términos, 1 bajo el mínimo, 1 excluida por la lista y 1 pendiente
  Cuando se envía GET /api/v1/news/statistics
  Entonces responde total = 5 y 1 en cada categoría, junto con el mínimo vigente

Escenario: Las noticias sin humor no cuentan en la nube
  Dado una noticia excluida o bajo el mínimo con coincidencias registradas
  Cuando se consulta GET /api/v1/dashboards/word-cloud
  Entonces sus términos no suman peso
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Migración `a9d3f1c7e5b2` con la tabla `palabras_exclusion` y la lista inicial.
- Pruebas de los escenarios en `src/tests/test_relevancia_noticias.py` y del panel en `frontend/src/pantallas/Administracion.test.jsx`.
- Panel de Parámetros con la lista editable y la cobertura (HU-ADMIN-001-v2), validado visualmente.
- Revisión de la lista inicial por el equipo.

**Estado de implementación (2026-11-11):** implementada en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR y de ratificación del equipo.

---

## HU-SENT-010 — Ver y probar el modelo de ML activo

**Tipo:** Historia de Usuario
**Como** administrador del sistema,
**quiero** ver en el panel qué modelo de ML está activo, con cuántas noticias se entrenó y cuánto mejora frente a adivinar, y probarlo con un titular comparándolo con el diccionario,
**para** saber si el modelo sirve antes de dejarlo activo y poder mostrar en vivo qué aporta frente al método de diccionario.

**Prioridad:** Media
**Estimación relativa:** M *(orientativa: dos endpoints de lectura sobre servicios ya existentes, dos columnas nuevas y una pestaña del panel. El equipo debe validarla con Planning Poker)*
**Depende de contrato de API:** Sí — `contrato-sentimiento-diccionario.openapi.yaml` **v1.7.0**: `GET /api/v1/trainings/active`, `POST /api/v1/trainings/active/predictions` y los campos `cantidad_noticias` y `mae_referencia` de `ModeloSentimiento`. Reutiliza `POST /api/v1/sentiment` (HU-SENT-005-v2) para el lado del diccionario.
**Variante del algoritmo:** muestra las dos variantes sin modificarlas: promedio simple de términos únicos (HU-SENT-007-v4, ADR-003) y Ridge sobre TF-IDF (ADR-007). La comparación usa el texto tal cual: no aplica la lista de exclusión ni el mínimo de términos.
**Origen:** decisión de la PO del 2026-11-17, tras el primer entrenamiento real del modelo local (MAE 1,33 frente a 2,00 de la referencia), al constatar que el panel solo mostraba la versión y el MAE. ADR-004, punto 6, ya indicaba que el valor del modelo se observa "revisando casos de desacuerdo entre ambos métodos".

**Ubicación:** Administración → pestaña Modelo ML (opcional en HU-ADMIN-004), con dos bloques: "1. Modelo activo" y "2. Probar el modelo".

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Tarjeta del modelo activo
  Dado que existe un modelo activo entrenado con 1.565 noticias, MAE 1,334 y MAE de referencia 2,002
  Cuando el administrador abre la pestaña Modelo ML
  Entonces ve la fecha de la versión activa, "1565" noticias usadas, el error del modelo "1.33", el de adivinar la media "2.00"
  Y el error frente a adivinar "−33 %", calculado como 1 − MAE / MAE de referencia y redondeado al entero

Escenario: Sin modelo activo
  Dado que no existe un modelo activo
  Cuando el administrador abre la pestaña Modelo ML
  Entonces GET /api/v1/trainings/active responde 404 con codigo MODELO_NO_ACTIVO
  Y el panel indica que todo el humor se calcula con el diccionario
  Y el botón "Comparar" está deshabilitado

Escenario: Modelo entrenado antes de guardar las métricas
  Dado un modelo activo sin cantidad_noticias ni mae_referencia (null)
  Cuando el administrador abre la pestaña Modelo ML
  Entonces esos datos y la mejora se muestran como "Sin dato"

Escenario: Al entrenar, la tarjeta se actualiza
  Cuando el administrador entrena una versión nueva (HU-SENT-006-v2)
  Entonces la tarjeta muestra la nueva versión sin recargar la página

Escenario: Comparar diccionario y modelo
  Dado un modelo activo
  Cuando el administrador escribe "acuerdo de paz" y pulsa "Comparar"
  Entonces el panel muestra lado a lado el humor del diccionario, con sus palabras y valores, y el humor del modelo
  Y no se persiste ninguna noticia ni predicción

Escenario: Texto sin palabras del diccionario
  Dado un modelo activo
  Cuando el administrador compara un texto sin palabras del diccionario
  Entonces el lado del diccionario muestra "Sin humor" y explica que no encontró palabras
  Y el lado del modelo muestra un valor entre -10 y +10

Escenario: Texto inválido
  Cuando se envía POST /api/v1/trainings/active/predictions con un texto vacío, solo espacios o de más de 5.000 caracteres
  Entonces la API responde 400 con codigo DATOS_INVALIDOS

Escenario: Modelo activo inutilizable
  Dado que el modelo activo es incompatible con ADR-007 o su archivo no se puede leer
  Cuando se envía POST /api/v1/trainings/active/predictions
  Entonces la API responde 404 con codigo MODELO_NO_ACTIVO
  Y el panel muestra el mensaje de la API
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Migración `c4d9e7a1b2f5` (columnas nullable `cantidad_noticias` y `mae_referencia`), con `upgrade()` y `downgrade()`.
- Pruebas de backend de los dos endpoints (200, 400, 404) con un modelo TF-IDF real y pequeño; prueba de que la predicción no persiste nada.
- Pruebas del panel con la API simulada: tarjeta con y sin modelo, "Sin dato", comparación, texto sin palabras y error.
- Validado visualmente en al menos una resolución de escritorio y una de celular (comparación en una columna).
- Swagger y contrato v1.7.0 actualizados.

---

## Resumen de trazabilidad
 
| ID | Tipo | Prioridad | Puntos (P3) | Endpoint / mecanismo | Referencia PDF |
|---|---|---|---|---|---|
| HU-SENT-001 | **Deprecada** (ver HU-SENT-001-v2) | Alta | 5 | `/api/v1/dictionary` (CRUD) — ver `contrato-sentimiento-diccionario.openapi.yaml` | §4.2.2, §10.2 |
| HU-SENT-001-v2 | **Deprecada** (ver HU-SENT-001-v3) | Alta | 5 | `/api/v1/dictionary` (CRUD, listado paginado v1.2.0) — ver `contrato-sentimiento-diccionario.openapi.yaml` | §4.2.2, §10.2 |
| HU-SENT-001-v3 | Historia de Usuario | Media | S (propuesta) | `/api/v1/dictionary` (CRUD; listado paginado con filtros de idioma y valor, v1.5.0) — ver `contrato-sentimiento-diccionario.openapi.yaml` | §4.2.2 |
| HU-SENT-002-v3 | **Deprecada** (ver HU-SENT-002-v4) | Alta | 5 | Interno — Gemini Embedding + Circuit Breaker en el camino de ML | §4.2.4, Objetivos específicos #2 |
| HU-SENT-002-v4 | **Deprecada** (ver HU-SENT-002-v5) | Alta | S | Interno — el modelo de ML calculaba todas las noticias no excluidas | §4.2.4, Objetivos específicos #2 |
| HU-SENT-002-v5 | Enabler Story | Alta | S (propuesta) | Interno — diccionario si alcanza el mínimo de términos; modelo de ML local (ADR-007) solo bajo el mínimo; recálculo de diccionario y ML tras cambios del diccionario; migración `e7f2a9c1d3b4` | §4.2.4, Objetivos específicos #2 |
| HU-SENT-003 | Enabler Story | Alta | 3 | Extiende modelo `Noticia` | §4.2.4 |
| HU-SENT-004 | Historia de Usuario | Alta | 1 | `GET /api/v1/sentiment` — ver `contrato-sentimiento-diccionario.openapi.yaml` | §4.1, §10.2 |
| HU-SENT-005 | Historia de Usuario — **Deprecada**, reemplazada por HU-SENT-005-v2 | — | — | — | — |
| HU-SENT-005-v2 | Historia de Usuario | Media | 2 (por revalidar) | `POST /api/v1/sentiment` — ver `contrato-sentimiento-diccionario.openapi.yaml` (v1.3.0) | §10.2 |
| HU-SENT-006 | **Deprecada** (ver HU-SENT-006-v2) | Media | 5 | `POST /api/v1/trainings` — embeddings de Google Gemini + Ridge (ADR-004) | Objetivos específicos #2 (no detallado) |
| HU-SENT-006-v2 | **Deprecada** (ver HU-SENT-006-v3) | Media | M | `POST /api/v1/trainings` (contrato v1.7.0) | Objetivos específicos #2 |
| HU-SENT-006-v3 | Historia de Usuario | Media | S (propuesta) | `POST /api/v1/trainings` (sin cambio de contrato) + recálculo inmediato de las noticias que decide el modelo; barrido por lotes hasta vaciar la cola | Objetivos específicos #2, §4.2.4 |
| HU-SENT-007-v2 | **Deprecada** (ver HU-SENT-007-v3) | Alta | 2 | Interno (servicio compartido) — n = términos únicos; palabra completa, sin mayúsculas ni tildes (conserva ñ), sin lematización | §10.4, sección 11 instrucciones proyecto |
| HU-SENT-007-v3 | **Deprecada** (ver HU-SENT-007-v4) | Alta | M (propuesta) | Interno — comparación por forma y lema (spaCy), detección de idioma | §4.4, §10.4 |
| HU-SENT-007-v4 | Enabler Story | Alta | S (propuesta) | Interno + parámetro `minimo_terminos_humor` de `/config` — mínimo de términos únicos (2 por defecto) | §4.4, §10.4 |
| HU-SENT-009 | Historia de Usuario | Media | M (propuesta) | `/api/v1/exclusions` (GET, POST, DELETE) y `GET /api/v1/news/statistics` | §2, §4.2.2 |
| HU-SENT-010 | Historia de Usuario | Media | M (propuesta) | `GET /api/v1/trainings/active` y `POST /api/v1/trainings/active/predictions` (contrato v1.7.0) + `POST /sentiment`; pestaña Modelo ML | Objetivos específicos #2 (no detallado) |
 
## Tabla de control de versiones
 
| ID | Versión | Fecha/Sesión | Motivo del cambio |
|---|---|---|---|
| HU-SENT-001 a 007 | v1.0 | 2026-09-28 | Primera formalización detallada de las 7 historias de EPIC-SENT, a partir de los títulos ya oficializados en la hoja Backlog del Excel y de la estimación ya realizada en Planning Poker de P3. Se agregan Gherkin, DoD, contrato de API propuesto y notas de grounding para cada una. Se identifican y documentan explícitamente los puntos pendientes de decisión del equipo, en particular para HU-SENT-002-v2 y, sobre todo, HU-SENT-006 (arquitectura de ML no especificada en ningún documento fuente). |
| HU-SENT-002-v2, HU-SENT-007 | v1.1 | 2026-09-28 (segunda sesión del día) | Se cierran 2 de los puntos pendientes de v1.0: **HU-SENT-002-v2** queda con mecanismo de disparo confirmado (síncrono + Timeout explícito con fallback automático a diccionario + job de barrido de respaldo, reutilizando el scheduler ya usado por EPIC-RSS, sin infraestructura de cola de mensajes nueva) y nuevos escenarios Gherkin de timeout y de barrido; **HU-SENT-007** queda con el divisor "n" del promedio confirmado como términos únicos distintos, con nuevo escenario Gherkin de término repetido. HU-SENT-006 queda explícitamente fuera de esta sesión de cierre — sus 7 puntos abiertos requieren su propio ADR. |
| HU-SENT-006, HU-SENT-002-v2 | v1.2 | 2026-09-28 (tercera sesión del día) | Se cierra el último punto pendiente de EPIC-SENT: **HU-SENT-006** queda completamente resuelta en sesión de trabajo dedicada — se reclasifica de Enabler Story a Historia de Usuario (actor = administrador, disparo manual), se define el contrato `POST /api/v1/trainings`, y se documentan las 7 decisiones de arquitectura del modelo de ML (embeddings externos vía Google Gemini Embedding + regresor local scikit-learn, umbral de datos configurable, versionado en MySQL, evaluación por MAE contra diccionario, patrones de resiliencia) en el nuevo `ADR-004-arquitectura-modelo-ml-sentimiento.md`, con sus alternativas y trade-offs. Se actualiza **HU-SENT-002-v2** en consecuencia: el camino de ML ahora invoca un servicio externo real, por lo que el Timeout/fallback ya definido en v1.1 pasa de ser una salvaguarda preventiva a ser el mecanismo de protección efectivo. Con esto, las 7 historias de EPIC-SENT quedan sin puntos de decisión arquitectónica abiertos (quedan solo parámetros de configuración a fijar con datos reales: timeout exacto, periodicidad del barrido, umbral mínimo de entrenamiento). |
| HU-SENT-002-v2, HU-SENT-006 | v1.3 | 2026-09-28 (cuarta sesión del día) | Se fijan **valores propuestos** (no definitivos) para los 3 parámetros de configuración que quedaban abiertos desde v1.2, a partir de la estimación del equipo de ~50 fuentes RSS activas y de heurísticas generales de ingeniería (no de ningún dato del PDF): **HU-SENT-002-v2** → timeout de la llamada a Google Gemini Embedding = 3 segundos, periodicidad del job de barrido = cada 30 minutos; **HU-SENT-006** → umbral mínimo de entrenamiento = 1.000 noticias evaluadas por diccionario. Los tres valores quedan pendientes de ratificación por el equipo, con el mismo tratamiento que una estimación de Planning Poker (punto de partida, no valor definitivo). Actualizados en espejo en `ADR-004-arquitectura-modelo-ml-sentimiento.md` (v1.1) y `HU-RSS-captura.md` (v1.9, periodicidad del cron de captura). |
| Todas (HU-SENT-002-v2, HU-SENT-003, HU-SENT-006, HU-SENT-007) | v1.4 (editorial) | 2026-09-29 | Limpieza editorial: se retiran los bloques de comentario en formato cita ("— CONFIRMADO/A (decisión del equipo, sesión...)", "Valores propuestos (PO/Arquitecto, sesión..., pendientes de ratificación)", "Actualización (sesión...)") y se integra su contenido técnico como texto normal del documento, sin narrar el proceso de decisión turno a turno. No cambia ninguna decisión, valor propuesto, criterio de aceptación ni alcance — solo la forma en que se presenta. El historial de sesiones/fechas queda concentrado en esta tabla, que es donde la sección 3 de las instrucciones del proyecto exige la trazabilidad. |
| HU-SENT-001, HU-SENT-004, HU-SENT-005, HU-SENT-006 | v1.5 | 2026-09-29 | Se crea `contrato-sentimiento-diccionario.openapi.yaml` (v1.0.0), el primer contrato OpenSpec de EPIC-SENT. Se actualizan los campos "Depende de contrato de API" de estas 4 historias y la tabla de "Resumen de trazabilidad", que dejan de decir "recurso nuevo, no existe todavía en ningún contrato" y pasan a referenciar el contrato ya creado. Sin cambios en el alcance, los criterios de aceptación ni los valores propuestos de ninguna historia. |
| HU-SENT-002-v2 → HU-SENT-002-v3, HU-SENT-003 | v1.6 | 2026-10-18 | Decisiones de equipo durante la implementación del OpenSpec "Cálculo híbrido de humor": (1) el barrido usa `metodo_calculo IS NULL` como marca de pendiente, porque con `valor_humor IS NULL` reprocesaría indefinidamente las noticias sin términos coincidentes; (2) toda alta, modificación o baja de un término marca para recálculo las noticias calculadas por diccionario (cierra el punto pendiente 2 de HU-SENT-008). HU-SENT-002-v2 queda Deprecada y se crea HU-SENT-002-v3 con 5 escenarios nuevos. Se corrige la nota de uso adicional de HU-SENT-003 y se actualizan las referencias de HU-SENT-003 a HU-SENT-007 y de la tabla de trazabilidad. Sin cambios en el contrato de `/dictionary`. |
| HU-SENT-007 → HU-SENT-007-v2 | v1.7 | 2026-10-18 | Decisión de equipo: se fija la regla de comparación de términos que HU-SENT-007 no definía (palabra o frase completa; sin distinguir mayúsculas ni tildes, conservando la ñ; sin lematización; texto sin HTML; términos iguales al normalizar cuentan una vez). HU-SENT-007 queda Deprecada y se crea HU-SENT-007-v2 con 6 escenarios nuevos. Sin cambios en la fórmula ni en el divisor n. |
| HU-SENT-003, HU-SENT-005 | v1.8 | 2026-10-19 | Implementación de HU-SENT-003 y HU-SENT-005 (rama `feature/polarizacion-analisis`): se resuelve el pendiente de HU-SENT-003 sobre el campo de polarización (`polarizacion_terminos`, float nullable, desviación estándar poblacional; migración `a7c3e9b5d1f4`) y se registra cómo quedó implementado `POST /api/v1/sentiment` (método de diccionario, sin persistencia, expone la polarización). Sin cambios en los criterios de aceptación. |
| HU-SENT-006, HU-SENT-002-v3 | v1.9 | 2026-10-19 | Implementación de HU-SENT-006 según ADR-004 (embeddings de Gemini + Ridge, versionado en `modelos_sentimiento`, MAE contra diccionario, Timeout + Retry acotado + Circuit Breaker). Se fija 502 para el fallo del servicio y 503 para la falta de clave. El camino de ML de HU-SENT-002-v3 pasa a usar el modelo activo y registra su versión en `noticias.modelo_sentimiento_id`. Sin cambios en los criterios de aceptación. |
| HU-SENT-007-v2 → HU-SENT-007-v3 | v1.10 | 2026-10-19 | Decisión de la PO, por sugerencia del profesor: comparación de términos por lema con spaCy (sobre el texto de la noticia, sin lematizar el diccionario) y detección de idioma. HU-SENT-007-v2 queda Deprecada. Se reemplaza el escenario "Plural no cargado en el diccionario" y se agregan 6 escenarios. Ver ADR-003, punto 5. |
| HU-SENT-007-v3 | v1.11 | 2026-10-20 | Ajuste antes de la ratificación del equipo: la falta de un modelo de spaCy deja de degradar en silencio. Por defecto la API no arranca (`LEMATIZACION_OBLIGATORIA=true`) y `/health` informa el estado de cada modelo; la degradación a forma exacta queda solo para desarrollo. Se reemplaza el escenario "Lematizador no disponible" por tres escenarios. |
| HU-SENT-001 → HU-SENT-001-v2 | v1.12 | 2026-10-20 | Decisión de la PO: `GET /api/v1/dictionary` pasa a estar paginado (10 por defecto, máximo 50) por el volumen de la carga inicial y el panel de administración. HU-SENT-001 queda Deprecada. Contrato v1.2.0. |
| HU-SENT-005 → HU-SENT-005-v2 | v1.13 | 2026-11-04 | Decisión de la PO tras la revisión del profesor: `POST /api/v1/sentiment` agrega `terminos` (palabra, idioma, valor) para explicar el valor de humor. HU-SENT-005 queda Deprecada. Contrato v1.3.0. Se coordina con HU-DASH-002-v3. |
| HU-SENT-007-v3 → HU-SENT-007-v4, HU-SENT-009 | v1.14 | 2026-11-11 | Decisión de la PO con los datos reales (466 noticias con un solo término; casos *outstanding* y lotería): mínimo de términos por noticia, configurable, con valor inicial 2 (HU-SENT-007-v4), y lista de exclusión por palabras del título con contador de cobertura (HU-SENT-009, nueva). HU-SENT-007-v3 queda Deprecada. ADR-003 v1.5; contratos canales-fuentes-rss v1.9.0, sentimiento-diccionario v1.4.0 y noticias v1.3.0. |
| HU-SENT-002-v3 | corrección | 2026-11-11 | Corrección de rendimiento detectada al recalcular 2.200 noticias: cada commit por noticia daba por vencidos los términos del diccionario y SQLAlchemy los recargaba uno por uno (unas 950 consultas por noticia con 1.000 términos; la API llegó al 142 % de CPU y dejó de responder). Los términos se separan de la sesión al cargarlos: 4 consultas por noticia. Prueba de regresión agregada. Sin cambios en los criterios de aceptación. |
| HU-SENT-007-v4 | corrección | 2026-11-11 | Corrección detectada por la PO en la explicación del humor: si el diccionario tenía el singular y el plural de una palabra ("award" y "awards") y la noticia traía ambos, se contaban como dos términos. Ahora cada lema cuenta una sola vez, como ya exigía el criterio de términos únicos. Pruebas agregadas en `test_lematizacion.py`; las noticias por diccionario se recalculan (migración `b7e2c4a9d1f3`). ADR-003 v1.6. Sin cambios en los criterios de aceptación. |
| HU-SENT-001-v2 → HU-SENT-001-v3 | v1.15 | 2026-11-12 | Decisión de la PO: `GET /api/v1/dictionary` agrega los filtros opcionales `idioma`, `valor_min` y `valor_max` (400 `RANGO_VALOR_INVALIDO` si el rango está invertido), y la pestaña Diccionario muestra la barra de búsqueda con esos filtros y, a su derecha, el botón "+ Agregar término", que abre el formulario de alta. Motivo: revisar los ~4.100 términos por idioma y valor; los campos del formulario de alta se confundían con filtros. HU-SENT-001-v2 queda Deprecada. Contrato sentimiento-diccionario v1.5.0. |
| HU-SENT-006 → HU-SENT-006-v2, HU-SENT-002-v3 → HU-SENT-002-v4 | v1.16 | 2026-11-17 | Decisión de la PO tras el diagnóstico de QA del entrenamiento real: con 1.467 noticias, Gemini respondió HTTP 429 (cuota gratuita agotada) a cerca de un tercio del proceso y `POST /trainings` devolvió 502 sin modelo activo. El camino de ML pasa a TF-IDF + Ridge local, sin servicio externo (ADR-007, que reemplaza los puntos 1, 2 y 7 de ADR-004). HU-SENT-006 y HU-SENT-002-v3 quedan Deprecadas. Se retiran 502 y 503 de `POST /trainings` (contrato v1.6.0). HU-SENT-002-v4 registra la decisión pendiente de la PO sobre aplicar ML a las noticias bajo el mínimo de términos. |
| HU-SENT-010 | v1.17 | 2026-11-17 | Nueva historia por decisión de la PO tras el primer entrenamiento real (MAE 1,33 frente a 2,00 de la referencia): la pestaña Modelo ML muestra la tarjeta del modelo activo (noticias usadas, MAE, referencia y mejora) y permite probarlo con un texto, comparado con el diccionario. Contrato sentimiento-diccionario v1.7.0; migración `c4d9e7a1b2f5`; ADR-007 v1.1. |
| HU-SENT-006-v2, HU-SENT-002-v4 | v1.18 | 2026-11-28 | Sincroniza las referencias contractuales de `POST /trainings` con v1.7.0 y actualiza las referencias generales al modelo de ML local de ADR-007, sin modificar criterios ni decisiones pendientes de ratificación. |
| HU-SENT-006-v2, HU-SENT-002-v4 | v1.19 | 2026-11-28 | Registra la ratificación de ADR-007 para el umbral mínimo, los parámetros TF-IDF/Ridge y el timeout de predicción local; mantiene como pendiente la periodicidad y el tamaño de lote del barrido. |
| HU-SENT-002-v4 → HU-SENT-002-v5 | v1.20 | 2026-11-29 | Decisión de la PO del 2026-11-29: se resuelve la decisión pendiente de la v4 con la opción (c). El diccionario decide cuando la noticia alcanza el mínimo de términos; el modelo de ML solo completa las que no lo alcanzan; si no hay modelo o falla, quedan sin humor. Los cambios del diccionario marcan para recálculo también las noticias calculadas con ML. Migración de datos `e7f2a9c1d3b4`. En Noticias, etiqueta "ML" y explicación propia (HU-DASH-002-v3). ADR-007 v1.5. HU-SENT-002-v4 queda Deprecada. |
| HU-SENT-006-v2 → HU-SENT-006-v3 | v1.21 | 2026-11-29 | Decisión de la PO del 2026-11-29: activar un modelo marca para recálculo las noticias calculadas con ML y las que quedaron sin humor por falta de términos, y adelanta el barrido; el barrido vacía la cola por lotes (máximo 20 × 500). HU-SENT-006-v2 queda Deprecada. 4 escenarios nuevos. Sin cambio de contrato. |
