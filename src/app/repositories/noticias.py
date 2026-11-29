from datetime import datetime

from sqlalchemy import and_, delete, or_, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.coincidencia_termino import CoincidenciaTermino
from app.models.fuente import FuenteRSS
from app.models.noticia import Noticia


class NoticiaRepository:
    def buscar_por_identificador(
        self, db: Session, identificador_item_rss: str
    ) -> Noticia | None:
        return db.execute(
            select(Noticia).where(
                Noticia.identificador_item_rss == identificador_item_rss
            )
        ).scalar_one_or_none()

    def identificadores_existentes_en_canal(
        self, db: Session, canal_id: int, identificadores: list[str]
    ) -> set[str]:
        """Identificadores del lote que ya existen en CUALQUIER fuente del canal.

        HU-RSS-006-v2 (decisión PO 2026-11-17): la deduplicación es por canal, no
        por fuente ni global. En UNA sola consulta (R6) se obtiene, de entre los
        identificadores del lote, cuáles ya tiene alguna fuente del mismo canal,
        uniendo noticias con fuentes_rss por canal_id. El servicio los filtra
        antes de insertar (R3 + dedup por canal).
        """
        if not identificadores:
            return set()
        filas = db.execute(
            select(Noticia.identificador_item_rss)
            .join(FuenteRSS, Noticia.fuente_rss_id == FuenteRSS.id)
            .where(
                FuenteRSS.canal_id == canal_id,
                Noticia.identificador_item_rss.in_(identificadores),
            )
        ).scalars().all()
        return set(filas)

    def insertar(
        self,
        db: Session,
        noticia: Noticia,
    ) -> Noticia:
        db.add(noticia)
        try:
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise
        db.refresh(noticia)
        return noticia

    def insertar_lote(self, db: Session, noticias: list[Noticia]) -> None:
        if not noticias:
            return
        db.add_all(noticias)
        try:
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise

    def listar_pendientes_humor(self, db: Session, limite: int) -> list[Noticia]:
        """Noticias sin procesar por el cálculo de humor (HU-SENT-002-v2, barrido).

        La marca es metodo_calculo IS NULL y no valor_humor IS NULL: una noticia
        sin términos evaluables también queda con valor_humor NULL y no debe
        reprocesarse en cada barrido.
        """
        return list(
            db.execute(
                select(Noticia)
                .where(Noticia.metodo_calculo.is_(None))
                .order_by(Noticia.id)
                .limit(limite)
            ).scalars().all()
        )

    def guardar_resultado_humor(
        self,
        db: Session,
        noticia: Noticia,
        valor_humor: float | None,
        metodo_calculo: str,
        cantidad_terminos_evaluados: int,
        terminos_ids: tuple[int, ...] = (),
        polarizacion_terminos: float | None = None,
        modelo_sentimiento_id: int | None = None,
        motivo_exclusion: str | None = None,
    ) -> None:
        """Persiste el resultado y sus coincidencias en una transacción propia.

        HU-SENT-002-v3 (resultado) y HU-SENT-008 (coincidencias): las
        coincidencias anteriores de la noticia se reemplazan, de modo que un
        reproceso nunca las duplica.
        """
        noticia.valor_humor = valor_humor
        noticia.metodo_calculo = metodo_calculo
        noticia.cantidad_terminos_evaluados = cantidad_terminos_evaluados
        noticia.polarizacion_terminos = polarizacion_terminos
        noticia.modelo_sentimiento_id = modelo_sentimiento_id
        noticia.motivo_exclusion = motivo_exclusion
        noticia.coincidencias = [
            CoincidenciaTermino(termino_id=termino_id) for termino_id in sorted(set(terminos_ids))
        ]
        try:
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise

    def marcar_para_recalculo(self, db: Session, *metodos_calculo: str) -> int:
        """Vuelve pendientes las noticias calculadas con esos métodos.

        Solo borra metodo_calculo: valor_humor se conserva hasta que el
        barrido lo recalcule, para que los dashboards nunca queden vacíos.
        """
        try:
            resultado = db.execute(
                update(Noticia)
                .where(Noticia.metodo_calculo.in_(metodos_calculo))
                .values(metodo_calculo=None)
                .execution_options(synchronize_session=False)
            )
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise
        return resultado.rowcount

    def marcar_para_recalculo_por_modelo(self, db: Session) -> int:
        """HU-SENT-006-v3: vuelve pendientes las noticias que decide el modelo de ML.

        Son las calculadas con ML y las que el diccionario dejó sin humor por
        falta de términos (sin términos o bajo el mínimo): con un modelo nuevo,
        unas cambian de valor y las otras pueden recibir uno (HU-SENT-002-v5).
        Las excluidas por la lista (HU-SENT-009) no se tocan. Igual que
        marcar_para_recalculo, conserva valor_humor hasta el recálculo.
        """
        sin_humor_por_terminos = and_(
            Noticia.metodo_calculo == "diccionario",
            Noticia.valor_humor.is_(None),
            or_(Noticia.motivo_exclusion.is_(None), Noticia.motivo_exclusion == "minimo_terminos"),
        )
        try:
            resultado = db.execute(
                update(Noticia)
                .where(or_(Noticia.metodo_calculo == "ml", sin_humor_por_terminos))
                .values(metodo_calculo=None)
                .execution_options(synchronize_session=False)
            )
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise
        return resultado.rowcount

    def eliminar_donde(self, db: Session, *condiciones, cambios_extra=None) -> int:
        """Borra las noticias que cumplen las condiciones y sus coincidencias.

        Borrado común del purgado (HU-ADMIN-002/003), de una noticia
        (HU-ADMIN-005) y de las noticias de una fuente eliminada (HU-RSS-005-v2).
        Primero borra las coincidencias (HU-SENT-008, composición) y luego las
        noticias, en una sola transacción. El borrado explícito de
        noticia_termino no depende de que el motor aplique ON DELETE CASCADE
        (SQLite no lo hace sin PRAGMA foreign_keys). `cambios_extra` permite
        sumar otro cambio a la misma transacción (por ejemplo, desactivar la
        fuente). Devuelve cuántas noticias se borraron.
        """
        ids = select(Noticia.id).where(*condiciones)
        try:
            db.execute(
                delete(CoincidenciaTermino)
                .where(CoincidenciaTermino.noticia_id.in_(ids))
                .execution_options(synchronize_session=False)
            )
            resultado = db.execute(
                delete(Noticia).where(*condiciones).execution_options(synchronize_session=False)
            )
            if cambios_extra is not None:
                cambios_extra()
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise
        db.expire_all()
        return resultado.rowcount

    def eliminar_por_id(self, db: Session, noticia_id: int) -> bool:
        """HU-ADMIN-005: borra una noticia; False si no existe."""
        return self.eliminar_donde(db, Noticia.id == noticia_id) > 0

    def eliminar_registradas_antes_de(self, db: Session, limite: datetime) -> int:
        """Purgado (HU-ADMIN-002/003): borra las noticias con fecha_registro < limite."""
        return self.eliminar_donde(db, Noticia.fecha_registro < limite)
