"""
Pruebas del historial de ejecuciones de captura (HU-RSS-011).
SQLite en memoria; la captura de cada fuente se simula (sin red).
"""
import asyncio
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.canal import CanalNoticias
from app.models.ejecucion_captura import EjecucionCaptura
from app.models.fuente import EstadoCircuitBreaker, FuenteRSS
from app.repositories import ejecuciones_captura
from app.repositories.ejecuciones_captura import EjecucionCapturaRepository
from app.schemas.captura import EstadoResultadoCaptura, ResultadoCaptura
from app.services import captura_service
from app.services.ejecucion_captura_service import registrar_ejecucion


@pytest.fixture()
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, autoflush=False, autocommit=False)()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db):
    def override():
        yield db

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def _fuentes(db, *ids, activo=True):
    db.merge(CanalNoticias(id=1, nombre="Canal", continente="Europa"))
    for fuente_id in ids:
        db.add(
            FuenteRSS(
                id=fuente_id,
                canal_id=1,
                url=f"https://example.test/{fuente_id}",
                categoria_iptc="07000000",
                activo=activo,
                estado_circuit_breaker=EstadoCircuitBreaker.CERRADO,
            )
        )
    db.commit()


@pytest.fixture()
def captura_simulada(monkeypatch):
    """La fuente 2 falla; las demás traen 3 noticias nuevas."""

    async def falsa(fuente_id, db, ahora=None, session_factory=None, forzar=False):
        if fuente_id == 2:
            return ResultadoCaptura(
                fuente_id=fuente_id, estado=EstadoResultadoCaptura.FALLIDA_TRANSITORIA, noticias_nuevas=0
            )
        return ResultadoCaptura(fuente_id=fuente_id, estado=EstadoResultadoCaptura.EXITOSA, noticias_nuevas=3)

    monkeypatch.setattr(captura_service, "ejecutar_captura", falsa)


def test_el_cron_deja_registro_automatico(db, captura_simulada):
    _fuentes(db, 1, 2, 3)

    asyncio.run(captura_service.ejecutar_captura_todas_las_activas(db))

    (ejecucion,) = db.query(EjecucionCaptura).all()
    assert ejecucion.origen == "automatica"
    assert (ejecucion.fuentes_consultadas, ejecucion.fuentes_con_error, ejecucion.noticias_nuevas) == (3, 1, 6)
    assert ejecucion.fecha_fin >= ejecucion.fecha_inicio


def test_el_cron_sin_fuentes_activas_tambien_deja_registro(db, captura_simulada):
    asyncio.run(captura_service.ejecutar_captura_todas_las_activas(db))
    (ejecucion,) = db.query(EjecucionCaptura).all()
    assert (ejecucion.origen, ejecucion.fuentes_consultadas) == ("automatica", 0)


def test_las_capturas_manuales_quedan_como_manual(db, captura_simulada):
    _fuentes(db, 1, 2)

    asyncio.run(captura_service.ejecutar_captura_manual_fuente(1, db))
    asyncio.run(captura_service.ejecutar_captura_manual_multiple([1, 2], db))

    filas = db.query(EjecucionCaptura).order_by(EjecucionCaptura.id).all()
    assert [(f.origen, f.fuentes_consultadas, f.noticias_nuevas) for f in filas] == [
        ("manual", 1, 3),
        ("manual", 2, 3),
    ]


def test_get_captures_lista_de_la_mas_reciente_y_filtra_por_origen(client, db):
    base = datetime(2026, 11, 29, 10, 0)
    for minutos, origen in ((0, "automatica"), (5, "manual"), (10, "automatica")):
        db.add(
            EjecucionCaptura(
                origen=origen,
                fecha_inicio=base + timedelta(minutes=minutos),
                fecha_fin=base + timedelta(minutes=minutos, seconds=20),
                fuentes_consultadas=4,
                fuentes_con_error=0,
                noticias_nuevas=minutos,
            )
        )
    db.commit()

    todas = client.get("/api/v1/captures").json()
    assert [e["noticias_nuevas"] for e in todas] == [10, 5, 0]
    assert set(todas[0]) == {
        "id",
        "origen",
        "fecha_inicio",
        "fecha_fin",
        "fuentes_consultadas",
        "fuentes_con_error",
        "noticias_nuevas",
    }
    automaticas = client.get("/api/v1/captures?origen=automatica&limite=1").json()
    assert [(e["origen"], e["noticias_nuevas"]) for e in automaticas] == [("automatica", 10)]


@pytest.mark.parametrize("consulta", ["origen=cron", "limite=0", "limite=101"])
def test_get_captures_valida_parametros(client, consulta):
    assert client.get(f"/api/v1/captures?{consulta}").status_code == 400


def test_conserva_solo_las_ultimas_ejecuciones(db, monkeypatch):
    monkeypatch.setattr(ejecuciones_captura, "MAXIMO_CONSERVADAS", 3)
    inicio = datetime(2026, 11, 29, 10, 0)
    for _ in range(5):
        registrar_ejecucion(db, "automatica", inicio, [])
    assert [e.id for e in db.query(EjecucionCaptura).order_by(EjecucionCaptura.id).all()] == [3, 4, 5]


def test_un_fallo_al_registrar_no_interrumpe_la_captura(db, monkeypatch):
    def falla(*_args, **_kwargs):
        raise SQLAlchemyError("sin conexión")

    monkeypatch.setattr(EjecucionCapturaRepository, "registrar", falla)
    assert registrar_ejecucion(db, "manual", datetime(2026, 11, 29), []) is None
