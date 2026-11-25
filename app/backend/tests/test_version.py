"""The version comes from APP_VERSION (the image), else the repository's VERSION file, else 'unknown'."""

from pathlib import Path

from app import version


def test_version_from_the_environment(monkeypatch):
    monkeypatch.setenv("APP_VERSION", " 1.2.3\n")
    assert version.current() == "1.2.3"


def test_version_from_the_repository_file(monkeypatch, tmp_path):
    monkeypatch.delenv("APP_VERSION", raising=False)
    (tmp_path / "VERSION").write_text("0.4.2\n")
    monkeypatch.setattr(version, "VERSION_FILE", tmp_path / "VERSION")
    assert version.current() == "0.4.2"


def test_version_unknown_without_either(monkeypatch, tmp_path):
    monkeypatch.delenv("APP_VERSION", raising=False)
    monkeypatch.setattr(version, "VERSION_FILE", tmp_path / "missing")
    assert version.current() == "unknown"


def test_the_repository_file_is_the_root_version():
    assert Path(__file__).resolve().parents[3] / "VERSION" == version.VERSION_FILE


def test_a_shallow_install_has_no_repository_file():
    # In the image the module lives at /srv/app/version.py: there is no repository above it.
    assert version.repository_file(Path("/srv/app/version.py")) is None


def test_the_repository_file_of_a_checkout():
    module = Path("/home/someone/checkout/app/backend/app/version.py")
    assert version.repository_file(module) == Path("/home/someone/checkout/VERSION")


def test_version_unknown_in_an_image_without_app_version(monkeypatch):
    monkeypatch.delenv("APP_VERSION", raising=False)
    monkeypatch.setattr(version, "VERSION_FILE", None)
    assert version.current() == "unknown"
