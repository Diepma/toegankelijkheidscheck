"""The tests' own PostgreSQL server: one container per test run, a database per worker on it.

Never a developer's .env, never a real database: the server is started here, with a random password and a random
port on 127.0.0.1, and removed when the run ends. TEST_DATABASE_ADMIN_URL points the run at another throwaway
server instead (for a machine without Docker); it must be a server the tests may create and drop databases on.
"""

import os
import secrets
import subprocess
import time
import uuid
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url

IMAGE = "postgres:18-alpine"
LABEL = "toegankelijkheidscheck.test=1"
BACKEND = Path(__file__).resolve().parent.parent


class Server:
    """A running test server: its admin URL and, when this run started it, its container."""

    def __init__(self, admin_url: str, container: str | None = None):
        self.admin_url = admin_url
        self.container = container

    def stop(self) -> None:
        if self.container:
            subprocess.run(["docker", "rm", "-f", self.container], capture_output=True, check=False)  # noqa: S603, S607


def start() -> Server:
    given = os.environ.get("TEST_DATABASE_ADMIN_URL")
    if given:
        return Server(given)
    name = f"tgc-test-pg-{uuid.uuid4().hex[:8]}"
    password = secrets.token_hex(16)
    try:
        subprocess.run(  # noqa: S603
            ["docker", "run", "-d", "--rm", "--name", name, "--label", LABEL,  # noqa: S607
             "-e", f"POSTGRES_PASSWORD={password}", "-p", "127.0.0.1::5432", IMAGE],
            capture_output=True, text=True, check=True, timeout=300,
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        detail = getattr(error, "stderr", "") or str(error)
        raise RuntimeError(
            "The tests need their own PostgreSQL server and could not start one with Docker. "
            f"Is Docker Desktop running?\n{detail.strip()}"
        ) from error
    server = Server("", name)
    try:
        port = subprocess.run(  # noqa: S603
            ["docker", "port", name, "5432/tcp"],  # noqa: S607
            capture_output=True, text=True, check=True,
        ).stdout.split()[0].rsplit(":", 1)[1]
        host = os.environ.get("TEST_DATABASE_HOST", "127.0.0.1")
        server.admin_url = URL.create(
            "postgresql+psycopg", username="postgres", password=password, host=host, port=int(port),
            database="postgres",
        ).render_as_string(hide_password=False)
        _wait_until_ready(server.admin_url)
    except BaseException:
        server.stop()
        raise
    return server


def _wait_until_ready(admin_url: str, seconds: float = 60) -> None:
    engine = create_engine(admin_url, connect_args={"connect_timeout": 2})
    deadline = time.monotonic() + seconds
    try:
        while True:
            try:
                with engine.connect() as connection:
                    connection.execute(text("SELECT 1"))
                return
            except Exception:
                if time.monotonic() > deadline:
                    raise
                time.sleep(0.5)
    finally:
        engine.dispose()


def worker_database_name(worker: str | None) -> str:
    """test_gw0, test_gw1, … under xdist; test_main without it."""
    return f"test_{worker or 'main'}"


def _admin(admin_url: str):
    return create_engine(admin_url, isolation_level="AUTOCOMMIT")


def create_database(admin_url: str, name: str) -> str:
    """A fresh, empty database on the test server; answers its URL."""
    engine = _admin(admin_url)
    try:
        with engine.connect() as connection:
            connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
            connection.execute(text(f'CREATE DATABASE "{name}"'))
    finally:
        engine.dispose()
    return make_url(admin_url).set(database=name).render_as_string(hide_password=False)


def drop_database(admin_url: str, name: str) -> None:
    engine = _admin(admin_url)
    try:
        with engine.connect() as connection:
            connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
    finally:
        engine.dispose()


def alembic_config(url: str) -> Config:
    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND / "migrations"))
    config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return config


def migrate(url: str, revision: str = "head") -> None:
    command.upgrade(alembic_config(url), revision)


def downgrade(url: str, revision: str = "base") -> None:
    command.downgrade(alembic_config(url), revision)
