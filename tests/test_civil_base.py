"""Node `civil-base`: RA 386 (Civil Code, 1949) parsed into data/civil/versions/1950-08-30.json."""

import hashlib
import json
import re
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_civil  # noqa: E402

CIVIL = DATA / "civil"
VERSION = CIVIL / "versions" / "1950-08-30.json"
SOURCE = CIVIL / "sources" / "ra386.html"


@pytest.fixture(scope="module")
def articles():
    data = load_json(VERSION)
    assert set(data) == {"date", "articles"}
    assert data["date"] == "1950-08-30"
    return data["articles"]


def test_every_article_in_order(articles):
    assert [a["id"] for a in articles] == [str(n) for n in range(1, 2271)]


def test_article_fields(articles):
    for art in articles:
        assert set(art) == {"id", "heading", "text"}
        assert art["heading"] == ""  # the Code prints no article headings
        assert art["text"] and isinstance(art["text"], str)
        assert unicodedata.is_normalized("NFC", art["text"])
        assert "\r" not in art["text"] and "\t" not in art["text"] and "�" not in art["text"]
        for line in art["text"].split("\n"):
            assert line and line == line.strip()


def test_no_page_debris(articles):
    for art in articles:
        text = art["text"]
        assert "<" not in text and "&nbsp" not in text and "\x01" not in text
        assert not re.search(r"\(As amended", text)
        assert not re.search(r"\s\((?:n|Rule \d+a?|\d[\dA-Za-z\-]*(?:\s*(?:and|,|;)\s*\d[\dA-Za-z\-]*)*)\)\.?\s*$", text, re.M), art["id"]
        # A note with a period after it, or one naming a section: "(474).", "(Sec. 2a, Act No. 2710)."
        assert not re.search(r"\((?:\d+[a-z]?|Sec\.[^()]*)\)\.\s*$", text, re.M), art["id"]
        assert not re.search(r"\(Sec\. \d", text), art["id"]
        assert not re.search(r"\(\s[a-z0-9]+\s?\)|\([a-z0-9]+\s\)", text), art["id"]
        assert "ARTICLE " not in text, art["id"]


def test_notes_followed_by_a_period_are_cut(articles):
    by_id = {a["id"]: a["text"] for a in articles}
    assert by_id["53"].endswith("except in a marriage of exceptional character.")
    assert by_id["99"].endswith("within the territory of this Republic.")
    assert by_id["569"].endswith("in proportion to the time the usufruct may last.")


def test_enacted_text_not_consolidated(articles):
    by_id = {a["id"]: a for a in articles}
    # Book I still has the articles the Family Code repealed, and Art. 1146 has no PD 1755 paragraph.
    assert "family council" in by_id["252"]["text"].lower() or "family council" in by_id["253"]["text"].lower()
    assert "Martial Law" not in by_id["1146"]["text"]
    assert by_id["1146"]["text"].startswith("The following actions must be instituted within four years:")
    assert by_id["2270"]["text"].startswith("The following laws and regulations are hereby repealed:")


def test_run_on_articles_are_split(articles):
    by_id = {a["id"]: a for a in articles}
    for n in (213, 298, 437, 548, 578, 1199, 1602, 1622, 1634, 1642, 1643, 1644, 1645, 1946, 2075, 2120):
        assert by_id[str(n)]["text"]
    assert by_id["1645"]["text"].startswith("Consumable goods cannot be the subject matter")
    assert not by_id["212"]["text"].endswith("ARTICLE 213.")
    assert by_id["1198"]["text"].split("\n")[-1].startswith("(5) When the debtor attempts to abscond.")


def test_effectivity():
    page = SOURCE.read_bytes().decode("cp1252")
    assert "This Code shall take effect one year after such publication" in page
    assert "Approved: June 18, 1949" in page
    config = load_json(CIVIL / "instrument.json")
    assert config["base"] == {"law": "ra386", "effective": "1950-08-30", "source": "sources/ra386.html"}
    assert config["unit"] == "Article"
    assert (CIVIL / "versions" / f"{config['base']['effective']}.json").is_file()


def test_parse_matches_committed_file(articles):
    parsed, _ = parse_civil.parse(SOURCE.read_bytes())
    parse_civil.apply_corrections(parsed, load_json(CIVIL / "corrections.json")["corrections"])
    assert parsed == articles


def test_corrections_apply_once_and_are_gone(articles):
    data = load_json(CIVIL / "corrections.json")
    assert data["source"] == "data/civil/sources/ra386.html"
    assert data["corrections"]
    raw, _ = parse_civil.parse(SOURCE.read_bytes())
    raw_by_id = {a["id"]: a for a in raw}
    fixed_by_id = {a["id"]: a for a in articles}
    for fix in data["corrections"]:
        assert set(fix) <= {"article", "field", "from", "to", "source", "note"}
        field = fix.get("field", "text")
        assert raw_by_id[fix["article"]][field].count(fix["from"]) == 1
        assert fix["from"] not in fixed_by_id[fix["article"]][field]


def test_sources_hash():
    sums = {}
    for line in (CIVIL / "sources" / "SHA256SUMS").read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            sums[name.strip()] = digest
    assert sums["ra386.html"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()


def test_groups_cover_articles_once_in_runs(articles):
    config = load_json(CIVIL / "instrument.json")
    ids = [a["id"] for a in articles]
    seen = []
    modules = set()
    sizes = []
    for group in config["groups"]:
        start, stop = ids.index(group["from"]), ids.index(group["to"])
        assert start <= stop
        seen.extend(ids[start : stop + 1])
        assert group.get("title") and group["module"] not in modules
        modules.add(group["module"])
        sizes.append(sum(len(a["text"]) for a in articles[start : stop + 1]))
    assert seen == ids
    assert max(sizes) <= parse_civil.LIMIT


def test_groups_follow_books_and_titles():
    config = load_json(CIVIL / "instrument.json")
    modules = [g["module"] for g in config["groups"]]
    assert modules[0] == "Preliminary" and modules[-1] == "Transitional"
    assert {m.split("/")[0] for m in modules} >= {"Book1", "Book2", "Book3", "Book4"}
    by_module = {g["module"]: g for g in config["groups"]}
    assert (by_module["Book1/Title03"]["from"], by_module["Book1/Title03"]["to"]) == ("52", "96")
    assert by_module["Book4/Title19"]["from"] == "2236"
    assert by_module["Transitional"]["from"] == "2252"


def test_parser_regenerates_instrument_groups(articles):
    parsed, structure = parse_civil.parse(SOURCE.read_bytes())
    config = load_json(CIVIL / "instrument.json")
    assert parse_civil.groups(parsed, structure) == config["groups"]


def test_no_heading_in_article_text(articles):
    heading = re.compile(r"^(?:SUBSECTION|SECTION \d|CHAPTER \d|TITLE [IVXL]+|BOOK [IVX]+|PRELIMINARY)")
    for art in articles:
        for line in art["text"].split("\n"):
            assert not heading.match(line), (art["id"], line)
            assert line != "Provisions Common to the Three Preceding Chapters", art["id"]
    by_id = {a["id"]: a for a in articles}
    assert by_id["683"]["text"].endswith("neighborhood.")
    assert by_id["425"]["text"].endswith("collectively.")


def test_group_titles_fixed_and_named():
    by_module = {g["module"]: g for g in load_json(CIVIL / "instrument.json")["groups"]}
    assert "Citizenship and Domicile" in by_module["Book1/Title02"]["title"]
    assert "Easements or Servitudes" in by_module["Book2/Title07"]["title"]
    assert "Property, Ownership, and Its Modifications" in by_module["Book2/Title01"]["title"]
    assert "Preliminary Provision" in by_module["Book3/Title01"]["title"]
    assert by_module["Transitional"]["title"] == "Transitional Provisions; Repealing Clause"
