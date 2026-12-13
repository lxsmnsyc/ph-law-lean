"""Tests for the internal cross-references of the Constitution."""

import re
import subprocess
import sys

from conftest import DATA, ROOT, load_json

TEXT = {a["id"]: a["text"] for a in load_json(DATA / "const" / "text.json")["articles"]}
REFS = load_json(DATA / "const" / "references.json")["references"]


def test_files_are_up_to_date_with_the_tool():
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "const_refs.py"), "--check"])
    assert done.returncode == 0


def test_every_quote_is_in_its_source():
    for r in REFS:
        assert r["source"] in TEXT, r
        assert r["quote"] in TEXT[r["source"]], r
        assert "\n" not in r["quote"], r


def test_every_target_exists():
    for r in REFS:
        t = r["target"]
        if t is None:
            continue
        assert t in TEXT or any(i.startswith(t + ".") for i in TEXT), r


def test_paragraph_labels_exist_in_the_target():
    for r in REFS:
        m = re.search(r"paragraphs? (\(\d+\)|\d+)(?: and (\(\d+\)))?", r["quote"])
        if not m:
            continue
        for lab in (m.group(1), m.group(2)):
            if lab is None:
                continue
            lab = lab if lab.startswith("(") else f"({lab})"
            assert lab in TEXT[r["target"]], (r, lab)


def test_no_phrase_the_patterns_name_is_left_out():
    # Every "Section <digits>" outside another law, "preceding section or
    # paragraph", "this section" and "this Article" in the text is in a quote.
    pattern = re.compile(
        r"Section \d+|(?:next )?preceding (?:section|paragraph)|this (?:[Ss]ection|subsection|provision)|this Article"
    )
    for pid, text in TEXT.items():
        spans = []
        for r in REFS:
            if r["source"] == pid:
                start = text.find(r["quote"])
                while start != -1:
                    spans.append((start, start + len(r["quote"])))
                    start = text.find(r["quote"], start + 1)
        for m in pattern.finditer(text):
            assert any(a <= m.start() and m.end() <= b for a, b in spans), (pid, m.group(0))


def test_no_reference_to_another_law():
    for r in REFS:
        text = TEXT[r["source"]]
        i = text.find(r["quote"]) + len(r["quote"])
        assert not re.match(r"\s+of\s+(Republic|Commonwealth|Presidential|Batas|Executive)", text[i:]), r


def test_no_ordinary_reference_is_unresolved_without_a_reason():
    for r in REFS:
        if r["target"] is None:
            assert r.get("note"), r


EXPECTED = {
    ("art3.sec3", "this or the preceding section"): "art3.sec2",
    ("art3.sec12", "Section 17 hereof"): "art3.sec17",
    ("art4.sec2", "paragraph (3), Section 1 hereof"): "art4.sec1",
    ("art7.sec7", "the next preceding paragraph"): "art7.sec7",
    ("art8.sec2", "Section 5 hereof"): "art8.sec5",
    ("art10.sec11", "Section 10 hereof"): "art10.sec10",
    ("art11.sec8", "Section 2 of Article IX-A of this Constitution"): "art9A.sec2",
    ("art12.sec2", "this provision"): "art12.sec2",
    ("art12.sec8", "Section 7 of this Article"): "art12.sec7",
    ("art17.sec4", "Section 1 hereof"): "art17.sec1",
    ("art17.sec4", "Section 2 hereof"): "art17.sec2",
}


def test_odd_forms_resolve_as_written_by_hand():
    got = {(r["source"], r["quote"]): r["target"] for r in REFS}
    for key, target in EXPECTED.items():
        assert got.get(key) == target, key
