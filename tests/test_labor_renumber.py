"""labor-renumber: data/labor/renumbering.json, the advisory's old-to-new map of the Labor Code.

The map is checked against the saved advisory, against today's ids, and against the numbers
printed by the post-2015 laws (RA 10151, RA 10361, RA 10741, RA 10757, RA 10789, RA 11360).
"""

import hashlib
import html
import importlib.util
import json
import re

import pytest

from conftest import DATA, ROOT

LABOR = DATA / "labor"
SOURCES = LABOR / "sources"
MAP = json.loads((LABOR / "renumbering.json").read_text(encoding="utf-8"))
PAIRS = MAP["pairs"]
NEW_OF = {p["old"]: p["new"] for p in PAIRS}
OLD_OF = {p["new"]: p["old"] for p in PAIRS}
VERSION = json.loads((LABOR / "versions" / "2019-10-01.json").read_text(encoding="utf-8"))["articles"]
BY_ID = {a["id"]: a for a in VERSION}
LIVE = [a["id"] for a in VERSION if a["text"]]


def page_text(name: str) -> str:
    raw = (SOURCES / f"{name}.html").read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"<(script|style)[\s\S]*?</\1>", "", raw)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def load_generator():
    spec = importlib.util.spec_from_file_location("gen_labor_renumbering", ROOT / "tools" / "gen_labor_renumbering.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def key(id_: str):
    m = re.fullmatch(r"(\d+)(?:-([A-Za-z]))?", id_)
    return int(m.group(1)), (ord(m.group(2).upper()) - 64 if m.group(2) else 0)


def test_source_copy_is_saved_and_hashed():
    src = MAP["source"]
    path = ROOT / src["copy"]
    assert path.is_file()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == src["sha256"]
    sums = (SOURCES / "SHA256SUMS").read_text(encoding="utf-8")
    assert f"{digest}  {path.name}" in sums


def test_advisory_names_itself():
    text = page_text("legaldex-advisory1-2015")
    assert "DEPARTMENT ADVISORY NO. 001-15" in text
    assert "RENUMBERING OF THE LABOR CODE OF THE PHILIPPINES, AS AMENDED" in text
    assert "Pursuant to Article 5 of P.D. 442" in text


def test_json_and_lean_are_what_the_generator_writes():
    gen = load_generator()
    assert json.loads(json.dumps(gen.build_json())) == MAP
    assert gen.render_lean(MAP) == (ROOT / "PhLaw" / "Renumbering" / "Labor.lean").read_text(encoding="utf-8")


def test_map_is_one_to_one_and_rises():
    for field in ("old", "new"):
        keys = [key(p[field]) for p in PAIRS]
        assert keys == sorted(set(keys)), field


def test_new_numbers_run_without_gap():
    plain = [int(p["new"]) for p in PAIRS if p["new"].isdigit()]
    assert plain == list(range(1, 318))
    assert [p["new"] for p in PAIRS if not p["new"].isdigit()] == ["302-A"]
    assert len(PAIRS) == 318


def test_old_ids_are_todays_articles():
    old = [p["old"] for p in PAIRS]
    assert set(LIVE) <= set(old)
    extra = [o for o in old if o not in LIVE]
    # The advisory still lists the household articles that RA 10361 repealed.
    assert extra == [str(n) for n in range(141, 153)]
    for o in extra:
        assert o in BY_ID and not BY_ID[o]["text"]
    assert len(LIVE) == 306 and len(PAIRS) == 306 + 12


def test_every_row_has_a_known_source():
    by = {p["by"] for p in PAIRS}
    assert by == {"advisory", "ra10151", "ra10789"}
    assert [p["old"] for p in PAIRS if p["by"] == "ra10151"] == [f"155-{c}" for c in "ABCDEFGH"]
    assert [p["new"] for p in PAIRS if p["by"] == "ra10151"] == [str(n) for n in range(154, 162)]
    assert [(p["old"], p["new"]) for p in PAIRS if p["by"] == "ra10789"] == [("287-A", "302-A")]


def test_ra10151_repeals_130_and_131_and_moves_the_rest_down_by_two():
    assert "130" not in NEW_OF and "131" not in NEW_OF
    for n in range(132, 155 + 1):
        assert NEW_OF[str(n)] == str(n - 2)
    # Book III up to Art. 129 is unchanged.
    for n in range(1, 130):
        if str(n) in NEW_OF and str(n) in BY_ID:
            assert NEW_OF[str(n)] == str(n)


def test_ra10151_night_chapter_prints_154_to_161():
    text = page_text("ra10151")
    for new, old in zip(range(154, 162), [f"155-{c}" for c in "ABCDEFGH"]):
        m = re.search(r"Article %d\. ([A-Za-z ]+?)\. " % new, text)
        assert m, new
        assert NEW_OF[old] == str(new)
        assert BY_ID[old]["heading"].rstrip(".").lower() == m.group(1).lower()


def test_ra10151_section_3_renumbers_the_following_articles():
    text = page_text("ra10151")
    assert "The subsequent articles in Book" in text and "renumbered accordingly" in text


def test_ra10361_prints_chapter_as_renumbered_by_ra10151():
    assert "as amended and renumbered by Republic Act No. 10151" in page_text("ra10361")
    for n in range(141, 153):
        assert NEW_OF[str(n)] == str(n - 2)


def test_ra10741_names_the_nlrc_renumbering():
    text = page_text("ra10741")
    assert re.search(r"Articles 213 and 215 .{0,200}renumbered as Articles 220 and 222, respectively", text)
    assert "Department Advisory Order No. 01, Series of 2015" in text
    assert NEW_OF["213"] == "220" and NEW_OF["215"] == "222"
    assert BY_ID["213"]["heading"].startswith("National Labor Relations Commission")
    assert BY_ID["215"]["heading"].startswith("Appointment")


def test_ra10757_prints_302_for_retirement():
    text = page_text("ra10757")
    assert "Article 302. Retirement." in text
    assert NEW_OF["287"] == "302" and BY_ID["287"]["heading"] == "Retirement."
    assert "Article 302 of this Code" in BY_ID["287"]["text"]


def test_ra10789_prints_302a_for_racehorse_jockeys():
    text = page_text("ra10789")
    assert "Art. 302-A. Retirement Age of Racehorse Jockeys." in text
    assert NEW_OF["287-A"] == "302-A"
    assert BY_ID["287-A"]["heading"] == "Retirement Age of Racehorse Jockeys."


def test_ra11360_art96_is_the_same_in_both_numberings():
    assert "Art. 96. Service Charges." in page_text("ra11360")
    assert NEW_OF["96"] == "96" and BY_ID["96"]["heading"] == "Service Charges."


def test_laws_before_2015_print_the_old_numbers():
    # RA 9481 and RA 6715 print old numbers: the ids they use are the keys of the map.
    for law, ids in (("ra9481", ["234-A", "238-A", "239-A", "242-A", "245-A", "258-A"]), ("ra6715", ["253-A", "262-A", "262-B"])):
        for i in ids:
            assert i in NEW_OF
    assert "Art. 234-A" in page_text("ra9481") or "ART. 234-A" in page_text("ra9481").upper()


def test_findings_numbers_are_in_the_map():
    # The findings of this node read Art. 302 and Art. 284 in the two numberings.
    assert OLD_OF["302"] == "287" and NEW_OF["302"] == "317" and NEW_OF["288"] == "303"
    assert NEW_OF["284"] == "299" and OLD_OF["284"] == "269"


def test_findings_file():
    data = json.loads((DATA / "findings" / "labor-renumber.json").read_text(encoding="utf-8"))
    assert {f["id"] for f in data["findings"]} == {
        "labor-renumber-map",
        "labor-renumber-art302-retirement",
        "labor-renumber-art237-ref284",
    }
    lean = (ROOT / "PhLaw" / "Findings" / "LaborRenumber.lean").read_text(encoding="utf-8")
    for f in data["findings"]:
        for name in f["names"]:
            assert re.search(r"^(theorem|cite) %s\b" % re.escape(name.rsplit(".", 1)[1]), lean + "\n" + (ROOT / "PhLaw/Renumbering/Labor.lean").read_text(encoding="utf-8"), re.M)
