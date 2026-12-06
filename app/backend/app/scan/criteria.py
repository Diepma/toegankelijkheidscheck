"""The norm (E2-F2-02, D-04): the 55 success criteria of WCAG 2.2 level A and AA, and which axe rule tests which.

Per criterion: number, level, the name in Dutch and English, the EN 301 549 clause, whether it was already in WCAG
2.1 or is new in 2.2 (F-08), and whether axe can test it (in part). EN 301 549 V3.2.1 follows WCAG 2.1: its clause
for a criterion is 9.<number> (1.4.3 → 9.1.4.3); the six criteria new in 2.2 it does not know yet (None). 4.1.1
Parsing was removed in WCAG 2.2 and is not here.

RULES links every rule the pinned axe-core runs for the scan's tags to its criteria; a test compares it with axe's
own rules, so a new axe-core with a rule this table does not know fails until the rule is linked here by hand.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass

SOURCES = {
    "wcag": "WCAG 2.2, W3C Recommendation, https://www.w3.org/TR/WCAG22/",
    "wcag_nl": "WCAG 2.2, geautoriseerde Nederlandse vertaling, 12 juni 2024, "
    "https://www.w3.org/Translations/WCAG22-nl-20240612/",
    "en301549": "ETSI EN 301 549 V3.2.1 (2021-03), clause 9 (Web), follows WCAG 2.1",
    "axe": "axe-core 4.14.1, axe.getRules for the tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa",
}

NEW_IN_22 = frozenset({"2.4.11", "2.5.7", "2.5.8", "3.2.6", "3.3.7", "3.3.8"})

# number, level, Dutch name (the authorized translation), English name (WCAG 2.2)
_TABLE = [
    ("1.1.1", "A", "Niet-tekstuele content", "Non-text Content"),
    ("1.2.1", "A", "Louter-geluid en louter-videobeeld (vooraf opgenomen)", "Audio-only and Video-only (Prerecorded)"),
    ("1.2.2", "A", "Ondertitels voor doven en slechthorenden (vooraf opgenomen)", "Captions (Prerecorded)"),
    ("1.2.3", "A", "Audiodescriptie of media-alternatief (vooraf opgenomen)",
     "Audio Description or Media Alternative (Prerecorded)"),
    ("1.2.4", "AA", "Ondertitels voor doven en slechthorenden (live)", "Captions (Live)"),
    ("1.2.5", "AA", "Audiodescriptie (vooraf opgenomen)", "Audio Description (Prerecorded)"),
    ("1.3.1", "A", "Info en relaties", "Info and Relationships"),
    ("1.3.2", "A", "Betekenisvolle volgorde", "Meaningful Sequence"),
    ("1.3.3", "A", "Zintuiglijke eigenschappen", "Sensory Characteristics"),
    ("1.3.4", "AA", "Weergavestand", "Orientation"),
    ("1.3.5", "AA", "Identificeer het doel van de input", "Identify Input Purpose"),
    ("1.4.1", "A", "Gebruik van kleur", "Use of Color"),
    ("1.4.2", "A", "Geluidsbediening", "Audio Control"),
    ("1.4.3", "AA", "Contrast (minimum)", "Contrast (Minimum)"),
    ("1.4.4", "AA", "Herschalen van tekst", "Resize Text"),
    ("1.4.5", "AA", "Afbeeldingen van tekst", "Images of Text"),
    ("1.4.10", "AA", "Reflow", "Reflow"),
    ("1.4.11", "AA", "Contrast van niet-tekstuele content", "Non-text Contrast"),
    ("1.4.12", "AA", "Tekstafstand", "Text Spacing"),
    ("1.4.13", "AA", "Content bij hover of focus", "Content on Hover or Focus"),
    ("2.1.1", "A", "Toetsenbord", "Keyboard"),
    ("2.1.2", "A", "Geen toetsenbordval", "No Keyboard Trap"),
    ("2.1.4", "A", "Enkel teken sneltoetsen", "Character Key Shortcuts"),
    ("2.2.1", "A", "Timing aanpasbaar", "Timing Adjustable"),
    ("2.2.2", "A", "Pauzeren, stoppen, verbergen", "Pause, Stop, Hide"),
    ("2.3.1", "A", "Drie flitsen of beneden drempelwaarde", "Three Flashes or Below Threshold"),
    ("2.4.1", "A", "Blokken omzeilen", "Bypass Blocks"),
    ("2.4.2", "A", "Paginatitel", "Page Titled"),
    ("2.4.3", "A", "Focus volgorde", "Focus Order"),
    ("2.4.4", "A", "Linkdoel (in context)", "Link Purpose (In Context)"),
    ("2.4.5", "AA", "Meerdere manieren", "Multiple Ways"),
    ("2.4.6", "AA", "Koppen en labels", "Headings and Labels"),
    ("2.4.7", "AA", "Focus zichtbaar", "Focus Visible"),
    ("2.4.11", "AA", "Focus niet bedekt (minimum)", "Focus Not Obscured (Minimum)"),
    ("2.5.1", "A", "Aanwijzergebaren", "Pointer Gestures"),
    ("2.5.2", "A", "Aanwijzerannulering", "Pointer Cancellation"),
    ("2.5.3", "A", "Label in naam", "Label in Name"),
    ("2.5.4", "A", "Bewegingsactivering", "Motion Actuation"),
    ("2.5.7", "AA", "Sleepbewegingen", "Dragging Movements"),
    ("2.5.8", "AA", "Grootte van het aanwijsgebied (minimum)", "Target Size (Minimum)"),
    ("3.1.1", "A", "Taal van de pagina", "Language of Page"),
    ("3.1.2", "AA", "Taal van onderdelen", "Language of Parts"),
    ("3.2.1", "A", "Bij focus", "On Focus"),
    ("3.2.2", "A", "Bij input", "On Input"),
    ("3.2.3", "AA", "Consistente navigatie", "Consistent Navigation"),
    ("3.2.4", "AA", "Consistente identificatie", "Consistent Identification"),
    ("3.2.6", "A", "Consistente hulp", "Consistent Help"),
    ("3.3.1", "A", "Foutidentificatie", "Error Identification"),
    ("3.3.2", "A", "Labels of instructies", "Labels or Instructions"),
    ("3.3.3", "AA", "Foutsuggestie", "Error Suggestion"),
    ("3.3.4", "AA", "Foutpreventie (wettelijk, financieel, gegevens)", "Error Prevention (Legal, Financial, Data)"),
    ("3.3.7", "A", "Overbodige invoer", "Redundant Entry"),
    ("3.3.8", "AA", "Toegankelijke authenticatie (minimum)", "Accessible Authentication (Minimum)"),
    ("4.1.2", "A", "Naam, rol, waarde", "Name, Role, Value"),
    ("4.1.3", "AA", "Statusberichten", "Status Messages"),
]

# Every rule axe-core 4.14.1 runs for the scan's tags → the A/AA criteria it tests (its own tags; AAA left out).
RULES: dict[str, tuple[str, ...]] = {
    "area-alt": ("2.4.4", "4.1.2"),
    "aria-allowed-attr": ("4.1.2",),
    "aria-braille-equivalent": ("4.1.2",),
    "aria-command-name": ("4.1.2",),
    "aria-conditional-attr": ("4.1.2",),
    "aria-deprecated-role": ("4.1.2",),
    "aria-hidden-body": ("1.3.1", "4.1.2"),
    "aria-hidden-focus": ("4.1.2",),
    "aria-input-field-name": ("4.1.2",),
    "aria-meter-name": ("1.1.1",),
    "aria-progressbar-name": ("1.1.1",),
    "aria-prohibited-attr": ("4.1.2",),
    "aria-required-attr": ("4.1.2",),
    "aria-required-children": ("1.3.1",),
    "aria-required-parent": ("1.3.1",),
    "aria-roledescription": ("4.1.2",),
    "aria-roles": ("4.1.2",),
    "aria-tab-name": ("4.1.2",),
    "aria-toggle-field-name": ("4.1.2",),
    "aria-tooltip-name": ("4.1.2",),
    "aria-valid-attr": ("4.1.2",),
    "aria-valid-attr-value": ("4.1.2",),
    "audio-caption": ("1.2.1",),
    "autocomplete-valid": ("1.3.5",),
    "avoid-inline-spacing": ("1.4.12",),
    "blink": ("2.2.2",),
    "button-name": ("4.1.2",),
    "bypass": ("2.4.1",),
    "color-contrast": ("1.4.3",),
    "css-orientation-lock": ("1.3.4",),
    "definition-list": ("1.3.1",),
    "dlitem": ("1.3.1",),
    "document-title": ("2.4.2",),
    "duplicate-id-aria": ("4.1.2",),
    "form-field-multiple-labels": ("3.3.2",),
    "frame-focusable-content": ("2.1.1",),
    "frame-title": ("4.1.2",),
    "frame-title-unique": ("4.1.2",),
    "html-has-lang": ("3.1.1",),
    "html-lang-valid": ("3.1.1",),
    "html-xml-lang-mismatch": ("3.1.1",),
    "image-alt": ("1.1.1",),
    "input-button-name": ("4.1.2",),
    "input-image-alt": ("1.1.1", "4.1.2"),
    "label": ("4.1.2",),
    "label-content-name-mismatch": ("2.5.3",),
    "link-in-text-block": ("1.4.1",),
    "link-name": ("2.4.4", "4.1.2"),
    "list": ("1.3.1",),
    "listitem": ("1.3.1",),
    "marquee": ("2.2.2",),
    "meta-refresh": ("2.2.1",),
    "meta-viewport": ("1.4.4",),
    "nested-interactive": ("4.1.2",),
    "no-autoplay-audio": ("1.4.2",),
    "object-alt": ("1.1.1",),
    "p-as-heading": ("1.3.1",),
    "role-img-alt": ("1.1.1",),
    "scrollable-region-focusable": ("2.1.1",),  # axe also tags 2.1.3, which is AAA
    "select-name": ("4.1.2",),
    "server-side-image-map": ("2.1.1",),
    "summary-name": ("4.1.2",),
    "svg-img-alt": ("1.1.1",),
    "table-fake-caption": ("1.3.1",),
    "target-size": ("2.5.8",),
    "td-has-header": ("1.3.1",),
    "td-headers-attr": ("1.3.1",),
    "th-has-data-cells": ("1.3.1",),
    "valid-lang": ("3.1.2",),
    "video-caption": ("1.2.2",),
}

_TESTED = frozenset(number for numbers in RULES.values() for number in numbers)


@dataclass(frozen=True)
class Criterion:
    number: str
    level: str
    name_nl: str
    name_en: str
    wcag: str  # "2.1": already in WCAG 2.1 (and EN 301 549); "2.2": new in 2.2
    en301549: str | None
    axe: bool  # axe can test it, at least in part

    def view(self) -> dict:
        return {
            "number": self.number,
            "level": self.level,
            "name": {"nl": self.name_nl, "en": self.name_en},
            "en301549": self.en301549,
            "wcag": self.wcag,
        }


CRITERIA: dict[str, Criterion] = {
    number: Criterion(
        number=number,
        level=level,
        name_nl=name_nl,
        name_en=name_en,
        wcag="2.2" if number in NEW_IN_22 else "2.1",
        en301549=None if number in NEW_IN_22 else f"9.{number}",
        axe=number in _TESTED,
    )
    for number, level, name_nl, name_en in _TABLE
}


_CRITERION_TAG = re.compile(r"^wcag(\d)(\d)(\d{1,2})$")


def from_tags(tags: Iterable[str]) -> tuple[str, ...]:
    """The success criteria in axe's tags: wcag111 → 1.1.1, wcag1410 → 1.4.10 (any level)."""
    return tuple(".".join(match.groups()) for tag in tags if (match := _CRITERION_TAG.match(tag)))


def for_rule(rule: str, tags: Iterable[str] = ()) -> tuple[str, ...]:
    """The A/AA criteria of an axe rule: from RULES, or for a rule it does not know, from axe's tags."""
    if rule in RULES:
        return RULES[rule]
    return tuple(number for number in from_tags(tags) if number in CRITERIA)


def _sort_key(number: str) -> tuple[int, ...]:
    return tuple(int(part) for part in number.split("."))


def to_check(violated: Iterable[str], unsure: Iterable[str]) -> list[dict]:
    """Every criterion without an automatic finding, in WCAG order, with why a person still has to check it: axe
    could not decide (axe_unsure), axe tests only part of it (partly_tested) or axe cannot test it (not_tested).
    A scan never shows a criterion as passed."""
    violated, unsure = set(violated), set(unsure)
    return [
        {
            "number": number,
            "level": criterion.level,
            "name": {"nl": criterion.name_nl, "en": criterion.name_en},
            "why": "axe_unsure" if number in unsure else "partly_tested" if criterion.axe else "not_tested",
        }
        for number, criterion in CRITERIA.items()
        if number not in violated
    ]


def views(numbers: Iterable[str]) -> list[dict]:
    """The criteria among `numbers`, in WCAG order, as the API shows them."""
    return [CRITERIA[number].view() for number in sorted(set(numbers) & set(CRITERIA), key=_sort_key)]
