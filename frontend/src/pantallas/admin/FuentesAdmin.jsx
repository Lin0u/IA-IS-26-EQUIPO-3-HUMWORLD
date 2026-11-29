// HumWorld - pestaña "Fuentes RSS" del panel de administración.
// Origen: HU-RSS-001 (alta de canal), HU-RSS-002 (alta de fuente), HU-RSS-003-v2
// (consulta con filtros), HU-RSS-004 (desactivar/reactivar: pausa la captura),
// HU-RSS-005-v2 (eliminar: baja de la fuente y borrado de sus noticias) y
// HU-RSS-008 (captura manual) y HU-RSS-011 (historial de capturas, bloque 4). PDF §4.1 punto 4 y §4.2.1.
// HU-DASH-004: la pestaña se divide en 3 bloques numerados (canal, fuente RSS y
// fuentes registradas) para que se entienda qué es cada cosa.
import { useEffect, useState } from 'react'
import { formatoFechaHora } from '../../utilidades/fechas.js'
import {
  cambiarEstadoFuente,
  capturarFuente,
  capturarFuentes,
  crearCanal,
  eliminarFuente,
  crearFuente,
  obtenerCanales,
  obtenerEjecucionesCaptura,
  obtenerFuentes,
} from '../../api/cliente.js'
import { LISTA_CATEGORIAS_IPTC, nombreCategoria } from '../../utilidades/iptc.js'
import Aviso from './Aviso.jsx'
import Ayuda from '../../componentes/Ayuda.jsx'

const POR_PAGINA = 10
const CONTINENTES = ['América', 'Europa', 'Asia', 'África', 'Oceanía']
const ESTADOS_CIRCUITO = { cerrado: 'Cerrado', abierto: 'Abierto', semi_abierto: 'Semiabierto' }
const ESTADOS_CAPTURA = {
  exitosa: 'exitosa',
  fallida_transitoria: 'falló (error transitorio)',
  fallida_circuito_abierto: 'no se intentó (circuito abierto)',
}
const FILTROS_VACIOS = { canalId: '', continente: '', categoriaIptc: '', activo: '' }

// Texto de un resultado de captura (HU-RSS-008): estado, noticias nuevas y mensaje.
function textoResultado(resultado) {
  const estado = ESTADOS_CAPTURA[resultado.estado] ?? resultado.estado
  const detalle = resultado.mensaje ? ` ${resultado.mensaje}` : ''
  return `Fuente ${resultado.fuente_id}: ${estado}, ${resultado.noticias_nuevas} noticias nuevas.${detalle}`
}

function formatoFecha(valor) {
  return valor ? new Date(valor).toLocaleString('es-CL') : 'Nunca'
}

function urlValida(texto) {
  try {
    const url = new URL(texto)
    return url.protocol === 'http:' || url.protocol === 'https:'
  } catch {
    return false
  }
}

export default function FuentesAdmin() {
  const [canales, setCanales] = useState([])
  const [versionCanales, setVersionCanales] = useState(0)
  const [filtros, setFiltros] = useState(FILTROS_VACIOS)
  const [pagina, setPagina] = useState(1)
  const [version, setVersion] = useState(0)
  const [resultado, setResultado] = useState(null)
  const [seleccion, setSeleccion] = useState([])
  const [aviso, setAviso] = useState(null)
  const [capturas, setCapturas] = useState([])
  const [enCurso, setEnCurso] = useState(false)
  const [nuevaFuente, setNuevaFuente] = useState({ canalId: '', url: '', categoriaIptc: '' })
  const [nuevoCanal, setNuevoCanal] = useState({ nombre: '', continente: '', pais: '' })
  const [verCanales, setVerCanales] = useState(false)
  const [ejecuciones, setEjecuciones] = useState(null)

  useEffect(() => {
    let vigente = true
    obtenerCanales()
      .then((lista) => vigente && setCanales(lista))
      .catch((causa) => vigente && setAviso({ tipo: 'error', texto: causa.message, bloque: 'lista' }))
    return () => {
      vigente = false
    }
  }, [versionCanales])

  useEffect(() => {
    let vigente = true
    obtenerFuentes({ ...filtros, pagina, tamanioPagina: POR_PAGINA })
      .then((datos) => vigente && setResultado(datos))
      .catch((causa) => vigente && setAviso({ tipo: 'error', texto: causa.message, bloque: 'lista' }))
    return () => {
      vigente = false
    }
  }, [filtros, pagina, version])

  // HU-RSS-011: se recarga junto con la tabla, así una captura manual aparece al tiro.
  useEffect(() => {
    let vigente = true
    obtenerEjecucionesCaptura()
      .then((lista) => vigente && setEjecuciones(lista))
      .catch(() => vigente && setEjecuciones([]))
    return () => {
      vigente = false
    }
  }, [version])

  const nombreCanal = (id) => canales.find((canal) => canal.id === id)?.nombre ?? `Canal ${id}`

  // Desde la tabla de canales: muestra en el bloque 3 solo las fuentes de ese canal.
  function verFuentesDe(canal) {
    setFiltros({ ...FILTROS_VACIOS, canalId: String(canal.id) })
    setPagina(1)
    setSeleccion([])
    document.getElementById('bloque-lista')?.scrollIntoView?.({ behavior: 'smooth', block: 'start' })
  }

  function cambiarFiltro(clave, valor) {
    setFiltros({ ...filtros, [clave]: valor })
    setPagina(1)
    setSeleccion([])
  }

  function recargar() {
    setVersion((v) => v + 1)
  }

  // "bloque" indica en cuál de los 3 bloques se muestra el resultado.
  async function ejecutar(accion, textoExito, bloque) {
    try {
      await accion()
      setAviso({ tipo: 'exito', texto: textoExito, bloque })
      return true
    } catch (causa) {
      setAviso({ tipo: 'error', texto: causa.message, bloque })
      return false
    }
  }

  async function agregarCanal(evento) {
    evento.preventDefault()
    const nombre = nuevoCanal.nombre.trim()
    const ok = await ejecutar(
      () => crearCanal({ nombre, continente: nuevoCanal.continente, pais: nuevoCanal.pais.trim() }),
      `Canal "${nombre}" creado. Ya puedes agregarle fuentes RSS en el bloque 2.`,
      'canal',
    )
    if (ok) {
      setNuevoCanal({ nombre: '', continente: '', pais: '' })
      setVersionCanales((v) => v + 1)
    }
  }

  async function agregarFuente(evento) {
    evento.preventDefault()
    const ok = await ejecutar(
      () => crearFuente({ ...nuevaFuente, url: nuevaFuente.url.trim() }),
      'Fuente creada. Aparece en la tabla del bloque 3.',
      'fuente',
    )
    if (ok) {
      setNuevaFuente({ canalId: nuevaFuente.canalId, url: '', categoriaIptc: '' })
      recargar()
    }
  }

  async function alternarEstado(fuente) {
    const accion = fuente.activo ? 'desactivada' : 'reactivada'
    if (fuente.activo && !window.confirm(`¿Desactivar la fuente ${fuente.url}? Dejará de capturarse.`)) {
      return
    }
    const ok = await ejecutar(() => cambiarEstadoFuente(fuente.id, !fuente.activo), `Fuente ${accion}.`, 'lista')
    if (ok) recargar()
  }

  async function eliminar(fuente) {
    const mensaje = `¿Eliminar la fuente ${fuente.url}? Se borrarán todas sus noticias. Esta acción no se puede deshacer.`
    if (!window.confirm(mensaje)) return
    const ok = await ejecutar(() => eliminarFuente(fuente.id), 'Fuente eliminada junto con sus noticias.', 'lista')
    if (ok) recargar()
  }

  async function capturar(ids) {
    setEnCurso(true)
    setCapturas([])
    try {
      const resultados = ids.length === 1 ? [await capturarFuente(ids[0])] : await capturarFuentes(ids)
      setCapturas(resultados)
      setAviso(null)
      setSeleccion([])
      recargar()
    } catch (causa) {
      setAviso({ tipo: 'error', texto: causa.message, bloque: 'lista' })
      // El backend pudo haber capturado igual: se recarga para ver la fecha real.
      recargar()
    } finally {
      setEnCurso(false)
    }
  }

  function alternarSeleccion(id) {
    setSeleccion(seleccion.includes(id) ? seleccion.filter((x) => x !== id) : [...seleccion, id])
  }

  const canalValido = nuevoCanal.nombre.trim() !== '' && nuevoCanal.continente !== ''
  const fuenteValida =
    nuevaFuente.canalId !== '' && nuevaFuente.categoriaIptc !== '' && urlValida(nuevaFuente.url.trim())
  const totalPaginas = resultado ? Math.max(1, Math.ceil(resultado.total / POR_PAGINA)) : 1

  return (
    <div className="admin-bloques">
      <section className="admin-bloque" aria-labelledby="bloque-canal">
        <div className="titulo-con-ayuda">
          <h3 id="bloque-canal" className="admin-bloque-titulo">
            <span className="admin-bloque-numero">1</span> Canal: el medio de noticias
          </h3>
          <Ayuda titulo="El canal">
            Es el medio (por ejemplo, RNZ) con su continente y país. De ahí sale dónde aparece en el mapa.
          </Ayuda>
        </div>
        <p className="admin-bloque-texto">
          Un canal es un medio, por ejemplo <strong>RNZ</strong> o <strong>El Tiempo</strong>. Su continente y país
          definen dónde aparecen sus noticias en el mapa.
        </p>
        <form className="admin-fila-formulario" onSubmit={agregarCanal} aria-label="Nuevo canal">
          <label className="campo">
            Nombre del medio
            <input
              placeholder="Ej.: RNZ"
              value={nuevoCanal.nombre}
              onChange={(e) => setNuevoCanal({ ...nuevoCanal, nombre: e.target.value })}
            />
          </label>
          <label className="campo">
            Continente
            <select
              value={nuevoCanal.continente}
              onChange={(e) => setNuevoCanal({ ...nuevoCanal, continente: e.target.value })}
            >
              <option value="">Elegir…</option>
              {CONTINENTES.map((nombre) => (
                <option key={nombre} value={nombre}>
                  {nombre}
                </option>
              ))}
            </select>
          </label>
          <label className="campo">
            País (opcional)
            <input
              placeholder="Ej.: Nueva Zelanda"
              value={nuevoCanal.pais}
              onChange={(e) => setNuevoCanal({ ...nuevoCanal, pais: e.target.value })}
            />
          </label>
          <button type="submit" className="filtro activo" disabled={!canalValido}>
            Agregar canal
          </button>
        </form>
        <Aviso aviso={aviso?.bloque === 'canal' ? aviso : null} />
        {canales.length > 0 && (
          <div className="admin-canales">
            <button
              type="button"
              className="filtro"
              aria-expanded={verCanales}
              aria-controls="tabla-canales"
              onClick={() => setVerCanales(!verCanales)}
            >
              {verCanales ? 'Ocultar canales registrados' : `Ver canales registrados (${canales.length})`}
            </button>
            {verCanales && (
              <div className="admin-tabla-contenedor" id="tabla-canales">
                <table className="admin-tabla admin-tabla-canales" aria-label="Canales registrados">
                  <thead>
                    <tr>
                      <th>Canal</th>
                      <th>Continente</th>
                      <th>País</th>
                      <th>Acciones</th>
                    </tr>
                  </thead>
                  <tbody>
                    {canales.map((canal) => (
                      <tr key={canal.id}>
                        <td>
                          <strong>{canal.nombre}</strong>
                        </td>
                        <td>{canal.continente}</td>
                        <td>{canal.pais ?? '—'}</td>
                        <td>
                          <button type="button" className="filtro" onClick={() => verFuentesDe(canal)}>
                            Ver sus fuentes
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </section>

      <p className="admin-flecha" aria-hidden="true">
        ↓ cada canal tiene una o más fuentes RSS
      </p>

      <section className="admin-bloque" aria-labelledby="bloque-fuente">
        <div className="titulo-con-ayuda">
          <h3 id="bloque-fuente" className="admin-bloque-titulo">
            <span className="admin-bloque-numero">2</span> Fuente RSS: un feed de ese medio
          </h3>
          <Ayuda titulo="Sus fuentes RSS">
            Son los feeds del medio (business.xml, sport.xml…), cada uno con su categoría. Un canal tiene varias.
          </Ayuda>
        </div>
        <p className="admin-bloque-texto">
          Una fuente RSS es la dirección de una sección del medio, por ejemplo{' '}
          <code>https://www.rnz.co.nz/rss/sport.xml</code>. Cada una tiene su categoría. Elige primero a qué canal
          pertenece.
        </p>
        {canales.length === 0 ? (
          <p className="admin-ayuda">Primero crea un canal en el bloque 1.</p>
        ) : (
          <form className="admin-fila-formulario" onSubmit={agregarFuente} aria-label="Nueva fuente">
            <label className="campo">
              Canal (medio)
              <select
                value={nuevaFuente.canalId}
                onChange={(e) => setNuevaFuente({ ...nuevaFuente, canalId: e.target.value })}
              >
                <option value="">Elegir…</option>
                {canales.map((canal) => (
                  <option key={canal.id} value={canal.id}>
                    {canal.nombre}
                  </option>
                ))}
              </select>
            </label>
            <label className="campo">
              URL del feed
              <input
                type="url"
                placeholder="https://…"
                value={nuevaFuente.url}
                onChange={(e) => setNuevaFuente({ ...nuevaFuente, url: e.target.value })}
              />
            </label>
            <label className="campo">
              Categoría
              <select
                value={nuevaFuente.categoriaIptc}
                onChange={(e) => setNuevaFuente({ ...nuevaFuente, categoriaIptc: e.target.value })}
              >
                <option value="">Elegir…</option>
                {LISTA_CATEGORIAS_IPTC.map(([codigo, nombre]) => (
                  <option key={codigo} value={codigo}>
                    {nombre}
                  </option>
                ))}
              </select>
            </label>
            <button type="submit" className="filtro activo" disabled={!fuenteValida}>
              Agregar fuente
            </button>
          </form>
        )}
        {nuevaFuente.url.trim() !== '' && !urlValida(nuevaFuente.url.trim()) && (
          <p className="admin-ayuda">La URL debe empezar con http:// o https://.</p>
        )}
        <Aviso aviso={aviso?.bloque === 'fuente' ? aviso : null} />
      </section>

      <section className="admin-bloque" aria-labelledby="bloque-lista">
        <div className="titulo-con-ayuda">
          <h3 id="bloque-lista" className="admin-bloque-titulo">
            <span className="admin-bloque-numero">3</span> Fuentes registradas y captura
          </h3>
          <Ayuda titulo="Captura">
            El sistema lee las fuentes activas cada cierto tiempo. &quot;Capturar ahora&quot; lo hace en el momento.
          </Ayuda>
        </div>
        <p className="admin-bloque-texto">
          Las fuentes activas se capturan solas cada cierto tiempo (ver Parámetros). Aquí puedes filtrarlas, capturarlas
          en el momento o desactivarlas.
        </p>
        <Aviso aviso={aviso?.bloque === 'lista' ? aviso : null} />
        {capturas.length > 0 && (
          <ul className="admin-resultados" aria-label="Resultado de la captura">
            {capturas.map((captura) => (
              <li key={captura.fuente_id}>{textoResultado(captura)}</li>
            ))}
          </ul>
        )}

        <div className="admin-fila-formulario" aria-label="Filtros de fuentes">
          <label className="campo">
            Filtrar por canal
            <select value={filtros.canalId} onChange={(e) => cambiarFiltro('canalId', e.target.value)}>
              <option value="">Todos</option>
              {canales.map((canal) => (
                <option key={canal.id} value={canal.id}>
                  {canal.nombre}
                </option>
              ))}
            </select>
          </label>
          <label className="campo">
            Filtrar por continente
            <select value={filtros.continente} onChange={(e) => cambiarFiltro('continente', e.target.value)}>
              <option value="">Todos</option>
              {CONTINENTES.map((nombre) => (
                <option key={nombre} value={nombre}>
                  {nombre}
                </option>
              ))}
            </select>
          </label>
          <label className="campo">
            Filtrar por categoría
            <select value={filtros.categoriaIptc} onChange={(e) => cambiarFiltro('categoriaIptc', e.target.value)}>
              <option value="">Todas</option>
              {LISTA_CATEGORIAS_IPTC.map(([codigo, nombre]) => (
                <option key={codigo} value={codigo}>
                  {nombre}
                </option>
              ))}
            </select>
          </label>
          <label className="campo">
            Estado
            <select value={filtros.activo} onChange={(e) => cambiarFiltro('activo', e.target.value)}>
              <option value="">Todas</option>
              <option value="true">Activas</option>
              <option value="false">Inactivas</option>
            </select>
          </label>
        </div>

        {!resultado ? (
          <p>Cargando fuentes…</p>
        ) : (
          <>
            <div className="admin-acciones">
              <p className="admin-ayuda">{resultado.total} fuentes encontradas.</p>
              <button
                type="button"
                className="filtro activo"
                disabled={seleccion.length === 0 || enCurso}
                onClick={() => capturar(seleccion)}
              >
                Capturar seleccionadas ({seleccion.length})
              </button>
            </div>
            <div className="admin-tabla-contenedor">
              <table className="admin-tabla">
                <thead>
                  <tr>
                    <th aria-label="Seleccionar" />
                    <th>Canal</th>
                    <th>URL</th>
                    <th>Categoría</th>
                    <th>Activa</th>
                    <th>Última captura exitosa</th>
                    <th>Circuito</th>
                    <th>Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  {resultado.items.map((fuente) => (
                    <tr key={fuente.id}>
                      <td>
                        <input
                          type="checkbox"
                          aria-label={`Seleccionar ${fuente.url}`}
                          disabled={!fuente.activo}
                          checked={seleccion.includes(fuente.id)}
                          onChange={() => alternarSeleccion(fuente.id)}
                        />
                      </td>
                      <td>{nombreCanal(fuente.canal_id)}</td>
                      <td className="admin-url">{fuente.url}</td>
                      <td>{nombreCategoria(fuente.categoria_iptc)}</td>
                      <td>{fuente.activo ? 'Sí' : 'No'}</td>
                      <td>{formatoFecha(fuente.fecha_ultima_captura_exitosa)}</td>
                      <td>{ESTADOS_CIRCUITO[fuente.estado_circuit_breaker] ?? fuente.estado_circuit_breaker}</td>
                      <td>
                        <div className="admin-acciones admin-acciones-fila">
                          <button
                            type="button"
                            className="filtro"
                            disabled={!fuente.activo || enCurso}
                            onClick={() => capturar([fuente.id])}
                          >
                            Capturar ahora
                          </button>
                          <button
                            type="button"
                            className={fuente.activo ? 'filtro peligro' : 'filtro'}
                            onClick={() => alternarEstado(fuente)}
                          >
                            {fuente.activo ? 'Desactivar' : 'Reactivar'}
                          </button>
                          {fuente.activo && (
                            <button type="button" className="filtro peligro" onClick={() => eliminar(fuente)}>
                              Eliminar
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {resultado.total > POR_PAGINA && (
              <nav className="paginacion" aria-label="Páginas de fuentes">
                <button type="button" className="filtro" disabled={pagina <= 1} onClick={() => setPagina(pagina - 1)}>
                  Anterior
                </button>
                <span>
                  Página {pagina} de {totalPaginas}
                </span>
                <button
                  type="button"
                  className="filtro"
                  disabled={pagina >= totalPaginas}
                  onClick={() => setPagina(pagina + 1)}
                >
                  Siguiente
                </button>
              </nav>
            )}
          </>
        )}
      </section>

      <section className="admin-bloque" aria-labelledby="bloque-historial">
        <div className="titulo-con-ayuda">
          <h3 id="bloque-historial" className="admin-bloque-titulo">
            <span className="admin-bloque-numero">4</span> Historial de capturas
          </h3>
          <Ayuda titulo="Historial de capturas">
            Cada fila es una vuelta de captura: &quot;Automática&quot; la hizo el sistema solo, según la periodicidad de
            Parámetros; &quot;Manual&quot; la pediste con &quot;Capturar ahora&quot;.
          </Ayuda>
        </div>
        <p className="admin-bloque-texto">
          Las últimas 10 ejecuciones, de la más reciente. Sirve para comprobar que la captura automática está corriendo.
        </p>
        {ejecuciones === null && <p className="admin-bloque-texto">Cargando historial…</p>}
        {ejecuciones?.length === 0 && <p className="admin-bloque-texto">Todavía no hay capturas registradas.</p>}
        {ejecuciones?.length > 0 && (
          <div className="admin-tabla-contenedor">
            <table className="admin-tabla" aria-label="Historial de capturas">
              <thead>
                <tr>
                  <th scope="col">Inicio</th>
                  <th scope="col">Origen</th>
                  <th scope="col">Fuentes</th>
                  <th scope="col">Con error</th>
                  <th scope="col">Noticias nuevas</th>
                </tr>
              </thead>
              <tbody>
                {ejecuciones.map((ejecucion) => (
                  <tr key={ejecucion.id}>
                    <td>{formatoFechaHora(ejecucion.fecha_inicio)}</td>
                    <td>{ejecucion.origen === 'automatica' ? 'Automática' : 'Manual'}</td>
                    <td>{ejecucion.fuentes_consultadas}</td>
                    <td>{ejecucion.fuentes_con_error}</td>
                    <td>{ejecucion.noticias_nuevas}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
