# Findings — observations collected while working

Collected while working. Each becomes (part of) a backlog item or is closed with a reason.

| # | Seen | Observation | Goes to |
|---|---|---|---|
| F-01 | crissp init, repository (2026-11-25) | Er is nog geen productcode: app/backend/, app/frontend/ en docker-compose.yml ontbreken. Elke stap van suites.json slaat zichzelf over (when), dus een groene crissp/check.sh bewijst nu alleen dat de checks zelf werken. | E1-F1-01, E1-F2-01, E1-F3-01 |
| F-02 | crissp/CLAUDE.md, Testing (2026-11-25) | De afspraak eist één PostgreSQL-server met een database per testworker (test_gw0…, test_main), maar er is nog geen conftest.py die die databases maakt, migreert en dropt. | E1-F1-02 |
| F-03 | D-02 en D-08, ontwerp van de scan (2026-11-25) | De backend gaat URL's ophalen die een persoon intypt (SSRF-risico): zonder bescherming kan een scan 127.0.0.1, 169.254.169.254 (cloud-metadata), privénetwerken, file:// of een redirect daarheen bereiken. Er is nog geen beveiligingstest voor die vertrouwensgrens; ook Chromium zelf volgt redirects en laadt subresources. | de epic van de eerste scan (na E1); voorwaarde voor heroverweging van D-08 |
| F-04 | D-04 en D-05, ontwerp van de scanmotor (2026-11-25) | Niets bewijst nog dat axe-core met de gekozen tags (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa) de verwachte succescriteria vindt en geen valse meldingen geeft; de koppeling regel → succescriterium → EN 301 549-artikel bestaat nog niet. | E1-F1-03 (de motor); de koppeling naar EN 301 549 in de epic van de eerste scan |
| F-05 | repository root (2026-11-25) | Er is geen README.md: niemand ziet wat Toegankelijkheidscheck is, hoe je het start of wat een automatische scan niet bewijst. CRISSP.md noemt README.md als vast artefact. | E1-F3-02 |
| F-06 | PLAN.md principe 3, uxsuite/PRINCIPLES.md 8 (2026-11-25) | Er is nog geen test die bewijst dat Toegankelijkheidscheck zelf aan WCAG 2.2 AA voldoet; zonder die test kan het product zijn eigen norm breken zonder dat een run faalt. | E1-F2-03 |
| F-07 | crissp/deploy/README.md en deploy.json (2026-11-25) | De deploy-README noemt crissp/deploy/check.sh, tests/, requirements.txt en .env.production.example, en deploy.json verwijst naar crissp/deploy/.env.production.example; geen van die bestanden staat in de repository. Het clusterdeel van deploy.json heeft bewust nog voorbeeldwaarden (D-08). | D-08 (wanneer online heroverwogen wordt); te controleren met crissp repair |
