"""The database: PostgreSQL through SQLAlchemy, its address only from the environment (DATABASE_URL).

The app never reads a .env file itself; Docker Compose (or the test run) puts DATABASE_URL in the environment.
"""

import os

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session


class Base(DeclarativeBase):
    pass


def database_url() -> str | None:
    return os.environ.get("DATABASE_URL") or None


_engines: dict[str, Engine] = {}


def _engine(url: str) -> Engine:
    if url not in _engines:
        _engines[url] = create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
    return _engines[url]


def engine() -> Engine | None:
    url = database_url()
    return _engine(url) if url else None


def session(bind: Engine | None = None) -> Session:
    return Session(bind=bind or engine(), expire_on_commit=False)


def reachability() -> str:
    """ok, unreachable or not configured: what /api/health says about the database."""
    current = engine()
    if current is None:
        return "not configured"
    try:
        with current.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        return "unreachable"
    return "ok"


def dispose() -> None:
    """Close every pool this process opened."""
    while _engines:
        _engines.popitem()[1].dispose()
