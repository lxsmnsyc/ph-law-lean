"""Rewrites the generated blocks of README.md from data/.

A block sits between `<!-- readme:NAME -->` and `<!-- /readme:NAME -->`.
Text outside the blocks is hand prose and is kept as is.

    uv run python tools/readme.py          # rewrite README.md
    uv run python tools/readme.py --check  # exit 1 when README.md is stale
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
README = ROOT / "README.md"

# Categories with a fixed place in the README. A category not listed here
# still needs its own `findings-<category>` block, or rendering fails.
CATEGORY_ORDER = ["fossil", "contradiction", "model", "history", "reference", "typo"]
KIND = {"lean": "Lean", "read": "Read"}
BLOCK = re.compile(r"(<!-- readme:([\w-]+) -->\n)(.*?)(<!-- /readme:\2 -->)", re.S)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_findings() -> list[dict]:
    """Every finding of every file in data/findings/, in file order."""
    findings = []
    for path in sorted((DATA / "findings").glob("*.json")):
        findings.extend(load(path)["findings"])
    return findings


def categories(findings: list[dict]) -> list[str]:
    seen = {f["category"] for f in findings}
    extra = sorted(seen - set(CATEGORY_ORDER))
    return [c for c in CATEGORY_ORDER if c in seen] + extra


def render_summary(findings: list[dict]) -> str:
    # One row per category, one column per kind, totals last
    counts = Counter((f["category"], f["proof"]) for f in findings)
    files = len(list((DATA / "findings").glob("*.json")))
    lines = [
        f"{len(findings)} findings in {files} files under `data/findings/`.",
        "",
        "| Category | Lean | Read | Total |",
        "|---|---:|---:|---:|",
    ]
    for cat in categories(findings):
        lean, read = counts[(cat, "lean")], counts[(cat, "read")]
        lines.append(f"| {cat} | {lean} | {read} | {lean + read} |")
    lean = sum(v for (_, p), v in counts.items() if p == "lean")
    read = sum(v for (_, p), v in counts.items() if p == "read")
    lines.append(f"| total | {lean} | {read} | {lean + read} |")
    return "\n".join(lines)


def render_category(findings: list[dict], category: str) -> str:
    lines = []
    for f in findings:
        if f["category"] != category:
            continue
        kind = KIND[f["proof"]]
        link = f"[{f['file']}]({f['file']})"
        lines.append(f"- **{f['id']}** ({kind}, {link}). {f['statement']}")
    return "\n".join(lines)


def render_history() -> str:
    # Counts from the RPC data that the replay theorem covers
    laws = load(DATA / "rpc" / "amendments.json")["laws"]
    versions = sorted(p.stem for p in (DATA / "rpc" / "versions").glob("*.json"))
    latest = load(DATA / "rpc" / "versions" / f"{versions[-1]}.json")["articles"]
    no_text = sum(1 for a in latest if not a.get("text"))
    corrections = load(DATA / "rpc" / "corrections.json")["corrections"]
    return "\n".join([
        f"- {len(laws)} amending laws in `data/rpc/amendments.json`,"
        f" from {laws[0]['id']} ({laws[0]['effective']}) to {laws[-1]['id']} ({laws[-1]['effective']}).",
        f"- {len(versions)} dated versions in `data/rpc/versions/`, from {versions[0]} to {versions[-1]}.",
        f"- {len(latest)} articles in the {versions[-1]} version. {no_text} of them have no text.",
        f"- {len(corrections)} corrections to the 1930 source text in `data/rpc/corrections.json`.",
    ])


def render_blocks(findings: list[dict]) -> dict[str, str]:
    blocks = {"summary": render_summary(findings), "rpc-history": render_history()}
    for cat in categories(findings):
        blocks[f"findings-{cat}"] = render_category(findings, cat)
    return blocks


def render(text: str) -> str:
    """Returns `text` with every generated block rewritten."""
    blocks = render_blocks(load_findings())
    found = set(block_names(text))
    missing = sorted(set(blocks) - found)
    if missing:
        raise SystemExit(f"README.md has no block for: {', '.join(missing)}")

    def replace(m: re.Match) -> str:
        name = m.group(2)
        if name not in blocks:
            raise SystemExit(f"README.md has an unknown block: {name}")
        return f"{m.group(1)}{blocks[name]}\n{m.group(4)}"

    return BLOCK.sub(replace, text)


def block_names(text: str) -> list[str]:
    return [m.group(2) for m in BLOCK.finditer(text)]


def main(argv: list[str]) -> int:
    old = README.read_text(encoding="utf-8")
    new = render(old)
    if "--check" in argv:
        if new != old:
            print("README.md is stale. Run: uv run python tools/readme.py", file=sys.stderr)
            return 1
        return 0
    if new != old:
        README.write_text(new, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
