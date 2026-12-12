"""Node `nirc-base`: the 1997 NIRC (RA 8424) parsed into data/nirc/versions/1998-01-01.json."""

import json
import re
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_nirc  # noqa: E402

NIRC = DATA / "nirc"
VERSION = NIRC / "versions" / "1998-01-01.json"
SOURCE = NIRC / "sources" / "ra8424.html"


@pytest.fixture(scope="module")
def sections():
    data = load_json(VERSION)
    assert set(data) == {"date", "articles"}
    assert data["date"] == "1998-01-01"
    return data["articles"]


def number(sec_id):
    return int(re.match(r"\d+", sec_id).group(0))


def test_every_section_in_order(sections):
    assert [s["id"] for s in sections] == [str(n) for n in range(1, 293)]


def test_section_fields(sections):
    for sec in sections:
        assert set(sec) == {"id", "heading", "text"}
        assert sec["heading"].strip() == sec["heading"] != ""
        assert sec["text"] and isinstance(sec["text"], str)
        for value in (sec["heading"], sec["text"]):
            assert unicodedata.is_normalized("NFC", value)
            assert "\r" not in value and "\t" not in value
            assert "�" not in value
        for line in sec["text"].split("\n"):
            assert line and line == line.strip()


def test_no_page_debris(sections):
    for sec in sections:
        text = sec["heading"] + "\n" + sec["text"]
        assert "avvphil" not in text
        assert "…" not in text
        assert not re.search(r"\.{5,}", text)
        assert "<" not in text and "&nbsp" not in text


def test_effectivity_in_source():
    page = SOURCE.read_bytes().decode("cp1252")
    assert re.search(r"<b>Section 8\.</b>\s*<i>Effectivity</i>\s*-\s*This Act shall take effect on January 1, 1998", page)
    config = load_json(NIRC / "instrument.json")
    assert config["base"]["effective"] == "1998-01-01"
    assert config["base"]["law"] == "ra8424"
    assert config["unit"] == "Section"


def test_tables_are_rows(sections):
    by_id = {s["id"]: s for s in sections}
    assert "Not over P10,000 | 5%" in by_id["24"]["text"].split("\n")
    assert "Over P500,000 | P125,000+34% of the excess over P500,000 in 1998." in by_id["24"]["text"]
    assert by_id["84"]["text"].count("\nOver | But Not Over | The Tax shall be | Plus | Of the Excess Over\n") == 1
    assert "Over seven (7) years | 0%" in by_id["121"]["text"]
    assert "Over twenty-five percent (25%) but not over thirty-three and one third percent (33 1/3%) | 2%" in by_id["127"]["text"]


def test_parse_matches_committed_file(sections):
    parsed, structure = parse_nirc.parse(SOURCE.read_bytes())
    corrections = load_json(NIRC / "corrections.json")["corrections"]
    parse_nirc.apply_corrections(parsed, corrections)
    assert parsed == sections


def test_corrections_apply_once_and_are_gone():
    raw, _ = parse_nirc.parse(SOURCE.read_bytes())
    corrections = load_json(NIRC / "corrections.json")["corrections"]
    assert corrections
    assert load_json(NIRC / "corrections.json")["source"] == "data/nirc/sources/ra8424.html"
    by_id = {s["id"]: s for s in raw}
    fixed, _ = parse_nirc.parse(SOURCE.read_bytes())
    parse_nirc.apply_corrections(fixed, corrections)
    fixed_by_id = {s["id"]: s for s in fixed}
    for fix in corrections:
        assert set(fix) <= {"article", "field", "from", "to", "source"}
        field = fix.get("field", "text")
        assert by_id[fix["article"]][field].count(fix["from"]) == 1
        assert fix["from"] not in fixed_by_id[fix["article"]][field]
        assert fix["to"] in fixed_by_id[fix["article"]][field]


def test_sources_hash():
    import hashlib

    sums = {}
    for line in (NIRC / "sources" / "SHA256SUMS").read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            sums[name.strip()] = digest
    assert sums["ra8424.html"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()


def test_groups_cover_sections_once_in_runs(sections):
    config = load_json(NIRC / "instrument.json")
    # RA 11534 puts a new Title XIII at Secs. 291 to 311 and re-sections the old Secs. 291
    # and 292 as 312 and 313 (nirc-replay), so the groups cover the ids of today's Code.
    ids = [s["id"] for s in sections][:290] + [str(n) for n in range(291, 314)]
    seen = []
    for group in config["groups"]:
        start, stop = ids.index(group["from"]), ids.index(group["to"])
        assert start <= stop
        seen.extend(ids[start : stop + 1])
        assert group.get("title")
    assert seen == ids


def test_groups_follow_titles_and_chapters():
    config = load_json(NIRC / "instrument.json")
    modules = [g["module"] for g in config["groups"]]
    titles = {m.split("/")[0] for m in modules}
    assert titles == {f"Title{n:02d}" for n in range(1, 15)}
    # Title II (62 sections) is the only Title over 50 sections: one module per Chapter.
    assert sum(m.startswith("Title02/") for m in modules) == 13
    assert not any(m.startswith("Title06/") for m in modules)
    assert len(modules) == 26


def test_parser_regenerates_instrument_groups():
    parsed, structure = parse_nirc.parse(SOURCE.read_bytes())
    config = load_json(NIRC / "instrument.json")
    # parse_nirc.py writes the groups up to Sec. 290 and keeps the later ones, which follow
    # RA 11534 (nirc-replay): Title XIII is Secs. 291 to 311, Title XIV the re-sectioned 312 and 313.
    parsed_groups = parse_nirc.groups(parsed, structure)
    assert [g for g in parsed_groups if int(g["from"]) <= 290] == [g for g in config["groups"] if int(g["from"]) <= 290]
    assert [(g["module"], g["from"], g["to"]) for g in config["groups"][-2:]] == [("Title13", "291", "311"), ("Title14", "312", "313")]
