"""Node `lgc-base`: the Local Government Code (RA 7160) as it took effect on 1992-01-01. Its parser,
ids, groups, corrections, saved pages and Lean modules."""

import hashlib
import html
import re
import subprocess
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import gen_lean  # noqa: E402
import parse_lgc  # noqa: E402
import replay  # noqa: E402

LGC = DATA / "lgc"
SOURCES = LGC / "sources"
VERSION = LGC / "versions" / "1992-01-01.json"


def words(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.replace("\xac", "").replace("’", "'").lower()))


def page_text(name):
    raw = (SOURCES / name).read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", "replace")
    text = re.sub(r"(?s)<(script|style).*?</\1>", " ", text)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).replace("\xa0", " ").split())


@pytest.fixture(scope="module")
def sections():
    data = load_json(VERSION)
    assert set(data) == {"date", "articles"}
    assert data["date"] == "1992-01-01"
    return data["articles"]


@pytest.fixture(scope="module")
def by_id(sections):
    return {s["id"]: s for s in sections}


def table_runs(text):
    """Lengths of the runs of table rows (lines with ` | `) in a Section's text."""
    runs, cur = [], 0
    for line in text.split("\n"):
        if " | " in line:
            cur += 1
        elif cur:
            runs.append(cur)
            cur = 0
    if cur:
        runs.append(cur)
    return runs


# ---- the text ----


def test_536_sections_in_order(sections):
    assert [s["id"] for s in sections] == [str(n) for n in range(1, 537)]
    for s in sections:
        assert set(s) == {"id", "heading", "text"}
        assert s["heading"].endswith(".") or s["id"] in {"457", "483"}, s["id"]
        assert s["text"].strip()
        for field in ("heading", "text"):
            assert unicodedata.is_normalized("NFC", s[field])
            assert "\r" not in s[field] and not re.search("[\x01\x02\x03]", s[field])
        assert "  " not in s["text"] and not s["text"].startswith((" ", "\n")) and not s["text"].endswith((" ", "\n"))


def test_known_headings(by_id):
    assert by_id["1"]["heading"] == "Title."
    assert by_id["143"]["heading"] == "Tax on Business."
    assert by_id["389"]["heading"] == "Chief Executive: Powers, Duties, and Functions."
    assert by_id["465"]["heading"] == "The Chief Executive: Powers, Duties, Functions, and Compensation."
    assert by_id["534"]["heading"] == "Repealing Clause."
    assert by_id["536"]["heading"] == "Effectivity Clause."


def test_the_text_is_the_text_of_1992_not_a_later_amendment(by_id):
    # The E-Library page carries later amendments in places; the corrections undo them where two other copies agree.
    assert "shall be three (3) years, starting from noon of June 30, 1992" in by_id["43"]["text"]
    assert by_id["43"]["text"].endswith("on the second Monday of May 1994.")  # not RA 8524's five years and May 1997
    assert "at a rate of not more than thirty percent (30%) of the gross receipts" in by_id["140"]["text"]  # RA 9640 says ten
    assert "twenty-one (21) years of age" in by_id["424"]["text"] and "eighteen" not in by_id["424"]["text"]
    assert "unforeseen expenditures arising from the occurrence of calamities" in by_id["324"]["text"]
    assert "one hundred twenty (120) days after the barangay elections thereafter" in by_id["532"]["text"]
    assert "be later than thirty (30) days after the filing of the resolution or petition for recall in the case of the barangay" in by_id["71"]["text"]
    # sections that later laws repealed or amended are all still here
    for n in ("199", "212", "219", "329", "423", "439"):
        assert by_id[n]["text"]


def test_known_sentences(by_id):
    assert 'known and cited as the "Local Government Code of 1991"' in by_id["1"]["text"]
    assert "the right to a just share in national taxes" in by_id["3"]["text"]
    assert "(c) Candidates for the position of mayor or vice-mayor of independent component cities" in by_id["39"]["text"]
    assert by_id["534"]["text"].startswith("(a) Batas Pambansa Blg. 337, otherwise known as the Local Government Code")
    assert by_id["536"]["text"] == (
        "This Code shall take effect on January first, Nineteen Hundred Ninety-Two, unless otherwise provided herein, "
        "after its complete publication in at least one (1) newspaper of general circulation."
    )
    assert "The punong barangay, as the chief executive of the barangay government" in by_id["389"]["text"]


def test_list_items_keep_their_labels(by_id):
    lines = by_id["444"]["text"].split("\n")
    assert any(line.startswith("(viii) Determine, according to law or ordinance") for line in lines)
    assert any(line.startswith("(xviii) Solemnize marriages") for line in lines)
    assert by_id["13"]["text"].count("\n(1) ") >= 3


# ---- tables keep every row ----


def test_business_tax_schedules_keep_every_row(by_id):
    text = by_id["143"]["text"]
    assert table_runs(text) == [21, 25, 3, 20]  # header row and every bracket of the four schedules
    assert "Less than P10,000.00 | P165.00" in text
    assert "6,500,000.00 or more | at a rate not exceeding thirty-seven and a half percent (37½%) of one percent (1%)" in text
    assert "2,000,000.00 or more | at a rate not exceeding fifty percent (50%) of one percent (1 %)." in text
    assert "P400,000.00 or less | 2%" in text and "more than P400,000.00 | 1%" in text
    # figures as the page prints them, including those the other copies print differently
    assert "15,000.00 or more but less than | 20,000.00 | 302.00" in text
    assert "3,000,000.00 or more but less than | 4,000,000.00 | 19,800.00" in text
    assert text.count("Amount of Tax Per Annum") == 3 and text.count("Rate of Tax Per Annum") == 1


def test_assessment_level_tables_keep_every_row(by_id):
    text = by_id["218"]["text"]
    assert table_runs(text) == [1, 6, 10, 7, 9, 7, 4, 6]
    assert "Timberland | 20%" in text and "Industrial | 80%" in text and "10,000,000.00 | 80%" in text
    assert text.count("Assessment Levels") >= 6


def test_purchase_limits_keep_every_row(by_id):
    lines = [l for l in by_id["367"]["text"].split("\n") if " | - | " in l]
    assert len(lines) == 6
    assert lines[0] == "First and Second Class | - | One hundred fifty thousand pesos (P150,000.00)"
    assert lines[-1] == "Fourth Class and Below | - | Twenty thousand pesos (P20,000.00)"


def test_only_these_sections_have_table_rows(sections):
    assert [s["id"] for s in sections if table_runs(s["text"])] == ["143", "218", "367"]


# ---- parser, instrument, groups ----


def test_parse_matches_committed_file(sections):
    built, _ = parse_lgc.build()
    assert built == sections


def test_instrument_config():
    config = load_json(LGC / "instrument.json")
    assert config["id"] == "lgc" and config["unit"] == "Section" and config["title"] == "Local Government Code of 1991"
    assert config["base"] == {"law": "ra7160", "effective": "1992-01-01", "source": "sources/sc-elibrary-ra7160.html"}
    page = page_text("sc-elibrary-ra7160.html")
    assert "REPUBLIC ACT NO. 7160, October 10, 1991" in page
    assert "This Code shall take effect on January first, Nineteen Hundred Ninety-Two" in page
    assert "Sec. 536" not in page and page.count("SECTION 536.") == 1


def test_parser_regenerates_instrument_groups():
    _, structure = parse_lgc.build()
    assert parse_lgc.groups(structure) == load_json(LGC / "instrument.json")["groups"]


def test_groups_cover_sections_once_in_runs_by_book_and_title(sections):
    config = load_json(LGC / "instrument.json")
    ids = [s["id"] for s in sections]
    seen, modules, last = [], set(), 0
    for group in config["groups"]:
        start, stop = ids.index(group["from"]), ids.index(group["to"])
        assert start <= stop and int(group["from"]) > last
        seen.extend(ids[start : stop + 1])
        assert group.get("title") and group["module"] not in modules
        modules.add(group["module"])
        last = int(group["to"])
    assert seen == ids
    assert [(g["from"], g["to"]) for g in config["groups"] if g["module"].startswith("Book01")] == [
        ("1", "38"), ("39", "75"), ("76", "97"), ("98", "127"),
    ]
    assert [g["from"] for g in config["groups"] if g["module"].startswith("Book02")][0] == "128"
    assert [g["from"] for g in config["groups"] if g["module"].startswith("Book03")][0] == "384"
    assert [g["module"] for g in config["groups"]][-1] == "Book04" and config["groups"][-1]["from"] == "511"


# ---- corrections: each is confirmed by two other copies ----


def test_corrections_apply_once_and_are_confirmed_by_two_copies(sections):
    data = load_json(LGC / "corrections.json")
    assert data["source"] == "sc-elibrary-ra7160" and len(data["corrections"]) == 135
    raw, _ = parse_lgc.build(raw=True)
    raw_by_id = {s["id"]: s for s in raw}
    second, chan = parse_lgc.lawphil_sections(), parse_lgc.chanrobles_sections()
    pages = {"ra7160": {k: words(v) for k, v in second.items()}, "chanrobles-ra7160-full": {k: words(v) for k, v in chan.items()}}
    for fix in data["corrections"]:
        assert set(fix) == {"article", "field", "from", "to", "source", "copies"}
        assert fix["field"] in ("text", "heading") and fix["source"] == "sc-elibrary-ra7160"
        assert raw_by_id[fix["article"]][fix["field"]].count(fix["from"]) == 1
        assert fix["from"] != fix["to"]
        assert sorted(fix["copies"]) == ["chanrobles-ra7160-full", "ra7160"]
        for copy in fix["copies"]:
            assert words(fix["to"]) in pages[copy][fix["article"]], (fix["article"], copy, fix["to"])


def test_corrections_leave_other_text_as_printed(sections):
    raw, _ = parse_lgc.build(raw=True)
    changed = [s["id"] for s, r in zip(sections, raw) if s != r]
    corrected = {c["article"] for c in load_json(LGC / "corrections.json")["corrections"]}
    assert changed == sorted(corrected, key=int)
    assert len(changed) == 75


def test_second_copies_are_complete_enough_to_check_against():
    assert sorted(parse_lgc.lawphil_sections(), key=int) == [str(n) for n in range(1, 537)]
    assert len(parse_lgc.chanrobles_sections()) == 536


# ---- saved pages, effective date, Lean ----


def test_base_pages_are_hashed_and_verify_passes():
    sums = {}
    for line in (SOURCES / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(None, 1)
        sums[name.strip()] = digest
    for name in ("sc-elibrary-ra7160.html", "ra7160.html", "chanrobles-ra7160-full.html"):
        assert hashlib.sha256((SOURCES / name).read_bytes()).hexdigest() == sums[name], name
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "survey.py"), "lgc", "verify"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout


def test_base_lean_modules_are_the_generated_base_text(monkeypatch):
    # TEMPORARY: `lgc-edits` must delete this test (and `lgc` from the skip in tests/test_instrument.py)
    # when it writes the edit files, so that `gen_lean.py lgc --check` is the real check.
    # data/lgc/amendments.json lists 13 laws whose edits belong to `lgc-edits`, so the full replay cannot run yet.
    # The committed modules hold the base text and no laws: generating with an empty law list must give them.
    monkeypatch.setattr(replay, "amendments", lambda inst: [])
    files = gen_lean.render_all("lgc")
    assert len(files) == 16
    for rel, text in files.items():
        assert (ROOT / rel).read_text(encoding="utf-8") == text, rel


def test_lean_modules_and_cites_exist():
    assert (ROOT / "PhLaw/Lgc/Book02/Title01.lean").is_file() and (ROOT / "PhLaw/Lgc.lean").is_file()
    text = (ROOT / "PhLawTest/LgcBase.lean").read_text(encoding="utf-8")
    for book in ("Book01", "Book02", "Book03", "Book04"):
        assert f"import PhLaw.Lgc.{book}" in text
    assert "cite lgc_effect : sec536 at 1992-01-01" in text


def test_no_page_debris(sections):
    for s in sections:
        text = s["heading"] + s["text"]
        assert not re.search(r"[¬£�]|lawphi|chanrobles|cralaw|E-Library", text, re.I), s["id"]
