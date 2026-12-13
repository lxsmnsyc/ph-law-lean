"""Tests for the spent and transitory provisions of the Constitution."""

import re

from conftest import DATA, ROOT, load_json

TEXT = {a["id"]: a["text"] for a in load_json(DATA / "const" / "text.json")["articles"]}
SUNSETS = load_json(DATA / "const" / "sunsets.json")
ENTRIES = SUNSETS["entries"]
STATUSES = {"spent", "partly-spent", "live"}
AS_OF_YEAR = 2026
LEAN = (ROOT / "PhLaw" / "Const" / "Sunsets.lean").read_text(encoding="utf-8")


def words(text):
    return len([w for w in text.replace("\n", " ").split(" ") if w])


def test_as_of_matches_lean():
    assert SUNSETS["as_of"] == "2026-12-13"
    assert "def asOf : Date := 20261213" in LEAN


def test_every_id_exists_once():
    ids = [e["id"] for e in ENTRIES]
    assert len(ids) == len(set(ids))
    for i in ids:
        assert i in TEXT, i


def test_every_art18_section_is_classified():
    ids = {e["id"] for e in ENTRIES}
    for n in range(1, 28):
        assert f"art18.sec{n}" in ids, n
    assert sum(1 for i in TEXT if i.startswith("art18.")) == 27


def test_fields_and_status():
    for e in ENTRIES:
        assert set(e) == {"id", "status", "end_year", "kind", "basis", "rule_left", "note"}, e["id"]
        assert e["status"] in STATUSES, e["id"]
        assert e["basis"], e["id"]
        if e["status"] == "live":
            assert e["end_year"] is None, e["id"]
            assert e["rule_left"], e["id"]
        else:
            assert isinstance(e["end_year"], int) and e["end_year"] < AS_OF_YEAR, e["id"]
        if e["status"] == "partly-spent":
            assert e["rule_left"], e["id"]
        if e["status"] == "spent":
            assert e["rule_left"] == "", e["id"]


def test_every_basis_quote_is_in_its_section():
    for e in ENTRIES:
        for b in e["basis"]:
            assert b["id"] in TEXT, (e["id"], b)
            assert b["quote"] in TEXT[b["id"]], (e["id"], b["quote"])
        assert any(b["id"] == e["id"] for b in e["basis"]), e["id"]


def test_whitespace_is_space_or_newline_only():
    for i, t in TEXT.items():
        for ch in t:
            assert not ch.isspace() or ch in " \n", (i, repr(ch))


def test_all_provisions_list_matches_the_text():
    body = LEAN.split("def allProvisions : List Provision := [", 1)[1].split("\n]", 1)[0]
    names = re.findall(r"PhLaw\.const\.([A-Za-z0-9_.]+)", body)
    assert len(names) == len(TEXT)
    assert sorted(names) == sorted(TEXT)


def lean_ids_in(block):
    return re.findall(r"PhLaw\.const\.([A-Za-z0-9_.]+),\s*\.(\w+)", block)


def test_lean_classification_matches_json():
    lean = dict(lean_ids_in(LEAN))
    status = {"spent": "spent", "partly-spent": "partlySpent", "live": "live"}
    assert len(lean) == len(ENTRIES)
    for e in ENTRIES:
        assert lean[e["id"]] == status[e["status"]], e["id"]


def test_word_counts_match_the_lean_theorems():
    total = sum(words(t) for t in TEXT.values())
    spent = sum(words(TEXT[e["id"]]) for e in ENTRIES if e["status"] == "spent")
    partly = sum(words(TEXT[e["id"]]) for e in ENTRIES if e["status"] == "partly-spent")
    assert f"theorem total_words : totalWords = {total}" in LEAN
    assert f"theorem spent_words : spentWords = {spent}" in LEAN
    assert f"theorem partly_words : partlyWords = {partly}" in LEAN
    assert f"spentWords * 100 / totalWords = {spent * 100 // total}" in LEAN
    assert f"spentWords * 10000 / totalWords = {spent * 10000 // total}" in LEAN


def test_lean_id_lists_match_json():
    blocks = {
        "spent": LEAN.split("theorem spent_ids_and_years", 1)[1].split(":= by", 1)[0],
        "partly-spent": LEAN.split("theorem partly_ids_and_years", 1)[1].split(":= by", 1)[0],
        "live": LEAN.split("theorem live_ids", 1)[1].split(":= by", 1)[0],
    }
    for status, block in blocks.items():
        want = [e for e in ENTRIES if e["status"] == status]
        got = re.findall(r'"([a-z0-9A-Z.]+)"(?:, some (\d+))?', block)
        assert [g[0] for g in got] == [e["id"] for e in want], status
        for g, e in zip(got, want):
            if status != "live":
                assert int(g[1]) == e["end_year"], e["id"]
