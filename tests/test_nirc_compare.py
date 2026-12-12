"""Contract tests for data/nirc/compare.json and tools/compare_nirc.py."""

import collections
import hashlib
import json
import pathlib
import re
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
    assert compare_nirc.EDITION_DATE > "2025-01-01"
    assert edition["unofficial"] is True and edition["current_to"] == compare_nirc.EDITION_DATE
    assert data["compared_with"] == "2026-04-09"  # our latest version, in force on the edition's date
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


def test_no_extract_and_no_unknown_cause_is_left():
    data = load(COMPARE)
    assert data["summary"]["extract"] == 0
    assert data["summary"]["unknown"] == 0


def test_causes_file_holds_only_merge_decisions_of_differing_sections():
    causes = load(FOLDER / "causes.json")
    diffs = {d["section"]: d for d in load(COMPARE)["differences"]}
    assert set(causes) <= set(diffs)
    for section, decision in causes.items():
        assert decision["cause"] in {"merge", "edition", "extract"} and len(decision["note"]) > 40
        assert diffs[section]["cause"] == decision["cause"]
        if decision["cause"] == "merge":
            assert diffs[section]["merge_decisions_in"], section
        else:
            repealed = diffs[section]["edition"] == ""
            assert diffs[section].get("unsupported_hunks") or repealed or decision.get("reason") == compare_nirc.SPENT, section
        if decision.get("reason"):
            assert decision["reason"] == compare_nirc.SPENT and "RA 12312" in decision["note"], section


def test_edition_repealed_section_with_text_needs_a_decision():
    """The edition prints Sec. 125-A as repealed and ours has text, so causes.json must decide it and name the reason."""
    data = load(COMPARE)
    causes = load(FOLDER / "causes.json")
    repealed = [d["section"] for d in data["differences"] if d["ours"] is not None and d["edition"] == ""]
    assert repealed == ["125-A"]
    assert "RA 12312" in causes["125-A"]["note"] and causes["125-A"]["reason"] == compare_nirc.SPENT
    # the five RA 11590 sections and the two rule-labelled ones that the edition drops as spent
    for section in ("22", "25", "27", "28", "106", "108", "125-A", "288"):
        assert "RA 12312" in causes[section]["note"], section


def test_law_rule_decides_every_other_cause():
    """Every `law` entry passes the rule and every `edition` entry fails it; a run of ours that no page prints is never `law` or `edition`."""
    data = load(COMPARE)
    edition_text = (ROOT / data["edition"]["file"]).read_text(encoding="utf-8")
    vocab = collections.Counter(compare_nirc.words(edition_text))
    everything = " " + " ".join(compare_nirc.page_words(p.stem) for p in sorted(compare_nirc.SOURCES.glob("*.html"))) + " "
    for diff in data["differences"]:
        if diff["section"] in load(FOLDER / "causes.json") or diff["ours"] is None or diff["edition"] is None:
            continue
        stems = compare_nirc.pages_for(diff["section"], diff["laws_before_edition"])
        found = any(compare_nirc.slip(h, stems, everything, vocab) for h in diff["hunks"])
        assert found == (diff["cause"] == "law"), (diff["section"], diff["cause"])
        assert all(compare_nirc.supported(h, stems) for h in diff["hunks"]), diff["section"]
        assert "unsupported_hunks" not in diff


def test_reviewed_slips_of_the_saved_pages_are_law():
    causes = {d["section"]: d["cause"] for d in load(COMPARE)["differences"]}
    # sections of laws after 2021 whose saved pages carry a slip that the edition spells right
    for section in ("38", "42", "105", "128", "296", "311"):
        assert causes[section] == "law", section
    # nirc-post2021 fixed every slip of Sec. 236 that a scan confirmed; what is left is the edition's reading
    assert causes["236"] == "edition"
    # merge decisions that nirc-merge made and the edition does not share
    for section in ("28", "32", "34", "108", "109", "144"):
        assert causes[section] == "merge", section
    assert causes["125-A"] == "edition" and causes["22"] == "edition"


def test_post_2021_laws_are_compared():
    """The version in force on the edition's date holds every law, so no section waits for a later one."""
    data = load(COMPARE)
    assert data["after_edition"] == []
    laws = {law for d in data["differences"] for law in d["laws_before_edition"]}
    assert {"ra11976", "ra12023", "ra12066", "ra12214", "ra12253"} <= laws


def test_edition_parse_drops_page_furniture_and_footnotes():
    text = (FOLDER / "aac-nirc-2026.txt").read_text(encoding="utf-8")
    sections = compare_nirc.edition_sections(text)
    assert len(sections) == 339 and "312" in sections and "313" in sections
    assert [s for s, body in sections.items() if not body] == ["29", "35", "62", "89", "125-A"]
    for section, body in sections.items():
        assert "Alcala Abellar" not in body and "Editorial note" not in body, section
        assert not re.search(r"\b(?:TRAIN Law|CREATE Act), sec\. \d+ \u2014", body), section
    # footnote marks are gone from words and commas, peso amounts are kept
    assert "corporations, partnerships" in sections["22"]
    assert "P250,000" in sections["24"]


def test_footnote_marks_are_removed_in_order():
    state = [12]
    assert compare_nirc.strip_marks("one person corporations,12 partnerships", state) == "one person corporations, partnerships"
    assert state == [13]
    assert compare_nirc.strip_marks("Income Tax Rates.1314", state) == "Income Tax Rates."
    assert state == [15]
    # a peso amount and a number that is not the next mark stay
    assert compare_nirc.strip_marks("over P16,000 for Section 99", state) == "over P16,000 for Section 99"
    assert state == [15]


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
