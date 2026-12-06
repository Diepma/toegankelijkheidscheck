"""The database: one server, a database per worker, a migration that goes up and down, no .env."""

import os
import uuid

from sqlalchemy import create_engine, inspect, select

from app import db
from app.models import Scan
from tests import pg


def test_every_worker_has_its_own_database_name():
    assert pg.worker_database_name("gw0") == "test_gw0"
    assert pg.worker_database_name("gw7") == "test_gw7"
    assert pg.worker_database_name(None) == "test_main"


def test_this_session_runs_on_this_workers_database(database_url):
    expected = pg.worker_database_name(os.environ.get("PYTEST_XDIST_WORKER"))
    assert database_url.rsplit("/", 1)[1] == expected
    assert db.database_url() == database_url


def test_a_row_in_one_workers_database_is_not_visible_in_another(pg_admin_url):
    suffix = uuid.uuid4().hex[:6]
    names = [f"test_iso_gw0_{suffix}", f"test_iso_gw1_{suffix}"]
    urls = [pg.create_database(pg_admin_url, name) for name in names]
    engines = []
    try:
        for url in urls:
            pg.migrate(url)
            engines.append(create_engine(url))
        with db.session(engines[0]) as session:
            session.add(Scan(url="https://example.test/", status="queued"))
            session.commit()
        with db.session(engines[0]) as session:
            assert len(session.scalars(select(Scan)).all()) == 1
        with db.session(engines[1]) as session:
            assert session.scalars(select(Scan)).all() == []
    finally:
        for engine in engines:
            engine.dispose()
        for name in names:
            pg.drop_database(pg_admin_url, name)


def test_a_scan_gets_an_id_and_a_creation_time(db_session):
    scan = Scan(url="https://example.test/page", status="queued")
    db_session.add(scan)
    db_session.flush()
    assert scan.id is not None
    assert scan.created_at is not None
    assert scan.created_at.tzinfo is not None


def test_the_migration_goes_up_and_down(pg_admin_url):
    name = f"test_migrate_{uuid.uuid4().hex[:6]}"
    url = pg.create_database(pg_admin_url, name)
    try:
        pg.migrate(url)
        assert _tables(url) >= {"scans", "alembic_version"}
        assert _columns(url, "scans") == {
            "id", "url", "status", "created_at", "reason", "result", "started_at", "finished_at",
        }
        pg.downgrade(url)
        assert "scans" not in _tables(url)
        pg.migrate(url)
        assert "scans" in _tables(url)
    finally:
        pg.drop_database(pg_admin_url, name)


def test_the_app_reads_its_database_from_the_environment_never_from_a_dotenv(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text("DATABASE_URL=postgresql+psycopg://real:secret@prod.example/app\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL")
    assert db.database_url() is None


def _tables(url: str) -> set[str]:
    engine = create_engine(url)
    try:
        return set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def _columns(url: str, table: str) -> set[str]:
    engine = create_engine(url)
    try:
        return {column["name"] for column in inspect(engine).get_columns(table)}
    finally:
        engine.dispose()


def test_the_app_keeps_one_engine_per_database_and_closes_them_on_dispose():
    first = db.engine()
    assert first is not None
    assert db.engine() is first
    db.dispose()
    assert db.engine() is not first
