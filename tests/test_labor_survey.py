"""Contract `amendment-list` for data/labor/amendments.json and its saved source pages."""

import hashlib
import html
import re
import subprocess
import sys
from datetime import date

import pytest

from conftest import DATA, load_json

ROOT = DATA.parent
PATH = DATA / "labor" / "amendments.json"
SOURCES = DATA / "labor" / "sources"

ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
KINDS = {"Act": "act", "CA": "ca", "RA": "ra", "PD": "pd", "BP": "bp", "EO": "eo"}
ACTIONS = {"amend", "insert", "repeal", "restore"}
KEYS = {"id", "title", "kind", "number", "approved", "effective", "changes", "source", "sha256", "evidence"}

# PD 442 was promulgated on 1974-05-01 and took effect six months later (Art. 2).
PROMULGATED = date(1974, 5, 1)
CODE_EFFECTIVE = date(1974, 11, 1)

# Pages saved to support a left-out decision (outcome.md says why each law is not in the list).
LEFT_OUT = {"pd608", "pd865", "pd1391", "eo247", "eo797", "eo950", "ra6640", "ra8042", "ra11058", "ra11210"}

pytestmark = pytest.mark.skipif(not PATH.exists(), reason="no amendments.json yet")


def laws():
    return load_json(PATH)["laws"] if PATH.exists() else []


def by_id():
    return {law["id"]: law for law in laws()}


def page_text(law_id):
    raw = (SOURCES / f"{law_id}.html").read_bytes().decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", raw)))
    return " ".join(text.replace("“", '"').replace("”", '"').split())


def articles(law_id, action=None):
    return {c["article"] for c in by_id()[law_id]["changes"] if action is None or c["action"] == action}


def span(a, b):
    return {str(n) for n in range(a, b + 1)}


# Ids are the final pre-2015 numbers. These laws print other numbers: final id -> printed number.
PRINTED = {
    "pd570a": {"19": "20", "20": "21", "23": "22", "24": "23", "94": "258", "99": "97", "106": "104", "113": "111",
                "129": "127", "141": "139", "157": "155", "165": "163", "211": "260", "212": "261", "213": "262",
                "215": "264", "216": "265", "217": "266", "218": "267", "220": "269", "223": "272", "226": "275",
                "241": "291", "242": "292", "243": "293", "245": "295", "248": "297", "259": "309", "260": "312",
                "277": "317", "288": "328", "289": "329", "290": "329", "291": "331", "292": "332", "299": "339",
                "302": "342"},
    "pd626": {**{str(n): str(n - 2) for n in range(166, 210)}, "291": "331", "296": "336", "299": "339"},
    "pd850": {"96": None, "100": "99", "111": "110", "118": "117", "120": "119", "128": "127", "138": "137", "139": "138",
              "140": "139", "167": "166", "168": "167", "174": "173", "177": "176", "191": "190", "192": "191",
              "194": "193", "217": "216", "224": "223", "225": "224", "228": "227", "231": "230", "260": "261",
              "261": "262", "275": "265", "277": "267", "278": "268", "279": "269", "280": "270", "281": "271",
              "293": "283", "299": "289"},
    "pd865a": {"296": "286"},
    "pd891": {"167": "166", "191": "190", "192": "191", "194": "193"},
    "pd1367": {"243": "244"},
    "bp70": {"243": "244", "246": "247", "247": "250", "248": "248", "249": "249", "288": "289"},
    "pd1691": {"260": "262"},
    "bp130": {"248": "249", "249": "250", "250": "251", "256": "257", "260": "262", "261": "263", "263": "264",
              "264": "265", "265": "266", "272": "273", "277": "278", "282": "283", "283": "284"},
    "bp227": {"254": "255", "263": "264", "264": "265", "272": "273"},
    "eo111": {"238": "239", "240": "241", "244": "245", "256": "257", "257": "258", "263": "264", "264": "265"},
}
# Laws whose ids are checked by their own tests below.
OWN_TESTS = {"eo126", "pd643", "pd823", "pd835", "pd849", "ra10151", "ra10361", "ra10741", "ra10757", "ra10789"}


def test_top_level():
    assert set(load_json(PATH)) == {"laws"}
    assert laws(), "the list is empty"


@pytest.mark.parametrize("law", laws(), ids=lambda law: law.get("id"))
def test_law_entry(law):
    assert set(law) == KEYS
    assert law["kind"] in KINDS
    assert law["id"] == KINDS[law["kind"]] + law["number"].lower()
    assert re.fullmatch(r"\d+[A-Z]?", law["number"])
    approved = date.fromisoformat(law["approved"])
    effective = date.fromisoformat(law["effective"])
    assert approved >= PROMULGATED, "PD 442 was promulgated on 1974-05-01"
    assert effective >= approved or "sets effect" in law["evidence"] or re.search(r"shall take effect on", law["evidence"])
    assert law["title"].strip() and law["evidence"].strip()
    assert law["source"].startswith(("https://lawphil.net/", "https://elibrary.judiciary.gov.ph/"))
    assert law["changes"], "a law that changes no article does not belong here"
    seen = set()
    for change in law["changes"]:
        assert set(change) == {"article", "action"}
        assert ARTICLE_ID.match(change["article"]), change
        assert change["action"] in ACTIONS, change
        assert change["article"] not in seen, f"article {change['article']} listed twice"
        seen.add(change["article"])


@pytest.mark.parametrize("law", laws(), ids=lambda law: law.get("id"))
def test_source_saved(law):
    page = SOURCES / f"{law['id']}.html"
    assert page.exists(), f"missing saved page {page.name}"
    assert hashlib.sha256(page.read_bytes()).hexdigest() == law["sha256"]


def test_unique_ids_and_sorted():
    ids = [law["id"] for law in laws()]
    assert len(ids) == len(set(ids))
    keys = [(law["effective"], law["approved"], int(re.match(r"\d+", law["number"]).group(0))) for law in laws()]
    assert keys == sorted(keys)


def test_pd442_page_not_in_list():
    assert "pd442" not in by_id(), "labor-base saves the code itself"


def test_no_amend_after_repeal():
    """A repealed article comes back only through `insert` or `restore`."""
    repealed = set()
    for law in laws():
        for change in law["changes"]:
            article, action = change["article"], change["action"]
            if action == "repeal":
                assert article not in repealed, f"{law['id']} repeals {article} twice"
                repealed.add(article)
            elif action in {"insert", "restore"}:
                repealed.discard(article)
            else:
                assert article not in repealed, f"{law['id']} amends repealed {article}"


def test_effective_date_has_a_source():
    """A date other than approval names its source; a date equal to approval says why."""
    for law in laws():
        evidence = law["evidence"]
        if law["effective"] != law["approved"]:
            assert re.search(r"[Pp]ublished|publication|shall take effect on|sets effect", evidence), law["id"]
        else:
            assert re.search(r"take effect immediately|take effect upon its approval|shall take effect on|publication date not (found|confirmed)", evidence), law["id"]


def test_laws_in_force_at_the_codes_effectivity():
    """Only PD 570-A took effect on or before the Code's own effectivity (1974-11-01); the base holds it, so the list has no law that early."""
    early = [law["id"] for law in laws() if date.fromisoformat(law["effective"]) <= CODE_EFFECTIVE]
    assert early == []


@pytest.mark.parametrize("law", [law for law in laws() if law["id"] not in OWN_TESTS], ids=lambda law: law["id"])
def test_changed_articles_are_printed_in_the_page(law):
    """Every listed article is named on the saved page, by the number the law prints for it."""
    text = page_text(law["id"])
    printed = PRINTED.get(law["id"], {})
    for change in law["changes"]:
        article = change["article"]
        if change["action"] == "repeal" and re.search(r"-[a-z]+$", article):
            continue  # a 1974 id that labor-edits-a repeals or moves; the page prints the new article's own number
        if printed.get(article, article) is None:
            continue  # the law prints the article without a number
        number = re.escape(printed.get(article, article))
        found = re.search(rf"Art(?:icle)?s?\.?\s*[^.]{{0,160}}?\b{number}\b", text, re.IGNORECASE)
        assert found, f"{law['id']}: article {article} (printed {printed.get(article, article)}) not on the page"


def test_eo126_names_no_article():
    """EO 126 Sec. 19(c) reorganizes the ECC without naming Art. 176; the Lawphil PD 442 page marks 176."""
    text = page_text("eo126")
    assert "Employees' Compensation Commission which is hereby reorganized to include the Executive Director of the ECC as an ex-oficio member" in text
    assert "This Executive Order shall take effect immediately upon its approval" in text
    assert [c for c in by_id()["eo126"]["changes"]] == [{"article": "176", "action": "amend"}]
    assert "Section 19 [c], Executive Order No. 126" in page_text("pd442")


def test_eo126_takes_effect_on_gazette_publication():
    """The clause says 'immediately upon its approval'; the repo reads it from Official Gazette publication."""
    law = by_id()["eo126"]
    assert law["effective"] == "1987-03-30" and law["approved"] == "1987-01-30"
    assert "83 OG No. 13, 1420 (March 30, 1987)" in page_text("sc-elibrary-eo126")


def test_pd823_is_placed_by_section_14():
    """PD 823 names no article; Sec. 14 makes it part of the Code and Lawphil's PD 442 page prints Secs. 4 to 9 and 12 as Arts. 266 to 272."""
    law = by_id()["pd823"]
    text = page_text("pd823")
    assert "This Decree shall form part of the Labor Code of the Philippines" in text
    assert [c["article"] for c in law["changes"]] == ["266", "267", "268", "269", "270", "271", "272"]
    assert {c["action"] for c in law["changes"]} == {"insert"}
    assert (law["approved"], law["effective"]) == ("1975-11-03", "1975-11-03")
    assert not re.search(r"\bArticles?\s+\d", text.split("RULES AND REGULATIONS IMPLEMENTING")[0], re.I)
    consolidated = page_text("pd442")
    for heading in ("Requirement for arrest and detention.", "Regulation of foreign assistance.", "Applicability to farm tenants and rural workers."):
        assert heading in consolidated


def test_pd835_and_pd849_amend_pd823_sections():
    """PD 835 and PD 849 amend Secs. 8 and 11 of PD 823 and say it forms part of the Code; they name no Code article."""
    for law_id, date in (("pd835", "1975-11-27"), ("pd849", "1975-12-16")):
        law = by_id()[law_id]
        text = page_text(law_id)
        assert "Presidential Decree No. 823 as amended by this Decree shall form part of the Labor Code of the Philippines" in text
        assert "Section 8 of Presidential Decree No. 823" in text and "Section 11 of Presidential Decree No. 823" in text
        assert re.search(r"This Decree shall take effect immediately", text)
        assert (law["approved"], law["effective"]) == (date, date)
        assert law["changes"] == [{"article": "270", "action": "amend"}, {"article": "272", "action": "amend"}]
        assert law["id"] in by_id() and "Lawphil" in law["evidence"] and "PD 823" in law["evidence"]
    assert "Sec. 3" in by_id()["pd849"]["evidence"] and "trade union activities" in by_id()["pd849"]["evidence"]


def test_pd570a_clauses():
    text = page_text("pd570a")
    assert "Section 71. This Decree shall take effect on November 1, 1974" in text
    assert "Section 5. A new article, to be numbered as Article 20 is hereby inserted after Article 19" in text


def test_pd626_replaces_titles_ii_and_iii():
    text = page_text("pd626")
    assert "Title II of Book IV on Employees' Compensation and State Insurance Fund of the Labor Code of the Philippines is hereby amended to read as follows" in text
    assert "Section 6. The numbers of the Articles of the same Code shall be amended by renumbering them consecutively beginning with Art. 1." in text
    # labor-edits-a adds repeals of the old Title II and III articles (lower-case ids)
    assert articles("pd626", "amend") | articles("pd626", "insert") == span(166, 209) | {"291", "296", "299"}


def test_pd643_amends_two_pd570a_sections():
    text = page_text("pd643")
    assert "Section 32. This Section which adds paragraph (o)" in text and "is hereby deleted" in text
    assert "Section 42. Article 302 is hereby renumbered and amended" in text
    assert articles("pd643") == {"212", "223"}


def test_bp130_repeals():
    text = page_text("bp130")
    assert re.search(r"Articles 220, 228, paragraph \(f\) of Article 251, Article 266, paragraph \(b\) of Article 273 of the Labor Code.{0,200}are hereby repealed", text)
    # the repeal of Art. 266 (id 265, improved offer balloting) is not listed: no listed law creates it before.
    # Paragraph (b) of Art. 273 is id 272, deportation (PD 823 Sec. 9), so 272 is an amend; its penalties paragraphs stay.
    assert articles("bp130", "repeal") == {"220", "228"}


def test_ra6715_inserts_after_bp130_repeal():
    text = page_text("ra6715")
    assert "in lieu of Article 265 of the same Code , which was repealed by Batas Pambansa Blg. 130" in text.replace(" ,", " ,")
    # 269 does not exist before the Act (the base holds none), so its Sec. 29 is an insert too
    assert {"253-A", "262", "262-A", "262-B", "265"} == articles("ra6715", "insert")


def test_ra6727_articles():
    text = page_text("ra6727")
    assert "Article 99 of Presidential Decree No. 442, as amended, is hereby amended and Articles 120, 121, 122, 123, 124, 126 and 127 are hereby incorporated" in text
    assert articles("ra6727", "amend") == {"99", "120", "121", "123", "124", "126", "127"}
    assert articles("ra6727", "insert") == {"122"} and articles("ra6727", "repeal") == {"124-a"}


def test_ra9481_new_articles():
    text = page_text("ra9481")
    inserted = set(re.findall(r"Article (\d+-A)\s*t ?o read", text)) | set(re.findall(r"Article (\d+-A) (?:is )?(?:hereby )?inserted", text)) | set(re.findall(r"as Article (\d+-A)", text))
    assert inserted == articles("ra9481", "insert")


def test_ra10151_night_workers():
    text = page_text("ra10151")
    assert "Section 1. Article 130 of the Labor Code is hereby repealed." in text
    assert "Section 2. Article 131 of the Labor Code is hereby repealed." in text
    assert articles("ra10151", "repeal") == {"130", "131"}
    printed = re.findall(r'"Art(?:icle)?\.? (\d+)\. ', text)
    assert printed == [str(n) for n in range(154, 162)], printed
    assert articles("ra10151", "insert") == {f"155-{c}" for c in "ABCDEFGH"}


def test_ra10361_repeals_chapter_iii():
    text = page_text("ra10361")
    assert "All articles or provisions of Chapter III (Employment of Househelpers) of Presidential Decree No. 442, as amended and renumbered by Republic Act No. 10151 are hereby expressly repealed" in text
    assert articles("ra10361") == articles("ra10361", "repeal") == span(141, 152)


def test_post_2015_numbers():
    """RA 10741, RA 10757 and RA 10789 print the 2015 numbers; the ids are the pre-2015 ones."""
    t = page_text("ra10741")
    assert "Articles 213 and 215 under Title II (National Labor Relations Commission), Chapter I of Book Five" in t
    assert "are renumbered as Articles 220 and 222, respectively" in t
    assert articles("ra10741") == {"213", "215"}
    assert "SECTION 2. Article 302 of Presidential Decree No. 442, as amended" in page_text("ra10757")
    assert articles("ra10757") == {"287"}
    assert "adding a new Article 302-A" in page_text("ra10789")
    assert articles("ra10789", "insert") == {"287-A"}


def test_left_out_pages_saved():
    sums = (SOURCES / "SHA256SUMS").read_text()
    for law_id in LEFT_OUT:
        assert (SOURCES / f"{law_id}.html").exists(), law_id
        assert f"  {law_id}.html" in sums, law_id
        assert law_id not in by_id(), f"{law_id} is left out in outcome.md"


# legaldex-advisory1-2015.html is the 2015 renumbering advisory, saved by labor-renumber
BASE_COPIES = {
    "pd442.html", "legaldex-pd442.html", "chanrobles-pd442.html", "phlaws-pd442.html", "chanrobles-pd570a.html", "pd570a.html",
    "legaldex-advisory1-2015.html",
    # RA 9492 (holidays), saved by labor-refs for the Art. 94(c) finding
    "ra9492.html",
}


def test_sums_file_matches_pages():
    sums = SOURCES / "SHA256SUMS"
    assert sums.exists()
    listed = {f"{law['id']}.html" for law in laws()}
    lines = sums.read_text().splitlines()
    for line in lines:
        digest, name = line.split(None, 1)
        name = name.strip()
        page = SOURCES / name
        assert page.exists(), name
        assert hashlib.sha256(page.read_bytes()).hexdigest() == digest, name
        # pd442.html is written by labor-base; sc-elibrary-*.html pages carry the publication line;
        # the left-out pages back the decisions in outcome.md; every other page must be a listed law
        # (labor-base also saves second copies of PD 442 and PD 570-A to check its base text against)
        extra = name in BASE_COPIES or name.startswith("sc-elibrary-") or name[:-5] in LEFT_OUT
        assert name in listed or extra, f"{name} is saved but not listed"
    for name in listed:
        assert any(line.endswith(f"  {name}") for line in lines), f"{name} missing from SHA256SUMS"


def test_publication_lines_saved():
    """Every law approved after 1986-01-01 that takes effect after publication has its E-Library page."""
    for law in laws():
        if law["approved"] >= "1986-01-01" and re.search(r"fifteen days|Published in", law["evidence"]):
            assert (SOURCES / f"sc-elibrary-{law['id']}.html").exists(), law["id"]


def test_survey_verify_passes():
    # needs data/labor/instrument.json, which labor-base writes
    if not (DATA / "labor" / "instrument.json").exists():
        pytest.skip("no instrument.json yet")
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "survey.py"), "labor", "verify"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout
