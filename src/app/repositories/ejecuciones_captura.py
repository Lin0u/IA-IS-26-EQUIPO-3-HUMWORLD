"""
Persistencia del historial de capturas (HU-RSS-011).
"""
from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.ejecucion_captura import EjecucionCaptura

# Se conservan las últimas ejecuciones; con el cron cada pocos minutos, 500
# filas cubren varios días. TODO(equipo): ratificar.
MAXIMO_CONSERVADAS = 500


class EjecucionCapturaRepository:
    def registrar(self, db: Session, ejecucion: EjecucionCaptura) -> EjecucionCaptura:
        """Guarda la ejecución y borra las que exceden MAXIMO_CONSERVADAS."""
        try:
            db.add(ejecucion)
            db.flush()
            corte = db.execute(
                select(EjecucionCaptura.id)
                .order_by(EjecucionCaptura.id.desc())
                .offset(MAXIMO_CONSERVADAS)
                .limit(1)
            ).scalar_one_or_none()
            if corte is not None:
                db.execute(delete(EjecucionCaptura).where(EjecucionCaptura.id <= corte))
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise
        return ejecucion

    def listar_recientes(
        self, db: Session, limite: int, origen: str | None = None
    ) -> list[EjecucionCaptura]:
        consulta = select(EjecucionCaptura)
        if origen is not None:
            consulta = consulta.where(EjecucionCaptura.origen == origen)
        return list(
            db.execute(
                consulta.order_by(EjecucionCaptura.fecha_inicio.desc(), EjecucionCaptura.id.desc()).limit(limite)
            ).scalars().all()
        )
