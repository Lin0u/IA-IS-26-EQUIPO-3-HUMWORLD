"""
Historial de ejecuciones de captura (HU-RSS-011).

Registra un resumen por ejecución: la del cron (origen "automatica", HU-RSS-006-v2)
y la pedida desde el panel o la API (origen "manual", HU-RSS-008). Un fallo al
registrar nunca interrumpe la captura: solo se informa en el log.
"""
import logging
from datetime import datetime, timezone

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.ejecucion_captura import EjecucionCaptura
from app.repositories.ejecuciones_captura import EjecucionCapturaRepository
from app.schemas.captura import EstadoResultadoCaptura, ResultadoCaptura

logger = logging.getLogger(__name__)


def ahora_utc() -> datetime:
    """Hora UTC sin zona, como el resto de fechas persistidas (fecha_registro)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def registrar_ejecucion(
    db: Session,
    origen: str,
    fecha_inicio: datetime,
    resultados: list[ResultadoCaptura],
    fecha_fin: datetime | None = None,
) -> EjecucionCaptura | None:
    ejecucion = EjecucionCaptura(
        origen=origen,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin or ahora_utc(),
        fuentes_consultadas=len(resultados),
        fuentes_con_error=sum(1 for r in resultados if r.estado != EstadoResultadoCaptura.EXITOSA),
        noticias_nuevas=sum(r.noticias_nuevas for r in resultados),
    )
    try:
        registrada = EjecucionCapturaRepository().registrar(db, ejecucion)
    except SQLAlchemyError:
        logger.exception("No se pudo registrar la ejecución de captura (%s)", origen)
        return None
    logger.info(
        "Captura %s: %s fuentes, %s con error, %s noticias nuevas",
        origen,
        ejecucion.fuentes_consultadas,
        ejecucion.fuentes_con_error,
        ejecucion.noticias_nuevas,
    )
    return registrada


def listar_ejecuciones(db: Session, limite: int, origen: str | None = None) -> list[EjecucionCaptura]:
    return EjecucionCapturaRepository().listar_recientes(db, limite, origen)
