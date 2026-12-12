"""Check a proposed amendment (a bill) against the Revised Penal Code in force today.

Contract: docs/roadmaps/v1/contracts/bill-format.md.

    uv run python tools/bill.py data/rpc/bills/<id>.json [--lean]

A bill file is an edit-format edits file with "bill" in place of "law" and an
optional "title" and "source". The bill is applied to the latest version in
data/rpc/versions/ with the apply logic of tools/replay.py. The report has three
parts: whether the bill applies, the references it breaks, and the penalties of
each article it replaces, before and after.

`--lean` also writes PhLaw/Bills/<Id>.lean, a theorem that the bill applies,
proved by the kernel (`decide +kernel`) with the replay model of
PhLaw/Kernel/Replay.lean.

Exit 0: the bill applies and breaks no reference. Exit 1: otherwise, including a
bill file that is not valid.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import gen_lean  # noqa: E402
import replay as rp  # noqa: E402

INST = "rpc"
BILL_ID = re.compile(r"[a-z][a-z0-9_]*")
OPS = ("replace", "insert", "repeal")
NONE_NAMED = "(none named)"

# ---------------------------------------------------------------- bill file


def load_bill(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validate(bill: dict, stem: str | None = None) -> list[str]:
    """Problems with the shape of a bill file; empty when it is valid."""
    problems = []
    if not isinstance(bill, dict):
        return ["the bill file is not a JSON object"]
    allowed = {"bill", "title", "source", "edits"}
    for key in sorted(set(bill) - allowed):
        problems.append(f"unknown key {key!r}")
    bill_id = bill.get("bill")
    if not isinstance(bill_id, str) or not BILL_ID.fullmatch(bill_id):
        problems.append("`bill` must be a lower-case id such as hb1234")
    elif stem is not None and stem != bill_id:
        problems.append(f"`bill` is {bill_id!r} but the file is {stem}.json")
    for key in ("title", "source"):
        if key in bill and not isinstance(bill[key], str):
            problems.append(f"`{key}` must be a string")
    edits = bill.get("edits")
    if not isinstance(edits, list) or not edits:
        problems.append("`edits` must be a non-empty list")
        return problems
    for i, edit in enumerate(edits, 1):
        if not isinstance(edit, dict) or edit.get("op") not in OPS:
            problems.append(f"edit {i}: `op` must be one of {', '.join(OPS)}")
            continue
        needed = {"replace": ("article", "text"), "insert": ("article", "after", "heading", "text"), "repeal": ("article",)}[edit["op"]]
        for key in needed:
            if not isinstance(edit.get(key), str):
                problems.append(f"edit {i}: `{key}` must be a string")
        for key in sorted(set(edit) - set(needed) - {"op", "heading"}):
            problems.append(f"edit {i}: unknown key {key!r}")
    return problems


def latest_version() -> dict:
    files = sorted((rp.folder(INST) / "versions").glob("*.json"))
    return rp.load(files[-1])


def apply_bill(bill: dict, version: dict) -> tuple[list[dict] | None, str | None]:
    """Apply the edits one by one. Returns (articles, None), or (None, why) at the first edit that fails."""
    articles = version["articles"]
    for i, edit in enumerate(bill["edits"], 1):
        try:
            articles = rp.apply_edits(articles, bill["bill"], [edit])
        except rp.ReplayError as err:
            why = str(err).split(": ", 1)[-1]
            return None, f"Edit {i} ({edit['op']} {edit['article']}): {why}."
    return articles, None


# --------------------------------------------------------------- references

ID = r"\d+(?:-[A-Za-z]+)?"
# "Article 248", "Art. 248", "article 266-A", "Articles 49, 50 and 51", "Articles 50 to 57".
REF = re.compile(
    rf"\b(?:Articles?|Arts?\.)\s+(?P<first>{ID})(?P<rest>(?:\s*(?:,|and|or|to)\s*(?:and\s+|or\s+)?{ID})*)",
    re.IGNORECASE,
)


def find_references(text: str) -> list[str]:
    """Article ids cited in a text, as written, in order. A range ("50 to 57") gives its two ends."""
    out = []
    for match in REF.finditer(text):
        out.append(match.group("first"))
        out += re.findall(ID, match.group("rest"))
    return out


def reference_pairs(articles: list[dict]) -> list[tuple[str, str]]:
    """(citing article id, cited id as written, lower case), one per distinct pair, in article order."""
    seen, out = set(), []
    for art in articles:
        if not art["text"]:
            continue
        for cited in find_references(art["text"]):
            pair = (art["id"], cited.lower())
            if pair not in seen:
                seen.add(pair)
                out.append(pair)
    return out


def status_of(articles: list[dict]) -> dict[str, bool]:
    """Lower-case article id -> True when it has text."""
    return {a["id"].lower(): a["text"] is not None for a in articles}


def broken_references(before: list[dict], after: list[dict]) -> list[str]:
    """Report lines for citations that are broken after the bill and were not broken before it.

    A mention that already pointed to a repealed or missing article before the bill
    (the code cites repealed Art. 80 in four articles today) is not the bill's doing.
    """
    ids = {a["id"].lower(): a["id"] for a in before + after}
    was, now = status_of(before), status_of(after)

    def broken(pair: tuple[str, str], state: dict[str, bool]) -> bool:
        return not state.get(pair[1], False)

    old = {pair for pair in reference_pairs(before) if broken(pair, was)}
    lines = []
    for src, cited in reference_pairs(after):
        if not broken((src, cited), now) or (src, cited) in old:
            continue
        if cited not in now:
            why = "which does not exist"
        elif was.get(cited):
            why = "which the bill repeals"
        else:
            why = "which is repealed"
        lines.append(f"Art. {src} refers to Art. {ids.get(cited, cited)}, {why}.")
    return lines


# ---------------------------------------------------------------- penalties

PERIODS = r"(?:minimum|medium|maximum)"
PENALTY_NAMES = (
    r"arresto menor|arresto mayor|prision correccional|prision mayor|reclusion temporal|reclusion perpetua|destierro|censure"
    r"|(?:perpetual|temporary) (?:absolute|special) disqualification"
    r"|(?:special )?(?:perpetual|temporary) disqualification"
    r"|(?:penalty of|punished by|perpetua to|temporal to) death|(?:\bto) death|death penalty"
    r"|suspension from [a-z ]{1,40}?(?=,| and | or |\.|;|$)"
)
PENALTY = re.compile(
    rf"\b(?P<name>{PENALTY_NAMES})\b(?P<per>\s+in\s+its\s+{PERIODS}(?:\s*(?:,|and|to)\s*{PERIODS})*\s+periods?)?"
)
NUM = r"\d[\d,]*"


def amount(name: str) -> str:
    """An amount in one of three forms. Each form has its own group, `<name>1` to `<name>3`."""
    return (
        rf"(?:[A-Za-z\-, ]{{0,90}}?pesos\s*\(\s*(?:₱|P)\s?(?P<{name}1>{NUM})\s*\)"
        rf"|(?:₱|P)\s?(?P<{name}2>{NUM})"
        rf"|(?P<{name}3>{NUM})\s+pesos)"
    )


def amount_of(match: re.Match, name: str) -> str | None:
    for i in (1, 2, 3):
        if match.group(f"{name}{i}"):
            return match.group(f"{name}{i}")
    return None


FINE = re.compile(
    r"\b(?:fines?|fined)\s+(?:of\s+)?(?P<q>which shall not exceed|not to exceed|not exceeding|of not more than|of not less than|ranging from|from)\s+"
    + amount("a")
    + r"(?:\s+to\s+"
    + amount("b")
    + r")?",
    re.IGNORECASE,
)
FINE_WORDS = {
    "which shall not exceed": "not exceeding",
    "not to exceed": "not exceeding",
    "not exceeding": "not exceeding",
    "of not more than": "not exceeding",
    "of not less than": "of not less than",
    "ranging from": "ranging from",
    "from": "ranging from",
}


def plain(text: str) -> str:
    """Lower case without accents, so "prisión" matches "prision"."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).lower()


def penalties_in(text: str | None) -> list[str]:
    """The penalties a text names, in order of appearance, without repeats.

    A name is one of the penalty names of the penalty-model contract with the
    period words that follow it ("prision mayor in its medium and maximum
    periods"), or a fine with its amount ("fine not exceeding 40,000 pesos").
    """
    if not text:
        return []
    found: list[tuple[int, str]] = []
    low = plain(text)
    for match in PENALTY.finditer(low):
        name = match.group("name")
        if name.endswith("death"):
            name = "death"
        found.append((match.start(), name + (match.group("per") or "")))
    for match in FINE.finditer(text):
        word = FINE_WORDS[match.group("q").lower()]
        low_amount = amount_of(match, "a")
        high = amount_of(match, "b")
        if high:
            found.append((match.start(), f"fine {word} {low_amount} to {high} pesos"))
        else:
            found.append((match.start(), f"fine {word} {low_amount} pesos"))
    out: list[str] = []
    for _, name in sorted(found):
        name = re.sub(r"\s+", " ", name)
        if name not in out:
            out.append(name)
    return out


def changed_penalties(bill: dict, before: list[dict], after: list[dict]) -> list[tuple[str, list[str], list[str]]]:
    """(article id, penalties before, penalties after) for each replaced article whose set of penalties changes."""
    old = {a["id"]: a["text"] for a in before}
    new = {a["id"]: a["text"] for a in after}
    ids = []
    for edit in bill["edits"]:
        if edit["op"] == "replace" and edit["article"] not in ids:
            ids.append(edit["article"])
    out = []
    for art in ids:
        was, now = penalties_in(old[art]), penalties_in(new[art])
        if set(was) != set(now):
            out.append((art, was, now))
    return out


# ------------------------------------------------------------------- report


def report(bill: dict, version: dict) -> tuple[str, bool]:
    """The three-part report and whether the bill passes (applies, no broken reference)."""
    bill_id, date = bill["bill"], version["date"]
    count = len(bill["edits"])
    after, why = apply_bill(bill, version)
    lines = []
    if after is None:
        lines.append(f"Bill {bill_id}: does not apply to the text of {date}. {why}")
        lines += ["", "Broken references: not checked, the bill does not apply.", "", "Changed penalties: not checked, the bill does not apply."]
        return "\n".join(lines) + "\n", False
    lines.append(f"Bill {bill_id}: applies cleanly to the text of {date} ({count} edit{'s' if count != 1 else ''}).")
    broken = broken_references(version["articles"], after)
    lines += ["", f"Broken references ({len(broken)})"]
    lines += [f"  {line}" for line in broken]
    changes = changed_penalties(bill, version["articles"], after)
    lines += ["", f"Changed penalties ({len(changes)})"]
    for art, was, now in changes:
        label = f"Art. {art}  "
        lines.append(f"  {label}before: {'; '.join(was) or NONE_NAMED}")
        lines.append(f"  {' ' * len(label)}after:  {'; '.join(now) or NONE_NAMED}")
    return "\n".join(lines) + "\n", not broken


# --------------------------------------------------------------------- Lean


def module_name(bill_id: str) -> str:
    return bill_id[0].upper() + bill_id[1:]


def lean_path(bill_id: str) -> pathlib.Path:
    return ROOT / "PhLaw" / "Bills" / f"{module_name(bill_id)}.lean"


def render_lean(bill: dict, version: dict) -> str:
    """The Lean module with the bill's edits and the theorem that they apply to today's text.

    Positions index the latest version, as in PhLaw/Rpc/Edits.lean. An inserted
    article has no position there, so the state gets one empty slot at the end for each.
    """
    bill_id, date = bill["bill"], version["date"]
    pos = {a["id"]: i for i, a in enumerate(version["articles"])}
    extra = 0
    parts = []
    for edit in bill["edits"]:
        art = edit["article"]
        if edit["op"] == "insert" and art not in pos:
            pos[art] = len(version["articles"]) + extra
            extra += 1
        parts.append((art, edit["op"], gen_lean.render_edit(edit, pos)))
    body = ",\n".join(f"  -- Art. {art}, {op}\n  {text}" for art, op, text in parts)
    title = " ".join(bill.get("title", "").split())
    module = module_name(bill_id)
    return (
        f"-- Generated by tools/bill.py into PhLaw/Bills/{module}.lean. Do not edit by hand.\n"
        "import PhLaw.Rpc\n\n"
        "/-\n"
        f"Bill {bill_id}, checked against the Revised Penal Code as in force on {date}.\n"
        "The theorem says that every edit applies: each `replace` has a slot, each\n"
        "`insert` has an empty slot, each `repeal` has text.\n"
        "-/\n"
        "namespace PhLaw.bills\n\n"
        "open PhLaw\n\n"
        + (f"-- {title}\n" if title else "")
        + f"/-- The edits of bill {bill_id}, in order. -/\n"
        f"def {bill_id} : List Edit := [\n{body}]\n\n"
        f"/-- The text on {date}, with {extra} empty slot{'s' if extra != 1 else ''} for the articles the bill inserts. -/\n"
        f"def {bill_id}_today : State :=\n"
        f"  stateAt PhLaw.rpc.articles (date! {date}) ++ List.replicate {extra} none\n\n"
        f"theorem {bill_id}_applies : (replay {bill_id}_today {bill_id}).isSome = true := by\n"
        "  decide +kernel\n\n"
        "end PhLaw.bills\n"
    )


# --------------------------------------------------------------------- main


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--lean"]
    if len(args) != 1:
        sys.exit(__doc__)
    path = pathlib.Path(args[0])
    try:
        bill = load_bill(path)
    except (OSError, ValueError) as err:
        print(f"{path}: cannot read the bill: {err}", file=sys.stderr)
        return 1
    problems = validate(bill, path.stem)
    if problems:
        for problem in problems:
            print(f"{path}: {problem}", file=sys.stderr)
        return 1
    version = latest_version()
    text, ok = report(bill, version)
    sys.stdout.write(text)
    if "--lean" in argv:
        if apply_bill(bill, version)[0] is None:
            print("No Lean file written: the bill does not apply.", file=sys.stderr)
            return 1
        target = lean_path(bill["bill"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_lean(bill, version), encoding="utf-8")
        print(f"Wrote {target.relative_to(ROOT).as_posix()}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
