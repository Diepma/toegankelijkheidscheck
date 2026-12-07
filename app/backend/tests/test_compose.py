"""docker-compose.yml: reachable only on this machine (D-08), and no secret written into the file."""

import hashlib
import inspect
import json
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


# F-18: Chromium keeps its own sandbox inside the container. Docker's default seccomp profile forbids the user
# namespaces that sandbox needs, so the backend gets Docker's own default profile (moby/profiles seccomp/v0.3.0) with
# exactly one rule added: clone, setns and unshare (Playwright's rule for Chromium). Nothing else is loosened.
SECCOMP = ROOT / "app" / "backend" / "seccomp-chromium.json"
UPSTREAM_SHA256 = "514c38e72edc5363e87287ea87212211172c6c3251a974ca21ebfd05a56c7f5d"
USERNS_RULE = {
    "comment": "Chromium's sandbox: user namespaces (F-18)",
    "names": ["clone", "setns", "unshare"],
    "action": "SCMP_ACT_ALLOW",
}


def _profile() -> dict:
    return json.loads(SECCOMP.read_text())


def test_the_backend_runs_with_the_chromium_seccomp_profile():
    backend = _compose()["services"]["backend"]
    assert backend.get("security_opt") == ["seccomp=./app/backend/seccomp-chromium.json"]


def test_the_profile_is_docker_s_default_plus_only_the_user_namespace_rule():
    profile = _profile()
    assert profile["syscalls"][0] == USERNS_RULE
    upstream = {**profile, "syscalls": profile["syscalls"][1:]}
    canonical = json.dumps(upstream, indent="\t", ensure_ascii=False) + "\n"
    assert hashlib.sha256(canonical.encode()).hexdigest() == UPSTREAM_SHA256


def test_no_service_gets_around_seccomp_or_gains_privileges():
    for name, service in _compose()["services"].items():
        assert not service.get("privileged"), name
        assert not service.get("cap_add"), name
        for option in service.get("security_opt", []):
            assert "unconfined" not in option, name


def test_the_scan_engine_launches_chromium_with_its_sandbox():
    from app.scan import engine

    assert inspect.signature(engine.scan).parameters["sandbox"].default is True
    source = (ROOT / "app" / "backend" / "app").rglob("*.py")
    assert not [path for path in source if "sandbox=False" in path.read_text()]
