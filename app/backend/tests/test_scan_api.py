"""The scan API (E2-F2-01): POST /api/scans starts a scan in the background, GET /api/scans/{id} follows it.

The statuses go queued → running → done, or failed with a reason in Dutch and English. A refused URL is a 422 before
anything is stored; too many starts from one client in a minute is a 429. One scan at a time per backend.
"""

import threading
import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app import db, scans
from app.main import create_app
from app.models import Scan
from app.scan import engine
from app.scan.engine import ScanAborted, ScanResult


def _client(runner: scans.Runner, rate_limit: scans.RateLimit | None = None) -> TestClient:
    return TestClient(create_app(runner=runner, rate_limit=rate_limit or scans.RateLimit(per_minute=1000)))


def _wait_until_finished(client: TestClient, scan_id: int, timeout: float = 60) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        body = client.get(f"/api/scans/{scan_id}").json()
        if body["status"] in ("done", "failed"):
            return body
        time.sleep(0.1)
    raise AssertionError(f"scan {scan_id} did not finish within {timeout}s")


def _stored(scan_id: int) -> Scan:
    with db.session() as session:
        return session.get(Scan, scan_id)


def _empty_result(url: str) -> ScanResult:
    return ScanResult(url=url, violations=(), needs_review=())


# --- Starting a scan ---------------------------------------------------------------------------------------------


def test_a_scan_starts_with_202_and_an_id_and_is_stored_as_queued(test_pages, test_policy):
    runner = scans.Runner(policy=test_policy, scan=lambda url, policy: _empty_result(url))
    client = _client(runner)  # no `with`: the runner does not start, so the scan stays queued
    response = client.post("/api/scans", json={"url": f"{test_pages}/good.html"})
    assert response.status_code == 202
    body = response.json()
    assert body["status"] == "queued"
    assert response.headers["location"] == f"/api/scans/{body['id']}"
    stored = _stored(body["id"])
    assert stored.url == f"{test_pages}/good.html"
    assert stored.status == "queued"


@pytest.mark.parametrize(
    ("url", "reason"),
    [
        ("file:///etc/passwd", "scheme"),
        ("http://user:secret@site.test/", "credentials"),
        ("not a url", "invalid"),
        ("http://nowhere.test/", "unresolvable"),
        ("http://decoy.test/", "not_public"),
    ],
)
def test_a_refused_url_gives_422_with_the_reason_in_both_languages_and_stores_nothing(test_policy, decoy, url, reason):
    runner = scans.Runner(policy=test_policy, scan=lambda url, policy: pytest.fail("no scan may start"))
    with db.session() as session:
        before = len(session.scalars(select(Scan)).all())
    response = _client(runner).post("/api/scans", json={"url": url})
    assert response.status_code == 422
    body = response.json()
    assert body["reason"] == reason
    assert body["message"]["nl"] and body["message"]["en"]
    assert body["message"]["nl"] != body["message"]["en"]
    with db.session() as session:
        assert len(session.scalars(select(Scan)).all()) == before
    assert decoy.hits == []


def test_a_start_without_a_url_is_422(test_policy):
    runner = scans.Runner(policy=test_policy)
    assert _client(runner).post("/api/scans", json={}).status_code == 422


def test_an_unknown_scan_is_404(test_policy):
    response = _client(scans.Runner(policy=test_policy)).get("/api/scans/999999999")
    assert response.status_code == 404


# --- The statuses ------------------------------------------------------------------------------------------------


def test_a_scan_goes_from_queued_through_running_to_done_with_its_result(test_pages, test_policy):
    seen = []

    def fake_scan(url, policy):
        seen.append(_stored(scan_id).status)
        return engine.ScanResult(
            url=url,
            violations=(engine.Finding("image-alt", ("1.1.1",), "critical", "Images need alt",
                                       (engine.Element("img", '<img src="a.png">'),)),),
            needs_review=(),
            blocked=("http://example.com/x.png",),
        )

    runner = scans.Runner(policy=test_policy, scan=fake_scan)
    client = _client(runner)
    scan_id = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
    assert client.get(f"/api/scans/{scan_id}").json()["status"] == "queued"
    runner.run_one(scan_id)
    assert seen == ["running"]
    body = client.get(f"/api/scans/{scan_id}").json()
    assert body["status"] == "done"
    assert body["reason"] is None and body["message"] is None
    assert body["finished_at"]
    result = body["result"]
    assert result["axe_version"] == engine.AXE_VERSION
    assert result["violations"] == [
        {"rule": "image-alt", "criteria": ["1.1.1"], "impact": "critical", "help": "Images need alt",
         "elements": [{"target": "img", "html": '<img src="a.png">'}]}
    ]
    assert result["needs_review"] == []
    assert result["blocked"] == ["http://example.com/x.png"]


def test_a_scan_that_aborts_fails_with_the_reason_in_both_languages(test_pages, test_policy):
    def aborting(url, policy):
        raise ScanAborted("timeout")

    runner = scans.Runner(policy=test_policy, scan=aborting)
    client = _client(runner)
    scan_id = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
    runner.run_one(scan_id)
    body = client.get(f"/api/scans/{scan_id}").json()
    assert body["status"] == "failed"
    assert body["reason"] == "timeout"
    assert body["message"] == engine.ABORT_MESSAGES["timeout"]
    assert body["result"] is None


def test_a_scan_that_breaks_unexpectedly_fails_without_showing_the_internal_error(test_pages, test_policy):
    def breaking(url, policy):
        raise RuntimeError("secret internal detail")

    runner = scans.Runner(policy=test_policy, scan=breaking)
    client = _client(runner)
    scan_id = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
    runner.run_one(scan_id)
    body = client.get(f"/api/scans/{scan_id}").json()
    assert body["status"] == "failed"
    assert body["reason"] == "error"
    assert "secret" not in str(body)
    assert body["message"]["nl"] and body["message"]["en"]


def test_scans_left_queued_or_running_by_a_stopped_backend_are_failed_as_interrupted_on_start(test_policy):
    with db.session() as session:
        left = [Scan(url="https://site.test/", status=status) for status in ("queued", "running")]
        session.add_all(left)
        session.commit()
        ids = [scan.id for scan in left]
    with _client(scans.Runner(policy=test_policy, scan=lambda url, policy: _empty_result(url))) as client:
        for scan_id in ids:
            body = client.get(f"/api/scans/{scan_id}").json()
            assert body["status"] == "failed"
            assert body["reason"] == "interrupted"
            assert body["message"]["nl"] and body["message"]["en"]


def test_one_scan_at_a_time_per_backend(test_pages, test_policy):
    running = 0
    most = 0
    lock = threading.Lock()

    def slow_scan(url, policy):
        nonlocal running, most
        with lock:
            running += 1
            most = max(most, running)
        time.sleep(0.2)
        with lock:
            running -= 1
        return _empty_result(url)

    with _client(scans.Runner(policy=test_policy, scan=slow_scan)) as client:
        ids = [client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"] for _ in range(3)]
        for scan_id in ids:
            assert _wait_until_finished(client, scan_id)["status"] == "done"
    assert most == 1


# --- Too many requests -------------------------------------------------------------------------------------------


def test_too_many_starts_from_one_client_in_a_minute_give_429(test_pages, test_policy):
    runner = scans.Runner(policy=test_policy, scan=lambda url, policy: _empty_result(url))
    client = _client(runner, scans.RateLimit(per_minute=2))
    url = f"{test_pages}/good.html"
    one = {"X-Forwarded-For": "203.0.113.7"}
    assert client.post("/api/scans", json={"url": url}, headers=one).status_code == 202
    assert client.post("/api/scans", json={"url": url}, headers=one).status_code == 202
    response = client.post("/api/scans", json={"url": url}, headers=one)
    assert response.status_code == 429
    assert int(response.headers["retry-after"]) > 0
    assert response.json()["message"]["nl"] and response.json()["message"]["en"]
    # Another client still may.
    other = {"X-Forwarded-For": "203.0.113.8"}
    assert client.post("/api/scans", json={"url": url}, headers=other).status_code == 202


def test_the_client_is_the_address_nginx_saw_not_what_the_browser_claims():
    # nginx appends the address it saw ($proxy_add_x_forwarded_for): only the last entry can be trusted.
    assert scans.client_key("10.0.0.1, 203.0.113.7", "172.18.0.4") == "203.0.113.7"
    assert scans.client_key(None, "172.18.0.4") == "172.18.0.4"
    assert scans.client_key("", None) == "unknown"


def test_the_limit_counts_only_the_last_minute():
    now = [1000.0]
    limit = scans.RateLimit(per_minute=2, clock=lambda: now[0])
    assert limit.allow("a") == 0
    assert limit.allow("a") == 0
    assert limit.allow("a") > 0
    now[0] += 61
    assert limit.allow("a") == 0


# --- The whole way, on the product's own test page ---------------------------------------------------------------


def test_a_scan_of_the_broken_test_page_runs_through_the_api_from_queued_to_done(test_pages, test_policy, decoy):
    with _client(scans.Runner(policy=test_policy)) as client:
        started = client.post("/api/scans", json={"url": f"{test_pages}/broken.html"})
        assert started.status_code == 202
        body = _wait_until_finished(client, started.json()["id"])
    assert body["status"] == "done", body
    criteria = {criterion for finding in body["result"]["violations"] for criterion in finding["criteria"]}
    assert criteria == {"1.1.1", "1.4.3", "2.4.4", "3.1.1", "4.1.2"}
    assert decoy.hits == []


def test_a_scan_that_cannot_load_fails_through_the_api_with_its_reason(test_pages, test_policy):
    with _client(scans.Runner(policy=test_policy)) as client:
        started = client.post("/api/scans", json={"url": f"{test_pages}/redirect-internal"})
        body = _wait_until_finished(client, started.json()["id"])
    assert body["status"] == "failed"
    assert body["reason"] == "blocked"


# --- The runner's own edges --------------------------------------------------------------------------------------


def test_a_scan_that_is_no_longer_queued_or_does_not_exist_is_not_run_again(test_policy):
    runner = scans.Runner(policy=test_policy, scan=lambda url, policy: pytest.fail("no scan may start"))
    with db.session() as session:
        done = Scan(url="https://site.test/", status="done")
        session.add(done)
        session.commit()
    runner.run_one(done.id)
    runner.run_one(999999999)
    assert _stored(done.id).status == "done"


def test_the_runner_survives_a_scan_whose_outcome_cannot_be_recorded(test_pages, test_policy, monkeypatch):
    runner = scans.Runner(policy=test_policy, scan=lambda url, policy: _empty_result(url))
    calls = []
    real_run_one = runner.run_one

    def first_breaks(scan_id):
        calls.append(scan_id)
        if len(calls) == 1:
            raise RuntimeError("database gone")
        real_run_one(scan_id)

    monkeypatch.setattr(runner, "run_one", first_breaks)
    with _client(runner) as client:
        first = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
        second = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
        assert _wait_until_finished(client, second)["status"] == "done"
    assert calls == [first, second]


def test_stopping_a_runner_that_never_started_does_nothing(test_policy):
    scans.Runner(policy=test_policy).stop()


def test_an_empty_last_forwarded_entry_falls_back_to_the_peer():
    assert scans.client_key("203.0.113.7, ", "172.18.0.4") == "172.18.0.4"


def test_the_limit_forgets_clients_that_were_quiet_for_a_minute():
    now = [1000.0]
    limit = scans.RateLimit(per_minute=2, clock=lambda: now[0])
    limit.allow("a")
    now[0] += 61
    limit.allow("b")
    assert limit.tracked() == {"b"}


def test_the_result_names_each_criterion_with_its_names_level_and_en_301_549_clause(test_pages, test_policy):
    def fake_scan(url, policy):
        return engine.ScanResult(
            url=url,
            violations=(engine.Finding("target-size", ("2.5.8",), "serious", "Targets", ()),
                        engine.Finding("image-alt", ("1.1.1",), "critical", "Images", ())),
            needs_review=(engine.Finding("color-contrast", ("1.4.3",), None, "Contrast", ()),),
        )

    runner = scans.Runner(policy=test_policy, scan=fake_scan)
    client = _client(runner)
    scan_id = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
    runner.run_one(scan_id)
    assert client.get(f"/api/scans/{scan_id}").json()["result"]["criteria"] == [
        {"number": "1.1.1", "level": "A", "name": {"nl": "Niet-tekstuele content", "en": "Non-text Content"},
         "en301549": "9.1.1.1", "wcag": "2.1"},
        {"number": "1.4.3", "level": "AA", "name": {"nl": "Contrast (minimum)", "en": "Contrast (Minimum)"},
         "en301549": "9.1.4.3", "wcag": "2.1"},
        {"number": "2.5.8", "level": "AA",
         "name": {"nl": "Grootte van het aanwijsgebied (minimum)", "en": "Target Size (Minimum)"},
         "en301549": None, "wcag": "2.2"},
    ]


def test_every_result_lists_what_a_person_still_has_to_check(test_pages, test_policy):
    def fake_scan(url, policy):
        return engine.ScanResult(
            url=url,
            violations=(engine.Finding("image-alt", ("1.1.1",), "critical", "Images", ()),),
            needs_review=(engine.Finding("color-contrast", ("1.4.3",), None, "Contrast", ()),),
        )

    runner = scans.Runner(policy=test_policy, scan=fake_scan)
    client = _client(runner)
    scan_id = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
    runner.run_one(scan_id)
    to_check = client.get(f"/api/scans/{scan_id}").json()["result"]["to_check"]
    why = {entry["number"]: entry["why"] for entry in to_check}
    # Every criterion without an automatic finding still needs a person; one with a finding is in the issues.
    assert len(to_check) == 54
    assert "1.1.1" not in why
    assert why["1.4.3"] == "axe_unsure"
    assert why["4.1.2"] == "partly_tested"
    assert why["2.4.7"] == "not_tested"
    assert [entry["number"] for entry in to_check][:2] == ["1.2.1", "1.2.2"]
    assert to_check[0]["name"] == {"nl": "Louter-geluid en louter-videobeeld (vooraf opgenomen)",
                                   "en": "Audio-only and Video-only (Prerecorded)"}


def test_a_clean_scan_still_lists_all_55_criteria_to_check(test_pages, test_policy):
    runner = scans.Runner(policy=test_policy, scan=lambda url, policy: _empty_result(url))
    client = _client(runner)
    scan_id = client.post("/api/scans", json={"url": f"{test_pages}/good.html"}).json()["id"]
    runner.run_one(scan_id)
    assert len(client.get(f"/api/scans/{scan_id}").json()["result"]["to_check"]) == 55
