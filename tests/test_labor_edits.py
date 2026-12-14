"""Node `labor-edits-a`: the Labor Code edits of the 19 laws effective from 1975-01-01 to 1986-01-26
(PD 626 to PD 2018), their replay on the 1974 base, the Lean read-back and the amendment list fixes.

The laws from EO 47 (1986-10-13) on are `labor-edits-b`. `amendments.json` lists them already, but they
have no edit files yet, so the replay here runs on the first 19 laws (`replay_laws`).
"""

import json
import re
import subprocess
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_labor  # noqa: E402
import replay  # noqa: E402

LABOR = DATA / "labor"
SOURCES = LABOR / "sources"
LAST = "1986-01-26"
FIRST_OF_B = "1986-10-13"

# Ids that are repealed by the end of this period, with the law that repeals them.
REPEALED_BY = {
    "pd626": ["167-a", "167-b", "168-a", "168-b", "175-a", "187-a", "187-b", "187-c", "187-d", "187-e", "189-a"]
    + ["190-a", "190-b", "190-c", "190-d", "194-a", "194-b", "194-c", "194-d", "194-e", "194-f", "194-g"]
    + ["205-a", "205-b"]
    + [f"208-{c}" for c in "abcdefghijk"]
    + [f"209-{c}" for c in "abcdefghijklmnopqrstuvwx"],
    "pd850": ["19-a", "19-b", "23-a", "35-a", "87-a", "91-a", "209-y", "223-a", "259-b"],
    "bp70": ["249-a"],
    "bp130": ["220", "228"],
}
# 1974 ids with a lower-case suffix that nothing removes in this period (leads for labor-refs).
LEGACY_LEFT = ["124-a", "237-a", "259-a"]


def flat(text):
    return " ".join(
        text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'").split()
    )


def words(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.replace("\xac", "").lower()))


def page_words(name):
    raw = (SOURCES / f"{name}.html").read_bytes()
    try:
        page = raw.decode("utf-8")
    except UnicodeDecodeError:
        page = raw.decode("cp1252", "replace")
    walker = parse_labor.Walker()
    walker.feed(page)
    walker.flush()
    return words(flat(" ".join(parse_labor.plain(t) for t, _ in walker.lines)))


@pytest.fixture(scope="module")
def laws():
    return [law for law in replay.amendments("labor") if law["effective"] < FIRST_OF_B]


@pytest.fixture(scope="module")
def versions(laws):
    base = load_json(LABOR / "versions" / "1974-11-01.json")
    return replay.replay_laws(base, laws, lambda law_id: load_json(replay.edit_file("labor", law_id)))


def edit_data(law_id):
    return load_json(replay.edit_file("labor", law_id))


def test_nineteen_laws_one_edit_file_each(laws):
    assert [law["id"] for law in laws][0] == "pd626" and len(laws) == 19
    assert laws[-1]["id"] == "pd2018" and laws[-1]["effective"] == LAST
    on_disk = sorted(p.stem for p in (LABOR / "edits").rglob("*.json"))
    assert on_disk == sorted(law["id"] for law in laws)
    assert "pd570a" not in [law["id"] for law in replay.amendments("labor")]


def test_edits_follow_the_contract(laws):
    for law in laws:
        data = edit_data(law["id"])
        assert set(data) <= {"law", "edits", "corrections"} and data["law"] == law["id"]
        for edit in data["edits"]:
            assert edit["op"] in ("replace", "insert", "repeal")
            keys = {"op", "article", "note"}
            if edit["op"] == "replace":
                keys |= {"text", "heading"}
            if edit["op"] == "insert":
                keys |= {"text", "heading", "after"}
            assert {"op", "article"} <= set(edit) <= keys, (law["id"], edit)
            if edit["op"] != "repeal":
                assert unicodedata.is_normalized("NFC", edit["text"])
                assert "\r" not in edit["text"] and "\t" not in edit["text"]
                assert edit["text"].strip() == edit["text"] and "\n\n" not in edit["text"]
        for fix in data.get("corrections", []):
            assert {"article", "from", "to"} <= set(fix) <= {"article", "from", "to", "source", "field"}


def test_one_version_per_date(laws, versions):
    dates = [v["date"] for v in versions]
    assert dates == ["1974-11-01"] + sorted({law["effective"] for law in laws})
    assert dates[-1] == LAST and len(dates) == 16


def test_committed_versions_equal_replay(versions):
    for version in versions[1:]:
        path = LABOR / "versions" / f"{version['date']}.json"
        assert path.read_text(encoding="utf-8") == replay.dumps(version)


def test_every_listed_change_is_edited(laws):
    kinds = {"amend": "replace", "restore": "replace", "insert": "insert", "repeal": "repeal"}
    for law in laws:
        edits = edit_data(law["id"])["edits"]
        listed = sorted((c["article"], kinds[c["action"]]) for c in law["changes"])
        assert sorted((e["article"], e["op"]) for e in edits) == listed, law["id"]


def test_replaced_text_is_printed_in_the_law(laws, versions):
    """Each paragraph of an edit is on the law's page, or kept from the text before the law.

    A label `(a)` the page leaves out, and the OCR fixes in `corrections`, are allowed for.
    """
    by_date = {v["date"]: {a["id"]: a for a in v["articles"]} for v in versions}
    dates = [v["date"] for v in versions]
    for law in laws:
        data = edit_data(law["id"])
        page = page_words(law["id"])
        for fix in data.get("corrections", []):
            if "source" in fix:
                page += " " + page_words(fix["source"])
        before = by_date[dates[dates.index(law["effective"]) - 1]]
        for edit in data["edits"]:
            if edit["op"] == "repeal":
                continue
            kept = (before.get(edit["article"]) or {}).get("text") or ""
            kept_words = [words(p) for p in kept.split("\n")]
            for para in edit["text"].split("\n"):
                forms = [para] + [para.replace(f["to"], f["from"]) for f in data.get("corrections", []) if f["to"]]
                ok = w = None
                for text in forms:
                    w = words(text)
                    unlabelled = re.sub(r"^[a-z]{1,2} (?=\S)", "", w) if re.match(r"^\([a-z]{1,2}\)", text) else w
                    ok = ok or w in page or unlabelled in page or w in kept_words
                assert ok, (law["id"], edit["article"], para[:70])
            assert edit["text"].count('"') % 2 == 0, (law["id"], edit["article"])


def test_repeals_are_the_listed_ones(laws, versions):
    for law_id, ids in REPEALED_BY.items():
        got = [e["article"] for e in edit_data(law_id)["edits"] if e["op"] == "repeal"]
        assert got == ids or sorted(got) == sorted(ids), law_id
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    nulls = sorted(k for k, v in latest.items() if v is None)
    assert nulls == sorted(i for ids in REPEALED_BY.values() for i in ids)


def test_legacy_ids_left_are_listed(versions):
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    left = [k for k, v in latest.items() if v is not None and re.search(r"-[a-z]+$", k)]
    assert left == LEGACY_LEFT


def test_the_five_ids_the_base_holds_under_another_id(versions):
    """21 (35-a), 22 (33), 94 (209-y), 172 (167-b), 247 (249-a): the new id carries the text."""
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert latest["35-a"] is None and latest["21"].startswith("To provide ample protection to Filipino workers abroad")
    assert latest["209-y"] is None and latest["94"].startswith("(a) Every worker shall be paid his regular daily wage")
    assert latest["167-b"] is None and latest["172"].startswith("The State Insurance Fund shall be liable")
    assert latest["249-a"] is None and latest["247"].startswith("Unfair labor practices violate")
    assert latest["22"].startswith("It shall be mandatory for all Filipino workers abroad to remit")
    assert latest["33"].startswith("Whenever the public interest so requires")


def test_same_day_laws_touch_different_articles(laws):
    by_day = {}
    for law in laws:
        by_day.setdefault(law["effective"], []).append(law["id"])
    same = {day: ids for day, ids in by_day.items() if len(ids) > 1}
    assert same == {
        "1978-05-01": ["pd1367", "pd1368"],
        "1980-05-01": ["bp70", "pd1691", "pd1692", "pd1693"],
    }
    for ids in same.values():
        touched = [{e["article"] for e in edit_data(i)["edits"]} for i in ids]
        for k, a in enumerate(touched):
            for b in touched[k + 1 :]:
                assert not (a & b)
    # replay orders same-day laws by id: pd1367 before pd1368, bp70 before pd1691 before pd1692 before pd1693
    assert [law["id"] for law in replay.law_order(laws) if law["effective"] == "1980-05-01"] == same["1980-05-01"]


def test_only_listed_articles_change(laws, versions):
    touched = {e["article"] for law in laws for e in edit_data(law["id"])["edits"]}
    base = {a["id"]: a["text"] for a in versions[0]["articles"]}
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert {k for k in latest if base.get(k) != latest[k]} <= touched
    assert set(base) <= set(latest)


def test_text_notes(versions):
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert "212" in latest and "(o)" not in latest["212"].split("(n)")[0]
    assert latest["212"].count("\n(o) \"Strike-breaker\"") == 1 and latest["212"].count("\n(p) ") == 1
    assert latest["264"].count("1avvphi1") == 0 and latest["264"].startswith("(a) No labor organization")
    assert latest["272"].startswith("(a) Any person violating any of the provisions of Article 265 of this Code shall be punished")
    assert latest["194"].split("\n")[2].startswith("(c) The monthly income benefit provided herein")


def test_amendments_list_after_the_fixes(laws):
    changes = {law["id"]: law["changes"] for law in laws}
    assert "28" not in [c["article"] for c in changes["pd1412"]]
    assert "265" not in [c["article"] for c in changes["bp130"]] and "272" not in [c["article"] for c in changes["bp130"]]
    assert {"article": "272", "action": "insert"} in changes["bp227"]
    base_ids = {a["id"] for a in load_json(LABOR / "versions" / "1974-11-01.json")["articles"]}
    state = set(base_ids)
    for law in laws:
        for c in changes[law["id"]]:
            if c["action"] == "insert":
                assert c["article"] not in state, (law["id"], c)
                state.add(c["article"])
            else:
                assert c["article"] in state, (law["id"], c)


def test_lean_text_equals_every_version_file(versions):
    """`lake exe dump labor --at <date>` prints the text of each data/labor/versions file.

    The dump lists articles in module order (Book01 first, Preliminary last), not in the order of the
    code, so articles are compared by id.
    """
    subprocess.run(["lake", "build", "dump"], cwd=ROOT, check=True, capture_output=True)
    for version in versions[1:]:
        data = load_json(LABOR / "versions" / f"{version['date']}.json")
        result = subprocess.run(
            ["lake", "exe", "dump", "labor", "--at", version["date"]], cwd=ROOT, capture_output=True, text=True
        )
        assert result.returncode == 0, result.stderr
        dumped = json.loads(result.stdout)
        assert dumped["date"] == version["date"]
        assert {a["id"]: a for a in dumped["articles"]} == {a["id"]: a for a in data["articles"]}
        assert len(dumped["articles"]) == len(data["articles"])
