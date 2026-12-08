# E2 · De eerste scan: één URL, automatisch, het rapport in de app

Why: De eerste versie die de product owner kan gebruiken: een URL intypen, scannen en in gewone taal lezen wat er mis
is, voor wie en hoe je het oplost — tegen WCAG 2.2 AA met het EN 301 549-artikel, en eerlijk over wat een automatische
scan niet ziet (D-02, D-04, D-05, D-06).

## E2-F1 · Veilig ophalen: alleen openbare http(s)-adressen                              [done]
Why        Een getypte URL kan nooit iets op deze machine of in een intern netwerk bereiken (F-03), zodat de scan veilig
           is, ook later online.

### E2-F1-01 · URL-controle vóór het ophalen                                             [done]   [M]
Why        Zonder controle kan een scan 127.0.0.1, 169.254.169.254, privénetwerken of file:// bereiken (F-03).
What       Een validator die alleen http en https toelaat, de hostnaam zelf opzoekt en elk adres weigert dat loopback,
           privé, link-local, multicast, gereserveerd of IPv6-equivalent is (ook IPv4-in-IPv6 en decimale/octale
           schrijfwijzen); een maximale URL-lengte; een duidelijke foutmelding in NL en EN.
Done when  Elk geweigerd voorbeeld uit een vaste lijst (o.a. http://127.0.0.1, http://localhost, http://[::1],
           http://169.254.169.254, http://10.0.0.1, http://2130706433, file:///etc/passwd, gopher://) geeft een
           weigering zonder dat er een verbinding wordt gemaakt; een openbaar adres wordt toegelaten.
Tests      security: de lijst geweigerde adressen (geparametriseerd), geen netwerkverkeer bij weigering; unit:
           foutmelding in beide talen
Depends    E1-F1-01

### E2-F1-02 · De browser zelf binnen de grens houden: redirects, subresources, tijd en grootte [done]   [M]
Why        Een toegelaten pagina kan doorsturen naar een intern adres, of afbeeldingen en scripts daarvandaan laden; een
           DNS-antwoord kan na de controle veranderen (DNS-rebinding).
What       Playwright onderschept elk verzoek (hoofdpagina, redirects, subresources) en laat het door dezelfde validator
           gaan; het opgezochte adres wordt vastgezet voor de verbinding; een tijdslimiet per scan en een maximale
           paginagrootte; geen downloads, geen pop-ups, geen toestemmingen; de browser draait zonder toegang tot de
           database of het docker-netwerk van de backend.
Done when  Een testpagina die doorstuurt naar 127.0.0.1, een afbeelding van 169.254.169.254 laadt of eindeloos laadt,
           levert een scan op die het verzoek blokkeert of netjes afbreekt met een uitleg; niets bereikt het interne
           adres.
Tests      security: redirect naar intern, subresource van intern, DNS-rebinding (nep-resolver), tijdslimiet, te grote
           pagina — met een lokale lokpost die faalt als hij geraakt wordt
Depends    E2-F1-01, E1-F1-03

## E2-F2 · De scan: uitvoeren, vertalen naar de norm, bewaren                            [done]
Why        Elke bevinding is herleidbaar naar haar succescriterium en EN 301 549-artikel, met uitleg in gewone taal, en
           wat de machine niet kan beoordelen staat er eerlijk bij (F-04, F-08).

### E2-F2-01 · Scan-API: starten, volgen, resultaat opvragen                             [done]   [M]
Why        De frontend moet een scan kunnen starten en volgen zonder dat het verzoek blijft hangen.
What       POST /api/scans (url) → 202 met een scan-id; GET /api/scans/{id} → status (wachtend, bezig, klaar, mislukt
           met reden) en het resultaat; de scan draait op de achtergrond (eerst in het proces, één tegelijk per
           backend); resultaten in PostgreSQL; een eenvoudige limiet per minuut.
Done when  Een scan van de foute testpagina loopt via de API van wachtend naar klaar met de verwachte bevindingen; een
           geweigerde URL geeft 422 met de reden; een mislukte scan zegt waarom; te veel verzoeken geven 429.
Tests      integratie: volledige scan via de API op de testpagina's; unit: statusovergangen, 422, 429; database per
           worker
Depends    E1-F1-02, E1-F1-03, E2-F1-01

### E2-F2-02 · Van axe-regel naar succescriterium en EN 301 549-artikel                  [done]   [M]
Why        Een bevinding moet herleidbaar zijn naar de norm, en voor de latere verklaring moet zichtbaar zijn of een
           criterium al in WCAG 2.1 stond of nieuw is in 2.2 (F-04, F-08).
What       Een tabel met alle 55 succescriteria van WCAG 2.2 A en AA: nummer, niveau, naam in NL en EN, het EN 301
           549-artikel (9.x.x.x), 'in 2.1' of 'nieuw in 2.2', of axe het (deels) kan toetsen; de koppeling van elke
           gebruikte axe-regel naar een of meer criteria. Bron en versie van de tabel staan erbij.
Done when  Elke axe-regel die de scan gebruikt is gekoppeld (een test faalt bij een nieuwe, ongekoppelde regel); elk van
           de 55 criteria heeft beide namen en de 2.1/2.2-markering; elk criterium uit 2.1 heeft zijn EN 301
           549-artikel, en de criteria die nieuw zijn in 2.2 zeggen dat EN 301 549 v3.2.1 ze nog niet kent; 4.1.1
           staat er niet in (vervallen in 2.2).
Tests      unit: volledigheid van de tabel, koppeling van alle regels, steekproef tegen de bron (1.4.3 → 9.1.4.3, 2.5.8
           nieuw in 2.2)
Depends    E1-F1-03, D-04

### E2-F2-03 · Helpteksten per succescriterium en 'nog door een persoon te checken'      [done]   [L]
Why        De redacteur moet begrijpen wat er mis is, wie erdoor gehinderd wordt en hoe het op te lossen; en wat de
           machine niet kan beoordelen mag niet als 'goed' lijken (D-03, D-05, F-09).
What       Per criterium in NL en EN, in de toon van docs/research/references.md (Atabix): wat het betekent, wie erdoor
           gehinderd wordt, hoe je het oplost, en of het meestal een taak voor de redacteur of de ontwikkelaar is. Per
           scan de lijst criteria die axe niet of maar deels kan toetsen, als 'nog door een persoon te checken'.
Done when  Alle 55 criteria hebben een helptekst in beide talen (een test faalt anders); elk scanresultaat bevat de
           lijst 'nog te checken'; geen tekst bevat 'voldoet', 'compliant' of een score.
Tests      unit: volledigheid in beide talen, verboden woorden, de lijst 'nog te checken' in elk resultaat
Depends    E2-F2-02

## E2-F3 · Het rapportscherm: URL in, rapport uit                                        [done]
Why        De redacteur ziet in gewone taal wat er mis is en wat eerst moet; de ontwikkelaar vindt de details één
           uitklapper verder; niemand hoeft een e-mailadres achter te laten (F-09).

### E2-F3-01 · URL invoeren en de voortgang volgen                                       [done]   [M]
Why        Eén veld, één knop, en ook met een schermlezer weten dat de scan loopt en wanneer hij klaar is.
What       Op de startpagina een URL-veld met label en voorbeeld, een knop 'Scan starten'; een foutmelding bij het veld
           (aria-describedby) bij een ongeldige of geweigerde URL; tijdens de scan een voortgangsmelding die wordt
           aangekondigd (role=status); geen e-mailadres, geen account.
Done when  Met alleen het toetsenbord een scan starten en het rapport bereiken; de start, het einde en een fout worden
           aangekondigd; de axe-test van de frontend blijft groen in beide talen en thema's.
Tests      unit: formulier, foutmelding, aankondigingen (Testing Library); axe op elke toestand (leeg, fout, bezig,
           klaar)
Depends    E2-F2-01, E1-F2-03

### E2-F3-02 · Het rapport: eerst wat telt, details één uitklapper verder                [done]   [L]
Why        De redacteur wil weten wat eerst moet en wat van haar is; de ontwikkelaar wil het precieze element (D-03,
           F-09).
What       Bovenaan een samenvatting in gewone taal: hoeveel problemen bij hoeveel criteria, hoeveel criteria nog door
           een persoon te checken, en de zin dat een automatische scan niet bewijst dat de pagina voldoet. Daaronder de
           problemen gegroepeerd per succescriterium, ernstigste eerst, met de helptekst, 'voor de redacteur' of 'voor
           de ontwikkelaar', het EN 301 549-artikel en de 2.1/2.2-markering; uitklapbaar de axe-regel, het aantal keer,
           selector en HTML-fragment (altijd ge-escaped). Een apart blok 'nog door een persoon te checken'. Ernst met
           woord en icoon, niet alleen kleur.
Done when  Het rapport van de foute testpagina toont de verwachte criteria in de juiste volgorde; het blok 'nog te
           checken' is er altijd; HTML uit de gescande pagina verschijnt nooit als HTML; het rapport is met toetsenbord
           en schermlezer te lezen (koppen, uitklappers als knoppen met aria-expanded).
Tests      unit: rapport op een vast resultaat; security: een HTML-fragment met script en event-handler wordt als tekst
           getoond; axe op het rapport in beide talen en thema's
Depends    E2-F2-03, E2-F3-01

## E2-F4 · Bewezen in de echte interface: journey en UX-ronde                            [done]
Why        De hele weg van URL naar rapport is als test én als handleiding bewezen, in beide talen, en het UX-panel
           heeft er zijn oordeel over gegeven voordat de product owner accepteert.

### E2-F4-01 · Journey 'Een pagina scannen' en UX-walk                                   [done]   [M]
Why        De weg van URL naar rapport moet in de echte interface bewezen zijn, en tegelijk de handleiding zijn voor
           redacteuren.
What       Een journey in crissp/testsuite/journeys/ die op de teststraat een eigen testpagina scant en het rapport
           leest, in NL en EN, licht en donker; een walk crissp/uxsuite/walks/first-scan.json voor het panel. Nooit een
           echte site.
Done when  De journey is groen en levert een handleidingpagina in beide talen; crissp/ux.sh --shoot first-scan maakt de
           schermen; de product owner heeft het advies van een UX-ronde gezien.
Tests      E2E: de journey; UX: een ronde first-scan (advies, geen poort)
Depends    E2-F3-02, E1-F3-01
