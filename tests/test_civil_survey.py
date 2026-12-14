"""Contract `amendment-list` for data/civil/amendments.json and its saved source pages."""

import hashlib
import html
import re
import subprocess
import sys
from datetime import date

import pytest

from conftest import DATA, load_json

ROOT = DATA.parent
PATH = DATA / "civil" / "amendments.json"
SOURCES = DATA / "civil" / "sources"

ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
KINDS = {"Act": "act", "CA": "ca", "RA": "ra", "PD": "pd", "BP": "bp", "EO": "eo"}
ACTIONS = {"amend", "insert", "repeal", "restore"}
KEYS = {"id", "title", "kind", "number", "approved", "effective", "changes", "source", "sha256", "evidence"}

pytestmark = pytest.mark.skipif(not PATH.exists(), reason="no amendments.json yet")


def laws():
    return load_json(PATH)["laws"] if PATH.exists() else []


def by_id():
    return {law["id"]: law for law in laws()}


def page_text(law_id):
    raw = (SOURCES / f"{law_id}.html").read_bytes().decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", raw)))
    return " ".join(text.replace("“", '"').replace("”", '"').split())


def span(a, b, skip=()):
    return {str(n) for n in range(a, b + 1) if n not in skip}


def articles(law_id, action=None):
    return {c["article"] for c in by_id()[law_id]["changes"] if action is None or c["action"] == action}


# Book I titles of RA 386 as enacted, read from the Lawphil RA 386 page.
BOOK1_TITLES = {
    "III": span(52, 96), "IV": span(97, 108), "V": span(109, 117), "VI": span(118, 215),
    "VII": span(216, 254), "VIII": span(255, 289), "IX": span(290, 304), "X": span(305, 310),
    "XI": span(311, 355), "XII": span(356, 363), "XIII": span(364, 380), "XIV": span(381, 396),
    "XV": span(397, 406), "XVI": span(407, 413),
}


def test_top_level():
    assert set(load_json(PATH)) == {"laws"}
    assert laws(), "the list is empty"


@pytest.mark.parametrize("law", laws(), ids=lambda law: law.get("id"))
def test_law_entry(law):
    assert set(law) == KEYS
    assert law["kind"] in KINDS
    assert law["id"] == KINDS[law["kind"]] + law["number"].lower()
    assert re.fullmatch(r"\d+(-[A-Za-z])?", law["number"])
    approved = date.fromisoformat(law["approved"])
    effective = date.fromisoformat(law["effective"])
    assert approved > date(1949, 6, 18), "RA 386 was approved on 1949-06-18"
    if effective < approved:
        assert "sets effect" in law["evidence"], law["id"]
    assert law["title"].strip() and law["evidence"].strip()
    assert law["source"].startswith("https://lawphil.net/")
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


def test_ra386_page_not_in_list():
    assert "ra386" not in by_id(), "civil-base saves the base law"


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
            assert re.search(r"[Pp]ublished|took effect|sets effect|derived", evidence), law["id"]
        else:
            assert re.search(r"publication date not (found|confirmed)|upon its approval|takes effect immediately",
                             evidence), law["id"]
        if law["approved"] >= "1986-01-01" and law["effective"] == law["approved"]:
            assert re.search(r"publication date not (found|confirmed)", evidence), law["id"]


# Each amending clause, as the saved page prints it. The test reads the clause and the
# article ids it names, so the list cannot drift from the page.
SINGLE_AMENDS = {
    "ra6268": (r"second paragraph of Article seventy-eight of Republic Act Numbered Three hundred eighty-six is amended", "78"),
    "ra6514": (r"Article 95 of Republic Act Numbered Three hundred and eight-six is hereby amended", "95"),
    "pd1755": (r"Article 1146 of the Civil Code of the Philippines is hereby amended", "1146"),
    "eo200": (r"Article 2 of Republic Act No\. 386, otherwise known as the \"Civil Code of the Philippines,\" and all other laws inconsistent", "2"),
}


@pytest.mark.parametrize("law_id", sorted(SINGLE_AMENDS))
def test_single_article_laws(law_id):
    pattern, article = SINGLE_AMENDS[law_id]
    assert re.search(pattern, page_text(law_id)), law_id
    assert by_id()[law_id]["changes"] == [{"article": article, "action": "amend"}]


def test_pd603_adoption_repeal():
    text = page_text("pd603")
    assert "Articles 334 up to 348 inclusive on Adoption, are hereby expressly repealed" in text
    assert articles("pd603") == articles("pd603", "repeal") == span(334, 348)


def test_family_code_titles():
    """EO 209 repeals every article of the Book I titles its repealing clause names, and no other."""
    text = page_text("eo209")
    match = re.search(r"Titles ([IVX, and]+) of Book 1 of Republic Act No\. 386", text)
    assert match, "repealing clause not found"
    named = re.findall(r"[IVX]+", match.group(1))
    assert named == ["III", "IV", "V", "VI", "VIII", "IX", "XI", "XV"]
    expected = set().union(*(BOOK1_TITLES[t] for t in named)) - articles("pd603")
    assert articles("eo209") == articles("eo209", "repeal") == expected


def test_ppsa_articles():
    text = page_text("ra11057")
    match = re.search(r"\(b\) Articles ([\d, and-]+) of Republic Act No\. 386", text)
    assert match, "Sec. 66 (b) not found"
    named = set()
    for part in re.findall(r"\d+(?:-\d+)?", match.group(1)):
        a, _, b = part.partition("-")
        named |= span(int(a), int(b or a))
    # Repealed: only pledge (2093-2123) and chattel mortgage (2140-2141), which the Act wholly
    # replaces. The other named articles (2085-2092, 2127, 2241, 2243, 2246-2247) are only
    # "modified accordingly" and are civil-refs leads.
    expected = span(2093, 2123) | {"2140", "2141"}
    assert expected <= named
    assert named - expected == span(2085, 2092) | {"2127", "2241", "2243", "2246", "2247"}
    assert articles("ra11057") == articles("ra11057", "repeal") == expected


def test_every_law_has_a_clause_test():
    tested = set(SINGLE_AMENDS) | {"pd603", "eo209", "ra11057"}
    assert set(by_id()) == tested


def test_articles_exist_in_base_text():
    """Every listed article is in the 1950 text, once civil-base has written it."""
    versions = sorted((DATA / "civil" / "versions").glob("1950-*.json"))
    if not versions:
        pytest.skip("no 1950 version yet")
    ids = {article["id"] for article in load_json(versions[0])["articles"]}
    for law in laws():
        for change in law["changes"]:
            if change["action"] != "insert":
                assert change["article"] in ids, f"{law['id']}: article {change['article']} not in the 1950 text"


def test_sums_file_matches_pages():
    sums = SOURCES / "SHA256SUMS"
    assert sums.exists()
    listed = {f"{law['id']}.html" for law in laws()}
    lines = sums.read_text().splitlines()
    for line in lines:
        digest, name = line.split(None, 1)
        page = SOURCES / name.strip()
        assert page.exists(), name
        assert hashlib.sha256(page.read_bytes()).hexdigest() == digest, name
        # ra386.html is written by civil-base and corpusjuris-ra386.html (a second copy of the
        # Code, for the comparison) by civil-edits, and sc-elibrary-ra386.html (a third copy) by
        # civil-typos; every other page must be a listed law
        extra = {"ra386.html", "corpusjuris-ra386.html", "sc-elibrary-ra386.html"}
        assert name.strip() in listed or name.strip() in extra or name.strip().startswith("lexifina/"), f"{name} is saved but not listed"
    for name in listed:
        assert any(line.endswith(f"  {name}") for line in lines), f"{name} missing from SHA256SUMS"


def test_survey_verify_passes():
    # needs data/civil/instrument.json, which civil-base writes
    if not (DATA / "civil" / "instrument.json").exists():
        pytest.skip("no instrument.json yet")
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "survey.py"), "civil", "verify"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout
