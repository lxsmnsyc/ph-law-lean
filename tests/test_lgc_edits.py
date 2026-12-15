"""Node `lgc-edits`: the edits of the 12 laws that changed the Local Government Code (RA 7160), their replay on
the 1992 base, the partial text of RA 11535 and the amendment list after reading the laws."""

import datetime
import html
import re
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_lgc  # noqa: E402
import replay  # noqa: E402

LGC = DATA / "lgc"
SOURCES = LGC / "sources"
BASE_DATE = "1992-01-01"
LAST = "2024-07-05"
MARK = re.compile(r"(?:^|\s)x x x(?=$|[\s.,;:)])")

# For each correction: the saved pages that print the corrected words besides the page the law is corrected on.
# A correction needs two other copies of the same sentence: the copy named by `source`, and one of these.
SECOND_COPY = {
    ("ra9244", "to the position and thereafter"): "ra7160",  # Sec. 70(d)(2) of the Code, same sentence
    ("ra9640", "from admission fees."): "ra7160",  # Sec. 140(a), same clause
    ("ra9640", "are divided between"): "ra7160",  # Sec. 140(b), same sentence
    ("ra9640", "recitals, painting and art"): "ra7160",  # Sec. 140(c), same sentence
    ("ra9640", "surcharges, interests and penalties"): "ra7160",  # Sec. 140(d), same sentence
    ("ra11683", "of at least one hundred"): "sc-elibrary-ra9009",  # Sec. 450(i), as RA 9009 prints it
}


def words(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.replace("\xac", "").lower()))


def page_words(name):
    raw = parse_lgc.read_page(SOURCES / f"{name}.html")
    raw = re.sub(r"(?is)<(script|style|cite).*?</\1>", " ", raw).replace("ℒαwρhi৷", "")
    return words(html.unescape(re.sub(r"<[^>]+>", " ", raw)))


@pytest.fixture(scope="module")
def laws():
    return replay.amendments("lgc")


@pytest.fixture(scope="module")
def versions(laws):
    base = load_json(LGC / "versions" / f"{BASE_DATE}.json")
    return replay.replay_laws(base, laws, lambda law_id: load_json(replay.edit_file("lgc", law_id)))


def edit_data(law_id):
    return load_json(replay.edit_file("lgc", law_id))


def by_date(versions):
    """Date -> sections, for every day: the version in force on that day (the base before the first law)."""
    out = {}
    day = datetime.date.fromisoformat(BASE_DATE)
    end = datetime.date.fromisoformat(LAST) + datetime.timedelta(days=1)
    index = {v["date"]: {a["id"]: a for a in v["articles"]} for v in versions}
    current = None
    while day <= end:
        current = index.get(day.isoformat(), current)
        out[day.isoformat()] = current
        day += datetime.timedelta(days=1)
    return out


def test_twelve_laws_one_edit_file_each(laws):
    assert [law["id"] for law in laws][0] == "ra7808" and len(laws) == 12 and laws[-1]["id"] == "ra12001"
    assert "ra11032" not in [law["id"] for law in laws]
    on_disk = sorted(p.stem for p in (LGC / "edits").rglob("*.json"))
    assert on_disk == sorted(law["id"] for law in laws)
    assert [p.stem for p in (LGC / "printed").rglob("*.json")] == ["ra11535"]


def test_edits_follow_the_contract(laws):
    for law in laws:
        data = edit_data(law["id"])
        assert set(data) <= {"law", "edits", "corrections"} and data["law"] == law["id"]
        for edit in data["edits"]:
            assert edit["op"] in ("replace", "repeal")
            assert set(edit) <= {"op", "article", "text", "note"} and "partial" not in edit
            if edit["op"] == "replace":
                assert unicodedata.is_normalized("NFC", edit["text"])
                assert "\r" not in edit["text"] and "\t" not in edit["text"]
                assert edit["text"].strip() == edit["text"] and "\n\n" not in edit["text"]
                assert not MARK.search(edit["text"]), (law["id"], edit["article"])
        for fix in data.get("corrections", []):
            assert set(fix) == {"article", "from", "to", "source"}


def test_every_listed_change_is_edited(laws):
    kinds = {"amend": "replace", "repeal": "repeal"}
    for law in laws:
        edits = edit_data(law["id"])["edits"]
        listed = sorted((c["article"], kinds[c["action"]]) for c in law["changes"])
        assert sorted((e["article"], e["op"]) for e in edits) == listed, law["id"]


def test_one_version_per_date(laws, versions):
    dates = [v["date"] for v in versions]
    assert dates == [BASE_DATE] + sorted({law["effective"] for law in laws})
    assert dates[-1] == LAST and len(dates) == 13
    assert sorted(p.stem for p in (LGC / "versions").glob("*.json")) == dates


def test_committed_versions_equal_replay(versions):
    for version in versions[1:]:
        path = LGC / "versions" / f"{version['date']}.json"
        assert path.read_text(encoding="utf-8") == replay.dumps(version)


def test_replaced_text_is_printed_in_the_law(laws, versions):
    """Each paragraph of an edit is on the law's page, or kept from the text before the law.

    A label the page prints in another form, and the corrections (with their old words put back), are allowed for.
    """
    dated = by_date(versions)
    dates = [v["date"] for v in versions]
    for law in laws:
        data = edit_data(law["id"])
        page = page_words(law["id"])
        before = dated[dates[dates.index(law["effective"]) - 1]]
        for edit in data["edits"]:
            if edit["op"] == "repeal":
                continue
            kept = [words(p) for p in (before[edit["article"]]["text"] or "").split("\n")]
            for para in edit["text"].split("\n"):
                forms = [para]
                for fix in data.get("corrections", []):
                    forms.append(para.replace(fix["to"], fix["from"]))
                found = False
                for form in forms:
                    w = words(form)
                    unlabelled = re.sub(r"^[a-z0-9]{1,3} (?=\S)", "", w) if re.match(r"^\([a-z0-9]{1,3}\)", form) else w
                    found = found or w in page or unlabelled in page or w in kept
                assert found, (law["id"], edit["article"], para[:70])
            assert edit["text"].count('"') % 2 == 0, (law["id"], edit["article"])


def test_corrections_have_two_other_copies():
    seen = 0
    for path in sorted((LGC / "edits").glob("*.json")):
        data = load_json(path)
        page = page_words(data["law"])
        text_of = {e["article"]: e["text"] for e in data["edits"] if "text" in e}
        for fix in data.get("corrections", []):
            seen += 1
            assert page.count(words(fix["from"])) == 1, fix
            assert fix["to"] in text_of[fix["article"]] and fix["from"] not in text_of[fix["article"]]
            assert words(fix["to"]) in page_words(fix["source"]), fix
            assert words(fix["to"]) in page_words(SECOND_COPY[(data["law"], fix["to"])]), fix
    assert seen == len(SECOND_COPY) == 6


def test_slips_without_two_copies_stay_as_printed(versions):
    latest = {a["id"]: a for a in versions[-1]["articles"]}
    dated = by_date(versions)
    assert "not less than one by the PSA" in dated["2022-04-10"]["450"]["text"]
    assert "local government nits" in dated["2004-03-16"]["70"]["text"]
    assert "within three (3) days form the issuance" in dated["2004-03-16"]["70"]["text"]
    assert "a provincial accountant. a provincial engineer" in latest["463"]["text"]
    assert "Al provincial CDO" in latest["463"]["text"]
    assert "preferable a resident" in latest["487"]["text"]


def test_ra11535_partial_text_is_filled_from_the_version_before(versions):
    """The printed file keeps the `x x x` lines; the edit takes each one from the Code's text before the law."""
    printed = load_json(LGC / "printed" / "ra11535.json")
    assert [e["article"] for e in printed["edits"]] == ["443", "454", "463", "487"]
    assert all(e["partial"] and e["op"] == "replace" for e in printed["edits"])
    before, after = by_date(versions)["2021-05-10"], by_date(versions)["2021-05-11"]
    marks = {e["article"]: [l for l in e["text"].split("\n") if MARK.search(l)] for e in printed["edits"]}
    assert marks == {
        "443": ["(b) x x x", "(c) x x x", "(d) x x x", "(e) x x x."],
        "454": ["x x x", "(c) x x x", "(d) x x x", "(e) x x x."],
        "463": ["x x x", "(c) x x x", "(d) x x x", "(e) x x x."],
        "487": ["(5) x x x", "(c) x x x."],
    }
    for p in printed["edits"]:
        art = p["article"]
        plines = [l for l in p["text"].split("\n") if not MARK.search(l)]
        old = before[art]["text"].split("\n")
        new = after[art]["text"].split("\n")
        assert [l for l in new if l in plines] == plines  # every printed line is there, in order
        filled = [l for l in new if l not in plines]
        assert filled and all(l in old for l in filled), art  # every other line is the old text
        assert before[art]["heading"] == after[art]["heading"]
    new = {a: after[a]["text"].split("\n") for a in ("443", "454", "463", "487")}
    old = {a: before[a]["text"].split("\n") for a in ("443", "454", "463", "487")}
    assert new["443"][1:] == old["443"][1:] and new["443"][0] != old["443"][0]
    assert new["454"][2:] == old["454"][2:] and new["463"][2:] == old["463"][2:]
    assert new["454"][1].endswith("a city population officer, and a city environment and natural resources officer.")
    assert "cooperatives officer" not in "\n".join(new["454"][:2]) and "cooperative officer" not in new["463"][1]
    assert new["487"][-2:] == old["487"][-2:] and new["487"][-2].startswith("(5) Recommend to the sanggunian")
    assert new["487"][1].startswith("The position of the cooperatives development officer is mandatory")
    assert "(4) Be in the frontline" in "\n".join(old["487"]) and "Be in the frontline" not in "\n".join(new["487"])


def test_paragraph_only_laws_keep_the_rest_of_the_section(versions):
    dated = by_date(versions)
    # RA 7808: paragraph (a) and the two lines after it; RA 8185: (d) and three lines; RA 8553: (b) and one line
    old, new = dated["1994-09-02"]["532"]["text"].split("\n"), dated["1994-09-03"]["532"]["text"].split("\n")
    assert new[3:] == old[1:] and len(new) == 6 and new[1].startswith("The conduct of")
    old, new = dated["1996-07-04"]["324"]["text"].split("\n"), dated["1996-07-05"]["324"]["text"].split("\n")
    assert new[:4] == old[:4] and len(new) == 8 and new[7].startswith("The local development council")
    old, new = dated["1998-03-06"]["41"]["text"].split("\n"), dated["1998-03-07"]["41"]["text"].split("\n")
    assert new[0] == old[0] and new[-1] == old[-1] and len(new) == 4
    # RA 8553 prints Sec. 41(b) as the base page's amended (b) does not: the 1991 base reads "as may be provided for by law"
    assert "as may be provided for by law" in old[1] and "shall be elected by district as follows:" in new[1]


def test_ra12001_takes_three_definitions_out_of_sec_199(versions):
    dated = by_date(versions)
    old, new = dated["2021-05-11"]["199"]["text"].split("\n"), dated["2024-07-05"]["199"]["text"].split("\n")
    assert [l[:3] for l in old if l not in new] == ["(e)", "(g)", "(o)"]
    assert [l for l in old if l in new] == new and len(new) == len(old) - 3
    for art in ("212", "219"):
        assert dated["2021-05-11"][art]["text"] and dated["2024-07-05"][art]["text"] is None
    assert dated["2021-05-11"]["199"]["heading"] == dated["2024-07-05"]["199"]["heading"]


def test_ra10742_repeals_329_and_423_to_439(versions):
    ids = ["329"] + [str(n) for n in range(423, 440)]
    dated = by_date(versions)
    assert [e["article"] for e in edit_data("ra10742")["edits"]] == ids
    for art in ids:
        assert dated["2009-08-25"][art]["text"] and dated["2016-02-04"][art]["text"] is None, art
    assert dated["2016-02-04"]["532"]["text"]  # Sec. 532 is not named and stays


def test_sec_450_has_three_texts(versions):
    dated = by_date(versions)
    assert "Twenty million pesos" in dated["2001-06-29"]["450"]["text"]
    assert "One hundred million pesos (P100,000,000)" in dated["2001-06-30"]["450"]["text"]
    assert "Four hundred million pesos" in dated["2022-04-10"]["450"]["text"]
    assert dated["2022-04-10"]["450"]["text"].count("\n") == 7 and "certified by the Land Management Bureau" in dated["2022-04-10"]["450"]["text"]


def test_ra11032_is_not_listed_and_its_pages_stay(laws):
    assert "ra11032" not in [law["id"] for law in laws]
    sums = (SOURCES / "SHA256SUMS").read_text()
    for name in ("ra11032", "sc-elibrary-ra11032"):
        assert (SOURCES / f"{name}.html").is_file() and f"  {name}.html" in sums
    assert "Section 152(c) is hereby amended accordingly" in page_text_flat("ra11032")


def page_text_flat(name):
    raw = parse_lgc.read_page(SOURCES / f"{name}.html")
    raw = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)))
    return " ".join(raw.replace("“", '"').replace("”", '"').split())


def test_only_listed_sections_change(laws, versions):
    touched = {e["article"] for law in laws for e in edit_data(law["id"])["edits"]}
    base = {a["id"]: a["text"] for a in versions[0]["articles"]}
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    assert {k for k in latest if base[k] != latest[k]} <= touched and set(base) == set(latest)
    assert len(touched) == 33 and "152" not in touched


def test_amendment_list_follows_the_laws(laws):
    changes = {law["id"]: law["changes"] for law in laws}
    assert changes["ra12001"] == [{"article": "199", "action": "amend"}, {"article": "212", "action": "repeal"}, {"article": "219", "action": "repeal"}]
    sections = [c["article"] for law in laws for c in law["changes"]]
    assert sections.count("450") == 2 and sections.count("424") == 2 and sections.count("428") == 2
