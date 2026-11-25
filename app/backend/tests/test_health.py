"""GET /api/health: the backend answers, with its status and its version."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_answers_ok_with_the_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "9.8.7")
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "9.8.7"}


def test_health_is_the_only_thing_at_api():
    assert client.get("/api/nothing-here").status_code == 404
