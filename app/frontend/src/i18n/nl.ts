/** Every text a person reads, in Dutch: the default language (D-07). en.ts must have exactly these keys. */
export const nl = {
  "app.name": "Toegankelijkheidscheck",
  "app.tagline":
    "Controleer een webpagina op WCAG 2.2 niveau A en AA. Je leest in gewone taal wat er mis is, voor wie het een probleem is en hoe je het oplost.",
  "app.skip": "Naar de inhoud",
  "lang.label": "Taal",
  "lang.nl": "Nederlands",
  "lang.en": "English",
  "backend.checking": "Verbinding met de server controleren…",
  "backend.ok": "De server draait (versie {version}).",
  "backend.down": "De server is niet bereikbaar. Probeer het over een paar minuten opnieuw.",
  "scan.heading": "Een pagina controleren",
  "scan.pilot":
    "Proefversie: er wordt nog niet echt gescand. Het scherm laat zien hoe een scan gaat; de echte scan komt in een volgende versie.",
  "scan.url.label": "Adres van de pagina (URL)",
  "scan.url.hint": "Bijvoorbeeld https://www.voorbeeld.nl/contact",
  "scan.submit": "Scan starten",
  "scan.error.empty": "Vul het adres van een pagina in.",
  "scan.error.invalid": "Dit is geen geldig webadres. Een adres begint met http:// of https://, bijvoorbeeld https://www.voorbeeld.nl.",
  "scan.error.scheme": "Alleen adressen die beginnen met http:// of https:// kunnen gecontroleerd worden.",
  "scan.error.failed": "De scan is mislukt. Probeer het opnieuw.",
  "scan.progress.started": "Scan gestart voor {url}.",
  "scan.progress.fetching": "De pagina wordt opgehaald…",
  "scan.progress.checking": "De pagina wordt getoetst aan WCAG 2.2…",
  "scan.done.heading": "Proefscan klaar",
  "scan.done.announce": "Proefscan klaar voor {url}.",
  "scan.done.body":
    "Dit was een proef: {url} is niet echt opgehaald en niet getoetst. Het rapport met de bevindingen komt zodra de echte scan er is.",
  "scan.done.again": "Nog een pagina controleren",
  "scan.limit":
    "Een automatische scan vindt maar een deel van de problemen. Wat een machine niet kan beoordelen, moet een mens controleren.",
} as const;

export type MessageKey = keyof typeof nl;
