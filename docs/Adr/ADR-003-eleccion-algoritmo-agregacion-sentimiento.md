# ADR-003: Elección del algoritmo de agregación de sentimiento
 
**Estado:** Aceptado — ratificado por el equipo el 2026-11-28.
 
---
 
## Contexto
 
El módulo de Análisis de Sentimiento (EPIC-SENT) es responsable de calcular el "humor" de cada noticia capturada por EPIC-RSS y de agregarlo a nivel global, continental y por país (PDF de especificaciones, secciones 4.2.2, 4.2.4 y 10.4, y Objetivos específicos, punto 2).
 
Restricciones y condicionantes reales:
 
- **El PDF no impone un algoritmo único.** Los Objetivos específicos (punto 2) piden "diseñar e implementar un algoritmo de análisis de sentimiento (basado en diccionario, LLM u otro método justificado)". La sección 10.4 ofrece explícitamente un "posible algoritmo" a modo de referencia, no de obligación: palabras con valor de -10 a +10, sumando los valores de las palabras evaluables encontradas en la noticia — y cierra con "Esta es solo una posible solución. Cada equipo puede determinar otra manera de hacer análisis de sentimiento."
- **Escala ya fijada:** -10 (mal humor) a +10 (muy buen humor) por palabra, tomada literalmente del PDF §10.4 y confirmada como vigente en la sección 11 de las instrucciones del proyecto.
- **Algoritmo base ya definido por las instrucciones del proyecto (sección 11), con una diferencia deliberada respecto al PDF:** el PDF sugiere *sumar* los valores de las palabras evaluables; las instrucciones del proyecto fijan en cambio un **promedio simple** (`sentimiento = Σ(términos) / n`) como algoritmo base. Este ADR sigue la instrucción del proyecto (más específica y más reciente que el PDF general del curso) porque sumar sin normalizar sesgaría el valor por la cantidad de términos evaluables de cada noticia — un artículo largo con muchos términos leves acumularía una suma mayor que uno corto con pocos términos intensos, aunque el segundo sea "más expresivo" por palabra. El promedio evita ese sesgo de longitud sin renunciar a la simplicidad exigida por el plazo académico.
- **Limitación conocida y ya documentada (instrucciones del proyecto, sección 11):** el promedio simple diluye la intensidad emocional real de una noticia — un término +9 y uno -10 en la misma noticia dan un resultado casi neutro, ocultando que la noticia es en realidad polarizada/controversial. Las instrucciones del proyecto exigen explícitamente documentar esta limitación en este ADR (lo cual se hace en la sección de Decisión, punto 2) y evaluar como alternativas la suma ponderada por frecuencia de aparición, el valor absoluto máximo, y la desviación estándar de los términos.
- **El backlog ya oficializado por el equipo (hoja Backlog del Excel entregado en P3) separa el algoritmo en dos caminos:** un camino determinista de diccionario, siempre disponible (HU-SENT-007, "Fallback determinista con diccionario"), y un camino híbrido que usa además un modelo de ML cuando esté disponible (HU-SENT-002-v2). **Este ADR decide únicamente el algoritmo del camino de diccionario** — es la parte completamente grounded en el PDF y en la sección 11 del proyecto. El diseño del modelo de ML (HU-SENT-006) queda fuera de alcance de este documento; su decisión original está en ADR-004 y los puntos 1, 2 y 7 fueron reemplazados por ADR-007.
- **MySQL como motor de persistencia** (instrucciones del proyecto, sección 8): el resultado del algoritmo (valor de humor y polarización) se persiste como campos de la entidad `Noticia` ya modelada en `diagrama-clases.md` (EPIC-RSS), no en una tabla separada.
- **Cobertura de pruebas ≥80% con dependencias externas mockeadas** (instrucciones del proyecto, sección 14): a diferencia de EPIC-RSS, el algoritmo de diccionario aquí decidido es puramente computacional sobre datos ya persistidos — no depende de ningún servicio externo, por lo que sus pruebas unitarias pueden ser 100% deterministas sin necesidad de mocks de red.
- **Plazo académico fijo**, con Sprint 2 dedicado a "Desarrollo del algoritmo de análisis de sentimiento y diccionario" (PDF, sección 8.1), lo que exige un algoritmo simple de implementar y de verificar en ese plazo.
## Decisión
 
### 1. Fórmula del valor de humor (camino de diccionario)
 
Se adopta el **promedio simple** de los valores de los términos del diccionario que coinciden con el texto de la noticia, tal como fija la sección 11 de las instrucciones del proyecto:
 
```
valor_humor = Σ(valor_termino_i) / n
```
 
donde `n` es la cantidad de términos evaluables encontrados en el texto de la noticia (contando el idioma detectado de la noticia contra el idioma de cada término del diccionario, HU-SENT-001).
 
- Si `n = 0` (ningún término del diccionario aparece en el texto), `valor_humor` se persiste como **NULL**, nunca como 0 — para distinguir "sin datos suficientes para evaluar" de "evaluado y el resultado fue neutro" en las consultas agregadas (HU-SENT-004).
- **Divisor "n":** `n` cuenta **términos únicos distintos** del diccionario que aparecen en el texto, no cada aparición individual. Justificación: contar apariciones repetidas dejaría que una noticia que menciona muchas veces la misma palabra (algo común por estilo de redacción periodística, no necesariamente porque el evento sea más intenso) pesara desproporcionadamente en el promedio, distorsionando el resultado por frecuencia de mención en vez de por contenido real evaluado. Esta decisión queda formalizada con su propio escenario Gherkin en `HU-SENT-007` (ver "Término que aparece más de una vez en el mismo texto"); este ADR fija el mismo criterio a nivel algorítmico para mantener ambos documentos consistentes.
### 2. Indicador complementario de polarización
 
Además del promedio, se calcula la **desviación estándar** (poblacional) de los valores de los mismos términos coincidentes, y se persiste como un campo adicional (propuesta de nombre: `polarizacion_terminos`) junto al `valor_humor` (ver `HU-SENT-003`):
 
```
polarizacion_terminos = desviación_estándar([valor_termino_1, ..., valor_termino_n])
```
 
Esta decisión responde directamente a la limitación conocida documentada en el Contexto: una noticia con términos +9 y -10 da un promedio casi neutro (-0.5) que oculta su carácter polarizado, pero su desviación estándar (~9.5) sí lo revela. El promedio simple **se mantiene como el valor principal** reportado en dashboards y agregados (por su simplicidad y por ser el que exige la sección 11 del proyecto como algoritmo base); la desviación estándar se añade como señal complementaria, sin sustituirlo, resolviendo la limitación sin abandonar la simplicidad exigida para el prototipo del curso.
 
**Pendiente de decisión del equipo:** si además se expone un indicador categórico derivado ("noticia polarizada": sí/no) a partir de un umbral sobre `polarizacion_terminos`. Este ADR **no fija un valor de corte numérico** para ese umbral por no estar especificado en ningún documento fuente — fijarlo sin respaldo violaría la regla de "Cero Alucinaciones" de las instrucciones del proyecto (sección 7). Si el equipo lo requiere, debe decidirlo explícitamente y documentarlo como una nueva versión de este ADR.
 
### 3. Alcance excluido de esta decisión
 
Este ADR decide exclusivamente el algoritmo del camino de diccionario (HU-SENT-007). Desde HU-SENT-002-v5 es el camino principal: decide siempre que la noticia alcanza el mínimo de términos, y el modelo de ML solo completa las que no lo alcanzan. El diseño del modelo de ML (tipo de modelo, features, mecanismo de entrenamiento y versionado — HU-SENT-006) queda **explícitamente fuera de alcance** de este documento; esa arquitectura fue decidida en sesión de trabajo dedicada y está completamente documentada en `ADR-004-arquitectura-modelo-ml-sentimiento.md`.
 
### 4. Patrones de resiliencia (sección 13 de las instrucciones del proyecto)
 
El algoritmo de diccionario decidido en este ADR **no integra ningún servicio externo inestable**: opera exclusivamente sobre datos ya persistidos en MySQL (el texto de la noticia y el diccionario de términos, ambos locales a la aplicación). Por lo tanto, **no aplican** los patrones de Circuit Breaker, Timeout explícito, Retry con backoff ni Bulkhead para esta parte de la decisión — a diferencia del módulo de captura RSS, que sí integra fuentes RSS de terceros y por eso aplica la regla de resiliencia obligatoria de `docs/architecture.md`, sección 8.
 
**Excepción histórica, reemplazada:** el camino de ML (HU-SENT-006, fuera de alcance de este ADR) consumió Google Gemini Embedding en su implementación inicial. ADR-007 reemplaza esa integración por TF-IDF + Ridge local y retira Retry y Circuit Breaker para ML; se conserva un timeout local; si la predicción falla, la noticia queda sin humor (HU-SENT-002-v5). La integración externa y sus patrones quedan como antecedente en ADR-004, no como comportamiento vigente.
 
### 5. Comparación de términos por lema y detección de idioma (v1.3)

El profesor sugirió revisar la lematización, y la PO decidió incorporarla el 2026-10-19. Hasta HU-SENT-007-v2 cada término se comparaba por su forma exacta: para contar "guerras" había que cargarla aparte de "guerra", y las conjugaciones ("murieron", "ganaremos") prácticamente nunca coincidían, porque no es viable cargarlas todas. Esto inflaba el diccionario (418 formas en español para 148 conceptos) y dejaba noticias sin humor por el solo hecho de usar un tiempo verbal distinto.

**Decisión:**

1. **Lematizador: spaCy** con los modelos chicos `es_core_news_sm` y `en_core_web_sm` (versión 3.8), cargados sin `parser` ni `ner`. Se conservan solo el etiquetado morfológico y el lematizador, que elige el lema según el contexto de la oración ("fue" → "ser" o "ir" según la frase).
2. **Se lematiza el texto de la noticia, no el diccionario.** Cada palabra del texto se compara con los términos primero por su forma y, si ningún término tiene esa forma, por su lema. Los términos del diccionario no se lematizan, porque fuera de contexto el lema es poco fiable: aislada, "best" se lematiza como "well" y "peña" como "peño". En consecuencia, los términos nuevos deben cargarse en su forma base (infinitivo, singular masculino). Las formas flexionadas ya cargadas siguen funcionando y tienen prioridad cuando coinciden literalmente.
3. **Cada palabra del texto aporta como máximo un término.** Si existen "abandon" y "abandoned", la palabra "abandoned" activa solo "abandoned" (forma exacta) y no suma además "abandon". El divisor `n` sigue contando términos únicos (punto 1). **Corrección del 2026-11-11:** tampoco varias palabras del texto con el mismo lema suman varios términos. Si el diccionario tiene "award" y "awards" y la noticia trae las dos formas, el concepto "award" cuenta una sola vez, con el término en forma base (el que coincide con el lema) o, si no existe, el primero encontrado. Caso real detectado por la PO: *"Drone photo award winners"* sumaba +6 dos veces.
4. **Frases de varias palabras:** coinciden si aparecen en el texto o en la secuencia de lemas del texto ("acuerdos de paz" → "acuerdo de paz").
5. **Detección de idioma** (PDF §4.4; punto 1 de esta Decisión, que exigía comparar contra el idioma detectado): se cuentan las palabras vacías (stop words de spaCy) exclusivas de cada idioma. Si un idioma tiene al menos 2 y al menos el doble que el otro, ese es el idioma de la noticia; si no, queda desconocido y se evalúan ambos diccionarios, como antes. El resultado se guarda en `noticias.idioma_detectado`. Los umbrales (2 palabras y proporción 2) son valores propuestos, pendientes de ratificación.
6. **Degradación:** si un modelo de spaCy no está instalado, ese idioma vuelve a compararse por forma exacta (HU-SENT-007-v2) y se registra una advertencia. El cálculo de humor nunca falla por esta dependencia.
7. **Resiliencia:** spaCy corre dentro del proceso, sin red. No aplican Circuit Breaker, Bulkhead, Retry ni Timeout (mismo criterio del punto 4).

**Rendimiento medido** (máquina de desarrollo, diccionario real de 3.798 términos): 500 noticias en ~3,3 s, dentro del ciclo de 30 minutos del barrido. Los modelos ocupan ~13 MB cada uno.

**Alternativas evaluadas para este punto:**

- **E. Mantener la forma exacta (HU-SENT-007-v2).** Sin dependencias nuevas, pero obliga a cargar cada flexión a mano y no cubre conjugaciones. **Descartada** por la sugerencia del profesor y porque no escala.
- **F. simplemma.** Más liviana, en Python puro, pero lematiza palabra por palabra sin contexto, con más errores en casos ambiguos. **Descartada:** la PO priorizó la precisión.
- **G. Stemming (Snowball de NLTK).** La más rápida, pero genera raíces que no son palabras ("guerras" → "guerr"), une palabras de sentido distinto y es difícil de explicar en el dashboard. **Descartada.**
- **H. Lematizar también los términos del diccionario.** Permitiría unir "guerras" con "guerra" aunque la noticia no la use. **Descartada** tras probarla: los lemas fuera de contexto unían términos de significado distinto ("best" con "well").
- **I. Modelos grandes o transformadores de spaCy (`*_lg`, `*_trf`).** Algo más precisos, pero de cientos de MB y mucho más lentos en CPU. **Descartados** por el criterio de proporcionalidad.

**Consecuencias:**

- (+) Más coincidencias reales, en especial verbos conjugados; menos noticias sin humor; diccionario más fácil de mantener (un término por concepto).
- (+) La nube de palabras deja de mostrar como distintas palabras que son flexiones de un mismo término cargado en su forma base.
- (+) Se cumple por fin la comparación contra el idioma detectado (punto 1 y HU-SENT-008, escenario "Coincidencia limitada al idioma").
- (−) Dependencia nueva (~40 MB entre spaCy y los dos modelos), que se descarga de los releases oficiales de spaCy en GitHub al construir la imagen y en CI.
- (−) El lematizador también se equivoca, y la detección por palabras vacías falla en textos muy cortos (un titular de tres palabras suele quedar "desconocido"). Ambos casos degradan al comportamiento anterior y no a un error.
- (−) No resuelve la falta de contexto semántico (caso "fraude"/Santander en `Dataset-diccionario-inicial.md`).
- (−) Cambia la regla de comparación: la migración `e1f4a8c2b6d9` marca para recálculo las noticias calculadas por diccionario.

### 7. Reglas de relevancia: mínimo de términos y lista de exclusión (v1.5)

**Contexto del cambio.** Con 2.171 noticias reales (2026-11-11), la distribución de términos coincidentes mostró que **466 noticias (27 % de las que tenían humor) se calculaban con un solo término**. Casos revisados con la explicación del humor (HU-DASH-002-v3): "What's next for Democrats… outstanding races" obtuvo +10 solo por *outstanding*, que AFINN puntúa como "excelente" y en ese titular significa "pendientes"; y una noticia de resultados de lotería obtuvo +8 por *ganador* y *ganó*, pese a no informar nada sobre el ánimo del mundo. El promedio simple (punto 1) no distingue cuántos términos lo sostienen: un solo término decide el valor completo. Decisión de la PO del 2026-11-11, a ratificar por el equipo.

**Decisión:**

1. **Mínimo de términos (HU-SENT-007-v4).** Con el método de diccionario, una noticia con entre 1 y N−1 términos únicos coincidentes queda sin humor (`valor_humor` NULL) y con `motivo_exclusion = "minimo_terminos"`. N es un parámetro de `/config` (`minimo_terminos_humor`), con **valor inicial 2**. Sus coincidencias se guardan igual, para explicar por qué quedó fuera, pero no cuentan en la nube. Con 0 términos el comportamiento no cambia (NULL, sin motivo).
2. **Lista de exclusión (HU-SENT-009).** Si el título contiene una palabra o frase de la lista (`/exclusions`), la noticia no se evalúa: `valor_humor` NULL, sin coincidencias y `motivo_exclusion = "palabra_exclusion"`. La comparación es de palabra completa, sin mayúsculas ni tildes y sin lematizar. La lista inicial propuesta cubre sorteos y pasatiempos en español e inglés (lotería, sorteo, baloto, horóscopo, crucigrama, sudoku, lottery, powerball, mega millions, horoscope, crossword, wordle).
3. **Alcance.** La lista aplica también cuando el humor lo calcula el modelo de ML (la noticia no es relevante, la calcule quien la calcule). El mínimo aplica solo al método de diccionario: el modelo de ML no depende del conteo de términos. Desde HU-SENT-002-v5 el mínimo es además el criterio que reparte las noticias: las que lo alcanzan las calcula el diccionario y las que no, el modelo de ML si hay uno activo. `POST /sentiment` (análisis de un texto libre, HU-SENT-005-v2) no aplica ninguna de las dos reglas, porque su propósito es mostrar el cálculo del diccionario tal cual.
4. **Recálculo.** Cambiar N o la lista marca para recálculo las noticias calculadas por diccionario y por ML (mismo mecanismo que un cambio del diccionario, HU-SENT-002-v5). La migración `a9d3f1c7e5b2` aplica las reglas a las noticias existentes.
5. **Observabilidad.** `GET /news/statistics` informa cuántas noticias tienen humor, cuántas no tienen términos, cuántas quedaron bajo el mínimo y cuántas fueron excluidas por la lista. El panel de Parámetros lo muestra para ajustar N con datos.

**Efecto medido con los datos del 2026-11-11** (noticias calculadas por diccionario):

| N | Noticias con humor | Respecto de N = 1 |
|---|---|---|
| 1 (antes) | 1.722 | 100 % |
| **2 (elegido)** | **1.256** | **73 %** |
| 3 | 914 | 53 % |
| 5 | 495 | 29 % |

**Alternativas evaluadas para este punto:**

- **J. N = 3 o más.** Cada noticia sería más confiable, pero con N = 3 quedarían 914 noticias, bajo el umbral de 1.000 que exige el entrenamiento del modelo (ADR-004, punto 4). Con N = 5 quedarían unas 23 noticias por día, unas 5 por continente: el promedio diario de un continente sería más ruidoso, y casi ninguna noticia en español llegaría a 5 términos, porque el diccionario en español es mucho más chico. **Descartada por ahora**; N queda configurable para subirlo cuando el diccionario crezca.
- **K. Ponderar por cantidad de términos** (por ejemplo, contraer hacia 0 los promedios con pocos términos). Conserva todas las noticias, pero el valor deja de ser el promedio simple, es más difícil de explicar en la vista "¿Por qué este valor?" y requiere fijar un parámetro de contracción sin respaldo. **Descartada.**
- **L. Excluir por categoría IPTC.** No resuelve el caso observado: la noticia de lotería venía en el feed de Economía. **Descartada.**
- **M. Clasificador de relevancia con un modelo.** Más general, pero añade otro componente entrenado sin datos etiquetados para entrenarlo. **Descartada** por proporcionalidad.

**Consecuencias:**

- (+) Ningún término aislado decide el humor de una noticia; se eliminan casos como *outstanding* o la lotería.
- (+) Las reglas son explicables y ajustables desde el panel, sin tocar el código.
- (−) Menos noticias con humor (73 % con N = 2) y, por lo tanto, promedios diarios con menos datos.
- (−) La lista de exclusión es manual: requiere mantenimiento y puede excluir de más (por ejemplo, "sorteo" también aparece en "sorteo del Mundial").
- (−) No resuelve la polisemia en noticias con varios términos: se mitiga revisando el diccionario con la explicación del humor (pendiente del equipo).

## Alternativas consideradas
 
### Alternativa A: Suma ponderada por frecuencia de aparición
 
**Ventajas:** da más peso a los términos que aparecen muchas veces en el texto, capturando la intensidad temática dominante del artículo (una noticia que menciona "guerra" cinco veces pesaría más ese término que una que lo menciona una sola vez).
 
**Desventajas:** sin normalizar por la longitud total del texto o por la cantidad total de términos evaluables, un artículo largo acumula naturalmente más apariciones (de cualquier signo) que uno corto, reintroduciendo el mismo sesgo de longitud que motivó descartar la suma simple del PDF en favor del promedio. Además, "frecuencia de aparición" pesa igual una repetición mecánica de una misma palabra (título y cuerpo repiten "guerra" varias veces) que menciones genuinamente distintas de varios términos, lo que puede sobre-representar una única palabra repetida frente a una noticia con vocabulario más diverso pero cada término mencionado una sola vez.
 
**Veredicto:** descartada como método principal. El promedio simple (Decisión, punto 1) ya resuelve el problema de longitud de forma más simple y explicable, sin necesidad de un esquema de ponderación adicional no especificado en ningún documento fuente. Coherente además con la decisión ya confirmada de que `n` cuenta términos únicos, no apariciones repetidas.
 
### Alternativa B: Valor absoluto máximo (intensidad emocional dominante)
 
**Ventajas:** identifica de un vistazo el término más extremo presente en la noticia (por ejemplo, el término con mayor valor absoluto, sea +10 o -10), útil para detectar rápidamente contenido potencialmente muy positivo o muy negativo sin que el promedio lo diluya.
 
**Desventajas:** ignora por completo el resto del contenido de la noticia. Una noticia con un único término extremo (+10) rodeada de varios términos neutros o levemente opuestos se reportaría con el mismo "humor máximo" que una noticia mayoritariamente positiva en todo su contenido — no resume el tono general del artículo, solo su pico puntual, lo cual puede ser engañoso si se reporta como "el humor" representativo de la noticia completa en los dashboards de EPIC-DASH.
 
**Veredicto:** descartada como valor principal de humor. Se deja anotada como una posible métrica secundaria de interés futuro (por ejemplo, para identificar "la palabra más influyente de la noticia", coherente con el requisito de HU-DASH-002/003 de listar noticias y palabras influyentes) — no se implementa en el prototipo del curso por no estar solicitada explícitamente en ninguna historia actual, para no ampliar el alcance sin que el equipo lo pida.
 
### Alternativa C: Desviación estándar como valor principal de humor (en vez de complementario)
 
**Ventajas:** expone directamente la polarización de la noticia, que es precisamente la limitación que el promedio simple no resuelve por sí solo.
 
**Desventajas:** la desviación estándar no tiene signo — no distingue una noticia "muy positiva y consistente" (términos +8, +9, +8 → desviación estándar baja) de una noticia "muy negativa y consistente" (términos -8, -9, -8 → desviación estándar igualmente baja), pese a representar estados de ánimo opuestos. No puede reemplazar al promedio como valor de "humor" reportado, porque por sí sola no dice si ese humor es positivo o negativo.
 
**Veredicto:** descartada como valor principal, pero adoptada como el **indicador complementario de polarización** de la Decisión (punto 2) — de las cuatro alternativas evaluadas, es la que mejor captura específicamente el matiz de polarización que el promedio simple pierde, sin necesidad de sustituirlo.
 
### Alternativa D: Suma simple sin promediar y sin indicador complementario (tal como lo sugiere literalmente el PDF §10.4)
 
**Ventajas:** mínima complejidad de implementación; es exactamente el "posible algoritmo" que describe el PDF, sin ningún ajuste adicional.
 
**Desventajas:** es precisamente el algoritmo cuya limitación queda documentada en la sección 11 de las instrucciones del proyecto — diluye la intensidad emocional real de las noticias polarizadas/controversiales, sin ningún mecanismo para detectarlo ni reportarlo. Además, al sumar en vez de promediar, el valor resultante queda sesgado por la cantidad de términos evaluables de cada noticia, dificultando comparar noticias de distinta extensión en los agregados de HU-SENT-004 y en los dashboards de EPIC-DASH (una noticia larga con muchos términos levemente positivos podría superar en "suma" a una noticia corta con pocos términos muy positivos, invirtiendo la intuición de cuál noticia es realmente "más feliz").
 
**Veredicto:** descartada tal cual la describe el PDF. Se adopta en su lugar la variante corregida (promedio, no suma) con el indicador complementario de polarización descrito en la Decisión — el propio PDF autoriza expresamente esta desviación ("Cada equipo puede determinar otra manera de hacer análisis de sentimiento"), y las instrucciones del proyecto (sección 11) ya fijan el promedio como algoritmo base para este curso.
 
## Consecuencias
 
**Positivas:**
- Resuelve explícitamente la limitación documentada en la sección 11 de las instrucciones del proyecto, sin abandonar la simplicidad de implementación exigida por el plazo académico (Sprint 2, dos semanas).
- El campo de polarización habilita directamente futuros requisitos de EPIC-DASH (por ejemplo, destacar noticias controversiales en el listado de noticias influyentes) sin necesidad de un nuevo ADR cuando esos requisitos se aborden.
- El algoritmo es 100% determinista y computable sin dependencias externas, lo que permite pruebas unitarias completamente verificables con valores numéricos exactos (ver `HU-SENT-007`, escenario Gherkin con el ejemplo -8/+6 → -1.0/7.0), sin necesidad de mocks de red ni de modelo de ML.
- Al no integrar servicios externos, esta parte del sistema no está sujeta a los mismos riesgos de disponibilidad que EPIC-RSS (fuentes RSS caídas, lentas, etc. — ver la regla de resiliencia en `docs/architecture.md`, sección 8), simplificando su operación.
- El divisor `n` queda alineado, en este mismo documento y en `HU-SENT-007`, como "términos únicos distintos" — evitando cualquier inconsistencia entre el ADR y la historia que lo implementa.
**Negativas / riesgos a mitigar:**
- Requiere extender el modelo `Noticia` (`diagrama-clases.md`, EPIC-RSS) con el nuevo campo de polarización — no se modifica ese diagrama en esta sesión (se generaron solo historias y este ADR, no código ni diagramas), queda pendiente para cuando el equipo aborde la implementación de Sprint 2.
- Quedan explícitamente sin fijar en este documento, por no estar especificados en ningún documento fuente: (a) el nombre y tipo de dato exacto del campo de polarización en la base de datos, y (b) si se expone un umbral categórico de "noticia polarizada" y, de ser así, su valor de corte. Fijar cualquiera de estos sin respaldo violaría la regla de "Cero Alucinaciones" de la sección 7 del proyecto — deben decidirse explícitamente por el equipo. *(El divisor `n`, antes pendiente en este mismo listado, ya quedó confirmado — ver Decisión, punto 1.)*
- La ruta de ML (`HU-SENT-002-v5`, `HU-SENT-006-v3`) queda fuera del alcance algorítmico de este ADR. Su arquitectura vigente es TF-IDF + Ridge local (ADR-007), heredando del ADR-004 los aspectos de entrenamiento, versionado y evaluación que siguen aplicando. El MAE contra etiquetas de diccionario y la limitación léxica de TF-IDF se documentan en ADR-007.
- El camino de ML vigente no integra servicios externos: ADR-007 conserva un timeout local, sin Retry ni Circuit Breaker. Si la predicción falla o excede el timeout, la noticia queda sin humor (HU-SENT-002-v5). Los patrones de resiliencia de fuentes RSS permanecen según ADR-002 y `docs/architecture.md`.
## 6. Implementación (2026-10)

El algoritmo decidido en este ADR está implementado en el código, sin cambios respecto de la Decisión. Nota de documentación añadida el 2026-10-29; no modifica la Decisión, las Alternativas ni el Estado.

- **Promedio simple y NULL con `n = 0`:** implementados en `src/app/services/sentimiento_service.py`. El valor principal reportado es el promedio de los valores de los términos únicos coincidentes.
- **Polarización por desviación estándar poblacional:** persistida en `noticias.polarizacion_terminos` (migración `a7c3e9b5d1f4`). El nombre de campo que el punto 2 dejaba como "propuesta de nombre" quedó fijado así en el esquema. NULL sin términos, 0.0 con un solo término.
- **Comparación por lema y detección de idioma (punto 5):** implementadas en `src/app/services/lematizacion.py` con los modelos `es_core_news_sm` y `en_core_web_sm`; el idioma detectado se guarda en `noticias.idioma_detectado`. La degradación a comparación por forma exacta cuando falta un modelo también está implementada. La migración `e1f4a8c2b6d9` marca para recálculo las noticias calculadas por diccionario.
- **Pendiente del equipo (no implementado):** el indicador categórico de "noticia polarizada" sobre un umbral (punto 2) y la ratificación de los umbrales de detección de idioma (2 palabras y proporción 2, punto 5) siguen sin fijarse; son decisiones del equipo, no inferibles del código.

## Historias de usuario relacionadas
 
HU-SENT-007-v4 *(puntos 5 y 7)*, HU-SENT-009 *(punto 7)*, HU-SENT-008, HU-SENT-001, HU-SENT-002-v5, HU-SENT-003, HU-SENT-004, HU-SENT-005-v2, HU-SENT-006-v3 *(solo en la parte de diccionario; su arquitectura vigente de ML está en `ADR-007-modelo-ml-local-tfidf.md`, fuera del alcance de este ADR)*.
 
---
 
## Historial de revisión de este ADR
 
| Versión | Fecha/Sesión | Motivo del cambio |
|---|---|---|
| v1.0 | 2026-09-28 | Creación inicial. Decide el algoritmo del camino de diccionario (promedio simple + desviación estándar como indicador de polarización complementario), evaluando explícitamente las cuatro alternativas exigidas por la sección 11 de las instrucciones del proyecto (suma ponderada por frecuencia, valor absoluto máximo, desviación estándar como valor principal, y suma simple sin promediar tal como sugiere el PDF). Deja explícitamente fuera de alcance el diseño del modelo de ML (HU-SENT-006). |
| v1.1 | 2026-09-28 | Se actualizan las referencias cruzadas ahora que `HU-SENT-006` quedó completamente resuelta en `ADR-004-arquitectura-modelo-ml-sentimiento.md`: la sección 4 ("Patrones de resiliencia") y los dos puntos correspondientes de "Consecuencias negativas" dejan de describir la arquitectura de ML como una incógnita futura y pasan a referenciar la decisión ya tomada. Se confirma además, en la Decisión punto 1, que el divisor `n` del promedio cuenta términos únicos distintos (decisión ya reflejada en `HU-SENT-007` v1.1), eliminando ese punto de la lista de pendientes en Consecuencias. No cambia ninguna fórmula ni alternativa evaluada — solo referencias cruzadas y el cierre de un punto pendiente ya resuelto en otro documento. |
| v1.2 (editorial) | 2026-09-29 | Limpieza editorial: se retiran las etiquetas "CONFIRMADO (decisión del equipo, sesión...)" y las marcas de fecha inline dentro del cuerpo del documento, integrando ese contenido como prosa técnica normal. La trazabilidad de cuándo se tomó cada decisión queda exclusivamente en esta tabla de Historial de revisión. Sin cambios de fondo en el algoritmo, las alternativas evaluadas ni las Consecuencias. |
| v1.3 | 2026-10-19 | Se agrega el punto 5 de la Decisión: comparación de términos por lema con spaCy (`es_core_news_sm`, `en_core_web_sm`) sobre el texto de la noticia, sin lematizar el diccionario, y detección de idioma por palabras vacías. Incluye 5 alternativas evaluadas (E a I), sus consecuencias y el rendimiento medido. Origina HU-SENT-007-v3. Decisión de la PO, por sugerencia del profesor. |
| v1.4 | 2026-10-29 | Se agrega el punto 6 "Implementación (2026-10)" (rol Documentación), que registra cómo quedó implementado el algoritmo y confirma el nombre de campo `polarizacion_terminos`. Se actualiza la referencia a HU-SENT-002-v3 (versión vigente) en "Historias relacionadas". Sin cambios en la Decisión, las Alternativas ni el Estado. |
| v1.5 | 2026-11-11 | Se agrega el punto 7 de la Decisión: mínimo de términos por noticia (configurable, valor inicial 2) y lista de exclusión de noticias no relevantes por palabras del título, con su efecto medido sobre los datos reales, 4 alternativas evaluadas (J a M) y consecuencias. Origina HU-SENT-007-v4 y HU-SENT-009. Decisión de la PO, pendiente de ratificación del equipo. Sin cambios en los puntos 1 a 6. |
| v1.6 | 2026-11-11 | Corrección en el punto 6, sub-punto 3: un mismo lema cuenta una sola vez aunque el diccionario tenga varias de sus formas (singular y plural). Cumple lo que ya exigía el punto 1 (términos únicos por concepto). Las noticias calculadas por diccionario se marcan para recálculo (migración `b7e2c4a9d1f3`). Sin cambios en la Decisión principal ni en el Estado. |
| v1.7 | 2026-11-28 | Sincroniza las referencias vigentes al modelo ML con ADR-007: TF-IDF + Ridge local, sin dependencia externa, timeout local y fallback a diccionario. La integración Gemini permanece solo como antecedente histórico en ADR-004. |
| v1.8 | 2026-11-28 | Se registra la ratificación formal del ADR-003 por el equipo. |
| v1.9 | 2026-11-29 | Editorial (checklist de verificación técnica, punto 15): las historias relacionadas pasan a las versiones vigentes HU-SENT-002-v5 y HU-SENT-006-v3. Sin cambios en la decisión. |
| v1.10 | 2026-11-30 | Revisión de los ADR: el diccionario deja de describirse como *fallback* del cálculo híbrido; desde HU-SENT-002-v5 es el camino principal y el mínimo de términos reparte las noticias entre el diccionario y el modelo. El recálculo por cambio de N o de la lista incluye las noticias de ML. Sin cambios en la fórmula ni en la polarización. |
