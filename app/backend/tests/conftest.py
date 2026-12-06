"""One PostgreSQL server per test run, a database per worker on it (crissp/CLAUDE.md, Testing).

The controller (or the only process, without xdist) starts the server in pytest_configure and removes it in
pytest_unconfigure; each xdist worker gets its admin URL through workerinput. The session fixture creates the
worker's own database (test_gw0, test_gw1, …, test_main), migrates it, points the app at it and drops it at the end.
"""

import os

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
