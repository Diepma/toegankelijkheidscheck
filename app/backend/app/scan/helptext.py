"""Help per success criterion (E2-F2-03, D-03): what it means, who is hindered, how to fix it, and whether it is
usually a task for the content editor, the developer or both. Plain words, "je" in Dutch, in the tone of
docs/research/references.md. Never a word that suggests a page passes on the strength of a scan.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Text:
    means: str
    who: str
    fix: str


@dataclass(frozen=True)
class Help:
    role: str  # editor, developer or both
    nl: Text
    en: Text

    def view(self) -> dict:
        return {"nl": vars(self.nl), "en": vars(self.en)}


def _h(role: str, nl: tuple[str, str, str], en: tuple[str, str, str]) -> Help:
    return Help(role, Text(*nl), Text(*en))


HELP: dict[str, Help] = {
    "1.1.1": _h(
        "editor",
        ("Elke afbeelding, elk icoon en elke grafiek die iets betekent, heeft een tekstalternatief dat hetzelfde zegt. "
         "Een afbeelding die alleen versiert, krijgt een leeg alternatief, zodat hulpsoftware haar overslaat.",
         "Blinde en slechtziende mensen die een schermlezer gebruiken, en mensen bij wie afbeeldingen niet laden.",
         "Geef elke betekenisvolle afbeelding een alt-tekst die zegt wat de afbeelding vertelt of doet (bij een knop: "
         "wat er gebeurt). Gebruik alt=\"\" voor versiering."),
        ("Every image, icon and chart that carries meaning has a text alternative that says the same. An image that "
         "only decorates gets an empty alternative, so assistive software skips it.",
         "Blind and partially sighted people who use a screen reader, and people whose images do not load.",
         "Give every meaningful image an alt text that says what the image tells or does (for a button: what "
         "happens). Use alt=\"\" for decoration."),
    ),
    "1.2.1": _h(
        "editor",
        ("Een opname met alleen geluid, zoals een podcast, heeft een uitgeschreven tekst. Een video zonder geluid "
         "heeft een tekst of een geluidsspoor dat vertelt wat je ziet.",
         "Doven en slechthorenden bij geluid; blinden en slechtzienden bij beeld.",
         "Zet een uitgeschreven tekst bij elke geluidsopname, en een beschrijving in tekst of geluid bij elke video "
         "zonder geluid."),
        ("A recording with sound only, such as a podcast, has a transcript. A video without sound has a text or an "
         "audio track that tells what you see.",
         "Deaf and hard of hearing people for sound; blind and partially sighted people for video.",
         "Put a transcript with every audio recording, and a description in text or audio with every video without "
         "sound."),
    ),
    "1.2.2": _h(
        "editor",
        ("Een video met geluid heeft ondertitels voor alles wat er gezegd wordt en voor geluiden die ertoe doen.",
         "Doven en slechthorenden, en iedereen die het geluid niet aan kan zetten.",
         "Voeg ondertitels toe, met wie er spreekt en belangrijke geluiden. Controleer automatisch gemaakte "
         "ondertitels altijd zelf."),
        ("A video with sound has captions for everything that is said and for sounds that matter.",
         "Deaf and hard of hearing people, and anyone who cannot turn the sound on.",
         "Add captions, including who is speaking and important sounds. Always check automatically made captions "
         "yourself."),
    ),
    "1.2.3": _h(
        "editor",
        ("Wat je in een video alleen ziet en niet hoort, wordt ook beschreven: in een audiodescriptie of in een "
         "volledige tekstversie.",
         "Blinde en slechtziende mensen.",
         "Voeg een audiodescriptie toe, of zet een uitgeschreven tekst bij de video die ook beschrijft wat er te zien "
         "is."),
        ("What you only see and do not hear in a video is described too: in an audio description or in a full text "
         "version.",
         "Blind and partially sighted people.",
         "Add an audio description, or put a transcript with the video that also describes what can be seen."),
    ),
    "1.2.4": _h(
        "editor",
        ("Een live-uitzending met geluid heeft ondertitels die meelopen met wat er gezegd wordt.",
         "Doven en slechthorenden.",
         "Laat live ondertitelen door een schrijftolk of een ondertiteldienst die je controleert."),
        ("A live broadcast with sound has captions that follow what is being said.",
         "Deaf and hard of hearing people.",
         "Have live captions made by a speech-to-text interpreter or a captioning service you check."),
    ),
    "1.2.5": _h(
        "editor",
        ("Een video heeft een audiodescriptie: een stem die vertelt wat er te zien is, als dat nodig is om de video "
         "te begrijpen.",
         "Blinde en slechtziende mensen.",
         "Voeg een audiodescriptie toe, of maak de video zo dat de gesproken tekst alles al zegt wat je ziet."),
        ("A video has an audio description: a voice that tells what can be seen, when that is needed to understand "
         "the video.",
         "Blind and partially sighted people.",
         "Add an audio description, or make the video so that the spoken text already says everything you see."),
    ),
    "1.3.1": _h(
        "both",
        ("De opbouw die je ziet, zit ook in de code: koppen zijn echte koppen, lijsten echte lijsten, tabellen hebben "
         "kopcellen en velden hun label.",
         "Mensen met een schermlezer, die de pagina via die opbouw doorlopen.",
         "Gebruik de knoppen voor koppen en lijsten in je editor in plaats van vet of grote letters. Laat de "
         "ontwikkelaar tabellen, formulieren en ARIA-rollen goed opmaken."),
        ("The structure you see is in the code too: headings are real headings, lists real lists, tables have header "
         "cells and fields their label.",
         "People with a screen reader, who move through the page by that structure.",
         "Use the heading and list buttons of your editor instead of bold or large text. Have the developer mark up "
         "tables, forms and ARIA roles properly."),
    ),
    "1.3.2": _h(
        "developer",
        ("Als de volgorde van de inhoud ertoe doet, leest hulpsoftware haar in dezelfde volgorde als je haar ziet.",
         "Mensen met een schermlezer, en mensen die de pagina zonder opmaak of sterk vergroot bekijken.",
         "Zet de inhoud in de code in de logische volgorde, en verander de volgorde niet alleen met CSS."),
        ("When the order of the content matters, assistive software reads it in the same order as you see it.",
         "People with a screen reader, and people who view the page without styling or strongly enlarged.",
         "Put the content in the code in its logical order, and do not change the order with CSS alone."),
    ),
    "1.3.3": _h(
        "editor",
        ("Een instructie hangt niet alleen af van vorm, kleur, grootte, plaats of geluid, zoals \"klik op de ronde "
         "knop rechts\".",
         "Blinde en slechtziende mensen, en mensen die de pagina op een ander scherm anders ingedeeld zien.",
         "Noem ook de naam of de tekst: \"klik op de knop Verzenden (rechtsonder)\"."),
        ("An instruction does not depend on shape, colour, size, position or sound alone, such as \"click the round "
         "button on the right\".",
         "Blind and partially sighted people, and people who see the page laid out differently on another screen.",
         "Name the label or text too: \"click the Send button (bottom right)\"."),
    ),
    "1.3.4": _h(
        "developer",
        ("De pagina werkt zowel staand als liggend, tenzij één stand echt nodig is.",
         "Mensen bij wie het apparaat vast in één stand staat, bijvoorbeeld op een houder aan een rolstoel.",
         "Zet de schermstand niet vast met CSS of script."),
        ("The page works in both portrait and landscape, unless one orientation is truly needed.",
         "People whose device is fixed in one orientation, for example on a mount on a wheelchair.",
         "Do not lock the orientation with CSS or script."),
    ),
    "1.3.5": _h(
        "developer",
        ("Velden die naar gegevens over de gebruiker zelf vragen (naam, e-mail, adres) zeggen in de code wat ze "
         "vragen, zodat de browser ze kan invullen.",
         "Mensen met een motorische of cognitieve beperking, voor wie typen moeite kost.",
         "Geef zulke velden het juiste autocomplete-attribuut, zoals autocomplete=\"email\"."),
        ("Fields that ask for data about the user (name, email, address) say in the code what they ask for, so the "
         "browser can fill them in.",
         "People with a motor or cognitive disability, for whom typing takes effort.",
         "Give such fields the right autocomplete attribute, such as autocomplete=\"email\"."),
    ),
    "1.4.1": _h(
        "both",
        ("Kleur is nooit de enige manier om iets te laten zien, zoals een link in lopende tekst of een veld met een "
         "fout.",
         "Kleurenblinde en slechtziende mensen.",
         "Voeg iets toe naast kleur: een onderstreping, een icoon of tekst."),
        ("Colour is never the only way to show something, such as a link in running text or a field with an error.",
         "Colour-blind and partially sighted people.",
         "Add something besides colour: an underline, an icon or text."),
    ),
    "1.4.2": _h(
        "developer",
        ("Geluid dat vanzelf langer dan 3 seconden speelt, kun je stoppen of zachter zetten.",
         "Mensen met een schermlezer, die het geluid erdoorheen horen, en mensen die snel afgeleid zijn.",
         "Speel geluid niet vanzelf af, of zet bovenaan de pagina een knop om het te stoppen."),
        ("Sound that plays by itself for more than 3 seconds can be stopped or turned down.",
         "People with a screen reader, who hear the sound over it, and people who are easily distracted.",
         "Do not play sound by itself, or put a button to stop it at the top of the page."),
    ),
    "1.4.3": _h(
        "both",
        ("Tekst steekt genoeg af tegen de achtergrond: een contrast van minstens 4,5:1, of 3:1 voor grote tekst.",
         "Slechtziende mensen, ouderen en iedereen die buiten in de zon leest.",
         "Kies donkerder tekst of een lichtere achtergrond, en controleer de kleuren van de huisstijl met een "
         "contrastchecker. Let ook op tekst over een foto."),
        ("Text stands out enough from its background: a contrast of at least 4.5:1, or 3:1 for large text.",
         "Partially sighted people, older people and anyone reading outside in the sun.",
         "Choose darker text or a lighter background, and check the brand colours with a contrast checker. Watch "
         "text over a photo too."),
    ),
    "1.4.4": _h(
        "developer",
        ("Je kunt de tekst tot 200% vergroten zonder dat er inhoud of functies verdwijnen.",
         "Slechtziende mensen.",
         "Gebruik relatieve maten (rem, em) en sta zoomen toe: zet geen maximum-scale of user-scalable=no in de "
         "viewport."),
        ("You can enlarge the text up to 200% without losing content or functions.",
         "Partially sighted people.",
         "Use relative units (rem, em) and allow zooming: do not set maximum-scale or user-scalable=no in the "
         "viewport."),
    ),
    "1.4.5": _h(
        "editor",
        ("Tekst staat als echte tekst op de pagina en niet als plaatje, behalve in een logo.",
         "Slechtziende mensen die tekst vergroten of andere kleuren instellen, en mensen met een schermlezer.",
         "Zet de tekst van banners en knoppen in de pagina zelf in plaats van in de afbeelding."),
        ("Text is on the page as real text and not as a picture, except in a logo.",
         "Partially sighted people who enlarge text or set other colours, and people with a screen reader.",
         "Put the text of banners and buttons in the page itself instead of in the image."),
    ),
    "1.4.10": _h(
        "developer",
        ("Bij een breedte van 320 pixels (400% zoom) past alles in één kolom, zonder dat je opzij hoeft te scrollen.",
         "Slechtziende mensen die sterk inzoomen, en mensen op een klein scherm.",
         "Bouw de pagina responsive. Alleen tabellen, kaarten en dergelijke mogen in twee richtingen scrollen."),
        ("At a width of 320 pixels (400% zoom) everything fits in one column, without scrolling sideways.",
         "Partially sighted people who zoom in a lot, and people on a small screen.",
         "Build the page responsively. Only tables, maps and the like may scroll in two directions."),
    ),
    "1.4.11": _h(
        "developer",
        ("Randen van velden en knoppen, de focusrand en de delen van grafieken die je nodig hebt, hebben minstens 3:1 "
         "contrast.",
         "Slechtziende mensen.",
         "Geef velden een duidelijke rand en kies kleuren in grafieken die genoeg afsteken."),
        ("Borders of fields and buttons, the focus outline and the parts of charts you need have at least 3:1 "
         "contrast.",
         "Partially sighted people.",
         "Give fields a clear border and choose chart colours that stand out enough."),
    ),
    "1.4.12": _h(
        "developer",
        ("Als iemand de afstand tussen regels, letters, woorden en alinea's groter zet, blijft alle tekst zichtbaar.",
         "Mensen met dyslexie of een visuele beperking.",
         "Geef tekstblokken geen vaste hoogte en zet afstanden niet vast met inline-stijlen."),
        ("When someone increases the spacing between lines, letters, words and paragraphs, all text stays visible.",
         "People with dyslexia or a visual impairment.",
         "Do not give text blocks a fixed height and do not fix spacing with inline styles."),
    ),
    "1.4.13": _h(
        "developer",
        ("Iets dat verschijnt als je erover beweegt of erop focust, zoals een tooltip, kun je wegklikken, kun je met "
         "de muis aanwijzen en blijft staan tot je klaar bent.",
         "Slechtziende mensen die inzoomen, en mensen die de muis minder precies bewegen.",
         "Laat zo'n tooltip met Escape sluiten, laat hem staan zolang de muis erop staat, en laat hem niet vanzelf "
         "verdwijnen."),
        ("Something that appears when you hover over or focus on it, such as a tooltip, can be dismissed, can be "
         "pointed at with the mouse and stays until you are done.",
         "Partially sighted people who zoom in, and people who move the mouse less precisely.",
         "Let such a tooltip close with Escape, keep it open while the mouse is on it, and do not let it disappear "
         "by itself."),
    ),
    "2.1.1": _h(
        "developer",
        ("Alles wat je met de muis kunt doen, kun je ook met alleen het toetsenbord.",
         "Blinde mensen, en mensen die door een motorische beperking geen muis kunnen gebruiken.",
         "Gebruik echte knoppen en links. Bouw je iets eigens, zorg dan dat het focus krijgt en op Enter en spatie "
         "reageert."),
        ("Everything you can do with the mouse, you can also do with the keyboard alone.",
         "Blind people, and people who cannot use a mouse because of a motor disability.",
         "Use real buttons and links. If you build something of your own, make sure it takes focus and responds to "
         "Enter and Space."),
    ),
    "2.1.2": _h(
        "developer",
        ("Met het toetsenbord kom je overal weer uit, ook uit een venster of een ingebedde speler.",
         "Iedereen die met het toetsenbord werkt.",
         "Probeer of je met Tab, Shift+Tab en Escape uit elk onderdeel komt."),
        ("With the keyboard you can get out of everything again, including a dialog or an embedded player.",
         "Everyone who works with the keyboard.",
         "Try whether Tab, Shift+Tab and Escape get you out of every part."),
    ),
    "2.1.4": _h(
        "developer",
        ("Sneltoetsen van één letter of cijfer kun je uitzetten of veranderen, of ze werken alleen als het onderdeel "
         "focus heeft.",
         "Mensen die met spraak bedienen, en mensen die per ongeluk toetsen raken.",
         "Gebruik sneltoetsen met Ctrl of Alt, of geef een instelling om ze uit te zetten."),
        ("Shortcuts of a single letter or digit can be turned off or changed, or work only while the part has "
         "focus.",
         "People who use speech control, and people who hit keys by accident.",
         "Use shortcuts with Ctrl or Alt, or offer a setting to turn them off."),
    ),
    "2.2.1": _h(
        "developer",
        ("Als iets een tijdslimiet heeft, kun je die uitzetten, aanpassen of verlengen.",
         "Mensen die langzamer lezen of typen, zoals mensen met een motorische of cognitieve beperking.",
         "Waarschuw voordat de tijd om is en laat met één handeling verlengen."),
        ("When something has a time limit, you can turn it off, adjust it or extend it.",
         "People who read or type more slowly, such as people with a motor or cognitive disability.",
         "Warn before the time runs out and allow extending it with a single action."),
    ),
    "2.2.2": _h(
        "both",
        ("Wat vanzelf beweegt, knippert of scrolt en langer dan 5 seconden duurt, kun je pauzeren, stoppen of "
         "verbergen.",
         "Mensen met concentratieproblemen, en mensen die langzaam lezen.",
         "Zet een pauzeknop bij carrousels en animaties, en gebruik geen knipperende of lopende tekst."),
        ("What moves, blinks or scrolls by itself for longer than 5 seconds can be paused, stopped or hidden.",
         "People with attention difficulties, and people who read slowly.",
         "Put a pause button with carousels and animations, and do not use blinking or scrolling text."),
    ),
    "2.3.1": _h(
        "editor",
        ("Niets op de pagina flitst vaker dan drie keer per seconde.",
         "Mensen met epilepsie die gevoelig zijn voor lichtflitsen.",
         "Plaats geen video's of animaties met snelle flitsen, of knip die stukken eruit."),
        ("Nothing on the page flashes more than three times per second.",
         "People with epilepsy who are sensitive to flashing light.",
         "Do not place videos or animations with fast flashes, or cut those parts out."),
    ),
    "2.4.1": _h(
        "developer",
        ("Je kunt herhaalde onderdelen, zoals het menu, overslaan en direct naar de inhoud gaan.",
         "Mensen met een schermlezer of toetsenbord, die anders op elke pagina het hele menu door moeten.",
         "Zet een skiplink \"Naar de inhoud\" bovenaan en gebruik landmarks (header, nav, main)."),
        ("You can skip repeated parts, such as the menu, and go straight to the content.",
         "People with a screen reader or keyboard, who would otherwise go through the whole menu on every page.",
         "Put a \"Skip to content\" link at the top and use landmarks (header, nav, main)."),
    ),
    "2.4.2": _h(
        "editor",
        ("Elke pagina heeft een titel die zegt waar ze over gaat.",
         "Mensen met een schermlezer, die de titel als eerste horen, en iedereen met veel tabbladen open.",
         "Geef elke pagina een eigen, beschrijvende titel, bijvoorbeeld \"Contact – Gemeente Voorbeeld\"."),
        ("Every page has a title that says what it is about.",
         "People with a screen reader, who hear the title first, and anyone with many tabs open.",
         "Give every page its own descriptive title, for example \"Contact – Example Council\"."),
    ),
    "2.4.3": _h(
        "developer",
        ("Met Tab ga je in een logische volgorde door de pagina.",
         "Mensen die met het toetsenbord of een schermlezer werken.",
         "Volg de volgorde van de code en gebruik geen positieve tabindex."),
        ("With Tab you move through the page in a logical order.",
         "People who work with the keyboard or a screen reader.",
         "Follow the order of the code and do not use a positive tabindex."),
    ),
    "2.4.4": _h(
        "editor",
        ("Uit de linktekst, eventueel samen met de zin eromheen, blijkt waar de link heen gaat.",
         "Mensen met een schermlezer, die vaak een lijst van alle links op de pagina opvragen.",
         "Schrijf linkteksten die zeggen waar je komt: niet \"klik hier\" of \"lees meer\", maar \"lees meer over de "
         "afvalkalender\"."),
        ("The link text, possibly together with the sentence around it, makes clear where the link goes.",
         "People with a screen reader, who often ask for a list of all links on the page.",
         "Write link texts that say where you will end up: not \"click here\" or \"read more\", but \"read more about "
         "the waste collection calendar\"."),
    ),
    "2.4.5": _h(
        "both",
        ("Een pagina is op meer dan één manier te vinden, zoals via het menu, een zoekfunctie of een sitemap.",
         "Mensen die moeite hebben met een ingewikkelde menustructuur.",
         "Zorg naast het menu voor een zoekfunctie, een sitemap of een A-Z-lijst."),
        ("A page can be found in more than one way, such as through the menu, a search function or a site map.",
         "People who find a complicated menu structure hard to use.",
         "Besides the menu, offer a search function, a site map or an A-Z list."),
    ),
    "2.4.6": _h(
        "editor",
        ("Koppen en labels zeggen waar een onderdeel over gaat of wat je moet invullen.",
         "Iedereen, en vooral mensen met een schermlezer of een cognitieve beperking.",
         "Schrijf korte, beschrijvende koppen en labels: \"Je gegevens\" is beter dan \"Stap 2\"."),
        ("Headings and labels say what a part is about or what you need to fill in.",
         "Everyone, and especially people with a screen reader or a cognitive disability.",
         "Write short, descriptive headings and labels: \"Your details\" is better than \"Step 2\"."),
    ),
    "2.4.7": _h(
        "developer",
        ("Je ziet altijd waar de toetsenbordfocus staat.",
         "Mensen die met het toetsenbord werken.",
         "Haal de focusrand niet weg (outline: none) zonder er een duidelijke eigen stijl voor in de plaats te "
         "zetten."),
        ("You can always see where the keyboard focus is.",
         "People who work with the keyboard.",
         "Do not remove the focus outline (outline: none) without putting a clear style of your own in its place."),
    ),
    "2.4.11": _h(
        "developer",
        ("Het onderdeel met focus valt niet helemaal weg achter iets anders, zoals een vaste balk of een "
         "cookiemelding.",
         "Mensen die met het toetsenbord werken.",
         "Houd rekening met vaste kop- en voetbalken (bijvoorbeeld met scroll-padding) en laat meldingen niet over "
         "de inhoud liggen."),
        ("The part with focus is not hidden entirely behind something else, such as a sticky bar or a cookie "
         "banner.",
         "People who work with the keyboard.",
         "Allow for sticky headers and footers (for example with scroll-padding) and do not let banners cover the "
         "content."),
    ),
    "2.5.1": _h(
        "developer",
        ("Wat je met een gebaar met meer vingers of langs een pad doet, zoals knijpen of vegen, kan ook met één tik "
         "of klik.",
         "Mensen die een vinger of muis maar beperkt kunnen bewegen.",
         "Zet knoppen naast gebaren, zoals + en - bij een kaart."),
        ("What you do with a multi-finger or path-based gesture, such as pinching or swiping, can also be done with "
         "a single tap or click.",
         "People who can move a finger or mouse only to a limited extent.",
         "Put buttons next to gestures, such as + and - on a map."),
    ),
    "2.5.2": _h(
        "developer",
        ("Een actie gebeurt pas als je loslaat, zodat je een verkeerde klik nog kunt afbreken door weg te schuiven.",
         "Mensen met een motorische beperking, die vaker per ongeluk iets aanraken.",
         "Laat acties gebeuren bij het loslaten (click), niet bij het indrukken (mousedown)."),
        ("An action happens only when you release, so you can still cancel a wrong click by moving away.",
         "People with a motor disability, who touch things by accident more often.",
         "Let actions happen on release (click), not on press (mousedown)."),
    ),
    "2.5.3": _h(
        "both",
        ("De naam van een knop of link in de code bevat de tekst die je op het scherm ziet.",
         "Mensen die met spraak bedienen, bijvoorbeeld door \"klik Verzenden\" te zeggen.",
         "Begin de toegankelijke naam (zoals een aria-label) met de zichtbare tekst, of laat het aria-label weg."),
        ("The name of a button or link in the code contains the text you see on the screen.",
         "People who use speech control, for example by saying \"click Send\".",
         "Start the accessible name (such as an aria-label) with the visible text, or leave the aria-label out."),
    ),
    "2.5.4": _h(
        "developer",
        ("Wat je doet door het apparaat te schudden of te kantelen, kan ook met een knop, en je kunt het uitzetten.",
         "Mensen die hun apparaat niet kunnen bewegen, bijvoorbeeld omdat het vastzit.",
         "Zet een gewone knop naast elke functie die op beweging werkt."),
        ("What you do by shaking or tilting the device can also be done with a button, and you can turn it off.",
         "People who cannot move their device, for example because it is mounted.",
         "Put an ordinary button next to every function that works by motion."),
    ),
    "2.5.7": _h(
        "developer",
        ("Wat je door te slepen doet, kan ook met losse klikken of tikken.",
         "Mensen die door een motorische beperking moeilijk kunnen slepen.",
         "Zet knoppen naast het slepen, zoals pijlen om een onderdeel omhoog of omlaag te zetten."),
        ("What you do by dragging can also be done with single clicks or taps.",
         "People who find dragging hard because of a motor disability.",
         "Put buttons next to dragging, such as arrows to move an item up or down."),
    ),
    "2.5.8": _h(
        "developer",
        ("Knoppen en links zijn minstens 24 bij 24 pixels, of hebben genoeg ruimte eromheen.",
         "Mensen met trillende handen of grote vingers, en iedereen op een telefoon.",
         "Maak kleine iconen en links groter, of zet ze verder uit elkaar."),
        ("Buttons and links are at least 24 by 24 pixels, or have enough space around them.",
         "People with shaking hands or large fingers, and anyone on a phone.",
         "Make small icons and links larger, or place them further apart."),
    ),
    "3.1.1": _h(
        "developer",
        ("In de code staat in welke taal de pagina is geschreven.",
         "Mensen met een schermlezer, die anders de tekst met een verkeerde uitspraak horen.",
         "Zet het lang-attribuut op het html-element, bijvoorbeeld lang=\"nl\"."),
        ("The code says in which language the page is written.",
         "People with a screen reader, who would otherwise hear the text with the wrong pronunciation.",
         "Set the lang attribute on the html element, for example lang=\"en\"."),
    ),
    "3.1.2": _h(
        "editor",
        ("Een stuk tekst in een andere taal is in de code als zodanig gemarkeerd.",
         "Mensen met een schermlezer.",
         "Markeer anderstalige stukken met een lang-attribuut. Veel editors hebben daar een taalknop voor."),
        ("A passage in another language is marked as such in the code.",
         "People with a screen reader.",
         "Mark passages in another language with a lang attribute. Many editors have a language button for this."),
    ),
    "3.2.1": _h(
        "developer",
        ("Alleen de focus op een onderdeel zetten verandert de pagina niet ingrijpend, zoals een nieuw venster of een "
         "verzonden formulier.",
         "Mensen met het toetsenbord of een schermlezer, die anders de weg kwijtraken.",
         "Laat iets pas gebeuren na een bewuste handeling, zoals een klik of Enter."),
        ("Merely moving focus to a part does not change the page drastically, such as a new window or a submitted "
         "form.",
         "People using the keyboard or a screen reader, who would otherwise lose their way.",
         "Let something happen only after a deliberate action, such as a click or Enter."),
    ),
    "3.2.2": _h(
        "developer",
        ("Iets invullen of kiezen verandert de pagina niet onverwacht, tenzij dat van tevoren wordt gezegd.",
         "Mensen met een schermlezer of een cognitieve beperking.",
         "Gebruik een knop om een keuze te bevestigen, in plaats van direct door te sturen bij het kiezen in een "
         "lijst."),
        ("Filling in or choosing something does not change the page unexpectedly, unless that is said beforehand.",
         "People with a screen reader or a cognitive disability.",
         "Use a button to confirm a choice, instead of moving on straight away when an option is picked in a list."),
    ),
    "3.2.3": _h(
        "both",
        ("Menu's en andere navigatie die op meer pagina's staan, staan steeds in dezelfde volgorde.",
         "Mensen met een cognitieve of visuele beperking, die op herkenning vertrouwen.",
         "Houd menu's op alle pagina's gelijk door één sjabloon te gebruiken."),
        ("Menus and other navigation that appear on several pages are always in the same order.",
         "People with a cognitive or visual disability, who rely on recognition.",
         "Keep menus the same on all pages by using one template."),
    ),
    "3.2.4": _h(
        "editor",
        ("Onderdelen die hetzelfde doen, heten overal hetzelfde.",
         "Mensen met een cognitieve beperking en mensen met een schermlezer.",
         "Gebruik steeds dezelfde naam en hetzelfde icoon voor dezelfde functie, zoals \"Zoeken\"."),
        ("Parts that do the same thing have the same name everywhere.",
         "People with a cognitive disability and people with a screen reader.",
         "Always use the same name and the same icon for the same function, such as \"Search\"."),
    ),
    "3.2.6": _h(
        "both",
        ("Hulp, zoals contactgegevens, een chat of veelgestelde vragen, staat op elke pagina op dezelfde plek.",
         "Mensen met een cognitieve beperking, die hulp snel moeten kunnen vinden.",
         "Zet de link naar hulp op een vaste plek in het sjabloon, bijvoorbeeld in de kop of de voet."),
        ("Help, such as contact details, a chat or frequently asked questions, is in the same place on every page.",
         "People with a cognitive disability, who need to find help quickly.",
         "Put the link to help in a fixed place in the template, for example in the header or footer."),
    ),
    "3.3.1": _h(
        "developer",
        ("Bij een fout in een formulier zegt de pagina in tekst welk veld fout is en wat er mis is.",
         "Mensen met een schermlezer, kleurenblinde mensen en mensen met een cognitieve beperking.",
         "Zet een duidelijke foutmelding in tekst bij het veld, niet alleen een rode rand."),
        ("When a form has an error, the page says in text which field is wrong and what is wrong with it.",
         "People with a screen reader, colour-blind people and people with a cognitive disability.",
         "Put a clear error message in text by the field, not just a red border."),
    ),
    "3.3.2": _h(
        "both",
        ("Elk veld heeft een label of instructie, zodat je weet wat je moet invullen.",
         "Iedereen, en vooral mensen met een schermlezer of een cognitieve beperking.",
         "Geef elk veld een zichtbaar label en zeg vooraf welke vorm je verwacht, zoals \"dd-mm-jjjj\"."),
        ("Every field has a label or instruction, so you know what to fill in.",
         "Everyone, and especially people with a screen reader or a cognitive disability.",
         "Give every field a visible label and say beforehand which format you expect, such as \"dd-mm-yyyy\"."),
    ),
    "3.3.3": _h(
        "both",
        ("Als de pagina weet hoe je een fout oplost, zegt ze dat erbij.",
         "Mensen met een cognitieve beperking of dyslexie.",
         "Schrijf foutmeldingen met een oplossing: \"Vul een e-mailadres in met een @, bijvoorbeeld "
         "naam@voorbeeld.nl\"."),
        ("When the page knows how to fix an error, it says so.",
         "People with a cognitive disability or dyslexia.",
         "Write error messages with a solution: \"Enter an email address with an @, for example "
         "name@example.com\"."),
    ),
    "3.3.4": _h(
        "developer",
        ("Bij juridische of financiële handelingen, of bij het wijzigen van gegevens, kun je controleren, verbeteren "
         "of terugdraaien voordat het definitief is.",
         "Iedereen, en vooral mensen met een cognitieve beperking of dyslexie.",
         "Laat een overzicht zien voor het verzenden, of geef een manier om het ongedaan te maken."),
        ("For legal or financial transactions, or when changing data, you can check, correct or undo before it is "
         "final.",
         "Everyone, and especially people with a cognitive disability or dyslexia.",
         "Show an overview before sending, or offer a way to undo it."),
    ),
    "3.3.7": _h(
        "developer",
        ("Wat je eerder in hetzelfde proces hebt ingevuld, hoef je niet opnieuw in te typen.",
         "Mensen met een cognitieve of motorische beperking.",
         "Vul gegevens die al bekend zijn vooraf in, of laat ze kiezen, zoals \"factuuradres is hetzelfde als "
         "afleveradres\"."),
        ("What you filled in earlier in the same process, you do not have to type again.",
         "People with a cognitive or motor disability.",
         "Fill in data that is already known, or let people select it, such as \"billing address is the same as "
         "delivery address\"."),
    ),
    "3.3.8": _h(
        "developer",
        ("Inloggen vraagt geen geheugentest of puzzel, zoals een wachtwoord overtypen zonder te mogen plakken, of een "
         "moeilijke captcha.",
         "Mensen met een cognitieve beperking, dyslexie of een geheugenprobleem.",
         "Sta plakken en wachtwoordbeheerders toe, en bied inloggen met een link of code als alternatief voor "
         "puzzels."),
        ("Logging in does not require a memory test or puzzle, such as retyping a password without being allowed to "
         "paste, or a difficult captcha.",
         "People with a cognitive disability, dyslexia or memory problems.",
         "Allow pasting and password managers, and offer logging in with a link or code as an alternative to "
         "puzzles."),
    ),
    "4.1.2": _h(
        "developer",
        ("Elk bedieningselement heeft in de code een naam, een rol (zoals knop of selectievakje) en een toestand die "
         "hulpsoftware kan lezen.",
         "Mensen met een schermlezer of spraakbesturing.",
         "Gebruik echte HTML-elementen, geef knoppen zonder tekst een naam (bijvoorbeeld met aria-label) en gebruik "
         "ARIA alleen volgens de regels."),
        ("Every control has a name, a role (such as button or checkbox) and a state in the code that assistive "
         "software can read.",
         "People with a screen reader or speech control.",
         "Use real HTML elements, give buttons without text a name (for example with aria-label) and use ARIA only "
         "by its rules."),
    ),
    "4.1.3": _h(
        "developer",
        ("Meldingen die verschijnen zonder dat de focus verplaatst, zoals \"Opgeslagen\" of \"5 resultaten\", worden "
         "door hulpsoftware voorgelezen.",
         "Mensen met een schermlezer.",
         "Zet zulke meldingen in een element met role=\"status\" of role=\"alert\"."),
        ("Messages that appear without moving the focus, such as \"Saved\" or \"5 results\", are read out by "
         "assistive software.",
         "People with a screen reader.",
         "Put such messages in an element with role=\"status\" or role=\"alert\"."),
    ),
}
