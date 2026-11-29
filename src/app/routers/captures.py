"""Router para la captura manual de una o varias `FuenteRSS` (HU-RSS-008) y el
historial de ejecuciones de captura (HU-RSS-011)."""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import FuenteRSSInactiveError, FuenteRSSNotFoundError
from app.schemas.common import Error
from app.schemas.captura import (
    EjecucionCapturaRespuesta,
    OrigenCaptura,
    ResultadoCaptura,
    SolicitudCapturaMultiple,
)
from app.services.ejecucion_captura_service import listar_ejecuciones
from app.services.captura_service import (
    ejecutar_captura_manual_fuente,
    ejecutar_captura_manual_multiple,
)

router = APIRouter(tags=["captures"])


@router.post(
    "/sources/{fuente_id}/captures",
    response_model=ResultadoCaptura,
    status_code=201,
    responses={
        404: {"model": Error, "description": "La FuenteRSS indicada no existe."},
        409: {"model": Error, "description": "La FuenteRSS indicada está inactiva."},
    },
)
async def disparar_captura_fuente(fuente_id: int, db: Session = Depends(get_db)):
    """Ejecuta síncronamente una captura manual de una FuenteRSS activa."""
    try:
        return await ejecutar_captura_manual_fuente(fuente_id, db)
    except FuenteRSSNotFoundError:
        error = Error(
            codigo="FUENTE_RSS_NO_ENCONTRADA",
            mensaje="La fuente RSS indicada no existe.",
        )
        return JSONResponse(status_code=404, content=error.model_dump())
    except FuenteRSSInactiveError:
        error = Error(
            codigo="FUENTE_RSS_INACTIVA",
            mensaje="La fuente RSS indicada está inactiva.",
        )
        return JSONResponse(status_code=409, content=error.model_dump())


@router.post("/captures", response_model=list[ResultadoCaptura], status_code=201)
async def disparar_captura_multiple(
    payload: SolicitudCapturaMultiple, db: Session = Depends(get_db)
):
    """Ejecuta síncronamente el lote, aislando el resultado por FuenteRSS."""
    return await ejecutar_captura_manual_multiple(payload.fuente_ids, db)


@router.get(
    "/captures",
    response_model=list[EjecucionCapturaRespuesta],
    responses={400: {"model": Error}},
)
def listar_ejecuciones_captura(
    origen: Optional[OrigenCaptura] = Query(default=None, description="automatica o manual; sin valor, ambas."),
    limite: int = Query(default=20, ge=1, le=100, description="Cantidad de ejecuciones, de la más reciente."),
    db: Session = Depends(get_db),
):
    """Historial de ejecuciones de captura, la más reciente primero (HU-RSS-011)."""
    return listar_ejecuciones(db, limite, origen.value if origen else None)
