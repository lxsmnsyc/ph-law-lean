"""Rewrites the generated blocks of README.md and FINDINGS.md from data/.

A block sits between `<!-- readme:NAME -->` and `<!-- /readme:NAME -->`.
Text outside the blocks is hand prose and is kept as is.

    uv run python tools/readme.py          # rewrite both files
    uv run python tools/readme.py --check  # exit 1 when either file is stale
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
README = ROOT / "README.md"
FINDINGS = ROOT / "FINDINGS.md"

# Categories with a fixed place in FINDINGS.md. A category not listed here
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


def render_history(inst: str, base: str) -> str:
    # Counts from the data that the instrument's replay theorem covers
    laws = load(DATA / inst / "amendments.json")["laws"]
    versions = sorted(p.stem for p in (DATA / inst / "versions").glob("*.json"))
    latest = load(DATA / inst / "versions" / f"{versions[-1]}.json")["articles"]
    no_text = sum(1 for a in latest if not a.get("text"))
    unit = "sections" if inst in ("nirc", "lgc") else "articles"
    corrections = load(DATA / inst / "corrections.json")["corrections"]
    return "\n".join([
        f"- {len(laws)} amending laws in `data/{inst}/amendments.json`,"
        f" from {laws[0]['id']} ({laws[0]['effective']}) to {laws[-1]['id']} ({laws[-1]['effective']}).",
        f"- {len(versions)} dated versions in `data/{inst}/versions/`, from {versions[0]} to {versions[-1]}.",
        f"- {len(latest)} {unit} in the {versions[-1]} version. {no_text} of them have no text.",
        f"- {len(corrections)} corrections to the {base} source text in `data/{inst}/corrections.json`.",
    ])


def render_blocks(findings: list[dict]) -> dict[Path, dict[str, str]]:
    """The blocks each file must hold, by file."""
    summary = render_summary(findings)
    findings_blocks = {"summary": summary}
    for cat in categories(findings):
        findings_blocks[f"findings-{cat}"] = render_category(findings, cat)
    return {
        README: {
            "summary": summary,
            "rpc-history": render_history("rpc", "1930"),
            "nirc-history": render_history("nirc", "1997"),
            "civil-history": render_history("civil", "1950"),
            "family-history": render_history("family", "1988"),
            "labor-history": render_history("labor", "1974"),
            "lgc-history": render_history("lgc", "1991"),
        },
        FINDINGS: findings_blocks,
    }


def render(text: str, blocks: dict[str, str], name: str) -> str:
    """Returns `text` with every generated block rewritten from `blocks`."""
    missing = sorted(set(blocks) - set(block_names(text)))
    if missing:
        raise SystemExit(f"{name} has no block for: {', '.join(missing)}")

    def replace(m: re.Match) -> str:
        block = m.group(2)
        if block not in blocks:
            raise SystemExit(f"{name} has an unknown block: {block}")
        return f"{m.group(1)}{blocks[block]}\n{m.group(4)}"

    return BLOCK.sub(replace, text)


def block_names(text: str) -> list[str]:
    return [m.group(2) for m in BLOCK.finditer(text)]


def main(argv: list[str]) -> int:
    stale = []
    for path, blocks in render_blocks(load_findings()).items():
        old = path.read_text(encoding="utf-8")
        new = render(old, blocks, path.name)
        if new == old:
            continue
        if "--check" in argv:
            stale.append(path.name)
        else:
            path.write_text(new, encoding="utf-8")
    if stale:
        print(f"{', '.join(stale)} stale. Run: uv run python tools/readme.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
