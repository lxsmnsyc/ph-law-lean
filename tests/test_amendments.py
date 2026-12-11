"""Contract `amendment-list` v1: data/rpc/amendments.json and its saved source pages."""

import hashlib
import html
import re
from datetime import date

import pytest

from conftest import DATA, load_json

PATH = DATA / "rpc" / "amendments.json"
SOURCES = DATA / "rpc" / "sources" / "laws"

ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
KINDS = {"Act": "act", "CA": "ca", "RA": "ra", "PD": "pd", "BP": "bp", "EO": "eo"}
ACTIONS = {"amend", "insert", "repeal", "restore"}
KEYS = {"id", "title", "kind", "number", "approved", "effective", "changes", "source", "sha256", "evidence"}

pytestmark = pytest.mark.skipif(not PATH.exists(), reason="no amendments.json yet")


def laws():
    return load_json(PATH)["laws"] if PATH.exists() else []


def number_key(number):
    return int(re.match(r"\d+", number).group(0))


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
    assert approved <= effective
    assert date(1932, 1, 1) <= approved, "the code took effect on 1932-01-01"
    assert law["title"].strip() and law["evidence"].strip()
    assert law["source"].startswith("https://")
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
    if law["sha256"] is None:
        assert "browser" in law["evidence"].lower(), "a null sha256 needs a browser fetch note"
        return
    page = SOURCES / f"{law['id']}.html"
    assert page.exists(), f"missing saved page {page.name}"
    assert hashlib.sha256(page.read_bytes()).hexdigest() == law["sha256"]


def test_unique_ids():
    ids = [law["id"] for law in laws()]
    assert len(ids) == len(set(ids))


def test_sorted():
    keys = [(law["effective"], law["approved"], number_key(law["number"])) for law in laws()]
    assert keys == sorted(keys)


def test_insert_before_amend():
    """An article must exist (in 1930 or by an earlier insert) before a later law amends it.

    Only checks inserted ids, which the 1930 text does not have: they contain a letter.
    """
    alive = set()
    for law in laws():
        for change in law["changes"]:
            article, action = change["article"], change["action"]
            if not re.search(r"[A-Za-z]", article):
                continue
            if action == "insert":
                alive.add(article)
            elif action == "repeal":
                assert article in alive, f"{law['id']} repeals {article} before any insert"
                alive.discard(article)
            else:
                assert article in alive, f"{law['id']} {action}s {article} before any insert"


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


def test_restore_follows_change():
    """A `restore` brings back an earlier text, so some earlier law must have changed the article."""
    changed = set()
    for law in laws():
        for change in law["changes"]:
            if change["action"] == "restore":
                assert change["article"] in changed, f"{law['id']} restores {change['article']}, never changed"
        changed |= {change["article"] for change in law["changes"]}


# Contract v3: restore only on express revival. Every restore quotes the law's own words.
RESTORE_WORDS = re.compile(r"restor|reviv", re.I)


def page_words(law_id):
    raw = (SOURCES / f"{law_id}.html").read_bytes().decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return " ".join(text.split()).lower()


def test_restore_quotes_express_revival():
    for law in laws():
        if not any(c["action"] == "restore" for c in law["changes"]):
            continue
        quotes = [q for q in re.findall(r'"([^"]+)"', law["evidence"]) if RESTORE_WORDS.search(q)]
        assert quotes, f"{law['id']} restores but quotes no restoring words"
        text = page_words(law["id"])
        for quote in quotes:
            assert " ".join(quote.split()).lower() in text, f"{law['id']}: quote not in saved page: {quote}"


# Repeals of amending or repealing laws with no express revival (Admin Code Book I Sec. 14).
REPEAL_WITHOUT_REVIVAL = {"eo59", "ra9346", "ra9165"}


def test_repeal_without_revival_not_listed():
    assert not REPEAL_WITHOUT_REVIVAL & {law["id"] for law in laws()}


# Decided under contract v2: implied repeals and heading-only laws stay out of the list.
NOT_LISTED = {"act4116", "pd1602", "pd1613", "pd533", "pd532", "ra9208", "ra10364", "ra7610", "ra11767", "pd818", "pd1689", "pd1735", "eo65"}


def test_rejected_laws_not_listed():
    assert not NOT_LISTED & {law["id"] for law in laws()}


def test_effective_date_has_a_source():
    """Contract v2: a date other than approval names its source; after 1986 a missing date says so."""
    for law in laws():
        evidence = law["evidence"]
        if law["effective"] != law["approved"]:
            assert re.search(r"published|took effect|sets effect", evidence), law["id"]
        elif law["approved"] >= "1986-01-01":
            assert re.search(r"publication date not (found|confirmed)", evidence), law["id"]


def test_sums_file_matches_pages():
    sums = SOURCES / "SHA256SUMS"
    assert sums.exists()
    for line in sums.read_text().splitlines():
        digest, name = line.split(None, 1)
        page = SOURCES / name.strip()
        assert page.exists(), name
        assert hashlib.sha256(page.read_bytes()).hexdigest() == digest, name
