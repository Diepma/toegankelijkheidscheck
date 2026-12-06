"""The scan engine (D-05): open one page in headless Chromium (Playwright) and run axe-core on it.

It answers what axe found against WCAG 2.2 A and AA: the violations, each with the success criteria it breaks, and
what axe could not decide ("incomplete"), which a person still has to check. It never says a page complies.

Every request the page makes passes `allow(url)`; what it refuses is aborted and listed in `blocked`. The SSRF guard
of E2-F1 plugs in there; the tests allow only 127.0.0.1.
"""

import hashlib
import importlib.resources
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache

from playwright.sync_api import Route, sync_playwright

# axe-core 4.14.1, as shipped in axe-playwright-python 0.1.10; byte for byte the axe.min.js of the npm package
# axe-core@4.14.1 (the frontend's copy). A different file is refused.
AXE_SHA256 = "29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c"
AXE_VERSION = "4.14.1"
WCAG_TAGS = ("wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa")

_CRITERION_TAG = re.compile(r"^wcag(\d)(\d)(\d{1,2})$")


@dataclass(frozen=True)
class Element:
    target: str
    html: str


@dataclass(frozen=True)
class Finding:
    rule: str
    criteria: tuple[str, ...]
    impact: str | None
    help: str
    elements: tuple[Element, ...]


@dataclass(frozen=True)
class ScanResult:
    url: str
    violations: tuple[Finding, ...]
    needs_review: tuple[Finding, ...]
    blocked: tuple[str, ...] = field(default=())
    axe_version: str = AXE_VERSION

    def violated_criteria(self) -> set[str]:
        return {criterion for finding in self.violations for criterion in finding.criteria}


class AxeIntegrityError(RuntimeError):
    pass


@cache
def axe_source() -> str:
    data = (importlib.resources.files("axe_playwright_python") / "axe.min.js").read_bytes()
    if hashlib.sha256(data).hexdigest() != AXE_SHA256:
        raise AxeIntegrityError("axe.min.js is not the pinned axe-core " + AXE_VERSION)
    return data.decode("utf-8")


def criteria(tags: list[str]) -> tuple[str, ...]:
    """The success criteria in axe's tags: wcag111 → 1.1.1, wcag1410 → 1.4.10."""
    found = []
    for tag in tags:
        match = _CRITERION_TAG.match(tag)
        if match:
            found.append(".".join(match.groups()))
    return tuple(found)


def _findings(results: list[dict]) -> tuple[Finding, ...]:
    return tuple(
        Finding(
            rule=result["id"],
            criteria=criteria(result.get("tags", [])),
            impact=result.get("impact"),
            help=result.get("help", ""),
            elements=tuple(
                Element(target=" ".join(map(str, node.get("target", []))), html=node.get("html", ""))
                for node in result.get("nodes", [])
            ),
        )
        for result in results
    )


def scan(
    url: str,
    allow: Callable[[str], bool],
    *,
    timeout_ms: int = 30_000,
    sandbox: bool = True,
) -> ScanResult:
    """Open `url`, let it settle, run axe with the WCAG 2.2 A/AA tags and answer what it found."""
    source = axe_source()
    blocked: list[str] = []

    def guard(route: Route) -> None:
        if allow(route.request.url):
            route.continue_()
        else:
            blocked.append(route.request.url)
            route.abort("blockedbyclient")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, chromium_sandbox=sandbox)
        try:
            context = browser.new_context(
                bypass_csp=True, service_workers="block", accept_downloads=False,
                viewport={"width": 1280, "height": 800},
            )
            context.set_default_timeout(timeout_ms)
            context.route("**/*", guard)
            page = context.new_page()
            if not allow(url):
                blocked.append(url)
                raise PermissionError(f"not allowed: {url}")
            page.goto(url, wait_until="load", timeout=timeout_ms)
            page.evaluate(source)
            raw = page.evaluate(
                "async (tags) => await axe.run(document, {runOnly: {type: 'tag', values: tags},"
                " resultTypes: ['violations', 'incomplete']})",
                list(WCAG_TAGS),
            )
        finally:
            browser.close()
    return ScanResult(
        url=url,
        violations=_findings(raw["violations"]),
        needs_review=_findings(raw["incomplete"]),
        blocked=tuple(blocked),
    )
