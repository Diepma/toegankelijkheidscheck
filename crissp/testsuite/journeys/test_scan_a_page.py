"""Journey 'Een pagina scannen' / 'Scan a page' (E2-F4-01): from a URL to the report, in Dutch and English.

It scans W3C's deliberately inaccessible demo page (D-12), the one real site a journey may reach; the URL check
(E2-F1-01) rightly refuses the product's own test pages inside Docker.
"""

import re

import pytest

DEMO = "https://www.w3.org/WAI/demos/bad/before/home.html"

TEXT = {
    "nl": {
        "title": "Een pagina scannen",
        "intro": (
            "Je vult het adres van een webpagina in, Toegankelijkheidscheck toetst haar automatisch aan WCAG 2.2 "
            "niveau A en AA, en je leest het rapport: eerst wat er mis is per succescriterium, daarna wat een persoon "
            "nog moet checken. Deze handleiding scant de demopagina van W3C, die expres ontoegankelijk is gemaakt."
        ),
        "language": "Nederlands",
        "open": "Open Toegankelijkheidscheck in je browser. Kies rechtsboven je taal.",
        "start_screen": "Het startscherm: één veld voor het adres en één knop.",
        "label": "Adres van de pagina (URL)",
        "fill": "Vul het adres in van de pagina die je wilt controleren.",
        "submit": "Scan starten",
        "click_submit": "Klik op 'Scan starten'. Je hoeft geen e-mailadres of account op te geven.",
        "progress": "Scan gestart",
        "see_progress": "Tijdens de scan zegt de app wat ze doet; een schermlezer leest dat ook voor.",
        "done": "Scan klaar",
        "see_done": "Na ongeveer een halve minuut is de scan klaar.",
        "summary": "Problemen gevonden:",
        "see_summary": "Bovenaan staat hoeveel problemen er zijn, bij hoeveel succescriteria, en hoeveel criteria "
        "een persoon nog moet checken.",
        "proof": "Een automatische scan bewijst nooit dat een pagina toegankelijk is.",
        "see_proof": "De app zegt er altijd bij dat een automatische scan niet bewijst dat de pagina toegankelijk is.",
        "problems": "Problemen per succescriterium",
        "see_problems": "Daaronder de problemen per succescriterium, het ernstigste eerst, met wat het betekent, "
        "voor wie het een probleem is en hoe je het oplost.",
        "details": "Technische details",
        "open_details": "Voor de ontwikkelaar: klap de technische details open.",
        "html": "HTML-fragment",
        "see_details": "Nu zie je de axe-regel, de selector en het HTML-fragment van elk element, altijd als tekst.",
        "check": "Nog door een persoon te checken",
        "see_check": "Onderaan de succescriteria waar de scan niets vond, maar die een persoon nog moet checken.",
    },
    "en": {
        "title": "Scan a page",
        "intro": (
            "You enter the address of a web page, Toegankelijkheidscheck checks it automatically against WCAG 2.2 "
            "level A and AA, and you read the report: first what is wrong per success criterion, then what a person "
            "still has to check. This guide scans W3C's demo page, which was made inaccessible on purpose."
        ),
        "language": "English",
        "open": "Open Toegankelijkheidscheck in your browser. Choose your language at the top right.",
        "start_screen": "The start screen: one field for the address and one button.",
        "label": "Address of the page (URL)",
        "fill": "Enter the address of the page you want to check.",
        "submit": "Start scan",
        "click_submit": "Click 'Start scan'. You do not have to give an email address or create an account.",
        "progress": "Scan started",
        "see_progress": "During the scan the app says what it is doing; a screen reader reads that out too.",
        "done": "Scan finished",
        "see_done": "After about half a minute the scan is finished.",
        "summary": "Issues found:",
        "see_summary": "At the top: how many issues there are, for how many success criteria, and how many criteria "
        "a person still has to check.",
        "proof": "An automatic scan never proves that a page is accessible.",
        "see_proof": "The app always adds that an automatic scan does not prove the page is accessible.",
        "problems": "Issues per success criterion",
        "see_problems": "Below: the issues per success criterion, most severe first, with what it means, who it is a "
        "problem for and how to fix it.",
        "details": "Technical details",
        "open_details": "For the developer: open the technical details.",
        "html": "HTML fragment",
        "see_details": "Now you see the axe rule, the selector and the HTML fragment of each element, always as text.",
        "check": "Still to be checked by a person",
        "see_check": "At the bottom: the success criteria where the scan found nothing, but a person still has to "
        "check them.",
    },
}


def test_every_text_exists_in_every_language():
    assert set(TEXT["nl"]) == set(TEXT["en"])
    assert all(value.strip() for texts in TEXT.values() for value in texts.values())


@pytest.mark.parametrize("lang", ["nl", "en"])
def test_scan_a_page(page, journey, lang):
    t = TEXT[lang]
    j = journey(id="scan-a-page", lang=lang, level="beginner", order=1, title=t["title"], intro=t["intro"],
                capabilities=["scan-url", "report"])

    page.goto("/")
    j.click(page.get_by_role("button", name=t["language"], exact=True), t["open"])
    j.see(page.get_by_role("button", name=t["language"], exact=True), t["start_screen"], attribute=("aria-pressed", "true"))

    field = page.get_by_label(t["label"])
    j.fill(field, DEMO, t["fill"])
    j.click(page.get_by_role("button", name=t["submit"]), t["click_submit"])

    status = page.locator("p.progress[role=status]")
    j.see(status, t["see_progress"], has_text=t["progress"])

    j.see(page.get_by_role("heading", name=t["done"]), t["see_done"], timeout=120_000)
    j.see(page.get_by_text(t["summary"]).first, t["see_summary"])
    j.see(page.get_by_text(t["proof"]).first, t["see_proof"])
    j.see(page.get_by_role("heading", name=t["problems"]), t["see_problems"])

    details = page.get_by_role("button", name=re.compile(t["details"])).first
    assert details.get_attribute("aria-expanded") == "false"
    j.click(details, t["open_details"])
    j.see(details, t["see_details"], attribute=("aria-expanded", "true"))
    fragment = page.locator("pre code").first
    assert "<" in fragment.inner_text(), "the HTML fragment is shown as text, not rendered"
    assert page.get_by_text(t["html"]).first.is_visible()

    j.see(page.get_by_role("heading", name=t["check"]), t["see_check"])
