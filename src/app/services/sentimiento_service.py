"""
Cálculo de humor de las noticias capturadas.

Origina en:
- HU-SENT-007: método determinista por diccionario. Promedio simple de los
  valores de los términos ÚNICOS coincidentes (ADR-003): Σ(valores) / n.
- HU-SENT-002-v2: cálculo híbrido síncrono tras la captura, con punto de
  extensión ML (ADR-004), timeout explícito, fallback a diccionario y barrido
  de respaldo. OpenSpec: openspec/changes/Cálculo híbrido de humor.

AVISO (instrucciones del proyecto, sección 12): este módulo contiene lógica
de negocio del algoritmo de sentimiento. Debe ser revisado por el equipo
antes de fusionarse.

Orden del cálculo (HU-SENT-002-v5, decisión de la PO del 2026-11-29):
primero el diccionario; el modelo de ML local (HU-SENT-006-v2, ADR-007) solo
completa las noticias que no alcanzan el mínimo de términos. Si no hay modelo,
falla o excede el timeout, esas noticias quedan sin humor, como sin modelo.
Calcula la polarización (HU-SENT-003) y persiste las coincidencias de HU-SENT-008
junto con el resultado.

Comparación de términos (HU-SENT-007-v3; ADR-003, punto 6):
- Palabra o frase completa: "guerra" no coincide con "guerrilla".
- Sin distinguir mayúsculas ni tildes: "POLITICA" coincide con "política".
  La ñ se conserva: "pena" no coincide con "peña".
- Con lematización (spaCy, decisión de la PO del 2026-10-19): se lematiza el
  TEXTO de la noticia, en contexto, y cada palabra se compara con los
  términos del diccionario primero por su forma y, si no hay ninguno con esa
  forma, por su lema. "guerras" y "murieron" coinciden con los términos
  "guerra" y "morir". Los términos del diccionario NO se lematizan (fuera de
  contexto el lema es poco fiable: "best" → "well"), así que deben cargarse en
  su forma base; las formas flexionadas ya cargadas siguen funcionando.
- Las frases de varias palabras coinciden si aparecen en el texto o en la
  secuencia de sus lemas ("acuerdos de paz" → "acuerdo de paz").
- Se quitan las etiquetas HTML del resumen del feed antes de comparar.
- Idioma: si la noticia no lo trae, se detecta (lematizacion.detectar_idioma)
  y se guarda en idioma_detectado; si no se puede decidir, se evalúan ambos.

Relevancia (ADR-003, punto 7; decisiones de la PO del 2026-11-11):
- HU-SENT-009: si el título contiene una palabra de la lista de exclusión
  (lotería, horóscopo…), la noticia no se evalúa: queda sin humor y con
  motivo_exclusion = "palabra_exclusion". Aplica también con el modelo de ML.
- HU-SENT-007-v4: si hay menos términos que el mínimo configurado (2 por
  defecto) y el modelo no la completa, la noticia queda sin humor y con
  motivo_exclusion = "minimo_terminos". Sus coincidencias se guardan igual,
  para poder explicar por qué quedó fuera. Con 0 términos no hay motivo.
- POST /sentiment (análisis de un texto libre, HU-SENT-005-v2) no aplica estas
  reglas: muestra siempre el promedio del diccionario.
"""
import logging
import re
import unicodedata
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeoutError
from dataclasses import dataclass
from html import unescape
from typing import Protocol

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.noticia import Noticia
from app.models.termino_diccionario import TerminoDiccionario
from app.repositories.dictionary import TerminoDiccionarioRepository
from app.repositories.noticias import NoticiaRepository
from app.services import lematizacion

logger = logging.getLogger(__name__)

IDIOMAS_SOPORTADOS: tuple[str, ...] = ("es", "en")
METODO_DICCIONARIO = "diccionario"
METODO_ML = "ml"
MOTIVO_MINIMO_TERMINOS = "minimo_terminos"
MOTIVO_PALABRA_EXCLUSION = "palabra_exclusion"

_ETIQUETA_HTML = re.compile(r"<[^>]+>")
_PALABRA = re.compile(r"\w+")


@dataclass(frozen=True)
class ResultadoHumor:
    valor_humor: float | None
    metodo_calculo: str
    cantidad_terminos_evaluados: int
    # Ids de los términos coincidentes (HU-SENT-008). Se registran siempre,
    # también cuando el humor lo calcula el modelo de ML.
    terminos_ids: tuple[int, ...] = ()
    # HU-SENT-003: polarización de los términos del diccionario coincidentes.
    # Se calcula también cuando el humor lo da el modelo de ML, porque las
    # coincidencias se registran siempre (HU-SENT-008).
    polarizacion_terminos: float | None = None
    # HU-SENT-006: versión del modelo usada cuando metodo_calculo = "ml".
    modelo_sentimiento_id: int | None = None
    # HU-SENT-007-v4 / HU-SENT-009: por qué quedó sin humor, si corresponde.
    motivo_exclusion: str | None = None


@dataclass(frozen=True)
class ReglasRelevancia:
    """Reglas para decidir si una noticia recibe humor (ADR-003, punto 7).

    Los valores por defecto no excluyen nada: son los del análisis de texto
    libre (HU-SENT-005-v2). Las noticias capturadas usan los de /config y
    /exclusions (cargar_reglas).
    """

    minimo_terminos: int = 1
    palabras_exclusion: tuple[str, ...] = ()


class ProveedorModeloML(Protocol):
    """Punto de extensión para HU-SENT-006-v2 (ADR-007: TF-IDF + Ridge local).

    La predicción es local; este módulo igual le aplica un timeout total como
    salvaguarda (HU-SENT-002-v4).
    """

    def predecir(self, texto: str) -> float: ...


def obtener_proveedor_ml_activo(db: Session | None = None) -> ProveedorModeloML | None:
    """Devuelve el modelo ML activo (HU-SENT-006) o None si no hay ninguno utilizable."""
    if db is None:
        return None
    from app.services.modelo_ml_service import proveedor_activo

    return proveedor_activo(db)


# --- HU-SENT-007: método de diccionario -------------------------------------

def _quitar_tildes(texto: str) -> str:
    """Quita las marcas diacríticas excepto la de la ñ."""
    descompuesto = unicodedata.normalize("NFD", texto)
    caracteres: list[str] = []
    for caracter in descompuesto:
        if unicodedata.combining(caracter):
            es_enie = caracter == "\u0303" and caracteres and caracteres[-1] == "n"
            if not es_enie:
                continue
        caracteres.append(caracter)
    return unicodedata.normalize("NFC", "".join(caracteres))


def _sin_html(texto: str) -> str:
    return _ETIQUETA_HTML.sub(" ", unescape(texto))


@lru_cache(maxsize=50000)
def _normalizar(texto: str) -> str:
    """Minúsculas, sin tildes (salvo ñ), sin HTML ni puntuación."""
    return " ".join(_PALABRA.findall(_quitar_tildes(_sin_html(texto).casefold())))


def _palabras_del_texto(texto_limpio: str, idioma: str) -> list[tuple[str, str | None]]:
    """(forma, lema) normalizados de cada palabra; lema None sin lematizador."""
    tokens = lematizacion.tokens(texto_limpio, idioma)
    if tokens is None:
        return [(forma, None) for forma in _normalizar(texto_limpio).split()]
    palabras: list[tuple[str, str | None]] = []
    for texto_token, lema in tokens:
        formas = _normalizar(texto_token).split()
        if len(formas) == 1:
            palabras.append((formas[0], _normalizar(lema) or None))
        else:  # p. ej. "e-mail": se compara solo por forma
            palabras.extend((forma, None) for forma in formas)
    return palabras


def frase_normalizada(texto: str) -> str:
    """Palabras del texto normalizadas y separadas por un espacio (HU-SENT-009)."""
    return " ".join(_PALABRA.findall(_normalizar(_sin_html(texto))))


def palabra_excluyente(titulo: str, palabras_exclusion: tuple[str, ...]) -> str | None:
    """La primera palabra o frase de la lista que aparece completa en el título.

    Sin distinguir mayúsculas ni tildes: "LOTERIA" coincide con "lotería", pero
    "sorteos" no coincide con "sorteo" (palabra completa, sin lematizar).
    """
    titulo_normalizado = f" {frase_normalizada(titulo)} "
    for palabra in palabras_exclusion:
        frase = frase_normalizada(palabra)
        if frase and f" {frase} " in titulo_normalizado:
            return palabra
    return None


def texto_de_noticia(noticia: Noticia) -> str:
    return f"{noticia.titulo or ''} {noticia.contenido or ''}"


def terminos_coincidentes(
    texto: str, terminos: list[TerminoDiccionario]
) -> list[TerminoDiccionario]:
    """Términos únicos del diccionario que aparecen en el texto (HU-SENT-007-v4, corrección del 2026-11-11).

    Cada concepto (lema + idioma) cuenta una sola vez aunque aparezca varias
    veces o en varias formas, también cuando el diccionario tiene varias de
    esas formas como términos distintos ("award" y "awards"). También es la base de las coincidencias que
    persiste HU-SENT-008. Los términos se recorren en el orden recibido (por
    id), así que ante un empate gana el de menor id.
    """
    texto_limpio = _sin_html(texto)
    por_idioma: dict[str, list[TerminoDiccionario]] = {}
    for termino in terminos:
        por_idioma.setdefault(termino.idioma, []).append(termino)

    elegidos: set[int] = set()
    for idioma, del_idioma in por_idioma.items():
        palabras_por_forma: dict[str, TerminoDiccionario] = {}
        frases: dict[str, TerminoDiccionario] = {}
        for termino in del_idioma:  # setdefault: ante formas iguales gana el menor id
            forma = _normalizar(termino.palabra)
            if not forma:
                continue
            destino = frases if " " in forma else palabras_por_forma
            destino.setdefault(forma, termino)

        palabras = _palabras_del_texto(texto_limpio, idioma)
        # Un concepto por lema: "award" y "awards" (lema "award") cuentan una
        # sola vez aunque el diccionario tenga las dos formas (HU-SENT-007-v4, corrección del 2026-11-11).
        # Dentro del concepto gana el término escrito en la forma base (la que
        # coincide con el lema); si no existe, el primero encontrado.
        por_concepto: dict[str, TerminoDiccionario] = {}
        for forma, lema in palabras:
            termino = palabras_por_forma.get(forma) or (lema and palabras_por_forma.get(lema))
            if termino is None:
                continue
            concepto = lema or forma
            actual = por_concepto.get(concepto)
            if actual is None or (
                _normalizar(actual.palabra) != concepto and _normalizar(termino.palabra) == concepto
            ):
                por_concepto[concepto] = termino
        elegidos.update(id(termino) for termino in por_concepto.values())
        if frases:
            superficie = " " + " ".join(f for f, _ in palabras) + " "
            lemas = " " + " ".join(l or f for f, l in palabras) + " "
            for forma, termino in frases.items():
                if f" {forma} " in superficie or f" {forma} " in lemas:
                    elegidos.add(id(termino))

    encontrados = [termino for termino in terminos if id(termino) in elegidos]
    return encontrados


def polarizacion(valores: list[int]) -> float | None:
    """Desviación estándar poblacional de los valores (ADR-003, HU-SENT-003).

    None si no hay valores; 0.0 con un solo valor. Ejemplo de HU-SENT-007:
    [-8, 6] -> 7.0.
    """
    if not valores:
        return None
    media = sum(valores) / len(valores)
    return (sum((v - media) ** 2 for v in valores) / len(valores)) ** 0.5


def calcular_humor_diccionario(
    texto: str, terminos: list[TerminoDiccionario]
) -> tuple[float | None, int]:
    """Promedio simple de los términos únicos que aparecen en el texto.

    Devuelve (valor_humor, n). Si n = 0, valor_humor es None.
    """
    valores = [termino.valor for termino in terminos_coincidentes(texto, terminos)]
    if not valores:
        return None, 0
    return sum(valores) / len(valores), len(valores)


def idiomas_a_evaluar(idioma_detectado: str | None) -> tuple[str, ...]:
    """El idioma de la noticia si es es/en; si no se conoce, ambos (ADR-003)."""
    if idioma_detectado in IDIOMAS_SOPORTADOS:
        return (idioma_detectado,)
    return IDIOMAS_SOPORTADOS


# --- HU-SENT-002-v2: orquestación híbrida -----------------------------------

def _predecir_con_timeout(proveedor: ProveedorModeloML, texto: str) -> float:
    executor = ThreadPoolExecutor(max_workers=1)
    try:
        futuro = executor.submit(proveedor.predecir, texto)
        return float(futuro.result(timeout=settings.sentimiento_timeout_ml_segundos))
    finally:
        # No esperar al hilo si se agotó el timeout.
        executor.shutdown(wait=False, cancel_futures=True)


def calcular_humor(
    noticia: Noticia,
    terminos_por_idioma: dict[str, list[TerminoDiccionario]],
    proveedor_ml: ProveedorModeloML | None = None,
    reglas: ReglasRelevancia | None = None,
) -> ResultadoHumor:
    """Diccionario primero; el modelo de ML solo para lo que el diccionario no evalúa.

    HU-SENT-002-v5 (decisión de la PO del 2026-11-29):
    1. Lista de exclusión (ADR-003, punto 7): sin humor.
    2. Con al menos el mínimo de términos (HU-SENT-007-v4): promedio del
       diccionario, exacto y explicable. El modelo no lo reemplaza.
    3. Con menos términos que el mínimo (0 o 1 por defecto): el modelo de ML,
       si hay uno activo, completa el hueco. Si no hay modelo, falla o excede
       el timeout, la noticia queda sin humor, igual que sin modelo.
    """
    reglas = reglas or ReglasRelevancia()
    if palabra_excluyente(noticia.titulo or "", reglas.palabras_exclusion):
        return ResultadoHumor(None, METODO_DICCIONARIO, 0, motivo_exclusion=MOTIVO_PALABRA_EXCLUSION)

    texto = texto_de_noticia(noticia)
    if noticia.idioma_detectado is None:
        # PDF §4.4 / ADR-003 punto 1: se detecta una vez y queda guardado.
        noticia.idioma_detectado = lematizacion.detectar_idioma(_sin_html(texto))
    terminos = [
        termino
        for idioma in idiomas_a_evaluar(noticia.idioma_detectado)
        for termino in terminos_por_idioma.get(idioma, [])
    ]
    coincidentes = terminos_coincidentes(texto, terminos)
    ids = tuple(t.id for t in coincidentes if t.id is not None)
    valores = [t.valor for t in coincidentes]
    polar = polarizacion(valores)

    if valores and len(valores) >= reglas.minimo_terminos:
        return ResultadoHumor(sum(valores) / len(valores), METODO_DICCIONARIO, len(valores), ids, polar)

    if proveedor_ml is not None:
        try:
            valor = _predecir_con_timeout(proveedor_ml, texto)
            modelo_id = getattr(proveedor_ml, "modelo_id", None)
            return ResultadoHumor(valor, METODO_ML, len(valores), ids, polar, modelo_id)
        except FuturesTimeoutError:
            logger.warning("Timeout del modelo ML noticia_id=%s; se usa diccionario", noticia.id)
        except Exception as exc:  # noqa: BLE001 - cualquier fallo activa el fallback
            logger.warning(
                "Fallo del modelo ML noticia_id=%s motivo=%s; se usa diccionario",
                noticia.id,
                type(exc).__name__,
            )

    if valores:
        return ResultadoHumor(
            None, METODO_DICCIONARIO, len(valores), ids, polar, motivo_exclusion=MOTIVO_MINIMO_TERMINOS
        )
    return ResultadoHumor(None, METODO_DICCIONARIO, 0, ids, polar)


def _cargar_terminos(db: Session) -> dict[str, list[TerminoDiccionario]]:
    """Diccionario completo, separado de la sesión (solo lectura).

    procesar_noticias hace un commit por noticia, y cada commit da por vencidos
    todos los objetos de la sesión: sin separarlos, SQLAlchemy volvía a pedir a
    la base de datos cada término, uno por uno, para la noticia siguiente
    (~3.800 consultas por noticia con el diccionario real). Separados
    (expunge), conservan sus valores ya cargados y no se recargan.
    """
    terminos = TerminoDiccionarioRepository().listar_por_idiomas(db, IDIOMAS_SOPORTADOS)
    por_idioma: dict[str, list[TerminoDiccionario]] = {idioma: [] for idioma in IDIOMAS_SOPORTADOS}
    for termino in terminos:
        db.expunge(termino)
        por_idioma.setdefault(termino.idioma, []).append(termino)
    return por_idioma


def cargar_reglas(db: Session) -> ReglasRelevancia:
    """Reglas vigentes: mínimo de /config y palabras de /exclusions."""
    from app.services.configuracion_service import consultar_minimo_terminos
    from app.repositories.palabras_exclusion import PalabraExclusionRepository

    palabras = tuple(p.palabra for p in PalabraExclusionRepository().listar(db))
    return ReglasRelevancia(consultar_minimo_terminos(db), palabras)


def procesar_noticias(
    db: Session,
    noticias: list[Noticia],
    proveedor_ml: ProveedorModeloML | None = None,
) -> int:
    """Calcula y persiste el humor de cada noticia, aislando los fallos.

    Cada noticia se guarda en su propia transacción: un error en una no
    revierte la noticia capturada ni impide procesar las demás. Devuelve la
    cantidad de noticias procesadas con éxito.
    """
    if not noticias:
        return 0
    proveedor = proveedor_ml if proveedor_ml is not None else obtener_proveedor_ml_activo(db)
    terminos_por_idioma = _cargar_terminos(db)
    reglas = cargar_reglas(db)
    repositorio = NoticiaRepository()
    procesadas = 0
    for noticia in noticias:
        try:
            resultado = calcular_humor(noticia, terminos_por_idioma, proveedor, reglas)
            repositorio.guardar_resultado_humor(
                db,
                noticia,
                resultado.valor_humor,
                resultado.metodo_calculo,
                resultado.cantidad_terminos_evaluados,
                resultado.terminos_ids,
                resultado.polarizacion_terminos,
                resultado.modelo_sentimiento_id,
                resultado.motivo_exclusion,
            )
            procesadas += 1
        except Exception:  # noqa: BLE001 - el barrido la reintentará
            logger.exception("No se pudo calcular el humor noticia_id=%s", noticia.id)
    return procesadas


def procesar_pendientes(db: Session, limite: int | None = None) -> int:
    """Barrido de respaldo: procesa noticias sin metodo_calculo."""
    pendientes = NoticiaRepository().listar_pendientes_humor(
        db, limite or settings.sentimiento_barrido_lote
    )
    return procesar_noticias(db, pendientes)


def procesar_todas_las_pendientes(db: Session, maximo_lotes: int | None = None) -> int:
    """Barrido completo (HU-SENT-006-v3): repite procesar_pendientes hasta vaciar la cola.

    Antes, el barrido procesaba un solo lote (500) cada 30 minutos, y tras un
    cambio del diccionario o un modelo nuevo el recálculo de miles de noticias
    tardaba horas. `maximo_lotes` acota una ejecución, para que un error que
    deje noticias pendientes no haga un bucle infinito.
    """
    total = 0
    for _ in range(maximo_lotes or settings.sentimiento_barrido_maximo_lotes):
        procesadas = procesar_pendientes(db)
        total += procesadas
        if procesadas == 0:
            break
    return total


def invalidar_calculos_modelo(db: Session) -> int:
    """Marca para recálculo lo que decide el modelo de ML (HU-SENT-006-v3).

    Se invoca al activar un modelo nuevo: las noticias calculadas con el
    modelo anterior y las que quedaron sin humor por falta de términos.
    """
    marcadas = NoticiaRepository().marcar_para_recalculo_por_modelo(db)
    logger.info("Modelo de ML activado: %s noticias marcadas para recálculo", marcadas)
    return marcadas


def invalidar_calculos_diccionario(db: Session) -> int:
    """Marca para recálculo las noticias calculadas con diccionario o con ML.

    Se invoca tras cada alta, modificación o baja de un término (HU-SENT-001):
    el humor de esas noticias depende del diccionario vigente. El barrido de
    respaldo las recalcula en su próxima ejecución; varios cambios seguidos
    se resuelven con un único recálculo. Decisión de equipo del 2026-10-18.
    Desde HU-SENT-002-v5 también se marcan las calculadas con ML: con términos
    nuevos, una noticia que el modelo completaba puede alcanzar el mínimo y
    volver al diccionario.
    """
    marcadas = NoticiaRepository().marcar_para_recalculo(db, METODO_DICCIONARIO, METODO_ML)
    logger.info("Diccionario modificado: %s noticias marcadas para recálculo", marcadas)
    return marcadas


def terminos_por_ids(db: Session, ids: tuple[int, ...]) -> list[TerminoDiccionario]:
    """Términos de los ids dados, del más negativo al más positivo (HU-SENT-005-v2)."""
    if not ids:
        return []
    return (
        db.query(TerminoDiccionario)
        .filter(TerminoDiccionario.id.in_(ids))
        .order_by(TerminoDiccionario.valor, TerminoDiccionario.palabra)
        .all()
    )


def analizar_texto(db: Session, texto: str) -> ResultadoHumor:
    """HU-SENT-005: humor de un texto arbitrario, siempre por diccionario.

    Sin idioma conocido, compara con los términos de ambos idiomas (ADR-003).
    No persiste nada.
    """
    noticia = Noticia(titulo=texto, contenido=None, idioma_detectado=None)
    return calcular_humor(noticia, _cargar_terminos(db), proveedor_ml=None)
