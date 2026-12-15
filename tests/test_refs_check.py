"""Reference proofs (node `refs-check`).

tools/gen_refs.py reads every "Article N" and "Section N" of today's text and
writes data/refs/<id>.json (the reader's output) and PhLaw/Refs/*.lean (the
proofs that each reference resolves). These tests check that the generated files
are current, that the Lean lists hold exactly what the reader found, that the
reader's rules do what the header says, that every failing reference has a
finding, and that Lean rejects a mutated reference.
"""

import re
import subprocess
import sys

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import gen_refs as gr  # noqa: E402

REFS = ROOT / "PhLaw" / "Refs"
KEY = r"\[[\d, ]*\]"
PAIR = re.compile(rf"⟨({KEY}), ({KEY})⟩")


def module(inst: str):
    return REFS / f"{gr.cap(inst)}.lean"


def reader(inst: str) -> dict:
    return load_json(DATA / "refs" / f"{inst}.json")


def key_text(unit_id: str) -> str:
    return gr.key_lean(gr.unit_key(unit_id))


# ---------------------------------------------------------------- files


def test_generated_files_are_current():
    assert gr.main(["--check"]) == 0


def test_generator_is_deterministic():
    assert gr.outputs() == gr.outputs()


def test_every_instrument_has_a_module_and_an_import():
    assert set(gr.INSTRUMENTS) == {
        "rpc", "nirc", "civil", "family", "const", "ra9346", "ra9344", "act4103", "labor",
        "ra9165", "ra10175", "bp22", "ra3019", "pd1612", "ra9262", "lgc",
    }
    root = (ROOT / "PhLaw" / "Refs.lean").read_text(encoding="utf-8")
    for inst in gr.INSTRUMENTS:
        assert module(inst).exists()
        assert f"import PhLaw.Refs.{gr.cap(inst)}\n" in root
        assert (DATA / "refs" / f"{inst}.json").exists()
    assert "import PhLaw.Refs.Cross\n" in root


def test_new_theorems_are_in_the_axiom_audit():
    audit = (ROOT / "Audit.lean").read_text(encoding="utf-8")
    for inst in gr.INSTRUMENTS:
        assert f"#print axioms PhLaw.refs.{inst}.live_ok\n" in audit
        assert f"#print axioms PhLaw.refs.{inst}.resolved_ok\n" in audit
    assert "#print axioms PhLaw.refs.okAll_of_merge\n" in audit
    assert "#print axioms PhLaw.refs.rpc.fail_12_80\n" in audit


# ---------------------------------------------------------------- the Lean lists hold what the reader found


def lean_pairs(text: str, name: str) -> list[tuple[str, str]]:
    """The (source key, target key) pairs of `def <name>... : List Ref` blocks, in file order."""
    pairs = []
    for m in re.finditer(rf"^def {name}\d* : List Ref := \[\n(.*?)\n\]", text, re.M | re.S):
        pairs += PAIR.findall(m.group(1))
    return pairs


@pytest.mark.parametrize("inst", gr.INSTRUMENTS)
def test_lean_lists_hold_the_reader_output(inst):
    data = reader(inst)
    own = [r for r in data["refs"] if r["target_inst"] == inst]
    text = module(inst).read_text(encoding="utf-8")
    got = lean_pairs(text, "resolved")
    want = [(key_text(r["source"]), key_text(r["target"])) for r in own if r["ok"]]
    assert sorted(got) == sorted(want)
    failing = re.search(r"^def failing : List \(Ref × String\) := \[\n(.*?)\n\]", text, re.M | re.S)
    got_fail = PAIR.findall(failing.group(1)) if failing and failing.group(1).strip() else []
    want_fail = [(key_text(r["source"]), key_text(r["target"])) for r in own if not r["ok"]]
    assert sorted(got_fail) == sorted(want_fail)


def test_cross_lists_hold_the_reader_output():
    text = (REFS / "Cross.lean").read_text(encoding="utf-8")
    for (src, tgt), refs in gr.cross_groups({i: reader(i) for i in gr.INSTRUMENTS}).items():
        got = lean_pairs(text, f"{src}_{tgt}_resolved")
        want = [(key_text(r["source"]), key_text(r["target"])) for r in refs if r["ok"]]
        assert sorted(got) == sorted(want), (src, tgt)
        for r in refs:
            if not r["ok"]:
                assert f"theorem {src}_{tgt}_fail_{gr.theorem_suffix(r)} :" in text


@pytest.mark.parametrize("inst", gr.INSTRUMENTS)
def test_live_list_is_the_units_with_text(inst):
    text = module(inst).read_text(encoding="utf-8")
    m = re.search(r"^def live : List Key := \[\n(.*?)\n\]", text, re.M | re.S)
    keys = re.findall(KEY, m.group(1))
    units = [u for u in gr.today_units(inst) if u["text"].strip()]
    if inst == "const":
        units = [u for u in units if re.match(r"art\d", u["id"])]
    assert keys == [key_text(u["id"]) for u in units]
    assert reader(inst)["units_with_text"] == len(units)


def test_every_resolved_chunk_is_sorted_by_target():
    """`merge` walks the live keys once, so a chunk must be sorted by target key."""
    for inst in gr.INSTRUMENTS:
        text = module(inst).read_text(encoding="utf-8")
        for m in re.finditer(r"^def resolved\d+ : List Ref := \[\n(.*?)\n\]", text, re.M | re.S):
            targets = [eval(t) for _, t in PAIR.findall(m.group(1))]
            assert targets == sorted(targets), inst


# ---------------------------------------------------------------- the reader's rules


def read(inst: str, text: str, source: str = "x") -> list[tuple]:
    out = []
    for m in gr.mentions_in(inst, source, text):
        out.append((m["kind"], m.get("inst") or m.get("law", ""), m.get("target", "")))
    return out


def test_reader_reads_lists_and_ranges():
    assert read("civil", "under articles 1236 and 1237.") == [("ref", "civil", "1236"), ("ref", "civil", "1237")]
    assert read("civil", "Articles 1359 to 1369") == [("ref", "civil", "1359"), ("ref", "civil", "1369")]
    assert read("rpc", "Articles 294, 295, and 302") == [("ref", "rpc", n) for n in ("294", "295", "302")]
    # ", No. N" after a number is not a reference.
    assert read("civil", "articles 1317, 1403, No. 1, and 1404") == [("ref", "civil", n) for n in ("1317", "1403", "1404")]


def test_reader_reads_suffixes_and_paragraph_labels():
    assert read("rpc", "Article 266-A") == [("ref", "rpc", "266-A")]
    assert read("nirc", "Section 24(A)(1) and Section 125-A") == [("ref", "nirc", "24"), ("ref", "nirc", "125-A")]
    assert read("ra9344", "Sections 20, 20-A and 20-B") == [("ref", "ra9344", n) for n in ("sec20", "sec20-A", "sec20-B")]


def test_reader_follows_the_law_named_after_the_list():
    assert read("family", "Article 391 of the Civil Code") == [("ref", "civil", "391")]
    assert read("nirc", "Article 39 of the Revised Penal Code") == [("ref", "rpc", "39")]
    assert read("nirc", "Section 40(C)(2) of the NIRC") == [("ref", "nirc", "40")]
    assert read("ra9344", "Section 202 of the Revised Penal Code") == [("ref", "rpc", "202")]
    assert read("nirc", "Section 5 of Republic Act No. 7942") == [("other", "Republic Act No. 7942", "")]
    assert read("family", "Articles 17 and 18 of Presidential Decree No. 603") == [("other", "Presidential Decree No. 603", "")]
    assert read("nirc", "Section 3 of this Code") == [("ref", "nirc", "3")]


def test_reader_reads_a_law_named_before_the_list():
    got = read("rpc", "Act 666, sections 6 and 18.")
    assert [k for k, _, _ in got] == ["other"]


def test_reader_reads_roman_articles_of_the_constitution():
    assert read("ra9346", "Section 19, Article VII of the Constitution") == [("ref", "const", "art7.sec19")]
    assert read("family", "Article III of the Constitution") == [("ref", "const", "art3")]
    assert read("family", "Section 2 of Article IX-A of this Constitution") == [("ref", "const", "art9A.sec2")]


def test_reader_skips_what_is_not_a_unit_of_the_instrument():
    # A Section in a code of Articles is a division. An Article in a code of Sections likewise.
    assert read("civil", "Section 4, Chapter 3, Title I of this Book") == [("division", "", "")]
    assert read("nirc", "Article 5 of this Title") == [("division", "", "")]
    # Words and relative phrases are not read at all.
    assert read("civil", "the preceding article and article seventy-one") == []


def test_reader_finds_every_number_after_a_keyword():
    """Every `article N` or `Section N` in today's text is inside a list the reader took."""
    raw = re.compile(r"\b(?:articles?|arts?\.|sections?|secs?\.)\s*\(?\d", re.I)
    for inst in gr.INSTRUMENTS:
        for u in gr.today_units(inst):
            spans = [m.span() for m in gr.LIST.finditer(u["text"])]
            for m in raw.finditer(u["text"]):
                assert any(a <= m.start() < b for a, b in spans), (inst, u["id"], m.group(0))


def test_reader_agrees_with_the_constitution_reader():
    """The Constitution's references are read by tools/const_refs.py; the roman ones in its text are among them."""
    own = {(r["source"], r["target"]) for r in load_json(DATA / "const" / "references.json")["references"]}
    for m in gr.mentions("const"):
        if m["kind"] == "ref":
            assert (m["source"], m["target"]) in own, m


# ---------------------------------------------------------------- resolution and findings


def ids_with_text(inst: str) -> set[str]:
    """A second way to resolve: by id string, not by key."""
    out = set()
    for u in gr.today_units(inst):
        if u["text"].strip():
            out.add(u["id"].upper())
    return out


@pytest.mark.parametrize("inst", [i for i in gr.INSTRUMENTS if i != "const"])
def test_resolution_by_id_agrees_with_resolution_by_key(inst):
    for r in reader(inst)["refs"]:
        tinst = r["target_inst"]
        if tinst == "const":
            continue
        assert (r["target"].upper() in ids_with_text(tinst)) == r["ok"], (inst, r["source"], r["target"])


def test_const_refs_resolve_by_prefix():
    live = {u["id"] for u in gr.today_units("const") if u["text"].strip()}
    for r in reader("const")["refs"]:
        if r["target_inst"] == "const":
            hit = any(i == r["target"] or i.startswith(r["target"] + ".") for i in live)
            assert hit == r["ok"], r


def all_finding_ids() -> set[str]:
    ids = set()
    for path in (DATA / "findings").glob("*.json"):
        ids |= {f["id"] for f in load_json(path)["findings"]}
    return ids


def test_every_failing_reference_has_an_existing_finding():
    ids = all_finding_ids()
    failing = 0
    for inst in gr.INSTRUMENTS:
        for r in reader(inst)["refs"]:
            assert r["ok"] == ("finding" not in r)
            if not r["ok"]:
                failing += 1
                assert r["finding"] in ids, (inst, r)
    assert failing == 25


def test_a_failing_reference_without_a_finding_stops_the_generator(monkeypatch):
    monkeypatch.setattr(gr, "COVERED", {})
    with pytest.raises(ValueError, match="no finding covers it"):
        gr.build("rpc")


def test_new_findings_are_in_refs_check_json():
    data = load_json(DATA / "findings" / "refs-check.json")["findings"]
    assert {f["id"] for f in data} == {"refs-check-art80-named-by-12-24", "refs-check-ra9344-names-art202"}
    lean = (ROOT / "PhLaw" / "Findings" / "RefsCheck.lean").read_text(encoding="utf-8")
    refs = "".join(p.read_text(encoding="utf-8") for p in REFS.glob("*.lean"))
    for f in data:
        assert f["category"] == "reference" and f["proof"] == "lean"
        for name in f["names"]:
            short = name.rsplit(".", 1)[1]
            if name.startswith("PhLaw.Findings.RefsCheck."):
                assert re.search(rf"^(?:cite|theorem) {short}\b", lean, re.M), name
            else:
                assert f"theorem {short} :" in refs, name
        for q in f["quotes"]:
            assert q["text"] in lean


# ---------------------------------------------------------------- the Labor Code (node `labor-refs`)

# A reference of the Labor Code that resolves but names the wrong subject or paragraph, with the finding that says so.
LABOR_WRONG = {
    ("295", "16"): "labor-refs-art295-names-art16",
    ("246", "246"): "labor-refs-art246-names-itself",
    ("237", "284"): "labor-refs-art237-names-art284-source",
    ("41", "289"): "labor-refs-art41-names-289-290",
    ("41", "290"): "labor-refs-art41-names-289-290",
    ("248", "242"): "labor-refs-art248-names-art242-o",
    ("287", "302"): "labor-renumber-art302-retirement",
    ("287-A", "302"): "labor-renumber-art302-retirement",
}


def test_labor_reader_counts():
    data = reader("labor")
    refs = data["refs"]
    assert (len(refs), data["mentions"], len(data["other_law"])) == (31, 32, 4)
    assert all(r["ok"] and r["target_inst"] == "labor" for r in refs)
    assert data["out_of_scope"] == {"relative": 33, "words": 0, "division": 1, "unread": 0}
    assert data["units"] == 393 and data["units_with_text"] == 306


def test_labor_references_that_name_the_wrong_subject_are_linked_to_findings():
    ids = all_finding_ids()
    pairs = {(r["source"], r["target"]) for r in reader("labor")["refs"]}
    for pair, finding in LABOR_WRONG.items():
        assert pair in pairs, pair
        assert finding in ids, finding


def test_one_instrument_names_an_article_of_the_labor_code():
    """RA 9165 Sec. 36 names Art. 282; no other instrument cites an article of the Code by number."""
    for inst in gr.INSTRUMENTS:
        if inst != "labor":
            cited = [(r["source"], r["target"]) for r in reader(inst)["refs"] if r["target_inst"] == "labor"]
            assert cited == ([("36", "282")] if inst == "ra9165" else []), inst
            assert not [o for o in reader(inst)["other_law"] if "abor" in o["law"] or "442" in o["law"]], inst


def test_reader_resolves_the_labor_code_by_name():
    assert read("nirc", "under Article 281 of the Labor Code") == [("ref", "labor", "281")]
    assert read("civil", "Article 5 of Presidential Decree No. 442") == [("ref", "labor", "5")]
    assert read("labor", "Articles 253, 253-A and 256 of this Code") == [("ref", "labor", n) for n in ("253", "253-A", "256")]
    # A Section of a law is not a unit of the Code.
    assert read("labor", "Section 40 of Presidential Decree No. 1177") == [("other", "Presidential Decree No. 1177", "")]


def test_labor_findings_quote_the_text_and_name_their_cites():
    data = load_json(DATA / "findings" / "labor-refs.json")["findings"]
    assert len(data) == 16 and len({f["id"] for f in data}) == 16
    lean = (ROOT / "PhLaw" / "Findings" / "LaborRefs.lean").read_text(encoding="utf-8")
    versions = {p.stem: {a["id"]: a for a in load_json(p)["articles"]} for p in (DATA / "labor" / "versions").glob("*.json")}
    for f in data:
        assert f["file"] == "PhLaw/Findings/LaborRefs.lean" and f["instrument"] == ["labor"]
        for name in f["names"]:
            if name.startswith("PhLaw.Findings.LaborRefs."):
                short = name.rsplit(".", 1)[1]
                assert re.search(rf"^(?:cite|theorem) {short}\b", lean, re.M), name
        for q in f["quotes"]:
            art = q["article"].removeprefix("labor.art")
            art = re.sub(r"([0-9])([A-Za-z])$", lambda m: f"{m.group(1)}-{m.group(2)}", art)
            text = versions[q["at"]][art]["text"]
            assert q["text"] in text, (f["id"], q)
    for pair, finding in LABOR_WRONG.items():
        assert finding in {f["id"] for f in data} or finding.startswith("labor-renumber-")


def test_every_mention_is_counted_once():
    """Every mention is a reference, an other-law mention, or out of scope."""
    for inst in gr.INSTRUMENTS:
        data = reader(inst)
        assert data["mentions"] == sum(r["mentions"] for r in data["refs"])
        assert set(data["out_of_scope"]) == {"relative", "words", "division", "unread"}


# ---------------------------------------------------------------- Lean rejects a mutated reference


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
    assert (run.returncode != 0) == bool(failed), run.stdout[-400:]
    return failed


def test_lean_rejects_a_mutated_reference(tmp_path):
    """On the code: a reference to a unit that does not exist, a failing one that resolves, a dropped live key."""
    text = module("rpc").read_text(encoding="utf-8")
    assert lean_failures(text, tmp_path) == set()
    # A reference that resolves, changed to name Art. 80 (key 2560, no text today).
    pair = PAIR.search(re.search(r"^def resolved0 : List Ref := \[\n(.*?)\n\]", text, re.M | re.S).group(1))
    source, target = pair.groups()
    mutant = text.replace(pair.group(0), f"⟨{source}, [2560]⟩", 1)
    assert mutant != text
    assert lean_failures(mutant, tmp_path) >= {"resolved0_ok"}
    # A failing reference, changed to name Art. 25 (it has text), no longer fails.
    fail = f"theorem fail_12_80 : (⟨[384], [2560]⟩ : Ref).ok live = false"
    assert fail in text
    mutant = text.replace(fail, fail.replace("[2560]", "[800]"))
    assert lean_failures(mutant, tmp_path) == {"fail_12_80"}
    # A live key dropped: `live` is no longer what the kernel computes from the articles.
    keys = re.search(r"^def live : List Key := \[\n(.*?)\n\]", text, re.M | re.S)
    first = re.search(KEY, keys.group(1))
    mutant = text[: keys.start(1) + first.start()] + text[keys.start(1) + first.end() + 2:]
    assert mutant != text
    assert "live_ok" in lean_failures(mutant, tmp_path)


# ---------------------------------------------------------------- the six special penal laws (node `spl-refs`)

SPL = ["ra9165", "ra10175", "bp22", "ra3019", "pd1612", "ra9262"]
# The reader's output per law: (pairs, mentions, other-law mentions, relative, words).
SPL_COUNTS = {
    "ra9165": (45, 46, 3, 39, 0),
    "ra10175": (6, 13, 1, 2, 0),
    "bp22": (0, 0, 0, 0, 0),
    "ra3019": (6, 6, 0, 5, 2),
    "pd1612": (0, 0, 0, 3, 0),
    "ra9262": (9, 25, 3, 7, 0),
}


@pytest.mark.parametrize("inst", SPL)
def test_spl_reader_counts_and_every_reference_resolves(inst):
    data = reader(inst)
    pairs, mentions, other, relative, words = SPL_COUNTS[inst]
    assert (len(data["refs"]), data["mentions"], len(data["other_law"])) == (pairs, mentions, other)
    assert (data["out_of_scope"]["relative"], data["out_of_scope"]["words"]) == (relative, words)
    assert all(r["ok"] for r in data["refs"]) and data["units"] == data["units_with_text"]
    # Targets are the ids of the law's own Sections ("77"), not "sec77".
    assert all(re.fullmatch(r"\d+(-[A-Z])?", r["target"]) for r in data["refs"])
    assert set(data) >= {"law_mentions"}


def test_spl_cross_references():
    cross = {(i, r["target_inst"], r["target"]) for i in SPL for r in reader(i)["refs"] if r["target_inst"] != i}
    assert cross == {("ra9165", "labor", "282"), ("ra10175", "rpc", "355"), ("ra9262", "family", "73"), ("ra9262", "family", "58")}


def test_a_section_of_a_rule_is_not_a_section_of_the_act():
    text = "Notwithstanding the provisions of Section 17, Rule 119 of the Revised Rules of Criminal Procedure and Section 5, Rule 113 of the Rules of Court."
    assert [m["kind"] for m in gr.mentions_in("ra9165", "33", text)] == ["other", "other"]
    assert read("ra9165", "pursuant to Section 5 of this Act") == [("ref", "ra9165", "5")]
    # A list of Sections of an Article is read as the Act's own Sections.
    assert read("ra9165", "Sections 7, 11 and 12, Article II of this Act") == [("ref", "ra9165", n) for n in ("7", "11", "12")]


def test_spl_law_mentions_name_the_laws_by_number_and_title():
    found = lambda inst: {m["law"] for m in reader(inst)["law_mentions"]}
    assert found("ra9165") >= {"ra6425", "act3814", "pd603", "pd1179", "ra7659", "rpc", "labor", "civil", "rules"}
    assert found("ra3019") == {"ra1379", "rpc"}
    assert found("bp22") == {"rpc"} and found("pd1612") == {"rpc"}
    assert gr.law_mentions_in("x", "Republic Act Numbered One thousand three hundred seventy-nine, a public")[0]["law"] == "ra1379"


def test_every_mention_of_a_repealed_law_has_a_finding():
    """RA 6425 is repealed by RA 9165 Sec. 100: each mention of it by a law in force is a fossil finding."""
    ids = all_finding_ids()
    mentions = [(i, m["source"]) for i in SPL for m in reader(i)["law_mentions"] if m["law"] == "ra6425"]
    assert mentions == [("ra9165", "55"), ("ra9165", "100")]
    findings = {f["id"]: f for f in load_json(DATA / "findings" / "spl-refs.json")["findings"]}
    fossil = findings["spl-refs-ra9165-names-ra6425"]
    assert fossil["category"] == "fossil" and {"ra9165.sec55", "ra9165.sec66", "ra9165.sec100"} <= set(fossil["articles"])
    assert "spl-refs-ra10175-sec8-names-repealed-4c1" in ids


def lean_names(file: str) -> set[str]:
    text = (ROOT / file).read_text(encoding="utf-8")
    space = re.search(r"^namespace (\S+)", text, re.M).group(1)
    return {f"{space}.{n}" for n in re.findall(r"^(?:cite|theorem) ([\w']+)", text, re.M)}


@pytest.mark.parametrize("name,file,count", [("spl-refs", "PhLaw/Findings/SplRefs.lean", 11), ("spl-typos", "PhLaw/Findings/SplTypos.lean", 8)])
def test_spl_findings_name_theorems_and_quote_the_text(name, file, count):
    data = load_json(DATA / "findings" / f"{name}.json")["findings"]
    assert len(data) == count
    own = lean_names(file)
    generated = set()
    for path in sorted((ROOT / "PhLaw" / "Refs").glob("*.lean")) + sorted((ROOT / "PhLaw" / "Numbering").glob("*.lean")):
        text = path.read_text(encoding="utf-8")
        space = re.search(r"^namespace (\S+)", text, re.M).group(1)
        generated |= {f"{space}.{n}" for n in re.findall(r"^theorem ([\w']+)", text, re.M)}
    versions = {}
    for f in data:
        assert f["file"] == file
        for n in f["names"]:
            assert n in own | generated, (f["id"], n)
        for qt in f["quotes"]:
            inst, art = qt["article"].split(".")
            v = versions.setdefault((inst, qt["at"]), None)
            files = sorted((DATA / inst / "versions").glob("*.json")) if inst != "rpc" else sorted((DATA / "rpc" / "versions").glob("*.json"))
            on_or_before = [p for p in files if p.stem <= qt["at"]]
            arts = {a["id"]: a for a in load_json(on_or_before[-1])["articles"]}
            assert qt["text"] in arts[art.removeprefix("sec").removeprefix("art")]["text"], (f["id"], qt)
    # Every cite of the Lean file is named by a finding.
    named = {n for f in data for n in f["names"]}
    cites = set(re.findall(r"^cite ([\w']+)", (ROOT / file).read_text(encoding="utf-8"), re.M))
    prefix = file.split("/")[-1].removesuffix(".lean")
    unnamed = {c for c in cites if f"PhLaw.Findings.{prefix}.{c}" not in named}
    assert not unnamed, unnamed


def test_spl_numbers_in_statements_match_the_reader():
    text = " ".join(f["statement"] for f in load_json(DATA / "findings" / "spl-refs.json")["findings"] if f["id"] == "spl-refs-all-resolve")
    total_mentions = sum(reader(i)["mentions"] for i in SPL)
    total_pairs = sum(len(reader(i)["refs"]) for i in SPL)
    assert f"{total_mentions} times" in text and f"{total_pairs} references" in text
    assert sum(len(reader(i)["other_law"]) for i in SPL) == 7
    assert sum(reader(i)["out_of_scope"]["relative"] for i in SPL) == 56


# ---------------------------------------------------------------- the Local Government Code (node `lgc-refs`)


def test_lgc_reader_counts_and_every_reference_resolves():
    data = reader("lgc")
    assert (len(data["refs"]), data["mentions"], len(data["other_law"])) == (68, 70, 9)
    assert (data["out_of_scope"]["relative"], data["out_of_scope"]["words"]) == (48, 0)
    assert all(r["ok"] for r in data["refs"]) and data["units"] == 536 and data["units_with_text"] == 516
    assert all(r["target_inst"] == "lgc" and re.fullmatch(r"\d+", r["target"]) for r in data["refs"])
    assert len({r["source"] for r in data["refs"]}) == 41 and len({r["target"] for r in data["refs"]}) == 28


def test_lgc_names_no_section_of_a_repealed_section():
    """No reference names Sec. 329, Secs. 423 to 439, Sec. 212 or Sec. 219: repealed Sections have no text."""
    targets = {int(r["target"]) for r in reader("lgc")["refs"]}
    assert not targets & ({329, 212, 219} | set(range(423, 440)))


def test_a_section_of_another_law_is_not_a_section_of_the_code():
    """The class of bug found in `spl-refs`: 'Section N of <other law>' read as a Section of the Code."""
    mentions = lambda text: [(m["kind"], m.get("target") or m.get("law")) for m in gr.mentions_in("lgc", "1", text)]
    assert mentions("as provided for in Section 103 of Batas Pambansa Blg. 337 is") == [("other", "Batas Pambansa Blg. 337")]
    assert mentions("governed by Section 65 of said Act.") == [("other", "said Act")]
    assert mentions("Section 3, a (3) and b (2) of Republic Act No. 5447 regarding") == [("other", "Republic Act No. 5447")]
    assert mentions("Sec. 2 of Republic Act No. 6637.") == [("other", "Republic Act No. 6637")]
    assert mentions("Section 17, Rule 119 of the Rules of Court") == [("other", "Rule 119 of the Rules of Court")]
    # The Code's own Sections, with a space before the paragraph letter.
    assert mentions("mentioned in Sections 2 (c) and 26 hereof") == [("ref", "2"), ("ref", "26")]
    assert mentions("provided for in Section 44, Book I of this Code") == [("ref", "44")]
    # Another instrument is still read: the number is a Section of the Code only when no law is named.
    assert mentions("under Section 139 of this Code") == [("ref", "139")]


def test_lgc_law_mentions_name_the_repealed_laws():
    laws = [(m["source"], m["law"]) for m in reader("lgc")["law_mentions"] if m["law"] in ("bp337", "pd231")]
    assert laws == [("532", "bp337"), ("532", "bp337"), ("534", "bp337"), ("534", "pd231")]
    findings = {f["id"]: f for f in load_json(DATA / "findings" / "lgc-refs.json")["findings"]}
    fossil = findings["lgc-refs-sec532-names-repealed-bp337"]
    assert fossil["category"] == "fossil" and {"lgc.sec532", "lgc.sec534"} <= set(fossil["articles"])
    assert "lgc-refs-other-laws-not-read" in findings


def test_lgc_text_has_no_structure_line_inside_a_section():
    """Three lines of the E-Library page that outline the Code are not centred; they must not be in a Section's text."""
    for date_file in sorted((DATA / "lgc" / "versions").glob("*.json")):
        for a in load_json(date_file)["articles"]:
            for line in (a["text"] or "").split("\n"):
                assert not re.match(r"^(CHAPTER \d+\s*\.?\s*-|Article (One|Two|Three)\.? ?-)", line), (date_file.name, a["id"], line)
