"""docker-compose.yml: reachable only on this machine (D-08), and no secret written into the file."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
COMPOSE = ROOT / "docker-compose.yml"


def _compose() -> dict:
    return yaml.safe_load(COMPOSE.read_text())


def _published_ports(compose: dict) -> list[tuple[str, str]]:
    return [(name, str(port)) for name, service in compose["services"].items() for port in service.get("ports", [])]


def test_the_stack_has_a_backend_a_frontend_and_a_database():
    assert set(_compose()["services"]) == {"db", "backend", "frontend"}


def test_only_the_frontend_publishes_a_port_and_only_on_loopback():
    ports = _published_ports(_compose())
    assert [name for name, _ in ports] == ["frontend"]
    for _, port in ports:
        assert port.startswith("127.0.0.1:"), port
        assert port == "127.0.0.1:${APP_PORT:-8080}:8080"


def test_a_port_without_an_address_would_be_caught():
    assert not "8080:8080".startswith("127.0.0.1:")
    assert not "0.0.0.0:8080:8080".startswith("127.0.0.1:")


def test_every_service_has_a_healthcheck():
    for name, service in _compose()["services"].items():
        assert "healthcheck" in service, name


def test_no_secret_is_written_into_the_file():
    text = COMPOSE.read_text()
    # Every password comes from the environment (.env), and is required, never defaulted.
    for line in text.splitlines():
        if "POSTGRES_PASSWORD" in line or "DATABASE_URL" in line:
            assert "${DB_PASSWORD:?" in line, line
    assert not re.search(r"(?i)(password|secret|token|key)\s*[:=]\s*['\"]?[A-Za-z0-9]{8,}", text)


def test_the_example_env_names_the_settings_without_values():
    lines = [line for line in (ROOT / ".env.example").read_text().splitlines() if line and not line.startswith("#")]
    settings = dict(line.split("=", 1) for line in lines)
    assert settings["DB_PASSWORD"] == ""
    assert set(settings) == {"DB_PASSWORD", "APP_PORT"}
