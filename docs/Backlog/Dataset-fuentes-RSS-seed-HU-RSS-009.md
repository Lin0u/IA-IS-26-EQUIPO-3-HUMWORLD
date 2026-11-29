# Dataset propuesto de fuentes RSS para la carga inicial (HU-RSS-009-v2)

**Proyecto:** HumWorld — Equipo 3
**Origen:** HU-RSS-009-v2 (`HU-RSS-captura.md` v1.12) y PDF de especificaciones, sección 4.2.1 ("carga inicial de fuentes RSS por continente").
**Estado:** **Incorporado al seed, con aprobación pendiente.** El dataset ya está en `src/scripts/seed.py` (que lo referencia como v2.1); su aprobación formal queda en la revisión del pull request. Nota: los feeds RSS cambian de dirección sin aviso, así que conviene re-verificar las URLs la misma semana en que se ejecute el seed contra una base compartida.
**Versión:** v3.2. **Fecha de verificación:** 2026-10-18 (fuentes 1 a 20) y 2026-11-29 (fuentes 21 a 79).

---

## 1. Criterios aplicados

- **Cobertura:** 4 fuentes por cada uno de los 5 continentes confirmados en HU-RSS-009, 20 en total (la referencia del equipo era un mínimo de 20).
- **Solo feeds de sección.** Cada fuente cubre un único tema, para que su `categoria_iptc` describa con exactitud las noticias que hereda (decisión de equipo del 2026-10-18). Se descartaron los feeds generales, que mezclan temas y no tienen un código IPTC de primer nivel que los represente.
- **Variedad de categorías:** 5 categorías IPTC distintas, para que el listado de noticias y la nube de palabras no queden sesgados a un solo tema.
- **Idioma:** solo español o inglés, los dos idiomas que exige el PDF (sección 3, Alcance, punto 2) y que admite el diccionario (HU-SENT-001). Por eso África, Asia y Oceanía quedan con medios en inglés.
- **Verificación:** se descargó cada URL y se comprobó que (a) devuelve un documento RSS con canal y elementos `item`, y (b) su ítem más reciente fue publicado en los últimos 3 días.
- **Continentes:** con tilde ("América", "Europa", "Asia", "África", "Oceanía"), decisión de equipo del 2026-10-18.

## 2. Dataset

| # | Continente | Canal (`nombre`) | País | Idioma | URL del feed | Sección | `categoria_iptc` | Ítem más reciente |
|---|---|---|---|---|---|---|---|---|
| 1 | América | El Tiempo | Colombia | es | `https://www.eltiempo.com/rss/politica.xml` | Política | `11000000` política | 2026-10-18 |
| 2 | América | El Tiempo | Colombia | es | `https://www.eltiempo.com/rss/economia.xml` | Economía | `04000000` economía, negocios y finanzas | 2026-10-17 |
| 3 | América | NPR | Estados Unidos | en | `https://feeds.npr.org/1014/rss.xml` | Politics | `11000000` política | 2026-10-18 |
| 4 | América | NPR | Estados Unidos | en | `https://feeds.npr.org/1128/rss.xml` | Health | `07000000` salud | 2026-10-17 |
| 5 | Europa | El Mundo | España | es | `https://e00-elmundo.uecdn.es/elmundo/rss/economia.xml` | Economía | `04000000` economía, negocios y finanzas | 2026-10-18 |
| 6 | Europa | El Mundo | España | es | `https://e00-elmundo.uecdn.es/elmundo/rss/ciencia.xml` | Ciencia | `13000000` ciencia y tecnología | 2026-10-16 |
| 7 | Europa | Sky News | Reino Unido | en | `https://feeds.skynews.com/feeds/rss/politics.xml` | Politics | `11000000` política | 2026-10-17 |
| 8 | Europa | Sky News | Reino Unido | en | `https://feeds.skynews.com/feeds/rss/technology.xml` | Technology | `13000000` ciencia y tecnología | 2026-10-15 |
| 9 | Asia | Japan Today | Japón | en | `https://japantoday.com/category/politics/feed` | Politics | `11000000` política | 2026-10-17 |
| 10 | Asia | Japan Today | Japón | en | `https://japantoday.com/category/tech/feed` | Tech | `13000000` ciencia y tecnología | 2026-10-18 |
| 11 | Asia | Dawn | Pakistán | en | `https://www.dawn.com/feeds/business` | Business | `04000000` economía, negocios y finanzas | 2026-10-18 |
| 12 | Asia | Dawn | Pakistán | en | `https://www.dawn.com/feeds/sport` | Sport | `15000000` deporte | 2026-10-17 |
| 13 | África | Premium Times | Nigeria | en | `https://www.premiumtimesng.com/category/health/feed` | Health | `07000000` salud | 2026-10-18 |
| 14 | África | Premium Times | Nigeria | en | `https://www.premiumtimesng.com/category/sports/feed` | Sports | `15000000` deporte | 2026-10-18 |
| 15 | África | AllAfrica | — | en | `https://allafrica.com/tools/headlines/rdf/business/headlines.rdf` | Economy, Business and Finance | `04000000` economía, negocios y finanzas | 2026-10-16 |
| 16 | África | TechCentral | Sudáfrica | en | `https://techcentral.co.za/feed/` | Medio especializado en tecnología | `13000000` ciencia y tecnología | 2026-10-16 |
| 17 | Oceanía | ABC News | Australia | en | `https://www.abc.net.au/news/feed/104217372/rss.xml` | Politics | `11000000` política | 2026-10-17 |
| 18 | Oceanía | RNZ | Nueva Zelanda | en | `https://www.rnz.co.nz/rss/political.xml` | Politics | `11000000` política | 2026-10-18 |
| 19 | Oceanía | RNZ | Nueva Zelanda | en | `https://www.rnz.co.nz/rss/business.xml` | Business | `04000000` economía, negocios y finanzas | 2026-10-18 |
| 20 | Oceanía | RNZ | Nueva Zelanda | en | `https://www.rnz.co.nz/rss/sport.xml` | Sport | `15000000` deporte | 2026-10-19 |

**Resumen:** 11 canales y 20 fuentes. Por categoría: política (`11000000`) 6, economía (`04000000`) 5, ciencia y tecnología (`13000000`) 4, deporte (`15000000`) 3 y salud (`07000000`) 2. Por idioma: 4 en español y 16 en inglés.

**País vacío (—):** AllAfrica es un agregador de cobertura continental, sin un único país de origen; se deja con `pais = null`, que el modelo permite (`CanalNoticias.pais` es opcional).

## 2b. Ampliación v3.0 (2026-11-29): Asia, África y Oceanía

**Origen:** decisión de la PO del 2026-11-29: más fuentes en Asia, África y Oceanía, que tenían 4 cada uno y mostraban humor con pocas noticias en el mapa.

**Verificación (2026-11-29):** se probaron 39 feeds candidatos desde el contenedor de la API, con `httpx` y `feedparser`, los mismos de la captura. Se aceptó un feed si respondió HTTP 200, traía al menos un ítem y su ítem más reciente era de los últimos 3 días. Pasaron 28; se agregan 26, porque 2 se descartaron por ser generales (ver abajo). Se aplican los mismos criterios de la sección 1: solo feeds de sección y solo en inglés o español.

| # | Continente | Canal (`nombre`) | País | Idioma | URL del feed | Sección | `categoria_iptc` | Ítems | Ítem más reciente |
|---|---|---|---|---|---|---|---|---|---|
| 21 | Asia | The Hindu | India | en | `https://www.thehindu.com/business/feeder/default.rss` | Business | `04000000` economía, negocios y finanzas | 60 | 2026-11-29 |
| 22 | Asia | The Hindu | India | en | `https://www.thehindu.com/sci-tech/feeder/default.rss` | Sci-Tech | `13000000` ciencia y tecnología | 60 | 2026-11-29 |
| 23 | Asia | The Hindu | India | en | `https://www.thehindu.com/sport/feeder/default.rss` | Sport | `15000000` deporte | 60 | 2026-11-29 |
| 24 | Asia | The Straits Times | Singapur | en | `https://www.straitstimes.com/news/business/rss.xml` | Business | `04000000` economía, negocios y finanzas | 12 | 2026-11-29 |
| 25 | Asia | The Straits Times | Singapur | en | `https://www.straitstimes.com/news/sport/rss.xml` | Sport | `15000000` deporte | 50 | 2026-11-29 |
| 26 | Asia | Yonhap | Corea del Sur | en | `https://en.yna.co.kr/RSS/sports.xml` | Sports | `15000000` deporte | 58 | 2026-11-29 |
| 27 | Asia | Bangkok Post | Tailandia | en | `https://www.bangkokpost.com/rss/data/business.xml` | Business | `04000000` economía, negocios y finanzas | 10 | 2026-11-28 |
| 28 | Asia | Bangkok Post | Tailandia | en | `https://www.bangkokpost.com/rss/data/sports.xml` | Sports | `15000000` deporte | 10 | 2026-11-28 |
| 29 | Asia | Rappler | Filipinas | en | `https://www.rappler.com/business/feed/` | Business | `04000000` economía, negocios y finanzas | 10 | 2026-11-29 |
| 30 | África | Vanguard | Nigeria | en | `https://www.vanguardngr.com/category/politics/feed/` | Politics | `11000000` política | 20 | 2026-11-29 |
| 31 | África | Vanguard | Nigeria | en | `https://www.vanguardngr.com/category/business/feed/` | Business | `04000000` economía, negocios y finanzas | 20 | 2026-11-27 |
| 32 | África | MyJoyOnline | Ghana | en | `https://www.myjoyonline.com/business/feed/` | Business | `04000000` economía, negocios y finanzas | 50 | 2026-11-29 |
| 33 | África | Capital FM | Kenia | en | `https://www.capitalfm.co.ke/business/feed/` | Business | `04000000` economía, negocios y finanzas | 10 | 2026-11-29 |
| 34 | África | Capital FM | Kenia | en | `https://www.capitalfm.co.ke/sports/feed/` | Sports | `15000000` deporte | 10 | 2026-11-29 |
| 35 | África | Egypt Independent | Egipto | en | `https://www.egyptindependent.com/category/business/feed/` | Business | `04000000` economía, negocios y finanzas | 10 | 2026-11-29 |
| 36 | África | AllAfrica | — | en | `https://allafrica.com/tools/headlines/rdf/health/headlines.rdf` | Health | `07000000` salud | 31 | 2026-11-27 |
| 37 | África | AllAfrica | — | en | `https://allafrica.com/tools/headlines/rdf/sport/headlines.rdf` | Sport | `15000000` deporte | 30 | 2026-11-27 |
| 38 | África | AllAfrica | — | en | `https://allafrica.com/tools/headlines/rdf/governance/headlines.rdf` | Governance | `11000000` política | 30 | 2026-11-27 |
| 39 | Oceanía | ABC News | Australia | en | `https://www.abc.net.au/news/feed/51892/rss.xml` | Business | `04000000` economía, negocios y finanzas | 25 | 2026-11-29 |
| 40 | Oceanía | ABC News | Australia | en | `https://www.abc.net.au/news/feed/2942460/rss.xml` | Sport | `15000000` deporte | 25 | 2026-11-29 |
| 41 | Oceanía | ABC News | Australia | en | `https://www.abc.net.au/news/feed/9167762/rss.xml` | Health | `07000000` salud | 25 | 2026-11-29 |
| 42 | Oceanía | The Guardian Australia | Australia | en | `https://www.theguardian.com/australia-news/australian-politics/rss` | Australian politics | `11000000` política | 20 | 2026-11-29 |
| 43 | Oceanía | NZ Herald | Nueva Zelanda | en | `https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/business/?outputType=xml` | Business | `04000000` economía, negocios y finanzas | 10 | 2026-11-29 |
| 44 | Oceanía | NZ Herald | Nueva Zelanda | en | `https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/sport/?outputType=xml` | Sport | `15000000` deporte | 10 | 2026-11-29 |
| 45 | Oceanía | NZ Herald | Nueva Zelanda | en | `https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/nz/politics/?outputType=xml` | Politics | `11000000` política | 10 | 2026-11-29 |
| 46 | Oceanía | Post-Courier | Papúa Nueva Guinea | en | `https://www.postcourier.com.pg/category/business/feed/` | Business | `04000000` economía, negocios y finanzas | 10 | 2026-11-29 |

**Resumen v3.0:** 23 canales y 46 fuentes. Se agregan 12 canales nuevos y 6 fuentes nuevas en canales existentes (AllAfrica y ABC News). Por continente: América 4, Europa 4, Asia 13, África 13 y Oceanía 12. Países nuevos: India, Singapur, Corea del Sur, Tailandia, Filipinas, Ghana, Kenia, Egipto y Papúa Nueva Guinea. Las dos fuentes de AllAfrica que en la v2.0 se descartaron por estar desactualizadas (Health y Sport) ahora están al día.

**Descartados en la verificación del 2026-11-29:**
- Verificados pero **generales** (mezclan temas): The Hindu National y RNZ Pacific (noticias del Pacífico de todos los temas). Se pueden agregar si el equipo acepta asignarles una categoría aproximada.
- **No responden:** Straits Times Tech (400), Yonhap Economy y Politics (404), Rappler Politics (404), Mail & Guardian Politics y Business (404), Morocco World News Politics (403, bloquea el acceso automatizado), ABC Science (500), The Guardian Australian economy (404).
- **Sin ítems:** MyJoyOnline Politics y Fiji Times Politics (responden 200 con el feed vacío).

**Para revisar por el equipo:**
- **Desbalance de continentes:** América y Europa quedan con 4 fuentes cada uno, frente a 12 o 13 de los demás. Como el humor de cada continente es un promedio de sus noticias (ADR-003), el desbalance no sesga el valor de un continente, pero sí el humor global y la nube de palabras, que ahora tendrán más noticias de Asia, África y Oceanía.
- **Mucha economía y deporte:** de las 26 fuentes nuevas, 11 son de economía y 9 de deporte, porque son las secciones que más medios publican como feed.

**Cómo cargarlo en una base existente:** `docker compose exec api python -m scripts.seed`. La carga es idempotente: agrega solo los canales y fuentes nuevos y omite lo que ya existe (prueba `test_dataset_v3_sobre_una_base_con_el_v2_solo_agrega_lo_nuevo`).

## 2c. Ampliación v3.1 (2026-11-29): Chile, México, Brasil, Reino Unido y Francia

**Origen:** decisión de la PO del 2026-11-29: agregar los medios más conocidos de Chile, Brasil y México, en América, y de Inglaterra y Francia, en Europa.

**Idioma:** el PDF limita el análisis a español e inglés, y el diccionario solo tiene esos dos idiomas (sección 1). Por eso, de Brasil y Francia se buscaron las **ediciones en inglés o español** de sus medios: Agência Brasil, Folha, France 24, Le Monde y RFI. Globo, Folha en portugués, Le Monde o Le Figaro en francés quedarían casi siempre sin humor.

**Verificación (2026-11-29):** se usó el mismo método de la sección 2b (desde el contenedor de la API, con HTTP 200, al menos un ítem y el más reciente de los últimos 3 días). De 43 candidatos, pasaron 33. Se agregan 24, que son de sección y están al día.

| # | Continente | Canal (`nombre`) | País | Idioma | URL del feed | Sección | `categoria_iptc` | Ítems | Ítem más reciente |
|---|---|---|---|---|---|---|---|---|---|
| 47 | América | La Tercera | Chile | es | `https://www.latercera.com/arc/outboundfeeds/rss/category/politica/?outputType=xml` | Política | `11000000` política | 24 | 2026-11-29 |
| 48 | América | La Tercera | Chile | es | `https://www.latercera.com/arc/outboundfeeds/rss/category/pulso/?outputType=xml` | Pulso (negocios) | `04000000` economía, negocios y finanzas | 25 | 2026-11-29 |
| 49 | América | La Tercera | Chile | es | `https://www.latercera.com/arc/outboundfeeds/rss/category/el-deportivo/?outputType=xml` | El Deportivo | `15000000` deporte | 35 | 2026-11-29 |
| 50 | América | La Jornada | México | es | `https://www.jornada.com.mx/rss/politica.xml` | Política | `11000000` política | 22 | 2026-11-29 |
| 51 | América | La Jornada | México | es | `https://www.jornada.com.mx/rss/economia.xml` | Economía | `04000000` economía, negocios y finanzas | 8 | 2026-11-29 |
| 52 | América | La Jornada | México | es | `https://www.jornada.com.mx/rss/deportes.xml` | Deportes | `15000000` deporte | 9 | 2026-11-29 |
| 53 | América | El Universal | México | es | `https://www.eluniversal.com.mx/arc/outboundfeeds/rss/category/cartera/?outputType=xml` | Cartera (economía) | `04000000` economía, negocios y finanzas | 5 | 2026-11-28 |
| 54 | América | El Financiero | México | es | `https://www.elfinanciero.com.mx/arc/outboundfeeds/rss/category/economia/?outputType=xml` | Economía | `04000000` economía, negocios y finanzas | 2 | 2026-11-29 |
| 55 | América | Expansión | México | es | `https://expansion.mx/rss/economia` | Economía | `04000000` economía, negocios y finanzas | 49 | 2026-11-28 |
| 56 | América | Agência Brasil | Brasil | en | `https://agenciabrasil.ebc.com.br/en/rss/economia/feed.xml` | Economy (edición en inglés) | `04000000` economía, negocios y finanzas | 10 | 2026-11-27 |
| 57 | Europa | BBC News | Reino Unido | en | `https://feeds.bbci.co.uk/news/politics/rss.xml` | Politics | `11000000` política | 62 | 2026-11-29 |
| 58 | Europa | BBC News | Reino Unido | en | `https://feeds.bbci.co.uk/news/business/rss.xml` | Business | `04000000` economía, negocios y finanzas | 55 | 2026-11-29 |
| 59 | Europa | BBC News | Reino Unido | en | `https://feeds.bbci.co.uk/news/health/rss.xml` | Health | `07000000` salud | 57 | 2026-11-29 |
| 60 | Europa | BBC News | Reino Unido | en | `https://feeds.bbci.co.uk/news/science_and_environment/rss.xml` | Science & Environment | `13000000` ciencia y tecnología | 42 | 2026-11-29 |
| 61 | Europa | BBC News | Reino Unido | en | `https://feeds.bbci.co.uk/sport/rss.xml` | Sport | `15000000` deporte | 54 | 2026-11-29 |
| 62 | Europa | The Guardian | Reino Unido | en | `https://www.theguardian.com/politics/rss` | Politics | `11000000` política | 21 | 2026-11-29 |
| 63 | Europa | The Guardian | Reino Unido | en | `https://www.theguardian.com/uk/business/rss` | Business | `04000000` economía, negocios y finanzas | 40 | 2026-11-29 |
| 64 | Europa | The Guardian | Reino Unido | en | `https://www.theguardian.com/uk/sport/rss` | Sport | `15000000` deporte | 48 | 2026-11-29 |
| 65 | Europa | The Independent | Reino Unido | en | `https://www.independent.co.uk/news/uk/politics/rss` | UK Politics | `11000000` política | 7 | 2026-11-29 |
| 66 | Europa | France 24 | Francia | en | `https://www.france24.com/en/business-tech/rss` | Business / Tech | `04000000` economía, negocios y finanzas | 30 | 2026-11-27 |
| 67 | Europa | France 24 | Francia | en | `https://www.france24.com/en/sport/rss` | Sport | `15000000` deporte | 30 | 2026-11-29 |
| 68 | Europa | France 24 | Francia | es | `https://www.france24.com/es/econom%C3%ADa/rss` | Economía (edición en español) | `04000000` economía, negocios y finanzas | 30 | 2026-11-27 |
| 69 | Europa | Le Monde in English | Francia | en | `https://www.lemonde.fr/en/politics/rss_full.xml` | Politics | `11000000` política | 20 | 2026-11-29 |
| 70 | Europa | Le Monde in English | Francia | en | `https://www.lemonde.fr/en/economy/rss_full.xml` | Economy | `04000000` economía, negocios y finanzas | 20 | 2026-11-29 |

**Resumen v3.1:** 34 canales y 70 fuentes. Se agregan 11 canales y 24 fuentes: América pasa de 4 a 14 y Europa de 4 a 18. Por idioma, entran 11 fuentes en español y 13 en inglés.

**Descartados en la verificación del 2026-11-29:**
- Verificados pero **generales** (mezclan temas): Diario Financiero (portada), El Universal Nación y El Financiero Nacional (noticias nacionales de todos los temas), Folha International en inglés (toda la edición en inglés), MercoPress Brasil, y RFI en inglés y en español Francia y France 24 en español Francia (noticias de Francia de todos los temas). Se pueden agregar si el equipo acepta asignarles una categoría aproximada; serían la única forma de sumar más fuentes de Brasil y Francia.
- **Desactualizados (más de 3 días):** France 24 English France (10 nov.) y Agência Brasil Politics en inglés (25 nov.).
- **No responden o sin ítems:** El Mostrador País y Mercados (feed vacío), BioBioChile Política (404), Cooperativa (404), La Jornada Ciencias (vacío), El Economista (403), The Rio Times Business (vacío) y The Brazilian Report (404).

**Para revisar por el equipo:**
- **Brasil queda con una sola fuente** (Agência Brasil, economía). Es el país más grande de la lista, pero sus medios no publican feeds de sección en inglés o español que estén al día.
- **Pocas fuentes de El Universal y El Financiero:** sus feeds de economía traían 5 y 2 ítems el día de la verificación. Si en una semana capturan poco, conviene reemplazarlos.
- **Balance:** con v3.1 los cinco continentes quedan entre 12 y 18 fuentes, lo que corrige el desbalance que dejó la v3.0.

## 2d. Ampliación v3.2 (2026-11-29): una fuente por cada país principal que faltaba

**Origen:** decisión de la PO del 2026-11-29: agregar una fuente por cada país principal que no tenía, para que aparezca en el filtro **País** de Noticias, y en el mapa. Israel queda fuera por decisión de la PO. El filtro no requiere cambios de código: lista los países de los canales registrados.

**Verificación (2026-11-29):** se usó el mismo método de la sección 2b, con 55 candidatos de 22 países. Cuando la URL no indicaba la sección, se revisaron además el título del feed y sus primeros titulares (`titulos.py`). Por país se eligió el feed de sección al día con más ítems.

| # | Continente | Canal (`nombre`) | País | Idioma | URL del feed | Sección | `categoria_iptc` | Ítems | Ítem más reciente |
|---|---|---|---|---|---|---|---|---|---|
| 71 | América | La Nación | Argentina | es | `https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/politica/?outputType=xml` | Política | `11000000` política | 40 | 2026-11-29 |
| 72 | América | Gestión | Perú | es | `https://gestion.pe/arcio/rss/category/economia/` | Economía | `04000000` economía, negocios y finanzas | 50 | 2026-11-29 |
| 73 | América | CBC News | Canadá | en | `https://www.cbc.ca/webfeed/rss/rss-politics` | Politics | `11000000` política | 20 | 2026-11-29 |
| 74 | Europa | DW | Alemania | en | `https://rss.dw.com/rdf/rss-en-bus` | Business (en inglés) | `04000000` economía, negocios y finanzas | 20 | 2026-11-28 |
| 75 | Europa | RTÉ | Irlanda | en | `https://www.rte.ie/feeds/rss/?index=/news/politics/` | Politics | `11000000` política | 50 | 2026-11-29 |
| 76 | Asia | South China Morning Post | China | en | `https://www.scmp.com/rss/92/feed` | Business | `04000000` economía, negocios y finanzas | 50 | 2026-11-29 |
| 77 | Asia | The National | Emiratos Árabes Unidos | en | `https://www.thenationalnews.com/arc/outboundfeeds/rss/category/business/?outputType=xml` | Business | `04000000` economía, negocios y finanzas | 11 | 2026-11-29 |
| 78 | Asia | Malay Mail | Malasia | en | `https://www.malaymail.com/feed/rss/money` | Money | `04000000` economía, negocios y finanzas | 50 | 2026-11-29 |
| 79 | África | Daily News | Tanzania | en | `https://dailynews.co.tz/category/business/feed/` | Business | `04000000` economía, negocios y finanzas | 10 | 2026-11-29 |

**Resumen v3.2:** 43 canales, 79 fuentes y 32 países. Se agregan 9 países: Argentina, Perú, Canadá, Alemania, Irlanda, China, Emiratos Árabes Unidos, Malasia y Tanzania. Por continente: América 17, Europa 20, Asia 16, África 14 y Oceanía 12.

**Países que quedaron fuera y por qué:**
- **Sin feed que responda con ítems:** Venezuela (Efecto Cocuyo 403, Tal Cual vacío, El Pitazo 404), Ecuador (El Universo 404, Primicias vacío), Italia (ANSA en inglés y ANSA Latina, 404), Indonesia (Antara 404, Jakarta Globe 410), Uganda (Nile Post 404, ChimpReports vacío), Fiyi (FBC News y Fiji Village vacíos, Fiji Sun 404) y Samoa (Samoa Observer 404).
- **Feed general, no de sección:** Uruguay (Montevideo Portal: el canal 59 mezcla justicia, economía y sociedad) y Arabia Saudita (Saudi Gazette: el feed 74 mezcla política exterior, energía y sociedad).
- **Desactualizado (más de 3 días) o con muy pocas noticias:** Países Bajos (DutchNews, 20 nov.), Ruanda (KT Press, 25 nov.) y Portugal (The Portugal News traía una sola noticia; Portugal Resident, 25 nov.).
- **Sección que no corresponde a su tema:** Zimbabue (NewsDay Business incluye noticias policiales y judiciales, como BusinessTech en la v2.0).

**Para revisar por el equipo:** South China Morning Post es de Hong Kong; se registró con país "China". Si el equipo prefiere distinguir Hong Kong, basta con cambiar el país del canal en el panel.

## 3. Observaciones que el equipo debe revisar

- **Respuestas cortadas (fuentes 6 y 11): resuelto.** Los feeds de Ciencia de El Mundo y Business de Dawn llegaron cortados a la herramienta de verificación. El 2026-10-18 se abrieron en un navegador: ambos se muestran como árbol XML completo (el navegador los interpreta sin error) y tienen fecha de publicación del 18 y 19 de octubre. El corte era un límite de la herramienta, no del feed.
- **Atributo `length` vacío (fuentes 1 y 2):** los feeds de El Tiempo traen el atributo `length` vacío en sus `enclosure`. No afecta la lectura de títulos, enlaces y fechas.
- **Poco español:** solo América y Europa tienen fuentes en español (4 de 20). No hay medios en español verificables con feeds de sección en los otros continentes.
- **Se pierde Chile:** La Tercera solo se pudo verificar con su feed general; su feed de política devolvió un documento incompleto. Si el equipo quiere un medio chileno, debe encontrar y verificar un feed de sección.
- **Diversidad de medios:** cada continente usa 2 o 3 medios, con 2 fuentes por medio en casi todos los casos. RNZ aporta 3 de las 4 fuentes de Oceanía.

## 4. Feeds descartados

**No verificables:** la herramienta de verificación tenía bloqueado el acceso a estos sitios. Eso no significa que sus feeds no funcionen; si el equipo los prefiere, debe verificarlos en un navegador.
- BBC News, The Guardian, El País, DW en español, France 24 en español, Clarín, Times of India, The Hindu y The Japan News (Yomiuri).

**Verificados pero descartados:**
- Feeds generales de la versión 1.0 de este documento (La Tercera, El Mundo portada, Euronews, Sky News World, Al Jazeera, Dawn portada, Japan Today portada, Arab News, Premium Times portada, AllAfrica últimas noticias, Daily Maverick, The Citizen, ABC Just In y RNZ Pacific): mezclan temas, decisión 3.1 de la versión 1.0.
- Con su ítem más reciente fuera del rango de 3 días: Premium Times Business (12 oct.), ABC Business (14 oct.), AllAfrica Health (3 sep.), AllAfrica Sport (30 sep.), Arab News Saudi Arabia (14 ago.) y SBS News (ago.).
- Otros: El Tiempo Salud (fechas de los ítems en formato ISO 8601 en vez de RFC 822), BusinessTech (cerca de un tercio de sus ítems no son de negocios), SuperSport (devuelve una página HTML, no un feed), feeds de SCMP encontrados (sin publicaciones desde 2019 y 2026-02) y RNZ World (1 solo ítem).

## 5. Estado de uso

Este dataset ya está incorporado como `CANALES_SEED` en `src/scripts/seed.py`, agrupado por canal (43 canales, 79 fuentes y 32 países desde la v3.2). Pendientes del equipo:

1. Aprobar formalmente el dataset (revisión del pull request), contrastando la tabla y las observaciones de la sección 3.
2. Re-verificar las URLs la misma semana en que se ejecute el seed contra una base compartida: los feeds RSS cambian de dirección sin aviso.

## Tabla de control de versiones

| Documento | Versión | Fecha/Sesión | Motivo del cambio |
|---|---|---|---|
| Dataset de fuentes RSS (HU-RSS-009-v2) | v1.0 | 2026-10-18 | Creación. 20 fuentes verificadas en 16 canales, 4 por continente, para cerrar el único punto pendiente de HU-RSS-009 (listado real de fuentes). Deja abiertas la categoría IPTC de los feeds generales y la forma de escribir los continentes. |
| Dataset de fuentes RSS (HU-RSS-009-v2) | v1.1 | 2026-10-18 | Se resuelve el punto de los continentes: con tilde. Sigue pendiente la categoría IPTC de los feeds generales. |
| Dataset de fuentes RSS (HU-RSS-009-v2) | v2.0 | 2026-10-18 | Decisión de equipo: solo feeds de sección. Se reemplazan los 14 feeds generales y 2 de sección para diversificar categorías. Resultado: 20 fuentes en 11 canales, todas con una categoría IPTC exacta, sin cambios en el código ni en HU-RSS-002. No quedan decisiones abiertas; solo la aprobación del equipo y la revisión de las observaciones de la sección 3. |
| Dataset de fuentes RSS (HU-RSS-009-v2) | v2.1 | 2026-10-18 | Se confirman en navegador los feeds 6 (El Mundo Ciencia) y 11 (Dawn Business). Las 20 fuentes quedan verificadas. |
| Dataset de fuentes RSS (HU-RSS-009-v2) | v2.1 (editorial) | 2026-10-29 | Actualización de consistencia (rol Documentación): se corrige el encabezado (decía v2.0 pese a que el historial ya registraba v2.1 y `seed.py` referencia v2.1), y se actualiza el estado y la sección 5 para reflejar que el dataset ya está incorporado a `src/scripts/seed.py` (deja de decir "no copiar hasta aprobar"). La aprobación formal del equipo sigue pendiente. Sin cambios en el dataset. |
| Dataset de fuentes RSS (HU-RSS-009-v2) | v3.0 | 2026-11-29 | Decisión de la PO: más fuentes en Asia, África y Oceanía. Se verificaron 39 feeds candidatos desde el contenedor de la API y se agregan 26 (12 canales nuevos y 6 fuentes en AllAfrica y ABC News): 23 canales y 46 fuentes. Nueva sección 2b con la verificación, los descartados y los puntos a revisar. |
| Dataset de fuentes RSS (HU-RSS-009-v2) | v3.1 | 2026-11-29 | Decisión de la PO: medios conocidos de Chile, México y Brasil, y de Reino Unido y Francia. De Brasil y Francia, solo ediciones en inglés o español. Se verificaron 43 candidatos y se agregan 24 (11 canales): 34 canales y 70 fuentes. Nueva sección 2c. |
| Dataset de fuentes RSS (HU-RSS-009-v2) | v3.2 | 2026-11-29 | Decisión de la PO: una fuente por cada país principal que faltaba, salvo Israel. Se verificaron 55 candidatos de 22 países y se agregan 9 países con una fuente cada uno: 43 canales, 79 fuentes y 32 países. Nueva sección 2d con los países que quedaron fuera y el motivo. |
