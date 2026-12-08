# Decisions

## Open — need the product owner

| # | Question | Options | Recommendation |
|---|---|---|---|

## Taken

| # | Decision | Date |
|---|---|---|
| ~~D-01~~ | Toegankelijkheidscheck works the **C.R.I.S.S.P.** way ([CRISSP.md](../CRISSP.md)): findings, decisions, epics, a failing test first, one commit per item, release notes, the certificate before a deploy. | 2026-11-25 |
| ~~D-02~~ | Eén URL eerst; daarna een site-crawl (zelfde domein, paginalimiet, robots.txt) en geüploade HTML; pdf geparkeerd — MarcelD volgt het advies | 2026-11-25 |
| ~~D-03~~ | Organisaties die moeten voldoen (Digitoegankelijk-register, EAA) en hun redacteuren eerst; ontwikkelaars tweede, met de technische details één uitklapper verder — MarcelD volgt het advies | 2026-11-25 |
| ~~D-04~~ | WCAG 2.2 niveau A + AA, met per succescriterium het EN 301 549-artikel — MarcelD volgt het advies | 2026-11-25 |
| ~~D-05~~ | Automatisch eerst (axe-core in Chromium via Playwright), daarna een begeleide handmatige checklist; nooit 'voldoet' op basis van alleen een automatische scan — MarcelD volgt het advies | 2026-11-25 |
| ~~D-06~~ | Rapport in de app eerst, dan pdf-export; de toegankelijkheidsverklaring pas na de handmatige checks — MarcelD volgt het advies | 2026-11-25 |
| ~~D-07~~ | Nederlands (standaard) en Engels; release notes in beide; UX-rapporten in het Nederlands — MarcelD volgt het advies | 2026-11-25 |
| ~~D-08~~ | Voorlopig lokaal met Docker Compose; online is een later, eigen besluit na de SSRF-bescherming — MarcelD volgt het advies | 2026-11-25 |
| ~~D-09~~ | Backend Python 3.13 + FastAPI + SQLAlchemy/Alembic op PostgreSQL, Playwright + axe-core; frontend Vite + React + TypeScript (Vitest, Testing Library) achter nginx — MarcelD volgt het advies | 2026-11-25 |
| ~~D-10~~ | Python 3.15 voor de backend (venv, image python:3.15-slim, ruff py315); vervangt de 3.13 uit D-09 — MarcelD: "probeer 3.15", bewezen met wheels en groene tests | 2026-11-25 |
| ~~D-11~~ | b) — MarcelD: "Ja graag: de frontend nu naar voren halen, het URL-scherm eerder bouwen". Het URL-scherm gebruikt een gesimuleerde scan, zichtbaar gemarkeerd als proef, tot E2-F1 (veilig ophalen) en E2-F2 (de scan) er zijn; de frontend praat dan via één scanclient die later de echte API aanroept. | 2026-11-25 |
| ~~D-12~~ | c) De journey scant de W3C-demopagina (https://www.w3.org/WAI/demos/bad/before/home.html), een pagina die W3C expres ontoegankelijk maakte om tools te testen. Geen uitzondering in de URL-controle. Een bewuste afwijking van 'journeys scannen alleen eigen testpagina's': alleen voor deze ene pagina. Gevolg: de journey heeft internet nodig en draait alleen in de full run. | 2026-12-08 |
