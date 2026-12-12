"""NIRC edits of 2024 to 2026 (node nirc-edits-c): data/nirc/printed/c/*.json.

Checks the files against `edit-format`, against the `changes` of
data/nirc/amendments.json, against the saved pages, and applies them to the
base text with tools/replay.py's apply logic, skipping the laws of other eras.
"""

import html
import re
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import extract_nirc_c  # noqa: E402
import replay  # noqa: E402

LAWS = ["ra11976", "ra12001", "ra12023", "ra12066", "ra12079", "ra12214", "ra12235", "ra12253", "ra12316"]
FOLDER = DATA / "nirc" / "printed" / "c"
ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
OP_FOR = {"amend": "replace", "insert": "insert", "repeal": "repeal"}

# Sections this era's edits touch that only exist once a law of another era
# inserted them (RA 10963 inserted 237-A; RA 11534 inserted 293 to 311).
FROM_OTHER_ERAS = {"237-A", "293", "294", "295", "296", "297", "300", "301", "308", "309", "310", "311"}


def amendments() -> dict[str, dict]:
    return {law["id"]: law for law in load_json(DATA / "nirc" / "amendments.json")["laws"]}


def edit_file(law: str) -> dict:
    return load_json(FOLDER / f"{law}.json")


def page_text(law: str) -> str:
    """The saved page as plain text, one line per block, spaces collapsed."""
    raw = (DATA / "nirc" / "sources" / f"{law}.html").read_bytes().decode("cp1252", errors="replace")
    # Line breaks in the html source are plain spaces; only block tags break lines.
    text = re.sub(r"\s+", " ", raw)
    text = re.sub(r"<cite>.*?</cite>", "", text, flags=re.S | re.I)
    text = re.sub(r"</?(p|br|td|th|tr|table|blockquote|dir|li|div|hr|center)\b[^>]*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace("\xa0", " ")
    lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in text.split("\n")]
    return unicodedata.normalize("NFC", "\n".join(line for line in lines if line))


def test_one_file_per_law():
    assert sorted(p.stem for p in FOLDER.glob("*.json")) == sorted(LAWS)
    listed = amendments()
    for law in LAWS:
        assert law in listed, f"{law} is not in amendments.json"


@pytest.mark.parametrize("law", LAWS)
def test_edit_format(law):
    data = edit_file(law)
    assert set(data) <= {"law", "edits", "corrections", "source"}
    assert data["law"] == law
    assert data["edits"]
    for edit in data["edits"]:
        where = f"{law} {edit.get('article')!r}"
        assert edit.get("op") in {"replace", "insert", "repeal"}, where
        assert isinstance(edit["article"], str) and ARTICLE_ID.match(edit["article"]), where
        if edit["op"] == "repeal":
            assert set(edit) == {"op", "article"}, where
            continue
        # `partial` and `note` follow the convention shared by the nirc edit nodes.
        allowed = {"op", "article", "heading", "text", "partial", "note"} | ({"after"} if edit["op"] == "insert" else set())
        assert set(edit) <= allowed, where
        if "partial" in edit:
            assert edit["partial"] is True, where
        if "note" in edit:
            assert isinstance(edit["note"], str) and edit["note"] and edit.get("partial"), where
        text = edit["text"]
        assert isinstance(text, str) and text, where
        assert unicodedata.is_normalized("NFC", text) and "\r" not in text, where
        assert "" not in text.split("\n"), f"{where}: empty paragraph"
        if edit["op"] == "insert":
            assert ARTICLE_ID.match(edit["after"]) and "heading" in edit, where
        if "heading" in edit:
            assert isinstance(edit["heading"], str) and edit["heading"], where
    for fix in data.get("corrections", []):
        assert {"article", "from", "to"} <= set(fix) <= {"article", "from", "to", "field", "source"}
        assert fix.get("field", "text") in {"text", "heading"}
        assert fix["from"] and fix["from"] != fix["to"]


@pytest.mark.parametrize("law", LAWS)
def test_edits_match_changes(law):
    wanted = [(c["article"], OP_FOR[c["action"]]) for c in amendments()[law]["changes"]]
    have = [(e["article"], e["op"]) for e in edit_file(law)["edits"]]
    assert len(set(have)) == len(have), "an article is edited twice"
    assert sorted(have) == sorted(wanted)


# Partial sections whose page block has no `x x x`: the law omits paragraphs.
PARTIAL_WITHOUT_MARK = {
    ("ra12023", "288"): "prints only the new paragraph (H) and the sentence after it",
    ("ra11976", "34"): "repeals Sec. 34(K) and prints no text of the section (edit holds `x x x` and a note)",
    ("ra12001", "6"): "repeals Sec. 6(E) and prints no text of the section (edit holds `x x x` and a note)",
}
# Edits with no quoted block in the page.
NO_BLOCK = {("ra11976", "34"), ("ra12001", "6")}
QUOTE_MARKS = '"\u201c\u201d'
LABEL = re.compile(r"""^["\u201c]?\s*(?:SECTION|Section|SEC\.|Sec\.)\s*(\d+(?:-[A-Z])?)\.\s*""")
ANY_SECTION_LINE = re.compile(r"""^["\u201c]?\s*(?:SECTION|Section|SEC\.|Sec\.)\s*\d+(?:-[A-Z])?\.""")


def norm(line: str) -> str:
    """Compare lines without quote marks, dot leaders and dash variants."""
    line = line.replace("\u2013", "-").replace("\u2014", "-")
    line = re.sub(r"[%s]" % QUOTE_MARKS, "", line)
    line = re.sub(r"\.{3,}|\u2026|(?:\. ){3,}", " ", line)
    return re.sub(r"\s+", " ", line).strip()


def corrected_page(law: str) -> str:
    page = page_text(law)
    for fix in edit_file(law).get("corrections", []):
        assert page.count(fix["from"]) == 1, f"correction {fix['from']!r} occurs {page.count(fix['from'])} times"
        page = page.replace(fix["from"], fix["to"])
    return page


def page_block(law: str, article: str, page: str | None = None) -> list[str]:
    """The lines of the law's quoted block for one section: from its header line to the next section header."""
    lines = (page if page is not None else corrected_page(law)).split("\n")
    # The law's own sections are numbered 1, 2, 3 ... in order; every other label line is a Code header.
    heads = []
    expected = 1
    for i, line in enumerate(lines):
        m = LABEL.match(line)
        if not m:
            continue
        if m.group(1) == str(expected):
            expected += 1
        elif m.group(1) == article:
            heads.append(i)
    assert len(heads) == 1, f"{law} {article}: {len(heads)} headers in the page"
    start = heads[0]
    end = start + 1
    while end < len(lines) and not ANY_SECTION_LINE.match(lines[end]) and not lines[end].startswith("Approved"):
        end += 1
    return lines[start:end]


def edit_lines(edit: dict) -> list[str]:
    """The edit's lines, with each table row split into its cells."""
    out = []
    for line in edit["text"].split("\n"):
        out.extend(piece for piece in line.split(" | ") if piece)
    return out


def check_block(law: str, edit: dict, block: list[str]) -> None:
    """The edit's lines equal the block's lines in order, with nothing between and nothing left out."""
    where = f"{law} {edit['article']}"
    first = norm(LABEL.sub("", block[0], count=1))
    wanted = [norm(line) for line in edit_lines(edit)]
    heading = norm(edit["heading"])
    assert first.startswith(heading), f"{where}: heading {heading!r} vs {first[:80]!r}"
    lead = first[len(heading) :].lstrip(" -")
    lines = ([lead] if lead else []) + [norm(line) for line in block[1:]]
    lines = [line for line in lines if line]
    assert lines == wanted, f"{where}: edit lines differ from the page block\n" + "\n".join(
        f"  {i}: page {a[:70]!r} / edit {b[:70]!r}" for i, (a, b) in enumerate(zip(lines + [None] * len(wanted), wanted + [None] * len(lines))) if a != b
    )[:1500]


def all_edits():
    for law in LAWS:
        for edit in edit_file(law)["edits"]:
            if edit["op"] != "repeal":
                yield law, edit


@pytest.mark.parametrize("law", LAWS)
def test_text_in_order_in_page_block(law):
    """Every edit equals the page's quoted block for its section: same lines, same order, no gap, no paragraph left out."""
    page = corrected_page(law)
    for edit in edit_file(law)["edits"]:
        if (law, edit["article"]) in NO_BLOCK:
            continue
        check_block(law, edit, page_block(law, edit["article"], page))


@pytest.mark.parametrize("law", LAWS)
def test_partial_iff_page_block_is_partial(law):
    """`partial` is true exactly when the page block has `x x x` or the law omits paragraphs."""
    page = corrected_page(law)
    for edit in edit_file(law)["edits"]:
        art = edit["article"]
        if edit["op"] == "repeal":
            continue
        if (law, art) in NO_BLOCK:
            assert edit.get("partial") is True and edit["text"] == "x x x", f"{law} {art}"
            continue
        marked = any("x x x" in line for line in page_block(law, art, page))
        expected = marked or (law, art) in PARTIAL_WITHOUT_MARK
        assert bool(edit.get("partial")) == expected, f"{law} {art}: partial={edit.get('partial')} but page block marked={marked}"
        assert ("x x x" in edit["text"]) == marked, f"{law} {art}: x x x in text differs from the page"


def test_partial_exceptions_are_exact():
    """The edits partial without a mark in the page are the listed ones, nothing else."""
    found = set()
    for law, edit in all_edits():
        if edit.get("partial") and not any("x x x" in line for line in edit["text"].split("\n")):
            found.add((law, edit["article"]))
    assert found == {("ra12023", "288")}


def test_no_line_ends_with_unmatched_quote_or_holds_only_punctuation():
    for law, edit in all_edits():
        for line in edit["text"].split("\n"):
            where = f"{law} {edit['article']}: {line[-40:]!r}"
            for cell in line.split(" | "):
                assert re.search(r"[A-Za-z0-9]", cell), f"{where}: no letter or digit"
                if cell[-1] in QUOTE_MARKS:
                    assert sum(cell.count(q) for q in QUOTE_MARKS) % 2 == 0, f"{where}: unmatched quote at end"
                if cell[0] in QUOTE_MARKS:
                    assert sum(cell.count(q) for q in QUOTE_MARKS) % 2 == 0, f"{where}: unmatched quote at start"


# Golden checks: (law, article) -> (line count, first line start, last line start).
GOLDEN = {
    ("ra12253", "34"): (17, "x x x", "x x x."),
    ("ra12253", "151-A"): (29, "(A) Royalty Rate for Large-Scale Metallic Mining Operations. - Royalties", "(E) Collection of Royalties from Mining Operations."),
    ("ra12253", "287"): (4, "x x x", "x x x."),
    ("ra12066", "295"): (54, "The availment of tax incentives in the preceding section", "RBEs, whose performance commitments include job generation"),
    ("ra12066", "296-A"): (24, "The period of availment of incentives granted by the Fiscal Incentives", "Projects or activities registered prior to the effectivity of this Act"),
    ("ra11976", "21"): (14, "(a) The following taxes, fees and charges are deemed", "Large | One billion pesos"),
}


@pytest.mark.parametrize("key", sorted(GOLDEN))
def test_golden_sections(key):
    count, first, last = GOLDEN[key]
    lines = next(e for e in edit_file(key[0])["edits"] if e["article"] == key[1])["text"].split("\n")
    assert len(lines) == count
    assert lines[0].startswith(first), lines[0][:80]
    assert lines[-1].startswith(last), lines[-1][:80]


def test_extractor_output_is_current():
    for law in LAWS:
        assert extract_nirc_c.dumps(extract_nirc_c.extract(law)) == (FOLDER / f"{law}.json").read_text(encoding="utf-8"), law


def number_key(art: str) -> tuple:
    base, _, suffix = art.partition("-")
    return (int(base), suffix)


def with_other_era_stubs(articles: list[dict], laws: list[dict]) -> list[dict]:
    """Add a stub for every id that a law of another era inserts, in number order."""
    out = [dict(a) for a in articles]
    for law in replay.law_order(laws):
        if law["id"] in LAWS:
            continue
        for change in law["changes"]:
            if change["action"] != "insert" or any(a["id"] == change["article"] for a in out):
                continue
            key = number_key(change["article"])
            index = max(i for i, a in enumerate(out) if number_key(a["id"]) < key)
            out.insert(index + 1, {"id": change["article"], "heading": "(other era)", "text": "(other era)"})
    return out


def test_apply_in_order_alone():
    """Apply this era's laws in effective order to the base plus stubs for other eras' inserts."""
    listed = list(amendments().values())
    base = load_json(DATA / "nirc" / "versions" / "1998-01-01.json")["articles"]
    base_ids = {a["id"] for a in base}
    articles = with_other_era_stubs(base, listed)
    # Sections other eras repeal stay repealed; none of this era's edits may hit them.
    repealed = {c["article"] for law in listed if law["id"] not in LAWS for c in law["changes"] if c["action"] == "repeal"}
    touched_other = set()
    for law in replay.law_order([law for law in listed if law["id"] in LAWS]):
        edits = edit_file(law["id"])["edits"]
        for edit in edits:
            assert edit["article"] not in repealed, f"{law['id']} edits {edit['article']}, repealed by another era"
            if edit["op"] == "replace" and edit["article"] not in base_ids:
                touched_other.add(edit["article"])
        articles = replay.apply_edits(articles, law["id"], edits)
    assert touched_other == FROM_OTHER_ERAS
    ids = [a["id"] for a in articles]
    for art, after in [("108-A", "108"), ("108-B", "108-A"), ("112-A", "112"), ("135-A", "135"), ("151-A", "151"), ("151-D", "151-C"), ("287-A", "287"), ("295-A", "295"), ("296-A", "296"), ("297-A", "297")]:
        assert ids.index(art) == ids.index(after) + 1, art
