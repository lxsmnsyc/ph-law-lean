"""Contract tests for data/dates-check.json (node `dates-check`).

Every effective date of ours is compared with lexifina's in-force date in
data/lexifina/laws.csv. A date that differs, or has no row, must be explained in
data/dates-check.json. A stale or unneeded explanation fails too.
"""

import hashlib
import re
import sys

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import dates_check  # noqa: E402

REPORT = DATA / "dates-check.json"
KINDS = {"ours-wrong", "theirs-wrong", "reading", "unsettled", "missing"}
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


@pytest.fixture(scope="module")
def report():
    return load_json(REPORT)


@pytest.fixture(scope="module")
def entries():
    return {(e["instrument"], e["law"]): e for e in dates_check.compare()}


def test_source_hash_and_commit():
    text = (DATA / "lexifina" / "SOURCE.md").read_text(encoding="utf-8")
    digest = hashlib.sha256((DATA / "lexifina" / "laws.csv").read_bytes()).hexdigest()
    assert digest in text
    assert load_json(REPORT)["source"]["commit"] in text


def test_kinds_are_known(report):
    assert set(report["kinds"]) == KINDS
    for item in report["differences"]:
        assert item["kind"] in KINDS - {"ours-wrong"}, item["law"]
    for item in report["fixed"]:
        assert item["kind"] == "ours-wrong"


def test_every_difference_is_explained_once(report, entries):
    explained = {}
    for item in report["differences"]:
        key = (item["instrument"], item["law"])
        assert key not in explained, f"{key} explained twice"
        explained[key] = item
    unexplained = [k for k, e in entries.items() if e["status"] != "match" and k not in explained]
    assert not unexplained, f"unexplained differences: {unexplained}"
    stale = [k for k in explained if k not in entries or entries[k]["status"] == "match"]
    assert not stale, f"explanations for dates that now match: {stale}"


def test_explanations_follow_the_data(report, entries):
    for item in report["differences"]:
        entry = entries[(item["instrument"], item["law"])]
        assert item["ours"] == entry["ours"], f"{item['law']}: our date moved"
        assert item["theirs"] == ";".join(entry["theirs"]), f"{item['law']}: lexifina's date moved"
        assert entry["status"] == ("missing" if item["kind"] == "missing" else "differ"), item["law"]
        assert len(item["evidence"]) >= 40, item["law"]
        if item["kind"] != "missing":
            assert item["clause"] and item["publication"] and item["url"], item["law"]
        if item["kind"] == "reading":
            assert item["ours_reading"] and item["theirs_reading"], item["law"]
        for field in ("ours", "theirs"):
            assert all(DATE.fullmatch(d) for d in item[field].split(";") if d), item["law"]


def test_fixes_are_in_the_data(report, entries):
    seen = set()
    for item in report["fixed"]:
        key = (item["instrument"], item["law"])
        assert key not in seen, key
        seen.add(key)
        assert entries[key]["ours"] == item["new"], f"{key}: the fixed date is not in the data"
        assert item["old"] != item["new"]
        assert item["evidence"] and item["publication"], key
        if entries[key]["status"] == "match":
            assert item["new"] in item["theirs"].split(";"), key
        else:
            # A fix that still differs must be explained as a reading.
            assert any(d["law"] == item["law"] and d["kind"] == "reading" for d in report["differences"]), key


def test_settled_questions_match(report, entries):
    ids = {c["id"] for c in report["checks"]}
    assert {"family-ra8533", "civil-1950", "rpc-base", "nirc-base"} <= ids
    for check in report["checks"]:
        entry = entries[(check["instrument"], check["law"])]
        assert entry["ours"] == check["date"], check["id"]
        assert entry["status"] == "match", check["id"]
        assert len(check["evidence"]) >= 40


def test_every_date_is_counted(entries):
    expected = sum(1 for _ in DATA.glob("*/instrument.json"))
    for path in DATA.glob("*/amendments.json"):
        expected += len(load_json(path)["laws"])
    assert len(entries) == expected
