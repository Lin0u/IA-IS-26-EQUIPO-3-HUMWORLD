"""
Modelo ORM: EjecucionCaptura (tabla ejecuciones_captura).

Origina en: HU-RSS-011 (historial de ejecuciones de captura; checklist de
validación, punto 7: "queda evidencia de la ejecución automática"). Cada fila
resume una ejecución del cron (origen "automatica") o una captura pedida desde
el panel o la API (origen "manual", HU-RSS-008). No referencia fuentes ni
noticias: es un registro de auditoría independiente.
"""
from sqlalchemy import Column, DateTime, Integer, String

from app.database import Base

ORIGEN_AUTOMATICA = "automatica"
ORIGEN_MANUAL = "manual"


class EjecucionCaptura(Base):
    __tablename__ = "ejecuciones_captura"

    id = Column(Integer, primary_key=True, index=True)
    origen = Column(String(20), nullable=False)
    fecha_inicio = Column(DateTime, nullable=False, index=True)
    fecha_fin = Column(DateTime, nullable=False)
    fuentes_consultadas = Column(Integer, nullable=False)
    fuentes_con_error = Column(Integer, nullable=False)
    noticias_nuevas = Column(Integer, nullable=False)
