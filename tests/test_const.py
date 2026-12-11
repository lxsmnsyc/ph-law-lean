"""Tests for the 1987 Constitution text: data file, source hash, generated Lean."""

import hashlib
import json
import re
import subprocess
import sys

import pytest

from conftest import DATA, ROOT, load_json

CONST = DATA / "const"
SOURCE = load_json(CONST / "source.json")
ARTICLES = load_json(CONST / "text.json")["articles"]

# Sections per Article in the 1987 Constitution. IX has four parts.
EXPECTED = {
    "preamble": 1, "art1": 1, "art2": 28, "art3": 22, "art4": 5, "art5": 2,
    "art6": 32, "art7": 23, "art8": 16, "art9A": 8, "art9B": 8, "art9C": 11,
    "art9D": 4, "art10": 21, "art11": 18, "art12": 22, "art13": 19, "art14": 19,
    "art15": 4, "art16": 12, "art17": 4, "art18": 27, "ordinance": 4,
}


def counts() -> dict:
    out: dict = {}
    for entry in ARTICLES:
        scope = entry["id"].split(".")[0]
        out[scope] = out.get(scope, 0) + 1
    return out


def test_source_hash():
    html = (CONST / "sources" / "cons1987.html").read_bytes()
    assert hashlib.sha256(html).hexdigest() == SOURCE["html_sha256"]
    recorded = (CONST / "sources" / "cons1987.html.sha256").read_text().split()[0]
    assert recorded == SOURCE["html_sha256"]


def test_text_hash():
    data = (CONST / "text.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == SOURCE["text_sha256"]
    assert SOURCE["sections"] == len(ARTICLES)


def test_section_counts_match_the_source():
    assert counts() == EXPECTED


def test_ids_are_unique_and_numbered_in_order():
    ids = [e["id"] for e in ARTICLES]
    assert len(set(ids)) == len(ids)
    last: dict = {}
    for entry in ARTICLES:
        if entry["id"] == "preamble":
            continue
        scope, sec = entry["id"].split(".")
        number = int(re.fullmatch(r"sec(\d+)", sec).group(1))
        assert number == last.get(scope, 0) + 1, entry["id"]
        last[scope] = number


def test_text_is_clean():
    for entry in ARTICLES:
        text = entry["text"]
        assert text and text == text.strip(), entry["id"]
        assert "<" not in text and ">" not in text, entry["id"]
        assert "  " not in text, entry["id"]
        assert not re.search(r"lawphil|footnote", text, re.I), entry["id"]


def test_corrections_apply_once():
    corrections = load_json(CONST / "corrections.json")
    by_id = {e["id"]: e["text"] for e in ARTICLES}
    for item in corrections["text"]:
        assert item["from"] not in by_id[item["id"]], item
        assert item["to"] in by_id[item["id"]], item


def test_generated_lean_matches_data():
    """Each generated module is what tools/constitution.py renders from the data."""
    lean_dir = ROOT / "PhLaw" / "Const"
    if not lean_dir.is_dir():
        pytest.skip("Lean modules not generated yet")
    sys.path.insert(0, str(ROOT / "tools"))
    import constitution

    for scope, name in constitution.scope_names(ARTICLES):
        group = [e for e in ARTICLES if e["id"].split(".")[0] == scope]
        path = lean_dir / f"{name}.lean"
        assert path.read_text(encoding="utf-8") == constitution.render_module(scope, group)


def test_dump_round_trip():
    """`lake exe dump const` prints data/const/text.json byte for byte."""
    if not (ROOT / "PhLaw" / "Const.lean").exists():
        pytest.skip("generated Lean modules not present")
    build = subprocess.run(["lake", "build", "dump"], cwd=ROOT, capture_output=True, text=True)
    assert build.returncode == 0, build.stderr + build.stdout
    result = subprocess.run(
        ["lake", "exe", "dump", "const"], cwd=ROOT, capture_output=True
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == (CONST / "text.json").read_bytes()
