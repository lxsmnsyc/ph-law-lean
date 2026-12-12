"""Contract `amendment-list` for data/nirc/amendments.json and its saved source pages."""

import hashlib
import pathlib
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


# Completeness: an amendatory heading of the form
#   "Section N. Section X of the National Internal Revenue Code ... is hereby amended"
# names a section the law changes. The headings are read from the saved page.
HEADING = re.compile(
    r"(?:Section|SEC\.?|Sec\.)\s*\d+\.\s*(?P<head>(?:(?!\.\s+[A-Z])[^\"]){0,300}?)\s*"
    r"(?:(?:is|are)\s+(?:hereby\s+)?(?:further\s+)?(?:hereby\s+)?|shall\s+be\s+)"
    r"(?P<act>amended|inserted|added|restored|repealed|deleted|renumbered|introduced)"
    # RA 11534 Sec. 3 has no verb: "Section 20 of the National Internal Revenue Code of 1997, as follows:"
    r"|(?:Section|SEC\.?|Sec\.)\s*\d+\.\s*(?P<head2>Sections?\s+\d[^\"]{0,120}?Internal Revenue Code[^\"]{0,40}?),?\s+(?P<act2>as follows)",
)
HEAD_SECTIONS = re.compile(r"Sections?\s+((?:\d+(?:-[A-Z])?(?:\s*\([^)]*\))*(?:\s*(?:,|and|to)\s*)?)+)")
HEAD_ACTION = {"amended": "amend", "inserted": "insert", "added": "insert", "introduced": "insert",
               "restored": "restore", "repealed": "repeal", "deleted": "repeal", "renumbered": "amend"}


def page_text(law_id):
    import html
    raw = (SOURCES / f"{law_id}.html").read_bytes().decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", raw)))
    return " ".join(text.replace("“", '"').replace("”", '"').split())


def declared_sections(law_id):
    """Section ids that the amendatory headings of a saved page name."""
    found = {}
    for match in HEADING.finditer(page_text(law_id)):
        action = match.group("act") or "amended"
        head = re.sub(r"\([^)]*\)", "", match.group("head") or match.group("head2"))
        # only the first "Section ..." of the heading is the target; later ones are references
        first = HEAD_SECTIONS.search(head)
        if not first or re.search(r"Republic Act|R\.A\.", head[: first.start()]):
            continue
        for article in re.findall(r"\d+(?:-[A-Z])?", first.group(1)):
            found.setdefault(article, HEAD_ACTION[action])
    return found


# Documented exceptions, keyed by (law id, section id).
# A heading the pattern reads that is not a change to that Code section:
HEADING_NOT_A_CHANGE = {
    ("ra11346", "8"): "repealing clause repeals Sec. 8 of RA 8240, another law",
    ("ra11467", "2"): "OCR of the heading 'Section 2SS-A' (Sec. 288-A, which is listed)",
}
# A listed change the page never names: the law says only that the old Titles XIII and XIV
# "shall re-sectioned accordingly"; nirc-replay numbers them 312 and 313 (the default of the brief):
NOT_NAMED = {
    ("ra11534", "312"): "old Sec. 291 (Repealing Provisions), re-sectioned",
    ("ra11534", "313"): "old Sec. 292 (Separability Clause), re-sectioned",
}
# A listed change whose action differs from the heading's verb:
ACTION_EXCEPTIONS = {
    ("ra9238", "121"): "heading says restored; no listed law removed it, so it is a rewrite (amend)",
    ("ra9238", "122"): "heading says restored; no listed law removed it, so it is a rewrite (amend)",
    ("ra11346", "288"): "heading repeals subsections (B) and (C) only; the section stays",
    ("ra11590", "288"): "heading adds subsection (G); the section exists",
    ("ra11976", "34"): "heading repeals paragraph (K) only; the section stays",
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


@pytest.mark.parametrize("law", laws(), ids=lambda law: law.get("id"))
def test_every_amendatory_heading_is_listed(law):
    """Each section the saved page amends, inserts, restores or repeals is in `changes`, with that action."""
    listed = {change["article"]: change["action"] for change in law["changes"]}
    for article, action in declared_sections(law["id"]).items():
        if (law["id"], article) in HEADING_NOT_A_CHANGE:
            continue
        assert article in listed, f"{law['id']}: page {action}s Sec. {article}, not in changes"
        if (law["id"], article) not in ACTION_EXCEPTIONS:
            assert listed[article] == action, f"{law['id']} Sec. {article}: page says {action}, list says {listed[article]}"


@pytest.mark.parametrize("law", laws(), ids=lambda law: law.get("id"))
def test_every_change_is_on_the_page(law):
    """Each listed section is named on the saved page after the word Section, Sec. or SEC."""
    text = page_text(law["id"])
    for change in law["changes"]:
        if (law["id"], change["article"]) in NOT_NAMED:
            continue
        article = re.escape(change["article"])
        assert re.search(rf"(?:Sections?|SEC\.?|Sec\.)[^.]{{0,120}}(?<![\d-]){article}(?![\d-])", text, re.I), \
            f"{law['id']}: Sec. {change['article']} is not named on the page"


def test_exceptions_are_used():
    ids = {law["id"]: {c["article"]: c["action"] for c in law["changes"]} for law in laws()}
    for law_id, article in ACTION_EXCEPTIONS:
        assert article in ids.get(law_id, {}), f"stale action exception {law_id} {article}"
    for law_id, article in HEADING_NOT_A_CHANGE:
        assert article in declared_sections(law_id), f"stale heading exception {law_id} {article}"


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


def correction_sources() -> set[str]:
    """The second copies that the as-printed edit files name as their `source`."""
    out = set()
    for path in (DATA / "nirc" / "printed").rglob("*.json"):
        data = load_json(path)
        if isinstance(data, dict):
            if isinstance(data.get("source"), str):
                out.add(data["source"])  # a law read from a second copy names it at the top of its file
            for correction in data.get("corrections", []):
                if correction.get("source"):
                    out.add(correction["source"])
    # second copies that only a finding relies on are listed in sources/second-copies.json (nirc-typos)
    extra = SOURCES / "second-copies.json"
    if extra.exists():
        out |= {c["stem"] for c in load_json(extra)["copies"]}
    return out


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
        # a saved second copy of a page is allowed when a correction in data/nirc/printed/ names it as its `source`
        assert name in listed or name == "ra8424.html" or pathlib.Path(name).stem in correction_sources(), f"{name} is saved but not listed"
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


def test_scan_fixes_name_saved_scans_and_hit_one_place():
    """nirc-post2021: every fix in scan-fixes.json names a saved scan with a matching hash, and applies where the extractors find its `from` exactly once."""
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import extract_nirc_b
    import extract_nirc_c

    sheet = load_json(SOURCES / "scan-fixes.json")["laws"]
    sums = dict(line.split()[::-1] for line in (SOURCES / "SHA256SUMS").read_text().splitlines())
    for law, fixes in sheet.items():
        assert fixes, law
        for fix in fixes:
            assert fix["from"] != fix["to"] and fix["source"].startswith("scan-"), fix
            name = f"{fix['source']}.pdf"
            assert name in sums and (SOURCES / name).is_file(), f"{law}: {name} is not saved with a SHA256SUMS line"
            assert hashlib.sha256((SOURCES / name).read_bytes()).hexdigest() == sums[name], name
        # the extractors stop unless each `from` occurs exactly once (c: in the whole page; b: in its section)
        if law in extract_nirc_c.LAWS:
            extract_nirc_c.corrected_blocks(law)
        else:
            extract_nirc_b.extract(law)
