"""Contract and source tests for data/nirc/printed/a/ (NIRC amending laws, 2003 to 2016).

Every listed law has one edit file; every `changes` entry has one edit and the
other way round; every edit equals the law's quoted block for its section, line by line
(after the listed corrections); and the edits apply in order to the base.
"""

import hashlib
import html
import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import extract_nirc_a as extractor  # noqa: E402
import replay  # noqa: E402

DATA = ROOT / "data/nirc"
EDITS = DATA / "printed/a"
LAWS = extractor.LAWS
ACTION_OP = {"amend": "replace", "insert": "insert", "repeal": "repeal"}

def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def amendments() -> dict[str, dict]:
    return {law["id"]: law for law in load(DATA / "amendments.json")["laws"]}


def edit_file(law: str) -> dict:
    return load(EDITS / f"{law}.json")


def test_one_file_per_law():
    assert sorted(p.stem for p in EDITS.glob("*.json")) == sorted(LAWS)
    listed = amendments()
    for law in LAWS:
        assert law in listed, law


@pytest.mark.parametrize("law", LAWS)
def test_edit_format(law):
    data = edit_file(law)
    assert set(data) <= {"law", "edits", "corrections", "source"}
    assert data["law"] == law
    assert data["edits"], law
    for edit in data["edits"]:
        assert edit["op"] in ACTION_OP.values()
        assert isinstance(edit["article"], str) and edit["article"]
        if edit["op"] == "replace":
            assert set(edit) <= {"op", "article", "heading", "text", "partial", "note"}
            assert isinstance(edit["text"], str) and edit["text"]
        elif edit["op"] == "insert":
            assert set(edit) <= {"op", "article", "after", "heading", "text", "partial", "note"}
            assert edit["heading"] and edit["text"]
        else:
            assert set(edit) == {"op", "article"}
        text = edit.get("text", "")
        assert text == text.strip() and "\n\n" not in text and "\r" not in text
        assert "\t" not in text
    for fix in data.get("corrections", []):
        assert {"article", "from", "to"} <= set(fix) <= {"article", "from", "to", "field", "source"}


@pytest.mark.parametrize("law", LAWS)
def test_edits_match_changes(law):
    changes = amendments()[law]["changes"]
    edits = edit_file(law)["edits"]
    want = sorted((c["article"], ACTION_OP[c["action"]]) for c in changes)
    got = sorted((e["article"], e["op"]) for e in edits)
    assert got == want


@pytest.mark.parametrize("law", LAWS)
def test_corrections_occur_once(law):
    page = "\n".join(extractor.page_lines(law))
    for fix in edit_file(law).get("corrections", []):
        assert page.count(fix["from"]) == 1, fix
        edits = [e for e in edit_file(law)["edits"] if e["article"] == fix["article"]]
        assert edits, fix
        assert any(fix["to"] in e.get(fix.get("field", "text"), "") for e in edits), fix
        assert all(fix["from"] not in e.get(fix.get("field", "text"), "") for e in edits), fix


def corrected_page(law: str, data: dict) -> str:
    page = "\n".join(extractor.page_lines(law))
    for fix in data.get("corrections", []):
        page = page.replace(fix["from"], fix["to"])
    return page


def squash(text: str) -> str:
    """Letters and digits only: quote marks, dashes, dot leaders, cell bars and spacing do not count."""
    return re.sub(r"[\W_]+", "", text.lower())


def page_items(law: str) -> list[dict]:
    """Every printed section block of the law's page: id, heading, lines (corrections of the file applied), clause."""
    fixes = edit_file(law).get("corrections", [])
    out = []
    for region in extractor.regions(law):
        for item in extractor.sections_of(region):
            lines = []
            for line in item["lines"]:
                for fix in fixes:
                    line = line.replace(fix["from"], fix["to"])
                for part in line.split("\n"):
                    # A mark that ends a long paragraph is an elision line of its own in the edit.
                    cut = re.fullmatch(r"(.{61,}?)\s+(x ?x ?x)", part, re.I)
                    lines.extend(cut.groups() if cut else [part])
            heading = item["heading"]
            for fix in fixes:
                if heading:
                    heading = heading.replace(fix["from"], fix["to"])
            out.append({"id": item["id"], "heading": heading, "lines": lines, "clause": region["clause"]})
    return out


# The page prints the head of RA 10021 Sec. 6 on two lines; the second one is not a paragraph.
HEAD_SPILL = {("ra10021", "6"): 1}
# RA 9243 Secs. 176 to 178 are the old 177 to 179, copied from the base (survey Gotchas), not printed by the law.
COPIED_FROM_BASE = {("ra9243", "176"), ("ra9243", "177"), ("ra9243", "178")}
# `partial` edits whose block has no `x x x` but prints only a named part of the section (the clause says which).
PARTIAL_NO_MARK = {
    ("ra9294", "27"): "clause amends Sec. 27(D)(3) only",
    ("ra9337", "34"): "prints the chapeau, (A) and (B)(1) only",
    ("ra9361", "110"): "clause amends Sec. 110(B) only",
    ("ra10351", "8"): "clause amends paragraph (A) only",
    ("ra10351", "288"): "clause amends paragraphs (B) and (C) only",
}


def block_matches(edit: dict, item: dict, skip: int) -> bool:
    """The edit's lines are the block's lines in order, none missing, none added (a page line may be cut in several)."""
    page = item["lines"][skip:]
    at = 0
    for line in edit.get("text", "").split("\n"):
        want = squash(line)
        got = ""
        while at < len(page) and len(got) < len(want):
            got += squash(page[at])
            at += 1
        if got != want:
            return False
    return at == len(page)


def source_item(law: str, edit: dict) -> dict | None:
    skip = HEAD_SPILL.get((law, edit["article"]), 0)
    for item in page_items(law):
        if item["id"] not in (None, edit["article"]):
            continue
        if item["id"] is None and not re.search(rf"\b{re.escape(edit['article'])}\b", item["clause"]):
            continue
        if block_matches(edit, item, skip):
            return item
    return None


@pytest.mark.parametrize("law", LAWS)
def test_edit_is_the_quoted_block(law):
    """Each edit holds the lines of the law's quoted block for its section: in order, no gap, none left out."""
    problems = []
    for edit in edit_file(law)["edits"]:
        if edit["op"] == "repeal" or (law, edit["article"]) in COPIED_FROM_BASE:
            continue
        item = source_item(law, edit)
        if item is None:
            problems.append(f"{law} {edit['article']}: no quoted block of the page equals the edit")
        elif edit.get("heading") and squash(edit["heading"]) != squash(item["heading"] or ""):
            problems.append(f"{law} {edit['article']}: heading {edit['heading']!r} is not the printed {item['heading']!r}")
    assert not problems, "\n".join(problems)


@pytest.mark.parametrize("law", LAWS)
def test_partial_iff_block_is_cut(law):
    """`partial` holds exactly when the block prints `x x x` (or is one of the listed cuts without a mark)."""
    problems = []
    for edit in edit_file(law)["edits"]:
        if edit["op"] == "repeal" or (law, edit["article"]) in COPIED_FROM_BASE:
            continue
        item = source_item(law, edit)
        if item is None:
            continue  # test_edit_is_the_quoted_block reports it
        marked = any(re.search(r"\bx ?x ?x\b", line, re.I) for line in item["lines"])
        cut = marked or (law, edit["article"]) in PARTIAL_NO_MARK
        if bool(edit.get("partial")) != cut:
            problems.append(f"{law} {edit['article']}: partial={edit.get('partial')} but block marked={marked}")
    assert not problems, "\n".join(problems)


def test_partial_exceptions_are_partial():
    for law, art in PARTIAL_NO_MARK:
        edit = [e for e in edit_file(law)["edits"] if e["article"] == art][0]
        assert edit.get("partial") is True and edit.get("note"), (law, art)


@pytest.mark.parametrize("law", LAWS)
def test_no_unmatched_quote_at_line_end(law):
    """A quote mark that closes the whole quoted section must not stay on the last line."""
    for edit in edit_file(law)["edits"]:
        for line in edit.get("text", "").split("\n"):
            if line.endswith('"'):
                assert line.count('"') % 2 == 0, (law, edit["article"], line[-60:])
            if line.endswith("\u201d"):
                assert line.count("\u201d") <= line.count("\u201c"), (law, edit["article"], line[-60:])
            assert not line.startswith(('"', "\u201c", "\u201d")) or line.count('"') % 2 == 0, (law, edit["article"], line[:60])


@pytest.mark.parametrize("law", LAWS)
def test_correction_sources(law):
    """A correction with `source` names a saved second copy, listed in SHA256SUMS, that prints the corrected form."""
    sums = {}
    sums_file = DATA / "sources/SHA256SUMS"
    if sums_file.is_file():
        for row in sums_file.read_text(encoding="utf-8").splitlines():
            digest, name = row.split(None, 1)
            sums[name.strip()] = digest
    for fix in edit_file(law).get("corrections", []):
        if "source" not in fix:
            continue
        name = fix["source"] + ".html"
        if not (DATA / "sources" / name).is_file():
            name = fix["source"] + ".pdf"  # a scan (nirc-typos): no text layer to search
        path = DATA / "sources" / name
        assert path.is_file(), fix
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sums.get(name), name
        if name.endswith(".pdf"):
            listed = {c["stem"] for c in json.loads((DATA / "sources/second-copies.json").read_text(encoding="utf-8"))["copies"]}
            assert fix["source"] in listed, fix
            continue
        page = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", path.read_bytes().decode("utf-8", errors="replace"))))
        assert fix["to"] in page, fix


@pytest.mark.parametrize("law", LAWS)
def test_no_elision_marks(law):
    """A mark "x x x" stands alone on a line, and only in an edit marked partial."""
    for edit in edit_file(law)["edits"]:
        text = edit.get("text", "")
        for line in text.split("\n"):
            if re.search(r"\bx ?x ?x\b", line, re.I):
                # An elision line: an optional label or heading, `x x x`, the punctuation the law prints.
                assert re.fullmatch(r"(?:\([A-Za-z0-9]+\) ?)*(?:[^.]{1,40}\. \u2014 )?x x x(?:[.:;,]|[;,] and)?", line), (law, edit["article"], line)
                assert edit.get("partial") is True, (law, edit["article"])
            assert line.strip(" .,;:") and not re.fullmatch(r"[.,;:\s]+(and)?", line), (law, edit["article"], line)
        if edit.get("partial"):
            assert edit["op"] != "repeal"


def test_edits_apply_in_order():
    """The edits apply to the base for this era's laws alone."""
    base = load(DATA / "versions/1998-01-01.json")
    laws = [law for law in amendments().values() if law["id"] in LAWS]
    versions = replay.replay_laws(base, laws, lambda law_id: edit_file(law_id))
    assert versions[-1]["date"] == "2016-06-10"
    last = {a["id"]: a for a in versions[-1]["articles"]}
    assert all(a["text"] for a in last.values()), "nothing is repealed in this era"
    assert [a["id"] for a in versions[-1]["articles"]].count("289-A") == 1
    assert last["289-A"]["heading"] == "Support for Local Water Districts."


def test_ra9243_renumbering():
    """Old Secs. 175 to 180 move to 174 to 179; a new Sec. 180 follows."""
    base = {a["id"]: a for a in load(DATA / "versions/1998-01-01.json")["articles"]}
    edits = {e["article"]: e for e in edit_file("ra9243")["edits"]}
    assert sorted(edits) == ["174", "175", "176", "177", "178", "179", "180", "183", "186", "199"]
    for new, old in (("176", "177"), ("177", "178"), ("178", "179")):
        assert edits[new]["text"] == base[old]["text"]
        assert edits[new]["heading"] == base[old]["heading"]
    assert edits["174"]["heading"] == "Stamp Tax on Original Issue of Shares of Stock."
    assert edits["179"]["heading"] == "Stamp Tax on All Debt Instruments."
    assert edits["180"]["heading"] == "Stamp Tax on All Bills of Exchange or Drafts."


def test_ra9238_restored_sections_are_amends():
    ops = {e["article"]: e["op"] for e in edit_file("ra9238")["edits"]}
    assert ops["121"] == "replace" and ops["122"] == "replace"
