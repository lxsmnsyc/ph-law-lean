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


@pytest.fixture(scope="session", autouse=True)
def lean_built():
    """Builds the libraries and `dump` once, before any test calls `lake exe dump`.

    Without it, the result depended on test order: a test that ran `dump` before
    another test built `PhLawTest.Stub` failed on a fresh checkout.
    """
    import subprocess

    for target in (["lake", "build"], ["lake", "build", "dump"]):
        subprocess.run(target, cwd=ROOT, check=True, capture_output=True)
