"""
Pruebas de GET /api/v1/news y GET /api/v1/news/{id} (HU-DASH-002-v2).
SQLite en memoria; sin red.
"""
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.canal import CanalNoticias
from app.models.fuente import FuenteRSS
from app.models.coincidencia_termino import CoincidenciaTermino
from app.models.noticia import Noticia
from app.models.termino_diccionario import TerminoDiccionario


@pytest.fixture()
def db():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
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


_n = [0]


def _fuente(db, nombre, continente, pais=None):
    canal = CanalNoticias(nombre=nombre, continente=continente, pais=pais)
    db.add(canal)
    db.flush()
    _n[0] += 1
    fuente = FuenteRSS(canal_id=canal.id, url=f"https://{_n[0]}.example.test", categoria_iptc="11000000")
    db.add(fuente)
    db.commit()
    return fuente


def _noticia(db, fuente, titulo, humor, dia, publicada=None, metodo="diccionario"):
    _n[0] += 1
    noticia = Noticia(
        fuente_rss_id=fuente.id,
        identificador_item_rss=f"n{_n[0]}",
        titulo=titulo,
        contenido=f"Texto de {titulo}",
        enlace_original=f"https://example.test/{_n[0]}",
        fecha_publicacion=publicada,
        fecha_registro=datetime(2026, 10, dia, 12),
        categoria_iptc="11000000",
        valor_humor=humor,
        metodo_calculo=metodo if humor is not None else None,
    )
    db.add(noticia)
    db.commit()
    return noticia


@pytest.fixture()
def datos(db):
    rnz = _fuente(db, "RNZ", "Oceanía", "Nueva Zelanda")
    elmundo = _fuente(db, "El Mundo", "Europa", "España")
    _noticia(db, rnz, "A", 7.5, 17)
    _noticia(db, elmundo, "B", -7.2, 18)
    _noticia(db, elmundo, "C", -6.8, 19)
    _noticia(db, rnz, "D", 3.9, 19)
    _noticia(db, rnz, "Sin humor", None, 19)
    _noticia(db, rnz, "Neutra", 0.0, 16)


def _titulos(respuesta):
    return [n["titulo"] for n in respuesta.json()["items"]]


def test_orden_por_influencia(client, datos):
    r = client.get("/api/v1/news?orden=influencia")
    assert _titulos(r) == ["A", "B", "C", "D", "Neutra"]


def test_orden_por_fecha_por_defecto(client, datos):
    # 19: C y D (D tiene id mayor) · 18: B · 17: A · 16: Neutra
    assert _titulos(client.get("/api/v1/news")) == ["D", "C", "B", "A", "Neutra"]


def test_noticias_sin_humor_no_aparecen(client, datos):
    cuerpo = client.get("/api/v1/news").json()
    assert "Sin humor" not in [n["titulo"] for n in cuerpo["items"]]
    assert cuerpo["total"] == 5


def test_filtro_positivas_y_negativas_excluye_neutras(client, datos):
    assert _titulos(client.get("/api/v1/news?orden=influencia&signo=positivas")) == ["A", "D"]
    assert _titulos(client.get("/api/v1/news?orden=influencia&signo=negativas")) == ["B", "C"]


def test_filtro_por_metodo_de_calculo(client, db, datos):
    # HU-DASH-002-v4: las del modelo tienen valores chicos y en "influencia"
    # quedan al final; el filtro permite verlas directamente.
    elmundo = db.query(FuenteRSS).first()
    _noticia(db, elmundo, "Modelo", 1.2, 15, metodo="ml")
    assert _titulos(client.get("/api/v1/news?orden=influencia&metodo=ml")) == ["Modelo"]
    assert "Modelo" not in _titulos(client.get("/api/v1/news?metodo=diccionario"))
    assert client.get("/api/v1/news?metodo=todos").json()["total"] == 6
    cuerpo = client.get("/api/v1/news?metodo=ml").json()
    assert cuerpo["items"][0]["metodo_calculo"] == "ml"


def test_filtros_por_continente_pais_y_fecha(client, datos):
    assert set(_titulos(client.get("/api/v1/news?continente=Europa"))) == {"B", "C"}
    assert set(_titulos(client.get("/api/v1/news?pais=nueva zelanda"))) == {"A", "D", "Neutra"}
    assert set(_titulos(client.get("/api/v1/news?fecha=2026-10-19"))) == {"C", "D"}


def test_fecha_de_publicacion_tiene_prioridad(client, db):
    fuente = _fuente(db, "NPR", "América")
    _noticia(db, fuente, "Publicada antes", 2.0, 19, publicada=datetime(2026, 10, 15, 8))
    assert _titulos(client.get("/api/v1/news?fecha=2026-10-15")) == ["Publicada antes"]
    assert _titulos(client.get("/api/v1/news?fecha=2026-10-19")) == []


def test_paginacion_estable(client, datos):
    p1 = client.get("/api/v1/news?orden=influencia&tamanio_pagina=2&pagina=1").json()
    p2 = client.get("/api/v1/news?orden=influencia&tamanio_pagina=2&pagina=2").json()
    p3 = client.get("/api/v1/news?orden=influencia&tamanio_pagina=2&pagina=3").json()
    vistos = [n["titulo"] for p in (p1, p2, p3) for n in p["items"]]
    assert vistos == ["A", "B", "C", "D", "Neutra"]
    assert (p1["pagina"], p1["tamanio_pagina"], p1["total"]) == (1, 2, 5)


def test_datos_de_cada_noticia(client, datos):
    item = client.get("/api/v1/news?orden=influencia").json()["items"][0]
    assert item["canal"] == "RNZ"
    assert item["continente"] == "Oceanía"
    assert item["pais"] == "Nueva Zelanda"
    assert item["categoria_iptc"] == "11000000"
    assert item["enlace_original"].startswith("https://example.test/")
    assert "contenido" not in item


def test_filtro_sin_resultados(client, datos):
    cuerpo = client.get("/api/v1/news?continente=África").json()
    assert (cuerpo["items"], cuerpo["total"]) == ([], 0)


@pytest.mark.parametrize(
    "consulta",
    ["orden=azar", "signo=neutras", "metodo=gemini", "continente=Antártida", "tamanio_pagina=51", "pagina=0", "fecha=ayer"],
)
def test_parametros_invalidos_responden_400(client, consulta):
    assert client.get(f"/api/v1/news?{consulta}").status_code == 400


def test_detalle(client, db):
    noticia = _noticia(db, _fuente(db, "Dawn", "Asia", "Pakistán"), "Detalle", -2.0, 19)
    cuerpo = client.get(f"/api/v1/news/{noticia.id}").json()
    assert cuerpo["titulo"] == "Detalle"
    assert cuerpo["contenido"] == "Texto de Detalle"
    assert cuerpo["canal"] == "Dawn"
    assert cuerpo["terminos"] == []


def test_detalle_explica_el_humor_con_sus_terminos(client, db):
    """HU-DASH-002-v3: el detalle devuelve las palabras que explican el valor."""
    noticia = _noticia(db, _fuente(db, "NPR", "América", "Estados Unidos"), "Crisis y guerra", -5.0, 19)
    otra = _noticia(db, _fuente(db, "ABC", "Oceanía", "Australia"), "Paz", 4.0, 19)
    terminos = [
        TerminoDiccionario(palabra="war", idioma="en", valor=-4),
        TerminoDiccionario(palabra="crisis", idioma="en", valor=-6),
        TerminoDiccionario(palabra="peace", idioma="en", valor=4),
    ]
    db.add_all(terminos)
    db.flush()
    db.add_all([
        CoincidenciaTermino(noticia_id=noticia.id, termino_id=terminos[0].id),
        CoincidenciaTermino(noticia_id=noticia.id, termino_id=terminos[1].id),
        CoincidenciaTermino(noticia_id=otra.id, termino_id=terminos[2].id),
    ])
    db.commit()

    cuerpo = client.get(f"/api/v1/news/{noticia.id}").json()

    assert cuerpo["terminos"] == [
        {"palabra": "crisis", "idioma": "en", "valor": -6},
        {"palabra": "war", "idioma": "en", "valor": -4},
    ]
    promedio = sum(t["valor"] for t in cuerpo["terminos"]) / len(cuerpo["terminos"])
    assert promedio == cuerpo["valor_humor"]


def test_detalle_inexistente_responde_404(client):
    respuesta = client.get("/api/v1/news/999")
    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "NOTICIA_NO_ENCONTRADA"


# HU-ADMIN-005: DELETE /news/{id}
def test_eliminar_noticia_y_sus_coincidencias(client, db):
    noticia = _noticia(db, _fuente(db, "Dawn", "Asia", "Pakistán"), "Borrar", -2.0, 19)
    otra = _noticia(db, _fuente(db, "RNZ", "Oceanía"), "Queda", 1.0, 19)
    termino = TerminoDiccionario(palabra="crisis", idioma="en", valor=-6)
    db.add(termino)
    db.flush()
    db.add_all(
        [
            CoincidenciaTermino(noticia_id=noticia.id, termino_id=termino.id),
            CoincidenciaTermino(noticia_id=otra.id, termino_id=termino.id),
        ]
    )
    db.commit()
    id_borrada = noticia.id

    respuesta = client.delete(f"/api/v1/news/{id_borrada}")

    assert respuesta.status_code == 204
    assert respuesta.content == b""
    assert client.get(f"/api/v1/news/{id_borrada}").status_code == 404
    assert client.get(f"/api/v1/news/{otra.id}").status_code == 200
    assert [c.noticia_id for c in db.query(CoincidenciaTermino).all()] == [otra.id]


def test_eliminar_noticia_inexistente_responde_404(client, db):
    respuesta = client.delete("/api/v1/news/999999")
    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "NOTICIA_NO_ENCONTRADA"


def test_eliminar_noticia_con_id_invalido_responde_400(client):
    assert client.delete("/api/v1/news/0").status_code == 400

