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
  "scan.url.label": "Adres van de pagina (URL)",
  "scan.url.hint": "Bijvoorbeeld https://www.voorbeeld.nl/contact",
  "scan.submit": "Scan starten",
  "scan.error.empty": "Vul het adres van een pagina in.",
  "scan.error.invalid": "Dit is geen geldig webadres. Een adres begint met http:// of https://, bijvoorbeeld https://www.voorbeeld.nl.",
  "scan.error.scheme": "Alleen adressen die beginnen met http:// of https:// kunnen gecontroleerd worden.",
  "scan.error.failed": "De scan is mislukt. Probeer het opnieuw.",
  "scan.progress.started": "Scan gestart voor {url}.",
  "scan.progress.queued": "De scan staat in de wachtrij…",
  "scan.progress.running": "De pagina wordt opgehaald en getoetst aan WCAG 2.2…",
  "scan.done.heading": "Scan klaar",
  "scan.done.announce": "Scan klaar voor {url}. Problemen gevonden: {issues}.",
  "scan.done.body": "Gescand: {url}",
  "scan.done.issues": "Problemen gevonden: {issues}",
  "scan.done.criteria": "Succescriteria met een probleem: {criteria}",
  "scan.done.review": "Succescriteria die een persoon nog moet checken: {review}",
  "scan.done.none":
    "De automatische scan vond geen problemen. Dat zegt niet dat de pagina toegankelijk is: een machine vindt maar een deel.",
  "scan.done.report": "Het volledige rapport, met per probleem uitleg en een oplossing, komt in een volgende versie.",
  "scan.done.again": "Nog een pagina controleren",
  "scan.limit":
    "Een automatische scan vindt maar een deel van de problemen. Wat een machine niet kan beoordelen, moet een mens controleren.",
} as const;

export type MessageKey = keyof typeof nl;
