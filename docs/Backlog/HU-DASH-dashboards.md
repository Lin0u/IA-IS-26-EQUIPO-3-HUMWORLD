# Historias de Usuario — Módulo Dashboards y Visualización (EPIC-DASH, Sprint 3)

**Proyecto:** HumWorld — Equipo 3
**Origen:** PDF de especificaciones (`0 PROYECTO_FINAL_HUMWORLD 260821.pdf`), secciones 4.1 (Procesos principales, punto de visualización), 4.3 (Interfaces y experiencia de usuario), 4.3.1 (Dashboard de palabras influyentes), 4.3.2 (Dashboard de Humor), 6.1 (Capa de presentación) y 10.2 (Endpoints mínimos obligatorios: `/sentiment`, `/news`, `/dashboards`). Stack de la capa de presentación decidido y justificado en `ADR-005-stack-frontend-dashboards.md`.
**Estado general:** Propuesto — historias generadas a partir de los títulos ya oficializados en el backlog del entregable P3 (`Anexo-I-Planificacion-entregado-P3.md`: HU-DASH-001, HU-DASH-002 y HU-DASH-003; versiones vigentes: HU-DASH-001-v4, HU-DASH-002-v3 y HU-DASH-003-v2; se agrega HU-DASH-004) y de la estimación en puntos ya realizada en Planning Poker (Sprint 3 = 12 puntos). Pendiente de revisión crítica del equipo.
**Versión del documento:** v1.18. Ver la Tabla de control de versiones al final del documento.

> **Nota de grounding general:** el PDF exige "dashboards interactivos que visualicen el humor global y por regiones" (Objetivos específicos, punto 3) y enumera las vistas en la sección 4.3: Dashboard de humor (mapa mundial interactivo con selector de fecha), Nube de palabras (términos influyentes con filtros por país/continente) y Listado de noticias (detalle de las noticias más relevantes para el humor calculado). Este documento formaliza esas tres vistas; no agrega ninguna vista nueva. El Panel de administración (cuarta vista de la sección 4.3) pertenece a EPIC-ADMIN (HU-ADMIN-004, Sprint 4) y queda fuera de este documento.

> **Nota sobre el algoritmo de humor (sección 11 de las instrucciones del proyecto):** ninguna historia de EPIC-DASH calcula humor. La capa de presentación solo muestra valores ya calculados y persistidos por el backend: `valor_humor` por noticia (HU-SENT-002-v2, cálculo híbrido: modelo de ML cuando está disponible, o promedio simple de diccionario como fallback según HU-SENT-007 y `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`) y `humor_promedio` agregado (HU-SENT-004). Cada historia indica abajo qué valor consume.

> **Estado de implementación (2026-11-11):** las vistas están conectadas al backend real en `frontend/`: mapa y gráfico temporal (HU-DASH-001-v4), listado de noticias con la explicación de su humor (HU-DASH-002-v3), nube de palabras con filtro por continente y país (HU-DASH-003-v2) y la guía visual de lectura (HU-DASH-004). Tienen pruebas con Vitest y Testing Library que corren en el pipeline. Pendiente: ratificación del equipo y estimación en Planning Poker.

---

## HU-DASH-001-v4 — Dashboard mapa mundial de humor y evolución temporal (eje adaptable)

**Reemplaza a:** HU-DASH-001-v3 (Deprecada). **Qué cambió:** el eje vertical del gráfico de evolución temporal deja de ser fijo de -10 a +10: se adapta a los datos, siempre incluye el 0 y cubre como mínimo de -3 a +3, sin salirse de la escala de -10 a +10. Cambia solo el escenario "Gráfico de evolución temporal del humor global" y se agrega "Eje del gráfico con valores fuera del rango mínimo". **Por qué:** con el eje fijo de -10 a +10 los promedios diarios (casi siempre entre -3 y +3) se veían como una línea plana; la implementación ya usaba un rango sugerido de -3 a +3, que no cumplía el criterio de la v3 (hallazgo de la revisión de diseño del 2026-11-16). Decisión de la PO del 2026-11-16. La escala de -10 a +10 de la leyenda y de la barra "Mundo" no cambia (PDF §10.4).

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global *(PDF, sección 4.1)*,
**quiero** ver en un mapa del mundo el humor de cada continente en una fecha que yo elija dentro del rango con información disponible,
**para** identificar de un vistazo qué regiones están de mejor o peor humor y cómo cambia ese humor de un día a otro.

**Prioridad:** Alta *(es la vista principal del proyecto: PDF, sección 4.3.2)*
**Estimación:** sin cambio de alcance respecto de HU-DASH-001-v3; sigue pendiente su reestimación en Planning Poker.
**Depende de contrato de API:** Sí — los mismos de HU-DASH-001-v3: `GET /api/v1/dashboards/map` (`contrato-dashboards.openapi.yaml`, esquema `MapaHumor`) y `GET /api/v1/sentiment` con `desde` y `hasta` (`contrato-sentimiento-diccionario.openapi.yaml`, campo `serie_temporal`).
**Valor de humor que consume:** `humor_promedio`, calculado por el backend. No aplica ninguna variante propia del algoritmo.

**Puntos pendientes de decisión del equipo:** los de HU-DASH-001-v3, sin cambios (`enum` de continentes y fecha que se muestra al abrir). El punto 4 (rangos de color) quedó resuelto por la corrección de la PO del 2026-11-11: neutro entre -0,5 y +0,5.

### Criterios de aceptación (Gherkin)

Se mantienen sin cambios los escenarios de HU-DASH-001-v3, salvo "Gráfico de evolución temporal del humor global", que se reemplaza por el siguiente. Se agrega un escenario.

```gherkin
Escenario: Gráfico de evolución temporal del humor global
  Dado que GET /api/v1/sentiment con desde = F_min y hasta = F_max devuelve una serie_temporal con N fechas
  Y todos sus valores de humor_promedio están entre -3 y +3
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra un gráfico de líneas con exactamente N puntos, 1 por cada fecha de la serie
  Y el eje vertical del gráfico va de -3 a +3

Escenario: Eje del gráfico con valores fuera del rango mínimo
  Dado que la serie_temporal tiene un día con humor_promedio = -3.4 y otro con +6.3
  Cuando la vista dibuja el gráfico de evolución temporal
  Entonces el eje vertical va de -4 a +7, con límites enteros que contienen todos los valores
  Y el eje siempre incluye el 0 y nunca sale de la escala de -10 a +10
```

### Definition of Done
La de HU-DASH-001-v3. Además:
- Pruebas del eje en `frontend/src/componentes/GraficoEvolucion.test.jsx` y de la función `rangoEjeHumor` en `frontend/src/utilidades/humor.test.js`, con la API simulada.

**Estado de implementación (2026-11-16):** implementada en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR.

---

## HU-DASH-001-v3 — Dashboard mapa mundial de humor y evolución temporal (DEPRECADA)

> **Estado: Deprecada (2026-11-16).** Reemplazada por **HU-DASH-001-v4**. Se conserva sin cambios para trazabilidad. Motivo: el eje fijo de -10 a +10 del gráfico de evolución aplanaba la línea; la PO decidió un eje adaptable con rango mínimo de -3 a +3.

**Reemplaza a:** HU-DASH-001-v2 (Deprecada). **Qué cambió:** (a) el mapa obtiene sus datos de un endpoint único, `GET /api/v1/dashboards/map`, que entrega el humor global, el de los 5 continentes y el rango de fechas con información, en lugar de una llamada a `/sentiment` por continente; (b) se agrega un gráfico de evolución temporal del humor global. **Por qué:** decisiones de equipo de la sesión del 2026-10-05, que cierran los puntos pendientes 2 y 3 y dan respaldo funcional a Chart.js, aprobado en ADR-005 sin historia que lo pidiera (hallazgos H-4 y H-5 de `Revision-consistencia-EPIC-DASH-2026-10-05.md`).

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global *(PDF, sección 4.1)*,
**quiero** ver en un mapa del mundo el humor de cada continente en una fecha que yo elija dentro del rango con información disponible,
**para** identificar de un vistazo qué regiones están de mejor o peor humor y cómo cambia ese humor de un día a otro.

**Prioridad:** Alta *(es la vista principal del proyecto: PDF, sección 4.3.2)*
**Estimación (Planning Poker P3):** 5 puntos *(valor estimado en P3 para el alcance original. Esta versión agrega el gráfico de evolución temporal, por lo que el alcance creció y los 5 puntos ya no son representativos: el equipo debe reestimar la historia en Planning Poker. No se propone aquí una cifra nueva)*
**Depende de contrato de API:** Sí — (1) `GET /api/v1/dashboards/map` con parámetro de query `fecha` — ver `contrato-dashboards.openapi.yaml`, esquema `MapaHumor` (`global`, `continentes`, `fecha_minima_con_datos`, `fecha_maxima_con_datos`); (2) `GET /api/v1/sentiment` con `desde` y `hasta` (HU-SENT-004) para el gráfico temporal — ver `contrato-sentimiento-diccionario.openapi.yaml`, esquema `SentimientoAgregado`, campo `serie_temporal`.
**Valor de humor que consume:** `humor_promedio` (promedio de `valor_humor` de las noticias que cumplen el filtro), calculado por el backend. No aplica ninguna variante propia del algoritmo.

**Puntos pendientes de decisión del equipo** (no resueltos por este documento):
1. **Lista de continentes: resuelta; `enum` pendiente.** La lista es la confirmada por el equipo el 2026-09-28 en HU-RSS-009 (`HU-RSS-captura.md`; `contrato-canales-fuentes-rss.openapi.yaml` v1.6.0): los 5 continentes habitados — América, Europa, Asia, África y Oceanía. La maqueta, que asumía seis (América del Norte y América del Sur por separado), debe ajustarse a estos cinco. Sigue pendiente: los contratos definen `continente` como `string` libre; se recomienda convertirlo en un `enum` con esos cinco valores en ambos contratos, para que backend y frontend usen exactamente los mismos literales.
2. **Origen de los datos del mapa: resuelto.** Endpoint único `GET /api/v1/dashboards/map` (decisión de equipo, 2026-10-05), previsto por el PDF en la sección 10.2. Una sola llamada por fecha.
3. **Rango de fechas con información: resuelto.** Lo entrega el mismo endpoint en `fecha_minima_con_datos` y `fecha_maxima_con_datos`. Sigue pendiente confirmar la fecha que se muestra al abrir la vista: el contrato propone la fecha máxima con datos.
4. **Rangos de color.** La maqueta clasifica solo por signo (mayor que 0 positivo, menor que 0 negativo, igual a 0 neutro). El equipo no ha definido umbrales oficiales para "positivo", "neutro" o "negativo".

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Visualización del humor por continente en la fecha elegida
  Dado que el backend dispone de humor agregado para la fecha 2026-10-02 en los 5 continentes (América, Europa, Asia, África, Oceanía)
  Cuando el usuario abre el dashboard "Mapa de humor" con esa fecha seleccionada
  Entonces el mapa muestra exactamente 1 marcador por cada uno de los 5 continentes
  Y cada marcador muestra el humor_promedio de su continente con 1 decimal y signo explícito cuando es positivo

Escenario: Humor global de la fecha elegida
  Dado que el backend dispone de humor agregado global para la fecha seleccionada
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra el humor_promedio global con 1 decimal
  Y muestra la cantidad_noticias_evaluadas que sustenta ese valor

Escenario: Cambio de fecha dentro del rango con información
  Dado que el dashboard está mostrando la fecha 2026-10-02
  Cuando el usuario selecciona la fecha 2026-09-28, que pertenece al rango con información
  Entonces los valores de todos los marcadores y del humor global pasan a ser los de 2026-09-28
  Y la página no se recarga

Escenario: Selector de fecha limitado al rango con información
  Dado que el backend informa fecha_minima_con_datos = F_min y fecha_maxima_con_datos = F_max
  Cuando el usuario abre el selector de fecha
  Entonces el selector no permite elegir fechas anteriores a F_min ni posteriores a F_max

Escenario: Continente sin noticias evaluadas en la fecha elegida
  Dado que para un continente el backend responde humor_promedio = null y cantidad_noticias_evaluadas = 0
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces el marcador de ese continente muestra el texto "Sin datos"
  Y la vista no muestra ningún mensaje de error

Escenario: Clasificación visual por signo del humor
  Dado un continente con humor_promedio = +3.4, otro con -4.1 y otro con 0.0
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces el primero se representa como positivo, el segundo como negativo y el tercero como neutro
  Y la vista incluye una leyenda que explica las 4 representaciones (positivo, neutro, negativo, sin datos)

Escenario: Gráfico de evolución temporal del humor global
  Dado que GET /api/v1/sentiment con desde = F_min y hasta = F_max devuelve una serie_temporal con N fechas
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra un gráfico de líneas con exactamente N puntos, 1 por cada fecha de la serie
  Y el eje vertical del gráfico usa la escala fija de -10 a +10

Escenario: Fecha sin noticias evaluadas dentro de la serie temporal
  Dado que una fecha de la serie_temporal tiene humor_promedio = null
  Cuando la vista dibuja el gráfico de evolución temporal
  Entonces esa fecha no se representa con el valor 0
  Y la línea del gráfico se interrumpe en esa fecha

Escenario: El backend no responde o responde con error
  Dado que GET /api/v1/dashboards/map responde con código HTTP 500 o no responde dentro del timeout configurado
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra un mensaje de error legible para el usuario
  Y no queda la pantalla en blanco ni un indicador de carga indefinido
```

**Nota de grounding (lista de noticias en el dashboard de humor):** el PDF (sección 4.3.2) pide además que el dashboard de humor ofrezca "una lista de las noticias que más han influido en el cálculo del humor". Ese requisito se cubre con HU-DASH-002; el equipo debe confirmar si basta con que la lista esté en una vista propia accesible desde el menú (como en la maqueta) o si debe mostrarse dentro de la misma vista del mapa.

**Nota de grounding (escala):** la escala de -10 a +10 que muestra la leyenda proviene del PDF (sección 10.4) y de la sección 11 de las instrucciones del proyecto.

### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto — código revisado por al menos 1 integrante vía Pull Request, pruebas unitarias con dependencias externas aisladas mediante mocks, cobertura ≥ 80% verificada en GitHub Actions, SonarQube sin issues críticos, build y despliegue con `needs: [test, sonarqube]`.) Adicionalmente:
- La vista consume `GET /api/v1/dashboards/map` y `GET /api/v1/sentiment` reales; no quedan datos de ejemplo en el camino de producción.
- Pruebas unitarias con la llamada a la API simulada mediante mock, cubriendo al menos los 9 escenarios Gherkin anteriores. Nunca pruebas unitarias con llamadas reales al backend ni al servidor de teselas del mapa.
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.
- `ADR-005-stack-frontend-dashboards.md` en estado Aceptado.
- `contrato-dashboards.openapi.yaml` aprobado por el equipo y endpoint de mapa implementado en el backend.
- Puntos pendientes 1 a 4 de esta historia resueltos y reflejados en el contrato.

---

## HU-DASH-001-v2 — Dashboard mapa mundial de humor (DEPRECADA)

> **Estado: Deprecada (2026-10-05).** Reemplazada por **HU-DASH-001-v3**. Se conserva sin cambios para trazabilidad. Motivo: dependía de una llamada a `/sentiment` por continente y no incluía el gráfico de evolución temporal.

**Reemplaza a:** HU-DASH-001 (Deprecada). **Qué cambió:** la lista de continentes pasa de 6 a los 5 ya confirmados por el equipo en HU-RSS-009; se actualizan el punto pendiente 1 y los dos escenarios Gherkin que usaban la cifra. **Por qué:** HU-DASH-001 contradecía una decisión vigente de EPIC-RSS (hallazgo H-1 de `Revision-consistencia-EPIC-DASH-2026-10-05.md`). El resto de la historia no cambia.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global *(PDF, sección 4.1)*,
**quiero** ver en un mapa del mundo el humor de cada continente en una fecha que yo elija dentro del rango con información disponible,
**para** identificar de un vistazo qué regiones están de mejor o peor humor y cómo cambia ese humor de un día a otro.

**Prioridad:** Alta *(es la vista principal del proyecto: PDF, sección 4.3.2)*
**Estimación (Planning Poker P3):** 5 puntos *(ya estimado formalmente en el Planning Poker de la Práctica P3 — ver `Anexo-I-Planificacion-entregado-P3.md`; no es un valor definitivo: el detalle de esta historia se escribió después de estimar, por lo que el equipo debe revalidar si 5 puntos sigue siendo representativo)*
**Depende de contrato de API:** Sí — `GET /api/v1/sentiment` con parámetros de query `continente`, `desde` y `hasta` (HU-SENT-004) — ver `contrato-sentimiento-diccionario.openapi.yaml`, tag `sentiment`, esquema `SentimientoAgregado` (`humor_promedio`, `cantidad_noticias_evaluadas`, `serie_temporal`).
**Valor de humor que consume:** `humor_promedio` (promedio de `valor_humor` de las noticias que cumplen el filtro), calculado por el backend. No aplica ninguna variante propia del algoritmo.

**Puntos pendientes de decisión del equipo** (no resueltos por este documento):
1. **Lista de continentes: resuelta; `enum` pendiente.** La lista es la confirmada por el equipo el 2026-09-28 en HU-RSS-009 (`HU-RSS-captura.md`; `contrato-canales-fuentes-rss.openapi.yaml` v1.6.0): los 5 continentes habitados — América, Europa, Asia, África y Oceanía. La maqueta, que asumía seis (América del Norte y América del Sur por separado), debe ajustarse a estos cinco. Sigue pendiente: los contratos definen `continente` como `string` libre; se recomienda convertirlo en un `enum` con esos cinco valores en ambos contratos, para que backend y frontend usen exactamente los mismos literales.
2. **Cómo obtiene el mapa los datos de todos los continentes.** El contrato actual devuelve un único `SentimientoAgregado` por llamada. El mapa necesita uno por continente, lo que hoy implica una llamada por continente. El PDF (sección 10.2) prevé además un recurso `/dashboards` con `GET (nube-palabras, mapa)`. El equipo debe decidir entre N llamadas a `/sentiment` o un endpoint de mapa que devuelva todos los continentes en una sola respuesta.
3. **Rango de fechas con información.** El PDF (sección 4.3.2) pide que el usuario elija la fecha "en el rango de fechas para el que se dispone información". El contrato no expone ese rango (fecha mínima y máxima con datos). Debe definirse de dónde lo obtiene el frontend.
4. **Rangos de color.** La maqueta clasifica solo por signo (mayor que 0 positivo, menor que 0 negativo, igual a 0 neutro). El equipo no ha definido umbrales oficiales para "positivo", "neutro" o "negativo".

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Visualización del humor por continente en la fecha elegida
  Dado que el backend dispone de humor agregado para la fecha 2026-10-02 en los 5 continentes (América, Europa, Asia, África, Oceanía)
  Cuando el usuario abre el dashboard "Mapa de humor" con esa fecha seleccionada
  Entonces el mapa muestra exactamente 1 marcador por cada uno de los 5 continentes
  Y cada marcador muestra el humor_promedio de su continente con 1 decimal y signo explícito cuando es positivo

Escenario: Humor global de la fecha elegida
  Dado que el backend dispone de humor agregado global para la fecha seleccionada
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra el humor_promedio global con 1 decimal
  Y muestra la cantidad_noticias_evaluadas que sustenta ese valor

Escenario: Cambio de fecha dentro del rango con información
  Dado que el dashboard está mostrando la fecha 2026-10-02
  Cuando el usuario selecciona la fecha 2026-09-28, que pertenece al rango con información
  Entonces los valores de todos los marcadores y del humor global pasan a ser los de 2026-09-28
  Y la página no se recarga

Escenario: Selector de fecha limitado al rango con información
  Dado que el rango con información va de la fecha F_min a la fecha F_max
  Cuando el usuario abre el selector de fecha
  Entonces el selector no permite elegir fechas anteriores a F_min ni posteriores a F_max

Escenario: Continente sin noticias evaluadas en la fecha elegida
  Dado que para un continente el backend responde humor_promedio = null y cantidad_noticias_evaluadas = 0
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces el marcador de ese continente muestra el texto "Sin datos"
  Y la vista no muestra ningún mensaje de error

Escenario: Clasificación visual por signo del humor
  Dado un continente con humor_promedio = +3.4, otro con -4.1 y otro con 0.0
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces el primero se representa como positivo, el segundo como negativo y el tercero como neutro
  Y la vista incluye una leyenda que explica las 4 representaciones (positivo, neutro, negativo, sin datos)

Escenario: El backend no responde o responde con error
  Dado que GET /api/v1/sentiment responde con código HTTP 500 o no responde dentro del timeout configurado
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra un mensaje de error legible para el usuario
  Y no queda la pantalla en blanco ni un indicador de carga indefinido
```

**Nota de grounding (lista de noticias en el dashboard de humor):** el PDF (sección 4.3.2) pide además que el dashboard de humor ofrezca "una lista de las noticias que más han influido en el cálculo del humor". Ese requisito se cubre con HU-DASH-002; el equipo debe confirmar si basta con que la lista esté en una vista propia accesible desde el menú (como en la maqueta) o si debe mostrarse dentro de la misma vista del mapa.

**Nota de grounding (escala):** la escala de -10 a +10 que muestra la leyenda proviene del PDF (sección 10.4) y de la sección 11 de las instrucciones del proyecto.

### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto — código revisado por al menos 1 integrante vía Pull Request, pruebas unitarias con dependencias externas aisladas mediante mocks, cobertura ≥ 80% verificada en GitHub Actions, SonarQube sin issues críticos, build y despliegue con `needs: [test, sonarqube]`.) Adicionalmente:
- La vista consume `GET /api/v1/sentiment` real; no quedan datos de ejemplo en el camino de producción.
- Pruebas unitarias con la llamada a la API simulada mediante mock, cubriendo al menos los 7 escenarios Gherkin anteriores. Nunca pruebas unitarias con llamadas reales al backend ni al servidor de teselas del mapa.
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.
- `ADR-005-stack-frontend-dashboards.md` en estado Aceptado.
- Puntos pendientes 1 a 4 de esta historia resueltos y reflejados en el contrato.

---

## HU-DASH-001 — Dashboard mapa mundial de humor (DEPRECADA)

> **Estado: Deprecada (2026-10-05).** Reemplazada por **HU-DASH-001-v2**. Se conserva sin cambios para trazabilidad. Motivo: asumía 6 continentes y daba la lista por no definida, en contradicción con la decisión del equipo en HU-RSS-009 (5 continentes).

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global *(PDF, sección 4.1)*,
**quiero** ver en un mapa del mundo el humor de cada continente en una fecha que yo elija dentro del rango con información disponible,
**para** identificar de un vistazo qué regiones están de mejor o peor humor y cómo cambia ese humor de un día a otro.

**Prioridad:** Alta *(es la vista principal del proyecto: PDF, sección 4.3.2)*
**Estimación (Planning Poker P3):** 5 puntos *(ya estimado formalmente en el Planning Poker de la Práctica P3 — ver `Anexo-I-Planificacion-entregado-P3.md`; no es un valor definitivo: el detalle de esta historia se escribió después de estimar, por lo que el equipo debe revalidar si 5 puntos sigue siendo representativo)*
**Depende de contrato de API:** Sí — `GET /api/v1/sentiment` con parámetros de query `continente`, `desde` y `hasta` (HU-SENT-004) — ver `contrato-sentimiento-diccionario.openapi.yaml`, tag `sentiment`, esquema `SentimientoAgregado` (`humor_promedio`, `cantidad_noticias_evaluadas`, `serie_temporal`).
**Valor de humor que consume:** `humor_promedio` (promedio de `valor_humor` de las noticias que cumplen el filtro), calculado por el backend. No aplica ninguna variante propia del algoritmo.

**Puntos pendientes de decisión del equipo** (no resueltos por este documento):
1. **Lista cerrada de continentes.** El contrato define `continente` como `string` libre y la carga inicial de fuentes por continente (HU-RSS-009) aún no fija la lista definitiva. La maqueta asume seis: América del Norte, América del Sur, Europa, África, Asia y Oceanía. Se recomienda convertir el parámetro en un `enum` en el contrato para que backend y frontend usen exactamente los mismos valores.
2. **Cómo obtiene el mapa los datos de todos los continentes.** El contrato actual devuelve un único `SentimientoAgregado` por llamada. El mapa necesita uno por continente, lo que hoy implica una llamada por continente. El PDF (sección 10.2) prevé además un recurso `/dashboards` con `GET (nube-palabras, mapa)`. El equipo debe decidir entre N llamadas a `/sentiment` o un endpoint de mapa que devuelva todos los continentes en una sola respuesta.
3. **Rango de fechas con información.** El PDF (sección 4.3.2) pide que el usuario elija la fecha "en el rango de fechas para el que se dispone información". El contrato no expone ese rango (fecha mínima y máxima con datos). Debe definirse de dónde lo obtiene el frontend.
4. **Rangos de color.** La maqueta clasifica solo por signo (mayor que 0 positivo, menor que 0 negativo, igual a 0 neutro). El equipo no ha definido umbrales oficiales para "positivo", "neutro" o "negativo".

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Visualización del humor por continente en la fecha elegida
  Dado que el backend dispone de humor agregado para la fecha 2026-10-02 en 6 continentes
  Cuando el usuario abre el dashboard "Mapa de humor" con esa fecha seleccionada
  Entonces el mapa muestra exactamente 1 marcador por cada uno de los 6 continentes
  Y cada marcador muestra el humor_promedio de su continente con 1 decimal y signo explícito cuando es positivo

Escenario: Humor global de la fecha elegida
  Dado que el backend dispone de humor agregado global para la fecha seleccionada
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra el humor_promedio global con 1 decimal
  Y muestra la cantidad_noticias_evaluadas que sustenta ese valor

Escenario: Cambio de fecha dentro del rango con información
  Dado que el dashboard está mostrando la fecha 2026-10-02
  Cuando el usuario selecciona la fecha 2026-09-28, que pertenece al rango con información
  Entonces los valores de todos los marcadores y del humor global pasan a ser los de 2026-09-28
  Y la página no se recarga

Escenario: Selector de fecha limitado al rango con información
  Dado que el rango con información va de la fecha F_min a la fecha F_max
  Cuando el usuario abre el selector de fecha
  Entonces el selector no permite elegir fechas anteriores a F_min ni posteriores a F_max

Escenario: Continente sin noticias evaluadas en la fecha elegida
  Dado que para un continente el backend responde humor_promedio = null y cantidad_noticias_evaluadas = 0
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces el marcador de ese continente muestra el texto "Sin datos"
  Y la vista no muestra ningún mensaje de error

Escenario: Clasificación visual por signo del humor
  Dado un continente con humor_promedio = +3.4, otro con -4.1 y otro con 0.0
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces el primero se representa como positivo, el segundo como negativo y el tercero como neutro
  Y la vista incluye una leyenda que explica las 4 representaciones (positivo, neutro, negativo, sin datos)

Escenario: El backend no responde o responde con error
  Dado que GET /api/v1/sentiment responde con código HTTP 500 o no responde dentro del timeout configurado
  Cuando el usuario abre el dashboard "Mapa de humor"
  Entonces la vista muestra un mensaje de error legible para el usuario
  Y no queda la pantalla en blanco ni un indicador de carga indefinido
```

**Nota de grounding (lista de noticias en el dashboard de humor):** el PDF (sección 4.3.2) pide además que el dashboard de humor ofrezca "una lista de las noticias que más han influido en el cálculo del humor". Ese requisito se cubre con HU-DASH-002; el equipo debe confirmar si basta con que la lista esté en una vista propia accesible desde el menú (como en la maqueta) o si debe mostrarse dentro de la misma vista del mapa.

**Nota de grounding (escala):** la escala de -10 a +10 que muestra la leyenda proviene del PDF (sección 10.4) y de la sección 11 de las instrucciones del proyecto.

### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto — código revisado por al menos 1 integrante vía Pull Request, pruebas unitarias con dependencias externas aisladas mediante mocks, cobertura ≥ 80% verificada en GitHub Actions, SonarQube sin issues críticos, build y despliegue con `needs: [test, sonarqube]`.) Adicionalmente:
- La vista consume `GET /api/v1/sentiment` real; no quedan datos de ejemplo en el camino de producción.
- Pruebas unitarias con la llamada a la API simulada mediante mock, cubriendo al menos los 7 escenarios Gherkin anteriores. Nunca pruebas unitarias con llamadas reales al backend ni al servidor de teselas del mapa.
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.
- `ADR-005-stack-frontend-dashboards.md` en estado Aceptado.
- Puntos pendientes 1 a 4 de esta historia resueltos y reflejados en el contrato.

---

## HU-DASH-002-v4 — Listado de noticias más influyentes, con la explicación de su humor y filtro por método de cálculo

**Reemplaza a:** HU-DASH-002-v3 (Deprecada). **Qué cambió:** el listado agrega el filtro "Cálculo" (Todos, Diccionario, Modelo de ML), y `GET /api/v1/news` agrega el parámetro `metodo` (`todos`, `diccionario`, `ml`). **Por qué:** desde HU-SENT-002-v5, el modelo de ML calcula las noticias que no alcanzan el mínimo de términos (cerca de la mitad tras la carga de léxico del 2026-11-29). Sus valores suelen ser cercanos a 0, porque el modelo de regresión tiende a la media (ADR-007). Con el orden por influencia (|valor_humor|) quedan al final del listado y la PO no encontró ninguna con la etiqueta "ML". Decisión de la PO del 2026-11-29. El resto de la historia no cambia.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global,
**quiero** filtrar el listado de noticias según cómo se calculó su humor (por diccionario o por el modelo de ML), además de los filtros existentes,
**para** revisar por separado las noticias que calculó el modelo y comparar su valor con el de las calculadas por diccionario.

**Prioridad:** Media
**Estimación:** S, a modo de punto de partida. El equipo debe validarla en Planning Poker; no es un valor definitivo.
**Depende de contrato de API:** Sí — `GET /api/v1/news` (parámetro `metodo`) y `GET /api/v1/news/{id}` — ver `contrato-noticias.openapi.yaml` (v1.4.0).
**Variante del algoritmo:** la misma de HU-DASH-002-v3. El filtro usa `metodo_calculo` (HU-SENT-002-v5): "diccionario" es el promedio simple (ADR-003) y "ml" es la predicción del modelo local (ADR-007).

**Decisiones:** las 6 de HU-DASH-002-v3 se mantienen. Se agrega:
7. **Filtro por método:** es una lista desplegable "Cálculo", junto a Continente y País, con el valor "Todos" por defecto. Al cambiarlo, el listado vuelve a la página 1. Con "Todos", el cliente no envía el parámetro, así que la llamada queda igual que en v3.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-DASH-002-v3. Se agregan:

```gherkin
Escenario: Filtrar las noticias calculadas por el modelo de ML
  Dado 5 noticias con metodo_calculo = "diccionario" y 1 con metodo_calculo = "ml"
  Cuando se envía GET a /api/v1/news?orden=influencia&metodo=ml
  Entonces la respuesta tiene total = 1
  Y esa noticia tiene metodo_calculo = "ml"

Escenario: Filtrar las noticias calculadas por diccionario
  Dado el mismo conjunto de noticias
  Cuando se envía GET a /api/v1/news?metodo=diccionario
  Entonces ninguna noticia de la respuesta tiene metodo_calculo = "ml"

Escenario: Sin filtro de método
  Cuando se envía GET a /api/v1/news?metodo=todos, o sin el parámetro metodo
  Entonces la respuesta incluye las noticias de ambos métodos (total = 6)

Escenario: Valor de método inválido
  Cuando se envía GET a /api/v1/news?metodo=gemini
  Entonces la respuesta es 400 con el esquema Error, igual que los demás parámetros inválidos

Escenario: Filtro en la vista
  Dado el listado de noticias abierto en la página 2
  Cuando el usuario elige "Modelo de ML" en el filtro "Cálculo"
  Entonces la vista pide las noticias con metodo = "ml" desde la página 1
```

### Definition of Done
(Bloque general DoD, sección 14.) Además de la DoD de HU-DASH-002-v3:
- `contrato-noticias.openapi.yaml` v1.4.0 revisado por el equipo.
- Pruebas del backend del filtro (`src/tests/test_news.py`) y del frontend, con la API simulada (`ListadoNoticias.test.jsx` y `cliente.test.js`).
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.

**Estado de implementación (2026-11-29):** implementada en la rama `feature/filtro-metodo-noticias`, pendiente de revisión en el PR.

---

## HU-DASH-002-v3 — Listado de noticias más influyentes, con la explicación de su humor (DEPRECADA)

> **Estado: Deprecada (2026-11-29).** Reemplazada por **HU-DASH-002-v4**. Se conserva sin cambios para trazabilidad. Motivo: no permitía filtrar por método de cálculo, y las noticias del modelo de ML quedaban al final del listado.

**Reemplaza a:** HU-DASH-002-v2 (Deprecada). **Qué cambió:** cada noticia del listado puede mostrar las palabras del diccionario que explican su valor de humor, con el valor de cada una y el cálculo del promedio; `GET /api/v1/news/{id}` agrega el campo `terminos`. **Por qué:** en la revisión del 2026-11-04 el profesor no podía ver por qué una noticia tenía un valor determinado. El dato ya existía (coincidencias de HU-SENT-008) pero ninguna vista ni endpoint lo exponía. Decisión de la PO del 2026-11-04. El resto de la historia no cambia.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global,
**quiero** ver el listado de las noticias que más han influido en el humor calculado, con su valor de humor, sus datos de origen y las palabras que explican ese valor, y poder filtrarlo,
**para** entender qué hechos concretos explican el humor que muestra el dashboard y comprobar cómo se calculó.

**Prioridad:** Alta
**Estimación:** sin estimar. HU-DASH-002-v2 quedó en 2 puntos de P3 pendiente de reestimar; esta versión agrega alcance. Punto de partida a validar por el equipo en Planning Poker, no un valor definitivo.
**Depende de contrato de API:** Sí — `GET /api/v1/news` y `GET /api/v1/news/{id}` — ver `contrato-noticias.openapi.yaml` (v1.2.0, campo `terminos` en `NoticiaDetalle`).
**Variante del algoritmo:** la explicación muestra los términos únicos coincidentes de HU-SENT-007-v3, persistidos por HU-SENT-008. Con `metodo_calculo = "diccionario"`, `valor_humor` es su promedio simple (ADR-003). Con `metodo_calculo = "ml"`, el valor lo calculó el modelo (HU-SENT-006) y las palabras se muestran solo como referencia.

**Decisiones:** las 4 de HU-DASH-002-v2 se mantienen. Se agregan:
5. **Explicación bajo demanda:** un botón "¿Por qué este valor?" por noticia pide `GET /news/{id}` solo al abrirse, para no cargar los términos de toda la página en el listado.
6. **Orden de los términos:** del más negativo al más positivo y, a igual valor, por palabra.

**Puntos pendientes de decisión del equipo:** el punto 1 de HU-DASH-002-v2 (ubicación en la interfaz) sigue abierto.

### Criterios de aceptación (Gherkin)

Se mantienen los 10 escenarios de HU-DASH-002-v2. Se agregan:

```gherkin
Escenario: Explicación del humor calculado por diccionario
  Dado una noticia con metodo_calculo = "diccionario" cuyas coincidencias son "crisis" (-6) y "war" (-4)
  Cuando el usuario presiona "¿Por qué este valor?" en esa noticia
  Entonces la vista muestra "crisis -6" y "war -4", en ese orden
  Y muestra el cálculo "(-6 -4) / 2 = -5.0", igual al valor_humor de la noticia

Escenario: Explicación del humor calculado por el modelo de ML
  Dado una noticia con metodo_calculo = "ml" y 1 término coincidente
  Cuando el usuario presiona "¿Por qué este valor?"
  Entonces la vista indica que el humor lo calculó el modelo de ML
  Y muestra el término coincidente como referencia, sin cálculo de promedio

Escenario: Noticia sin términos del diccionario
  Dado una noticia sin coincidencias registradas
  Cuando el usuario presiona "¿Por qué este valor?"
  Entonces la vista muestra "No se encontraron palabras del diccionario en esta noticia."

Escenario: Términos en el detalle por API
  Cuando se envía GET a /api/v1/news/{id} de una noticia con 2 coincidencias
  Entonces la respuesta incluye "terminos" con 2 elementos, cada uno con palabra, idioma y valor
  Y no incluye los términos de otras noticias
```

### Definition of Done
(Bloque general DoD, sección 14.) Además de la DoD de HU-DASH-002-v2:
- `contrato-noticias.openapi.yaml` v1.2.0 revisado por el equipo.
- Pruebas del backend del detalle con términos (`src/tests/test_news.py`) y del frontend de los 3 escenarios de la vista (`ListadoNoticias.test.jsx`), con la API simulada.
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.

**Estado de implementación (2026-11-04):** implementada en la rama `feature/explicacion-humor`, pendiente de revisión en el PR y de ratificación del equipo.

---

## HU-DASH-002-v2 — Listado de noticias más influyentes (DEPRECADA)

> **Estado: Deprecada (2026-11-04).** Reemplazada por **HU-DASH-002-v3**. Se conserva sin cambios para trazabilidad. Motivo: no mostraba qué palabras explican el valor de humor de cada noticia.

**Reemplaza a:** HU-DASH-002 (Deprecada). **Qué cambió:** se resuelven los 4 puntos pendientes y la historia pasa a depender de `contrato-noticias.openapi.yaml` (`GET /api/v1/news` y `GET /api/v1/news/{id}`). **Por qué:** propuesta de Valentín García (influencia = valor absoluto de `valor_humor`, paginación de 10 por defecto y 50 como máximo, filtros) con tres ajustes de la PO del 2026-10-18: día de referencia `COALESCE(fecha_publicacion, fecha_registro)`, desempate estable por `id` y parámetro `orden` (`fecha` o `influencia`). Se agregan 4 escenarios Gherkin.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global,
**quiero** ver el listado de las noticias que más han influido en el humor calculado, con su valor de humor y sus datos de origen, y poder filtrarlo,
**para** entender qué hechos concretos explican el humor que muestra el dashboard.

**Prioridad:** Alta
**Estimación (Planning Poker P3):** 2 puntos *(estimado en P3 sin contrato ni paginación; el alcance creció con los filtros, la paginación y el detalle, por lo que el equipo debe reestimar en Planning Poker. No se propone aquí una cifra nueva)*
**Depende de contrato de API:** Sí — `GET /api/v1/news` y `GET /api/v1/news/{id}` — ver `contrato-noticias.openapi.yaml` (v1.0.0).
**Valor de humor que consume:** `valor_humor` de cada noticia, calculado y persistido por el backend (HU-SENT-002-v3). La influencia (`|valor_humor|`) y el orden los calcula el backend. No aplica ninguna variante propia del algoritmo.

**Decisiones (antes puntos pendientes de HU-DASH-002):**
1. **Influencia** = valor absoluto de `valor_humor`: mientras más lejos de 0, más influyente. Con `orden=influencia`, desempata la fecha de referencia más reciente y después el `id`.
2. **Cantidad:** paginación con la convención de `/channels` y `/sources` (`items`, `pagina`, `tamanio_pagina`, `total`); 10 por página por defecto y 50 como máximo.
3. **Filtros:** `signo` (`todas`, `positivas`, `negativas`), `continente` (enum de 5), `pais` y `fecha` (día de referencia, la misma regla que el mapa). La vista usa signo, continente y país (2026-10-19, mismo selector de país que la nube); fecha queda disponible en la API.
4. **Nombres de campos:** los del modelo (`enlace_original`, `categoria_iptc`). La "fuente" que muestra la vista es el nombre del `CanalNoticias` (campo `canal`), porque `FuenteRSS` solo tiene url (hallazgo H-6). El frontend traduce el código IPTC a su nombre.

**Puntos pendientes de decisión del equipo:**
1. **Ubicación en la interfaz.** Sigue abierta la pregunta de HU-DASH-001-v3: basta con la vista propia del menú, o la lista debe aparecer también dentro del dashboard de humor.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Listado ordenado por influencia
  Dado que existen noticias con valor_humor +7.5, -7.2, -6.8 y +3.9
  Cuando el usuario abre la vista "Noticias"
  Entonces las noticias aparecen en el orden +7.5, -7.2, -6.8, +3.9
  Y ese orden corresponde al valor absoluto de valor_humor de mayor a menor

Escenario: Datos visibles de cada noticia
  Cuando el usuario abre la vista "Noticias"
  Entonces cada noticia muestra su título, su valor_humor con 1 decimal y signo, su canal, su continente, el nombre de su categoría IPTC y su fecha de referencia
  Y el título es un enlace al enlace_original de la noticia que se abre en una pestaña nueva

Escenario: Filtro de noticias positivas
  Dado que existen noticias con valor_humor positivo, negativo e igual a 0
  Cuando el usuario elige el filtro "Positivas"
  Entonces la lista muestra únicamente noticias con valor_humor mayor que 0

Escenario: Filtro de noticias negativas
  Dado que existen noticias con valor_humor positivo, negativo e igual a 0
  Cuando el usuario elige el filtro "Negativas"
  Entonces la lista muestra únicamente noticias con valor_humor menor que 0

Escenario: Filtro por continente
  Dado que existen noticias de canales de Europa y de Oceanía
  Cuando el usuario elige el continente "Europa"
  Entonces la lista muestra únicamente noticias de canales de Europa

Escenario: Noticias sin humor calculado
  Dado que existen noticias con valor_humor = null
  Cuando el usuario abre la vista "Noticias"
  Entonces esas noticias no aparecen en el listado

Escenario: Paginación estable
  Dado que existen 25 noticias con humor calculado
  Cuando el usuario recorre las páginas 1, 2 y 3 de 10 noticias
  Entonces ve exactamente 25 noticias distintas, sin repetir ni saltar ninguna
  Y la vista indica la página actual y el total de noticias

Escenario: Desempate por fecha y por id
  Dado dos noticias con el mismo |valor_humor|
  Cuando el listado se ordena por influencia
  Entonces aparece primero la de fecha de referencia más reciente y, si coincide, la de id mayor

Escenario: Filtro sin resultados
  Dado que ninguna noticia cumple el filtro elegido
  Cuando el usuario aplica ese filtro
  Entonces la vista muestra el mensaje "No hay noticias para este filtro"
  Y no muestra ningún mensaje de error

Escenario: Detalle de una noticia inexistente
  Cuando se envía GET a /api/v1/news/999 y esa noticia no existe
  Entonces el sistema responde con código HTTP 404 y codigo "NOTICIA_NO_ENCONTRADA"
```

**Nota de grounding (categoría):** la categoría es el primer nivel de IPTC Media Topics (PDF, sección 3, Alcance, punto 3); la noticia la hereda de su fuente (HU-RSS-002).

### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto.) Adicionalmente:
- `contrato-noticias.openapi.yaml` aprobado por el equipo.
- La vista consume el endpoint real; el orden por influencia, los filtros y la paginación los aplica el backend.
- Pruebas del backend de los escenarios anteriores (implementadas en `src/tests/test_news.py`).
- Pruebas unitarias del frontend con la llamada a la API simulada mediante mock (herramienta pendiente, `ADR-005-stack-frontend-dashboards.md`).
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.

---

## HU-DASH-002 — Listado de noticias más influyentes (DEPRECADA)

> **Estado: Deprecada (2026-10-19).** Reemplazada por **HU-DASH-002-v2**. Se conserva sin cambios para trazabilidad. Motivo: tenía 4 puntos pendientes y ningún contrato de API.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global,
**quiero** ver el listado de las noticias que más han influido en el humor calculado, con su valor de humor y sus datos de origen,
**para** entender qué hechos concretos explican el humor que muestra el dashboard.

**Prioridad:** Alta
**Estimación (Planning Poker P3):** 2 puntos *(ya estimado en P3; valor de partida sujeto a revalidación del equipo, en especial porque el contrato de API que necesita todavía no existe)*
**Depende de contrato de API:** Sí — recurso nuevo, **no existe todavía en ningún contrato**. El PDF (sección 10.2) exige `/news` con `GET (lista, detalle, filtros, influyentes)`. Debe crearse el contrato antes de integrar esta historia.
**Valor de humor que consume:** `valor_humor` de cada noticia, calculado y persistido por el backend (HU-SENT-002-v2 y HU-SENT-003). No aplica ninguna variante propia del algoritmo.

**Puntos pendientes de decisión del equipo:**
1. **Definición de "influyente".** El PDF no la define. La maqueta usa el valor absoluto de `valor_humor` (mientras más lejos de 0, más influyente). Es una definición propuesta, no decidida: el equipo debe ratificarla o reemplazarla, y el orden debe calcularlo el backend, no el frontend.
2. **Cantidad máxima de noticias del listado.** No hay cifra en el PDF. Debe fijarse un límite o una paginación coherente con la convención ya usada en `/channels` y `/sources` (`items`, `pagina`, `tamanio_pagina`, `total`).
3. **Filtros.** El PDF menciona "filtros" sin detallarlos. La maqueta filtra por signo (todas, positivas, negativas). Falta decidir si se filtra también por continente y por fecha, en coherencia con HU-DASH-001-v3.
4. **Nombres de campos.** La maqueta supuso `enlace` y `categoria`; el modelo `Noticia` vigente en `docs/architecture.md` (sección 5) usa `enlace_original` y `categoria_iptc`. El contrato debe seguir el modelo, y los datos de ejemplo deben corregirse a esos nombres.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Listado ordenado por influencia
  Dado que existen noticias con valor_humor +7.5, -7.2, -6.8 y +3.9
  Cuando el usuario abre la vista "Noticias"
  Entonces las noticias aparecen en el orden +7.5, -7.2, -6.8, +3.9
  Y ese orden corresponde al valor absoluto de valor_humor de mayor a menor

Escenario: Datos visibles de cada noticia
  Cuando el usuario abre la vista "Noticias"
  Entonces cada noticia muestra su título, su valor_humor con 1 decimal y signo, su fuente, su continente, su categoría IPTC y su fecha de publicación
  Y el título es un enlace al enlace_original de la noticia que se abre en una pestaña nueva

Escenario: Filtro de noticias positivas
  Dado que existen noticias con valor_humor positivo, negativo e igual a 0
  Cuando el usuario elige el filtro "Positivas"
  Entonces la lista muestra únicamente noticias con valor_humor mayor que 0

Escenario: Filtro de noticias negativas
  Dado que existen noticias con valor_humor positivo, negativo e igual a 0
  Cuando el usuario elige el filtro "Negativas"
  Entonces la lista muestra únicamente noticias con valor_humor menor que 0

Escenario: Noticias sin humor calculado
  Dado que existen noticias con valor_humor = null (pendientes de cálculo, ver HU-SENT-003)
  Cuando el usuario abre la vista "Noticias"
  Entonces esas noticias no aparecen en el listado

Escenario: Filtro sin resultados
  Dado que ninguna noticia cumple el filtro elegido
  Cuando el usuario aplica ese filtro
  Entonces la vista muestra el mensaje "No hay noticias para este filtro"
  Y no muestra ningún mensaje de error
```

**Nota de grounding (categoría):** la categoría mostrada es el primer nivel de IPTC Media Topics, tal como exige el PDF (sección 3, Alcance, punto 3).

### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto.) Adicionalmente:
- Contrato de `/news` creado y aprobado por el equipo, originado en esta historia.
- La vista consume el endpoint real; el orden por influencia y el límite de resultados los aplica el backend.
- Pruebas unitarias con la llamada a la API simulada mediante mock, cubriendo los 6 escenarios Gherkin anteriores.
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.

---

## HU-DASH-003-v2 — Nube de palabras influyentes con filtros

**Reemplaza a:** HU-DASH-003 (Deprecada). **Qué cambió:** se define el peso de una palabra y el origen de sus datos, y la historia pasa a depender de HU-SENT-008 y de `contrato-dashboards.openapi.yaml`. **Por qué:** HU-DASH-003 dependía de coincidencias término–noticia que ninguna historia persistía, y su ejemplo de peso contradecía HU-SENT-007 (hallazgos H-2 y H-3 de `Revision-consistencia-EPIC-DASH-2026-10-05.md`). Decisiones de equipo de la sesión del 2026-10-05. Los criterios de aceptación no cambian.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global,
**quiero** ver una nube con las palabras que más influyen en el cálculo del humor, pudiendo filtrarla por continente o por país,
**para** reconocer qué términos dominan el humor de una región sin tener que leer noticia por noticia.

**Prioridad:** Media *(el PDF la exige en la sección 4.3.1, pero depende de más decisiones abiertas que las otras dos vistas)*
**Estimación (Planning Poker P3):** 5 puntos *(ya estimado en P3; valor de partida sujeto a revalidación del equipo: la definición de "influencia" de una palabra y su relación con el camino de ML no estaban resueltas al estimar)*
**Depende de contrato de API:** Sí — `GET /api/v1/dashboards/word-cloud` con parámetros de query `continente`, `pais` y `limite` — ver `contrato-dashboards.openapi.yaml`, esquema `NubePalabras`.
**Valor de humor que consume:** el `valor` de cada término del diccionario (escala -10 a +10, HU-SENT-001) y su `peso`, calculado por el backend como la cantidad de noticias del filtro que contienen el término (HU-SENT-008). No aplica ninguna variante propia del algoritmo.

**Puntos pendientes de decisión del equipo:**
1. **Definición de "influencia" de una palabra: resuelto.** Peso = cantidad de noticias del filtro que contienen el término (decisión de equipo, 2026-10-05). Cada término cuenta una sola vez por noticia, en coherencia con HU-SENT-007 y `ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`; no se cuentan las repeticiones dentro de un mismo texto.
2. **Relación con el camino de ML: resuelto.** La nube se construye siempre a partir de las coincidencias con el diccionario, que HU-SENT-008 registra en una tabla de unión para toda noticia capturada, también cuando su humor lo calcula el modelo de ML.
3. **Filtro por país.** El PDF pide filtro "por continente o país". La maqueta implementa solo continente. Falta definir de dónde sale la lista de países (`CanalNoticias.pais` es opcional en el modelo vigente).
4. **Cantidad máxima de palabras.** No hay cifra en el PDF; debe fijarse un límite para que la nube sea legible. El contrato ya expone el parámetro `limite`, sin valor por defecto ni máximo.
5. **Idioma.** Los términos son únicos por palabra e idioma (HU-SENT-001). Falta decidir si la nube mezcla español e inglés y cómo trata una misma palabra presente en ambos idiomas.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Tamaño proporcional a la influencia
  Dado un conjunto de palabras con peso 100, 50 y 10
  Cuando el usuario abre la vista "Nube de palabras"
  Entonces la palabra de peso 100 se muestra con el tamaño de letra máximo
  Y cada una de las demás se muestra con un tamaño estrictamente menor que el de cualquier palabra de mayor peso

Escenario: Color según el signo del valor del término
  Dado una palabra con valor +8 y otra con valor -10 en el diccionario
  Cuando el usuario abre la vista "Nube de palabras"
  Entonces la primera se representa como positiva y la segunda como negativa
  Y la vista incluye una leyenda que explica ambas representaciones

Escenario: Filtro por continente
  Dado que la nube está mostrando las palabras de todo el mundo
  Cuando el usuario elige el continente "Asia"
  Entonces la nube muestra únicamente las palabras influyentes de Asia
  Y la página no se recarga

Escenario: Filtro por país
  Dado que existen canales con país informado
  Cuando el usuario elige un país
  Entonces la nube muestra únicamente las palabras influyentes de ese país

Escenario: Consulta del valor de una palabra
  Cuando el usuario sitúa el puntero sobre una palabra de la nube
  Entonces la vista muestra el valor de esa palabra en el diccionario, con signo

Escenario: Filtro sin palabras
  Dado que no hay palabras influyentes para el filtro elegido
  Cuando el usuario aplica ese filtro
  Entonces la vista muestra el mensaje "No hay palabras para este filtro"
  Y no muestra ningún mensaje de error
```

**Nota de grounding (diccionario opcional):** la corrección del 21/08/26 al PDF (sección 4.2.2) indica que el diccionario solo es obligatorio si se usa el método de evaluación de la sección 10.4. El equipo eligió un enfoque híbrido que conserva el diccionario (HU-SENT-007), por lo que la nube de palabras sigue teniendo una fuente de datos válida.

### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto.) Adicionalmente:
- `contrato-dashboards.openapi.yaml` aprobado por el equipo.
- HU-SENT-008 implementada y cumpliendo su propia Definition of Done.
- El peso de cada palabra lo calcula el backend; el frontend no implementa ninguna fórmula de influencia.
- Filtro por país implementado, además del filtro por continente.
- Pruebas unitarias con la llamada a la API simulada mediante mock, cubriendo los 6 escenarios Gherkin anteriores.
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.

---

## HU-DASH-003 — Nube de palabras influyentes con filtros (DEPRECADA)

> **Estado: Deprecada (2026-10-05).** Reemplazada por **HU-DASH-003-v2**. Se conserva sin cambios para trazabilidad. Motivo: no definía el peso de una palabra y dependía de un dato que el backend no persistía.

**Tipo:** Historia de Usuario
**Como** analista de medios o usuario interesado en la evolución del sentimiento global,
**quiero** ver una nube con las palabras que más influyen en el cálculo del humor, pudiendo filtrarla por continente o por país,
**para** reconocer qué términos dominan el humor de una región sin tener que leer noticia por noticia.

**Prioridad:** Media *(el PDF la exige en la sección 4.3.1, pero depende de más decisiones abiertas que las otras dos vistas)*
**Estimación (Planning Poker P3):** 5 puntos *(ya estimado en P3; valor de partida sujeto a revalidación del equipo: la definición de "influencia" de una palabra y su relación con el camino de ML no estaban resueltas al estimar)*
**Depende de contrato de API:** Sí — recurso nuevo, **no existe todavía en ningún contrato**. El PDF (sección 10.2) exige `/dashboards` con `GET (nube-palabras, mapa)`. Debe crearse el contrato antes de integrar esta historia.
**Valor de humor que consume:** el `valor` de cada término del diccionario (escala -10 a +10, HU-SENT-001) y un peso de influencia calculado por el backend. No aplica ninguna variante propia del algoritmo.

**Puntos pendientes de decisión del equipo:**
1. **Definición de "influencia" de una palabra.** El PDF no la define. La maqueta recibe un campo `peso` ya calculado y solo lo usa para el tamaño de la letra. El equipo debe decidir cómo se calcula ese peso en el backend (por ejemplo, frecuencia de aparición o frecuencia ponderada por el valor absoluto del término). Esa decisión es de EPIC-SENT, no de la capa de presentación.
2. **Relación con el camino de ML.** Cuando el humor de una noticia se calcula con el modelo de ML (`ADR-004-arquitectura-modelo-ml-sentimiento.md`: embeddings más regresor), el cálculo no usa términos del diccionario. El equipo debe decidir si la nube se construye siempre a partir de las coincidencias con el diccionario, independientemente del método que calculó el humor.
3. ~~**Filtro por país.**~~ **Resuelto el 2026-10-19:** la lista de países sale del campo `pais` de los canales registrados (`GET /api/v1/channels`, HU-RSS-010), el mismo dato con el que el backend filtra; con un continente elegido solo se ofrecen sus países. Los canales sin país informado solo aparecen en el filtro por continente.
4. **Cantidad máxima de palabras.** No hay cifra en el PDF; debe fijarse un límite para que la nube sea legible.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Tamaño proporcional a la influencia
  Dado un conjunto de palabras con peso 100, 50 y 10
  Cuando el usuario abre la vista "Nube de palabras"
  Entonces la palabra de peso 100 se muestra con el tamaño de letra máximo
  Y cada una de las demás se muestra con un tamaño estrictamente menor que el de cualquier palabra de mayor peso

Escenario: Color según el signo del valor del término
  Dado una palabra con valor +8 y otra con valor -10 en el diccionario
  Cuando el usuario abre la vista "Nube de palabras"
  Entonces la primera se representa como positiva y la segunda como negativa
  Y la vista incluye una leyenda que explica ambas representaciones

Escenario: Filtro por continente
  Dado que la nube está mostrando las palabras de todo el mundo
  Cuando el usuario elige el continente "Asia"
  Entonces la nube muestra únicamente las palabras influyentes de Asia
  Y la página no se recarga

Escenario: Filtro por país
  Dado que existen canales con país informado
  Cuando el usuario elige un país
  Entonces la nube muestra únicamente las palabras influyentes de ese país

Escenario: Consulta del valor de una palabra
  Cuando el usuario sitúa el puntero sobre una palabra de la nube
  Entonces la vista muestra el valor de esa palabra en el diccionario, con signo

Escenario: Filtro sin palabras
  Dado que no hay palabras influyentes para el filtro elegido
  Cuando el usuario aplica ese filtro
  Entonces la vista muestra el mensaje "No hay palabras para este filtro"
  Y no muestra ningún mensaje de error
```

**Nota de grounding (diccionario opcional):** la corrección del 21/08/26 al PDF (sección 4.2.2) indica que el diccionario solo es obligatorio si se usa el método de evaluación de la sección 10.4. El equipo eligió un enfoque híbrido que conserva el diccionario (HU-SENT-007), por lo que la nube de palabras sigue teniendo una fuente de datos válida.

### Definition of Done
(Bloque general DoD, sección 14 de las instrucciones del proyecto.) Adicionalmente:
- Contrato de `/dashboards` (nube de palabras) creado y aprobado por el equipo, originado en esta historia.
- El peso de cada palabra lo calcula el backend; el frontend no implementa ninguna fórmula de influencia.
- Filtro por país implementado, además del filtro por continente.
- Pruebas unitarias con la llamada a la API simulada mediante mock, cubriendo los 6 escenarios Gherkin anteriores.
- Validado visualmente en al menos una resolución de pantalla, registrada en el Pull Request.

---

## HU-DASH-005-v3 — Mundo visual «Globo de escritorio»

**Reemplaza a:** HU-DASH-005-v2 (Deprecada). **Qué cambió:** el mundo «Carta celeste» se reemplaza por «Globo de escritorio»: el mapa de humor pasa a ser un globo terráqueo iluminado (d3-geo, ADR-006) cuyos continentes se pintan con su humor; la paleta se suaviza (colores del humor apagados, sin azul noche) y gana profundidad con luz de lámpara y capas. **Por qué:** decisión de la PO del 2026-11-16: la Carta celeste se veía con colores duros (azul noche pesado, rojo y verde chillones, contraste brusco) y plana; pidió algo más elaborado (profundidad, más detalle de datos, identidad e ilustración, movimiento). Se mantienen las decisiones 1, 2, 5, 6, 7 y 12 de HU-DASH-005 (☰ en todas las anchuras, menú lateral, ayudas "?", gráfico con el planeta del día y frase del humor global).

**Tipo:** Historia de Usuario
**Como** docente que evalúa HumWorld o usuario del sistema,
**quiero** ver el humor del mundo sobre un globo terráqueo con colores suaves y una interfaz cuidada,
**para** entender de un vistazo cómo está cada región y disfrutar explorándolo.

**Prioridad:** Media
**Estimación:** sin estimar. Punto de partida a validar por el equipo en Planning Poker, no un valor definitivo.
**Depende de contrato de API:** No. Usa `GET /dashboards/map` y `GET /sentiment` como HU-DASH-001-v4.
**Variante del algoritmo:** no calcula humor.

**Decisiones de diseño (decisión de la PO del 2026-11-16):**
1. **Luz de lámpara:** fondo claro con una luz suave arriba; módulos blancos con sombra suave en capas. Sin azul noche.
2. **Colores del humor apagados:** terracota (negativo), arena (neutro) y salvia (positivo) para rellenos, con versiones oscuras para las cifras (contraste AA). El latón (`#b8975a`) marca foco y selección.
3. **Tipografía:** Young Serif para títulos y nombres de continentes; Figtree para texto, controles y cifras (tabulares).
4. **Globo:** la vista "Mapa de humor" muestra un globo ortográfico con meridiano de latón y pie; cada país toma el color del humor de su continente. El globo gira hacia el continente que se enfoca en el catálogo o en el globo, y se puede arrastrar. Los continentes del otro lado del globo se muestran en su borde, atenuados.
5. **Disposición del mapa:** a la izquierda, el humor del mundo en grande con su frase, la cantidad de noticias y la fecha; al centro, el globo con la leyenda; a la derecha, el catálogo de los 5 continentes ordenado de más positivo a más negativo. Debajo, la escala del día y la evolución.
6. **Mascota:** el planeta pasa a ser un globo de escritorio con meridiano de latón y pie; conserva sus caras según el humor.
7. **Movimiento:** el globo gira con una curva suave al cambiar de continente; con `prefers-reduced-motion` salta sin animar.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-DASH-005. Se agregan:

```gherkin
Escenario: Continentes coloreados en el globo
  Dado que Europa tiene humor -0.9 y Asia +1.1 en la fecha elegida
  Cuando el usuario abre el mapa
  Entonces los países de Europa se pintan con el color negativo y los de Asia con el positivo
  Y el globo muestra la etiqueta de cada uno de los 5 continentes, atenuada si está del otro lado

Escenario: El globo gira hacia el continente enfocado
  Dado que el usuario está en el mapa
  Cuando elige "Oceanía" en el catálogo de continentes
  Entonces el globo gira hasta dejar Oceanía al frente
  Y los demás continentes del catálogo y del globo se atenúan

Escenario: Catálogo ordenado por humor
  Cuando el usuario abre el mapa
  Entonces el catálogo lista los 5 continentes del más positivo al más negativo, con su cantidad de noticias
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas de la clasificación de países por continente y de la proyección (`utilidades/globo.test.js`) y de la vista (`MapaHumor.test.jsx`).
- Validado visualmente en escritorio (1440 px) y celular (390 px), con capturas en el Pull Request.
- `ADR-006-globo-d3-mapa-humor.md` y `DESIGN.md` actualizados.

**Estado de implementación (2026-11-16):** en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR.

---

## HU-DASH-005-v2 — Mundo visual «Carta celeste» (DEPRECADA)

> **Estado: Deprecada (2026-11-16).** Reemplazada por **HU-DASH-005-v3**. Se conserva sin cambios para trazabilidad. Motivo: a la PO no la convenció (colores duros y aspecto plano).

**Reemplaza a:** HU-DASH-005 (Deprecada). **Qué cambió:** se reemplaza el mundo visual de las decisiones 8 a 11 de HU-DASH-005 (degradados azules, vidrio difuminado, tarjetas flotantes, Montserrat e Inter) por el mundo «Carta celeste»: cada continente se dibuja como un astro cuyo tamaño es su cantidad de noticias y cuyo color es su humor, sobre una gratícula. Se mantienen las decisiones 1 a 7 y 12 (cabecera con ☰ en todas las anchuras, menú lateral, disposición del mapa, planeta, ayudas "?", gráfico con el planeta del día y frase del humor global). **Por qué:** decisión de la PO del 2026-11-16: el aspecto anterior no se veía profesional ni propio; el público principal son los docentes que evalúan en su laptop. La dirección se eligió entre varias propuestas (registro en `.impeccable/surfaces/`). Solo presentación: no cambia endpoints, contratos ni cálculos.

**Tipo:** Historia de Usuario
**Como** docente que evalúa HumWorld o usuario del sistema,
**quiero** una interfaz con un lenguaje visual propio, sobrio y legible,
**para** entender de un vistazo qué mide el sistema y confiar en lo que muestra.

**Prioridad:** Media
**Estimación:** sin estimar. Punto de partida a validar por el equipo en Planning Poker, no un valor definitivo.
**Depende de contrato de API:** No.
**Variante del algoritmo:** no calcula humor.

**Decisiones de diseño (decisión de la PO del 2026-11-16):**
1. **Marco azul noche** plano (`#0f1b33`) en la cabecera, la banda de cada vista y el menú lateral; sin degradados. El trabajo va sobre fondo claro (`#eef2f6`) y blanco.
2. **Tipografía:** Public Sans para textos, controles y cifras (cifras tabulares); Spectral itálica para nombres propios (continentes, países y medios).
3. **Módulos con filete:** las lecturas y paneles son bloques blancos contiguos separados por filetes de 1 px, con esquinas de 4 a 6 px y sombras mínimas; sin vidrio difuminado.
4. **Astros:** en el mapa, cada continente es su carita dibujada como astro con anillo; su tamaño crece con la cantidad de noticias del día (raíz cuadrada, entre 30 y 64 px) y una leyenda de magnitudes lo explica.
5. **Gratícula:** el mapa lleva meridianos y paralelos cada 30° y sus teselas se muestran desaturadas, para que solo el humor tenga color.
6. **Foco:** al pasar el mouse o enfocar un continente en el catálogo o en el mapa, los demás astros y filas se atenúan.
7. **Selección y foco** en oro estelar (`#f2c14e`), reservado para eso.
8. Se mantienen los colores del humor (rojo negativo, ámbar neutro, verde positivo), afinados para el contraste AA, y la escala de -10 a +10.

### Criterios de aceptación (Gherkin)

Se mantienen los escenarios de HU-DASH-005. Se agregan:

```gherkin
Escenario: Tamaño del astro según las noticias
  Dado que Europa tiene 44 noticias y América 4 en la fecha elegida
  Cuando el usuario abre el mapa
  Entonces el astro de Europa es más grande que el de América
  Y la leyenda explica que el tamaño es la cantidad de noticias y el color, el humor

Escenario: Foco en un continente
  Dado que el usuario está en el mapa
  Cuando pasa el mouse o enfoca "Asia" en el catálogo de continentes
  Entonces los demás continentes del catálogo y del mapa se atenúan
  Y al salir vuelven a verse todos igual
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas de la escala de magnitudes (`utilidades/humor.test.js`) y del foco del catálogo.
- Validado visualmente en escritorio (1440 px) y celular (390 px), con capturas en el Pull Request.
- `DESIGN.md` con los tokens del mundo visual.

**Estado de implementación (2026-11-16):** en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR.

---

## HU-DASH-005 — Menú lateral y disposición del mapa según el bosquejo de la PO (DEPRECADA)

> **Estado: Deprecada (2026-11-16).** Reemplazada por **HU-DASH-005-v2**. Se conserva sin cambios para trazabilidad. Motivo: la PO reemplazó el mundo visual de las decisiones 8 a 11; las demás decisiones siguen vigentes a través de la v2.

**Tipo:** Historia de Usuario
**Como** usuario del sistema,
**quiero** una cabecera simple con el logo y un botón de menú, y ver el mapa grande con el estado del humor encima,
**para** dedicar la pantalla al mapa y moverme entre las vistas sin una barra de botones que ocupe espacio.

**Origen:** bosquejos de la PO del 2026-11-14 (cabecera con logo y ☰; menú lateral con Nube de palabras y Noticias arriba y Administración abajo con ícono de usuario; mapa con el recuadro "los estados" abajo a la izquierda y el gráfico debajo). Respuestas de la PO: el recuadro muestra el humor global y la leyenda de caritas; el menú incluye "Mapa de humor"; la escala y la lista de continentes se mantienen debajo del gráfico. PDF §4.3 (diseño limpio) y §4.3.2 (mapa y evolución temporal). Solo presentación: no cambia endpoints ni contratos.
**Prioridad:** Media
**Estimación:** sin estimar. Punto de partida a validar por el equipo en Planning Poker, no un valor definitivo.
**Depende de contrato de API:** No. Usa `GET /dashboards/map` y `GET /sentiment` como HU-DASH-001-v3.
**Variante del algoritmo:** no calcula humor. Muestra el promedio simple de ADR-003 tal como lo calcula el backend.

**Decisiones de diseño:**
1. **Cabecera:** logo (mascota, "HumWorld" y humor del mundo) a la izquierda, que lleva al mapa, y botón ☰ ("Abrir menú") a la derecha. La cabecera queda fija al desplazarse.
2. **Menú lateral** desde la derecha: "Mapa de humor", "Nube de palabras" y "Noticias" arriba; "Administración" al pie con ícono de usuario. Se cierra al elegir una vista, con "×", con Escape o tocando fuera; al abrirse, el foco va a "Cerrar menú" y al cerrarse vuelve a ☰.
3. **Mapa (tercer ajuste de la PO, 2026-11-14):** vista abierta, sin tarjeta. El encabezado, de borde a borde, muestra el título y, debajo, "Humor global" en letra grande con el valor, la cantidad de noticias en pequeño y su ayuda "?", y la fecha pegada a la orilla derecha. El mapa ocupa todo el ancho (hasta 640 px de alto) y lleva encima, con fondo blanco translúcido y difuminado, el panel "Continentes" a la izquierda, la leyenda de caritas arriba a la derecha (con el zoom debajo) y la escala del día abajo. El gráfico de evolución queda debajo, fuera del mapa. En pantallas de 700 px o menos los paneles pasan debajo del mapa.
4. **Logo:** la mascota pasa de un cerebro a un **planeta con anillo** (`PlanetaHumor.jsx`, dibujo SVG original) que flota, se mece y cambia de cara según el humor del mundo (contento, tranquilo o triste con una lágrima). Respeta `prefers-reduced-motion`.
5. **Ayudas "?":** celeste medio (`#7CC6DC`) con el signo en azul oscuro (contraste 6,5:1), en toda la interfaz. La PO descartó el celeste fluorescente.
6. **Encabezado del mapa:** fondo celeste translúcido; más espacio entre el título y la descripción, que sube a 17 px; el valor del humor global va a 20 px.
7. **Gráfico interactivo (idea de la PO del 2026-11-14):** a la derecha del gráfico de evolución, el planeta del logo pone la cara del día que está bajo el mouse (basta con acercarlo a la columna del día) y muestra su fecha, valor, tipo y cantidad de noticias. Sin mouse, muestra el día elegido en el mapa o, si no está en la serie, el último día con humor. En pantallas angostas el planeta va debajo del gráfico.
8. **Estilo profesional (pedido de la PO del 2026-11-16):** todas las vistas pasan de bordes gruesos y sombras duras a bordes finos (`--linea`), sombras suaves, esquinas de 8 a 12 px y una escala tipográfica sobria. Botón principal relleno en azul y secundario con borde fino; filtros como control segmentado; pestañas de Administración subrayadas; tablas con encabezado en versalitas; avisos con barra de color a la izquierda; foco visible con anillo. Se mantienen el planeta, los colores del humor y la disposición de cada vista. Solo presentación.
9. **Refuerzo visual (pedido de la PO del 2026-11-16):** encabezado del mapa con 4 indicadores (humor global, noticias evaluadas, continente más positivo y más negativo, con franja de color según su humor); cada continente del panel lleva una barra desde el 0 hasta su valor; el gráfico rellena en verde el tramo sobre 0 y en rojo el tramo bajo 0, con curva suavizada y la línea del 0 marcada; cada noticia lleva una franja de color a la izquierda y su humor con fondo del mismo tono; la cobertura de Parámetros muestra el porcentaje con humor y una barra apilada con los mismos colores que sus indicadores; cabecera con degradado azul. Lógica nueva en `utilidades/humor.js` (`extremosContinentes`, `tramoEnEscala`) con pruebas.
10. **Revisión de diseño (2026-11-16):** (a) tipografía en dos familias: Montserrat 800 para títulos y cifras e Inter para texto y controles, con títulos de vista de 32 px; (b) cada vista abre con una banda azul profunda de borde a borde con el título en blanco y sus controles; (c) se aprovecha el ancho: indicadores del mapa con cantidad de noticias y barra, ranking "Más frecuentes" al costado de la nube y formularios de Administración en grilla con la etiqueta sobre el campo.
11. **Botones y bandas (pedido de la PO del 2026-11-16):** la cabecera y la banda de cada vista comparten el mismo degradado horizontal, sin línea entre ambas, y la banda se funde abajo con el fondo (en el mapa, con el celeste del mar). Botones de 38 px con esquinas de 10 px: principal azul con degradado y brillo, secundario blanco con sombra leve, efecto al presionar, y estilo de peligro (rojo) para Eliminar, Desactivar y Purgar. Los filtros de Noticias son un control segmentado translúcido sobre la banda; "¿Por qué…?" lleva una flecha que gira al abrirse.
12. **Frase llana del humor global (decisión de la PO del 2026-11-16):** bajo el valor de "Humor global" se lee una frase que lo dice en palabras, con la misma clasificación que las caritas (`tipoHumor`): "El mundo está de buen humor", "El mundo está neutro", "El mundo está de mal humor" o "Sin noticias evaluadas ese día". No agrega umbrales.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Menú cerrado al entrar
  Cuando el usuario abre la aplicación
  Entonces la cabecera muestra el logo y el botón "Abrir menú" con aria-expanded = false
  Y no se muestra el menú lateral

Escenario: Cambiar de vista desde el menú
  Dado que el usuario presiona "Abrir menú"
  Entonces el menú muestra "Mapa de humor" (marcado como página actual), "Nube de palabras", "Noticias" y, al pie, "Administración"
  Cuando presiona "Nube de palabras"
  Entonces se muestra la nube y el menú se cierra

Escenario: Cerrar el menú
  Dado que el menú está abierto
  Cuando el usuario presiona Escape, "×" o fuera del menú
  Entonces el menú se cierra y el foco vuelve al botón "Abrir menú"

Escenario: El logo lleva al mapa
  Dado que el usuario está en "Noticias"
  Cuando presiona el logo
  Entonces se muestra el mapa de humor

Escenario: Humor global, leyenda y paneles sobre el mapa
  Dado que el humor global del día elegido es -1.8 con 214 noticias
  Cuando el usuario abre el mapa
  Entonces el encabezado muestra "Humor global", "-1.8", "214 noticias" y su ayuda "?", con la fecha a la derecha
  Y sobre el mapa, con fondo translúcido, se ven el panel "Continentes" a la izquierda, la leyenda de caritas arriba a la derecha y la escala con "Mundo -1.8" abajo
  Y el gráfico de evolución aparece debajo del mapa

Escenario: El planeta del gráfico sigue al mouse
  Dado que el 27 oct 2026 el humor global fue +2.7 con 2 noticias
  Cuando el usuario pasa el mouse sobre ese día en el gráfico de evolución
  Entonces el planeta de la derecha pone cara contenta y muestra "27 oct 2026", "+2.7" y "Positivo · 2 noticias"
  Y al sacar el mouse del gráfico vuelve a mostrar el día elegido en el mapa

Escenario: El logo refleja el humor del mundo
  Dado que el humor global es -1.8
  Entonces el planeta del logo tiene cara triste y su descripción es "Planeta triste: el humor del mundo es negativo"
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas del menú en `frontend/src/App.test.jsx` (abrir, cambiar de vista, cerrar con Escape y "×", logo).
- Validado visualmente en escritorio (1280 px) y celular (390 px), con capturas en el Pull Request, comprobando que el recuadro no tapa ningún continente.
- Las vistas Nube de palabras, Noticias y Administración se rediseñarán según los próximos bosquejos de la PO (pendiente).

**Estado de implementación (2026-11-14):** implementada en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR.

---

## HU-DASH-004-v2 — Ayudas "?" junto a cada parte de las vistas

**Reemplaza a:** HU-DASH-004 (Deprecada). **Qué cambia:** el recuadro ancho "Cómo leer esta pantalla" al inicio de cada vista se reemplaza por un ícono **"?"** junto a la parte que explica. Al pasar el mouse, enfocarlo con el teclado o tocarlo en el celular, muestra qué es y qué hace esa parte. La escala de -10 a +10, la explicación del humor de cada noticia, el detalle de la nube y los bloques de Fuentes RSS no cambian. **Por qué:** el recuadro ocupaba mucho espacio y se separaba de lo que explicaba. Con la ayuda junto a cada parte, la pantalla queda más limpia y la explicación aparece donde se necesita. Decisión de la PO del 2026-11-12.

**Tipo:** Historia de Usuario
**Como** analista de medios, usuario del sistema o administrador,
**quiero** un ícono de ayuda junto a cada parte de la vista que, al pasarle encima, explique qué es y qué hace,
**para** entender cada elemento en el momento en que lo miro, sin que la pantalla se llene de texto.

**Origen:** HU-DASH-004 (observación del profesor de frontend del 2026-11-11) y la decisión de la PO del 2026-11-12. PDF §4.3 ("Se priorizará un diseño limpio, con gráficos interactivos") y §2, objetivo específico 3. No agrega vistas, datos ni endpoints: solo presentación.
**Prioridad:** Alta
**Estimación:** sin estimar. Punto de partida a validar por el equipo en Planning Poker, no un valor definitivo.
**Depende de contrato de API:** No.
**Variante del algoritmo:** no calcula humor. Muestra el promedio simple de ADR-003 tal como lo calcula el backend.

**Decisiones de diseño (propuestas por el agente PO/Arquitecto, a ratificar):**
1. **Componente `Ayuda`:** botón redondo amarillo con "?" y un globo con título y texto. Se abre al pasar el mouse o al enfocarlo con el teclado. En pantallas táctiles se abre y se cierra tocándolo, y también se cierra al tocar fuera o con Escape. En el celular (≤ 600 px) el globo aparece como tarjeta fija abajo, para que el borde de la pantalla nunca lo corte.
2. **Accesibilidad:** el botón se llama "Ayuda: <título>" y el globo es su descripción (`aria-describedby`, `role="tooltip"`). La ayuda va al lado del título y no dentro, para que el lector de pantalla no lea la ayuda como parte del encabezado.
3. **Ubicación:**
   - **Mapa:** junto a "Fecha", a "Humor global", a la leyenda de las caritas y al título del gráfico de evolución.
   - **Noticias y Nube:** junto al título de la vista, con sus puntos. En Noticias incluye la escala.
   - **Administración:** junto al título de cada bloque numerado de Fuentes RSS y de Parámetros. Diccionario, Purgado y Modelo ML ganan un título con su ayuda; la de Diccionario incluye la escala.
4. Los textos son los mismos de HU-DASH-004, repartidos por parte.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Las vistas no muestran el recuadro ancho
  Cuando el usuario abre "Mapa de humor", "Nube de palabras", "Noticias" o una pestaña de "Administración"
  Entonces la vista no muestra el recuadro "Cómo leer esta pantalla"
  Y cada parte explicada tiene al lado un botón "?" llamado "Ayuda: <título>"

Escenario: La ayuda se abre al pasar el mouse o al enfocarla
  Dado el bloque "3 Cobertura de noticias" de la pestaña "Parámetros"
  Cuando el usuario pasa el mouse sobre su "?" o lo enfoca con el teclado
  Entonces se muestra el globo "Cobertura: Muestra cuántas noticias tienen humor y por qué quedaron fuera las demás."

Escenario: La ayuda en pantallas táctiles
  Dado que la ayuda está cerrada
  Cuando el usuario toca el "?"
  Entonces el globo queda abierto
  Y se cierra al tocar fuera de la ayuda o al presionar Escape

Escenario: La escala dentro de la ayuda
  Cuando el usuario abre la ayuda de "Noticias" o la de la pestaña "Diccionario"
  Entonces el globo incluye la escala de humor de -10 a +10

Escenario: Humor global en la escala (sin cambios respecto de HU-DASH-004)
  Dado que el humor global del día elegido es -1.8
  Cuando el usuario abre "Mapa de humor"
  Entonces la escala de -10 a +10 marca "Mundo -1.8" a la izquierda del 0
```

Los escenarios de HU-DASH-004 sobre la nube, la explicación de una noticia en 3 pasos y los bloques de Fuentes RSS siguen vigentes sin cambios.

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas con Vitest y Testing Library del componente `Ayuda` (abrir, cerrar con Escape y tocando fuera, descripción accesible) y de las ayudas de cada vista (`GuiaVisual.test.jsx`, `ListadoNoticias.test.jsx`, `NubePalabras.test.jsx`, `Administracion.test.jsx`).
- Validado visualmente en una resolución de escritorio (1280 px) y una de celular (390 px), con capturas en el Pull Request.
- Revisión del texto de las ayudas por al menos un miembro del equipo que no lo haya escrito.

**Estado de implementación (2026-11-12):** implementada en la rama `feature/relevancia-noticias`, pendiente de revisión en el PR y de ratificación del equipo.

---

## HU-DASH-004 — Guía visual de lectura de las vistas

**Estado:** **Deprecada (2026-11-12)** — reemplazada por **HU-DASH-004-v2** (ver arriba), que cambia el recuadro "Cómo leer esta pantalla" por ayudas "?" junto a cada parte. Se conserva este bloque íntegro como registro histórico, conforme a la sección 3 de las instrucciones del proyecto.

**Tipo:** Historia de Usuario
**Como** analista de medios, usuario del sistema o administrador que abre una vista por primera vez,
**quiero** que cada vista explique en pantalla qué significa cada elemento (números, caritas, colores, tamaños) y cómo usarla, con una escala visual de -10 a +10,
**para** entender sin ayuda externa qué estoy mirando y por qué una noticia, un continente o una palabra tiene el valor que tiene.

**Origen:** observación del profesor de frontend en la revisión del 2026-11-11: no se entendía qué era cada cosa y pidió que la interfaz fuera más instructiva visualmente, y que se viera por qué una noticia tenía su puntaje. Se apoya en PDF §4.3 ("Se priorizará un diseño limpio, con gráficos interactivos") y §2, objetivo específico 3 (dashboards interactivos). Decisión de la PO del 2026-11-11. No agrega vistas, datos ni endpoints: solo presentación.
**Prioridad:** Alta *(observación directa del profesor)*
**Estimación:** sin estimar. Punto de partida a validar por el equipo en Planning Poker, no un valor definitivo.
**Depende de contrato de API:** No. Usa los endpoints existentes; la explicación por noticia usa `GET /api/v1/news/{id}` (HU-DASH-002-v3).
**Variante del algoritmo:** no calcula humor. Muestra el promedio simple de ADR-003 tal como lo calcula el backend.

**Decisiones de diseño (propuestas por el agente PO/Arquitecto, a ratificar):**
1. **Guía "Cómo leer esta pantalla"** al inicio de cada vista (mapa, nube, noticias y cada pestaña de administración): 2 a 4 pasos numerados con un título corto y una frase. Abierta por defecto y con botón "Ocultar guía".
2. **Escala de humor** reutilizable: barra de color de -10 (rojo) a +10 (verde) con marcas -10, -5, 0, +5, +10 y los textos "Muy negativo", "Neutro" y "Muy positivo". Con un valor, lo marca en su posición.
3. **Mapa:** la escala marca el humor global ("Mundo"); cada continente dice "promedio de N noticias".
4. **Nube:** cada palabra se puede tocar para ver su valor, idioma y cantidad de noticias, con su posición en la escala.
5. **Noticias:** cada tarjeta indica si es positiva, negativa o neutra, y el botón "¿Por qué X?" muestra la explicación en 3 pasos: palabras encontradas, suma y promedio, y resultado en la escala.
6. **Administración:** cada pestaña explica qué hace. La pestaña Fuentes RSS se divide en 3 bloques numerados, cada uno con título y explicación: (1) canal, el medio, con un botón "Ver canales registrados (N)" que despliega la tabla de canales (continente y país) y, por canal, "Ver sus fuentes", que filtra el bloque 3; (2) fuente RSS, un feed de ese medio, que solo se puede agregar si existe un canal; (3) fuentes registradas, con filtros y captura. Así se distingue canal de fuente RSS, según PDF §4.2.1. El resultado de cada acción aparece en su propio bloque.

### Criterios de aceptación (Gherkin)

```gherkin
Escenario: Guía visible al abrir una vista
  Cuando el usuario abre "Mapa de humor", "Nube de palabras", "Noticias" o una pestaña de "Administración"
  Entonces la vista muestra el recuadro "Cómo leer esta pantalla" con entre 2 y 4 pasos numerados

Escenario: Ocultar y volver a mostrar la guía
  Dado que la guía está abierta
  Cuando el usuario presiona "Ocultar guía"
  Entonces los pasos dejan de mostrarse
  Y al presionar "Mostrar guía" vuelven a aparecer

Escenario: Humor global en la escala
  Dado que el humor global del día elegido es -1.8
  Cuando el usuario abre "Mapa de humor"
  Entonces la escala de -10 a +10 marca "Mundo -1.8" a la izquierda del 0

Escenario: Detalle de una palabra de la nube
  Dado que "guerra" vale -8 y aparece en 10 noticias
  Cuando el usuario toca "guerra"
  Entonces la vista muestra "guerra vale -8 en el diccionario (español) y aparece en 10 noticias."
  Y la escala marca "guerra -8.0"

Escenario: Explicación de una noticia en 3 pasos
  Dado una noticia calculada por diccionario con los términos -4, -6 y +1
  Cuando el usuario presiona "¿Por qué -3.0?"
  Entonces la vista muestra los 3 términos con su valor
  Y muestra "Suma: (-4) + (-6) + 1 = -9" y "Promedio: -9 ÷ 3 palabras = -3.0"
  Y la escala marca "Esta noticia -3.0"

Escenario: Diferencia entre canal y fuente RSS
  Cuando el administrador abre la pestaña "Fuentes RSS"
  Entonces ve 3 bloques numerados: "1 Canal: el medio de noticias", "2 Fuente RSS: un feed de ese medio" y "3 Fuentes registradas y captura"
  Y al presionar "Ver canales registrados (N)" se despliega la tabla de canales con su continente y país
  Y "Ver sus fuentes" en un canal filtra la tabla del bloque 3 por ese canal

Escenario: Fuente sin canal
  Dado que no existe ningún canal registrado
  Cuando el administrador abre la pestaña "Fuentes RSS"
  Entonces el bloque 2 muestra "Primero crea un canal en el bloque 1." en lugar del formulario de fuente
```

### Definition of Done
(Bloque general DoD, sección 14.) Adicionalmente:
- Pruebas con Vitest y Testing Library de la guía, la escala y los escenarios de cada vista (`GuiaVisual.test.jsx`, `ListadoNoticias.test.jsx`, `NubePalabras.test.jsx`, `Administracion.test.jsx`).
- Validado visualmente en una resolución de escritorio (1280 px) y una de celular (390 px), con capturas en el Pull Request.
- Revisión del texto de las guías por al menos un miembro del equipo que no lo haya escrito.

**Estado de implementación (2026-11-11):** implementada en la rama `feature/guia-visual` (sobre `feature/explicacion-humor`), pendiente de revisión en el PR y de ratificación del equipo.

---

## Resumen de trazabilidad

| ID | Tipo | Prioridad | Puntos (P3) | Endpoint / mecanismo | Referencia PDF |
|---|---|---|---|---|---|
| HU-DASH-001 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-001-v2 | — | — | — | — |
| HU-DASH-001-v2 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-001-v3 | — | — | — | — |
| HU-DASH-001-v3 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-001-v4 | — | — | — | — |
| HU-DASH-001-v4 | Historia de Usuario | Alta | 5 (por reestimar) | `GET /api/v1/dashboards/map` — ver `contrato-dashboards.openapi.yaml`; `GET /api/v1/sentiment` (serie temporal, HU-SENT-004) | §4.3, §4.3.2, §10.2 |
| HU-DASH-002 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-002-v2 | — | — | — | — |
| HU-DASH-002-v2 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-002-v3 | — | — | — | — |
| HU-DASH-002-v3 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-002-v4 | — | — | — | — |
| HU-DASH-002-v4 | Historia de Usuario | Media | sin estimar (S propuesto) | `GET /api/v1/news` (parámetro `metodo`) y `GET /api/v1/news/{id}` — ver `contrato-noticias.openapi.yaml` (v1.4.0) | §4.3, §4.3.2, §10.2 |
| HU-DASH-003 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-003-v2 | — | — | — | — |
| HU-DASH-003-v2 | Historia de Usuario | Media | 5 | `GET /api/v1/dashboards/word-cloud` — ver `contrato-dashboards.openapi.yaml` | §4.3, §4.3.1, §10.2 |
| HU-DASH-004 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-004-v2 | — | — | — | — |
| HU-DASH-004-v2 | Historia de Usuario | Alta | sin estimar | Sin endpoint propio; usa los existentes | §4.3, §2 (objetivo específico 3) |
| HU-DASH-005 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-005-v2 | — | — | — | — |
| HU-DASH-005-v2 | Historia de Usuario — **Deprecada**, reemplazada por HU-DASH-005-v3 | — | — | — | — |
| HU-DASH-005-v3 | Historia de Usuario | Media | sin estimar | Sin endpoint propio; usa los de HU-DASH-001-v4 | §4.3, §4.3.2 |

Las estimaciones en puntos provienen del Planning Poker de P3 y son un punto de partida, no un valor definitivo: deben revalidarse con el equipo ahora que el alcance está detallado.

## Dependencias con otras épicas

| Historia | Depende de | Motivo |
|---|---|---|
| HU-DASH-001-v4 | HU-SENT-004, HU-SENT-002-v2, HU-SENT-003 | Sin humor calculado y sin el endpoint de consulta no hay datos reales que mostrar |
| HU-DASH-001-v4 | HU-RSS-009 | Fija la lista de 5 continentes (América, Europa, Asia, África, Oceanía) que el mapa debe mostrar |
| HU-DASH-002-v4 | HU-SENT-002-v5, HU-SENT-008 | Necesita `valor_humor` persistido en cada noticia y sus coincidencias término–noticia para explicarlo |
| HU-DASH-003-v2 | HU-SENT-001, HU-SENT-008 | Necesita el diccionario y las coincidencias término–noticia persistidas (`HU-SENT-008-coincidencias-terminos.md`) |

## Tabla de control de versiones

| ID | Versión | Fecha/Sesión | Motivo del cambio |
|---|---|---|---|
| HU-DASH-001 a 003 | v1.0 | 2026-10-03 | Primera formalización detallada de las 3 historias de EPIC-DASH, a partir de los títulos ya oficializados en el backlog de P3 y de la estimación del Planning Poker de P3. Se agregan Gherkin, DoD, dependencia de contratos, notas de grounding y los puntos pendientes de decisión del equipo detectados al construir la maqueta de la rama `feature/frontend-dashboards`. |
| HU-DASH-001 a 003 | v1.1 (editorial) | 2026-10-05 | Normalización de nomenclatura al incorporar el documento al Proyecto: referencias a ADRs con tres dígitos (`ADR-003`, `ADR-004`, `ADR-005`) y nombres de archivo reales (`ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`, `ADR-004-arquitectura-modelo-ml-sentimiento.md`, `ADR-005-stack-frontend-dashboards.md`). Sin cambios en alcance, criterios de aceptación, estimaciones ni puntos pendientes. Los hallazgos de fondo de la revisión cruzada están en `Revision-consistencia-EPIC-DASH-2026-10-05.md` y no se aplicaron aquí. |
| HU-DASH-001-v2 | v1.2 | 2026-10-05 | HU-DASH-001 pasa a **Deprecada** y se crea HU-DASH-001-v2: la lista de continentes se alinea a los 5 confirmados por el equipo en HU-RSS-009 (América, Europa, Asia, África, Oceanía), en lugar de los 6 asumidos por la maqueta. Cambian el punto pendiente 1 (queda solo la conversión a `enum`) y dos escenarios Gherkin. La estimación de 5 puntos se mantiene como punto de partida, sujeta a revalidación del equipo. Referencias actualizadas en `ADR-005-stack-frontend-dashboards.md` (v1.2). |
| HU-DASH-001-v3, HU-DASH-003-v2 | v1.3 | 2026-10-05 | Cuatro decisiones de equipo tomadas en sesión. **HU-DASH-001-v3** (deprecada la v2): endpoint único `GET /api/v1/dashboards/map` y nuevo gráfico de evolución temporal con 2 escenarios Gherkin adicionales; la estimación de 5 puntos queda por reestimar. **HU-DASH-003-v2** (deprecada la original): peso = cantidad de noticias que contienen el término; datos provistos por la nueva HU-SENT-008 (tabla de unión, también en el camino de ML). Se crea `contrato-dashboards.openapi.yaml` (v1.0.0). Referencias actualizadas en `ADR-005-stack-frontend-dashboards.md` (v1.3). HU-DASH-002 no cambia: sus puntos pendientes y el contrato de `/news` siguen abiertos. |
| Todas | v1.4 (editorial) | 2026-10-18 | Copia para el repositorio: las referencias a ADR vuelven a la convención de dos dígitos y a los nombres de archivo de `docs/Adr/` (`ADR-003-eleccion-algoritmo-agregacion-sentimiento.md`, `ADR-004-arquitectura-modelo-ml-sentimiento.md`, `ADR-005-stack-frontend-dashboards.md`). Deja sin efecto la normalización a tres dígitos de la v1.1. Sin cambios de contenido. |
| HU-DASH-002-v2 | v1.5 | 2026-10-19 | HU-DASH-002 pasa a **Deprecada** y se crea HU-DASH-002-v2: se resuelven sus 4 puntos pendientes con la propuesta de Valentín García (influencia = `|valor_humor|`, paginación 10/50, filtros) y los ajustes de la PO (día de referencia `COALESCE(fecha_publicacion, fecha_registro)`, desempate por `id`, parámetro `orden`). Se crea `contrato-noticias.openapi.yaml` (v1.0.0) y se agregan 4 escenarios Gherkin. Se actualiza la nota de estado de implementación de las tres vistas. La estimación de 2 puntos queda por reestimar. |
| HU-DASH-002-v2, HU-DASH-003-v2 | v1.6 | 2026-10-19 | Se implementa el filtro por país en la nube de palabras y en el listado de noticias (PDF §4.3.1). Se resuelve el punto pendiente 3 de HU-DASH-003-v2: los países salen de `CanalNoticias.pais` vía `GET /api/v1/channels`. Sin cambios en criterios de aceptación ni contratos. |
| HU-DASH-002-v3 | v1.7 | 2026-11-04 | HU-DASH-002-v2 pasa a **Deprecada** y se crea HU-DASH-002-v3: cada noticia muestra las palabras que explican su humor ("¿Por qué este valor?") y `GET /api/v1/news/{id}` agrega `terminos` (`contrato-noticias.openapi.yaml` v1.2.0). Origen: observación del profesor en la revisión del 2026-11-04; decisión de la PO. 4 escenarios Gherkin nuevos. |
| HU-DASH-004 | v1.8 | 2026-11-11 | Creación de HU-DASH-004 (guía visual de lectura de las vistas) por la observación del profesor de frontend: no se entendía qué era cada cosa. Guía "Cómo leer esta pantalla" en todas las vistas, escala de -10 a +10, detalle de palabras en la nube y explicación en 3 pasos del humor de cada noticia. 6 escenarios Gherkin. Decisión de la PO. |
| HU-DASH-004 | v1.9 | 2026-11-11 | A pedido de la PO, la pestaña Fuentes RSS se divide en 3 bloques numerados (canal, fuente RSS y fuentes registradas). Se ajusta la decisión 6 y el escenario de canal y fuente; se agrega el escenario "Fuente sin canal" (7 escenarios). |
| HU-DASH-001-v3 a HU-DASH-004 | v1.10 | 2026-11-11 | Se actualiza la nota de estado de implementación, que seguía diciendo que faltaban las pruebas del frontend y el filtro por país. Sin cambios en los criterios de aceptación. |
| HU-DASH-004 | v1.11 | 2026-11-11 | A pedido de la PO, los canales registrados del bloque 1 pasan de una lista de etiquetas a una tabla desplegable con "Ver sus fuentes" por canal. Se ajustan la decisión 6 y el escenario de canal y fuente. |
| HU-DASH-001-v3, HU-DASH-004 | corrección | 2026-11-11 | Decisión de la PO tras ver Asia con "-0.0" y carita triste en el mapa: los valores entre -0,5 y +0,5 (sin incluir los extremos) se muestran como neutros (carita amarilla) y un valor que redondeado es cero se muestra "0.0". Solo cambia la presentación (`utilidades/humor.js`); el valor calculado por el backend y el filtro positivas/negativas de `/news` no cambian. La leyenda del mapa indica el rango. |
| HU-DASH-004 → HU-DASH-004-v2 | v1.12 | 2026-11-12 | Decisión de la PO: el recuadro ancho "Cómo leer esta pantalla" se reemplaza por ayudas "?" junto a cada parte de la vista (componente `Ayuda`: se abre con el mouse, el teclado o un toque, y en el celular como tarjeta fija abajo). Los textos se mantienen, repartidos por parte. HU-DASH-004 queda Deprecada. Sin cambios en endpoints ni contratos. |
| HU-DASH-005 | v1.13 | 2026-11-14 | Creación de HU-DASH-005 a partir de los bosquejos de la PO: cabecera con logo y botón ☰, menú lateral (vistas arriba, Administración abajo) y mapa con el recuadro "Estado del humor" encima, gráfico debajo y "Detalle del día" al final. Solo presentación. |
| HU-DASH-005 | v1.14 | 2026-11-16 | Ajustes de la PO del 14 al 16 de noviembre: mapa de borde a borde con paneles translúcidos, logo planeta, gráfico con el planeta del día bajo el mouse y estilo profesional en todas las vistas (decisiones 3 a 8). Solo presentación. |
| HU-DASH-001-v4 | v1.15 | 2026-11-16 | Decisión de la PO: HU-DASH-001-v3 pasa a **Deprecada** y se crea HU-DASH-001-v4. El eje vertical del gráfico de evolución se adapta a los datos, siempre incluye el 0 y cubre como mínimo de -3 a +3 (antes, fijo de -10 a +10). Se reemplaza un escenario y se agrega otro. La escala de la leyenda no cambia. |
| HU-DASH-005 | v1.15 | 2026-11-16 | Decisión de la PO: decisión 12, frase llana bajo "Humor global" con la clasificación de `tipoHumor`. Solo presentación. Las caras con intensidad graduada quedan como mejora futura. |
| HU-DASH-002-v3 | corrección | 2026-11-16 | Decisión de la PO (opción A, solo presentación): cada noticia muestra "Medio de <país>, <continente>" y las ayudas de Noticias y del mapa aclaran que el lugar es el del medio que publica, no el del hecho (ADR-002, HU-SENT-004). Sigue mostrando canal y continente, como pide el escenario "Datos visibles de cada noticia". No cambian el modelo, los filtros ni los contratos. Ubicar el hecho (opción B) se descartó. |
| HU-DASH-005-v2 | v1.16 | 2026-11-16 | Decisión de la PO: HU-DASH-005 pasa a **Deprecada** y se crea HU-DASH-005-v2, mundo visual «Carta celeste» (marco azul noche, Public Sans y Spectral, módulos con filete, continentes como astros según sus noticias, gratícula y foco). Se mantienen las decisiones 1 a 7 y 12. 2 escenarios nuevos. Solo presentación. |
| HU-DASH-005-v3 | v1.17 | 2026-11-16 | Decisión de la PO: HU-DASH-005-v2 pasa a **Deprecada** y se crea HU-DASH-005-v3, mundo visual «Globo de escritorio» (globo con d3-geo según ADR-006, colores del humor apagados, luz de lámpara, Young Serif y Figtree, catálogo ordenado por humor y mascota como globo de escritorio). 3 escenarios nuevos. Solo presentación. |
| HU-DASH-002-v3 | corrección | 2026-11-29 | Decisión de la PO (HU-SENT-002-v5): las noticias cuyo humor completó el modelo de ML muestran la etiqueta "ML" junto al valor, y su explicación dice "Calculado por el modelo de ML", indica que el diccionario no alcanzaba a evaluarlas y muestra las palabras encontradas solo como referencia. Antes, sin palabras del diccionario, la explicación decía solo "No se encontraron palabras del diccionario" y no explicaba el valor. Corrección de presentación, sin `-vN`. |
| HU-DASH-002-v4 | v1.18 | 2026-11-29 | Decisión de la PO: HU-DASH-002-v3 pasa a **Deprecada** y se crea HU-DASH-002-v4, que agrega el filtro "Cálculo" (Todos, Diccionario, Modelo de ML) y el parámetro `metodo` de `GET /api/v1/news` (`contrato-noticias.openapi.yaml` v1.4.0). Motivo: con el orden por influencia, las noticias del modelo de ML (valores cercanos a 0) quedaban al final y no se encontraban. 5 escenarios nuevos. |
