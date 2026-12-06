"""The scan engine (D-05): open one page in headless Chromium (Playwright) and run axe-core on it.

It answers what axe found against WCAG 2.2 A and AA: the violations, each with the success criteria it breaks, and
what axe could not decide ("incomplete"), which a person still has to check. It never says a page complies.

Every request the browser makes goes through a filtering proxy (app.scan.proxy) that checks it with urlguard and
connects only to the address it checked; what it refuses is listed in `blocked`. The tests' policy allows only their
own server on 127.0.0.1.
"""

import hashlib
import importlib.resources
import re
from dataclasses import dataclass, field
from functools import cache

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from app.scan.proxy import BLOCKED_HEADER, FilteringProxy, Policy, Traffic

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


class ScanAborted(RuntimeError):
    """The scan stopped before axe could run; `reason` is a key of ABORT_MESSAGES."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason

    def message(self, lang: str = "nl") -> str:
        return ABORT_MESSAGES[self.reason]["en" if lang == "en" else "nl"]


ABORT_MESSAGES: dict[str, dict[str, str]] = {
    "timeout": {
        "nl": "De pagina laadde niet binnen de tijdslimiet. Probeer het later opnieuw.",
        "en": "The page did not load within the time limit. Try again later.",
    },
    "too_large": {
        "nl": "De pagina is te groot om te scannen.",
        "en": "The page is too large to scan.",
    },
    "blocked": {
        "nl": "De pagina stuurde door naar een adres dat niet gescand mag worden (een intern of privé-netwerk).",
        "en": "The page redirected to an address that may not be scanned (an internal or private network).",
    },
    "unreachable": {
        "nl": "De pagina kon niet geladen worden.",
        "en": "The page could not be loaded.",
    },
}

MAX_BYTES = 20 * 1024 * 1024


def abort_reason(traffic: Traffic, otherwise: str, detail: str = "") -> ScanAborted:
    """Why a page did not load: too large and blocked explain more than the browser's own error does."""
    if traffic.too_large:
        return ScanAborted("too_large")
    if traffic.blocked:
        return ScanAborted("blocked", traffic.blocked[0])
    return ScanAborted(otherwise, detail)


def scan(
    url: str,
    policy: Policy | None = None,
    *,
    timeout_ms: int = 30_000,
    max_bytes: int = MAX_BYTES,
    sandbox: bool = True,
) -> ScanResult:
    """Check `url` (urlguard.Refused), open it through the filtering proxy, run axe with the WCAG 2.2 A/AA tags.

    Raises ScanAborted when the page cannot be scanned within the limits.
    """
    policy = policy or Policy()
    policy.check(url)
    source = axe_source()
    with FilteringProxy(policy, max_bytes) as proxy, sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            chromium_sandbox=sandbox,
            # Loopback too goes through the proxy: Chromium would bypass it for 127.0.0.1 and localhost otherwise.
            proxy={"server": proxy.url, "bypass": "<-loopback>"},
        )
        try:
            context = browser.new_context(
                bypass_csp=True, service_workers="block", accept_downloads=False,
                viewport={"width": 1280, "height": 800}, permissions=[],
            )
            context.set_default_timeout(timeout_ms)
            page = context.new_page()
            # No pop-ups: a window the page opens is closed at once.
            page.on("popup", lambda popup: popup.close())
            try:
                response = page.goto(url, wait_until="load", timeout=timeout_ms)
            except PlaywrightTimeoutError:
                raise abort_reason(proxy.traffic, "timeout") from None
            except PlaywrightError as error:
                raise abort_reason(proxy.traffic, "unreachable", str(error).splitlines()[0]) from None
            if proxy.traffic.too_large:
                raise ScanAborted("too_large")
            if response is not None and response.headers.get(BLOCKED_HEADER.lower()):
                raise ScanAborted("blocked", response.url)
            page.evaluate(source)
            raw = page.evaluate(
                "async (tags) => await axe.run(document, {runOnly: {type: 'tag', values: tags},"
                " resultTypes: ['violations', 'incomplete']})",
                list(WCAG_TAGS),
            )
        finally:
            browser.close()
        blocked = tuple(proxy.traffic.blocked)
    return ScanResult(
        url=url,
        violations=_findings(raw["violations"]),
        needs_review=_findings(raw["incomplete"]),
        blocked=blocked,
    )
