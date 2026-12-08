# Toegankelijkheidscheck — how we work in this repository

Read this first in every session (the root CLAUDE.md loads it). It is the agreement between the product owner (MarcelD) and Claude on how
Toegankelijkheidscheck is built, tested, released and run. Keep it current: when a way of working changes, change it here (in
the same commit). The backlog (`crissp/backlog/`) holds *what* to build; this file holds *how*. It is the C.R.I.S.S.P.
framework ([CRISSP.md](CRISSP.md): Consistent, Repeatable, Innovative, Secure, Scalable, Programming) filled in for
Toegankelijkheidscheck. Where the work stands and the backlog: ask the crissp tools (`brief`, `backlog`; the crissp MCP server, registered
in `.mcp.json`) instead of reading the backlog files; write findings, decisions, epics, features and PBIs with `finding`,
`decision`, `epic`, `feature` and `item` instead of editing them.

## The product

- The parts, by default (CRISSP.md, *The product's place*): `app/backend/`, `app/frontend/`, and `docker-compose.yml`
  at the root that runs them together locally. The first PBIs build that skeleton; the UX suite walks it once it runs.
  A design before then is `crissp ux --propose <walk>`; `crissp/uxsuite/` holds only its configuration.

Toegankelijkheidscheck checks web pages against WCAG 2.2 level A and AA and says, in plain words, what is wrong,
for whom it is a problem and how to fix it, with the matching EN 301 549 clause for every success criterion (D-04). It
is for organisations that must comply (government bodies with an entry in the Digitoegankelijk register, companies
under the European Accessibility Act) and their content editors first; developers second, with the technical detail
(rule, selector, HTML fragment) one fold away (D-03).

- **What it checks** (D-02): one URL first; a crawl of one site (same domain, a page limit, `robots.txt`) next; uploaded
  HTML with the same engine. PDF is parked.
- **How** (D-05): automatic checks with axe-core in a real Chromium (Playwright) first; a guided manual checklist for
  the criteria a machine cannot judge comes after. An automatic scan never says a page *complies*.
- **The report** (D-06): in the app first, then a PDF export; an accessibility statement (the Digitoegankelijk model,
  status A–E) only once the manual checks exist.
- **The parts** (D-09, D-10): `app/backend/` — Python 3.15, FastAPI, SQLAlchemy + Alembic on PostgreSQL, Playwright +
  axe-core as the scan engine; `app/frontend/` — Vite, React, TypeScript, served by nginx that proxies `/api`;
  `docker-compose.yml` — backend, frontend and PostgreSQL. The backend exists (E1-F1-01: `/api/health`, which also
  reports the database) with its database layer (E1-F1-02: SQLAlchemy, Alembic, table `scans`) and the scan API (E2-F2-01:
  `POST /api/scans` → 202, `GET /api/scans/{id}`; one scan at a time on a thread in the backend, 10 starts a minute
  per client) with the norm table (E2-F2-02: `app/scan/criteria.py`, the 55 criteria and every axe rule linked) and their help (E2-F2-03: `app/scan/helptext.py`, served by
  `GET /api/criteria`; every result lists `to_check`). The URL screen ends in the report (E2-F3-02:
  `src/components/Report.tsx` on `src/report/build.ts`; problems per criterion, most severe first, details behind
  buttons with `aria-expanded`, the scanned HTML only ever as text).
- **Where it runs** (D-08): locally with Docker Compose on `http://127.0.0.1:8081` (F-15; inside the container nginx still listens on 8080). `.env` (from `.env.example`, never
  committed) holds `DB_PASSWORD` and `APP_PORT`; only the frontend publishes a port, on 127.0.0.1; the backend runs
  `alembic upgrade head` on start. There is no production and no
  cluster yet; going online is its own decision, after the SSRF guard (F-03) is in place.
- **Languages** (D-07): every text a person reads exists in Dutch (the default) and English. Release notes in both.
- **Words**: *succescriterium / success criterion*, *bevinding / issue*, *scan*, *handmatige check / manual check*.
  Never *compliant*, *voldoet* or *100% toegankelijk* on the strength of an automatic scan alone; never a score that
  suggests a page passes WCAG when only machines looked at it.

## Testing — the product owner drives, never on a schedule

| Command | What it does |
|---|---|
| `crissp/check.sh --plan` | Shows what changed since the last green state, what it would run and how long |
| `crissp/check.sh` | Runs only what the changes can affect, then moves the release certificate to this commit |
| `crissp/check-all.sh` | The full run |

- **What `crissp/check.sh` runs** (`crissp/testsuite/suites.json`): a change under `app/backend/` → `backend` (pytest
  under coverage, spread over the workers) and `backend-lint` (ruff); under `app/frontend/` → `frontend` (`npm test`,
  Vitest). Notes and the backlog (`*.md`, `crissp/backlog/`) → nothing. Shared ground → the full run:
  `docker-compose.yml`, any `Dockerfile`, `requirements.txt`, `package-lock.json`.
- **Journeys** (`journeys`, full run only): pytest + Playwright from the backend venv drive the running stack
  (`JOURNEY_URL`, default `http://127.0.0.1:8081`) and need internet (D-12); the stack must be up and rebuilt
  (`crissp deploy`) or the journey tests old code. Each journey writes its record and screenshots to
  `crissp/testsuite/results/journeys/` and its page per language to `crissp/testsuite/journeys/pages/`.
- **Today**: `backend`, `backend-lint`, the coverage gate and `frontend` run. The backend tests start their own
  PostgreSQL server as a Docker container (`postgres:18-alpine`, random port and password on 127.0.0.1, removed at
  the end), so **Docker Desktop must be running**; `TEST_DATABASE_ADMIN_URL` points them at another throwaway server. Node 24 comes from nvm (`~/.nvm`); the
  frontend's tests include an axe check of every screen state in both languages; colour contrast is checked on the colour
  tokens of both themes (light and dark), because jsdom does not paint.
- **The URL screen scans for real** (E2-F3-01): the API client (`src/scan/client.ts`) replaced the simulated client
  of D-11 and the preview notice is gone. The screen's tests drive it with a hand-held client; the client's own tests
  answer it with a scripted `fetch`.
- **The scan engine's tests** need Chromium (`python -m playwright install chromium-headless-shell` in the backend
  venv) and its system libraries (once, with sudo: `apt-get install libatomic1 libnss3 libnspr4 libasound2t64`, then
  `python -m playwright install-deps chromium`); every scan in the tests may reach only the local test server.
- **Stand-ins**: the scan engine is tested only against the product's own fixed test pages (good and deliberately
  broken HTML), served by a local server inside the test run; never a real website. No real database: the tests'
  own PostgreSQL server, a database per worker.

- **Commit first**: the scripts test what is committed. **One run at a time.**
- Tests never read a developer `.env`, never touch a real database, real AI keys or real identity providers.
- **Parallel tests share one PostgreSQL server, with a database per worker**: never a server per worker. A session
  fixture (`conftest.py`) creates the worker's own database on that one server, named after `PYTEST_XDIST_WORKER`
  (`test_gw0`, `test_gw1`, …, `test_main` without xdist), migrates it, and drops it at the end.

## Releasing — nothing goes to production untested

- **Today**: there is no release. The product runs locally (`docker compose up`); `crissp deploy` without a flag
  rebuilds the Compose services once they exist. The cluster half of `crissp/deploy/deploy.json` keeps its example
  values on purpose, so a cluster deploy stops (D-08).
- **The gate**: a green `crissp/check-all.sh` (at most 7 days old) and a green `crissp/check.sh` for every change since,
  on exactly the commit, on a clean tree.
- **Release notes**: `CHANGELOG.md`, newest first, one entry per version, each line in Dutch and in English
  (D-07). The version is in `VERSION` (semantic versioning: 0.x while the skeleton and the first scan are built).

- Deploy only when the product owner asks. Never edit the tree while a deploy or a check run is busy.
- **Release notes are Claude's job, always, without asking**, in the same piece of work as the change.
- Git: the product owner pushes. Never commit generated or large files.

## Security

- **Never in git or an image**: `.env` files, keys, scan results of other people's sites, uploaded HTML, database
  dumps (the root `.gitignore` covers them). Secrets live in an untracked `.env` (later `.env.production`).
- **The trust line that matters most**: the backend fetches URLs a person types in. Before anything is reachable by
  others, it refuses private, loopback and link-local addresses, other schemes than `http(s)` and redirects that lead
  there, with a time and size limit — each proven by a security test (F-03).
- Scanned pages are untrusted: their HTML is never rendered unescaped in the frontend or a report (a security test).
- Chromium always keeps its sandbox (never `--no-sandbox`). In Docker the backend runs with
  `app/backend/seccomp-chromium.json`: Docker's default profile (moby/profiles seccomp/v0.3.0) plus only `clone`,
  `setns` and `unshare` for that sandbox (F-18); a test holds it to exactly that. A newer upstream profile is taken
  over by hand, with the test's hash.
- **A person's yes**: making the app reachable from outside this machine, any key, any public access.

## Fixing — every fix proves itself

- Every fix starts with a test that **fails without the fix** (undo the fix, see it fail, restore).
- One commit per finding or item: `F-xx: <what>` or `E1-01: <what>`, with what was wrong, how it was fixed, the proof.
- Parallel work: agents in their own git worktrees, grouped by part, each running its part's tests before reporting.
  Claude reviews, merges, updates the findings and release notes. Agents never edit `crissp/backlog/`.
- Report to the product owner per fix: what was wrong, how it was fixed, how it is proven.

## Documentation

- `README.md` says what the product is and how to start it (F-05). Journeys (`crissp/testsuite/journeys/`) become
  the user documentation once the frontend has screens: every journey is a test and a page, in Dutch and English.
- Help texts per success criterion (what it means, who is hindered, how to fix it) live in the product itself, in both
  languages, and are tested for completeness.
- Never in docs or screenshots: scans of real third-party sites or customer names. The one exception (D-12): the
  journey 'Een pagina scannen' (`crissp/testsuite/journeys/test_scan_a_page.py`) and the UX walk `first-scan` scan W3C's
  deliberately inaccessible demo page, because the URL check rightly refuses the product's own test pages inside Docker.
  Its screenshots stay in `results/` (not in git); the pages in `crissp/testsuite/journeys/pages/` hold only text.

## The backlog

- `crissp/backlog/`: README (item format, definition of done), PLAN, DECISIONS (D-xx), one file per epic
  (`E<n>-<slug>.md`), and FINDINGS (observations F-xx, collected while working).
- Status: `todo` · `doing` · `review` · `done`. Only the product owner accepts; accepted work moves to
  `crissp/backlog/done/`.
- New observations go to FINDINGS.md right away (`F-next | where seen | what | goes to`).
- A security scanner writes its findings here as F-rows, with `docs/stories/NN-<slug>/STORY.md` as their plan.

## Sessions that stay small

Every step Claude takes resends the whole conversation so far, so a long session costs more with every step; the fixed
context (this agreement, the tools) is small. Keeping sessions short saves the most:

- **A fresh session per item**: `/clear` when one item is done and the next starts; `brief`, `backlog` and git bring
  back what is needed. `/compact` in the middle of a long item, steered (`/compact keep E6-F1-02 and the failing test`).
- **Heavy output stays out of the conversation**: a browser check and its screenshots run in a subagent that reports
  what is wrong; the checks start with `run` and are read with `status`, only the failures; searching the code is an
  Explore agent's job, so the files it reads stay in its context.
- **Narrow questions**: name the file or the function, one screen or flow at a time. Every file read stays in the
  history for the rest of the session.
- **Agents on separate parts**, each briefed narrowly, so they do not each rediscover the same files.
- **The lighter model and effort for routine work** (release notes, small fixes), the strongest for design and hard bugs.
- The Activity page (`crissp dashboard`, `/activity`) shows each session's history; past 300k tokens it says to start
  fresh.

## Working with the product owner

- Act when the intent is clear; ask only for real choices that are expensive to undo, with a recommendation.
- Be honest about what is and is not done; never report something as green that was not run.
- Anything that leaves the machine or cannot be undone (push, deploy, delete, a production change) waits for an
  explicit yes for that action.
