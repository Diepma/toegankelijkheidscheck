# E3 · Het rapport bijgeschaafd: wat de eerste UX-ronde vond

Why: De UX-ronde first-scan r1 (2026-12-08) vond twee echte toegankelijkheidsfouten in ons eigen scherm (1.4.10, 4.1.2)
en een rapport dat stelliger is dan een automatische scan kan dragen. Een toegankelijkheidstool moet zelf foutloos zijn
en mag niet meer beweren dan hij weet. De product owner koos eerst de 4 must-adviezen.

## E3-F1 · De must-adviezen van UX-ronde first-scan r1                                   [todo]
Why        Het scherm voldoet zelf aan 1.4.10 en 4.1.2, de getallen zeggen wat ze tellen, en de rol (redacteur of
           ontwikkelaar) wordt niet stelliger gebracht dan de scan kan weten.

### E3-F1-01 · Het gescande adres breekt af op een smal scherm (1.4.10)                  [done]   [S]
Why        Op een telefoon loopt de lange URL in 'Gescand: …' en in de voortgangsmelding buiten het kader; de pagina
           schuift dan zijwaarts. Dat is een fout op 1.4.10 Reflow in onze eigen app (UX-ronde first-scan r1: lowvision,
           developer, a11y).
What       overflow-wrap: anywhere op de tekst na de scan (.done p) en de voortgangsmelding (.progress), en elke andere
           plek waar een URL of selector staat.
Done when  Bij 320 px breed is er met een lange URL geen horizontale scroll, in elke schermtoestand (bezig, klaar,
           details open); de journey 'Een pagina scannen' blijft groen.
Tests      unit: een test op het stylesheet (zoals bij F-19) voor .done p en .progress; regressie: browsercheck bij 320
           px met een lange URL (scrollWidth ≤ clientWidth)
Depends    —

### E3-F1-02 · De uitklapknoppen zonder pijltje in hun naam (4.1.2)                      [todo] [S]
Why        De pijltjes ▸/▾ komen via CSS ::before in de toegankelijke naam van de knoppen 'Technische details'; een
           schermlezer leest ze voor. De toestand staat al in aria-expanded (UX-ronde first-scan r1: screenreader,
           a11y).
What       Het pijltje uit de naam halen: als apart element met aria-hidden="true", of ::before met lege alternatieve
           tekst (content: "▸" / ""). De zichtbare vorm blijft.
Done when  De berekende toegankelijke naam van elke uitklapknop is precies de tekst (zonder ▸/▾), in beide talen; aria-
           expanded wisselt nog; het pijltje blijft zichtbaar.
Tests      unit: Testing Library getByRole('button', { name: exact tekst }); een journey-stap die de naam in de echte
           Chromium leest
Depends    —

### E3-F1-03 · De getallen zeggen wat ze tellen: criteria, plekken en regels apart       [todo] [S]
Why        'Problemen gevonden: 6' telt axe-regels; een lezer denkt aan criteria of aan plekken op de pagina (33
           plaatjes zonder alt-tekst zijn dan '1'). Alle vijf personen van UX-ronde first-scan r1 struikelden erover.
What       In de samenvatting (src/report/build.ts) en in de aankondiging na de scan (ScanForm.tsx) drie getallen met
           hun eigen woord: succescriteria met een probleem, plekken op de pagina, en (voor de ontwikkelaar) axe-regels.
           In NL en EN.
Done when  Op een vast resultaat tonen samenvatting en aankondiging de juiste drie getallen met de juiste woorden in
           beide talen; nergens een getal zonder wat het telt; de axe-test blijft groen.
Tests      unit: build.ts op een vast resultaat (criteria ≠ plekken ≠ regels); ScanForm: de aankondiging; i18n: de
           nieuwe teksten in beide talen
Depends    —

### E3-F1-04 · De rol per plek als 'waarschijnlijk', met de reden                        [todo] [M]
Why        'Voor de redacteur' staat stellig per criterium, ook bij een plaatje dat in het sjabloon zit en dus werk is
           voor de ontwikkelaar. Een automatische scan kan dat niet zeker weten (UX-ronde first-scan r1: editor,
           developer, a11y).
What       Per plek een waarschijnlijke rol met een korte reden uit wat de scan wél weet (bijvoorbeeld: in
           header/nav/footer → waarschijnlijk sjabloon, ontwikkelaar; in main → waarschijnlijk inhoud, redacteur). In de
           tekst 'waarschijnlijk', nooit stellig. NL en EN.
Done when  Elke plek toont een rol met 'waarschijnlijk' en een reden; dezelfde regel kan per plek een andere rol
           krijgen; nergens een stellige rol; de regels voor de rol zijn vastgelegd en getest.
Tests      unit: de rolbepaling op vaste elementen (landmark, src); het rapport op een vast resultaat met plekken in
           header en main; axe op het rapport in beide talen
Depends    E3-F1-03
