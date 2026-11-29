"""
Pruebas de la carga inicial del diccionario (PDF §4.2.2, HU-SENT-001).
SQLite en memoria; sin red.
"""
import csv
from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401 - registra todas las tablas (configuracion incluida)
from app.database import Base
from app.models.canal import CanalNoticias
from app.models.fuente import FuenteRSS
from app.models.noticia import Noticia
from app.models.termino_diccionario import TerminoDiccionario
from app.services.seed_diccionario_service import cargar_diccionario, leer_csv
from app.services.sentimiento_service import procesar_noticias, procesar_pendientes
from scripts import seed_diccionario


@pytest.fixture()
def session_factory():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(bind=engine)
    yield sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db(session_factory):
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def _contar(db) -> int:
    return db.execute(select(func.count()).select_from(TerminoDiccionario)).scalar_one()


FILAS = [
    {"palabra": "war", "idioma": "en", "valor": -4},
    {"palabra": "peace", "idioma": "en", "valor": 4},
    {"palabra": "guerra", "idioma": "es", "valor": -4},
]


def test_dataset_real_es_valido():
    filas = leer_csv(seed_diccionario.RUTA_DATASET)
    claves = [(f["palabra"], f["idioma"]) for f in filas]
    assert len(claves) == len(set(claves))
    assert {f["idioma"] for f in filas} == {"es", "en"}
    assert all(-10 <= f["valor"] <= 10 and f["valor"] != 0 for f in filas)
    assert all(f["valor"] % 2 == 0 for f in filas)  # AFINN (-5..+5) × 2
    assert sum(f["idioma"] == "es" for f in filas) >= 400
    assert sum(f["idioma"] == "en" for f in filas) >= 3000


def test_carga_en_diccionario_vacio(db):
    resultado = cargar_diccionario(db, FILAS)
    assert (resultado.creados, resultado.omitidos) == (3, 0)
    assert _contar(db) == 3


def test_ejecucion_repetida_no_duplica(db):
    cargar_diccionario(db, FILAS)
    resultado = cargar_diccionario(db, FILAS)
    assert (resultado.creados, resultado.omitidos) == (0, 3)
    assert _contar(db) == 3


def test_no_sobrescribe_un_termino_ajustado_a_mano(db):
    db.add(TerminoDiccionario(palabra="war", idioma="en", valor=-10))
    db.commit()

    resultado = cargar_diccionario(db, FILAS)

    assert (resultado.creados, resultado.omitidos) == (2, 1)
    valor = db.scalars(
        select(TerminoDiccionario.valor).where(TerminoDiccionario.palabra == "war")
    ).one()
    assert valor == -10


def test_fila_invalida_no_crea_nada(db):
    filas = FILAS + [{"palabra": "terrible", "idioma": "en", "valor": 12}]
    with pytest.raises(ValueError):
        cargar_diccionario(db, filas)
    assert _contar(db) == 0


def test_filas_repetidas_en_el_dataset_se_crean_una_vez(db):
    resultado = cargar_diccionario(db, FILAS + FILAS[:1])
    assert (resultado.creados, resultado.omitidos) == (3, 1)


def test_la_carga_marca_noticias_para_recalculo(db):
    canal = CanalNoticias(nombre="Canal", continente="Europa")
    db.add(canal)
    db.flush()
    fuente = FuenteRSS(canal_id=canal.id, url="https://f.example.test/rss", categoria_iptc="11000000")
    db.add(fuente)
    db.flush()
    noticia = Noticia(
        fuente_rss_id=fuente.id,
        identificador_item_rss="n1",
        titulo="War ends with peace",
        enlace_original="https://example.test/1",
        fecha_registro=datetime.now(timezone.utc),
    )
    db.add(noticia)
    db.commit()
    procesar_noticias(db, [noticia])
    assert noticia.valor_humor is None

    cargar_diccionario(db, FILAS)
    procesar_pendientes(db)

    assert (noticia.valor_humor, noticia.cantidad_terminos_evaluados) == (0.0, 2)


def test_leer_csv_rechaza_valor_no_entero(tmp_path):
    ruta = tmp_path / "malo.csv"
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["palabra", "idioma", "valor", "origen"])
        escritor.writerow(["war", "en", "muy malo", "x"])
    with pytest.raises(ValueError):
        leer_csv(ruta)


def test_script_carga_el_dataset_real_y_es_idempotente(session_factory, capsys):
    assert seed_diccionario.main(session_factory=session_factory) == 0
    salida = capsys.readouterr().out
    assert "términos creados, 0 ya existían" in salida

    assert seed_diccionario.main(session_factory=session_factory) == 0
    assert " 0 términos creados" in capsys.readouterr().out


def test_script_con_error_termina_con_1(session_factory, tmp_path, capsys):
    ruta = tmp_path / "malo.csv"
    ruta.write_text("palabra,idioma,valor,origen\nwar,fr,-4,x\n", encoding="utf-8")
    assert seed_diccionario.main(ruta, session_factory) == 1
    assert "cancelada" in capsys.readouterr().err


RUTA_LEXICO = seed_diccionario.RUTA_DATASET.parent / "lexico_noticias_propuesto.csv"


def _clave(palabra, idioma):
    from app.services.sentimiento_service import _normalizar

    return (_normalizar(palabra), idioma)


def test_lexico_de_noticias_es_valido_y_no_repite_el_diccionario_base():
    # docs/Backlog/Dataset-lexico-noticias.md: léxico propuesto, pendiente de
    # revisión del equipo. Solo agrega términos nuevos, con valores pares
    # (misma escala que AFINN × 2) y distintos de cero.
    lexico = leer_csv(RUTA_LEXICO)
    base = {_clave(f["palabra"], f["idioma"]) for f in leer_csv(seed_diccionario.RUTA_DATASET)}
    claves = [_clave(f["palabra"], f["idioma"]) for f in lexico]
    assert 200 <= len(lexico) <= 350
    assert len(claves) == len(set(claves))
    assert not set(claves) & base
    assert {f["idioma"] for f in lexico} == {"es", "en"}
    assert all(-10 <= f["valor"] <= 10 and f["valor"] != 0 and f["valor"] % 2 == 0 for f in lexico)


def test_lexico_de_noticias_sus_frases_no_repiten_palabras_del_diccionario():
    # Una frase cuyas palabras ya son términos contaría dos veces lo mismo.
    todos = leer_csv(seed_diccionario.RUTA_DATASET) + leer_csv(RUTA_LEXICO)
    sueltas = {_clave(f["palabra"], f["idioma"]) for f in todos if " " not in f["palabra"].strip()}
    for fila in leer_csv(RUTA_LEXICO):
        if " " in fila["palabra"]:
            palabras = _clave(fila["palabra"], fila["idioma"])[0].split()
            assert not any((p, fila["idioma"]) in sueltas for p in palabras), fila["palabra"]


def test_el_script_carga_un_csv_indicado_por_ruta(session_factory):
    assert seed_diccionario.main(RUTA_LEXICO, session_factory) == 0
    db = session_factory()
    try:
        assert _contar(db) == len(leer_csv(RUTA_LEXICO))
    finally:
        db.close()


RUTA_CANDIDATAS = seed_diccionario.RUTA_DATASET.parent / "lexico_candidatas_2026-11-29.csv"

# Criterio 7 de Dataset-lexico-noticias.md: nunca etiquetas de actores o ideologías.
ETIQUETAS_PROHIBIDAS = {
    "izquierda", "derecha", "ultraderecha", "progresista", "conservador", "conservadora", "liberal",
    "socialista", "comunista", "democrata", "republicano", "populista", "nacionalista",
    "democrat", "republican", "liberal", "conservative", "socialist", "communist", "populist",
}


def test_segunda_ampliacion_es_valida_y_no_repite_terminos():
    # Dataset-lexico-noticias.md v1.3, sección 7.
    nuevas = leer_csv(RUTA_CANDIDATAS)
    previas = leer_csv(seed_diccionario.RUTA_DATASET) + leer_csv(RUTA_LEXICO)
    existentes = {_clave(f["palabra"], f["idioma"]) for f in previas}
    claves = [_clave(f["palabra"], f["idioma"]) for f in nuevas]
    assert len(nuevas) == 156
    assert len(claves) == len(set(claves))
    assert not set(claves) & existentes
    assert not {c[0] for c in claves} & ETIQUETAS_PROHIBIDAS
    assert all(-10 <= f["valor"] <= 10 and f["valor"] != 0 and f["valor"] % 2 == 0 for f in nuevas)
