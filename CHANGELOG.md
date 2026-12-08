# Release notes

Wat er veranderde voor de mensen die Toegankelijkheidscheck gebruiken, nieuwste eerst; elke regel in het Nederlands en
in het Engels. / What changed for the people who use Toegankelijkheidscheck, newest first; every line in Dutch and in
English. One entry per version (the version is in `VERSION`).

## 0.1.0 — unreleased

- NL: Een lang gescand adres past op een smal scherm (320 pixels): in de voortgangsmelding, in 'Gescand: …' en in de
  knoppen voor de details breekt het af in plaats van de pagina zijwaarts te laten schuiven.
  EN: A long scanned address fits a narrow screen (320 pixels): in the progress message, in 'Scanned: …' and in the
  buttons for the details it breaks instead of pushing the page sideways.
- NL: Er is een eerste handleiding, 'Een pagina scannen', in het Nederlands en het Engels, stap voor stap met
  schermafbeeldingen in licht en donker. Ze is tegelijk een test die de echte app bedient, zodat de handleiding klopt
  met wat je ziet.
  EN: There is a first guide, 'Scan a page', in Dutch and English, step by step with screenshots in light and dark. It
  is also a test that drives the real app, so the guide matches what you see.
- NL: De app staat lokaal standaard op http://127.0.0.1:8081 (was 8080, die poort is vaak al bezet). Een andere
  poort kies je nog steeds met `APP_PORT` in `.env`.
  EN: Locally the app now answers on http://127.0.0.1:8081 by default (was 8080, a port that is often taken already).
  You still choose another port with `APP_PORT` in `.env`.
- NL: Een scan werkt nu ook in de lokale Docker-stack. Chromium houdt daarbij zijn eigen sandbox rond de gescande
  pagina: de backend krijgt het standaard beveiligingsprofiel van Docker met alleen de toestemming die die sandbox
  nodig heeft, niet meer.
  EN: A scan now works in the local Docker stack too. Chromium keeps its own sandbox around the scanned page: the
  backend gets Docker's default security profile with only the permission that sandbox needs, nothing more.
- NL: Op een smal scherm (320 pixels) of sterk ingezoomd past de pagina weer in de breedte: de lange titel breekt af
  in plaats van de pagina zijwaarts te laten schuiven.
  EN: On a narrow screen (320 pixels) or zoomed in far, the page fits its width again: the long title breaks instead
  of making the page scroll sideways.
- NL: Na de scan lees je het rapport. Bovenaan hoeveel problemen er zijn, bij hoeveel succescriteria, hoeveel criteria
  een persoon nog moet checken, en dat een automatische scan nooit bewijst dat een pagina toegankelijk is. Daaronder
  de problemen per succescriterium, het ernstigste eerst (ernst in een woord en met punten, niet alleen in kleur), met
  wat het betekent, voor wie het een probleem is, hoe je het oplost, of het werk is voor de redacteur of de
  ontwikkelaar, het EN 301 549-artikel en of het criterium nieuw is in WCAG 2.2. De axe-regel, het aantal keer, de
  selector en het HTML-fragment staan één uitklapper verder, altijd als tekst. Het blok 'nog door een persoon te
  checken' staat er altijd, ook als de scan niets vond.
  EN: After the scan you read the report. At the top: how many issues there are, for how many success criteria, how
  many criteria a person still has to check, and that an automatic scan never proves a page is accessible. Below: the
  issues per success criterion, most severe first (severity in a word and with dots, not in colour alone), with what
  it means, who it is a problem for, how to fix it, whether it is work for the content editor or the developer, the
  EN 301 549 clause and whether the criterion is new in WCAG 2.2. The axe rule, the number of times, the selector and
  the HTML fragment are one fold away, always as text. The block 'still to be checked by a person' is always there,
  even when the scan found nothing.
- NL: Bij elk van de 55 succescriteria staat in gewone taal wat het betekent, wie erdoor gehinderd wordt, hoe je het
  oplost en of het meestal werk is voor de redacteur of de ontwikkelaar, in het Nederlands en het Engels. Elke scan
  noemt alle criteria waar de machine niets vond als 'nog door een persoon te checken', met de reden: de machine kan
  het niet toetsen, toetst maar een deel, of twijfelde. Geen criterium wordt op grond van de scan als goed getoond.
  EN: Each of the 55 success criteria explains in plain words what it means, who is hindered, how to fix it and
  whether it is usually work for the content editor or the developer, in Dutch and English. Every scan lists all
  criteria where the machine found nothing as 'still to be checked by a person', with the reason: the machine cannot
  test it, tests only part of it, or was unsure. No criterion is shown as fine on the strength of the scan.
- NL: Elke bevinding is herleidbaar naar de norm: de scan kent alle 55 succescriteria van WCAG 2.2 A en AA, met hun
  naam in het Nederlands (de geautoriseerde vertaling) en het Engels, het artikel in EN 301 549 en of het criterium al
  in WCAG 2.1 stond of nieuw is in 2.2. Voor de zes nieuwe criteria staat erbij dat EN 301 549 ze nog niet kent.
  EN: Every issue can be traced to the standard: the scan knows all 55 success criteria of WCAG 2.2 A and AA, with
  their name in Dutch (the authorized translation) and English, the clause in EN 301 549 and whether the criterion was
  already in WCAG 2.1 or is new in 2.2. For the six new criteria it says that EN 301 549 does not know them yet.
- NL: Het URL-scherm scant nu echt: de proefmelding is weg. Tijdens de scan hoor en zie je of hij wacht of loopt;
  daarna lees je hoeveel problemen er zijn, bij welke succescriteria en hoeveel onderdelen een persoon nog moet
  checken. Een geweigerd adres staat bij het veld, met de reden, in de gekozen taal. Vindt de scan niets, dan zegt
  het scherm erbij dat de pagina daarmee niet toegankelijk verklaard is.
  EN: The URL screen now scans for real: the preview notice is gone. During the scan you hear and see whether it is
  waiting or running; afterwards you read how many issues there are, for which success criteria and how many items a
  person still has to check. A refused address is shown by the field, with the reason, in the chosen language. If the
  scan finds nothing, the screen adds that this does not make the page accessible.
- NL: Een scan kan via de API gestart en gevolgd worden: hij loopt op de achtergrond (één tegelijk), wacht, loopt, is
  klaar met de bevindingen of is mislukt met een uitleg in het Nederlands en het Engels. Een geweigerd adres wordt
  meteen geweigerd met de reden; wie in één minuut te veel scans start, moet even wachten. Een scan die werd
  onderbroken doordat de app opnieuw startte, zegt dat ook.
  EN: A scan can be started and followed through the API: it runs in the background (one at a time), waits, runs, is
  done with its issues or has failed with an explanation in Dutch and English. A refused address is refused at once
  with the reason; whoever starts too many scans in one minute has to wait a moment. A scan that was interrupted
  because the app restarted says so too.
- NL: Ook tijdens een scan blijft de browser binnen de grens: een doorverwijzing, afbeelding of script naar een intern
  adres wordt geblokkeerd, een adres dat na de controle ineens ergens anders heen wijst wordt opnieuw gecontroleerd,
  en een pagina die te lang laadt of te groot is, wordt netjes gestopt met een uitleg.
  EN: During a scan, too, the browser stays inside the line: a redirect, image or script to an internal address is
  blocked, an address that suddenly points elsewhere after the check is checked again, and a page that loads too long
  or is too large is stopped cleanly with an explanation.
- NL: Een scan haalt alleen openbare websites op. Adressen van deze computer, van een intern of privé-netwerk, andere
  soorten adressen dan http(s) en adressen met een wachtwoord erin worden geweigerd, met een uitleg in het Nederlands
  of het Engels.
  EN: A scan fetches only public websites. Addresses of this computer or of an internal or private network, other
  kinds of address than http(s), and addresses with a password in them are refused, with an explanation in Dutch or
  English.
- NL: De scanmotor werkt (nog zonder scherm): hij opent een pagina in een echte browser, toetst haar met axe-core aan
  WCAG 2.2 A en AA en noemt per probleem het succescriterium; wat de machine niet kan beslissen, gaat naar 'nog door
  een persoon te checken'. Getest op eigen testpagina's, nooit op een echte website.
  EN: The scan engine works (no screen yet): it opens a page in a real browser, checks it with axe-core against WCAG
  2.2 A and AA and names the success criterion of every problem; what the machine cannot decide goes to 'still to be
  checked by a person'. Tested on the product's own test pages, never on a real website.
- NL: De app toetst zichzelf strenger: alle kleuren halen het AA-contrast in het lichte én het donkere thema, en
  elke pagina heeft een skiplink, één hoofdkop en de vaste herkenningspunten (kop, inhoud, voet).
  EN: The app checks itself more strictly: every colour reaches AA contrast in the light and the dark theme, and every
  page has a skip link, one main heading and the fixed landmarks (header, main, footer).
- NL: Er is een README in het Nederlands en het Engels: wat Toegankelijkheidscheck is, wat een automatische scan niet
  kan bewijzen, en hoe je het start.
  EN: There is a README in Dutch and English: what Toegankelijkheidscheck is, what an automatic scan cannot prove, and
  how to start it.
- NL: Toegankelijkheidscheck start met één commando: `docker compose up -d --build` zet de backend, de frontend en
  de database samen neer op http://127.0.0.1:8080 (alleen op deze machine bereikbaar); de database krijgt bij de
  start vanzelf de nieuwste indeling.
  EN: Toegankelijkheidscheck starts with one command: `docker compose up -d --build` brings up the backend, the frontend
  and the database together on http://127.0.0.1:8080 (reachable only on this machine); the database gets the newest
  layout on start by itself.
- NL: Er is een scherm. De startpagina zegt wat Toegankelijkheidscheck doet, of de server draait, en is er in het
  Nederlands en het Engels; de taalkeuze zet de paginataal mee en wordt onthouden.
  EN: There is a screen. The start page says what Toegankelijkheidscheck does and whether the server is running, in
  Dutch and English; the language choice sets the page language and is remembered.
- NL: Je kunt een URL invullen en een scan starten. Dit is nog een proef: er wordt niets echt opgehaald of getoetst, en
  het scherm zegt dat ook. Een ongeldig adres krijgt een duidelijke melding bij het veld; start, voortgang en einde
  worden voorgelezen aan wie een schermlezer gebruikt.
  EN: You can enter a URL and start a scan. This is a preview: nothing is actually fetched or checked yet, and the screen
  says so. An invalid address gets a clear message by the field; start, progress and end are read out to screen reader
  users.
- NL: De backend bestaat: `GET /api/health` meldt dat hij draait en welke versie het is.
  EN: The backend exists: `GET /api/health` says it is running and which version it is.
- NL: De backend heeft een database (PostgreSQL) om scans in te bewaren; `GET /api/health` meldt nu ook of die
  bereikbaar is, en antwoordt met 503 als dat niet zo is.
  EN: The backend has a database (PostgreSQL) to keep scans in; `GET /api/health` now also says whether it is
  reachable, and answers 503 when it is not.
- NL: Toegankelijkheidscheck werkt volgens C.R.I.S.S.P.: een werkafspraak (CLAUDE.md), een backlog met bevindingen,
  besluiten en epics, en controles vóór elke release.
  EN: Toegankelijkheidscheck works the C.R.I.S.S.P. way: an agreement (CLAUDE.md), a backlog of findings, decisions and
  epics, and checks before every release.
- NL: De koers ligt vast: Toegankelijkheidscheck toetst webpagina's aan WCAG 2.2 AA met de artikelen uit EN 301 549,
  eerst automatisch voor één URL, in het Nederlands en het Engels, lokaal met Docker. Een automatische scan zegt nooit
  dat een pagina voldoet.
  EN: The course is set: Toegankelijkheidscheck checks web pages against WCAG 2.2 AA with the EN 301 549 clauses,
  automatically for one URL first, in Dutch and English, locally with Docker. An automatic scan never says a page
  complies.
