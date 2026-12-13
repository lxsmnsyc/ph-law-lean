"""Internal cross-references of the 1987 Constitution.

Reads data/const/text.json and writes data/const/references.json and
PhLaw/Const/Refs.lean. Run from anywhere: `uv run python tools/const_refs.py`.
Pass `--check` to exit 1 when either file is out of date, without writing.

A reference is a phrase that names another provision of the Constitution (or
the provision it sits in). Four patterns are read, in this order, and a later
pattern skips text already taken by an earlier one:

1. `[paragraph(s) (N) [and (M)],] Section N [of|,] [Article X | this Article]
   [hereof] [of the Constitution | of this Constitution]`.
   A bare `Section N` or `Section N hereof` is a section of the source's own
   Article. `Article X` is a roman numeral, with `-A` to `-D` for Article IX.
2. `the preceding section`, `the next preceding paragraph` (and the same with
   "this or").
3. `this section`, `this Section`, `this subsection`, `this provision`: the source section itself.
4. `this Article`: the source's own Article.

Not read, on purpose:
- "this Constitution", "this Ordinance", "the Constitution": they name the whole
  document, not a provision.
- "Articles of Impeachment" (Art. XI Sec. 3): a charge document, not an Article.
- A reference to another law or instrument ("Section 2 of Republic Act ...",
  "the 1935 Constitution"). The text has none; a match of the first pattern
  followed by "of Republic", "of Commonwealth" or "of Presidential" would be
  dropped by `is_outside`, and the test checks that no such text is present.

`target` is a provision id, an Article id (`art6`, `art9A`) when the phrase
names an Article, or null when nothing in text.json matches. `note` records a
reading: a paragraph label, a relative phrase, or a self reference.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "data" / "const" / "text.json"
OUT_JSON = ROOT / "data" / "const" / "references.json"
OUT_LEAN = ROOT / "PhLaw" / "Const" / "Refs.lean"

ROMAN = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8,
    "IX": 9, "X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15,
    "XVI": 16, "XVII": 17, "XVIII": 18,
}

PARA = r"(?:paragraphs? (?:\(\d+\)|\d+)(?: and \(\d+\))?, )?"
ARTICLE = r"Article (?P<art>[IVX]+(?:-[A-D])?)"
SECTION = (
    PARA
    + r"Section (?P<sec>\d+)"
    + r"(?:(?:,| of) (?:" + ARTICLE + r"|(?P<this>this Article)))?"
    + r"(?: (?P<hereof>hereof))?"
    + r"(?P<const> of (?:this|the) Constitution)?"
)
SECTION_RE = re.compile(SECTION)
PRECEDING_RE = re.compile(r"(?:this or )?the (?P<next>next )?preceding (?P<what>section|paragraph)")
SELF_SEC_RE = re.compile(r"\bthis (?:[Ss]ection|subsection|provision)\b")
THIS_ART_RE = re.compile(r"\bthis Article\b")
OUTSIDE_RE = re.compile(r"\s+of\s+(?:Republic|Commonwealth|Presidential|Batas|Executive)")
LABEL_RE = re.compile(r"paragraphs? (\(\d+\)|\d+)(?: and (\(\d+\)))?")


def article_id(roman: str) -> str:
    """`VI` -> `art6`, `IX-A` -> `art9A`."""
    base, _, sub = roman.partition("-")
    return f"art{ROMAN[base]}{sub}"


def is_outside(text: str, end: int) -> bool:
    return OUTSIDE_RE.match(text, end) is not None


def labels(quote: str) -> list[str]:
    """Paragraph labels such as `(3)`, `(4)` of a quote, in written form."""
    m = LABEL_RE.search(quote)
    if not m:
        return []
    out = [m.group(1) if m.group(1).startswith("(") else f"({m.group(1)})"]
    if m.group(2):
        out.append(m.group(2))
    return out


def own_article(source: str) -> str:
    return source.split(".")[0]


def previous_section(source: str, ids: set[str]) -> str | None:
    scope, sec = source.split(".")
    n = int(sec[3:]) - 1
    cand = f"{scope}.sec{n}"
    return cand if cand in ids else None


def find_references(source: str, text: str, ids: set[str]) -> list[dict]:
    """Every reference in one provision, in the order written."""
    found: list[tuple[int, dict]] = []
    taken: list[tuple[int, int]] = []

    def free(a: int, b: int) -> bool:
        return all(b <= s or a >= e for s, e in taken)

    def add(m_start: int, m_end: int, target: str | None, note: str | None) -> None:
        taken.append((m_start, m_end))
        entry = {"source": source, "quote": text[m_start:m_end], "target": target}
        if note:
            entry["note"] = note
        found.append((m_start, entry))

    for m in SECTION_RE.finditer(text):
        if is_outside(text, m.end()):
            continue
        art = article_id(m.group("art")) if m.group("art") else own_article(source)
        target = f"{art}.sec{m.group('sec')}"
        notes = []
        if not m.group("art"):
            notes.append("Section of the source's own Article")
        labs = labels(m.group(0))
        if labs:
            notes.append("paragraph " + " and ".join(labs) + " of the target")
        add(m.start(), m.end(), target if target in ids else None, "; ".join(notes) or None)
    for m in PRECEDING_RE.finditer(text):
        if not free(m.start(), m.end()):
            continue
        if m.group("what") == "section":
            prev = previous_section(source, ids)
            add(m.start(), m.end(), prev, "the section before the source in the same Article")
        else:
            add(m.start(), m.end(), source, "the paragraph before the one the phrase is in, same section")
    for m in SELF_SEC_RE.finditer(text):
        if free(m.start(), m.end()):
            add(m.start(), m.end(), source, "self reference")
    for m in THIS_ART_RE.finditer(text):
        if free(m.start(), m.end()):
            add(m.start(), m.end(), own_article(source), "the Article of the source")
    found.sort(key=lambda p: p[0])
    return [e for _, e in found]


def build() -> list[dict]:
    articles = json.loads(TEXT.read_text(encoding="utf-8"))["articles"]
    ids = {a["id"] for a in articles}
    refs: list[dict] = []
    for a in articles:
        refs.extend(find_references(a["id"], a["text"], ids))
    return refs


def target_exists(target: str, ids: set[str]) -> bool:
    return target in ids or any(i.startswith(target + ".") for i in ids)


def lean_string(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def lean_const(pid: str) -> str:
    """`art9C.sec2` -> `PhLaw.const.art9C.sec2`."""
    return "PhLaw.const." + pid


def render_lean(refs: list[dict]) -> str:
    articles = json.loads(TEXT.read_text(encoding="utf-8"))["articles"]
    all_ids = [a["id"] for a in articles]
    lines = [
        "-- Generated by tools/const_refs.py. Do not edit by hand.",
        "import PhLaw.Const",
        "",
        "/-!",
        "# Internal cross-references of the 1987 Constitution",
        "",
        f"{len(refs)} references. `data/const/references.json` has each one with its",
        "reading. Each quote is checked by `cite` in the provision that holds it. The",
        "theorem `targets_exist` checks that every named target is the id of a",
        "provision, or an Article that has a first section. A reference with no target",
        "is not checked.",
        "-/",
        "",
        "namespace PhLaw.Const.Refs",
        "open PhLaw",
        "",
    ]
    for i, r in enumerate(refs, 1):
        lines.append(f"cite ref{i} : const.{r['source']} says {lean_string(r['quote'])}")
    lines += ["", "/-- The id of every provision, built from the constants themselves. -/",
              "def provisionIds : List String := ["]
    body = ",\n".join(f"  {lean_const(i)}.id" for i in all_ids)
    lines += [body, "]", ""]
    targets = [r["target"] for r in refs if r["target"] is not None]
    uniq = sorted(set(targets), key=lambda t: (t.count("."), targets.index(t)))
    lines += ["/-- Targets of the references, each once. -/", "def targets : List String := ["]
    lines += [",\n".join(f"  {lean_string(t)}" for t in uniq), "]", ""]
    lines += [
        "/-- A target is a provision id, or an Article id whose first section exists. -/",
        "def hasTarget (t : String) : Bool :=",
        "  provisionIds.any fun i => i == t || i == t ++ \".sec1\"",
        "",
        "theorem targets_exist : targets.all hasTarget = true := by decide +kernel",
        "",
        f"theorem target_count : targets.length = {len(uniq)} := by decide +kernel",
        "",
        "end PhLaw.Const.Refs",
        "",
    ]
    return "\n".join(lines)


def render_json(refs: list[dict]) -> str:
    return json.dumps({"references": refs}, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    refs = build()
    js, ln = render_json(refs), render_lean(refs)
    if "--check" in sys.argv:
        same = (OUT_JSON.exists() and OUT_JSON.read_text(encoding="utf-8") == js
                and OUT_LEAN.exists() and OUT_LEAN.read_text(encoding="utf-8") == ln)
        return 0 if same else 1
    OUT_JSON.write_text(js, encoding="utf-8")
    OUT_LEAN.write_text(ln, encoding="utf-8")
    print(f"{len(refs)} references, {sum(r['target'] is None for r in refs)} unresolved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
