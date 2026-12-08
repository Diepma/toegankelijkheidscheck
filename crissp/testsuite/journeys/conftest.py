"""The journeys' street: the running local stack (JOURNEY_URL, default http://127.0.0.1:8081) driven by Playwright.

A journey is a test and a page (crissp/CRISSP.md, Journeys). The Journey recorder below marks every element it touches
(a pink frame with its step number), photographs it in light and dark, and writes per language:

- results/journeys/<id>/<lang>/journey.json and the screenshots (not in git, read by the dashboard)
- crissp/testsuite/journeys/pages/<id>.<lang>.md: the user documentation page (in git)

A journey that fails writes results/journeys-run/<id>/<lang>/failure.png and leaves its last good page alone.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from pathlib import Path

import pytest
from playwright.sync_api import Locator, Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]
RESULTS = Path(os.environ.get("RESULTS", ROOT / "crissp" / "testsuite" / "results"))
PAGES = Path(__file__).resolve().parent / "pages"
BASE_URL = os.environ.get("JOURNEY_URL", "http://127.0.0.1:8081").rstrip("/")
LANGS = ("nl", "en")
LEVELS = ("beginner", "professional", "advanced", "architect")
MARK = "#d6006f"  # the pink frame around what a step acts on
SEEN = "#1a7f37"  # the green frame around what a check saw


@pytest.fixture(scope="session")
def street() -> str:
    """The stack must be running; a journey never starts it, and fails (not skips) when it is not there."""
    try:
        with urllib.request.urlopen(f"{BASE_URL}/api/health", timeout=5) as answer:
            health = json.loads(answer.read())
    except OSError as error:
        pytest.fail(f"The local stack does not answer on {BASE_URL} ({error}); start it with 'docker compose up -d'.")
    assert health.get("status") == "ok", health
    return BASE_URL


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def page(browser, street) -> Page:
    context = browser.new_context(viewport={"width": 1280, "height": 900}, base_url=street, color_scheme="light")
    page = context.new_page()
    yield page
    context.close()


class Journey:
    """One journey in one language: numbered steps, each with a light and a dark screenshot."""

    def __init__(self, page: Page, *, id: str, lang: str, level: str, order: int, title: str, intro: str,
                 capabilities: list[str]):
        assert lang in LANGS, lang
        assert level in LEVELS, level
        self.page, self.id, self.lang = page, id, lang
        self.doc = {"id": id, "lang": lang, "level": level, "order": order, "title": title, "intro": intro,
                    "capabilities": capabilities, "status": "never", "steps": []}
        self.dir = RESULTS / "journeys" / id / lang
        self.run_dir = RESULTS / "journeys-run" / id / lang
        self.staging = RESULTS / "journeys-run" / id / lang / "shots"
        self.staging.mkdir(parents=True, exist_ok=True)
        for old in self.staging.glob("*.png"):
            old.unlink()

    # -- what a step does -------------------------------------------------------------------------------------------

    def _shoot(self, target: Locator | None, colour: str, label: str) -> dict[str, str]:
        n = len(self.doc["steps"]) + 1
        if target is not None:
            target.scroll_into_view_if_needed()
            target.evaluate(
                """(el, [colour, label]) => {
                    el.dataset.journeyOutline = el.style.outline;
                    el.style.outline = `4px solid ${colour}`; el.style.outlineOffset = '3px';
                    const tag = document.createElement('span'); tag.id = 'journey-tag'; tag.textContent = label;
                    const r = el.getBoundingClientRect();
                    Object.assign(tag.style, {position: 'absolute', right: `${document.documentElement.clientWidth
                        - r.left - window.scrollX + 10}px`, top: `${r.top + window.scrollY + r.height / 2 - 12}px`,
                        background: colour, color: '#fff', zIndex: 99999,
                        font: 'bold 15px/1 sans-serif', padding: '5px 8px', borderRadius: '12px'});
                    document.body.appendChild(tag);
                }""",
                [colour, label],
            )
        shots = {}
        for scheme in ("light", "dark"):
            self.page.emulate_media(color_scheme=scheme)
            name = f"{n:02d}-{scheme}.png"
            self.page.screenshot(path=self.staging / name)
            shots[scheme] = name
        self.page.emulate_media(color_scheme="light")
        if target is not None:
            target.evaluate("el => { el.style.outline = el.dataset.journeyOutline || ''; el.style.outlineOffset = '';"
                            " document.getElementById('journey-tag')?.remove(); }")
        return shots

    def _record(self, kind: str, text: str, shots: dict[str, str]) -> None:
        self.doc["steps"].append({"kind": kind, "text": text, "shots": shots})

    def show(self, text: str) -> None:
        """A step that only shows the screen as it is."""
        self._record("show", text, self._shoot(None, MARK, str(len(self.doc["steps"]) + 1)))

    def click(self, target: Locator, text: str) -> None:
        expect(target).to_be_visible()
        self._record("click", text, self._shoot(target, MARK, str(len(self.doc["steps"]) + 1)))
        target.click()

    def fill(self, target: Locator, value: str, text: str) -> None:
        expect(target).to_be_visible()
        target.fill(value)
        self._record("fill", text, self._shoot(target, MARK, str(len(self.doc["steps"]) + 1)))

    def see(self, target: Locator, text: str, *, timeout: float = 10_000, **expectation) -> None:
        """A real check: waits until it is true (visible, or the given text / attribute), then photographs it."""
        check = expect(target)
        if "has_text" in expectation:
            check.to_contain_text(expectation["has_text"], timeout=timeout)
        elif "attribute" in expectation:
            name, value = expectation["attribute"]
            check.to_have_attribute(name, value, timeout=timeout)
        else:
            check.to_be_visible(timeout=timeout)
        self._record("see", text, self._shoot(target.first, SEEN, "✓"))

    # -- the record and the page -------------------------------------------------------------------------------------

    def failed(self) -> None:
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.page.screenshot(path=self.run_dir / "failure.png", full_page=True)
        record = self.dir / "journey.json"
        if record.exists():  # the last good page stays, marked out of date
            doc = json.loads(record.read_text(encoding="utf-8"))
            doc["status"] = "outdated"
            record.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    def passed(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        for old in self.dir.glob("*.png"):
            old.unlink()
        for shot in self.staging.glob("*.png"):
            shot.replace(self.dir / shot.name)
        self.doc["status"] = "verified"
        (self.dir / "journey.json").write_text(json.dumps(self.doc, ensure_ascii=False, indent=1), encoding="utf-8")
        self._write_page()

    def _write_page(self) -> None:
        heads = {"nl": ("Stap", "Licht", "Donker", "Gecontroleerd"), "en": ("Step", "Light", "Dark", "Checked")}
        step_word, light, dark, checked = heads[self.lang]
        images = f"../../results/journeys/{self.id}/{self.lang}"
        lines = [f"# {self.doc['title']}", "", self.doc["intro"], ""]
        for n, step in enumerate(self.doc["steps"], 1):
            mark = f" ({checked} ✓)" if step["kind"] == "see" else ""
            lines += [f"## {step_word} {n}{mark}", "", step["text"], "",
                      f"![{step_word} {n} — {light}]({images}/{step['shots']['light']})",
                      f"![{step_word} {n} — {dark}]({images}/{step['shots']['dark']})", ""]
        text = "\n".join(lines)
        assert not re.search(r"(?i)password|secret|token", text), "a journey page may not mention a secret"
        PAGES.mkdir(parents=True, exist_ok=True)
        (PAGES / f"{self.id}.{self.lang}.md").write_text(text, encoding="utf-8")


@pytest.fixture
def journey(page, request):
    """journey(id=..., lang=..., ...) gives a Journey; the test's outcome decides whether its page is written."""
    made: list[Journey] = []

    def make(**kwargs) -> Journey:
        made.append(Journey(page, **kwargs))
        return made[-1]

    yield make
    failed = request.node.rep_call.failed if hasattr(request.node, "rep_call") else True
    for j in made:
        j.failed() if failed else j.passed()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        item.rep_call = report
