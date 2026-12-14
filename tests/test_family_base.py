"""Node `family-base`: the Family Code's base text (EO 209 with EO 227 applied) and the list of
its amending laws, with the contracts `amendment-list` and `edit-format` and the saved pages."""

import hashlib
import html
import re
import subprocess
import sys
import unicodedata
from datetime import date, timedelta

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_family  # noqa: E402

FAMILY = DATA / "family"
SOURCES = FAMILY / "sources"
VERSION = FAMILY / "versions" / "1988-08-03.json"
AMENDMENTS = FAMILY / "amendments.json"

ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
KINDS = {"Act": "act", "CA": "ca", "RA": "ra", "PD": "pd", "BP": "bp", "EO": "eo"}
ACTIONS = {"amend", "insert", "repeal", "restore"}
KEYS = {"id", "title", "kind", "number", "approved", "effective", "changes", "source", "sha256", "evidence"}
# Pages that are not amending laws: the base law, its second copy, a decision that dates it, and
# the laws that were looked at and left out (outcome.md says why).
EXTRA_PAGES = {
    "eo209.html", "eo227.html", "sc-elibrary-eo209.html", "sc-elibrary-eo227.html", "sc-elibrary-ty-v-ca.html",
    "ra8552.html", "ra8043.html", "ra11642.html", "ra7610.html", "ra9262.html", "pd603.html",
}


def laws():
    return load_json(AMENDMENTS)["laws"]


def by_id():
    return {law["id"]: law for law in laws()}


def page_text(name):
    raw = (SOURCES / name).read_bytes().decode("utf-8", "replace")
    raw = re.sub(r"(?s)<(script|style).*?</\1>", " ", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    text = " ".join(text.replace("“", '"').replace("”", '"').replace("’", "'").split())
    return re.sub(r"\s+([,.;:])", r"\1", text)  # a link inside a sentence leaves a space before the comma


def changes(law_id, action=None):
    return {(c["article"], c["action"]) for c in by_id()[law_id]["changes"] if action in (None, c["action"])}


@pytest.fixture(scope="module")
def articles():
    data = load_json(VERSION)
    assert set(data) == {"date", "articles"}
    assert data["date"] == "1988-08-03"
    return data["articles"]


# ---- the list of amending laws (contract amendment-list) ----


def test_top_level():
    assert set(load_json(AMENDMENTS)) == {"laws"}
    assert [law["id"] for law in laws()] == ["ra6809", "ra8533", "ra9255", "ra9858", "ra10572"]


@pytest.mark.parametrize("law", laws(), ids=lambda law: law["id"])
def test_law_entry(law):
    assert set(law) == KEYS
    assert law["id"] == KINDS[law["kind"]] + law["number"].lower()
    approved, effective = date.fromisoformat(law["approved"]), date.fromisoformat(law["effective"])
    assert approved > date(1988, 8, 3) and approved <= effective
    assert law["title"].strip() and law["evidence"].strip()
    assert law["source"].startswith("https://lawphil.net/")
    assert law["changes"]
    seen = set()
    for change in law["changes"]:
        assert set(change) == {"article", "action"}
        assert ARTICLE_ID.match(change["article"]) and change["action"] in ACTIONS
        assert change["article"] not in seen
        seen.add(change["article"])
    # the effective date names its source: a publication line saved from the E-Library
    assert re.search(r"[Pp]ublished", law["evidence"]) and f"sc-elibrary-{law['id']}.html" in law["evidence"]
    assert law["sha256"] == hashlib.sha256((SOURCES / f"{law['id']}.html").read_bytes()).hexdigest()


def test_sorted_and_no_amend_after_repeal():
    keys = [(law["effective"], law["approved"], int(law["number"])) for law in laws()]
    assert keys == sorted(keys)
    repealed = set()
    for law in laws():
        for change in law["changes"]:
            if change["action"] == "repeal":
                assert change["article"] not in repealed
                repealed.add(change["article"])
            else:
                assert change["article"] not in repealed or change["action"] in {"insert", "restore"}


def test_listed_changes_per_law():
    assert changes("ra6809") == {("234", "amend"), ("235", "repeal"), ("236", "amend"), ("237", "repeal")}
    assert changes("ra8533") == {("39", "amend")}
    assert changes("ra9255") == {("176", "amend")}
    assert changes("ra9858") == {("177", "amend")}
    assert changes("ra10572") == {("73", "amend"), ("111", "amend")}


def test_amending_clauses_on_the_saved_pages():
    text = {law_id: page_text(f"{law_id}.html") for law_id in by_id()}
    assert 'Article 234 of Executive Order No. 209, the Family Code of the Philippines, is hereby amended to read as follows' in text["ra6809"]
    assert "Articles 235 and 237 of the same Code are hereby repealed" in text["ra6809"]
    assert "Article 236 of the same Code is also hereby amended to read as follows" in text["ra6809"]
    assert "Article 39 of Executive Order No. 209, otherwise known as the Family Code of the Philippines, is hereby amended to read as follows" in text["ra8533"]
    assert "Article 176 of Executive Order No. 209, otherwise known as the Family Code of the Philippines, is hereby amended to read as follows" in text["ra9255"]
    assert "Article 177 of Executive Order No. 209, otherwise known as the \"Family Code of the Philippines\", as amended, is hereby further amended to read as follows" in text["ra9858"]
    assert "Article 73 of the Family Code, as amended, is hereby further amended to read as follows" in text["ra10572"]
    assert "Article 111 of the Family Code, as amended, is hereby further amended to read as follows" in text["ra10572"]
    # RA 9858 prints Art. 178 too, but with the Code's own words, and its clause names Art. 177 only.
    assert 'Art. 178. Legitimation shall take place by a subsequent valid marriage between parents. The annulment of a voidable marriage shall not affect the legitimation."' in text["ra9858"]


def test_effective_dates_follow_the_publication_lines():
    lines = {law_id: page_text(f"sc-elibrary-{law_id}.html") for law_id in by_id()}
    published = {  # law -> (the E-Library publication line, the day the law is published)
        "ra6809": ("Malaya 12/16/89; Star 12/18/89", date(1989, 12, 18)),
        "ra8533": ("Malaya 2/28/98; Manila Times 2/28/98", date(1998, 2, 28)),
        "ra9255": ("Times 3/4/04; Malaya 3/4/04", date(2004, 3, 4)),
        "ra9858": ("Manila Standard Today, February 1, 2010", date(2010, 2, 1)),
        "ra10572": ("Philippine Star, May 31, 2013", date(2013, 5, 31)),
    }
    for law_id, (line, day) in published.items():
        assert line in lines[law_id], law_id
        wait = timedelta(0) if law_id == "ra6809" else timedelta(days=15)  # RA 6809 takes effect on completion of publication
        assert by_id()[law_id]["effective"] == (day + wait).isoformat(), law_id
    assert "upon completion of its publication in at least two (2) newspapers" in page_text("ra6809.html")
    for law_id in ("ra8533", "ra9255", "ra9858", "ra10572"):
        assert "fifteen (15) days" in page_text(f"{law_id}.html")


def test_laws_left_out_name_no_article_of_the_code():
    """The adoption, child-protection and violence laws only repeal what is inconsistent."""
    clause = re.compile(r"(?:Family Code|Executive Order No\. 209)[^.]{0,200}(?:is|are) hereby (?:amended|repealed)", re.I)
    for name in ("ra8552", "ra8043", "ra11642", "ra7610", "ra9262", "pd603"):
        text = page_text(f"{name}.html")
        assert not clause.search(text), name
        assert not re.search(r"Articles? (?:18[3-9]|19[0-3])\b", text) or name == "pd603", name
    assert "contrary to, or inconsistent with the provisions of this Act is hereby repealed, modified, or amended accordingly" in page_text("ra8552.html")
    assert "Republic Act No. 8552 ND Republic Act No. 9523 are hereby repealed" in page_text("ra11642.html")


def test_every_listed_article_is_in_the_base_text(articles):
    ids = {a["id"] for a in articles}
    for law in laws():
        for change in law["changes"]:
            assert change["article"] in ids, (law["id"], change)


# ---- the base text (contract edit-format) ----


def test_every_article_in_order(articles):
    assert [a["id"] for a in articles] == [str(n) for n in range(1, 258)]


def test_article_fields(articles):
    for art in articles:
        assert set(art) == {"id", "heading", "text"}
        assert art["heading"] == ""  # the Code prints no article headings
        assert art["text"] and isinstance(art["text"], str)
        assert unicodedata.is_normalized("NFC", art["text"])
        assert "\r" not in art["text"] and "\t" not in art["text"] and "�" not in art["text"]
        for line in art["text"].split("\n"):
            assert line and line == line.strip() and "  " not in line


def test_no_page_debris(articles):
    for art in articles:
        for line in art["text"].split("\n"):
            assert "<" not in line and "&nbsp" not in line and "lawphi" not in line.lower(), art["id"]
            assert not re.search(r"\(As amended", line), art["id"]
            assert not re.search(r"\((?:n|\d{3,}|\d+a\b[^()]*)\)\.?$", line), art["id"]
            assert not re.search(r"\(\d+(?:\(\d\))?a\b[^)]*\)", line), art["id"]
            assert not re.match(r"^(?:Art\.|Article|Chapter \d|Section \d|TITLE [IVXL]+)", line), (art["id"], line[:40])


def test_notes_are_cut_but_text_in_parentheses_stays(articles):
    by_id_ = {a["id"]: a["text"] for a in articles}
    assert by_id_["4"].split("\n")[0].endswith("except as stated in Article 35 (2).")
    assert by_id_["189"].endswith("blood relatives.")
    assert by_id_["221"].endswith("subject to the appropriate defenses provided by law.")
    assert by_id_["38"].endswith("or his or her own spouse.")


def test_eo227_is_applied(articles):
    by_id_ = {a["id"]: a["text"] for a in articles}
    page = load_page_articles()
    assert set(page) == {"26", "36", "39"}
    for number, text in page.items():
        assert by_id_[number] == text
    assert by_id_["26"].splitlines()[0].endswith("Articles 35(1), (4), (5) and (6), 36, 37 and 38.")
    assert by_id_["26"].splitlines()[1].startswith("Where a marriage between a Filipino citizen and a foreigner")
    assert len(by_id_["36"].splitlines()) == 1 and "prescribe" not in by_id_["36"]
    assert by_id_["39"] == (
        "The action or defense for the declaration of absolute nullity of a marriage shall not prescribe. "
        "However, in the case of marriages celebrated before the effectivity of this Code and falling under "
        "Article 36, such action or defense shall prescribe in ten years after this Code shall have taken effect."
    )


def load_page_articles():
    return parse_family.eo227_articles((SOURCES / "sc-elibrary-eo227.html").read_bytes())


def test_eo227_page_reads_as_the_clauses_say():
    text = page_text("sc-elibrary-eo227.html")
    for number in (26, 36, 39):
        assert f"Article {number} of Executive Order No. 209 is hereby amended to read as follows" in text
    assert "This Executive Order shall take effect upon the effectivity of the Family Code of the Philippines" in text
    assert "83 OG No. 30, 3422-0-64 Supp. (July 27, 1987)" in text


def test_later_amendments_are_not_in_the_base(articles):
    by_id_ = {a["id"]: a["text"] for a in articles}
    assert "twenty-one years" in by_id_["234"] and by_id_["234"].count("\n") == 3  # RA 6809 not applied
    assert by_id_["235"].startswith("The provisions governing emancipation by recorded agreement")
    assert by_id_["237"].startswith("The annulment or declaration of nullity of the marriage of a minor")
    assert "Emancipation for any cause shall terminate" in by_id_["236"] and "twenty-one" not in by_id_["236"]
    assert "expressly recognized" not in by_id_["176"]  # RA 9255 not applied
    assert by_id_["177"].startswith("Only children conceived and born outside of wedlock")  # RA 9858 not applied
    assert "Benefit has occurred to the family" in by_id_["73"]  # RA 10572 not applied
    assert by_id_["111"].startswith("A spouse of age may mortgage")
    assert "shall prescribe in ten years" in by_id_["39"]  # RA 8533 not applied


def test_final_provisions(articles):
    by_id_ = {a["id"]: a["text"] for a in articles}
    assert by_id_["254"].startswith("Titles III, IV, V, VI, VIII, IX, XI, and XV of Book 1 of Republic Act No. 386")
    assert by_id_["257"].startswith("This Code shall take effect one year after the completion of its publication in a newspaper")


def test_misnumbered_articles_are_found_by_sequence(articles):
    by_id_ = {a["id"]: a["text"] for a in articles}
    assert parse_family.MISNUMBERED == {150: 50, 219: 129}
    assert by_id_["150"].startswith("Family relations include those:")
    assert by_id_["219"].startswith("Those given the authority and responsibility under the preceding Article")
    page = (SOURCES / "sc-elibrary-eo209.html").read_text(encoding="utf-8", errors="replace")
    assert "Art. 50. Family relations include those:" in page and "Art. 129. Those given the authority" in page


def test_parse_matches_committed_file(articles):
    built, _ = parse_family.build()
    assert built == articles


def test_corrections_apply_once_and_are_gone(articles):
    data = load_json(FAMILY / "corrections.json")
    assert data["source"] == "data/family/sources/sc-elibrary-eo209.html"
    assert data["corrections"]
    raw, _ = parse_family.build(raw_corrections=True)
    raw_by_id = {a["id"]: a for a in raw}
    fixed_by_id = {a["id"]: a for a in articles}
    for fix in data["corrections"]:
        assert set(fix) <= {"article", "field", "from", "to", "source", "note"} and fix.get("source")
        assert fix["source"] == "eo209" and (SOURCES / f"{fix['source']}.html").is_file()
        field = fix.get("field", "text")
        assert raw_by_id[fix["article"]][field].count(fix["from"]) == 1
        assert fix["from"] not in fixed_by_id[fix["article"]][field]
        # the corrected words are the second copy's words
        assert fix["to"] in parse_family.lawphil_articles((SOURCES / "eo209.html").read_bytes())[fix["article"]]


def norm(text):
    text = text.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return " ".join(text.split())


# Articles where the E-Library copy (the base) and the Lawphil copy still differ, and why:
# 4, 150, 173, 220, 238 and Art. 103 and 148: the Lawphil copy drops or garbles text; 12, 231: its
# page carries a "lawphi1.net" mark; 9, 126, 249: a final period the Lawphil copy lacks or doubles; 16,
# 20, 94, 121, 203 and 150: spelling and hyphens; 17, 18, 38, 40, 47, 99, 178, 194: Lawphil misprints or
# notes; 26 and 39: the base holds EO 227's words; 73: "; and" against ", and".
DIFFERENT = {
    "4", "9", "12", "16", "17", "18", "20", "26", "38", "39", "47", "73", "94", "99", "103", "121", "126", "148",
    "150", "173", "178", "194", "203", "220", "231", "238", "249",
}


def test_second_copy_agrees_except_where_listed(articles):
    other = parse_family.lawphil_articles((SOURCES / "eo209.html").read_bytes())
    assert set(other) == {str(n) for n in range(1, 258)} - {"253"}  # the Lawphil copy has no Art. 253
    differ = {a["id"] for a in articles if a["id"] in other and norm(a["text"]) != norm(other[a["id"]])}
    assert differ == DIFFERENT


# ---- the instrument, the sources and the effective date ----


def test_instrument_config_and_effective_date():
    config = load_json(FAMILY / "instrument.json")
    assert config["id"] == "family" and config["unit"] == "Article"
    assert config["base"] == {"law": "eo209", "effective": "1988-08-03", "source": "sources/sc-elibrary-eo209.html"}
    page = page_text("sc-elibrary-eo209.html")
    assert "This Code shall take effect one year after the completion of its publication in a newspaper of general circulation" in page
    assert "83 OG NO. 42, 5131 (October 19, 1987)" in page
    # The Supreme Court says the Code took effect on August 3, 1988.
    assert "E.O. No. 209, which took effect on August 3, 1988" in page_text("sc-elibrary-ty-v-ca.html")


def test_groups_cover_articles_once_in_runs(articles):
    config = load_json(FAMILY / "instrument.json")
    ids = [a["id"] for a in articles]
    seen, modules, sizes = [], set(), []
    for group in config["groups"]:
        start, stop = ids.index(group["from"]), ids.index(group["to"])
        assert start <= stop
        seen.extend(ids[start : stop + 1])
        assert group.get("title") and group["module"] not in modules
        modules.add(group["module"])
        sizes.append(sum(len(a["text"]) for a in articles[start : stop + 1]))
    assert seen == ids
    assert max(sizes) <= parse_family.LIMIT


def test_one_module_per_title():
    by_module = {g["module"]: g for g in load_json(FAMILY / "instrument.json")["groups"]}
    assert list(by_module) == [f"Title{n:02d}" for n in range(1, 13)]
    assert (by_module["Title04"]["from"], by_module["Title04"]["to"]) == ("74", "148")
    assert (by_module["Title07"]["from"], by_module["Title07"]["to"]) == ("183", "193")
    assert (by_module["Title10"]["from"], by_module["Title10"]["to"]) == ("234", "237")
    assert by_module["Title12"]["title"] == "Title XII: Final Provisions"
    assert by_module["Title11"]["title"] == "Title XI: Summary Judicial Proceedings in the Family Law"


def test_parser_regenerates_instrument_groups(articles):
    parsed, structure = parse_family.build()
    assert parse_family.groups(parsed, structure) == load_json(FAMILY / "instrument.json")["groups"]


def test_sources_hash_and_verify_passes():
    lines = [line for line in (SOURCES / "SHA256SUMS").read_text().splitlines() if line.strip()]
    listed = set()
    for line in lines:
        digest, name = line.split(None, 1)
        name = name.strip()
        listed.add(name)
        assert hashlib.sha256((SOURCES / name).read_bytes()).hexdigest() == digest, name
    for law_id in by_id():
        assert f"{law_id}.html" in listed and f"sc-elibrary-{law_id}.html" in listed
    assert listed == {f"{law_id}.html" for law_id in by_id()} | {f"sc-elibrary-{law_id}.html" for law_id in by_id()} | EXTRA_PAGES | {f"lexifina/art-{n}.md" for n in ("008", "073", "103", "130")}
    assert sorted(p.name for p in SOURCES.glob("*.html")) == sorted(n for n in listed if "/" not in n)
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "survey.py"), "family", "verify"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout


def test_lean_module_and_cite_exist():
    assert (ROOT / "PhLaw/Family/Title01.lean").is_file() and (ROOT / "PhLaw/Family.lean").is_file()
    text = (ROOT / "PhLawTest/FamilyBase.lean").read_text(encoding="utf-8")
    assert "cite family_marriage : art1 at 1988-08-03" in text
