import { describe, expect, it } from 'vitest'
import { fechaUtc, formatoFechaHora } from './fechas.js'

describe('fechas UTC del backend (HU-RSS-011)', () => {
  it('lee la fecha sin zona como UTC', () => {
    expect(fechaUtc('2026-11-29T10:05:00').toISOString()).toBe('2026-11-29T10:05:00.000Z')
  })

  it('respeta la zona cuando viene informada', () => {
    expect(fechaUtc('2026-11-29T10:05:00Z').toISOString()).toBe('2026-11-29T10:05:00.000Z')
    expect(fechaUtc('2026-11-29T10:05:00+02:00').toISOString()).toBe('2026-11-29T08:05:00.000Z')
  })

  it('devuelve null sin fecha', () => {
    expect(fechaUtc(null)).toBeNull()
    expect(formatoFechaHora(undefined)).toBeNull()
  })

  it('formatea con día, mes, año, hora y minutos', () => {
    expect(formatoFechaHora('2026-11-29T10:05:00')).toMatch(/2026.*\d{2}:\d{2}/)
  })
})
