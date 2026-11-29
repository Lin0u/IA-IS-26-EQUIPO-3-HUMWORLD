# Plan de Pruebas — Sprint 3 (Dashboards y presentación)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** EPIC-DASH y guía visual
**Alcance:** HU-DASH-001-v4, HU-DASH-002-v3, HU-DASH-003-v2,
HU-DASH-004-v2 y HU-DASH-005-v3
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Suites aprobadas; inspección manual de estados, filtros, teclado y responsive completada; sigue abierto el defecto conocido de refresco del mapa

## 1. Objetivo

Verificar que el frontend y los endpoints de dashboards presentan datos
consistentes, manejan filtros y estados vacíos, y explican el significado de
los valores sin recalcular lógica de negocio.

## 2. Alcance

| Historia | Validación principal |
|---|---|
| HU-DASH-001-v4 | Mapa, evolución temporal y rango adaptable |
| HU-DASH-002-v3 | Noticias, paginación, explicación e influencias |
| HU-DASH-003-v2 | Nube y filtros por continente/país |
| HU-DASH-004-v2 | Ayudas "?" y escala -10 a +10 |
| HU-DASH-005-v3 | Globo y distribución visual del mundo |

## 3. Estrategia

- Backend: `TestClient`, SQLite y datos fixture deterministas.
- Frontend: Vitest + Testing Library con API simulada.
- Validar componentes aislados y vistas integradas.
- Verificar estados loading, vacío, error y datos parciales.
- No usar datos permanentes del navegador ni llamadas reales a la API.
- Realizar una prueba manual posterior contra API real en Docker.

## 4. Evidencia actual

| Nivel | Archivos |
|---|---|
| Backend | `test_dashboards.py`, `test_sentiment.py`, `test_news.py`,
`test_nube_palabras.py` |
| API cliente frontend | `frontend/src/api/cliente.test.js` |
| Mapa | `frontend/src/pantallas/MapaHumor.test.jsx`, `App.test.jsx` |
| Noticias | `frontend/src/pantallas/ListadoNoticias.test.jsx` |
| Nube | `frontend/src/pantallas/NubePalabras.test.jsx` |
| Componentes | `GraficoEvolucion.test.jsx`, `SelectorPais.test.jsx`,
`GuiaVisual.test.jsx` |
| Utilidades | `humor.test.js`, `globo.test.js`, `continentes.test.js` |

### Resultado de ejecución — 2026-11-28

**Regresión final del worktree — contenedor Linux aislado**

- Backend: 393/393 aprobadas; cobertura 94,24 %.
- Frontend: 132/132 aprobadas; cobertura 97,65 % en sentencias, 93,81 % en
  ramas, 96,38 % en funciones y 97,97 % en líneas.
- `npm run lint` y `npm run build`: aprobados.
- **Resultado de las suites: aprobado.** El defecto de refresco del mapa tras
  captura permanece como bug conocido, no como fallo de estas suites.

**Frontend**

- Entorno: Node.js 26.13.1, npm 11.20.0.
- Suite completa: 13 archivos, 132 pruebas aprobadas.
- Suite dirigida de dashboards: 12 archivos, 83 pruebas aprobadas.
- Cobertura completa:
  - Sentencias: 97,65 %.
  - Ramas: 93,81 %.
  - Funciones: 96,38 %.
  - Líneas: 97,97 %.
- Resultado: aprobado.

**Backend**

- Python: 3.11.9.
- Archivos ejecutados: `test_dashboards.py`, `test_sentiment.py`,
  `test_news.py` y `test_nube_palabras.py`.
- Resultado: 50 pruebas aprobadas, 0 fallidas.
- Cobertura de la ejecución dirigida: 62,06 %.
- Fue una ejecución dirigida de un subconjunto; su cobertura no se usa como
  cobertura global ni reemplaza la regresión completa aprobada arriba.

**Estado del sprint**

Las suites backend y frontend completas del worktree actual están aprobadas
con cobertura global superior al 80 %. La CI de PR #37 también pasó para el
último commit publicado, pero no cubre cambios locales posteriores. El E2E manual
frontend–API real se ejecutó el 2026-11-28: después de capturar desde
Administración, el mapa conservó el estado anterior hasta recargar la página.
El defecto sigue abierto y el flujo no se considera aprobado.

El 2026-11-28 (UTC-03; logs del contenedor en UTC: 2026-11-29), en Docker
aislado con 1.000 noticias sintéticas evaluadas por el servicio de diccionario,
el mapa y la evolución cargaron datos de la API real. En viewport móvil de
390 × 844 CSS px no hubo desbordamiento horizontal; la ayuda de humor global
se pudo abrir con teclado y el foco mostró indicador visible. Es una
comprobación visual parcial, no representativa de datos reales ni una
revalidación del refresco tras captura.

En una comprobación manual posterior del mismo entorno:

- Mapa y evolución mostraron el mismo promedio (+0,3) y 1.000 noticias para el
  29-11-2026. Al elegir el 28-11-2026 se mostró el estado sin datos; al volver
  al 29-11 se restauró el resultado.
- En Noticias, el filtro América + Colombia + Negativas mostró 500 noticias
  en 50 páginas; la primera página presentó valores -5,0. A 390 × 844 CSS px
  no se observó desbordamiento horizontal.
- En una comprobación anterior, la Nube mostró el estado vacío porque aquel
  conjunto sintético no tenía coincidencias en `noticia_termino`; la captura
  RSS real probada previamente sí había mostrado términos.

La suite frontend cubre errores HTTP 500, falta de conexión y timeout en el
cliente. La inspección visual manual de esos estados se completó en la ronda
ampliada que se registra a continuación.

### Revisión manual ampliada — 2026-11-28 (UTC-03)

Realizada con API QA en `127.0.0.1:8002` y Vite en `127.0.0.1:5176`, usando
el conjunto sintético QA de 1.000 noticias, que en esta ronda sí tenía
coincidencias persistidas para la Nube. La API y la UI respondieron HTTP 200.
La ejecución no lanzó capturas ni modificó registros.

- **Estados:** se observaron datos en mapa, Noticias y Nube; estado vacío del
  mapa para el 28-11, y estados sin resultados de Noticias y Nube al filtrar
  África/Nigeria. Respuestas HTTP 500 simuladas mostraron mensajes visibles en
  mapa, Noticias, Nube y Fuentes RSS de Administración. En el mapa el mensaje
  de error coexistió con el último resultado cargado; no se clasificó como
  defecto adicional porque el contrato no especifica si se debe borrar ese
  dato anterior.
- **Filtros y navegación:** Noticias filtró América + Colombia + Negativas y
  mostró humor -5,0; Nube aceptó los filtros por continente y país. Al cambiar
  de vista y volver a Noticias o Nube, los filtros se reiniciaron a sus valores
  predeterminados. La persistencia entre vistas no está exigida por las
  historias vigentes; se registra como comportamiento observado, no como fallo.
- **Teclado:** en Mapa, Noticias, Nube y Administración, Tab alcanzó la primera
  ayuda de la vista con `:focus-visible` y un anillo de foco latón de 3 px;
  Enter abrió la ayuda/tooltip en las cuatro vistas.
- **Responsive:** no hubo desbordamiento horizontal en Mapa, Noticias, Nube ni
  Administración a 390×844, 768×1024 y 1366×900 CSS px.
- **Datos sin recálculo frontend:** para el 29-11, la API devolvió `0.25` y la
  UI lo presentó como `+0.3` según su formato visual; Noticias mostró `+5.5`
  y los primeros resultados coinciden con los valores `5.5` ya ordenados por
  la API. El frontend presenta/formatea los valores, no recalcula humor ni
  influencia.
- Los estados de carga se observaron durante la carga inicial de evolución y
  listado; las pruebas automatizadas también cubren error HTTP, desconexión y
  timeout del cliente.

## 5. Casos de prueba

### Backend

| Historia | Caso | Resultado esperado |
|---|---|---|
| HU-DASH-001-v4 | Mapa sin datos | 200 con global/continentes nulos |
| HU-DASH-001-v4 | Fecha sin datos o inválida | Valores nulos o 400 |
| HU-DASH-001-v4 | Agregación por continente | Cálculo coherente con datos publicados |
| HU-DASH-002-v3 | Listado y filtros | Paginación estable y orden por influencia |
| HU-DASH-002-v3 | Noticia detallada | Incluye términos que explican el humor |
| HU-DASH-003-v2 | Nube con filtros | Peso y frecuencia coherentes |
| HU-DASH-003-v2 | Nube sin palabras | 200 sin elementos |

### Frontend

| Historia | Caso | Resultado esperado |
|---|---|---|
| HU-DASH-001-v4 | Cambiar fecha | Nueva consulta y representación correcta |
| HU-DASH-001-v4 | Selector continente/país | Cambios reflejados sin estados obsoletos |
| HU-DASH-002-v3 | Paginación y filtros | Reinicia página y conserva selección válida |
| HU-DASH-002-v3 | Explicación de noticia | Muestra términos, método y motivo |
| HU-DASH-003-v2 | Filtros encadenados | País se limpia al cambiar continente |
| HU-DASH-004-v2 | Ayudas "?" | Se abre, cierra y informa por teclado |
| HU-DASH-005-v3 | Globo | Ubica, etiqueta y ordena continentes |
| Transversal | API caída o timeout | Mensaje visible y sin bloqueo |

## 6. Checklist de verificaciones complementarias

- [x] Estados de datos, vacío y error inspeccionados en Mapa, Noticias, Nube y
  Administración; errores simulados solo en la página, sin alterar servicios.
- [x] Comportamiento de filtros al cambiar entre vistas observado y registrado:
  vuelven a los valores predeterminados.
- [x] Navegación por teclado, foco visible y activación de ayuda comprobados en
  las cuatro vistas.
- [x] Responsive verificado en móvil, tablet y escritorio en las cuatro vistas.
- [x] Valores de la API contrastados con la presentación frontend; no se
  recalculan humor ni influencia en la UI.
- [ ] Repetir el E2E de captura y mapa después de corregir el defecto conocido
  de refresco; bloqueado hasta que se implemente/apruebe esa corrección.
  **Corregido el 2026-11-29 (PR #39):** el mapa vuelve a pedir los datos al regresar a la vista (prueba automática en `App.test.jsx`). Falta repetir el E2E manual para cerrar el punto.

## 7. Ejecución

```powershell
cd src
pytest tests/test_dashboards.py tests/test_sentiment.py `
  tests/test_news.py tests/test_nube_palabras.py

cd ..\frontend
npm run lint
npm run coverage
```

## 8. Criterios de aceptación del sprint

- Cobertura frontend ≥80 %.
- Cobertura backend de los endpoints de dashboard ≥80 %.
- Todos los estados UI tienen prueba automatizada o manual documentada; el
  refresco tras captura sigue abierto como bug conocido.
- Las vistas explican el valor de humor en pantalla.
- El mapa, la serie, la nube y el listado usan datos coherentes.
- No hay llamadas reales a la API en la suite automatizada.
- E2E Docker queda registrado como prueba manual o automatizada.
