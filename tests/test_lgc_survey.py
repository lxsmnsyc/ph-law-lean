"""Contract `amendment-list` for data/lgc/amendments.json and its saved pages."""

import hashlib
import html
import re
from datetime import date

import pytest

from conftest import DATA, load_json

SRC = DATA / "lgc" / "sources"
KINDS = {"Act": "act", "CA": "ca", "RA": "ra", "PD": "pd", "BP": "bp", "EO": "eo"}
ACTIONS = {"amend", "insert", "repeal", "restore"}
KEYS = {"id", "title", "kind", "number", "approved", "effective", "changes", "source", "sha256", "evidence"}
EXPECTED = {
    "ra7808": {"532": "amend"},
    "ra8185": {"324": "amend"},
    "ra8553": {"41": "amend"},
    "ra8524": {"43": "amend"},
    "ra9009": {"450": "amend"},
    "ra9164": {"424": "amend", "428": "amend"},
    "ra9244": {"70": "amend", "71": "amend"},
    "ra9640": {"140": "amend"},
    "ra10742": {"329": "repeal", **{str(n): "repeal" for n in range(423, 440)}},
    "ra11535": {"443": "amend", "454": "amend", "463": "amend", "487": "amend"},
    "ra11683": {"450": "amend"},
    "ra12001": {"199": "amend", "212": "repeal", "219": "repeal"},
}
# Pages saved to back a left-out decision (outcome.md says why each law is not listed).
LEFT_OUT = {
    "ra9340", "ra10632", "ra10656", "ra10923", "ra10952", "ra11462", "ra11935",  # amend RA 9164 only
    "ra10156", "ra11292", "ra11768", "ra7643", "ra12232", "ra12326", "ra8295", "ra11054",
    "ra11032",  # Sec. 11 says Sec. 152(c) is "amended accordingly" and prints no text: lgc-edits took it out of the list
}


def laws():
    return load_json(DATA / "lgc" / "amendments.json")["laws"]


def page_text(name):
    raw = (SRC / f"{name}.html").read_bytes().decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", raw)))
    return " ".join(text.replace("“", '"').replace("”", '"').split())


def test_top_level_and_expected():
    data = load_json(DATA / "lgc" / "amendments.json")
    assert set(data) == {"laws"}
    found = {law["id"]: {c["article"]: c["action"] for c in law["changes"]} for law in data["laws"]}
    assert found == EXPECTED


@pytest.mark.parametrize("law", laws(), ids=lambda law: law["id"])
def test_law_entry(law):
    assert set(law) == KEYS
    assert law["id"] == KINDS[law["kind"]] + law["number"]
    assert date.fromisoformat(law["approved"]) <= date.fromisoformat(law["effective"])
    assert law["title"].strip() and law["evidence"].strip()
    assert law["source"].startswith(("https://lawphil.net/", "https://elibrary.judiciary.gov.ph/"))
    seen = set()
    for change in law["changes"]:
        assert set(change) == {"article", "action"}
        assert re.fullmatch(r"\d+(-[A-Z])?", change["article"])
        assert change["action"] in ACTIONS
        assert change["article"] not in seen
        seen.add(change["article"])
    assert re.search(r"data/lgc/sources/" + law["id"] + r"\.html", law["evidence"])


@pytest.mark.parametrize("law", laws(), ids=lambda law: law["id"])
def test_saved_page_names_the_sections(law):
    page = SRC / f"{law['id']}.html"
    assert hashlib.sha256(page.read_bytes()).hexdigest() == law["sha256"]
    text = page_text(law["id"])
    assert re.search(r"Republic Act N(?:o\.|umbered)? ?7160|R\.?A\.? ?(?:No\. )?7160", text)
    if law["id"] == "ra10742":
        assert "Sections 329, 423-439 of Republic Act No. 7160" in text
    elif law["id"] == "ra12001":
        assert re.search(r"Sections 199 \(e\), \(g\), and \(o\), 212, and 219 0?f RA No\. 7160", text)
    else:
        for change in law["changes"]:
            assert re.search(rf"(?:Sec\.|Section|SEC\.) ?{change['article']}\b", text), change


def test_sorted_and_unique():
    items = laws()
    assert len({law["id"] for law in items}) == len(items)
    keys = [(law["effective"], law["approved"], int(law["number"])) for law in items]
    assert keys == sorted(keys)


def test_base_effectivity():
    assert "This Code shall take effect on January first, nineteen hundred ninety-two" in page_text("ra7160")
    assert "Oct. 28, 1991" in page_text("sc-elibrary-ra7160")


def test_effectivity_lines():
    assert "Malaya 3/7/98 ; Mla. Times 3/7/98" in page_text("sc-elibrary-ra8553")
    assert "Times 2/23/98" in page_text("sc-elibrary-ra8524")
    assert "Malaya 6/20/96" in page_text("sc-elibrary-ra8185")
    assert "Malaya 9/3/94" in page_text("sc-elibrary-ra7808")
    assert "shall take effect on June 30, 2001" in page_text("ra9009")
    assert "Times & Standard 3/26/02" in page_text("sc-elibrary-ra9164")
    assert "shall take effect seven (7) days after its complete publication" in page_text("ra9164")
    assert "Times 3/1/04" in page_text("sc-elibrary-ra9244")
    assert "105 OG No. 32, 4851 (August 10, 2009)" in page_text("sc-elibrary-ra9640")
    assert "Manila Bulletin and Philippine Star (January 20, 2016)" in page_text("sc-elibrary-ra10742")
    assert "114 OG No. 24, 4161 (June 11, 2018)" in page_text("sc-elibrary-ra11032")
    assert "specifically Article IV, Section 152(c) is hereby amended accordingly" in page_text("ra11032")
    assert "117 OG No. 17, 4810 (April 26, 2021)" in page_text("sc-elibrary-ra11535")
    assert "Manila Bulletin, June 20, 2024" in page_text("sc-elibrary-ra12001")
    assert "Lapsed into law on APR 10 2022" in page_text("ra11683")


def test_left_out_pages():
    sums = (SRC / "SHA256SUMS").read_text()
    listed = {law["id"] for law in laws()}
    for name in LEFT_OUT:
        assert (SRC / f"{name}.html").exists() and f"  {name}.html" in sums
        assert name not in listed
    # Each of these amends RA 9164, not RA 7160, or names no section of RA 7160.
    assert "amending republic act no. 9164" in page_text("ra9340").lower()
    assert "Section 1 of Republic Act No. 9164, as amended, is hereby further amended" in page_text("ra11935")
    assert "particularly pertinent provisions of Republic Act Nos. 7160 and 7166" in page_text("ra8295")
    assert "Section 1. Term of Office." in page_text("ra12232")
    assert "Section 25, 129, 289, 290, 297, and 442 of Republic Act No. 7160" in page_text("ra11054")


def test_sums_match_pages():
    names = set()
    for line in (SRC / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(None, 1)
        name = name.strip()
        names.add(name)
        assert hashlib.sha256((SRC / name).read_bytes()).hexdigest() == digest, name
    assert {law["id"] + ".html" for law in laws()} <= names
    assert "ra7160.html" in names
    extra = names - {law["id"] + ".html" for law in laws()} - {"ra7160.html"}
    # lgc-base adds a third copy of RA 7160, `chanrobles-ra7160-full.html`
    assert extra <= {n for n in names if n.startswith("sc-elibrary-")} | {n + ".html" for n in LEFT_OUT} | {"chanrobles-ra7160-full.html", "chanrobles-ra9640.html", "chanrobles-ra9244.html"}
