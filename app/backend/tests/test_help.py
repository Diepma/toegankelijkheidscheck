"""Help per success criterion (E2-F2-03): what it means, who is hindered, how to fix it and whose task it usually is,
in Dutch and English, for all 55 criteria; never a word that suggests a page passes."""

import re

import pytest
from fastapi.testclient import TestClient

from app import scans
from app.main import create_app
from app.scan import criteria, helptext


def test_every_criterion_has_help_and_nothing_else_has():
    assert set(helptext.HELP) == set(criteria.CRITERIA)


@pytest.mark.parametrize("number", sorted(criteria.CRITERIA))
def test_the_help_is_complete_in_both_languages(number):
    entry = helptext.HELP[number]
    assert entry.role in ("editor", "developer", "both")
    for lang in ("nl", "en"):
        text = getattr(entry, lang)
        for part in ("means", "who", "fix"):
            value = getattr(text, part)
            assert len(value) >= 20, (number, lang, part)
            assert value.endswith((".", ")")), (number, lang, part)
    assert entry.nl != entry.en


FORBIDDEN = re.compile(r"voldoet|voldoen|compliant|complies|comply|score|100\s*%|\bpasses\b|\bpass\b", re.IGNORECASE)


def test_no_help_text_says_a_page_passes_or_gives_a_score():
    for number, entry in helptext.HELP.items():
        for lang in ("nl", "en"):
            for value in vars(getattr(entry, lang)).values():
                assert not FORBIDDEN.search(value), (number, lang, value)


def test_the_forbidden_words_check_would_catch_them():
    for text in ("De pagina voldoet.", "This page is compliant.", "Score: 80", "100% toegankelijk"):
        assert FORBIDDEN.search(text)


def test_the_api_serves_the_table_with_its_help_and_sources(test_policy):
    response = TestClient(create_app(runner=scans.Runner(policy=test_policy))).get("/api/criteria")
    assert response.status_code == 200
    body = response.json()
    assert body["sources"] == criteria.SOURCES
    assert [entry["number"] for entry in body["criteria"]][:3] == ["1.1.1", "1.2.1", "1.2.2"]
    assert len(body["criteria"]) == 55
    contrast = next(entry for entry in body["criteria"] if entry["number"] == "1.4.3")
    assert contrast["en301549"] == "9.1.4.3"
    assert contrast["axe"] == "partly"
    assert contrast["role"] == "both"
    assert set(contrast["help"]) == {"nl", "en"}
    assert set(contrast["help"]["nl"]) == {"means", "who", "fix"}
    focus = next(entry for entry in body["criteria"] if entry["number"] == "2.4.7")
    assert focus["axe"] == "no"
