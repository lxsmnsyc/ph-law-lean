"""README.md and FINDINGS.md match `tools/readme.py`, and FINDINGS.md lists every finding once."""

import importlib.util

import pytest

from conftest import ROOT, load_json

spec = importlib.util.spec_from_file_location("readme_tool", ROOT / "tools" / "readme.py")
readme_tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(readme_tool)


@pytest.fixture(scope="session", autouse=True)
def lean_built():
    """Overrides the conftest fixture: these tests read only JSON and Markdown."""


def test_docs_not_stale():
    for path, blocks in readme_tool.render_blocks(readme_tool.load_findings()).items():
        text = path.read_text(encoding="utf-8")
        assert readme_tool.render(text, blocks, path.name) == text, (
            f"{path.name} is stale. Run: uv run python tools/readme.py"
        )


def test_every_finding_listed_once():
    text = (ROOT / "FINDINGS.md").read_text(encoding="utf-8")
    for path in sorted((ROOT / "data" / "findings").glob("*.json")):
        for f in load_json(path)["findings"]:
            entry = f"- **{f['id']}** ("
            assert text.count(entry) == 1, f"{f['id']} appears {text.count(entry)} times"


def test_entry_has_kind_and_existing_link():
    text = (ROOT / "FINDINGS.md").read_text(encoding="utf-8")
    for path in sorted((ROOT / "data" / "findings").glob("*.json")):
        for f in load_json(path)["findings"]:
            kind = "Lean" if f["proof"] == "lean" else "Read"
            entry = f"- **{f['id']}** ({kind}, [{f['file']}]({f['file']}))"
            assert entry in text, f"{f['id']}: kind or link is wrong"
            assert (ROOT / f["file"]).exists(), f"{f['id']}: {f['file']} does not exist"


def test_missing_closing_marker_fails():
    path = readme_tool.FINDINGS
    blocks = readme_tool.render_blocks(readme_tool.load_findings())[path]
    broken = path.read_text(encoding="utf-8").replace("<!-- /readme:findings-typo -->", "", 1)
    with pytest.raises(SystemExit):
        readme_tool.render(broken, blocks, path.name)
