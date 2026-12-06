"""The norm table (E2-F2-02): the 55 success criteria of WCAG 2.2 A and AA, their EN 301 549 clause, and the link of
every axe rule the scan uses to the criteria it tests (F-04, F-08)."""

import pytest
from playwright.sync_api import sync_playwright

from app.scan import criteria, engine


def test_the_table_has_exactly_the_55_criteria_of_wcag_22_a_and_aa():
    assert len(criteria.CRITERIA) == 55
    levels = [criterion.level for criterion in criteria.CRITERIA.values()]
    assert levels.count("A") == 31
    assert levels.count("AA") == 24


def test_4_1_1_parsing_is_not_in_the_table_it_was_removed_in_22():
    assert "4.1.1" not in criteria.CRITERIA


def test_every_criterion_has_its_number_both_names_and_the_21_or_22_mark():
    for number, criterion in criteria.CRITERIA.items():
        assert criterion.number == number
        assert criterion.name_nl.strip() and criterion.name_en.strip(), number
        assert criterion.wcag in ("2.1", "2.2"), number


def test_every_criterion_from_21_has_its_en_301_549_clause_and_the_new_ones_say_it_does_not_know_them_yet():
    new = {number for number, criterion in criteria.CRITERIA.items() if criterion.wcag == "2.2"}
    assert new == {"2.4.11", "2.5.7", "2.5.8", "3.2.6", "3.3.7", "3.3.8"}
    for number, criterion in criteria.CRITERIA.items():
        if number in new:
            assert criterion.en301549 is None, number
        else:
            assert criterion.en301549 == f"9.{number}", number
    assert "V3.2.1" in criteria.SOURCES["en301549"]


@pytest.mark.parametrize(
    ("number", "level", "nl", "en", "clause", "wcag"),
    [
        ("1.4.3", "AA", "Contrast (minimum)", "Contrast (Minimum)", "9.1.4.3", "2.1"),
        ("2.5.8", "AA", "Grootte van het aanwijsgebied (minimum)", "Target Size (Minimum)", None, "2.2"),
        ("1.2.1", "A", "Louter-geluid en louter-videobeeld (vooraf opgenomen)",
         "Audio-only and Video-only (Prerecorded)", "9.1.2.1", "2.1"),
        ("3.3.7", "A", "Overbodige invoer", "Redundant Entry", None, "2.2"),
        ("1.4.10", "AA", "Reflow", "Reflow", "9.1.4.10", "2.1"),
        ("4.1.2", "A", "Naam, rol, waarde", "Name, Role, Value", "9.4.1.2", "2.1"),
    ],
)
def test_samples_against_the_sources(number, level, nl, en, clause, wcag):
    criterion = criteria.CRITERIA[number]
    assert (criterion.level, criterion.name_nl, criterion.name_en, criterion.en301549, criterion.wcag) == (
        level, nl, en, clause, wcag,
    )


def test_the_sources_and_their_versions_are_named():
    assert set(criteria.SOURCES) == {"wcag", "wcag_nl", "en301549", "axe"}
    assert engine.AXE_VERSION in criteria.SOURCES["axe"]
    assert "WCAG22-nl" in criteria.SOURCES["wcag_nl"]


def test_every_rule_points_only_at_criteria_in_the_table():
    for rule, numbers in criteria.RULES.items():
        assert numbers, rule
        assert set(numbers) <= set(criteria.CRITERIA), rule


def test_what_axe_can_test_follows_from_the_rules():
    tested = {number for numbers in criteria.RULES.values() for number in numbers}
    for number, criterion in criteria.CRITERIA.items():
        assert criterion.axe == (number in tested), number
    assert criteria.CRITERIA["1.4.3"].axe
    assert not criteria.CRITERIA["2.4.7"].axe


@pytest.fixture(scope="module")
def axe_rules() -> dict[str, list[str]]:
    """The rules the pinned axe-core runs for the scan's WCAG tags, with their tags, straight from axe itself."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.set_content("<!doctype html><title>t</title>")
            page.evaluate(engine.axe_source())
            rules = page.evaluate(
                "(tags) => axe.getRules(tags).map((rule) => [rule.ruleId, rule.tags])", list(engine.WCAG_TAGS)
            )
        finally:
            browser.close()
    return dict(rules)


def test_every_axe_rule_the_scan_uses_is_linked(axe_rules):
    # A new axe-core with a rule the table does not know fails here, until the rule is linked by hand.
    assert set(axe_rules) == set(criteria.RULES)


def test_each_link_agrees_with_axe_s_own_tags_within_a_and_aa(axe_rules):
    for rule, tags in axe_rules.items():
        from_tags = tuple(number for number in engine.criteria(tags) if number in criteria.CRITERIA)
        assert criteria.RULES[rule] == from_tags, rule


def test_the_scan_names_criteria_from_the_table_never_a_aaa_one(test_pages, test_policy):
    result = engine.scan(f"{test_pages}/broken.html", test_policy)
    for finding in result.violations + result.needs_review:
        assert finding.criteria == criteria.RULES[finding.rule]


def test_a_rule_outside_the_table_keeps_only_its_a_and_aa_criteria():
    assert criteria.for_rule("scrollable-region-focusable") == ("2.1.1",)
    assert criteria.for_rule("some-future-rule", ["wcag213", "wcag143", "best-practice"]) == ("1.4.3",)
