# Léxico de noticias: términos de evento propuestos para el diccionario

**Estado:** Propuesto y cargado en la base de datos local de la PO el 2026-11-12. Los valores siguen pendientes de revisión del equipo.
**Origina en:** PDF de especificaciones §4.2.2 (diccionario de términos indexados, escala de -10 a +10) y HU-SENT-001 (gestión y carga del diccionario). Complementa a `Dataset-diccionario-inicial.md`.
**Archivo de datos:** `src/scripts/data/lexico_noticias_propuesto.csv` (302 términos: 150 en inglés y 152 en español; 236 de la v1.0 y 66 de conducta política de la v1.2) y `src/scripts/data/lexico_candidatas_2026-11-29.csv` (156 términos de la v1.3, sección 7).
**Versión del documento:** v1.3.

## 1. Por qué hace falta

El diccionario inicial viene de AFINN-en-165, un léxico armado para textos de redes sociales. Es fuerte en adjetivos y expresiones de opinión (*outstanding*, *awful*), pero débil en las palabras que en una noticia cargan el tono: los **sustantivos y verbos de evento** (*earthquake*, *hostage*, *ceasefire*, *inflation*, *vaccine*).

Medición del 2026-11-11, con el mínimo de 3 términos (HU-SENT-007-v4) sobre 2.251 noticias guardadas: 864 con humor, 908 con menos de 3 términos, 465 sin ningún término y 14 excluidas por la lista. El 61 % de las noticias queda sin humor por falta de términos. Además, el español tiene 8 veces menos términos que el inglés.

## 2. Criterios usados para la propuesta

1. **Solo términos nuevos.** Se descartaron automáticamente los que ya están en `diccionario_seed.csv` (más de 80 de la lista original ya existían, como *famine*, *recession* o *corrupción*). Sus valores actuales no se tocan.
2. **Misma escala que el diccionario base.** Valores pares de -10 a +10, igual que AFINN × 2, para que los términos nuevos y los existentes sean comparables. Criterio de intensidad propuesto:
   - **±2**: tono leve o técnico (*tariff*, *treatment*, *reforma*).
   - **±4**: tono claro (*inflation*, *tregua*, *vacuna*).
   - **±6**: hecho grave o muy positivo (*earthquake*, *despido*, *reencuentro*).
   - **±8**: hecho con víctimas o daño severo (*airstrike*, *sobredosis*, *tsunami*).
   - **±10**: crímenes masivos o extremos (*genocide*, *masacre*, *femicidio*).
3. **Forma base.** El texto de la noticia se lematiza y el diccionario no (ADR-003, punto 6), así que se usa singular e infinitivo: "inundaciones" coincide con "inundación". Hay 4 plurales agregados a propósito (*shootings*, *balaceras*, *emboscadas*, *represalias*) porque spaCy no lleva esas formas al singular correcto. Ninguno se cuenta doble, por la regla de un concepto por lema (ADR-003 v1.6).
4. **Frases sin solapamiento.** Una frase cuyas palabras ya son términos contaría dos veces lo mismo, así que se descartaron *ayuda humanitaria*, *medalla de oro*, *ataque aéreo* y *crimen de guerra*. Quedan *alto el fuego*, *golpe de estado*, *trata de personas*, *derramamiento de sangre* y *ola de calor*.
5. **Fuera las palabras ambiguas.** No se incluyen palabras que cambian de sentido según el contexto, porque subirían la cobertura con errores (como *loss* en *weight loss*):
   - En inglés: *record*, *deal*, *strike*, *storm*, *crash*, *surge*, *soar*, *boom*, *default*, *execution*, *occupation*.
   - En español: *cura* (sanar o sacerdote), *temporal* (tormenta o pasajero), *tratado* (acuerdo o participio de tratar), *escalada*, *embargo*, *militante*.
6. **Sesgo negativo esperado.** 163 términos negativos y 73 positivos. Refleja que las noticias de eventos son mayormente negativas, y el equipo debe tenerlo presente al interpretar el humor global.
7. **Política: se evalúan las conductas, nunca a los actores ni las ideologías.** Decisión de la PO del 2026-11-12. Una noticia política tiene humor negativo cuando informa una conducta dañina, sin importar quién la cometa: corrupción, fraude, abuso de poder, autoritarismo, censura, represión o discurso de odio, venga de un gobierno o partido de izquierda, de derecha o de cualquier otro signo. Por eso:
   - **Entran** las palabras que nombran la conducta: *nepotismo*, *cohecho*, *lavado de dinero*, *xenofobia*, *dictadura*, *impunidad*, *desinformación*. También algunas de buena gobernanza: *transparencia*, *probidad*, *rendición de cuentas*.
   - **Nunca entran** las etiquetas de actores o ideologías, ni con valor positivo ni negativo: *izquierda*, *derecha*, *progresista*, *conservador*, *liberal*, *socialista*, *comunista*, *demócrata*, *republicano*, *populista*, *nacionalista*, nombres de partidos o de políticos. Darles valor haría que el mapa tome partido.
   - **Punto a decidir:** el diccionario base (AFINN) trae *fascist* en -4. Se usa más como acusación que como descripción de un hecho. Se propone revisarlo con esta regla y, si el equipo lo confirma, borrarlo desde Administración → Diccionario.
   - Las frases que repetirían un término existente se descartaron por la regla del punto 4. Por ejemplo, *discurso de odio* ya suma por *odio* y *fraude electoral* por *fraude*.
   - Se descartaron por ambiguas *surveillance* (también vigilancia sanitaria) y *purge* / *purga* (también de datos).

## 3. Cómo revisarlo (equipo)

1. Revisen el valor de cada término en las tablas de la sección 6 (o en el CSV). Cambien el valor o borren la fila si no están de acuerdo. **Los valores son una propuesta, no un valor definitivo.**
2. Verifiquen que inglés y español tengan valores coherentes entre sí (por ejemplo, *earthquake* y *terremoto*, los dos en -6). Cuando el inglés ya estaba en el diccionario base, el español propuesto usa su mismo valor: *medalla* +6 (*medal*), *campeón* +4 (*champion*), *tumor* -4, *brote* -4 (*outbreak*), *innovación* +2.
   - **Punto a decidir:** AFINN tiene *cancer* en -2, un valor bajo para noticias. Se dejó *cáncer* también en -2 por coherencia; si el equipo lo sube, debe cambiar los dos desde Administración → Diccionario.
3. Agreguen las palabras frecuentes de sus feeds que falten, con los mismos criterios.
4. Validen después de cargar: revisen 30 a 40 noticias en "¿Por qué…?" y confirmen que el humor tiene sentido.

## 4. Cómo cargarlo (una vez revisado)

```powershell
docker compose exec api python -m scripts.seed_diccionario scripts/data/lexico_noticias_propuesto.csv
```

La carga omite los términos que ya existen, así que se puede repetir, y marca las noticias calculadas por diccionario para recálculo (HU-SENT-001). El barrido las recalcula en su próxima ejecución. Después, presionen **Actualizar** en Parámetros → Cobertura para medir el efecto. También se pueden agregar términos uno por uno desde Administración → Diccionario.

## 5. Ampliación guiada por los datos (`scripts/candidatos_diccionario.py`)

Resultado de la carga del léxico (2026-11-12, mínimo 3): las noticias con humor pasaron de 864 a 964. Siguen 413 sin términos y 860 con menos de 3. Para la siguiente ampliación, el script lista las palabras que más aparecen en esas noticias y que no están en el diccionario. No modifica nada: solo informa.

```powershell
docker compose exec api python -m scripts.candidatos_diccionario --top 60 --salida candidatas.csv
docker compose cp api:/tmp/candidatas.csv .
```

- **noticias:** en cuántas noticias sin humor aparece la palabra.
- **recupera:** cuántas de ellas tienen exactamente un término menos que el mínimo, es decir, cuántas tendrían humor si se agrega esa palabra. El ranking se ordena por esta columna.
- Se descartan palabras vacías, números, palabras de menos de 3 letras, las que ya son términos y las que nunca aparecen en minúscula, que casi siempre son nombres propios.
- El CSV trae la columna `valor_propuesto` vacía. El equipo la completa solo para las palabras con tono claro y descarta las neutras o ambiguas, con los criterios de la sección 2.

## 6. Términos propuestos

### Desastres y clima (22 en inglés, 22 en español)

| Inglés | Valor | Español | Valor |
|---|---|---|---|
| aftershock | -4 | aluvión | -6 |
| avalanche | -6 | apagón | -4 |
| blackout | -4 | avalancha | -6 |
| blizzard | -4 | ciclón | -6 |
| cyclone | -6 | damnificado | -6 |
| deforestation | -4 | deforestación | -4 |
| displaced | -4 | derrame | -4 |
| drought | -4 | desplazado | -4 |
| earthquake | -6 | erupción | -4 |
| eruption | -4 | escasez | -4 |
| flood | -6 | escombro | -4 |
| heatwave | -4 | evacuación | -4 |
| hurricane | -6 | evacuar | -4 |
| landslide | -6 | huracán | -6 |
| mudslide | -6 | inundación | -6 |
| rubble | -4 | ola de calor | -4 |
| spill | -4 | sequía | -4 |
| tornado | -6 | sismo | -6 |
| tsunami | -8 | terremoto | -6 |
| typhoon | -6 | tifón | -6 |
| wildfire | -6 | tornado | -6 |
| wreckage | -6 | tsunami | -8 |

### Conflicto y seguridad (36 en inglés, 32 en español)

| Inglés | Valor | Español | Valor |
|---|---|---|---|
| airstrike | -8 | alto el fuego | +4 |
| ambush | -6 | apuñalamiento | -8 |
| armistice | +4 | armisticio | +4 |
| bloodshed | -8 | asedio | -6 |
| bombing | -8 | atrocidad | -10 |
| ceasefire | +4 | balacera | -6 |
| coup | -6 | balaceras | -6 |
| crackdown | -6 | bombardeo | -8 |
| detainee | -4 | derramamiento de sangre | -8 |
| disarmament | +2 | desarme | +2 |
| explosion | -6 | emboscada | -6 |
| genocide | -10 | emboscadas | -6 |
| gunfire | -6 | explosión | -6 |
| gunman | -6 | extremista | -6 |
| hostage | -6 | genocidio | -10 |
| insurgency | -6 | golpe de estado | -6 |
| insurgent | -4 | hostilidad | -6 |
| liberation | +4 | insurgencia | -6 |
| massacre | -10 | insurgente | -4 |
| militia | -4 | liberación | +4 |
| missile | -4 | masacre | -10 |
| peacekeeping | +2 | milicia | -4 |
| persecution | -6 | misil | -4 |
| reconciliation | +4 | pistolero | -6 |
| refugee | -4 | reconciliación | +4 |
| retaliation | -4 | refugiado | -4 |
| sanction | -4 | represalia | -4 |
| shelling | -8 | represalias | -4 |
| shooting | -6 | sanción | -4 |
| shootings | -6 | tiroteo | -6 |
| siege | -6 | trata de personas | -6 |
| stabbing | -8 | tregua | +4 |
| trafficking | -6 |  |  |
| treaty | +4 |  |  |
| truce | +4 |  |  |
| wounded | -6 |  |  |

### Economía (15 en inglés, 10 en español)

| Inglés | Valor | Español | Valor |
|---|---|---|---|
| austerity | -4 | arancel | -2 |
| downturn | -4 | austeridad | -4 |
| hiring | +2 | desaceleración | -4 |
| inflation | -4 | despido | -6 |
| investment | +2 | estanflación | -6 |
| layoff | -6 | inflación | -4 |
| plunge | -4 | inversión | +2 |
| rebound | +4 | recuperación | +4 |
| recovery | +4 | repunte | +4 |
| slump | -4 | subsidio | +2 |
| stagflation | -6 |  |  |
| subsidy | +2 |  |  |
| tariff | -2 |  |  |
| tumble | -4 |  |  |
| upturn | +4 |  |  |

### Salud (16 en inglés, 19 en español)

| Inglés | Valor | Español | Valor |
|---|---|---|---|
| cholera | -6 | brote | -4 |
| cure | +6 | cáncer | -2 |
| ebola | -8 | cólera | -6 |
| epidemic | -6 | desnutrición | -6 |
| eradication | +2 | epidemia | -6 |
| immunization | +4 | erradicación | +2 |
| malnutrition | -6 | infección | -4 |
| measles | -4 | inmunización | +4 |
| mortality | -4 | mortalidad | -4 |
| overdose | -8 | pandemia | -6 |
| pandemic | -6 | remisión | +6 |
| remission | +6 | sarampión | -4 |
| treatment | +2 | sobredosis | -8 |
| vaccination | +4 | tratamiento | +2 |
| vaccine | +4 | tumor | -4 |
| virus | -4 | vacuna | +4 |
|  |  | vacunación | +4 |
|  |  | virus | -4 |
|  |  | ébola | -8 |

### Sociedad y política (12 en inglés, 16 en español)

| Inglés | Valor | Español | Valor |
|---|---|---|---|
| arson | -6 | acoso | -6 |
| bribery | -6 | censura | -4 |
| censorship | -4 | contrabando | -4 |
| discrimination | -6 | deportación | -4 |
| femicide | -10 | desalojo | -4 |
| homelessness | -6 | desigualdad | -4 |
| inequality | -4 | destitución | -4 |
| looting | -6 | discriminación | -6 |
| repression | -6 | femicidio | -10 |
| resignation | -2 | feminicidio | -10 |
| unrest | -4 | malversación | -6 |
| vandalism | -4 | narcotráfico | -6 |
|  |  | renuncia | -2 |
|  |  | represión | -6 |
|  |  | saqueo | -6 |
|  |  | vandalismo | -4 |

### Logros y noticias positivas (18 en inglés, 18 en español)

| Inglés | Valor | Español | Valor |
|---|---|---|---|
| aid | +4 | beca | +4 |
| championship | +4 | campeonato | +4 |
| conservation | +2 | campeón | +4 |
| discovery | +4 | conservación | +2 |
| graduation | +4 | descubrimiento | +4 |
| inauguration | +2 | donación | +4 |
| inclusion | +2 | graduación | +4 |
| milestone | +4 | inclusión | +2 |
| rebuild | +4 | innovación | +2 |
| reconstruction | +2 | medalla | +6 |
| reform | +2 | reconstrucción | +2 |
| relief | +4 | reconstruir | +4 |
| renewable | +2 | reencuentro | +6 |
| restoration | +2 | reforma | +2 |
| reunion | +4 | renovable | +2 |
| reunite | +6 | restauración | +2 |
| scholarship | +4 | solidaridad | +4 |
| volunteer | +2 | voluntario | +2 |
### Conducta política y discurso de odio (31 en inglés, 35 en español)

| Inglés | Valor | Español | Valor |
|---|---|---|---|
| accountability | +4 | amiguismo | -6 |
| antisemitism | -8 | anticorrupción | +4 |
| authoritarian | -6 | antisemitismo | -8 |
| authoritarianism | -6 | autoritario | -6 |
| bipartisan | +2 | autoritarismo | -6 |
| consensus | +2 | chantaje | -6 |
| cronyism | -6 | cleptocracia | -8 |
| dictator | -6 | clientelismo | -6 |
| dictatorship | -8 | cohecho | -6 |
| disinformation | -6 | colusión | -6 |
| embezzle | -6 | compra de votos | -6 |
| extortion | -6 | consenso | +2 |
| gerrymandering | -4 | desinformación | -6 |
| homophobia | -8 | dictador | -6 |
| impunity | -6 | dictadura | -8 |
| incitement | -6 | encubrimiento | -6 |
| indictment | -4 | extorsión | -6 |
| influence peddling | -6 | homofobia | -8 |
| islamophobia | -8 | impunidad | -6 |
| kleptocracy | -8 | imputación | -4 |
| lawbreaking | -4 | incitación | -6 |
| misogyny | -8 | intimidación | -4 |
| money laundering | -6 | islamofobia | -8 |
| nepotism | -6 | lavado de dinero | -6 |
| probity | +4 | misoginia | -8 |
| transparency | +4 | nepotismo | -6 |
| transphobia | -8 | peculado | -6 |
| vote buying | -6 | prevaricación | -6 |
| voter suppression | -6 | probidad | +4 |
| whistleblower | +2 | propaganda | -4 |
| xenophobia | -8 | rendición de cuentas | +4 |
|  |  | transfobia | -8 |
|  |  | transparencia | +4 |
|  |  | tráfico de influencias | -6 |
|  |  | xenofobia | -8 |

## 7. Segunda ampliación guiada por los datos (2026-11-29)

**Archivo:** `src/scripts/data/lexico_candidatas_2026-11-29.csv` (156 términos: 39 en inglés y 117 en español). Cargado en la base local de la PO el 2026-11-29. Los valores son una propuesta pendiente de revisión del equipo.

**De dónde salen.** Se corrió `scripts/candidatos_diccionario.py --top 150` sobre 2.020 noticias sin humor por falta de términos (mínimo 3); 601 tenían 2 términos y les faltaba uno solo. El ranking tenía 6.894 palabras. Igual que en la v1.2, las más frecuentes eran neutras (*say*, *new*, *year*, *gobierno*, *election*, *presidente*) y no se incluyeron: darles valor solo agrega ruido. Se eligieron a mano, entre las palabras que aparecen en al menos 3 noticias, solo las de tono claro, con los criterios de la sección 2:

- **Escala:** valores pares de -10 a +10, iguales que AFINN × 2 y el resto del léxico.
- **Criterio 7 (conductas, no actores):** no entran *demócrata*, *republicano*, *ultraderecha*, *izquierda*, *conservador* ni *liberal*, aunque estaban entre las candidatas más frecuentes. Sí entran conductas: *blanqueo*, *irregularidad*, *incumplimiento*, *polémica*.
- **Ambiguas, descartadas:** *beat* (ganar o golpear), *fall* (caer u otoño), *surge*, *tráfico* (vehicular o de drogas), *fallo* (error o sentencia), *sueño*, *boom* (auge o explosión), *rally*.
- **Lemas mal formados por spaCy, descartados:** *ciberataqu* e *inimaginabl*. Las palabras en español se cargan con tilde (*caída*, *conmoción*); la búsqueda no distingue tildes.
- **Cota de recuperación:** sumando la columna *recupera* de las palabras elegidas, a lo más 274 de las 601 noticias a un término del mínimo. Es una cota superior: hay noticias que cuentan para varias palabras.

**Puntos a revisar por el equipo:** *disparar* (-4: "disparar un arma" y también "los precios se disparan"; en ambos casos el tono es negativo), *infiel* e *infidelidad* (-4, frecuentes en notas de farándula), *demencia* (-4) y *morir* (-6).

**Resultado (2026-11-29, mínimo 3, con modelo de ML activo, HU-SENT-002-v5).** Tras la carga se recalcularon 4.757 noticias: 2.465 (52 %) con humor por diccionario, 2.260 (47,5 %) completadas por el modelo de ML y 32 excluidas por la lista. El modelo reentrenado con las 2.465 noticias del diccionario bajó su error (MAE) de 1,33 a **1,23**, frente a 1,96 de predecir siempre la media (−37 %, antes −33 %). No es posible comparar con exactitud contra las 2.020 noticias sin humor de antes, porque entre ambas mediciones cambió el total de noticias (capturas nuevas y purgado).

| Categoría | Inglés | Español |
|---|---|---|
| Conflicto y seguridad | *seize* (-2), *spy* (-2), *blast* (-4), *knife* (-4), *hack* (-4), *hacker* (-4) | *lastimar* (-6), *atacar* (-6), *bomba* (-6), *explosivo* (-4), *disparar* (-4), *arma* (-4), *golpe* (-4), *golpear* (-4), *batalla* (-4), *destrozar* (-6), *vandálico* (-6), *robo* (-6), *criminal* (-6), *delincuente* (-6), *pandilla* (-4), *droga* (-4), *narcótico* (-4), *cautiverio* (-6), *ciberataque* (-6), *espionaje* (-4), *infligir* (-4), *despojar* (-4), *recrudecer* (-4) |
| Conducta política | *allege* (-2), *allegedly* (-2), *probe* (-2), *scrutiny* (-2), *backlash* (-4) | *presunto* (-2), *sospecha* (-4), *falso* (-4), *irregularidad* (-4), *incumplimiento* (-4), *ilegalmente* (-4), *blanqueo* (-6), *polémica* (-4), *polémico* (-4), *controversia* (-4), *criticar* (-4), *crítica* (-4), *denunciar* (-4), *impopular* (-4), *salpicar* (-2), *dimitir* (-2), *dimisión* (-2), *rechazar* (-2), *reclamar* (-2), *presión* (-2), *detener* (-2), *filtración* (-2) |
| Economía | *recover* (+4), *decline* (-2), *shrink* (-2), *hike* (-2), *expensive* (-2), *closure* (-2), *shut* (-2) | *caída* (-4), *desplomar* (-4), *impago* (-4), *multa* (-4), *retroceso* (-4), *auge* (+4), *asequible* (+2) |
| Sociedad | *festival* (+4), *holiday* (+2), *anniversary* (+2), *cooperation* (+2), *partnership* (+2), *assure* (+2), *concern* (-4), *challenging* (-2), *incident* (-2), *lose* (-4), *blow* (-2), *dismiss* (-2) | *positivo* (+4), *confianza* (+4), *alivio* (+4), *bienestar* (+4), *disfrutar* (+4), *fiesta* (+4), *amistad* (+4), *agradecer* (+4), *emotivo* (+4), *promesa* (+2), *aliado* (+2), *proteger* (+2), *favorito* (+2), *afectar* (-2), *afectado* (-2), *enfrentar* (-2), *obligar* (-2), *perder* (-4), *sufrir* (-4), *problema* (-4), *dificultad* (-4), *difícil* (-4), *error* (-4), *falla* (-4), *malo* (-4), *tensión* (-4), *urgencia* (-4), *alerta* (-4), *alertar* (-2), *advertir* (-2), *advertencia* (-2), *conmoción* (-4), *sacudir* (-4), *hundir* (-4), *revés* (-4), *debacle* (-6), *decepcionante* (-6), *insostenible* (-4), *atrapado* (-4), *retraso* (-2), *suspender* (-2), *suspensión* (-2), *abandonar* (-2), *duda* (-2), *deficiencia* (-4), *anomalía* (-2), *infidelidad* (-4), *infiel* (-4), *grosería* (-4) |
| Salud | — | *demencia* (-4), *síntoma* (-2), *morir* (-6) |
| Logros y noticias positivas | *resilience* (+4), *historic* (+2), *comeback* (+4), *debut* (+2), *shine* (+4), *enhance* (+2), *renew* (+2), *ambition* (+2) | *premio* (+4), *milagro* (+4), *ídolo* (+4), *honrar* (+4), *triunfal* (+6), *vencedor* (+4), *mejorar* (+4), *oportunidad* (+4), *solución* (+4), *rescatar* (+4), *valioso* (+4), *fortalecer* (+4), *reconocimiento* (+4) |
| Desastres y clima | *storm* (-4) | — |

**Carga:**

```powershell
docker compose cp .\src\scripts\data\lexico_candidatas_2026-11-29.csv api:/tmp/lexico_candidatas.csv
docker compose exec api python -m scripts.seed_diccionario /tmp/lexico_candidatas.csv
```

Desde HU-SENT-006-v3 el barrido recalcula todas las noticias marcadas en una sola ejecución, y entrenar un modelo nuevo recalcula de inmediato las noticias que decide el modelo; ya no hace falta correr el recálculo a mano.

## Tabla de control de versiones

| Versión | Fecha/Sesión | Motivo del cambio |
|---|---|---|
| v1.0 | 2026-11-12 | Creación a pedido de la PO tras medir la cobertura con mínimo 3 (61 % de noticias sin humor por falta de términos). 236 términos de evento en 6 categorías, con valores propuestos pendientes de revisión del equipo. Se agrega al script `seed_diccionario` la opción de cargar otro CSV y pruebas de validez del léxico en `test_seed_diccionario.py`. |
| v1.1 | 2026-11-12 | Se registra el resultado de la carga (864 → 964 noticias con humor) y se agrega la sección 5 con el script de palabras candidatas (`scripts/candidatos_diccionario.py`, con pruebas en `test_candidatos_diccionario.py`). Las tablas de términos pasan a la sección 6. |
| v1.2 | 2026-11-12 | Decisión de la PO: las noticias políticas se evalúan por las conductas (corrupción, autoritarismo, discurso de odio…) y nunca por el actor o la ideología. Se agrega el criterio 7 y la categoría "Conducta política y discurso de odio" con 66 términos nuevos (el CSV pasa a 302). Se marca para revisión *fascist* (-4) del diccionario base. Hallazgo del script de candidatas: las 60 palabras más frecuentes en las noticias sin humor son neutras (*say*, *election*, *gobierno*), así que gran parte de esas noticias no tiene humor porque su tono es informativo, no porque falten términos. |
| v1.3 | 2026-11-29 | Segunda ampliación guiada por `candidatos_diccionario.py`: 156 términos (39 en inglés, 117 en español) en `lexico_candidatas_2026-11-29.csv`, elegidos a mano entre 6.894 candidatas con los criterios de la sección 2 (sin etiquetas de actores, sin ambiguas). Resultado: 52 % de las noticias con humor por diccionario y el resto completado por el modelo de ML; MAE del modelo de 1,33 a 1,23. Nueva sección 7. Decisión de la PO del 2026-11-29. |
