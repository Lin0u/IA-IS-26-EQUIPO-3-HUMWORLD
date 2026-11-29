"""
Esquemas Pydantic para el disparo de capturas manuales.

Origina en: HU-RSS-008.
Coherente 1:1 con `contrato-canales-fuentes-rss.openapi.yaml`, componente
`ResultadoCaptura`.
"""
import enum
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class EstadoResultadoCaptura(str, enum.Enum):
    EXITOSA = "exitosa"
    FALLIDA_TRANSITORIA = "fallida_transitoria"
    FALLIDA_CIRCUITO_ABIERTO = "fallida_circuito_abierto"


class ResultadoCaptura(BaseModel):
    fuente_id: int
    estado: EstadoResultadoCaptura
    noticias_nuevas: int
    mensaje: Optional[str] = None


class SolicitudCapturaMultiple(BaseModel):
    fuente_ids: List[int] = Field(..., min_length=1)


class OrigenCaptura(str, enum.Enum):
    """HU-RSS-011: quién disparó la ejecución."""

    AUTOMATICA = "automatica"
    MANUAL = "manual"


class EjecucionCapturaRespuesta(BaseModel):
    """Resumen de una ejecución de captura (HU-RSS-011)."""

    id: int
    origen: OrigenCaptura
    fecha_inicio: datetime
    fecha_fin: datetime
    fuentes_consultadas: int
    fuentes_con_error: int
    noticias_nuevas: int

    model_config = {"from_attributes": True}
