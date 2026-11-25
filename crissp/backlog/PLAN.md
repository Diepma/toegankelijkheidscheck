# Plan

## Why

Organisations must make their websites accessible: government bodies under the Besluit digitale toegankelijkheid
overheid (with a statement in the Digitoegankelijk register), companies under the European Accessibility Act since
June 2025. Toegankelijkheidscheck tells them, and the editors who keep their pages, what stands in the way of people
with a disability, in plain words, against WCAG 2.2 AA and EN 301 549 — and is honest that a machine finds only part
of it. The backlog now builds the skeleton (E1), then the first scan of one URL.

## Principles

1. **Honest over reassuring**: an automatic scan never says a page complies; what a machine cannot judge is shown
   as *still to check by a person*.
2. **The editor understands it**: every issue says in plain Dutch (and English) what is wrong, who is hindered and how
   to fix it; the technical detail is one fold away for developers.
3. **We practise what we check**: Toegankelijkheidscheck itself meets WCAG 2.2 AA, in both themes and both languages.
4. **Safe to point at anything**: a URL a person types in is untrusted; the product never reaches into a network it
   should not, and never shows a scanned page's HTML unescaped.
5. **Norms are traceable**: every issue links to its success criterion and its EN 301 549 clause.

## Order of work

| Phase | What | Items |
|---|---|---|
| 0 | C.R.I.S.S.P. in place: the agreement, the backlog, the guards | E1 — the skeleton: backend, frontend, the Compose stack, each with tests (F-01, F-02) |
| 1 | The first scan: one URL, automatic, the report in the app | E2 — safe fetching (F-03), the scan mapped to WCAG 2.2 and EN 301 549 (F-04, F-08), the report screen (F-09), a journey |
| 2 | A site crawl, uploaded HTML, PDF export | later |
| 3 | Guided manual checks, then the accessibility statement | later; online only after D-08 is revisited |
