"""Contract `amendment-list` for the six special penal laws' amendments.json and their saved pages."""

import hashlib
import html
import re
from datetime import date

import pytest

from conftest import DATA, load_json

IDS = ["ra9165", "ra10175", "bp22", "ra3019", "pd1612", "ra9262"]
KINDS = {"Act": "act", "CA": "ca", "RA": "ra", "PD": "pd", "BP": "bp", "EO": "eo"}
ACTIONS = {"amend", "insert", "repeal", "restore"}
KEYS = {"id", "title", "kind", "number", "approved", "effective", "changes", "source", "sha256", "evidence"}
# Pages saved to back a left-out decision (outcome.md says why each law is not listed).
LEFT_OUT = {"ra3019": {"pd77", "ra6713"}}
# Third copies of the base law (not a law that changed it), saved to settle a typo by two other copies.
THIRD_COPIES = {
    "ra9165": {"chanrobles-ra9165"}, "ra10175": {"chanrobles-ra10175"}, "ra3019": {"chanrobles-ra3019"},
    "pd1612": {"chanrobles-pd1612"}, "ra9262": {"chanrobles-ra9262"},
}
# Law ids per instrument that the survey must find.
EXPECTED = {
    "ra9165": {"ra10640": {"21"}},
    "ra3019": {"ra3047": {"7"}, "pd677": {"7"}, "pd1288": {"7"}, "bp195": {"8", "9", "10", "11", "13"}, "ra10910": {"11"}},
    "ra10175": {"ra11930": {"4"}}, "bp22": {}, "pd1612": {}, "ra9262": {},
}


def sources(inst):
    return DATA / inst / "sources"


def laws(inst):
    return load_json(DATA / inst / "amendments.json")["laws"]


def page_text(inst, name):
    raw = (sources(inst) / f"{name}.html").read_bytes().decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", raw)))
    return " ".join(text.replace("“", '"').replace("”", '"').split())


ALL = [(inst, law) for inst in IDS for law in laws(inst)]


@pytest.mark.parametrize("inst", IDS)
def test_top_level_and_expected(inst):
    data = load_json(DATA / inst / "amendments.json")
    assert set(data) == {"laws"}
    found = {law["id"]: {c["article"] for c in law["changes"]} for law in data["laws"]}
    assert found == EXPECTED[inst]


@pytest.mark.parametrize("inst,law", ALL, ids=lambda v: v if isinstance(v, str) else v["id"])
def test_law_entry(inst, law):
    assert set(law) == KEYS
    assert law["kind"] in KINDS
    assert law["id"] == KINDS[law["kind"]] + law["number"].lower()
    assert date.fromisoformat(law["approved"]) and date.fromisoformat(law["effective"])
    assert law["title"].strip() and law["evidence"].strip()
    assert law["source"].startswith(("https://lawphil.net/", "https://elibrary.judiciary.gov.ph/"))
    assert law["changes"]
    seen = set()
    for change in law["changes"]:
        assert set(change) == {"article", "action"}
        assert re.fullmatch(r"\d+(-[A-Z])?", change["article"])
        assert change["action"] in ACTIONS
        assert change["article"] not in seen
        seen.add(change["article"])


@pytest.mark.parametrize("inst,law", ALL, ids=lambda v: v if isinstance(v, str) else v["id"])
def test_saved_page_and_sections(inst, law):
    page = sources(inst) / f"{law['id']}.html"
    assert hashlib.sha256(page.read_bytes()).hexdigest() == law["sha256"]
    text = page_text(inst, law["id"])
    for change in law["changes"]:
        number = "(?:7|seven)" if change["article"] == "7" else change["article"]
        if law["id"] == "ra11930":
            # Sec. 44 repeals paragraph (c)(1) of Sec. 4 of RA 10175 and names no other section.
            assert re.search(r"Section 4 \(c\) \(1\) of Republic Act No\. 10175, .{0,80}are hereby repealed", text), change
            continue
        assert re.search(rf"Section {number} of Republic Act N(?:o\.|umbered) ?(?:3019|9165|Thirty)", text, re.I), change


@pytest.mark.parametrize("inst", IDS)
def test_sorted_and_unique(inst):
    items = laws(inst)
    ids = [law["id"] for law in items]
    assert len(ids) == len(set(ids))
    keys = [(law["effective"], law["approved"], int(re.match(r"\d+", law["number"]).group(0))) for law in items]
    assert keys == sorted(keys)


@pytest.mark.parametrize("inst,law", ALL, ids=lambda v: v if isinstance(v, str) else v["id"])
def test_effective_date_has_a_source(inst, law):
    evidence = law["evidence"]
    if law["effective"] != law["approved"]:
        assert re.search(r"fifteen days later|take effect beginning", evidence), law["id"]
    else:
        assert re.search(r"shall take effect upon its approval|Publication date not found", evidence), law["id"]
    assert re.search(r"data/\w+/sources/" + law["id"] + r"\.html", evidence)


def test_effectivity_clauses():
    assert "take effect fifteen (15) days after its complete publication in at least two (2) newspapers" in page_text("ra9165", "ra10640")
    assert "Philippine Star, July 23, 2014" in page_text("ra9165", "sc-elibrary-ra10640").replace("Phil. Star", "Philippine Star") or "July 23, 2014" in page_text("ra9165", "sc-elibrary-ra10640")
    assert "take effect fifteen (15) days after its publication in at least two (2) newspapers" in page_text("ra3019", "ra10910")
    assert "August 01, 2016" in page_text("ra3019", "sc-elibrary-ra10910")
    assert "shall take effect beginning January, 1976" in page_text("ra3019", "pd677")
    assert "beginning with the statement of assets and liabilities for the calendar year 1977" in page_text("ra3019", "pd1288")
    assert "This Act shall take effect upon its approval" in page_text("ra3019", "bp195")
    assert "This Act shall take effect upon its approval" in page_text("ra3019", "ra3047")
    assert re.search(r"take effect after fifteen \(15\) days following its complete publication in the\W*Official Gazette\W*or in a newspaper of general circulation", page_text("ra10175", "ra11930"))
    assert "Daily Tribune, August 8, 2022" in page_text("ra10175", "sc-elibrary-ra11930")


def test_left_out_pages_saved_and_not_listed():
    for inst, names in LEFT_OUT.items():
        sums = (sources(inst) / "SHA256SUMS").read_text()
        for name in names:
            assert (sources(inst) / f"{name}.html").exists() and f"  {name}.html" in sums
            assert name not in {law["id"] for law in laws(inst)}
    # PD 77 amends RA 5180, not RA 3019; RA 6713 repeals only by an inconsistency clause.
    assert "Section 1 of Republic Act No. 5180 is hereby amended" in page_text("ra3019", "pd77")
    assert "inconsistent herewith, are deemed repealed or modified accordingly" in page_text("ra3019", "ra6713")


@pytest.mark.parametrize("inst", IDS)
def test_sums_match_pages(inst):
    sums = sources(inst) / "SHA256SUMS"
    listed = {law["id"] + ".html" for law in laws(inst)}
    names = set()
    for line in sums.read_text().splitlines():
        digest, name = line.split(None, 1)
        name = name.strip()
        names.add(name)
        assert hashlib.sha256((sources(inst) / name).read_bytes()).hexdigest() == digest, name
    assert listed <= names
    assert f"{inst}.html" in names, "the base law's own page is saved"
    extra = names - listed - {f"{inst}.html"}
    allowed = {n for n in names if n.startswith("sc-elibrary-")} | {n + ".html" for n in LEFT_OUT.get(inst, ())}
    allowed |= {n + ".html" for n in THIRD_COPIES.get(inst, ())}
    assert extra <= allowed, extra - allowed


@pytest.mark.parametrize("inst", list(THIRD_COPIES))
def test_third_copy_is_the_base_law(inst):
    """A third copy is the base law's own text, not a page of another law (the site's home page is not one)."""
    for name in THIRD_COPIES[inst]:
        assert (sources(inst) / f"{name}.html").exists() and f"  {name}.html" in (sources(inst) / "SHA256SUMS").read_text()
        text = page_text(inst, name)
        title = {"ra9165": "Comprehensive Dangerous Drugs Act", "ra10175": "Cybercrime Prevention Act",
                 "ra3019": "Anti-Graft and Corrupt Practices Act", "pd1612": "Anti-Fencing",
                 "ra9262": "Anti-Violence Against Women"}[inst]
        assert title.lower() in text.lower()
        assert "Home About the Firm" not in text
