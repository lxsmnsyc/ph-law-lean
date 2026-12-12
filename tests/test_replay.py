"""Replay of the edits into dated versions (node `replay`)."""

import hashlib
import json
import sys

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import compare  # noqa: E402
import replay  # noqa: E402

VERSIONS = DATA / "rpc" / "versions"


@pytest.fixture(scope="module")
def versions():
    return replay.replay("rpc")


def by_id(version):
    return {article["id"]: article for article in version["articles"]}


def test_replay_is_deterministic(versions):
    again = replay.replay("rpc")
    assert [replay.dumps(v) for v in again] == [replay.dumps(v) for v in versions]


def test_committed_versions_equal_replay(versions):
    on_disk = sorted(path.name for path in VERSIONS.glob("*.json"))
    assert on_disk == sorted(f"{v['date']}.json" for v in versions)
    for version in versions:
        path = VERSIONS / f"{version['date']}.json"
        assert path.read_text(encoding="utf-8") == replay.dumps(version), path.name


def test_one_version_per_effective_date(versions):
    laws = load_json(DATA / "rpc" / "amendments.json")["laws"]
    dates = [v["date"] for v in versions]
    assert dates == sorted(set(dates))
    assert dates[1:] == sorted({law["effective"] for law in laws})


def test_every_edit_is_in_its_version(versions):
    """Each edit holds in the version of its date, unless a later law that same day changes the article."""
    laws = replay.law_order(load_json(DATA / "rpc" / "amendments.json")["laws"])
    at = {v["date"]: by_id(v) for v in versions}
    touched_later = {}
    for law in reversed(laws):
        edits = load_json(replay.edit_file("rpc", law["id"]))["edits"]
        later = touched_later.setdefault(law["effective"], set())
        for edit in edits:
            if edit["article"] in later:
                continue
            article = at[law["effective"]][edit["article"]]
            if edit["op"] == "repeal":
                assert article["text"] is None, (law["id"], edit["article"])
            else:
                assert article["text"] == edit["text"], (law["id"], edit["article"])
                if "heading" in edit:
                    assert article["heading"] == edit["heading"], (law["id"], edit["article"])
        later |= {edit["article"] for edit in edits}


def test_every_listed_change_is_edited():
    """Each change in amendments.json has an edit of the matching kind, and no edit is unlisted."""
    kinds = {"amend": "replace", "restore": "replace", "insert": "insert", "repeal": "repeal"}
    for law in load_json(DATA / "rpc" / "amendments.json")["laws"]:
        edits = load_json(replay.edit_file("rpc", law["id"]))["edits"]
        listed = sorted((c["article"], kinds[c["action"]]) for c in law["changes"])
        assert sorted((e["article"], e["op"]) for e in edits) == listed, law["id"]


def test_restores_hit_repealed_articles(versions):
    """A replace on a repealed article brings it back. EO 187 repeals 142-A and 142-B in the data."""
    eo187 = by_id(next(v for v in versions if v["date"] == "1987-06-15"))
    assert eo187["142-A"]["text"] is None and eo187["142-B"]["text"] is None
    articles = [{"id": "1", "heading": "H.", "text": None}]
    out = replay.apply_edits(articles, "x", [{"op": "replace", "article": "1", "text": "back"}])
    assert out[0] == {"id": "1", "heading": "H.", "text": "back"}
    assert articles[0]["text"] is None, "apply_edits must not change its input"


def test_headings_carry_forward():
    articles = [{"id": "1", "heading": "Old.", "text": "a"}]
    out = replay.apply_edits(articles, "x", [{"op": "replace", "article": "1", "text": "b"}])
    assert out[0]["heading"] == "Old."
    out = replay.apply_edits(out, "x", [{"op": "replace", "article": "1", "heading": "New.", "text": "c"}])
    assert out[0]["heading"] == "New."


def test_insert_goes_after_its_anchor():
    articles = [{"id": "1", "heading": "", "text": "a"}, {"id": "2", "heading": "", "text": "b"}]
    out = replay.apply_edits(articles, "x", [
        {"op": "insert", "article": "1-A", "after": "1", "heading": "", "text": "c"},
        {"op": "insert", "article": "1-B", "after": "1-A", "heading": "", "text": "d"},
    ])
    assert [a["id"] for a in out] == ["1", "1-A", "1-B", "2"]


@pytest.mark.parametrize("edit", [
    {"op": "replace", "article": "9", "text": "x"},
    {"op": "repeal", "article": "9"},
    {"op": "repeal", "article": "2"},
    {"op": "insert", "article": "1", "after": "1", "heading": "", "text": "x"},
    {"op": "insert", "article": "1-A", "after": "9", "heading": "", "text": "x"},
    {"op": "replace", "article": "1"},
    {"op": "insert", "article": "1-A", "heading": "", "text": "x"},
    {"op": "move", "article": "1"},
])
def test_bad_edits_fail(edit):
    articles = [{"id": "1", "heading": "", "text": "a"}, {"id": "2", "heading": "", "text": None}]
    with pytest.raises(replay.ReplayError):
        replay.apply_edits(articles, "x", [edit])


@pytest.mark.parametrize("effective", ["1931-12-31", "1932-01-01"])
def test_law_on_or_before_base_date_fails(effective):
    base = {"date": "1932-01-01", "articles": [{"id": "1", "heading": "", "text": "a"}]}
    law = {"id": "x", "effective": effective}
    edits = {"law": "x", "edits": [{"op": "replace", "article": "1", "text": "b"}]}
    with pytest.raises(replay.ReplayError):
        replay.replay_laws(base, [law], lambda law_id: edits)


def test_ties_sort_by_law_id():
    laws = [{"id": "ra2", "effective": "2000-01-01"}, {"id": "ra1", "effective": "2000-01-01"}, {"id": "ra0", "effective": "2001-01-01"}]
    assert [law["id"] for law in replay.law_order(laws)] == ["ra1", "ra2", "ra0"]


def test_compare_file_is_current():
    """data/rpc/compare.json equals a fresh run of tools/compare.py, and every difference has a cause."""
    data = compare.build()
    path = DATA / "rpc" / "compare.json"
    assert path.read_text(encoding="utf-8") == json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    for entry in data["differences"]:
        assert entry["cause"] in compare.CAUSES, entry["article"]
        assert entry["note"], entry["article"]


def test_compare_sources_match_hashes():
    folder = DATA / "rpc" / "sources" / "consolidated"
    for name in ["corpusjuris-act3815.html", *(f"{w}.html" for w in compare.WITNESSES)]:
        recorded = (folder / f"{name}.sha256").read_text().split()[0]
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == recorded, name
