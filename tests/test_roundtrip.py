"""The Lean history of the Revised Penal Code round-trips to the data.

`lake exe dump rpc --at <date>` must print each file in data/rpc/versions/.
The version files keep `tools/replay.py` key order (date first, then id,
heading, text), and dump sorts keys, so each file is compared after
re-serializing it with sorted keys. Every other byte must match.
"""

import importlib.util
import json
import subprocess
from datetime import date, timedelta

import pytest

from conftest import DATA, ROOT

VERSIONS = sorted((DATA / "rpc/versions").glob("*.json"))


def load_tool():
    spec = importlib.util.spec_from_file_location("gen_lean", ROOT / "tools/gen_lean.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def tool():
    return load_tool()


def sorted_json(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def dump_at(day: str) -> str:
    result = subprocess.run(
        ["lake", "exe", "dump", "rpc", "--at", day], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


@pytest.mark.parametrize("path", VERSIONS, ids=[p.stem for p in VERSIONS])
def test_dump_equals_version(path):
    assert dump_at(path.stem) == sorted_json(path)


def test_version_files_differ_from_dump_only_in_key_order():
    for path in VERSIONS:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
        assert raw == json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def test_day_before_a_version_is_the_previous_version():
    # The text holds until the next law takes effect.
    for older, newer in [(VERSIONS[0], VERSIONS[1]), (VERSIONS[-2], VERSIONS[-1])]:
        day = (date.fromisoformat(newer.stem) - timedelta(days=1)).isoformat()
        expected = json.loads(sorted_json(older))
        expected["date"] = day
        assert dump_at(day) == json.dumps(expected, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def test_generated_lean_is_current(tool):
    files = tool.render_all("rpc")
    for rel, text in files.items():
        assert (ROOT / rel).read_text(encoding="utf-8") == text, rel
    assert tool.stale_files("rpc", files) == []


def test_generator_is_deterministic(tool):
    assert tool.render_all("rpc") == tool.render_all("rpc")


def test_lean_names(tool):
    assert tool.lean_ident("266-A", "Article") == "art266A"
    assert tool.lean_ident("88-a", "Article") == "art88a"
    assert tool.lean_ident("0", "Article") == "art0"
    assert tool.lean_ident("24", "Section") == "sec24"
    with pytest.raises(ValueError):
        tool.lean_ident("171 bis", "Article")


def test_every_listed_article_is_in_the_lean_edits(tool):
    # listed_ok proves this in Lean. This checks the generator fed it every law.
    rpc = (ROOT / "PhLaw/Rpc.lean").read_text(encoding="utf-8")
    laws = json.loads((DATA / "rpc/amendments.json").read_text(encoding="utf-8"))["laws"]
    for law in laws:
        assert f"(law.{law['id']}, [" in rpc
    assert "theorem replay_ok" in rpc and "theorem listed_ok" in rpc
