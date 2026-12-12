"""Mutation tests for the replay (node `mutation`).

The Lean theorems in PhLawTest/Mutation.lean prove that the kernel rejects each
mutant of the history that has a witness. These tests check that the generated
data file is current, that the number of mutants per kind follows from the edit
data, and that a second implementation of the replay (Python) agrees with the
hints: every mutant without a hint is equivalent, and every other mutant has one.
"""

import re
import subprocess
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "tools"))
import gen_mutation as gm  # noqa: E402

DATA_LEAN = ROOT / "PhLawTest" / "Mutation" / "Data.lean"
HINT = re.compile(r"none|\(some \(\.[uw] \d+\)\)")

# Mutants per kind, and how many have no witness because they are equivalent.
# A change here needs a reason in the outcome of the `mutation` node.
COUNTS = {"drop": 287, "swap": 210, "byte": 272, "date": 163}
EQUIVALENT = {"drop": 0, "swap": 210, "byte": 0, "date": 0}


@pytest.fixture(scope="module")
def loaded():
    _, before, after, laws = gm.load()
    return before, after, laws


@pytest.fixture(scope="module")
def rows(loaded):
    before, after, laws = loaded
    return gm.analyse(before, after, laws)


def lean_hints(kind: str) -> list[str]:
    text = DATA_LEAN.read_text(encoding="utf-8")
    match = re.search(rf"def {kind}Hints : List \(Option Hint\) := \[(.*?)\]\n\n", text, re.S)
    assert match, kind
    return HINT.findall(match.group(1))


def test_generated_file_is_current():
    assert gm.render() == DATA_LEAN.read_text(encoding="utf-8")


def test_generator_is_deterministic():
    assert gm.render() == gm.render()


def test_python_replay_gives_every_version(loaded):
    """The second replay, used to classify mutants, reproduces the data."""
    before, after, laws = loaded
    for k, step in enumerate(laws):
        edits = [e for law in step for e in law]
        assert gm.replay(before[k], edits) == after[k], k


def test_mutant_counts_follow_the_edit_data(loaded):
    _, _, laws = loaded
    steps = [[e for law in step for e in law] for step in laws]
    n_edits = sum(len(es) for es in steps)
    n_text = sum(1 for es in steps for e in es if e[0] in ("replace", "insert"))
    n_pairs = sum(max(len(es) - 1, 0) for es in steps)
    # A law in any step but the first can move back; a law in any step but the
    # last can move forward.
    n_laws = sum(len(step) for step in laws)
    n_date = (n_laws - len(laws[0])) + (n_laws - len(laws[-1]))
    expected = {"drop": n_edits, "swap": n_pairs, "byte": n_text, "date": n_date}
    found = {kind: len(lean_hints(kind)) for kind in gm.KINDS}
    assert found == expected
    assert found == COUNTS


def test_hints_match_the_python_replay(rows):
    for kind in gm.KINDS:
        survivors = [i for i, r in enumerate(rows[kind]) if r["hint"] is None]
        equivalent = [i for i, r in enumerate(rows[kind]) if r["equivalent"]]
        # A mutant with no hint is equivalent, and a witness never names an
        # equivalent mutant: no gap in the replay check, no unsound hint.
        assert survivors == equivalent, kind
        assert len(survivors) == EQUIVALENT[kind], kind


def test_no_step_edits_one_article_twice(loaded):
    """Why every swap is equivalent: edits of one step touch distinct articles."""
    _, _, laws = loaded
    for k, step in enumerate(laws):
        articles = [e[1] for law in step for e in law]
        assert len(articles) == len(set(articles)), k


def test_lean_mutation_module_builds():
    result = subprocess.run(
        ["lake", "build", "PhLawTest.Mutation"], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout + result.stderr
