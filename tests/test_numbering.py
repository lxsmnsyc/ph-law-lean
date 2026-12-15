"""Numbering proofs (node `numbering-proofs`).

PhLaw/Numbering/<Id>.lean holds, per instrument version (or per series), a
theorem that the unit ids run without a gap or a duplicate. These tests check
that the generated files are current, that every version has a theorem, that a
second implementation of the rule (Python) agrees with the data, that every
exception has a reason, and that the Lean theorems fail on a mutated list.
"""

import re
import subprocess
import sys

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import gen_numbering as gn  # noqa: E402

NUMBERING = ROOT / "PhLaw" / "Numbering"
ALL = list(gn.VERSIONED) + list(gn.SINGLE)


def module(inst: str):
    return NUMBERING / f"{inst[0].upper() + inst[1:]}.lean"


def test_generated_files_are_current():
    assert gn.main(["--check"]) == 0


def test_generator_is_deterministic():
    assert gn.outputs() == gn.outputs()


def test_every_instrument_has_a_module():
    assert set(ALL) == {
        "rpc", "nirc", "civil", "family", "const", "ra9346", "ra9344", "act4103", "labor",
        "ra9165", "ra10175", "bp22", "ra3019", "pd1612", "ra9262", "lgc",
    }
    root = (ROOT / "PhLaw" / "Numbering.lean").read_text(encoding="utf-8")
    for inst in ALL:
        assert module(inst).exists()
        assert f"import PhLaw.Numbering.{inst[0].upper() + inst[1:]}\n" in root


@pytest.mark.parametrize("inst", list(gn.VERSIONED))
def test_one_theorem_per_version(inst):
    text = module(inst).read_text(encoding="utf-8")
    dates = [p.stem for p in sorted((DATA / inst / "versions").glob("*.json"))]
    assert dates
    theorems = re.findall(r"^theorem v(\d{8}) :", text, re.M)
    assert theorems == [d.replace("-", "") for d in dates]
    # Each theorem reads that date's units of the instrument's own article list.
    for d in dates:
        assert f"(date! {d}) PhLaw.{inst}.articles keys" in text


@pytest.mark.parametrize("inst", list(gn.SINGLE))
def test_one_theorem_per_series(inst):
    text = module(inst).read_text(encoding="utf-8")
    names = [name for name, _, _ in gn.series(inst)]
    assert re.findall(r"^theorem (\w+)_ok :", text, re.M) == names
    ids = [a["id"] for a in load_json(DATA / inst / "text.json")["articles"]]
    assert sum(len(i) for _, _, i in gn.series(inst)) == len(ids)


@pytest.mark.parametrize("inst", [i for i in gn.VERSIONED if i not in gn.REPEATS])
def test_data_follows_the_rule_on_every_version(inst):
    first = gn.VERSIONED[inst][1]
    for date, ids in gn.versions(inst):
        defects = [p for p in gn.check_ids(first, ids) if (inst, date, p.split(":")[0]) not in gn.DEFECTS]
        assert not defects, (date, defects)
        assert len(set(ids)) == len(ids)


def lean_breaks(text: str) -> dict[str, list[str]]:
    """The keys each `breaks` theorem of the labor module lists, by date (empty for a `check` theorem)."""
    out = {}
    for m in re.finditer(r"^theorem v(\d{8}) : (breaks|check) .*?(?:= (\[.*\]) := by|= true :=)", text, re.M):
        out[m.group(1)] = re.findall(r"\[(\d+)\]", m.group(3) or "")
    return out


def test_labor_holes_are_the_ones_lean_proves():
    """Each early version of the Labor Code lists exactly the ids that do not follow the one before; later ones list none."""
    text = module("labor").read_text(encoding="utf-8")
    proved = lean_breaks(text)
    versions = gn.versions("labor")
    assert sorted(proved) == [d.replace("-", "") for d, _ in versions]
    for date, ids in versions:
        bad = gn.holes("1", ids, tuple(gn.REPEATS["labor"]))
        assert proved[date.replace("-", "")] == [str(gn.parse_id(b)[0]) for b in bad], date
        gn.explain_holes("labor", date, ids, bad)
        if date >= "1989-06-30":
            assert not bad, date
    # The first version has a hole at 17 and the last has none; the only version break after 1989-03-21 is none.
    assert gn.holes("1", versions[0][1], ("208-A",))[:2] == ["17", "23"]


def test_labor_lower_case_ids_have_no_text_today():
    """The 72 lower-case ids are all repealed on the latest version, and only 208-a repeats a key."""
    latest = load_json(sorted((DATA / "labor" / "versions").glob("*.json"))[-1])["articles"]
    lower = [a for a in latest if a["id"][-1].islower()]
    assert len(lower) == 72
    assert all(not a.get("text") for a in lower)
    ids = [a["id"] for a in latest]
    keys = [tuple(gn.parse_id(i)) for i in ids]
    repeated = {i for k, i in zip(keys, ids) if keys.count(k) > 1}
    assert repeated == {"208-A", "208-a"}
    assert gn.REPEATS["labor"] == ["208-A"]


def test_labor_holes_stop_after_ra6727():
    """RA 6727 inserts id 122 on 1989-06-30: the last hole closes there."""
    by_date = dict(gn.versions("labor"))
    assert "122" not in by_date["1989-06-01"] and "122" in by_date["1989-06-30"]
    assert gn.holes("1", by_date["1989-06-01"], ("208-A",)) == ["123"]


@pytest.mark.parametrize("inst", list(gn.VERSIONED))
def test_every_version_is_in_the_order_of_the_latest(inst):
    """The Lean theorem filters the latest list by date, so each version must be a subsequence of it."""
    all_versions = gn.versions(inst)
    latest = all_versions[-1][1]
    for date, ids in all_versions:
        it = iter(latest)
        assert all(unit in it for unit in ids), date


@pytest.mark.parametrize("inst", list(gn.SINGLE))
def test_data_follows_the_rule_per_series(inst):
    for name, start, ids in gn.series(inst):
        jumps = tuple(gn.JUMPS.get(inst, {}).get(name, []))
        assert gn.check_ids(start, ids, jumps) == [], name


def test_lean_rejects_a_dropped_labor_key(tmp_path):
    """Dropping the key of one Labor Code article from `keys` fails the link and every version that reads it."""
    text = module("labor").read_text(encoding="utf-8")
    _, keys = key_block(text, "keys")
    failed = lean_failures(with_keys(text, "keys", keys[:200] + keys[201:]), tmp_path)
    assert any(n.startswith("keys_ok") for n in failed) and "v20191001" in failed and "v19741101" in failed


def test_python_rule_rejects_mutants():
    ids = ["0", "1", "2", "2-A", "2-B", "3", "4"]
    assert gn.check_ids("0", ids) == []
    for k in range(1, len(ids) - 1):
        # The last suffix of a number ("2-B") cannot be missed: "2-A" then "3" is valid.
        if ids[k] != "2-B":
            assert gn.check_ids("0", ids[:k] + ids[k + 1:]), ("drop", ids[k])
        assert gn.check_ids("0", ids[:k] + [ids[k]] + ids[k:]), ("duplicate", ids[k])
    assert gn.check_ids("0", ["0", "1", "2-B"])
    assert gn.check_ids("0", ["0", "1", "3"])
    assert gn.check_ids("0", ["0", "1", "1-A", "1-A"])
    # Article IX of the Constitution is a jump, and only where it is listed.
    run = ["art8.sec1", "art9A.sec1", "art9B.sec1", "art10.sec1"]
    assert gn.check_ids("art8.sec1", run)
    assert gn.check_ids("art8.sec1", run, ("art9A.sec1",)) == []


def test_exceptions_have_a_reason():
    assert set(gn.EXCEPTIONS) == set(ALL)
    for inst, entries in gn.EXCEPTIONS.items():
        text = module(inst).read_text(encoding="utf-8")
        for name, reason in entries:
            assert reason.strip(), (inst, name)
            assert f'("{name}", "{reason}")' in text
    for inst, date, unit in gn.DEFECTS:
        assert any(n == unit and "data defect, see outcome" in r for n, r in gn.EXCEPTIONS[inst])


def lean_failures(text: str, tmp_path) -> set[str]:
    """Names of the theorems of `text` that Lean rejects."""
    path = tmp_path / "Mutant.lean"
    path.write_text(text, encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(path)], cwd=ROOT, capture_output=True, text=True)
    starts = [(i + 1, m.group(1)) for i, line in enumerate(text.split("\n")) if (m := re.match(r"theorem (\w+)", line))]
    failed = set()
    for m in re.finditer(r"Mutant\.lean:(\d+):\d+: error", run.stdout):
        line = int(m.group(1))
        owner = [name for start, name in starts if start <= line]
        failed.add(owner[-1] if owner else "?")
    assert run.returncode != 0 or not failed
    return failed


def key_block(text: str, name: str):
    """The match of `def <name> : List Key := [ ... ]` and its keys."""
    m = re.search(rf"def {name} : List Key := \[\n(.*?)\n\]", text, re.S)
    assert m, name
    return m, re.findall(r"\[[\d, ]*\]", m.group(1))


def with_keys(text: str, name: str, keys: list[str]) -> str:
    m, _ = key_block(text, name)
    return text[: m.start(1)] + ", ".join(keys) + text[m.end(1):]


def test_lean_rejects_a_dropped_and_a_doubled_unit(tmp_path):
    """On Act 4103 (12 sections, 3 versions), a key list with one section dropped or doubled fails every theorem."""
    text = module("act4103").read_text(encoding="utf-8")
    _, keys = key_block(text, "keys")
    theorems = re.findall(r"^theorem (\w+)", text, re.M)
    assert len(theorems) == 4
    assert lean_failures(text, tmp_path) == set()
    for label, mutant in (
        ("drop", keys[:5] + keys[6:]),
        ("duplicate", keys[:5] + [keys[5]] + keys[5:]),
    ):
        assert lean_failures(with_keys(text, "keys", mutant), tmp_path) == set(theorems), label


def test_lean_rejects_a_mutated_series(tmp_path):
    """On RA 9346 (5 sections): a dropped or doubled key fails both theorems; a dropped provision fails the link."""
    text = module("ra9346").read_text(encoding="utf-8")
    _, keys = key_block(text, "allKeys")
    assert lean_failures(text, tmp_path) == set()
    for label, mutant in (
        ("drop", keys[:2] + keys[3:]),
        ("duplicate", keys[:2] + [keys[2]] + keys[2:]),
    ):
        got = lean_failures(with_keys(text, "allKeys", mutant), tmp_path)
        assert got == {"all_keys", "all_ok"}, label
    dropped = text.replace("PhLaw.ra9346.sec3, ", "", 1)
    assert dropped != text
    assert lean_failures(dropped, tmp_path) == {"all_keys"}


SPL = {"ra9165": "102", "ra10175": "31", "bp22": "7", "ra3019": "16", "pd1612": "8", "ra9262": "50", "lgc": "536"}


@pytest.mark.parametrize("inst", list(SPL))
def test_special_penal_laws_run_from_one_to_the_last_section_on_every_version(inst):
    """No letter suffix, no gap, no exception: ids are "1" to the law's last Section on each date."""
    assert gn.EXCEPTIONS[inst] == []
    for date, ids in gn.versions(inst):
        assert ids == [str(n) for n in range(1, int(SPL[inst]) + 1)], (inst, date)


def test_lgc_has_thirteen_versions_and_no_exception():
    """The Local Government Code (node `lgc-refs`): Sections 1 to 536 on all 13 dates; a repealed Section keeps its id."""
    assert gn.EXCEPTIONS["lgc"] == []
    dates = [d for d, _ in gn.versions("lgc")]
    assert len(dates) == 13 and dates[0] == "1992-01-01" and dates[-1] == "2024-07-05"
