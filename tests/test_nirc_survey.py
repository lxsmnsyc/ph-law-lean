"""Contract `amendment-list` for data/nirc/amendments.json and its saved source pages."""

import hashlib
import re
import subprocess
import sys
from datetime import date

import pytest

from conftest import DATA, load_json

ROOT = DATA.parent
PATH = DATA / "nirc" / "amendments.json"
SOURCES = DATA / "nirc" / "sources"

SECTION_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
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
    assert date(1997, 12, 11) <= approved, "RA 8424 was approved on 1997-12-11"
    assert effective >= date(1998, 1, 1), "the code took effect on 1998-01-01"
    if effective < approved:
        assert re.search(r"before the approval date|sets effect", law["evidence"]), law["id"]
    assert law["title"].strip() and law["evidence"].strip()
    assert law["source"].startswith("https://")
    assert law["changes"], "a law that changes no section does not belong here"
    seen = set()
    for change in law["changes"]:
        assert set(change) == {"article", "action"}
        assert SECTION_ID.match(change["article"]), change
        assert change["action"] in ACTIONS, change
        assert change["article"] not in seen, f"section {change['article']} listed twice"
        seen.add(change["article"])


@pytest.mark.parametrize("law", laws(), ids=lambda law: law.get("id"))
def test_source_saved(law):
    page = SOURCES / f"{law['id']}.html"
    assert page.exists(), f"missing saved page {page.name}"
    assert hashlib.sha256(page.read_bytes()).hexdigest() == law["sha256"]


def test_unique_ids():
    ids = [law["id"] for law in laws()]
    assert len(ids) == len(set(ids))


def test_sorted():
    keys = [(law["effective"], law["approved"], number_key(law["number"])) for law in laws()]
    assert keys == sorted(keys)


def test_ra8424_page_not_in_list():
    assert "ra8424" not in {law["id"] for law in laws()}, "nirc-base saves the base law"


def test_insert_before_later_change():
    """A section a listed law inserts is not amended or repealed by an earlier law."""
    inserted_by = {}
    for law in laws():
        for change in law["changes"]:
            if change["action"] == "insert":
                inserted_by.setdefault(change["article"], law["id"])
    alive = set()
    for law in laws():
        for change in law["changes"]:
            article, action = change["article"], change["action"]
            if action == "insert":
                alive.add(article)
            elif article in inserted_by:
                assert article in alive, f"{law['id']} {action}s {article} before {inserted_by[article]} inserts it"


def test_no_amend_after_repeal():
    """A repealed section comes back only through `insert` or `restore`."""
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
    """A date other than approval names its source; a missing date says so."""
    for law in laws():
        evidence = law["evidence"]
        if law["effective"] != law["approved"]:
            assert re.search(r"[Pp]ublished|took effect|sets effect|derived", evidence), law["id"]
        else:
            assert re.search(r"publication date not (found|confirmed)", evidence), law["id"]


def test_sums_file_matches_pages():
    sums = SOURCES / "SHA256SUMS"
    assert sums.exists()
    listed = {f"{law['id']}.html" for law in laws()}
    for line in sums.read_text().splitlines():
        digest, name = line.split(None, 1)
        name = name.strip()
        page = SOURCES / name
        assert page.exists(), name
        assert hashlib.sha256(page.read_bytes()).hexdigest() == digest, name
        # ra8424.html is written by nirc-base; every other page must be a listed law
        assert name in listed or name == "ra8424.html", f"{name} is saved but not listed"
    for name in listed:
        assert f"  {name}\n" in sums.read_text(), f"{name} missing from SHA256SUMS"


def test_survey_verify_passes():
    # needs data/nirc/instrument.json, which nirc-base writes
    if not (DATA / "nirc" / "instrument.json").exists():
        pytest.skip("no instrument.json yet")
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "survey.py"), "nirc", "verify"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout
