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
  "scan.url.label": "Address of the page (URL)",
  "scan.url.hint": "For example https://www.example.com/contact",
  "scan.submit": "Start scan",
  "scan.error.empty": "Enter the address of a page.",
  "scan.error.invalid": "This is not a valid web address. An address starts with http:// or https://, for example https://www.example.com.",
  "scan.error.scheme": "Only addresses that start with http:// or https:// can be checked.",
  "scan.error.failed": "The scan failed. Please try again.",
  "scan.progress.started": "Scan started for {url}.",
  "scan.progress.queued": "The scan is waiting in the queue…",
  "scan.progress.running": "Fetching the page and checking it against WCAG 2.2…",
  "scan.done.heading": "Scan finished",
  "scan.done.announce": "Scan finished for {url}. Issues found: {issues}.",
  "scan.done.body": "Scanned: {url}",
  "scan.done.issues": "Issues found: {issues}",
  "scan.done.criteria": "Success criteria with an issue: {criteria}",
  "scan.done.review": "Success criteria a person still has to check: {review}",
  "scan.done.none":
    "The automatic scan found no issues. That does not mean the page is accessible: a machine finds only some of them.",
  "scan.done.report": "The full report, with an explanation and a fix for every issue, comes in a later version.",
  "scan.done.again": "Check another page",
  "scan.limit":
    "An automatic scan finds only some of the problems. What a machine cannot judge must be checked by a person.",
};
