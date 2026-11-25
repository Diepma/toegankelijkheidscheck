# Referenties — andere WCAG-sites en -checkers

Achtergrond die de product owner aanreikte, met wat we ervan leren. Wat het product verandert, staat als bevinding
in de backlog (F-xx); dit bestand is alleen de bron. Gelezen op 2026-11-25.

## Uitleg

### Atabix — "WCAG uitgelegd" · https://www.atabix.nl/expertises/wcag

**Oordeel van de product owner:** goede site.

- Eén lange pagina met inhoudsopgave: wat digitale toegankelijkheid is, de Wet digitale overheid (Wdo), WCAG, 2.1
  tegenover 2.2, de vier principes, de richtlijnen en succescriteria, de niveaus A/AA/AAA, de nalevingsstatus (A–E), een
  stappenplan voor overheden en de WCAG-audit.
- Toon: spreekt de lezer aan met "je", in gewoon Nederlands, en legt vaktermen kort uit. Geschreven voor beleid en
  management, niet voor ontwikkelaars. Veel marketing (whitepaper, "Word WCAG-proof").
- Woorden die we overnemen: *digitoegankelijk*, *succescriterium*, *richtlijn*, *toegankelijkheidsverklaring*,
  *nalevingsstatus*, *WCAG-audit*.
- Feiten volgens de pagina:
  - Het Besluit digitale toegankelijkheid verwijst naar EN 301 549.
  - Overheden moeten minimaal aan niveau AA voldoen.
  - WCAG 2.2 verscheen op 5 oktober 2023.
  - De nalevingsstatus meet Atabix nog tegen **WCAG 2.1**, terwijl het 2.2 aanraadt (→ F-08).
- De EAA wordt niet genoemd.

**Wat we ervan leren:** dit is de toon en het niveau voor onze helpteksten per succescriterium (D-03). Ook de
koppeling met de wettelijke context nemen we over: Wdo, EN 301 549 en de status A–E.

## Scansites

### Twize — WCAG Quickscan · https://www.twize.nl/wcag/quickscan/

- Eén URL-veld en een knop "Check mijn website". Het resultaat staat er "binnen 30 seconden", wat op een automatische
  scan wijst (afgeleid).
- Categorieën in gewone taal: leesbaarheid en contrast, toetsenbordnavigatie, labels en alt-teksten, een consistente
  structuur, foutmeldingen.
- Je ziet een deel van de resultaten in de browser. **Alle resultaten pas na het achterlaten van je e-mailadres.**
- Geen koppeling aan succescriteria, geen indeling per pagina en geen ernst zichtbaar. Geen score.
- **Geen enkele vermelding van wat een automatische scan niet ziet.**
- Daarna volgt de verkoop van een betaalde volledige audit (WCAG 2.1 A en AA). De pagina noemt de EAA: verplicht
  vanaf 28 juni 2025.

**Wat we ervan leren:**
- Overnemen: één URL, snel een eerste resultaat, en categorieën in gewone taal.
- Vermijden: het volledige resultaat achter een e-mailadres zetten, en zwijgen over de grenzen van een automatische
  scan (→ F-09).

### wcag-check.nl · https://www.wcag-check.nl/

- De pagina gaf bij het ophalen alleen de tekst "WCAG Checker". Waarschijnlijk wordt de inhoud pas in de browser
  opgebouwd (afgeleid), dus er viel niets uit te lezen. Bekijken met een echte browser als we het rapportscherm
  ontwerpen.
- De link stond twee keer in de lijst van de product owner. Was een tweede site bedoeld?

## Browserplugins en tools

Volgens de product owner goed en relevant: **WAVE**, **axe DevTools**, **Lighthouse**, **Accessibility Insights**,
**Siteimprove** en **Pa11y**. Nog niet bekeken. Dat doen we bij het ontwerp van het rapport, vooral hoe ze een
bevinding tonen aan een redacteur en aan een ontwikkelaar.
