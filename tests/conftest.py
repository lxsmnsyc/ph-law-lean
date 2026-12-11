"""Shared paths and loaders for the contract tests."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def files_in(folder: Path, pattern: str = "*.json") -> list[Path]:
    """Sorted files under `folder`, or an empty list when it does not exist."""
    if not folder.is_dir():
        return []
    return sorted(folder.rglob(pattern))


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT
