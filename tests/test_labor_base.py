"""Node `labor-base`: the Labor Code (PD 442) as in force on 1974-11-01, the day it took effect:
the promulgated text of 1974-05-01 with PD 570-A applied. Its parser, ids, groups, corrections,
saved pages and Lean module."""

import hashlib
import html
import re
import subprocess
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_labor  # noqa: E402

LABOR = DATA / "labor"
SOURCES = LABOR / "sources"
VERSION = LABOR / "versions" / "1974-11-01.json"
ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")


def page_text(name):
    raw = (SOURCES / name).read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", "replace")
    text = re.sub(r"(?s)<(script|style).*?</\1>", " ", text)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).replace("\xa0", " ").split())


def words(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.replace("\xac", "").replace("’", "'").lower()))


@pytest.fixture(scope="module")
def articles():
    data = load_json(VERSION)
    assert set(data) == {"date", "articles"}
    assert data["date"] == "1974-11-01"
    return data["articles"]


@pytest.fixture(scope="module")
def promulgated():
    return parse_labor.enacted(parse_labor.SOURCE.read_bytes())[0]


def test_promulgated_text_has_341_articles_in_order(promulgated):
    assert [a["n"] for a in promulgated] == list(range(1, 342))
    assert promulgated[0]["heading"] == "Name of Decree."
    assert promulgated[340]["heading"] == "Repealing Clause."
    assert all(a["heading"].endswith(".") and a["text"] for a in promulgated)
    # the page is the promulgated text, not a consolidated one: it has no amendment notes
    assert "As amended" not in page_text("sc-elibrary-pd442.html")
    assert "ART. 341" in page_text("sc-elibrary-pd442.html")


def test_base_is_342_articles_in_order(articles):
    assert len(articles) == 342  # 341 promulgated, Arts. 20 and 258 added, old Art. 81 repealed
    ids = [a["id"] for a in articles]
    assert len(set(ids)) == len(ids)
    last = 0
    for article in articles:
        assert set(article) == {"id", "heading", "text"}
        assert ARTICLE_ID.match(article["id"])
        number = parse_labor.number_of(article["id"])
        assert number >= last
        last = number
        assert article["heading"].strip() and article["text"].strip()
        for field in ("heading", "text"):
            assert unicodedata.is_normalized("NFC", article[field])
            assert "\r" not in article[field] and "\x01" not in article[field] and "\x02" not in article[field]
        assert "  " not in article["text"] and not article["text"].startswith(("\n", " "))
    assert ids[0] == "1" and ids[-1] == "302"


def test_ids_table_shape():
    parse_labor.check_ids(parse_labor.IDS)
    ids = parse_labor.IDS
    assert ids[342] == "302" and ids[1] == "1"
    legacy = [v for v in ids.values() if "-" in v]
    assert len(legacy) == 72
    assert all(re.fullmatch(r"\d+-[a-z]", v) for v in legacy)  # no amending law inserts a lower-case id
    # an anchor: the 1974 articles whose headings match the consolidated text keep its number
    assert ids[83] == "83" and ids[91] == "91" and ids[97] == "99"


def test_parse_matches_committed_file(articles):
    built, _ = parse_labor.build()
    assert [{k: a[k] for k in ("id", "heading", "text")} for a in built] == articles


# ---- PD 570-A is applied ----


def test_pd570a_page_has_71_sections():
    sections = parse_labor.pd570a_sections(parse_labor.PD570A.read_bytes())
    assert sorted(sections) == list(range(1, 72))
    assert sections[71] == ["This Decree shall take effect on November 1, 1974."]


def test_pd570a_changes_in_the_base(articles, promulgated):
    by_heading = {a["heading"]: a for a in articles}
    # Sec. 1: Art. 6 now covers all workers alike; the chapter on agricultural workers is gone
    assert by_heading["Applicability."]["text"].startswith("All rights and benefits granted to workers under this Code")
    # Sec. 5 adds Art. 20, Sec. 28 adds Art. 258, Sec. 18 repeals Art. 81 (Penalty Clause, handicapped workers)
    assert "Registration of immigrant workers." in by_heading
    assert "Right to holiday pay." in by_heading
    old_81 = promulgated[80]
    assert old_81["heading"] == "Penalty Clause." and old_81["text"].startswith("Violation of any provision of this Chapter")
    assert old_81["text"] not in [a["text"] for a in articles]
    # Sec. 70: the repealing clause is the last article and has PD 570-A's two sentences
    assert articles[-1]["heading"] == "Repealing clause."
    assert articles[-1]["text"].endswith("are likewise repealed.")
    # Sec. 31 and 32: definitions (e), (g), (i), (j), (l), (m) replaced and (o) added; (n) stays
    definitions = by_heading["Definitions."]["text"].split("\n")
    assert [line[:3] for line in definitions] == [f"({c})" for c in "abcdefghijklmno"]
    assert '(l) "Strike" means' in definitions[11] and "as a result of an industrial or labor dispute" in definitions[11]  # (l) is a correction
    assert definitions[-1].startswith('(o) "Industry indispensable to the national interest"')
    # Sec. 53: only paragraph (e) of the unfair labor practices of employers is replaced
    ulp = by_heading["Unfair labor practices of employers."]["text"]
    assert "Provided, that the individual authorization required under Article 291, paragraph (o)" in ulp
    assert ulp.count("\n") == 10


def test_renumbering_is_by_old_number(articles, promulgated):
    sections = parse_labor.pd570a_sections(parse_labor.PD570A.read_bytes())
    assert parse_labor.renumbered(sections[12][1:]) == {n: n + 1 for n in range(26, 37)}
    assert parse_labor.renumbered(sections[17][1:]) == {n: n + 1 for n in range(53, 81)}
    assert parse_labor.renumbered(sections[46][1:]) == {n: n + 3 for n in range(273, 288)}
    after = parse_labor.apply_570a(promulgated, sections)
    assert [a["n"] for a in after] == list(range(1, 343))
    by_n = {a["n"]: a for a in after}
    assert by_n[263]["was"] == 262  # old Art. 262 is not named by any section; see IMPLIED
    assert by_n[272]["was"] == 302 and by_n[273]["was"] == 268 and by_n[274]["was"] == 316
    assert by_n[342]["was"] == 341
    assert sum(1 for a in after if a["was"] is None) == 2


# ---- corrections: each is confirmed by two other copies ----


def test_corrections_apply_once_and_are_confirmed_by_two_copies(articles):
    data = load_json(LABOR / "corrections.json")
    assert data["source"] == "sc-elibrary-pd442" and len(data["corrections"]) == 32
    raw, _ = parse_labor.build(raw_corrections=True)
    raw_by_id, fixed_by_id = {a["id"]: a for a in raw}, {a["id"]: a for a in articles}
    for fix in data["corrections"]:
        assert set(fix) == {"article", "from", "to", "source", "copies", "context"}
        assert fix["source"] in ("sc-elibrary-pd442", "sc-elibrary-pd570a")
        assert raw_by_id[fix["article"]]["text"].count(fix["from"]) == 1
        assert fix["from"] not in fixed_by_id[fix["article"]]["text"]
        assert fix["to"] in fixed_by_id[fix["article"]]["text"]
        assert len(set(fix["copies"])) == 2 and fix["source"] not in fix["copies"]
        for copy in fix["copies"]:  # the corrected words, with two words each side, are in both copies
            assert words(fix["context"]) in words(page_text(f"{copy}.html")), (fix["article"], copy)


def test_phlaws_copy_has_the_same_words_as_the_base_page():
    a = words(page_text("sc-elibrary-pd442.html"))
    b = words(page_text("phlaws-pd442.html"))
    assert a[a.index("preliminary title") :] .split("done in the city")[0] == b[b.index("preliminary title") :].split("done in the city")[0]


# ---- the instrument, the sources and the effective date ----


def test_instrument_config():
    config = load_json(LABOR / "instrument.json")
    assert config["id"] == "labor" and config["unit"] == "Article"
    assert config["base"] == {"law": "pd442", "effective": "1974-11-01", "source": "sources/sc-elibrary-pd442.html"}
    page = page_text("sc-elibrary-pd442.html")
    assert "PRESIDENTIAL DECREE NO. 442, May 01, 1974" in page
    assert "This Code shall take effect six months after its promulgation" in page
    assert "SECTION 71. This Decree shall take effect on November 1, 1974." in page_text("sc-elibrary-pd570a.html")


def test_groups_cover_articles_once_in_runs(articles):
    config = load_json(LABOR / "instrument.json")
    ids = [a["id"] for a in articles]
    seen, modules, sizes = [], set(), []
    last = -1
    for group in config["groups"]:
        start, stop = ids.index(group["from"]), ids.index(group["to"])
        assert start <= stop
        seen.extend(ids[start : stop + 1])
        assert group.get("title") and group["module"] not in modules
        modules.add(group["module"])
        sizes.append(sum(len(a["text"]) for a in articles[start : stop + 1]))
        assert last < parse_labor.number_of(group["from"])  # test_instrument wants numbers to go up
        last = parse_labor.number_of(group["to"])
    assert seen == ids
    assert max(sizes) < 70000  # the largest civil module has 73,634 bytes of Lean; none here is near it


def test_modules_by_book():
    modules = [g["module"] for g in load_json(LABOR / "instrument.json")["groups"]]
    assert modules == [
        "Preliminary", "Book01", "Book02", "Book03", "Book04/Title01", "Book04/Title02", "Book04/Title03",
        "Book05", "Book06", "Book07",
    ]


def test_parser_regenerates_instrument_groups():
    built, keys = parse_labor.build()
    assert parse_labor.groups(built, keys) == load_json(LABOR / "instrument.json")["groups"]


def test_base_pages_are_hashed_and_verify_passes():
    sums = {}
    for line in (SOURCES / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(None, 1)
        sums[name.strip()] = digest
    for name in (
        "sc-elibrary-pd442.html", "sc-elibrary-pd570a.html", "phlaws-pd442.html", "legaldex-pd442.html",
        "pd442.html", "chanrobles-pd570a.html", "pd570a.html",
    ):
        assert hashlib.sha256((SOURCES / name).read_bytes()).hexdigest() == sums[name], name
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "survey.py"), "labor", "verify"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout


def test_lean_module_and_cite_exist():
    assert (ROOT / "PhLaw/Labor/Book03.lean").is_file() and (ROOT / "PhLaw/Labor.lean").is_file()
    text = (ROOT / "PhLawTest/LaborBase.lean").read_text(encoding="utf-8")
    assert "cite labor_effect : art2 at 1974-11-01" in text


def test_no_page_debris(articles):
    for article in articles:
        text = article["heading"] + article["text"]
        assert not re.search(r"[¬£�]|lawphi|chanrobles|page eight", text), article["id"]
