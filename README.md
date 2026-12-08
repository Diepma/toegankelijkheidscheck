# Toegankelijkheidscheck

*[English below](#english)*

## Nederlands

Toegankelijkheidscheck toetst webpagina's aan **WCAG 2.2, niveau A en AA**, en zegt in gewone taal wat er mis is,
voor wie dat een probleem is en hoe je het oplost — met bij elk succescriterium het bijbehorende artikel uit
**EN 301 549**. Het is gemaakt voor organisaties die moeten voldoen (overheden in het Digitoegankelijk-register,
bedrijven onder de European Accessibility Act) en hun redacteuren; de technische details (regel, selector,
HTML-fragment) staan voor ontwikkelaars één uitklapper verder.

### Wat het niet is

Een automatische scan vindt maar een deel van de problemen. Veel succescriteria kan alleen een mens beoordelen:
of een alt-tekst klopt, of de volgorde logisch is, of een foutmelding begrijpelijk is. **Een automatische scan zegt
dus nooit dat een pagina voldoet**, en Toegankelijkheidscheck geeft geen score die dat suggereert. Wat nog door een
persoon gecontroleerd moet worden, staat altijd in het rapport.

### Waar het nu staat (0.1.0)

Het skelet staat: backend (FastAPI, PostgreSQL), frontend (React) en de lokale stack. Het URL-scherm scant echt
(axe-core in Chromium, via de scan-API) en toont daarna het rapport: de problemen per succescriterium, het
ernstigste eerst, met uitleg en oplossing, de technische details één uitklapper verder, en wat een persoon nog moet
checken. Een PDF-export volgt. Zie
[CHANGELOG.md](CHANGELOG.md).

### Starten

Nodig: Docker (Docker Desktop of Docker Engine met Compose).

```bash
cp .env.example .env
```

Zet in `.env` een lang willekeurig wachtwoord bij `DB_PASSWORD`, bijvoorbeeld de uitkomst van `openssl rand -hex 24`.
Is poort 8081 al bezet, zet dan `APP_PORT` op een andere poort. Dan:

```bash
docker compose up -d --build
```

Open **http://127.0.0.1:8081** (of de poort uit `APP_PORT`). De app is alleen op deze computer bereikbaar.
Stoppen met `docker compose down`; de database blijft bewaard in een Docker-volume.

### Ontwikkelen en testen

| Commando | Wat het doet |
|---|---|
| `crissp/check.sh --plan` | Laat zien wat er veranderd is en wat een check zou draaien |
| `crissp/check.sh` | Draait alleen wat de wijzigingen kunnen raken |
| `crissp/check-all.sh` | De volledige run |

De backendtests starten hun eigen PostgreSQL-container, dus Docker moet draaien. De scan-tests hebben Chromium
nodig, eenmalig per machine: `python -m playwright install chromium-headless-shell` in de backend-venv, en met sudo
`apt-get install libatomic1 libnss3 libnspr4 libasound2t64` en `app/backend/.venv/bin/python -m playwright install-deps chromium`. De frontendtests draaien met
Node 24 (`npm test` in `app/frontend`). Hoe er gewerkt wordt, staat in [crissp/CLAUDE.md](crissp/CLAUDE.md).

---

## English

Toegankelijkheidscheck checks web pages against **WCAG 2.2, level A and AA**, and says in plain words what is wrong,
for whom it is a problem and how to fix it — with the matching **EN 301 549** clause for every success criterion. It
is made for organisations that must comply (government bodies in the Dutch Digitoegankelijk register, companies under
the European Accessibility Act) and their content editors; the technical detail (rule, selector, HTML fragment) is
one fold away for developers.

### What it is not

An automatic scan finds only part of the problems. Many success criteria can only be judged by a person: whether an
alt text is right, whether the order makes sense, whether an error message is understandable. **So an automatic scan
never says a page complies**, and Toegankelijkheidscheck gives no score that suggests it does. What a person still
has to check is always in the report.

### Where it stands (0.1.0)

The skeleton is in place: backend (FastAPI, PostgreSQL), frontend (React) and the local stack. The URL screen scans
for real (axe-core in Chromium, through the scan API) and then shows the report: the issues per success criterion,
most severe first, with an explanation and a fix, the technical detail one fold away, and what a person still has to
check. A PDF export comes next. See
[CHANGELOG.md](CHANGELOG.md).

### Starting

You need Docker (Docker Desktop, or Docker Engine with Compose).

```bash
cp .env.example .env
```

In `.env`, set `DB_PASSWORD` to a long random string, for example the output of `openssl rand -hex 24`. If port 8081
is taken, set `APP_PORT` to another port. Then:

```bash
docker compose up -d --build
```

Open **http://127.0.0.1:8081** (or the port in `APP_PORT`). The app is reachable only on this computer. Stop it with
`docker compose down`; the database is kept in a Docker volume.

### Developing and testing

| Command | What it does |
|---|---|
| `crissp/check.sh --plan` | Shows what changed and what a check would run |
| `crissp/check.sh` | Runs only what the changes can affect |
| `crissp/check-all.sh` | The full run |

The backend tests start their own PostgreSQL container, so Docker must be running. The scan tests need Chromium,
once per machine: `python -m playwright install chromium-headless-shell` in the backend venv, and with sudo
`apt-get install libatomic1 libnss3 libnspr4 libasound2t64` and `app/backend/.venv/bin/python -m playwright install-deps chromium`. The frontend tests run on Node 24
(`npm test` in `app/frontend`). How the work is done is in [crissp/CLAUDE.md](crissp/CLAUDE.md).
