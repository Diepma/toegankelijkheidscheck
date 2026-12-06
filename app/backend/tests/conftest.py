"""One PostgreSQL server per test run, a database per worker on it (crissp/CLAUDE.md, Testing).

The controller (or the only process, without xdist) starts the server in pytest_configure and removes it in
pytest_unconfigure; each xdist worker gets its admin URL through workerinput. The session fixture creates the
worker's own database (test_gw0, test_gw1, …, test_main), migrates it, points the app at it and drops it at the end.
"""

import http.server
import os
import threading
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


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PAGES), **kwargs)

    def log_message(self, format, *args):  # noqa: A002
        pass


@pytest.fixture(scope="session")
def test_pages():
    """The test pages on http://127.0.0.1:<port>/, for this worker only."""
    _use_unpacked_system_libs()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture
def only_test_pages(test_pages):
    """The allow rule of every scan in the tests: the local test server, nothing else."""
    prefix = test_pages + "/"
    return lambda url: url.startswith(prefix) or url.startswith("data:")
