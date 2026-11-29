"""
Configuración de la aplicación (variables de entorno).

Origina en: ADR-001 (stack backend) y ADR-002 (arquitectura de captura RSS).
Historias relacionadas: HU-RSS-006 (cron), HU-RSS-007 (periodicidad configurable).

TODO(equipo): HU-RSS-007 exige que la periodicidad del cron sea modificable en
caliente vía `GET/PUT /api/v1/config`, leyendo el valor desde la base de datos
(tabla de configuración), no solo desde una variable de entorno como se deja
aquí a modo de scaffold. Falta implementar el modelo/router de configuración.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Base de datos (ADR-001: MySQL vía PyMySQL/mysqlclient, a confirmar por el equipo)
    database_url: str = "mysql+pymysql://usuario:password@localhost:3306/humworld"

    # Captura RSS (ADR-002, sección 2 y 3 — valores por defecto NO fijados por el
    # PDF; el equipo debe validarlos antes de pasar a producción del prototipo)
    captura_periodicidad_minutos: int = 30  # TODO(equipo): validar valor por defecto
    captura_timeout_conexion_segundos: float = 5.0  # TODO(equipo): validar
    captura_timeout_lectura_segundos: float = 10.0  # TODO(equipo): validar
    captura_max_reintentos: int = 3  # TODO(equipo): validar (backoff exponencial acotado)
    captura_concurrencia_maxima: int = 10  # TODO(equipo): validar límite de semáforo
    circuit_breaker_umbral_fallos: int = 5  # TODO(equipo): validar umbral
    # R1 (ADR-002, resiliencia). Minutos que una fuente permanece en circuito
    # ABIERTO antes de permitir un intento de prueba (SEMI_ABIERTO). El ADR
    # también admite medir la espera en "N ejecuciones del cron"; se eligió un
    # valor fijo en minutos por simplicidad y se deja esa alternativa anotada
    # en el PR. TODO(equipo): valor propuesto, pendiente de ratificación.
    circuit_breaker_espera_minutos: int = 60

    # Cálculo de humor (HU-SENT-002-v2, ADR-004). Valores PROPUESTOS en el
    # backlog, pendientes de ratificación del equipo.
    sentimiento_timeout_ml_segundos: float = 3.0  # TODO(equipo): ratificar
    sentimiento_barrido_minutos: int = 30  # TODO(equipo): ratificar
    sentimiento_barrido_lote: int = 500  # noticias por lote del barrido
    # HU-SENT-006-v3: lotes máximos por ejecución (20 × 500 = 10 000 noticias).
    sentimiento_barrido_maximo_lotes: int = 20
    # HU-SENT-007-v4: mínimo de términos del diccionario para calcular el humor
    # de una noticia. Se edita en /config; este es el valor si no está guardado.
    # Valor PROPUESTO (decisión de la PO del 2026-11-11), pendiente de ratificación.
    sentimiento_minimo_terminos_defecto: int = 2

    # Purgado de noticias (HU-ADMIN-002, PDF §4.2.5). La caducidad vigente se
    # lee de la tabla configuracion (GET/PUT /api/v1/config); este valor solo
    # se usa si la fila no existe. 90 días y 24 horas son valores PROPUESTOS
    # (sesión PO 2026-10-19), pendientes de ratificación del equipo.
    purgado_caducidad_dias_defecto: int = 90
    purgado_intervalo_horas: int = 24

    # Lematización (HU-SENT-007-v3, ADR-003 punto 5). True: la API no arranca
    # si falta un modelo de spaCy, para que la ausencia no pase inadvertida.
    # False: se compara por forma exacta (solo para desarrollo sin spaCy).
    lematizacion_obligatoria: bool = True

    # Modelo de ML (HU-SENT-006-v2, ADR-007): TF-IDF + Ridge entrenados y
    # ejecutados localmente, sin servicios externos ni claves. Mientras no se
    # entrene un modelo, todo el humor se calcula por diccionario.
    # ADR-007, punto 1. Valores PROPUESTOS, pendientes de ratificación.
    ml_tfidf_ngramas_min: int = 1
    ml_tfidf_ngramas_max: int = 2
    ml_tfidf_min_df: int = 2
    ml_tfidf_max_df: float = 0.9
    ml_tfidf_max_features: int = 20000
    ml_ridge_alpha: float = 1.0
    # ADR-004, punto 4: umbral mínimo de entrenamiento (valor propuesto).
    ml_umbral_entrenamiento: int = 1000
    ml_proporcion_validacion: float = 0.2
    ml_directorio_modelos: str = "modelos"

    # CORS (ADR-005, stack de frontend): orígenes autorizados a llamar a la API
    # desde el navegador, separados por coma. Por defecto, el servidor de
    # desarrollo de Vite. TODO(equipo): agregar el origen del frontend desplegado.
    cors_origenes: str = "http://localhost:5173,http://127.0.0.1:5173"

    # extra="ignore": un .env antiguo con variables retiradas (p. ej.
    # GEMINI_API_KEY, ADR-007) no debe impedir que la API arranque.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origenes_lista(self) -> list[str]:
        return [origen.strip() for origen in self.cors_origenes.split(",") if origen.strip()]


settings = Settings()
