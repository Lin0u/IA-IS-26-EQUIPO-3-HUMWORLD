"""
Pruebas del modelo de ML de humor (HU-SENT-006-v2) y de su uso en el cálculo
híbrido (HU-SENT-002-v4). ADR-007: TF-IDF + Ridge locales.

Desde ADR-007 no hay servicios externos: se entrena un modelo real y pequeño
con un dataset de fixture determinista. SQLite en memoria y archivos .joblib en
un directorio temporal.
"""
from datetime import datetime

import joblib
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.database import Base, get_db
from app.main import app
from app.models.canal import CanalNoticias
from app.models.fuente import FuenteRSS
from app.models.modelo_sentimiento import ModeloSentimiento
from app.models.noticia import Noticia
from app.models.termino_diccionario import TerminoDiccionario
from app.repositories.modelos_sentimiento import ModeloSentimientoRepository
from app.services import modelo_ml_service
from app.services.modelo_ml_service import (
    DatosInsuficientesError,
    ProveedorRegresor,
    construir_pipeline,
    entrenar_modelo,
    preparar_texto,
    proveedor_activo,
)
from app.services.sentimiento_service import METODO_DICCIONARIO, METODO_ML, procesar_noticias

AHORA = datetime(2026, 11, 17, 12, 0, 0)

# Vocabulario de fixture: cada palabra empuja el humor en una dirección fija.
NEGATIVAS = ["guerra", "ataque", "muertos", "crisis", "derrumbe"]
POSITIVAS = ["acuerdo", "paz", "rescate", "victoria", "celebra"]
NEUTRAS = ["gobierno", "ciudad", "informe", "lunes", "pais"]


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


@pytest.fixture(autouse=True)
def configuracion_ml(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "ml_directorio_modelos", str(tmp_path / "modelos"))
    monkeypatch.setattr(settings, "ml_umbral_entrenamiento", 10)
    modelo_ml_service.invalidar_cache()
    yield
    modelo_ml_service.invalidar_cache()


@pytest.fixture()
def fuente(db):
    canal = CanalNoticias(nombre="Canal ML", continente="Europa")
    db.add(canal)
    db.flush()
    fuente = FuenteRSS(canal_id=canal.id, url="https://ml.example.test", categoria_iptc="11000000")
    db.add(fuente)
    db.commit()
    return fuente


_n = [0]


def _noticia(db, fuente, titulo, valor=None, metodo=METODO_DICCIONARIO, contenido=None):
    _n[0] += 1
    noticia = Noticia(
        fuente_rss_id=fuente.id,
        identificador_item_rss=f"ml-{_n[0]}",
        titulo=titulo,
        contenido=contenido,
        enlace_original=f"https://ml.example.test/{_n[0]}",
        fecha_registro=AHORA,
        valor_humor=valor,
        metodo_calculo=metodo,
    )
    db.add(noticia)
    db.commit()
    return noticia


def _datos(db, fuente, cantidad=60):
    """Noticias negativas (-6), positivas (+6) y neutras (0), con contexto neutro."""
    for i in range(cantidad):
        neutra = NEUTRAS[i % len(NEUTRAS)]
        if i % 3 == 0:
            titulo, valor = f"{NEGATIVAS[i % 5]} en la {neutra}", -6.0
        elif i % 3 == 1:
            titulo, valor = f"{POSITIVAS[i % 5]} en la {neutra}", 6.0
        else:
            titulo, valor = f"{neutra} {NEUTRAS[(i + 1) % 5]} sin novedad", 0.0
        _noticia(db, fuente, titulo, valor=valor, contenido="<p>Texto de la noticia.</p>")


def _modelos(db):
    return db.execute(select(ModeloSentimiento).order_by(ModeloSentimiento.id)).scalars().all()


# --- HU-SENT-006-v2: entrenamiento ------------------------------------------

def test_entrenamiento_exitoso_registra_y_activa_una_version(db, fuente, tmp_path):
    _datos(db, fuente)

    modelo = entrenar_modelo(db, ahora=AHORA)

    assert modelo.activo is True
    assert modelo.version == "20261117T120000000000Z"
    assert modelo.modelo_embeddings_usado == "tfidf-1-2"
    assert modelo.fecha_entrenamiento == AHORA
    assert 0 <= modelo.mae_evaluacion < 3.0  # mejor que adivinar (MAE de la media ≈ 4)
    assert (tmp_path / "modelos" / f"modelo-sentimiento-{modelo.version}.joblib").exists()


def test_el_modelo_aprende_la_direccion_del_humor(db, fuente):
    _datos(db, fuente)
    modelo = entrenar_modelo(db, ahora=AHORA)
    pipeline = joblib.load(modelo.ruta_archivo)

    negativa, positiva = pipeline.predict(["guerra y ataque en la ciudad", "acuerdo de paz en la ciudad"])

    assert negativa < -1.0 < 1.0 < positiva


def test_el_entrenamiento_no_usa_servicios_externos(db, fuente, monkeypatch):
    """Escenario 'Entrenamiento sin conexión a internet ni clave de API'."""
    import socket

    def sin_red(*args, **kwargs):
        raise AssertionError("El entrenamiento intentó conectarse a la red")

    monkeypatch.setattr(socket.socket, "connect", sin_red)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    _datos(db, fuente)

    assert entrenar_modelo(db, ahora=AHORA).activo is True


def test_el_vectorizador_solo_aprende_de_la_particion_de_entrenamiento(db, fuente, monkeypatch):
    """Escenario 'Evaluación sin fuga de vocabulario'."""
    particiones = {}
    dividir = modelo_ml_service.train_test_split

    def espiar(textos, objetivos, **kwargs):
        t_ent, t_val, y_ent, y_val = dividir(textos, objetivos, **kwargs)
        particiones.update(entrenamiento=t_ent, validacion=t_val)
        return t_ent, t_val, y_ent, y_val

    monkeypatch.setattr(modelo_ml_service, "train_test_split", espiar)
    _datos(db, fuente, cantidad=50)

    modelo = entrenar_modelo(db, ahora=AHORA)

    assert (len(particiones["entrenamiento"]), len(particiones["validacion"])) == (40, 10)
    aprendido = joblib.load(modelo.ruta_archivo).named_steps["tfidf"].vocabulary_
    solo_entrenamiento = construir_pipeline().named_steps["tfidf"].fit(particiones["entrenamiento"]).vocabulary_
    assert aprendido == solo_entrenamiento


def test_un_nuevo_entrenamiento_desactiva_la_version_anterior(db, fuente):
    _datos(db, fuente)
    primero = entrenar_modelo(db, ahora=AHORA)
    segundo = entrenar_modelo(db, ahora=datetime(2026, 11, 18))

    estados = {m.id: m.activo for m in _modelos(db)}
    assert estados == {primero.id: False, segundo.id: True}


def test_datos_insuficientes_no_afecta_al_modelo_activo(db, fuente):
    _datos(db, fuente)
    activo = entrenar_modelo(db, ahora=AHORA)
    db.query(Noticia).delete()
    db.commit()
    _datos(db, fuente, cantidad=9)

    with pytest.raises(DatosInsuficientesError) as error:
        entrenar_modelo(db)

    assert (error.value.disponibles, error.value.umbral) == (9, 10)
    assert [(m.id, m.activo) for m in _modelos(db)] == [(activo.id, True)]


def test_solo_entrena_con_noticias_evaluadas_por_diccionario(db, fuente):
    _datos(db, fuente, cantidad=9)
    _noticia(db, fuente, "calculada por ml", valor=3.0, metodo=METODO_ML)
    _noticia(db, fuente, "sin terminos", valor=None)

    with pytest.raises(DatosInsuficientesError):
        entrenar_modelo(db)


def test_fallo_al_registrar_borra_el_archivo_y_no_cambia_el_activo(db, fuente, tmp_path):
    """Escenario 'Fallo al guardar la nueva versión'."""
    _datos(db, fuente)
    activo = entrenar_modelo(db, ahora=AHORA)

    class RepositorioQueFalla(ModeloSentimientoRepository):
        def registrar_como_activo(self, db, modelo):
            raise RuntimeError("fallo de la base")

    with pytest.raises(RuntimeError):
        entrenar_modelo(db, ahora=datetime(2026, 11, 18), repository=RepositorioQueFalla())

    assert [(m.id, m.activo) for m in _modelos(db)] == [(activo.id, True)]
    assert len(list((tmp_path / "modelos").iterdir())) == 1


def test_preparar_texto_quita_html_mayusculas_y_tildes():
    assert preparar_texto("<b>Política</b> &amp; ACCIÓN") == " politica  & accion"


# --- POST /api/v1/trainings ---------------------------------------------------

@pytest.fixture()
def client(db):
    def override():
        yield db

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_post_trainings_201(client, db, fuente):
    _datos(db, fuente)

    respuesta = client.post("/api/v1/trainings")

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert set(cuerpo) == {
        "id", "version", "modelo_embeddings_usado", "mae_evaluacion", "fecha_entrenamiento", "activo",
        "cantidad_noticias", "mae_referencia",
    }
    assert cuerpo["activo"] is True
    assert cuerpo["modelo_embeddings_usado"] == "tfidf-1-2"


def test_post_trainings_409_con_datos_insuficientes(client, db, fuente):
    _datos(db, fuente, cantidad=3)
    respuesta = client.post("/api/v1/trainings")
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "DATOS_INSUFICIENTES"


# --- HU-SENT-002-v4: uso del modelo activo -----------------------------------

def test_sin_modelo_no_hay_proveedor(db):
    assert proveedor_activo(db) is None


def test_proveedor_carga_el_modelo_activo_y_lo_cachea(db, fuente):
    _datos(db, fuente)
    modelo = entrenar_modelo(db, ahora=AHORA)

    proveedor = proveedor_activo(db)

    assert isinstance(proveedor, ProveedorRegresor)
    assert proveedor.modelo_id == modelo.id
    assert proveedor_activo(db) is proveedor


def test_modelo_activo_de_gemini_es_incompatible_y_se_usa_diccionario(db, fuente, tmp_path):
    """Escenario 'Modelo activo incompatible (entrenado con embeddings de Gemini)'."""
    ruta = tmp_path / "viejo.joblib"
    joblib.dump(construir_pipeline(), ruta)
    ModeloSentimientoRepository().registrar_como_activo(
        db,
        ModeloSentimiento(
            version="20261019T120000000000Z",
            ruta_archivo=str(ruta),
            modelo_embeddings_usado="gemini-embedding-001",
            mae_evaluacion=1.0,
            fecha_entrenamiento=AHORA,
        ),
    )

    assert proveedor_activo(db) is None


def test_archivo_del_modelo_ilegible_vuelve_al_diccionario(db, fuente):
    _datos(db, fuente)
    modelo = entrenar_modelo(db, ahora=AHORA)
    with open(modelo.ruta_archivo, "wb") as archivo:
        archivo.write(b"no es un joblib")
    modelo_ml_service.invalidar_cache()

    assert proveedor_activo(db) is None


def test_prediccion_se_limita_a_la_escala_del_diccionario():
    class Pipeline:
        def predict(self, textos):
            return [25.0]

    assert ProveedorRegresor(1, Pipeline()).predecir("texto") == 10.0


def test_noticia_calculada_con_ml_guarda_la_version_del_modelo(db, fuente):
    _datos(db, fuente)
    modelo = entrenar_modelo(db, ahora=AHORA)
    db.add(TerminoDiccionario(palabra="guerra", idioma="es", valor=-8))
    db.commit()
    nueva = _noticia(db, fuente, "guerra en la ciudad", metodo=None)

    # HU-SENT-002-v5: con 1 término y mínimo 2, el modelo completa el hueco.
    settings.sentimiento_minimo_terminos_defecto = 2
    try:
        procesar_noticias(db, [nueva], proveedor_ml=proveedor_activo(db))
    finally:
        settings.sentimiento_minimo_terminos_defecto = 1

    db.refresh(nueva)
    assert nueva.metodo_calculo == METODO_ML
    assert nueva.modelo_sentimiento_id == modelo.id
    assert nueva.valor_humor < -1.0
    assert nueva.polarizacion_terminos == 0.0  # HU-SENT-003: sale del diccionario
    assert len(nueva.coincidencias) == 1  # HU-SENT-008: también en el camino ML


def test_si_la_prediccion_falla_se_usa_el_diccionario(db, fuente):
    db.add(TerminoDiccionario(palabra="guerra", idioma="es", valor=-8))
    db.commit()
    nueva = _noticia(db, fuente, "guerra", metodo=None)

    class PipelineRoto:
        def predict(self, textos):
            raise ValueError("archivo corrupto")

    # Con 1 término alcanza el mínimo (1 en las pruebas): decide el diccionario
    # sin consultar al modelo.
    procesar_noticias(db, [nueva], proveedor_ml=ProveedorRegresor(1, PipelineRoto()))

    db.refresh(nueva)
    assert nueva.metodo_calculo == METODO_DICCIONARIO
    assert nueva.valor_humor == -8.0
    assert nueva.modelo_sentimiento_id is None


# --- HU-SENT-010: tarjeta del modelo activo y prueba con un texto -------------

def test_el_entrenamiento_registra_noticias_usadas_y_mae_de_referencia(db, fuente):
    _datos(db, fuente)

    modelo = entrenar_modelo(db, ahora=AHORA)

    assert modelo.cantidad_noticias == 60
    assert modelo.mae_referencia > modelo.mae_evaluacion  # el modelo mejora la referencia


def test_get_modelo_activo_404_sin_modelo(client):
    respuesta = client.get("/api/v1/trainings/active")
    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "MODELO_NO_ACTIVO"


def test_get_modelo_activo_devuelve_sus_metricas(client, db, fuente):
    _datos(db, fuente)
    entrenar_modelo(db, ahora=AHORA)

    cuerpo = client.get("/api/v1/trainings/active").json()

    assert cuerpo["version"] == "20261117T120000000000Z"
    assert cuerpo["cantidad_noticias"] == 60
    assert cuerpo["mae_referencia"] > cuerpo["mae_evaluacion"]


def test_modelo_antiguo_sin_metricas_se_muestra_con_nulos(client, db, tmp_path):
    ruta = tmp_path / "viejo.joblib"
    joblib.dump(construir_pipeline(), ruta)
    ModeloSentimientoRepository().registrar_como_activo(
        db,
        ModeloSentimiento(
            version="v-antigua",
            ruta_archivo=str(ruta),
            modelo_embeddings_usado="tfidf-1-2",
            mae_evaluacion=1.5,
            fecha_entrenamiento=AHORA,
        ),
    )

    cuerpo = client.get("/api/v1/trainings/active").json()

    assert (cuerpo["cantidad_noticias"], cuerpo["mae_referencia"]) == (None, None)


def test_predecir_un_texto_con_el_modelo_activo(client, db, fuente):
    _datos(db, fuente)
    modelo = entrenar_modelo(db, ahora=AHORA)

    negativa = client.post("/api/v1/trainings/active/predictions", json={"texto": "guerra y ataque en la ciudad"})
    positiva = client.post("/api/v1/trainings/active/predictions", json={"texto": "acuerdo de paz en la ciudad"})

    assert negativa.status_code == positiva.status_code == 200
    assert negativa.json()["valor_humor"] < -1.0 < 1.0 < positiva.json()["valor_humor"]
    assert negativa.json()["modelo_id"] == modelo.id
    assert negativa.json()["version"] == modelo.version
    assert db.execute(select(Noticia)).scalars().all().__len__() == 60  # no persiste nada


def test_predecir_sin_modelo_activo_404(client):
    respuesta = client.post("/api/v1/trainings/active/predictions", json={"texto": "hola"})
    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "MODELO_NO_ACTIVO"


def test_predecir_con_modelo_incompatible_404(client, db, tmp_path):
    ruta = tmp_path / "viejo.joblib"
    joblib.dump(construir_pipeline(), ruta)
    ModeloSentimientoRepository().registrar_como_activo(
        db,
        ModeloSentimiento(
            version="v-gemini",
            ruta_archivo=str(ruta),
            modelo_embeddings_usado="gemini-embedding-001",
            mae_evaluacion=1.0,
            fecha_entrenamiento=AHORA,
        ),
    )

    respuesta = client.post("/api/v1/trainings/active/predictions", json={"texto": "hola"})

    assert respuesta.status_code == 404


@pytest.mark.parametrize("cuerpo", [{"texto": "   "}, {"texto": ""}, {}, {"texto": "x" * 5001}])
def test_predecir_con_texto_invalido_400(client, cuerpo):
    respuesta = client.post("/api/v1/trainings/active/predictions", json=cuerpo)
    assert respuesta.status_code == 400
    assert respuesta.json()["codigo"] == "DATOS_INVALIDOS"


# --- HU-SENT-006-v3: recálculo automático al activar un modelo ---------------

def test_activar_un_modelo_marca_lo_que_decide_el_ml(db, fuente):
    _datos(db, fuente)
    con_ml = _noticia(db, fuente, "calculada por el modelo", valor=1.5, metodo=METODO_ML)
    sin_terminos = _noticia(db, fuente, "sin terminos")
    bajo_minimo = _noticia(db, fuente, "bajo el minimo")
    bajo_minimo.motivo_exclusion = "minimo_terminos"
    excluida = _noticia(db, fuente, "horoscopo de hoy")
    excluida.motivo_exclusion = "palabra_exclusion"
    db.commit()

    entrenar_modelo(db, ahora=AHORA)

    for noticia in (con_ml, sin_terminos, bajo_minimo, excluida):
        db.refresh(noticia)
    assert (con_ml.metodo_calculo, con_ml.valor_humor) == (None, 1.5)  # conserva el valor hasta recalcular
    assert sin_terminos.metodo_calculo is None
    assert bajo_minimo.metodo_calculo is None
    assert excluida.metodo_calculo == METODO_DICCIONARIO
    con_humor = db.execute(
        select(Noticia).where(Noticia.metodo_calculo == METODO_DICCIONARIO, Noticia.valor_humor.is_not(None))
    ).scalars().all()
    assert len(con_humor) == 60  # las de entrenamiento no se tocan


def test_si_falla_el_marcado_el_modelo_igual_queda_activo(db, fuente, monkeypatch):
    _datos(db, fuente)

    def falla(_db):
        raise RuntimeError("sin conexión")

    monkeypatch.setattr(modelo_ml_service, "invalidar_calculos_modelo", falla)
    modelo = entrenar_modelo(db, ahora=AHORA)
    assert modelo.activo is True


def test_post_trainings_adelanta_el_barrido(client, db, fuente, monkeypatch):
    from app.routers import trainings

    llamadas = []
    monkeypatch.setattr(trainings, "adelantar_barrido_humor", lambda: llamadas.append(True))
    _datos(db, fuente)

    assert client.post("/api/v1/trainings").status_code == 201
    assert llamadas == [True]


def test_409_no_adelanta_el_barrido(client, db, fuente, monkeypatch):
    from app.routers import trainings

    llamadas = []
    monkeypatch.setattr(trainings, "adelantar_barrido_humor", lambda: llamadas.append(True))
    assert client.post("/api/v1/trainings").status_code == 409
    assert llamadas == []


def test_adelantar_barrido_sin_scheduler_no_hace_nada():
    from app.jobs.scheduler import adelantar_barrido_humor

    adelantar_barrido_humor()  # sin scheduler en marcha no lanza errores
