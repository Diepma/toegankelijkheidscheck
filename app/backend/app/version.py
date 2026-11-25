"""The version the backend reports: APP_VERSION (set in the image), else the repository's VERSION file."""

import os
from pathlib import Path


def repository_file(module: Path) -> Path | None:
    """The VERSION file at the root of a checkout (<root>/app/backend/app/version.py); None in an image."""
    parents = module.parents
    return parents[3] / "VERSION" if len(parents) > 3 else None


VERSION_FILE = repository_file(Path(__file__).resolve())


def current() -> str:
    from_env = os.environ.get("APP_VERSION", "").strip()
    if from_env:
        return from_env
    if VERSION_FILE is None:
        return "unknown"
    try:
        return VERSION_FILE.read_text().strip() or "unknown"
    except OSError:
        return "unknown"
