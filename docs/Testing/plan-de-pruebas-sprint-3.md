# Plan de Pruebas — Sprint 3 (Dashboards y presentación)

**Proyecto:** HumWorld — Equipo 3
**Módulo:** EPIC-DASH y guía visual
**Alcance:** HU-DASH-001-v4, HU-DASH-002-v3, HU-DASH-003-v2,
HU-DASH-004-v2 y HU-DASH-005-v3
**Rol responsable:** QA / Documentación
**Versión:** v1 — 2026-11-28
**Estado:** Ejecución parcial completada; pendiente de ejecución integral backend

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
- Resultado del comando: no aprobado por cobertura global, porque se ejecutó
  un subconjunto del proyecto y no la suite completa.

**Estado del sprint**

Las pruebas frontend y los endpoints backend específicos del Sprint 3 están
verdes. La aprobación formal queda pendiente de ejecutar la suite backend
completa y verificar el umbral de cobertura global ≥80 %, además de realizar
la prueba E2E frontend–API real que sigue documentada como pendiente.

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

## 6. Pruebas adicionales necesarias

- Auditoría visual de los cuatro estados en navegador real.
- Comparación del mapa y la serie temporal con el mismo rango de datos.
- Prueba de pérdida de filtro al cambiar de vista.
- Prueba accesible con navegación por teclado y foco visible.
- Prueba responsive en escritorio y resolución reducida.
- Prueba del cliente HTTP con respuestas 400/404/500 y conexión caída.
- Prueba E2E frontend–API real contra Docker.
- Verificar que el frontend no calcula ni modifica el humor.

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
- Todos los estados UI tienen prueba automatizada o manual documentada.
- Las vistas explican el valor de humor en pantalla.
- El mapa, la serie, la nube y el listado usan datos coherentes.
- No hay llamadas reales a la API en la suite automatizada.
- E2E Docker queda registrado como prueba manual o automatizada.
