"""Build RA 9346, RA 9344 and Act No. 4103 as data and as Lean modules.

Usage:
  uv run tools/statutes.py fetch            download source pages into data/<id>/sources/
  uv run tools/statutes.py build            write data/<id>/text.json and source.json
  uv run tools/statutes.py history          write Act No. 4103's history inputs: the 1933
                                            base version, edits, amendments.json and
                                            sources/SHA256SUMS under data/act4103/
                                            (then run tools/replay.py act4103)
  uv run tools/statutes.py lean [--out DIR] write the Lean modules (default PhLaw/Statutes)

Each law has one version. RA 9344 is the 2006 text with RA 10630 applied.
Act No. 4103 is the 1933 text with Act No. 4225 and RA 4203 applied.
The amended text is rebuilt from the amending laws' own wording.
Fetched HTML is data: it is parsed, never executed.
"""

import hashlib
import html
import json
import pathlib
import re
import sys
import unicodedata
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAWPHIL = "https://lawphil.net/statutes/"

# id -> (Lean module name, version date, base page, amending pages in order)
# The version date is the approval date of the last law applied.
LAWS = {
    "ra9346": {
        "module": "Ra9346",
        "date": "2006-06-24",
        "title": "Republic Act No. 9346",
        "pages": {"ra9346": LAWPHIL + "repacts/ra2006/ra_9346_2006.html"},
    },
    "ra9344": {
        "module": "Ra9344",
        "date": "2013-10-03",
        "title": "Republic Act No. 9344 as amended by Republic Act No. 10630",
        "pages": {
            "ra9344": LAWPHIL + "repacts/ra2006/ra_9344_2006.html",
            "ra10630": LAWPHIL + "repacts/ra2013/ra_10630_2013.html",
        },
    },
    "act4103": {
        "module": "Act4103",
        "date": "1965-06-19",
        "title": "Act No. 4103 as amended by Act No. 4225 and Republic Act No. 4203",
        "pages": {
            "act4103": LAWPHIL + "acts/act1933/act_4103_1933.html",
            "act4225": LAWPHIL + "acts/act1935/act_4225_1935.html",
            "ra4203": LAWPHIL + "repacts/ra1965/ra_4203_1965.html",
        },
    },
}

# OCR and typing slips in the Lawphil copy of RA 9344. Each `from` occurs once
# in the section's text as printed. Listed in source.json so a reader can trace them.
CORRECTIONS = {
    "ra9344": [
        ("sec4", '(e) "Child" refers', '(c) "Child" refers'),
        ("sec4", '(I) "Intervention"', '(l) "Intervention"'),
        ("sec4", '(0) "Offense"', '(o) "Offense"'),
        ("sec4", "Initial Contact With-the Child", "Initial Contact With the Child"),
        ("sec51", "A child\nin conflict", "A child in conflict"),
        ("sec7", "fiied", "filed"),
        ("sec7", "ofAge", "of Age"),
        ("sec21", "PA0", "PAO"),
        ("sec24", "1evels", "levels"),
        ("sec38", "chcumstances", "circumstances"),
        ("sec43", "Confedentiality", "Confidentiality"),
        ("sec70", "dfected", "affected"),
    ],
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_path(law: str, name: str) -> pathlib.Path:
    return DATA / law / "sources" / f"{name}.html"


def fetch() -> None:
    for law, spec in LAWS.items():
        for name, url in spec["pages"].items():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read()
            path = source_path(law, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
            print(name, sha256(body))


def clean(fragment: str) -> str:
    """Strip tags and entities, collapse whitespace, normalize to NFC."""
    text = re.sub(r"<cite>.*?</cite>", "", fragment, flags=re.S)  # site watermark
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


def paragraphs(raw: bytes) -> list[str]:
    """Return the cleaned body paragraphs of a Lawphil page, centered ones dropped."""
    page = raw.decode("cp1252", errors="strict")
    page = page[page.index('<hr color="#000080"') :]
    out = []
    for m in re.finditer(r"<p((?:\s[^>]*)?)>(.*?)(?=</p>|<p[\s>]|<dir>|</dir>|<table|$)", page, re.S):
        attrs, inner = m.group(1), m.group(2)
        if re.search(r'align="?center|class="(?:c|cb|c i)"', attrs, re.I):
            continue
        text = clean(inner)
        if text:
            out.append(text)
    return out


SEC_RE = re.compile(r"^(?:sec(?:tion|\.)?)\s*(\d+)(?:-([A-Z]))?\s*[.,]?\s*(.*)$", re.I | re.S)


def split_section(par: str) -> tuple[str, str] | None:
    """Return (id, rest) when a paragraph opens a section."""
    m = SEC_RE.match(par)
    if not m:
        return None
    return f"sec{m.group(1)}" + (f"-{m.group(2)}" if m.group(2) else ""), m.group(3)


def parse_sections(pars: list[str]) -> dict[str, list[str]]:
    """Group paragraphs by section id, in page order. Stops at the approval line."""
    sections: dict[str, list[str]] = {}
    current = None
    for par in pars:
        if re.match(r"Approved\b", par):
            break
        head = split_section(par)
        if head:
            current = head[0]
            sections[current] = [head[1]]
        elif current:
            sections[current].append(par)
    return sections


def parse_amending(pars: list[str]) -> dict[str, list[str]]:
    """Return section id -> full new paragraphs, from quoted blocks of an amending law.

    A paragraph that opens with a quoted `Sec. N` starts a section. Other quoted
    paragraphs continue it. `x x x` paragraphs are skipped: they mean "unchanged".
    """
    out: dict[str, list[str]] = {}
    current = None
    for par in pars:
        if not re.match(r'^["\u201c]', par):
            current = None
            continue
        body = re.sub(r'^["\u201c]\s*', "", par)
        if re.match(r"x\s*x\s*x\.?[\"\u201d]?$", body):
            if current:
                out[current].append("x x x")
            continue
        head = split_section(body)
        if head and re.match(r"sec", body, re.I):
            current = head[0]
            out[current] = [head[1]]
        elif current:
            out[current].append(body)
    for paras in out.values():
        paras[-1] = re.sub(r'["\u201d]$', "", paras[-1])
    return out


def section_key(sec_id: str) -> tuple[int, str]:
    m = re.match(r"sec(\d+)(?:-([A-Z]))?$", sec_id)
    return int(m.group(1)), m.group(2) or ""


def build_ra9346(pages: dict[str, bytes]) -> dict[str, list[str]]:
    return parse_sections(paragraphs(pages["ra9346"]))


def build_ra9344(pages: dict[str, bytes]) -> dict[str, list[str]]:
    base = parse_sections(paragraphs(pages["ra9344"]))
    new = parse_amending(paragraphs(pages["ra10630"]))
    for sec_id, paras in new.items():
        if not any(p.endswith("x x x") for p in paras):
            base[sec_id] = paras
            continue
        # Partial amendments: sec4 changes item (s), sec50 adds a paragraph.
        keep = [p for p in paras if not p.endswith("x x x")]
        if sec_id == "sec4":
            old = base["sec4"]
            at = next(i for i, p in enumerate(old) if p.startswith('(s) "Youth Detention Home"'))
            # keep[0] is the section opener, which the law prints in full: unchanged.
            base["sec4"] = old[:at] + keep[1:] + old[at + 1 :]
        elif sec_id == "sec50":
            base["sec50"] = base["sec50"] + paras[1:]
        else:
            raise ValueError(f"unhandled partial amendment {sec_id}")
    return dict(sorted(base.items(), key=lambda kv: section_key(kv[0])))


def build_act4103(pages: dict[str, bytes]) -> dict[str, list[str]]:
    base = parse_sections(paragraphs(pages["act4103"]))
    for name in ("act4225", "ra4203"):
        for sec_id, paras in parse_amending(paragraphs(pages[name])).items():
            if any(p.endswith("x x x") for p in paras) or sec_id not in base:
                raise ValueError(f"unexpected amendment {name} {sec_id}")
            base[sec_id] = paras
    return dict(sorted(base.items(), key=lambda kv: section_key(kv[0])))


BUILDERS = {"ra9346": build_ra9346, "ra9344": build_ra9344, "act4103": build_act4103}


def apply_corrections(law: str, sections: dict[str, list[str]]) -> list[dict]:
    done = []
    for sec_id, old, new in CORRECTIONS.get(law, []):
        text = "\n".join(sections[sec_id])
        if text.count(old) != 1:
            raise ValueError(f"correction not unique: {sec_id} {old!r}")
        sections[sec_id] = text.replace(old, new).split("\n")
        done.append({"article": sec_id, "from": old, "to": new})
    return done


def load_pages(law: str) -> dict[str, bytes]:
    return {name: source_path(law, name).read_bytes() for name in LAWS[law]["pages"]}


HEADING_RE = re.compile(r"^(.{1,200}?\.)\s[-\u2013]\s(.*)$", re.S)


def build_law(law: str) -> tuple[dict, dict]:
    sections = BUILDERS[law](load_pages(law))
    corrections = apply_corrections(law, sections)
    articles = []
    for sec_id, paras in sections.items():
        text = "\n".join(p for p in paras if p)
        heading = ""
        m = HEADING_RE.match(text) if law == "ra9344" else None
        if m:
            heading, text = m.group(1), m.group(2)
        articles.append({"id": sec_id, "heading": heading, "text": text})
    # Dump prints no date for an instrument of provisions, so text.json has none.
    text_json = {"articles": articles}
    source_json = {
        "law": law,
        "title": LAWS[law]["title"],
        "date": LAWS[law]["date"],
        "sources": [
            {
                "name": name,
                "url": LAWS[law]["pages"][name],
                "sha256": sha256(raw),
                "file": f"sources/{name}.html",
            }
            for name, raw in load_pages(law).items()
        ],
        "corrections": corrections,
    }
    return text_json, source_json


def dump_json(obj: dict) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


# Act No. 4103 as an instrument with history (data/act4103/instrument.json).
# Each law takes effect on approval, per its own effectivity clause: Act No.
# 4103 Sec. 12 (approved 1933-12-05), Act No. 4225 Sec. 4 (approved 1935-08-08),
# RA 4203 Sec. 2 (approved 1965-06-19).
HISTORY_BASE = {"law": "act4103", "effective": "1933-12-05"}
HISTORY_LAWS = [
    {
        "id": "act4225",
        "title": "An Act to Amend Sections One, Two and Eight of Act Numbered Four Thousand One Hundred Three, Commonly Known as the Indeterminate Sentence Law",
        "kind": "Act",
        "number": "4225",
        "approved": "1935-08-08",
        "effective": "1935-08-08",
    },
    {
        "id": "ra4203",
        "title": "An Act to Amend Sections Three and Four of Act Numbered Four Thousand One Hundred and Three, as Amended, Otherwise Known as the Indeterminate Sentence Law",
        "kind": "RA",
        "number": "4203",
        "approved": "1965-06-19",
        "effective": "1965-06-19",
    },
]


def section_number(sec_id: str) -> str:
    """`sec4` -> `4`, the edit-format id of a section."""
    return sec_id.removeprefix("sec")


def build_history() -> dict[str, str]:
    """Relative path under data/act4103/ -> content, for the history files.

    The base version is the 1933 text. Each amending law becomes `replace`
    edits with the whole new section, from its quoted blocks.
    """
    pages = load_pages("act4103")
    base = parse_sections(paragraphs(pages["act4103"]))
    version = {
        "date": HISTORY_BASE["effective"],
        "articles": [{"id": section_number(s), "heading": "", "text": "\n".join(p for p in paras if p)} for s, paras in base.items()],
    }
    files = {f"versions/{HISTORY_BASE['effective']}.json": json.dumps(version, ensure_ascii=False, indent=2) + "\n"}
    laws = []
    for spec in HISTORY_LAWS:
        name = spec["id"]
        amended = parse_amending(paragraphs(pages[name]))
        edits = []
        for sec_id, paras in amended.items():
            if any(p.endswith("x x x") for p in paras) or sec_id not in base:
                raise ValueError(f"unexpected amendment {name} {sec_id}")
            edits.append({"op": "replace", "article": section_number(sec_id), "text": "\n".join(p for p in paras if p)})
        files[f"edits/{name}.json"] = json.dumps({"law": name, "edits": edits}, ensure_ascii=False, indent=2) + "\n"
        laws.append({
            **spec,
            "changes": [{"article": e["article"], "action": "amend"} for e in edits],
            "source": LAWS["act4103"]["pages"][name],
            "sha256": sha256(pages[name]),
            "evidence": "amends Act No. 4103 by name in its title; effective on approval per its own clause; the saved page is data/act4103/sources/" + name + ".html",
        })
    files["amendments.json"] = json.dumps({"laws": laws}, ensure_ascii=False, indent=2) + "\n"
    sums = "".join(f"{sha256(raw)}  {name}.html\n" for name, raw in sorted(pages.items()))
    files["sources/SHA256SUMS"] = sums
    return files


def write_history() -> None:
    for rel, text in build_history().items():
        path = DATA / "act4103" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(path.relative_to(ROOT))


def build() -> None:
    for law in LAWS:
        text_json, source_json = build_law(law)
        (DATA / law / "text.json").write_text(dump_json(text_json), encoding="utf-8")
        (DATA / law / "source.json").write_text(dump_json(source_json), encoding="utf-8")
        print(law, len(text_json["articles"]), "sections")


def lean_ident(sec_id: str) -> str:
    return sec_id.replace("-", "")


def lean_string(text: str) -> str:
    out = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{out}"'


def render_lean(law: str, text_json: dict) -> str:
    lines = [
        "-- Generated by tools/statutes.py. Do not edit by hand.",
        "import PhLaw.Kernel",
        f"namespace PhLaw.{law}",
        "open PhLaw",
    ]
    names = []
    for art in text_json["articles"]:
        name = lean_ident(art["id"])
        names.append(name)
        lines.append(f'def {name} : Provision := provision "{art["id"]}" {lean_string(art["heading"])} (text! {lean_string(art["text"])})')
    lines.append(f'register_instrument "{law}" [{", ".join(names)}]')
    lines.append(f"end PhLaw.{law}")
    return "\n".join(lines) + "\n"


def write_lean(out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for law, spec in LAWS.items():
        text_json = json.loads((DATA / law / "text.json").read_text(encoding="utf-8"))
        (out / f"{spec['module']}.lean").write_text(render_lean(law, text_json), encoding="utf-8")


def main() -> None:
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    if args[0] == "fetch":
        fetch()
    elif args[0] == "build":
        build()
    elif args[0] == "history":
        write_history()
    elif args[0] == "lean":
        out = ROOT / "PhLaw/Statutes"
        if "--out" in args:
            out = pathlib.Path(args[args.index("--out") + 1])
        write_lean(out)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
