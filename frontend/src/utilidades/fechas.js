// HU-RSS-011: el backend guarda las fechas en UTC sin zona (2026-11-29T10:05:00).
// Sin la "Z", el navegador las leería como hora local y mostraría una hora
// corrida; se agrega para mostrarlas en la hora del usuario.
export function fechaUtc(valor) {
  if (!valor) return null
  // Sin alternancias en la expresión regular (SonarCloud: precedencia de operadores).
  const tieneZona = valor.toUpperCase().endsWith('Z') || /[+-]\d{2}:?\d{2}$/.test(valor)
  const conZona = tieneZona ? valor : `${valor}Z`
  return new Date(conZona)
}

// "29-11-2026, 07:05" en la configuración regional de Chile.
export function formatoFechaHora(valor) {
  const fecha = fechaUtc(valor)
  if (!fecha) return null
  return fecha.toLocaleString('es-CL', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}
