# Planificación QA — Sprints 2 a 5

Esta carpeta contiene los planes retrasados de pruebas, organizados según la
planificación vigente del proyecto.

| Sprint | Plan | Alcance |
|---|---|---|
| Sprint 1 | [plan-de-pruebas-sprint-1.md](./plan-de-pruebas-sprint-1.md) | Captura RSS y gestión inicial |
| Sprint 2 | [plan-de-pruebas-sprint-2.md](./plan-de-pruebas-sprint-2.md) | Sentimiento y diccionario |
| Sprint 3 | [plan-de-pruebas-sprint-3.md](./plan-de-pruebas-sprint-3.md) | Dashboards y frontend |
| Sprint 4 | [plan-de-pruebas-sprint-4.md](./plan-de-pruebas-sprint-4.md) | Administración y modelo ML |
| Sprint 5 | [plan-de-pruebas-sprint-5.md](./plan-de-pruebas-sprint-5.md) | Estabilización e integración |

La numeración vigente prevalece sobre numeraciones de documentos anteriores.
Las historias deprecadas no se añaden como alcance activo.

## Última verificación CI

Verificada el 2026-11-28 en la [PR #37](https://github.com/Lin0u/IA-IS-26-EQUIPO-3-HUMWORLD/pull/37):
backend, frontend, SonarQube, Quality Gate y build de imagen Docker terminaron
con éxito. El job backend ejecuta la suite completa en Ubuntu/Python 3.11 y
exige cobertura mínima de 80%; el job frontend ejecuta lint y cobertura.

Esta ejecución corresponde al último commit publicado en la PR. Los cambios
locales sin commit/push todavía no están cubiertos por ese CI. La pipeline no
levanta Docker Compose ni ejecuta pruebas E2E frontend–API o de carga.

## Última verificación local del worktree y entorno QA

Ejecutada el 2026-11-28 (UTC-03; logs de contenedor fechados 2026-11-29 UTC).
La regresión del worktree actual pasó: backend 393/393, cobertura 94,24 %;
frontend 132/132, lint y build aprobados. Se amplió la inspección visual en
móvil, tablet y escritorio, incluida la nube poblada y vacía, errores simulados,
filtros, teclado y foco. El flujo modelo activo → noticia pendiente → barrido
real terminó con `metodo_calculo=ml`; el registro sintético de prueba se retiró.

El entorno QA se cerró tras la confirmación final: Vite y MySQL se detuvieron;
la API quedó detenida con código 137 (`OOM=false`), reproduciendo el bug
conocido. No se ejecutó `down` ni se tocaron volúmenes. Persisten tres bugs:
mapa obsoleto tras captura, parada de API con código 137 y downgrade Alembic
con error 1553 en MySQL. La CI de PR #37 corresponde al último commit
publicado; no valida los cambios locales. El detalle está en los planes de
[Sprint 2](./plan-de-pruebas-sprint-2.md),
[Sprint 3](./plan-de-pruebas-sprint-3.md),
[Sprint 4](./plan-de-pruebas-sprint-4.md) y
[Sprint 5](./plan-de-pruebas-sprint-5.md).
