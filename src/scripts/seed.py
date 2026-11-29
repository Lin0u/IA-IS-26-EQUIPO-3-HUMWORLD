"""
Script de carga inicial (seed) de canales y fuentes RSS por continente.

Origina en: HU-RSS-009-v2 (Historia Técnica/Enabler Story), que reemplaza a
HU-RSS-009 (Deprecada, endpoint POST /api/v1/seeds retirado en el contrato
v1.7.0). PDF de especificaciones, sección 4.2.1.
Dataset: docs/Backlog/Dataset-fuentes-RSS-seed-HU-RSS-009.md (v3.2): 79 feeds
de sección en 43 canales y 32 países: América 17, Europa 20, Asia 16, África 14
y Oceanía 12. Las 20 primeras se verificaron el 2026-10-18; las 59 agregadas en
v3.0, v3.1 y v3.2, el 2026-11-29 (decisión de la PO: más cobertura de Asia,
África y Oceanía; medios conocidos de Chile, México, Brasil, Reino Unido y
Francia; y una fuente por cada país principal que faltaba).
La carga es idempotente: en una base existente solo agrega lo nuevo.
Estado del dataset: propuesto por el PO; su aprobación queda en la revisión
del pull request. Los feeds RSS cambian de dirección sin aviso: re-verificar
la lista la misma semana en que se ejecute contra una base compartida.

El script solo contiene los datos y el punto de entrada. La lógica
(idempotencia, cobertura de continentes, transacción) está en
app/services/seed_service.py. No descarga ningún feed.

Uso (desde src/, o dentro del contenedor):
    python -m scripts.seed
    docker compose exec api python -m scripts.seed
"""
import sys

from app.database import SessionLocal
from app.services.seed_service import ContinenteFaltanteError, cargar_dataset

# Códigos IPTC Media Topics de primer nivel usados:
# 04000000 economía, negocios y finanzas; 07000000 salud; 11000000 política;
# 13000000 ciencia y tecnología; 15000000 deporte.
CANALES_SEED: list[dict] = [
    # --- América ---
    {
        "nombre": "El Tiempo",
        "continente": "América",
        "pais": "Colombia",
        "fuentes": [
            {"url": "https://www.eltiempo.com/rss/politica.xml", "categoria_iptc": "11000000"},
            {"url": "https://www.eltiempo.com/rss/economia.xml", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "NPR",
        "continente": "América",
        "pais": "Estados Unidos",
        "fuentes": [
            {"url": "https://feeds.npr.org/1014/rss.xml", "categoria_iptc": "11000000"},
            {"url": "https://feeds.npr.org/1128/rss.xml", "categoria_iptc": "07000000"},
        ],
    },
    {
        "nombre": "La Tercera",
        "continente": "América",
        "pais": "Chile",
        "fuentes": [
            {"url": "https://www.latercera.com/arc/outboundfeeds/rss/category/politica/?outputType=xml", "categoria_iptc": "11000000"},
            {"url": "https://www.latercera.com/arc/outboundfeeds/rss/category/pulso/?outputType=xml", "categoria_iptc": "04000000"},
            {"url": "https://www.latercera.com/arc/outboundfeeds/rss/category/el-deportivo/?outputType=xml", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "La Jornada",
        "continente": "América",
        "pais": "México",
        "fuentes": [
            {"url": "https://www.jornada.com.mx/rss/politica.xml", "categoria_iptc": "11000000"},
            {"url": "https://www.jornada.com.mx/rss/economia.xml", "categoria_iptc": "04000000"},
            {"url": "https://www.jornada.com.mx/rss/deportes.xml", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "El Universal",
        "continente": "América",
        "pais": "México",
        "fuentes": [
            {"url": "https://www.eluniversal.com.mx/arc/outboundfeeds/rss/category/cartera/?outputType=xml", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "El Financiero",
        "continente": "América",
        "pais": "México",
        "fuentes": [
            {"url": "https://www.elfinanciero.com.mx/arc/outboundfeeds/rss/category/economia/?outputType=xml", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "Expansión",
        "continente": "América",
        "pais": "México",
        "fuentes": [
            {"url": "https://expansion.mx/rss/economia", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "Agência Brasil",
        "continente": "América",
        "pais": "Brasil",
        "fuentes": [
            {"url": "https://agenciabrasil.ebc.com.br/en/rss/economia/feed.xml", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "La Nación",
        "continente": "América",
        "pais": "Argentina",
        "fuentes": [
            {"url": "https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/politica/?outputType=xml", "categoria_iptc": "11000000"},
        ],
    },
    {
        "nombre": "Gestión",
        "continente": "América",
        "pais": "Perú",
        "fuentes": [
            {"url": "https://gestion.pe/arcio/rss/category/economia/", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "CBC News",
        "continente": "América",
        "pais": "Canadá",
        "fuentes": [
            {"url": "https://www.cbc.ca/webfeed/rss/rss-politics", "categoria_iptc": "11000000"},
        ],
    },
    # --- Europa ---
    {
        "nombre": "El Mundo",
        "continente": "Europa",
        "pais": "España",
        "fuentes": [
            {"url": "https://e00-elmundo.uecdn.es/elmundo/rss/economia.xml", "categoria_iptc": "04000000"},
            {"url": "https://e00-elmundo.uecdn.es/elmundo/rss/ciencia.xml", "categoria_iptc": "13000000"},
        ],
    },
    {
        "nombre": "Sky News",
        "continente": "Europa",
        "pais": "Reino Unido",
        "fuentes": [
            {"url": "https://feeds.skynews.com/feeds/rss/politics.xml", "categoria_iptc": "11000000"},
            {"url": "https://feeds.skynews.com/feeds/rss/technology.xml", "categoria_iptc": "13000000"},
        ],
    },
    {
        "nombre": "BBC News",
        "continente": "Europa",
        "pais": "Reino Unido",
        "fuentes": [
            {"url": "https://feeds.bbci.co.uk/news/politics/rss.xml", "categoria_iptc": "11000000"},
            {"url": "https://feeds.bbci.co.uk/news/business/rss.xml", "categoria_iptc": "04000000"},
            {"url": "https://feeds.bbci.co.uk/news/health/rss.xml", "categoria_iptc": "07000000"},
            {"url": "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", "categoria_iptc": "13000000"},
            {"url": "https://feeds.bbci.co.uk/sport/rss.xml", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "The Guardian",
        "continente": "Europa",
        "pais": "Reino Unido",
        "fuentes": [
            {"url": "https://www.theguardian.com/politics/rss", "categoria_iptc": "11000000"},
            {"url": "https://www.theguardian.com/uk/business/rss", "categoria_iptc": "04000000"},
            {"url": "https://www.theguardian.com/uk/sport/rss", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "The Independent",
        "continente": "Europa",
        "pais": "Reino Unido",
        "fuentes": [
            {"url": "https://www.independent.co.uk/news/uk/politics/rss", "categoria_iptc": "11000000"},
        ],
    },
    {
        "nombre": "France 24",
        "continente": "Europa",
        "pais": "Francia",
        "fuentes": [
            {"url": "https://www.france24.com/en/business-tech/rss", "categoria_iptc": "04000000"},
            {"url": "https://www.france24.com/en/sport/rss", "categoria_iptc": "15000000"},
            {"url": "https://www.france24.com/es/econom%C3%ADa/rss", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "Le Monde in English",
        "continente": "Europa",
        "pais": "Francia",
        "fuentes": [
            {"url": "https://www.lemonde.fr/en/politics/rss_full.xml", "categoria_iptc": "11000000"},
            {"url": "https://www.lemonde.fr/en/economy/rss_full.xml", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "DW",
        "continente": "Europa",
        "pais": "Alemania",
        "fuentes": [
            {"url": "https://rss.dw.com/rdf/rss-en-bus", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "RTÉ",
        "continente": "Europa",
        "pais": "Irlanda",
        "fuentes": [
            {"url": "https://www.rte.ie/feeds/rss/?index=/news/politics/", "categoria_iptc": "11000000"},
        ],
    },
    # --- Asia ---
    {
        "nombre": "Japan Today",
        "continente": "Asia",
        "pais": "Japón",
        "fuentes": [
            {"url": "https://japantoday.com/category/politics/feed", "categoria_iptc": "11000000"},
            {"url": "https://japantoday.com/category/tech/feed", "categoria_iptc": "13000000"},
        ],
    },
    {
        "nombre": "Dawn",
        "continente": "Asia",
        "pais": "Pakistán",
        "fuentes": [
            {"url": "https://www.dawn.com/feeds/business", "categoria_iptc": "04000000"},
            {"url": "https://www.dawn.com/feeds/sport", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "The Hindu",
        "continente": "Asia",
        "pais": "India",
        "fuentes": [
            {"url": "https://www.thehindu.com/business/feeder/default.rss", "categoria_iptc": "04000000"},
            {"url": "https://www.thehindu.com/sci-tech/feeder/default.rss", "categoria_iptc": "13000000"},
            {"url": "https://www.thehindu.com/sport/feeder/default.rss", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "The Straits Times",
        "continente": "Asia",
        "pais": "Singapur",
        "fuentes": [
            {"url": "https://www.straitstimes.com/news/business/rss.xml", "categoria_iptc": "04000000"},
            {"url": "https://www.straitstimes.com/news/sport/rss.xml", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "Yonhap",
        "continente": "Asia",
        "pais": "Corea del Sur",
        "fuentes": [
            {"url": "https://en.yna.co.kr/RSS/sports.xml", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "Bangkok Post",
        "continente": "Asia",
        "pais": "Tailandia",
        "fuentes": [
            {"url": "https://www.bangkokpost.com/rss/data/business.xml", "categoria_iptc": "04000000"},
            {"url": "https://www.bangkokpost.com/rss/data/sports.xml", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "Rappler",
        "continente": "Asia",
        "pais": "Filipinas",
        "fuentes": [
            {"url": "https://www.rappler.com/business/feed/", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "South China Morning Post",
        "continente": "Asia",
        "pais": "China",
        "fuentes": [
            {"url": "https://www.scmp.com/rss/92/feed", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "The National",
        "continente": "Asia",
        "pais": "Emiratos Árabes Unidos",
        "fuentes": [
            {"url": "https://www.thenationalnews.com/arc/outboundfeeds/rss/category/business/?outputType=xml", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "Malay Mail",
        "continente": "Asia",
        "pais": "Malasia",
        "fuentes": [
            {"url": "https://www.malaymail.com/feed/rss/money", "categoria_iptc": "04000000"},
        ],
    },
    # --- África ---
    {
        "nombre": "Premium Times",
        "continente": "África",
        "pais": "Nigeria",
        "fuentes": [
            {"url": "https://www.premiumtimesng.com/category/health/feed", "categoria_iptc": "07000000"},
            {"url": "https://www.premiumtimesng.com/category/sports/feed", "categoria_iptc": "15000000"},
        ],
    },
    {
        # Agregador de cobertura continental: sin país único (pais es opcional).
        "nombre": "AllAfrica",
        "continente": "África",
        "pais": None,
        "fuentes": [
            {"url": "https://allafrica.com/tools/headlines/rdf/business/headlines.rdf", "categoria_iptc": "04000000"},
            {"url": "https://allafrica.com/tools/headlines/rdf/health/headlines.rdf", "categoria_iptc": "07000000"},
            {"url": "https://allafrica.com/tools/headlines/rdf/sport/headlines.rdf", "categoria_iptc": "15000000"},
            {"url": "https://allafrica.com/tools/headlines/rdf/governance/headlines.rdf", "categoria_iptc": "11000000"},
        ],
    },
    {
        "nombre": "TechCentral",
        "continente": "África",
        "pais": "Sudáfrica",
        "fuentes": [
            {"url": "https://techcentral.co.za/feed/", "categoria_iptc": "13000000"},
        ],
    },
    {
        "nombre": "Vanguard",
        "continente": "África",
        "pais": "Nigeria",
        "fuentes": [
            {"url": "https://www.vanguardngr.com/category/politics/feed/", "categoria_iptc": "11000000"},
            {"url": "https://www.vanguardngr.com/category/business/feed/", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "MyJoyOnline",
        "continente": "África",
        "pais": "Ghana",
        "fuentes": [
            {"url": "https://www.myjoyonline.com/business/feed/", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "Capital FM",
        "continente": "África",
        "pais": "Kenia",
        "fuentes": [
            {"url": "https://www.capitalfm.co.ke/business/feed/", "categoria_iptc": "04000000"},
            {"url": "https://www.capitalfm.co.ke/sports/feed/", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "Egypt Independent",
        "continente": "África",
        "pais": "Egipto",
        "fuentes": [
            {"url": "https://www.egyptindependent.com/category/business/feed/", "categoria_iptc": "04000000"},
        ],
    },
    {
        "nombre": "Daily News",
        "continente": "África",
        "pais": "Tanzania",
        "fuentes": [
            {"url": "https://dailynews.co.tz/category/business/feed/", "categoria_iptc": "04000000"},
        ],
    },
    # --- Oceanía ---
    {
        "nombre": "ABC News",
        "continente": "Oceanía",
        "pais": "Australia",
        "fuentes": [
            {"url": "https://www.abc.net.au/news/feed/104217372/rss.xml", "categoria_iptc": "11000000"},
            {"url": "https://www.abc.net.au/news/feed/51892/rss.xml", "categoria_iptc": "04000000"},
            {"url": "https://www.abc.net.au/news/feed/2942460/rss.xml", "categoria_iptc": "15000000"},
            {"url": "https://www.abc.net.au/news/feed/9167762/rss.xml", "categoria_iptc": "07000000"},
        ],
    },
    {
        "nombre": "RNZ",
        "continente": "Oceanía",
        "pais": "Nueva Zelanda",
        "fuentes": [
            {"url": "https://www.rnz.co.nz/rss/political.xml", "categoria_iptc": "11000000"},
            {"url": "https://www.rnz.co.nz/rss/business.xml", "categoria_iptc": "04000000"},
            {"url": "https://www.rnz.co.nz/rss/sport.xml", "categoria_iptc": "15000000"},
        ],
    },
    {
        "nombre": "The Guardian Australia",
        "continente": "Oceanía",
        "pais": "Australia",
        "fuentes": [
            {"url": "https://www.theguardian.com/australia-news/australian-politics/rss", "categoria_iptc": "11000000"},
        ],
    },
    {
        "nombre": "NZ Herald",
        "continente": "Oceanía",
        "pais": "Nueva Zelanda",
        "fuentes": [
            {"url": "https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/business/?outputType=xml", "categoria_iptc": "04000000"},
            {"url": "https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/sport/?outputType=xml", "categoria_iptc": "15000000"},
            {"url": "https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/nz/politics/?outputType=xml", "categoria_iptc": "11000000"},
        ],
    },
    {
        "nombre": "Post-Courier",
        "continente": "Oceanía",
        "pais": "Papúa Nueva Guinea",
        "fuentes": [
            {"url": "https://www.postcourier.com.pg/category/business/feed/", "categoria_iptc": "04000000"},
        ],
    },
]


def main(dataset: list[dict] | None = None, session_factory=SessionLocal) -> int:
    """Ejecuta la carga y devuelve el código de salida (0 = éxito)."""
    db = session_factory()
    try:
        resultado = cargar_dataset(db, CANALES_SEED if dataset is None else dataset)
    except ContinenteFaltanteError as error:
        print(f"Carga inicial cancelada: {error}. No se creó ningún registro.", file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 - se informa y se termina con código 1
        print(f"Carga inicial revertida por un error: {error}", file=sys.stderr)
        return 1
    finally:
        db.close()

    print(
        f"Carga inicial completada: {resultado.canales_creados} canales y "
        f"{resultado.fuentes_creadas} fuentes creados."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
