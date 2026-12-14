"""Nodes `labor-edits-a` and `labor-edits-b`: the Labor Code edits of the 42 laws from PD 626 (1975-01-01)
to RA 11360 (2019-10-01), their replay on the 1974 base, the Lean read-back and the amendment list fixes.

`labor-edits-a` is the first 19 laws (to PD 2018, 1986-01-26); `labor-edits-b` is EO 47 on. The tests marked
`old_` look at the state after PD 2018 (the end of the first period); the others run on the whole list.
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
LAST_A = "1986-01-26"
LAST = "2019-10-01"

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
# Repeals of labor-edits-b: EO 111 Sec. 5 (federation conditions), RA 6715 (259-a), RA 6727 (124-a), RA 10151, RA 10361.
REPEALED_BY_B = {
    "eo111": ["237-a"],
    "ra6715": ["259-a"],
    "ra6727": ["124-a"],
    "ra10151": ["130", "131"],
    "ra10361": [str(n) for n in range(141, 153)],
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


def page_text_lines(name):
    raw = (SOURCES / f"{name}.html").read_bytes()
    try:
        page = raw.decode("utf-8")
    except UnicodeDecodeError:
        page = raw.decode("cp1252", "replace")
    walker = parse_labor.Walker()
    walker.feed(page)
    walker.flush()
    return [parse_labor.plain(t) for t, _ in walker.lines]


@pytest.fixture(scope="module")
def laws():
    return replay.amendments("labor")


@pytest.fixture(scope="module")
def old_laws(laws):
    return [law for law in laws if law["effective"] <= LAST_A]


@pytest.fixture(scope="module")
def versions(laws):
    base = load_json(LABOR / "versions" / "1974-11-01.json")
    return replay.replay_laws(base, laws, lambda law_id: load_json(replay.edit_file("labor", law_id)))


@pytest.fixture(scope="module")
def old_versions(versions):
    return [v for v in versions if v["date"] <= LAST_A]


def edit_data(law_id):
    return load_json(replay.edit_file("labor", law_id))


def test_forty_two_laws_one_edit_file_each(laws, old_laws):
    assert [law["id"] for law in laws][0] == "pd626" and len(laws) == 45 and len(old_laws) == 22
    assert old_laws[-1]["id"] == "pd2018" and old_laws[-1]["effective"] == LAST_A
    assert laws[-1]["id"] == "ra11360" and laws[-1]["effective"] == LAST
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
    assert dates[-1] == LAST and len(dates) == 41
    for version in versions[1:]:
        assert (LABOR / "versions" / f"{version['date']}.json").is_file()
    assert sorted(p.stem for p in (LABOR / "versions").glob("*.json")) == dates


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
            if law["id"] == "eo126":
                continue  # prints no article text; test_eo126_adds_the_executive_director checks it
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


def test_repeals_are_the_listed_ones(old_laws, old_versions, laws, versions):
    for law_id, ids in {**REPEALED_BY, **REPEALED_BY_B}.items():
        got = [e["article"] for e in edit_data(law_id)["edits"] if e["op"] == "repeal"]
        assert got == ids or sorted(got) == sorted(ids), law_id
    # at the end of the first period the repeals are exactly those of REPEALED_BY
    latest = {a["id"]: a["text"] for a in old_versions[-1]["articles"]}
    nulls = sorted(k for k, v in latest.items() if v is None)
    assert nulls == sorted(i for ids in REPEALED_BY.values() for i in ids)


def test_legacy_ids_left_are_listed(old_versions, versions):
    latest = {a["id"]: a["text"] for a in old_versions[-1]["articles"]}
    left = [k for k, v in latest.items() if v is not None and re.search(r"-[a-z]+$", k)]
    assert left == LEGACY_LEFT
    # labor-edits-b takes the three over: EO 111 (237-a), RA 6715 (259-a), RA 6727 (124-a)
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert not [k for k, v in latest.items() if v is not None and re.search(r"-[a-z]+$", k)]


def test_the_five_ids_the_base_holds_under_another_id(old_versions):
    versions = old_versions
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
        "1975-12-16": ["pd849", "pd850"],
        "1978-05-01": ["pd1367", "pd1368"],
        "1980-05-01": ["bp70", "pd1691", "pd1692", "pd1693"],
    }
    for ids in same.values():
        touched = [{e["article"] for e in edit_data(i)["edits"]} for i in ids]
        for k, a in enumerate(touched):
            for b in touched[k + 1 :]:
                assert not (a & b)
    # replay orders same-day laws by id: pd849 before pd850 (270 and 272 against Books I to V), pd1367 before pd1368, bp70 before pd1691 before pd1692 before pd1693
    assert [law["id"] for law in replay.law_order(laws) if law["effective"] == "1980-05-01"] == same["1980-05-01"]


def test_only_listed_articles_change(laws, versions):
    touched = {e["article"] for law in laws for e in edit_data(law["id"])["edits"]}
    base = {a["id"]: a["text"] for a in versions[0]["articles"]}
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert {k for k in latest if base.get(k) != latest[k]} <= touched
    assert set(base) <= set(latest)


def test_text_notes(old_versions):
    latest = {a["id"]: a["text"] for a in old_versions[-1]["articles"]}
    assert "212" in latest and "(o)" not in latest["212"].split("(n)")[0]
    assert latest["212"].count("\n(o) \"Strike-breaker\"") == 1 and latest["212"].count("\n(p) ") == 1
    assert latest["264"].count("1avvphi1") == 0 and latest["264"].startswith("(a) No labor organization")
    assert latest["272"].startswith("(a) Any person violating any of the provisions of Article 265 of this Code shall be punished")
    assert latest["194"].split("\n")[2].startswith("(c) The monthly income benefit provided herein")


def test_amendments_list_after_the_fixes(laws):
    changes = {law["id"]: law["changes"] for law in laws}
    assert "28" not in [c["article"] for c in changes["pd1412"]]
    # PD 823 creates 272; BP 130 repeals its paragraph (b) (an amend) and BP 227 prints it whole; nothing lists 265 (improved offer balloting) before BP 130
    assert "265" not in [c["article"] for c in changes["bp130"]]
    assert {"article": "272", "action": "amend"} in changes["bp130"]
    assert {"article": "272", "action": "amend"} in changes["bp227"]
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


def test_eo126_adds_the_executive_director(versions):
    """EO 126 Sec. 19(c) prints no article text: Art. 176 (a) takes one more ex-officio member."""
    data = edit_data("eo126")
    assert [(e["op"], e["article"]) for e in data["edits"]] == [("replace", "176")]
    by_date = {v["date"]: {a["id"]: a for a in v["articles"]} for v in versions}
    before, after = by_date["1986-10-13"]["176"]["text"], by_date["1987-03-30"]["176"]["text"]
    assert "four ex-officio members" in before and "five ex-officio members" in after
    assert after.replace("five ex-officio members", "four ex-officio members").replace(
        ", the Executive Director of the ECC;", ";"
    ) == before
    assert "Executive Director of the ECC as an ex-oficio member" in flat(" ".join(page_text_lines("eo126")))


def test_pd823_creates_266_to_272(versions):
    """PD 823 Secs. 4 to 9, 11 and 12 are Arts. 266 to 272; PD 835 and PD 849 amend Secs. 8 and 11; BP 130 repeals paragraph (b) of 272."""
    by_date = {v["date"]: {a["id"]: a for a in v["articles"]} for v in versions}
    before, after = by_date["1975-01-21"], by_date["1975-11-03"]
    for art_id in ("266", "267", "268", "269", "270", "271", "272"):
        assert art_id not in before and after[art_id]["text"], art_id
    assert after["266"]["heading"] == "Requirement for arrest and detention."
    deport = "immediate and summary deportation by the Commission on Immigration and Deportation"
    assert after["272"]["text"].startswith("Any person violating this Decree shall forthwith be arrested") and after["272"]["text"].endswith("President of the Philippines.")
    assert deport in after["272"]["text"]
    order = [a["id"] for a in next(v for v in versions if v["date"] == "1975-11-03")["articles"]]
    assert order[order.index("260") + 1 : order.index("260") + 8] == ["266", "267", "268", "269", "270", "271", "272"]
    # PD 835 (1975-11-27): Filipino agents; Sec. 11 penalties. PD 849 (1975-12-16): agents go, trade union activities defined, penalties again
    assert "No Filipino individual, organization or entity may act as agent" in by_date["1975-11-27"]["270"]["text"]
    assert "No Filipino" not in by_date["1975-12-16"]["270"]["text"] and '"Trade union activities" shall mean:' in by_date["1975-12-16"]["270"]["text"]
    assert "General Order No. 2-A" in by_date["1975-12-16"]["272"]["text"] and deport in by_date["1975-12-16"]["272"]["text"]
    assert "rectification of the violation" in by_date["1975-11-27"]["272"]["text"]
    # BP 130 drops the deportation paragraph only; BP 227 prints the article whole
    assert deport in by_date["1980-05-01"]["272"]["text"] and deport not in by_date["1981-08-21"]["272"]["text"]
    assert by_date["1981-08-21"]["272"]["text"].startswith("Violation of any provision thereof")
    assert by_date["1982-06-01"]["272"]["text"].startswith("(a) Any person violating") and deport not in by_date["1982-06-01"]["272"]["text"].split("(b)")[0]
    assert [e["op"] for e in edit_data("ra6715")["edits"] if e["article"] == "269"] == ["replace"]
    assert [e["op"] for e in edit_data("bp227")["edits"] if e["article"] == "272"] == ["replace"]
    assert [e["op"] for e in edit_data("bp130")["edits"] if e["article"] == "272"] == ["replace"]


def test_new_ids_and_moves_of_labor_edits_b(versions):
    latest = {a["id"]: a for a in versions[-1]["articles"]}
    # RA 10151: 155-A to 155-H follow 155, in order; 130 and 131 repealed
    order = [a["id"] for a in versions[-1]["articles"]]
    assert order[order.index("155") : order.index("155") + 9] == ["155"] + [f"155-{c}" for c in "ABCDEFGH"]
    assert latest["130"]["text"] is None and latest["131"]["text"] is None
    # RA 10361: Chapter III of Book Three, Title III
    assert all(latest[str(n)]["text"] is None for n in range(141, 153)) and latest["140"]["text"]
    assert latest["153"]["text"] and latest["153"]["heading"] == "Regulation of Industrial Homework."
    # RA 10396 restores 228 under its new heading
    assert latest["228"]["heading"] == "Mandatory Conciliation and Endorsement of Cases." and latest["228"]["text"]
    # RA 10789: 287-A follows 287 (the page prints 302-A)
    assert order[order.index("287") + 1] == "287-A" and "fifty-five (55) years" in latest["287-A"]["text"]
    # RA 6715: 253-A, 262, 262-A, 262-B, 265 are new (269 is PD 823's); 260 and 261 carry the merged chapter
    for art_id in ("253-A", "262", "262-A", "262-B", "265", "269"):
        assert latest[art_id]["text"], art_id
    assert latest["260"]["heading"] == "Grievance machinery and voluntary arbitration."
    # RA 6727: 122 is new; 99 is regional minimum wages
    assert latest["122"]["text"].startswith("There is hereby created Regional Tripartite Wages")
    assert latest["99"]["heading"] == "Regional Minimum Wages."
    # RA 11360 is the last law
    assert latest["96"]["text"].startswith("All service charges collected by hotels, restaurants")
    # the NLRC articles carry the latest law (RA 10741 for 213 and 215, RA 9347 for 214 and 216)
    assert "twenty-three (23) members" in latest["213"]["text"] and "seventy (70) years" in latest["215"]["text"]
    assert "eighth" in latest["214"]["text"] or "eight" in latest["214"]["text"]


def test_eo111_second_paragraphs_go(versions):
    by_date = {v["date"]: {a["id"]: a for a in v["articles"]} for v in versions}
    for art_id in ("238", "240"):
        before, after = by_date["1986-10-13"][art_id]["text"], by_date["1987-03-03"][art_id]["text"]
        assert before.split("\n")[:1] == after.split("\n") and len(before.split("\n")) == 2
    assert by_date["1987-03-03"]["237-a"]["text"] is None and by_date["1986-10-13"]["237-a"]["text"]
