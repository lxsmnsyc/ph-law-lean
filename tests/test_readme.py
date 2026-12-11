"""README.md matches the output of `tools/readme.py`, and lists every finding once."""

import importlib.util

import pytest

from conftest import ROOT, load_json

spec = importlib.util.spec_from_file_location("readme_tool", ROOT / "tools" / "readme.py")
readme_tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(readme_tool)


@pytest.fixture(scope="session", autouse=True)
def lean_built():
    """Overrides the conftest fixture: these tests read only JSON and Markdown."""


def test_readme_not_stale():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme_tool.render(text) == text, "README.md is stale. Run: uv run python tools/readme.py"


def test_every_finding_listed_once():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for path in sorted((ROOT / "data" / "findings").glob("*.json")):
        for f in load_json(path)["findings"]:
            entry = f"- **{f['id']}** ("
            assert text.count(entry) == 1, f"{f['id']} appears {text.count(entry)} times"
