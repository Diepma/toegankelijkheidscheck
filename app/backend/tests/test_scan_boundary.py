"""Security (E2-F1-02, F-03): the browser stays inside the line. Redirects, subresources and a DNS answer that changes
after the check never reach an internal address; a scan stops within its time and size limits. The lure on 127.0.0.2
stands in for an internal service: every test checks it was not touched."""

import pytest

from app.scan import engine
from app.scan.engine import ScanAborted
from app.scan.proxy import Policy, Traffic
from tests.netutil import closed_port


def _port(test_pages: str) -> int:
    return int(test_pages.rsplit(":", 1)[1])


@pytest.mark.parametrize("path", ["/redirect-internal", "/redirect-metadata"])
def test_a_redirect_to_an_internal_address_is_blocked(test_pages, test_policy, decoy, path):
    with pytest.raises(ScanAborted) as aborted:
        engine.scan(f"{test_pages}{path}", test_policy, timeout_ms=10_000)
    assert aborted.value.reason == "blocked"
    assert decoy.hits == []


def test_a_redirect_inside_the_line_is_followed(test_pages, test_policy, decoy):
    result = engine.scan(f"{test_pages}/redirect-good", test_policy)
    assert result.violations == ()
    assert decoy.hits == []


def test_images_and_scripts_from_internal_addresses_are_blocked(test_pages, test_policy, decoy):
    result = engine.scan(f"{test_pages}/internal-image.html", test_policy)
    assert f"{decoy.url}/pixel.png" in result.blocked
    assert "http://169.254.169.254/x.png" in result.blocked
    assert f"http://localhost:{decoy.server_address[1]}/x.js" in result.blocked
    assert decoy.hits == []


def test_a_dns_answer_that_changes_after_the_check_is_caught(test_pages, test_policy, decoy):
    # rebind.test answers the test server for the first check and the lure for every lookup after that.
    with pytest.raises(ScanAborted) as aborted:
        engine.scan(f"http://rebind.test:{_port(test_pages)}/good.html", test_policy, timeout_ms=10_000)
    assert aborted.value.reason == "blocked"
    assert decoy.hits == []


def test_the_browser_connects_only_to_the_address_the_proxy_checked(test_pages, test_policy, decoy):
    # site.test exists only in the fake resolver: the page loads only because the proxy connects to what it checked,
    # never because the browser looked the name up itself.
    result = engine.scan(f"http://site.test:{_port(test_pages)}/good.html", test_policy)
    assert result.violations == ()
    assert test_policy.resolve.calls.count("site.test") >= 2
    assert decoy.hits == []


def test_a_page_that_keeps_loading_is_stopped_at_the_time_limit(test_pages, test_policy):
    with pytest.raises(ScanAborted) as aborted:
        engine.scan(f"{test_pages}/slow.html", test_policy, timeout_ms=1_500)
    assert aborted.value.reason == "timeout"


def test_a_page_that_is_too_large_is_stopped(test_pages, test_policy):
    with pytest.raises(ScanAborted) as aborted:
        engine.scan(f"{test_pages}/big.html", test_policy, max_bytes=1024 * 1024, timeout_ms=10_000)
    assert aborted.value.reason == "too_large"


def test_a_page_that_cannot_be_reached_says_so(test_pages):
    policy = Policy(address_allowed=lambda address, port: str(address) == "127.0.0.1", connect_timeout=2)
    with pytest.raises(ScanAborted) as aborted:
        engine.scan(f"http://127.0.0.1:{closed_port()}/", policy, timeout_ms=10_000)
    assert aborted.value.reason == "unreachable"


def test_an_https_page_whose_dns_answer_changes_is_caught(test_pages, test_policy, decoy):
    with pytest.raises(ScanAborted) as aborted:
        engine.scan(f"https://rebind.test:{_port(test_pages)}/", test_policy, timeout_ms=10_000)
    assert aborted.value.reason == "blocked"
    assert decoy.hits == []


def test_the_reason_a_page_did_not_load():
    assert engine.abort_reason(Traffic(too_large=True, blocked=["x"]), "timeout").reason == "too_large"
    assert engine.abort_reason(Traffic(blocked=["http://10.0.0.1/"]), "timeout").reason == "blocked"
    assert engine.abort_reason(Traffic(), "unreachable", "net::ERR").reason == "unreachable"


def test_every_stop_reads_in_dutch_and_in_english():
    for reason, texts in engine.ABORT_MESSAGES.items():
        aborted = ScanAborted(reason, "detail")
        assert aborted.message("nl") == texts["nl"]
        assert aborted.message("en") == texts["en"]
        assert aborted.message() == texts["nl"]
        assert str(aborted) == f"{reason}: detail"
    assert str(ScanAborted("timeout")) == "timeout"
