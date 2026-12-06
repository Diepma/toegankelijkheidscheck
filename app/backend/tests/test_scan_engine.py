"""The scan engine on the product's own test pages: the known faults are found, a good page is clean, nothing leaves
127.0.0.1."""

import pytest

from app.scan import engine


def test_the_broken_page_gives_exactly_the_expected_success_criteria(test_pages, only_test_pages):
    result = engine.scan(f"{test_pages}/broken.html", only_test_pages)
    assert result.violated_criteria() == {"1.1.1", "1.4.3", "2.4.4", "3.1.1", "4.1.2"}
    rules = {finding.rule for finding in result.violations}
    assert {"image-alt", "color-contrast", "link-name", "button-name", "html-has-lang", "label"} <= rules


def test_each_violation_names_the_elements_and_an_impact(test_pages, only_test_pages):
    result = engine.scan(f"{test_pages}/broken.html", only_test_pages)
    image = next(finding for finding in result.violations if finding.rule == "image-alt")
    assert image.criteria == ("1.1.1",)
    assert image.impact == "critical"
    assert [element.target for element in image.elements] == ["img"]
    assert image.elements[0].html.startswith("<img")


def test_the_good_page_gives_no_violations(test_pages, only_test_pages):
    result = engine.scan(f"{test_pages}/good.html", only_test_pages)
    assert result.violations == ()
    assert result.blocked == ()
    assert result.axe_version == "4.14.1"


def test_what_axe_cannot_decide_is_left_for_a_person(test_pages, only_test_pages):
    result = engine.scan(f"{test_pages}/broken.html", only_test_pages)
    for finding in result.needs_review:
        assert finding.rule
        assert finding.elements


def test_requests_outside_the_test_server_are_blocked(test_pages, only_test_pages):
    result = engine.scan(f"{test_pages}/external.html", only_test_pages)
    assert set(result.blocked) == {"http://example.com/tracker.png", "https://example.org/script.js"}


def test_a_page_outside_the_allow_rule_is_never_opened(only_test_pages):
    with pytest.raises(PermissionError):
        engine.scan("http://example.com/", only_test_pages)


def test_axe_tags_become_success_criteria():
    assert engine.criteria(["cat.text-alternatives", "wcag2a", "wcag111", "section508"]) == ("1.1.1",)
    assert engine.criteria(["wcag2aa", "wcag1410", "wcag21aa"]) == ("1.4.10",)
    assert engine.criteria(["wcag22aa", "wcag2411"]) == ("2.4.11",)


def test_a_different_axe_file_is_refused(monkeypatch):
    engine.axe_source.cache_clear()
    monkeypatch.setattr(engine, "AXE_SHA256", "0" * 64)
    try:
        with pytest.raises(engine.AxeIntegrityError):
            engine.axe_source()
    finally:
        engine.axe_source.cache_clear()
