"""One PostgreSQL server per test run, a database per worker on it (crissp/CLAUDE.md, Testing).

The controller (or the only process, without xdist) starts the server in pytest_configure and removes it in
pytest_unconfigure; each xdist worker gets its admin URL through workerinput. The session fixture creates the
worker's own database (test_gw0, test_gw1, …, test_main), migrates it, points the app at it and drops it at the end.
"""

import http.server
import os
import threading
import time
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from tests import pg


def pytest_configure(config):
    # Never a developer's database, whatever the shell exported.
    os.environ.pop("DATABASE_URL", None)
    if hasattr(config, "workerinput"):
        config.pg_admin_url = config.workerinput["pg_admin_url"]
        return
    config.pg_server = pg.start()
    config.pg_admin_url = config.pg_server.admin_url


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node):
    node.workerinput["pg_admin_url"] = node.config.pg_admin_url


def pytest_unconfigure(config):
    server = getattr(config, "pg_server", None)
    if server:
        server.stop()


@pytest.fixture(scope="session")
def pg_admin_url(request) -> str:
    return request.config.pg_admin_url


@pytest.fixture(scope="session", autouse=True)
def database_url(pg_admin_url):
    """This worker's own, migrated database; the app's DATABASE_URL for the whole session."""
    from app import db

    name = pg.worker_database_name(os.environ.get("PYTEST_XDIST_WORKER"))
    url = pg.create_database(pg_admin_url, name)
    pg.migrate(url)
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("DATABASE_URL", url)
        yield url
        db.dispose()
    pg.drop_database(pg_admin_url, name)


@pytest.fixture
def db_session(database_url):
    """A session on this worker's database whose changes are rolled back after the test."""
    engine = create_engine(database_url)
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


# --- The scan engine: the product's own test pages on a local server, never a real website -----------------------

PAGES = Path(__file__).resolve().parent / "pages"
# Chromium's system libraries (libnss3, libasound2, …) unpacked without root, when the machine lacks them (F-16).
SYSTEM_LIBS = Path(os.environ.get("PLAYWRIGHT_SYSTEM_LIBS", "~/.cache/ms-playwright/system-libs/root")).expanduser()


def _use_unpacked_system_libs() -> None:
    lib = SYSTEM_LIBS / "usr/lib/x86_64-linux-gnu"
    if lib.is_dir():
        current = os.environ.get("LD_LIBRARY_PATH", "")
        if str(lib) not in current.split(":"):
            os.environ["LD_LIBRARY_PATH"] = f"{lib}:{current}" if current else str(lib)


class Decoy(http.server.ThreadingHTTPServer):
    """A lure on 127.0.0.2 that stands in for an internal service: no scan may ever reach it."""

    def __init__(self):
        self.hits: list[str] = []
        decoy = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                decoy.hits.append(self.path)
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"internal secret")

            def log_message(self, format, *args):  # noqa: A002
                pass

        super().__init__(("127.0.0.2", 0), Handler)

    @property
    def url(self) -> str:
        return f"http://127.0.0.2:{self.server_address[1]}"


def _pages_handler(decoy: Decoy):
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(PAGES), **kwargs)

        def do_GET(self):
            port = self.server.server_address[1]
            routes = {
                "/redirect-internal": lambda: self._redirect(f"{decoy.url}/secret"),
                "/redirect-metadata": lambda: self._redirect("http://169.254.169.254/latest/meta-data/"),
                "/redirect-good": lambda: self._redirect(f"http://127.0.0.1:{port}/good.html"),
                "/internal-image.html": lambda: self._html(
                    f'<img src="{decoy.url}/pixel.png" alt="a"><img src="http://169.254.169.254/x.png" alt="b">'
                    f'<script src="http://localhost:{decoy.server_address[1]}/x.js"></script>'
                ),
                "/rebind.html": lambda: self._html(f'<img src="http://rebind.test:{port}/good.html" alt="c">'),
                "/slow.html": self._slow,
                "/big.html": self._big,
            }
            route = routes.get(self.path)
            if route:
                route()
            else:
                super().do_GET()

        def _redirect(self, location: str):
            self.send_response(302)
            self.send_header("Location", location)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def _html(self, body: str):
            data = (
                '<!doctype html><html lang="nl"><head><meta charset="utf-8"><title>Test</title></head>'
                f"<body><main><h1>Test</h1>{body}</main></body></html>"
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _slow(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<!doctype html><title>slow</title>")
            time.sleep(20)

        def _big(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            chunk = b"<p>" + b"x" * 65536 + b"</p>"
            try:
                for _ in range(200):
                    self.wfile.write(chunk)
            except OSError:
                pass

        def log_message(self, format, *args):  # noqa: A002
            pass

    return Handler


@pytest.fixture(scope="session")
def decoy():
    server = Decoy()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(autouse=True)
def _decoy_starts_clean(request):
    if "decoy" in request.fixturenames:
        request.getfixturevalue("decoy").hits.clear()


@pytest.fixture(scope="session")
def test_pages(decoy):
    """The test pages on http://127.0.0.1:<port>/, for this worker only."""
    _use_unpacked_system_libs()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _pages_handler(decoy))
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


class FakeResolver:
    """DNS for the tests, without the network: site.test is the test server, decoy.test the lure, rebind.test
    answers the test server once and the lure after that; every other name does not exist."""

    def __init__(self):
        self.calls: list[str] = []

    def __call__(self, host: str, port: int) -> list[str]:
        self.calls.append(host)
        if host == "site.test":
            return ["127.0.0.1"]
        if host == "decoy.test":
            return ["127.0.0.2"]
        if host == "rebind.test":
            return ["127.0.0.1"] if self.calls.count("rebind.test") == 1 else ["127.0.0.2"]
        return []


@pytest.fixture
def test_policy(test_pages):
    """The policy of every scan in the tests: only the local test server (127.0.0.1 on its port), fake DNS."""
    from app.scan.proxy import Policy

    port = int(test_pages.rsplit(":", 1)[1])
    return Policy(
        resolve=FakeResolver(),
        address_allowed=lambda address, p: str(address) == "127.0.0.1" and p == port,
        connect_timeout=3,
    )
