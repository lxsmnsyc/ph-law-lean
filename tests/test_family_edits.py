"""Node `family-edits`: the Family Code edits, the replayed history, the Lean read-back and the
comparison with the Supreme Court E-Library copy of EO 209.

No consolidated edition could be fetched (see the node outcome). The E-Library copy is the closest:
it carries EO 227 and RA 8533 in Arts. 26, 36 and 39 and is otherwise as enacted. Every difference
between it and our latest version is listed in DIFFERENCES with its cause. The test fails on any
difference not listed.

Words are compared without case and punctuation.
"""

import difflib
import json
import re
import subprocess
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_family  # noqa: E402
import replay  # noqa: E402
import survey  # noqa: E402

FAMILY = DATA / "family"
SOURCES = FAMILY / "sources"
LATEST = "2013-06-15"

# Article -> cause, for every article whose words differ from the E-Library copy.
#   amendment:  the copy is as enacted; our text carries an amending law.
#   eo227:      our text holds EO 227's words; the copy prints them beside EO 209's.
#   correction: our text carries a fix from data/family/corrections.json; the copy repeats the slip.
#   edition:    the copy misprints or restyles; our text follows EO 227's own page.
DIFFERENCES = {
    "26": "edition",  # "36, 37 and 38" as EO 227 prints, copy "3637"
    "36": "eo227",  # EO 227 drops the ten-year paragraph; the copy keeps it beside its note
    "73": "amendment",  # RA 10572
    "111": "amendment",  # RA 10572
    "172": "correction",  # "proved", copy "roved"
    "176": "amendment",  # RA 9255
    "177": "amendment",  # RA 9858
    "234": "amendment",  # RA 6809
    "235": "repealed",  # RA 6809
    "236": "amendment",  # RA 6809
    "237": "repealed",  # RA 6809
}

# The laws' own pages, each paragraph of a replaced article must be on them.
LAW_PAGES = {"ra6809": "ra6809", "ra8533": "ra8533", "ra9255": "ra9255", "ra9858": "ra9858", "ra10572": "ra10572"}


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def flat(text):
    return " ".join(text.replace("“", '"').replace("”", '"').split())


@pytest.fixture(scope="module")
def laws():
    return replay.amendments("family")


@pytest.fixture(scope="module")
def versions():
    return replay.replay("family")


def test_one_edit_file_per_law(laws):
    files = sorted(p.stem for p in (FAMILY / "edits").rglob("*.json"))
    assert files == sorted(law["id"] for law in laws)


def test_edits_follow_the_contract(laws):
    for law in laws:
        data = load_json(replay.edit_file("family", law["id"]))
        assert set(data) == {"law", "edits"}
        assert data["law"] == law["id"]
        for edit in data["edits"]:
            assert edit["op"] in ("replace", "repeal")
            keys = {"op", "article", "note"} | ({"text"} if edit["op"] == "replace" else set())
            assert {"op", "article"} <= set(edit) <= keys, edit
            if edit["op"] == "replace":
                assert unicodedata.is_normalized("NFC", edit["text"])
                assert "\r" not in edit["text"] and "\t" not in edit["text"]


def test_one_version_per_date(laws, versions):
    dates = [v["date"] for v in versions]
    assert dates == ["1988-08-03"] + sorted({law["effective"] for law in laws})
    assert dates[-1] == LATEST


def test_replaced_text_is_printed_in_the_law(versions):
    """Each paragraph of a replaced article is on the amending law's page, or kept from the 1988 text.

    RA 6809 Art. 236, RA 9255 Art. 176 and RA 9858 Art. 177 are whole quoted articles, so no paragraph is kept.
    """
    base = {a["id"]: a["text"] for a in versions[0]["articles"]}
    for law_id in LAW_PAGES:
        page = flat(survey.page_text(SOURCES / f"{law_id}.html")).replace('" ', " ")
        page = page.replace('"', "")
        for edit in load_json(FAMILY / "edits" / f"{law_id}.json")["edits"]:
            if edit["op"] != "replace":
                continue
            for para in edit["text"].split("\n"):
                assert flat(para) in page or para in base[edit["article"]].split("\n"), (law_id, para[:60])


def test_repeals_are_named_in_ra6809(versions):
    page = flat(survey.page_text(SOURCES / "ra6809.html"))
    assert "Articles 235 and 237 of the same Code are hereby repealed" in page
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert [k for k, v in latest.items() if v is None] == ["235", "237"]


def test_ra8533_and_ra9858_text(versions):
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert latest["39"] == "The action or defense for the declaration of absolute nullity of a marriage shall not prescribe."
    assert latest["177"].startswith("Children conceived and born outside of wedlock")
    assert latest["178"] == {a["id"]: a["text"] for a in versions[0]["articles"]}["178"]  # RA 9858 does not edit Art. 178


def test_only_listed_articles_change(laws, versions):
    changed = {c["article"] for law in laws for c in law["changes"]}
    base = {a["id"]: a["text"] for a in versions[0]["articles"]}
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert {k for k in base if base[k] != latest[k]} == changed


def compare():
    """Article id -> (cause, hunks) for every article that differs from the E-Library copy."""
    copy = {a["id"]: a["text"] for a in parse_family.parse((SOURCES / "sc-elibrary-eo209.html").read_bytes())[0]}
    latest = load_json(FAMILY / "versions" / f"{LATEST}.json")["articles"]
    out = {}
    for art in latest:
        ours = art["text"]
        if ours is None:
            out[art["id"]] = ("repealed", [])
            continue
        a, b = words(ours), words(copy[art["id"]])
        if a == b:
            continue
        matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
        hunks = [
            (" ".join(a[i1:i2]), " ".join(b[j1:j2])) for op, i1, i2, j1, j2 in matcher.get_opcodes() if op != "equal"
        ]
        out[art["id"]] = (DIFFERENCES.get(art["id"], "unlisted"), hunks)
    return out


def test_every_difference_from_the_copy_has_a_cause():
    found = compare()
    assert {k: v for k, v in found.items() if v[0] == "unlisted"} == {}
    assert {k: v[0] for k, v in found.items()} == DIFFERENCES


def test_difference_counts():
    causes = [v[0] for v in compare().values()]
    assert {c: causes.count(c) for c in set(causes)} == {
        "repealed": 2,
        "amendment": 6,
        "eo227": 1,
        "correction": 1,
        "edition": 1,
    }


def test_art36_difference_is_the_dropped_paragraph():
    hunks = compare()["36"][1]
    assert len(hunks) == 1 and hunks[0][0] == "" and hunks[0][1].startswith("the action for declaration of nullity")


def dump_at(day):
    result = subprocess.run(
        ["lake", "exe", "dump", "family", "--at", day], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_lean_text_equals_every_version_file(versions):
    """`lake exe dump family --at <date>` prints each data/family/versions file, keys sorted."""
    subprocess.run(["lake", "build", "dump"], cwd=ROOT, check=True, capture_output=True)
    for version in versions:
        data = load_json(FAMILY / "versions" / f"{version['date']}.json")
        assert dump_at(version["date"]) == json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
