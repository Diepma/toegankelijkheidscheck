"""GET /api/health: the backend answers, with its status, its version and whether the database is reachable."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_answers_ok_with_the_version_and_the_database(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "9.8.7")
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "9.8.7", "database": "ok"}


def test_health_says_when_the_database_is_unreachable(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "9.8.7")
    # Port 1 on loopback: nothing listens there, so the connection is refused at once.
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://nobody:nothing@127.0.0.1:1/none")
    response = client.get("/api/health")
    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "version": "9.8.7", "database": "unreachable"}


def test_health_says_when_no_database_is_configured(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "9.8.7")
    monkeypatch.delenv("DATABASE_URL")
    response = client.get("/api/health")
    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "version": "9.8.7", "database": "not configured"}


def test_health_is_the_only_thing_at_api():
    assert client.get("/api/nothing-here").status_code == 404
