# E1 · Het skelet: backend, frontend en de lokale stack

Why: Voordat er één pagina gescand wordt, moeten de drie delen bestaan en bewezen werken: een backend met /api/health,
een frontend achter nginx, en docker-compose die ze samen met PostgreSQL draait — elk met tests, zodat crissp/check.sh
echt iets toetst en het UX-panel iets kan bewandelen.

## E1-F1 · Backend: API, database en scanmotor                                           [doing]
Why        Een backend die antwoordt, met een database per testworker en een scanmotor die bewezen werkt op eigen
           testpagina's — de basis voor de eerste scan.

### E1-F1-01 · FastAPI-backend met /api/health                                           [done]   [S]
Why        Er is nog geen backend; crissp/check.sh slaat alles over en een groene run bewijst niets (F-01).
What       app/backend/ met Python 3.15 (D-10), FastAPI, requirements.txt en requirements-dev.txt (pytest, pytest-cov, pytest-
           xdist, httpx, ruff), ruff-config, Dockerfile; GET /api/health geeft {"status":"ok"} en de versie uit VERSION.
Done when  De stappen backend en backend-lint verschijnen in crissp/check.sh --plan en zijn groen; /api/health antwoordt
           200 met status en versie; het image bouwt.
Tests      unit: health-endpoint (status, versie); lint: ruff
Depends    D-09

### E1-F1-02 · PostgreSQL met een database per testworker                                [done]   [M]
Why        De afspraak eist één PostgreSQL-server met een database per worker; die fixture bestaat nog niet (F-02).
What       SQLAlchemy + Alembic, een eerste migratie (tabel scans: id, url, status, aangemaakt); conftest.py die per
           PYTEST_XDIST_WORKER een database test_gw0… (test_main zonder xdist) maakt op één server, migreert en na
           afloop dropt; /api/health meldt of de database bereikbaar is.
Done when  De tests draaien parallel op één server zonder elkaars rijen te zien; geen test leest een .env of raakt een
           echte database; de migratie loopt heen en terug.
Tests      unit: isolatie tussen workers (een rij in gw0 is niet zichtbaar in gw1), migratie upgrade/downgrade, health
           met en zonder database
Depends    E1-F1-01

### E1-F1-03 · Scanmotor-proef: axe-core in Chromium op eigen testpagina's               [review] [M]
Why        Voordat er een scherm is, moet bewezen zijn dat de motor WCAG-problemen vindt en geen valse meldingen geeft
           op een goede pagina (F-04).
What       Een module die met Playwright (Chromium, headless, gesandboxed) een pagina opent, axe-core met de tags
           wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa draait en de resultaten teruggeeft als lijst (regel,
           succescriterium, elementen, impact) plus de categorie 'nog door een persoon te checken'. Testpagina's in
           app/backend/tests/pages/ (een goede, een met bekende fouten), geserveerd door een lokale server in de
           testrun. Playwright en axe-core met vaste versies; Chromium in het image.
Done when  De foute testpagina geeft precies de verwachte succescriteria (o.a. 1.1.1, 1.4.3, 2.4.4, 4.1.2); de goede
           pagina geeft geen overtredingen; geen test haalt iets van internet.
Tests      unit/integratie: verwachte bevindingen op de foute pagina, geen op de goede; regressie: netwerk buiten
           127.0.0.1 geblokkeerd in de tests
Depends    E1-F1-01, D-04, D-05

## E1-F2 · Frontend: de eerste pagina, tweetalig en zelf toegankelijk                    [todo]
Why        Een startpagina in het Nederlands en Engels die zelf aan WCAG 2.2 AA voldoet, zodat elk later scherm op een
           toegankelijke basis staat.

### E1-F2-01 · Vite + React + TypeScript-frontend achter nginx                           [done]   [S]
Why        Er is nog geen frontend; de frontend-stap slaat zichzelf over (F-01).
What       app/frontend/ met Vite, React, TypeScript, Vitest en Testing Library (npm test), package-lock.json, een
           Dockerfile die bouwt en met nginx serveert, nginx die /api naar de backend doorstuurt. Een startpagina met de
           productnaam, één zin wat het doet en de status van de backend.
Done when  npm test is groen en de stap frontend verschijnt in crissp/check.sh --plan; de startpagina toont de
           backendstatus en een nette melding als de backend niet bereikbaar is.
Tests      unit: startpagina met backend ok, met backend weg (foutmelding met role=status/alert)
Depends    E1-F1-01

### E1-F2-02 · Tweetaligheid NL/EN vanaf de eerste tekst                                 [done]   [S]
Why        Elke tekst moet in het Nederlands en Engels bestaan (D-07); dat later toevoegen is duurder.
What       Een kleine vertaallaag (twee berichtbestanden nl en en), Nederlands als standaard, een taalkeuze die het
           lang-attribuut van html meezet en onthouden wordt.
Done when  Elke sleutel bestaat in beide talen (een test faalt anders); wisselen van taal zet html lang op nl of en; de
           taalkeuze is met het toetsenbord te bedienen.
Tests      unit: volledigheid van de berichtbestanden, taalwissel, lang-attribuut
Depends    E1-F2-01

### E1-F2-03 · De frontend toetst zichzelf op toegankelijkheid                           [review] [S]
Why        Een toegankelijkheidscheck die zelf ontoegankelijk is, verliest zijn gebruikers meteen (principe 3, F-06).
What       Een axe-test op elke gerenderde component in Vitest (jest-axe of vitest-axe) in licht en donker thema;
           landmarks (header, main), één h1, een skiplink, zichtbare focus, contrast-tokens die AA halen.
Done when  De axe-test faalt op een bewust ingebrachte fout (een knop zonder naam) en is groen op de startpagina in
           beide thema's en beide talen.
Tests      unit: axe op de startpagina (licht/donker × nl/en); regressie: knop zonder naam faalt
Depends    E1-F2-01, E1-F2-02

## E1-F3 · De lokale stack: docker-compose en README                                     [todo]
Why        Met één commando draait het geheel op http://127.0.0.1:8080, zodat de product owner en het UX-panel het
           kunnen gebruiken.

### E1-F3-01 · docker-compose: backend, frontend en PostgreSQL op 127.0.0.1:8080         [review] [S]
Why        Het geheel moet met één commando lokaal draaien (D-08), zodat de product owner en het UX-panel het kunnen
           gebruiken.
What       docker-compose.yml met de services backend, frontend en db (PostgreSQL met een volume), poort via APP_PORT
           (standaard 8080) alleen op 127.0.0.1; healthchecks; .env.example met de namen zonder waarden.
Done when  docker compose up geeft op http://127.0.0.1:8080 de startpagina en op /api/health status ok met database ok;
           crissp deploy (lokaal) herbouwt de services en zijn health-check slaagt; niets luistert op 0.0.0.0.
Tests      smoke: health via de stack (/ en /api/health uit deploy.json); structuurtest: poorten alleen op 127.0.0.1,
           geen geheimen in docker-compose.yml
Depends    E1-F1-02, E1-F2-01

### E1-F3-02 · README: wat het is en hoe je het start                                    [review] [S]
Why        Er is geen README.md in de root (F-05); een nieuwe ontwikkelaar of redacteur weet niet wat het product is.
What       README.md in het Nederlands en Engels: wat Toegankelijkheidscheck is en niet is (een automatische scan
           bewijst geen naleving), hoe je het start, de commando's van de checks.
Done when  Een schone clone start met de stappen uit de README; de README noemt de grenzen van een automatische scan.
Tests      handmatig: de stappen op een schone clone; de UX-ronde first-visit kan lopen
Depends    E1-F3-01
