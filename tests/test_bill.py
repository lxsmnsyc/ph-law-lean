"""Bills: proposed amendments checked against today's text (contract `bill-format`)."""

import json
import re
import subprocess
import sys

import pytest

from conftest import DATA, ROOT, files_in, load_json

sys.path.insert(0, str(ROOT / "tools"))
import bill  # noqa: E402

BILLS = DATA / "rpc" / "bills"
EXAMPLES = files_in(BILLS)
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


@pytest.fixture(scope="module")
def version():
    return bill.latest_version()


def run_bill(path, *flags):
    return subprocess.run(
        [sys.executable, str(ROOT / "tools" / "bill.py"), str(path), *flags],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def write_bill(tmp_path, bill_id, edits):
    path = tmp_path / f"{bill_id}.json"
    path.write_text(json.dumps({"bill": bill_id, "title": "test bill", "edits": edits}), encoding="utf-8")
    return path


def article(version, art_id):
    return next(a for a in version["articles"] if a["id"] == art_id)


def lean_check(tmp_path, source, extra=""):
    """Compile a Lean source against the built library; returns the process."""
    path = tmp_path / "Scratch.lean"
    path.write_text(source + extra, encoding="utf-8")
    return subprocess.run(["lake", "env", "lean", str(path)], cwd=ROOT, capture_output=True, text=True)


# ------------------------------------------------------------ example bills


def test_there_are_two_examples():
    assert len(EXAMPLES) >= 2


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.stem)
def test_example_validates(path):
    data = load_json(path)
    assert bill.validate(data, path.stem) == []
    assert data["title"].startswith("EXAMPLE, not a real bill")


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.stem)
def test_example_applies(path, version):
    articles, why = bill.apply_bill(load_json(path), version)
    assert why is None and articles is not None


def test_clean_example_changes_a_penalty(version):
    text, ok = bill.report(load_json(BILLS / "examplefine.json"), version)
    assert ok
    assert "applies cleanly to the text of 2022-08-23 (1 edit)." in text
    assert "Broken references (0)" in text
    assert "Changed penalties (1)" in text
    assert "before: arresto menor; fine not exceeding 40,000 pesos" in text
    assert "after:  arresto mayor in its minimum period; fine not exceeding 100,000 pesos" in text


def test_repeal_example_breaks_references(version):
    text, ok = bill.report(load_json(BILLS / "examplerepeal.json"), version)
    assert not ok
    assert "Broken references (4)" in text
    assert "  Art. 248 refers to Art. 246, which the bill repeals." in text
    assert "Changed penalties (0)" in text


# ---------------------------------------------------------------- exit codes


def test_cli_exit_codes(tmp_path):
    assert run_bill(BILLS / "examplefine.json").returncode == 0
    bad = run_bill(BILLS / "examplerepeal.json")
    assert bad.returncode == 1
    assert "Art. 255 refers to Art. 246, which the bill repeals." in bad.stdout


def test_replace_with_own_text_changes_nothing(tmp_path, version):
    own = article(version, "281")["text"]
    path = write_bill(tmp_path, "noop", [{"op": "replace", "article": "281", "text": own}])
    result = run_bill(path)
    assert result.returncode == 0, result.stdout
    assert "Broken references (0)" in result.stdout
    assert "Changed penalties (0)" in result.stdout


def test_old_broken_references_are_not_the_bills_doing(tmp_path, version):
    """Art. 80 is repealed and Art. 12 cites it today. Replacing Art. 12 with its own text keeps exit 0."""
    own = article(version, "12")["text"]
    assert "Art. 12 refers to Art. 80" not in bill.report({"bill": "x", "edits": [{"op": "replace", "article": "12", "text": own}]}, version)[0]
    assert run_bill(write_bill(tmp_path, "keep12", [{"op": "replace", "article": "12", "text": own}])).returncode == 0


def test_new_text_that_cites_a_repealed_article_is_reported(tmp_path):
    path = write_bill(tmp_path, "cites80", [{"op": "replace", "article": "281", "text": "Subject to Article 80, the penalty is arresto menor."}])
    result = run_bill(path)
    assert result.returncode == 1
    assert "Art. 281 refers to Art. 80, which is repealed." in result.stdout


def test_new_text_that_cites_a_missing_article(tmp_path):
    path = write_bill(tmp_path, "cites9999", [{"op": "replace", "article": "281", "text": "See Art. 9999."}])
    result = run_bill(path)
    assert result.returncode == 1
    assert "Art. 281 refers to Art. 9999, which does not exist." in result.stdout


def test_a_bill_that_does_not_apply_names_the_first_bad_edit(tmp_path):
    edits = [
        {"op": "repeal", "article": "246"},
        {"op": "repeal", "article": "80"},
        {"op": "repeal", "article": "9999"},
    ]
    result = run_bill(write_bill(tmp_path, "badrepeal", edits))
    assert result.returncode == 1
    assert "does not apply to the text of 2022-08-23. Edit 2 (repeal 80): already repealed." in result.stdout


def test_insert_needs_a_new_id_and_replace_needs_an_article(tmp_path):
    again = {"op": "insert", "article": "281", "after": "280", "heading": "h", "text": "t"}
    assert "Edit 1 (insert 281): id already exists." in run_bill(write_bill(tmp_path, "ins", [again])).stdout
    missing = {"op": "replace", "article": "9999", "text": "t"}
    assert "Edit 1 (replace 9999): no such article." in run_bill(write_bill(tmp_path, "rep", [missing])).stdout


def test_insert_of_a_new_article_applies(tmp_path):
    new = {"op": "insert", "article": "281-A", "after": "281", "heading": "New.", "text": "The penalty is arresto menor. See Art. 281."}
    result = run_bill(write_bill(tmp_path, "newart", [new]))
    assert result.returncode == 0, result.stdout
    assert "(1 edit)" in result.stdout


def test_invalid_bill_files_exit_1(tmp_path):
    path = tmp_path / "wrong.json"
    path.write_text(json.dumps({"law": "x", "edits": []}), encoding="utf-8")
    result = run_bill(path)
    assert result.returncode == 1
    assert "unknown key 'law'" in result.stderr


def test_validate_rejects_bad_shapes():
    assert bill.validate({"bill": "Hb1", "edits": [{"op": "repeal", "article": "1"}]})
    assert bill.validate({"bill": "a", "edits": []})
    assert bill.validate({"bill": "a", "edits": [{"op": "replace", "article": "1"}]})
    assert bill.validate({"bill": "a", "edits": [{"op": "burn", "article": "1"}]})
    assert bill.validate({"bill": "a", "edits": [{"op": "repeal", "article": "1"}]}, "b")
    assert bill.validate({"bill": "a", "edits": [{"op": "repeal", "article": "1"}]}, "a") == []


# -------------------------------------------------------------- references


@pytest.mark.parametrize(
    "text, ids",
    [
        ("under Article 248 of this Code", ["248"]),
        ("see Art. 248.", ["248"]),
        ("Articles 248 and 249", ["248", "249"]),
        ("articles 49, 50 and 51", ["49", "50", "51"]),
        ("Articles 50 to 57", ["50", "57"]),
        ("Article 266-A", ["266-A"]),
        ("article 171-bis", ["171-bis"]),
        ("Art 12", []),
        ("the next preceding article", []),
        ("article seventy-one", []),
    ],
)
def test_reference_regex(text, ids):
    assert bill.find_references(text) == ids


def test_reference_regex_on_the_latest_version(version):
    """Every mention of an article number in today's text is found, except the ones the log lists."""
    mentions = 0
    for art in version["articles"]:
        text = art["text"] or ""
        loose = len(re.findall(r"\b(?:articles?|arts?\.)\s+\d", text, re.IGNORECASE))
        mentions += loose
        assert len(bill.find_references(text)) >= loose
    assert mentions > 50


# --------------------------------------------------------------- penalties


@pytest.mark.parametrize(
    "text, found",
    [
        ("shall be punished by arresto menor.", ["arresto menor"]),
        ("prisión mayor in its medium and maximum periods", ["prision mayor in its medium and maximum periods"]),
        ("arresto mayor in its maximum period to prisión correccional in its minimum period", ["arresto mayor in its maximum period", "prision correccional in its minimum period"]),
        ("reclusion perpetua to death", ["reclusion perpetua", "death"]),
        ("a fine not exceeding Forty thousand pesos (₱40,000)", ["fine not exceeding 40,000 pesos"]),
        ("a fine not to exceed 500 pesos", ["fine not exceeding 500 pesos"]),
        ("a fine ranging from Forty thousand pesos (₱40,000) to Four hundred thousand pesos (₱400,000)", ["fine ranging from 40,000 to 400,000 pesos"]),
        ("a fine of not exceeding 10,000 pesos", ["fine not exceeding 10,000 pesos"]),
        ("temporary special disqualification and censure", ["temporary special disqualification", "censure"]),
        ("the death of the victim", []),
        ("the penalty next lower in degree", []),
    ],
)
def test_penalty_matcher(text, found):
    assert bill.penalties_in(text) == found


def test_penalty_matcher_on_the_latest_version(version):
    by_id = {a["id"]: a["text"] for a in version["articles"]}
    assert bill.penalties_in(by_id["246"]) == ["reclusion perpetua", "death"]
    assert bill.penalties_in(by_id["80"]) == []
    named = [a["id"] for a in version["articles"] if bill.penalties_in(a["text"])]
    assert len(named) > 200


# -------------------------------------------------------------------- Lean


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.stem)
def test_lean_file_is_current(path, version):
    data = load_json(path)
    target = bill.lean_path(data["bill"])
    assert target.read_text(encoding="utf-8") == bill.render_lean(data, version)
    assert f"(date! {version['date']})" in target.read_text(encoding="utf-8")


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.stem)
def test_lean_theorem_uses_only_standard_axioms(path, tmp_path):
    data = load_json(path)
    module = f"PhLaw.Bills.{bill.module_name(data['bill'])}"
    name = f"PhLaw.bills.{data['bill']}_applies"
    build = subprocess.run(["lake", "build", module], cwd=ROOT, capture_output=True, text=True)
    assert build.returncode == 0, build.stdout + build.stderr
    result = lean_check(tmp_path, f"import {module}\n#print axioms {name}\n")
    assert result.returncode == 0, result.stdout + result.stderr
    found = set(re.findall(r"[A-Za-z_.]+", result.stdout.split("axioms:", 1)[1])) if "axioms:" in result.stdout else set()
    assert found <= ALLOWED_AXIOMS, result.stdout


def test_lean_accepts_an_insert_and_agrees_with_python(tmp_path, version):
    edits = [
        {"op": "insert", "article": "281-A", "after": "281", "heading": "New.", "text": "t"},
        {"op": "replace", "article": "281-A", "text": "u"},
        {"op": "repeal", "article": "246"},
    ]
    data = {"bill": "scratch1", "edits": edits}
    source = bill.render_lean(data, version)
    assert "List.replicate 1 none" in source
    assert lean_check(tmp_path, source).returncode == 0


def test_lean_rejects_a_bill_python_rejects(tmp_path, version):
    data = {"bill": "scratch2", "edits": [{"op": "repeal", "article": "80"}]}
    assert bill.apply_bill(data, version)[0] is None
    assert lean_check(tmp_path, bill.render_lean(data, version)).returncode != 0


def test_lean_not_written_for_a_bill_that_does_not_apply(tmp_path):
    result = run_bill(write_bill(tmp_path, "zzbad", [{"op": "repeal", "article": "80"}]), "--lean")
    assert result.returncode == 1
    assert not bill.lean_path("zzbad").exists()
