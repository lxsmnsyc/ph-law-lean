"""Contract tests for data/nirc/compare.json and tools/compare_nirc.py."""

import collections
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import compare_nirc  # noqa: E402

NIRC = ROOT / "data/nirc"
FOLDER = NIRC / "sources/consolidated"
COMPARE = NIRC / "compare.json"
CAUSES = {"edition", "merge", "law", "extract", "unknown"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_edition_files_match_sha256sums():
    sums = {}
    for line in (FOLDER / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            sums[name.strip()] = digest
    assert sums, "SHA256SUMS is empty"
    assert {p.name for p in FOLDER.iterdir()} - {"SHA256SUMS", "causes.json"} == set(sums)
    for name, digest in sums.items():
        assert hashlib.sha256((FOLDER / name).read_bytes()).hexdigest() == digest, name


def test_compare_header_names_the_saved_edition():
    data = load(COMPARE)
    edition = data["edition"]
    assert (ROOT / edition["file"]).is_file()
    assert hashlib.sha256((ROOT / edition["file"]).read_bytes()).hexdigest() == edition["sha256"]
    assert hashlib.sha256((ROOT / edition["pdf"]).read_bytes()).hexdigest() == edition["pdf_sha256"]
    assert data["compared_with"] <= compare_nirc.EDITION_DATE
    assert set(data) == {"edition", "compared_with", "sections", "summary", "after_edition", "differences"}


def test_every_difference_has_a_cause_and_both_texts():
    data = load(COMPARE)
    seen = set()
    for diff in data["differences"]:
        assert diff["section"] not in seen
        seen.add(diff["section"])
        assert diff["cause"] in CAUSES
        assert diff["note"]
        assert diff["hunks"]
        assert diff["ours"] is None or set(diff["ours"]) == {"heading", "text"}
        assert diff["ours"] is not None or diff["edition"] is not None
    assert data["summary"] == {c: sum(1 for d in data["differences"] if d["cause"] == c) for c in compare_nirc.CAUSES}


def test_no_extract_cause_is_left():
    data = load(COMPARE)
    assert data["summary"]["extract"] == 0
    assert data["summary"]["unknown"] == 0


def test_causes_file_holds_only_merge_decisions_of_differing_sections():
    causes = load(FOLDER / "causes.json")
    diffs = {d["section"]: d for d in load(COMPARE)["differences"]}
    assert set(causes) <= set(diffs)
    for section, decision in causes.items():
        assert decision["cause"] == "merge" and len(decision["note"]) > 40
        assert diffs[section]["merge_decisions_in"], section
        assert diffs[section]["cause"] == "merge"


def test_law_rule_decides_every_other_cause():
    """Every `law` entry passes the rule and every `edition` entry fails it."""
    data = load(COMPARE)
    edition_text = (ROOT / data["edition"]["file"]).read_text(encoding="utf-8")
    vocab = collections.Counter(compare_nirc.words(compare_nirc.BACK.sub(" ", edition_text)))
    everything = " " + " ".join(compare_nirc.page_words(p.stem) for p in sorted(compare_nirc.SOURCES.glob("*.html"))) + " "
    for diff in data["differences"]:
        if diff["cause"] == "merge" or diff["ours"] is None or diff["edition"] is None:
            continue
        stems = compare_nirc.pages_for(diff["section"], diff["laws_before_edition"])
        found = any(compare_nirc.slip(h, stems, everything, vocab) for h in diff["hunks"])
        assert found == (diff["cause"] == "law"), (diff["section"], diff["cause"])
        assert diff["cause"] in {"law", "edition"}


def test_reviewed_slips_of_the_law_are_law():
    causes = {d["section"]: d["cause"] for d in load(COMPARE)["differences"]}
    # Secs. 45 and 257 were here until nirc-typos fixed them from the E-Library copy.
    for section in ("67", "68", "87", "101", "125-A", "130", "147", "208"):
        assert causes[section] == "law", section
    # fixed from the E-Library copy, so they no longer differ from the edition
    assert "45" not in causes and "257" not in causes


def test_no_edition_text_holds_the_page_furniture():
    for diff in load(COMPARE)["differences"]:
        assert "back to nirc outline" not in (diff["edition"] or "").lower(), diff["section"]
    text = (FOLDER / "fao-phi210318.txt").read_text(encoding="utf-8")
    for section, body in compare_nirc.edition_sections(text).items():
        assert "back to nirc outline" not in body.lower(), section


def test_rerun_rewrites_the_file_byte_for_byte():
    before = COMPARE.read_bytes()
    result = subprocess.run([sys.executable, str(ROOT / "tools/compare_nirc.py"), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert COMPARE.read_bytes() == before
    assert compare_nirc.dumps(compare_nirc.build()).encode("utf-8") == before


def test_ligature_garbling_is_not_a_difference():
    assert compare_nirc.compatible("fines", "snes")
    assert compare_nirc.compatible("officials", "o9cials")
    assert not compare_nirc.compatible("returns", "return")
    assert compare_nirc.hunks(compare_nirc.words("the fines and offices"), compare_nirc.words("the Snes and oZces")) == []
    assert compare_nirc.hunks(["a", "b"], ["a", "c"])[0]["edition"] == "c"
