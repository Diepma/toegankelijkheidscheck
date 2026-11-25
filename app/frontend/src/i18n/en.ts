import type { MessageKey } from "./nl";

/** Every text a person reads, in English (D-07). */
export const en: Record<MessageKey, string> = {
  "app.name": "Toegankelijkheidscheck",
  "app.tagline":
    "Check a web page against WCAG 2.2 level A and AA. You read in plain words what is wrong, for whom it is a problem and how to fix it.",
  "app.skip": "Skip to content",
  "lang.label": "Language",
  "lang.nl": "Nederlands",
  "lang.en": "English",
  "backend.checking": "Checking the connection to the server…",
  "backend.ok": "The server is running (version {version}).",
  "backend.down": "The server cannot be reached. Try again in a few minutes.",
  "scan.heading": "Check a page",
  "scan.pilot":
    "Preview: nothing is actually scanned yet. This screen shows how a scan goes; the real scan comes in a later version.",
  "scan.url.label": "Address of the page (URL)",
  "scan.url.hint": "For example https://www.example.com/contact",
  "scan.submit": "Start scan",
  "scan.error.empty": "Enter the address of a page.",
  "scan.error.invalid": "This is not a valid web address. An address starts with http:// or https://, for example https://www.example.com.",
  "scan.error.scheme": "Only addresses that start with http:// or https:// can be checked.",
  "scan.error.failed": "The scan failed. Please try again.",
  "scan.progress.started": "Scan started for {url}.",
  "scan.progress.fetching": "Fetching the page…",
  "scan.progress.checking": "Checking the page against WCAG 2.2…",
  "scan.done.heading": "Preview scan finished",
  "scan.done.announce": "Preview scan finished for {url}.",
  "scan.done.body":
    "This was a preview: {url} was not actually fetched or checked. The report with the issues comes once the real scan exists.",
  "scan.done.again": "Check another page",
  "scan.limit":
    "An automatic scan finds only some of the problems. What a machine cannot judge must be checked by a person.",
};
