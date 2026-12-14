"""Build data/labor/edits/<law>.json for the 23 Labor Code laws of 1986 to 2019 (node labor-edits-b).

Run from the repo root: python3 -I docs/roadmaps/v1/nodes/labor-edits-b/build_edits.py
It starts from the last version of labor-edits-a (data/labor/versions/1986-01-26.json), reads the
saved law pages in data/labor/sources/, replays each law on the running text so that a law that
prints only some paragraphs of an article gives the whole new article, and writes one edit file per
law. Line numbers are those of `lines(name)` in labor-edits-a/build_edits.py: the page walked by
tools/parse_labor.py's Walker, one line per paragraph, list item or table row.
It is a build aid, not part of the checks: the versions and the Lean come from tools/replay.py
and tools/gen_lean.py on the full list.
"""

from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools"))
import replay as rp  # noqa: E402

_spec = importlib.util.spec_from_file_location("ba", ROOT / "docs/roadmaps/v1/nodes/labor-edits-a/build_edits.py")
ba = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ba)
lines, norm, unquote, strip_head, label_of, setp, addp, delp = (
    ba.lines, ba.norm, ba.unquote, ba.strip_head, ba.label_of, ba.setp, ba.addp, ba.delp,
)
OUT = ROOT / "data/labor/edits"
E = "sc-elibrary-"
KEEP_CAPS = {"SG", "DOLE", "NLRC", "SSS", "PD", "RA", "EO"}


def decap(s: str) -> str:
    """RA 9347 prints each changed word in capitals. Write them as ordinary words."""

    def fix(m):
        word = m.group(0)
        if word in KEEP_CAPS:
            return word
        out = word.lower()
        before = s[: m.start()].rstrip()
        if not before or before.endswith((".", ":", '"')):
            out = out[0].upper() + out[1:]
        return out

    return re.sub(r"\b[A-Z]{2,}(?:-[A-Z]+)?\b", fix, s)


def paras(name, i, j=None):
    j = i if j is None else j
    return [unquote(t) for t in lines(name)[i : j + 1]]


class Builder(ba.Builder):
    def __init__(self):
        self.articles = rp.load(ROOT / "data/labor/versions/1986-01-26.json")["articles"]
        self.files: dict[str, dict] = {}
        self.corr: list[dict] = []

    def write(self):
        OUT.mkdir(parents=True, exist_ok=True)
        for law_id, data in self.files.items():
            (OUT / f"{law_id}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def start(self, law_id, corrections=()):
        self.law_id, self.edits, self.fixes = law_id, [], [list(f) + [0] for f in corrections]

    def emit(self, e):
        """Apply the corrections that are due, then the edit, to the running text."""
        if e["op"] != "repeal":
            for f in self.fixes:
                if f[0] == e["article"] and f[1] in e["text"]:
                    e["text"] = e["text"].replace(f[1], f[2])
                    f[-1] += 1
        self.edits.append(e)
        self.articles = rp.apply_edits(self.articles, self.law_id, [e])


def art(name, i, j, heading):
    """Heading and paragraphs of an article printed on lines i to j as `Art. N. Heading. - text`."""
    ls = paras(name, i, j)
    first = strip_head(ls[0], heading)
    ls = ([first] if first else []) + ls[1:]
    return heading + ".", ls


def main():
    b = Builder()

    def P(art_id, name, i, j, heading, after=None, note=None, cap=False):
        h, t = art(name, i, j, heading)
        if cap:
            t = [decap(x) for x in t]
        b.emit(b.put(art_id, h, t, after, note))

    def PART(art_id, fn, note, heading=None):
        b.emit(b.partial(art_id, fn, note, heading))

    # ---- EO 47, 1986-10-13: Arts. 213 to 216 (the page prints them under Sec. 1)
    L = "eo47"
    b.start(L)
    P("213", L, 8, 10, "National Labor Relations Commission")
    P("214", L, 11, 11, "Headquarters and branches")
    P("215", L, 12, 14, "Appointment and qualifications")
    P("216", L, 15, 15, "Salaries")
    b.finish()

    # ---- EO 126, 1987-01-31: Sec. 19(c) adds the ECC's Executive Director to the Commission of Art. 176
    b.start("eo126")

    def eo126_176(ls):
        old = "composed of four ex-officio members: The Secretary of Labor as Chairman, the GSIS General Manager, the SSS Administrator, the Chairman of the Philippine Medical Care Commission; and two appointive members"
        new = "composed of five ex-officio members: The Secretary of Labor as Chairman, the GSIS General Manager, the SSS Administrator, the Chairman of the Philippine Medical Care Commission, the Executive Director of the ECC; and two appointive members"
        assert ls[0].count(old) == 1
        return [ls[0].replace(old, new)] + ls[1:]

    PART(
        "176",
        eo126_176,
        "Sec. 19(c): the ECC is reorganized to include its Executive Director as an ex-oficio member. The order prints no article text; the composition sentence of paragraph (a) takes one more ex-officio member, in the order's words (Executive Director of the ECC).",
    )
    b.finish()

    # ---- EO 111, 1987-03-03
    L = "eo111"
    b.start(L)
    P("60", L, 7, 7, "Employment of apprentices")
    P("61", L, 8, 8, "Contents of apprenticeship agreements")
    PART("128", lambda ls: setp(ls, "b", paras(L, 10)), "Sec. 2 replaces paragraph (b).")
    PART("211", lambda ls: setp(ls, "c", paras(L, 12)), "Sec. 3 replaces paragraph (c).")
    PART("234", lambda ls: setp(ls, "c", paras(L, 14)), "Sec. 4 replaces paragraph (c).")
    b.emit(
        b.repeal(
            "237-a",
            "Sec. 5 repeals the provisions that restructure the labor movement along the one-union-one-industry policy. The order names them as Article 258 and the second paragraphs of Articles 239 and 241 (printed numbers); this is the article on the conditions for registration of federations (printed 238 on the Lawphil consolidated page, 'Repealed by Executive Order No. 111').",
        )
    )
    PART(
        "238",
        lambda ls: ls[:1],
        "Sec. 5: the second paragraph (the Bureau restructures all registered labor organizations) is repealed.",
    )
    PART(
        "240",
        lambda ls: ls[:1],
        "Sec. 5: the second paragraph (incumbent affiliates may disaffiliate only to join a federation of their own industry or region) is repealed.",
    )
    P("244", L, 17, 17, "Right of employees in the public service", note="Sec. 6 prints Art. 245.")
    P("256", L, 19, 19, "Representation issues in organized establishments", note="Sec. 7 prints Art. 257.")
    P("257", L, 20, 20, "Petitions in unorganized establishments", note="Sec. 7 prints Art. 258.")
    PART("263", lambda ls: setp(setp(ls, "c", paras(L, 22)), "f", paras(L, 23)), "Sec. 8 replaces paragraphs (c) and (f); it prints them as Art. 264.")
    PART("264", lambda ls: setp(ls, "d", paras(L, 25)), "Sec. 9 replaces paragraph (d); it prints Art. 265.")
    b.finish()

    # ---- EO 179, 1987-06-08
    L = "eo179"
    b.start(
        L,
        [
            (
                "191",
                "resulting in temporary total disability or fraction thereof be paid",
                "resulting in temporary total disability shall for each day of such a disability or fraction thereof be paid",
                "sc-elibrary-eo179",
            ),
        ],
    )
    PART("167", lambda ls: setp(ls, "w", paras(L, 8)), "Sec. 1 replaces paragraph (w).")
    first = strip_head(paras(L, 10)[0], "Temporarily total disability")
    PART("191", lambda ls: setp(ls, "a", [first]), "Sec. 2 replaces paragraph (a); paragraph (b) stays (the page prints it unchanged).")
    PART("194", lambda ls: setp(ls, "d", paras(L, 13)), "Sec. 3 replaces paragraph (d).")
    b.finish()

    # ---- EO 252, 1987-08-03
    L = "eo252"
    b.start(L)
    P("213", L, 6, 8, "National Labor Relations Commissions")
    P("214", L, 9, 9, "Headquarters, Branches and Provincial Extension Units")
    P("215", L, 10, 12, "Appointment and Qualifications")
    b.finish()

    # ---- RA 6715, 1989-03-21 (Lawphil page ra6715; numbers are the final ones)
    L = "ra6715"
    b.start(
        L,
        [
            (
                "218",
                "greater injury will be inflicted upon defendants",
                "greater injury will be inflicted upon complainant by the denial of relief than will be inflicted upon defendants",
                E + "ra6715",
            ),
            (
                "242",
                "calendar days before, or during",
                "calendar days before the expiration of the existing collective bargaining agreement, or during",
                E + "ra6715",
            ),
        ],
    )
    P("110", L, 6, 6, "Worker preference in case of bankruptcy")
    P("129", L, 8, 10, "Recovery of wages, simple money claims and other benefits")
    P("211", L, 12, 20, "Declaration of policy")
    h, t = art(L, 22, 40, "Definitions")
    b.emit(b.put("212", h, t))
    P("213", L, 42, 50, "National Labor Relations Commission")
    P("214", L, 52, 52, "Headquarters, branches and provincial extension units")
    P("215", L, 54, 57, "Appointment and qualification")
    P("216", L, 59, 59, "Salaries, benefits and other emoluments")
    h, t = art(L, 61, 69, "Jurisdiction of Labor Arbiters and the Commission")
    b.emit(b.put("217", h, t))

    def ra6715_218(ls):
        ls = setp(ls, "a", paras(L, 71))
        ls = setp(ls, "d", paras(L, 72, 74))
        return setp(ls, "e", paras(L, 75, 82))

    PART("218", ra6715_218, "Sec. 10 replaces paragraphs (a), (d) and (e).")
    P("221", L, 84, 85, "Technical rules not binding and prior resort to amicable settlement")
    P("223", L, 87, 98, "Appeal")
    P("224", L, 100, 101, "Execution of decisions, orders, or awards")
    b.emit(b.partial("226", lambda ls: ls[:1] + paras(L, 103) + ls[2:], "Sec. 14 replaces the second paragraph."))
    P("230", L, 105, 105, "Appointment of bureau personnel")
    P("231", L, 106, 110, "Registry of unions and file of collective agreements")
    P("232", L, 111, 111, "Prohibition on certification")
    PART("241", lambda ls: setp(setp(ls, "c", paras(L, 113)), "j", paras(L, 114, 115)), "Sec. 16 replaces paragraphs (c) and (j).")
    P("242", L, 117, 124, "Rights of legitimate labor organizations")
    P("245", L, 126, 126, "Ineligibility of managerial employees to join any labor organization; right of supervisory employees")
    PART("247", lambda ls: ls[:2] + paras(L, 128) + ls[3:], "Sec. 19 replaces the third paragraph.")
    P("250", L, 130, 135, "Procedure in collective bargaining")
    P("253-A", L, 137, 137, "Terms of a collective bargaining agreement", after="253")
    P("255", L, 139, 140, "Exclusive bargaining representation and workers' participation in policy and decision-making")
    P("256", L, 142, 143, "Representation issue in organized establishments")
    P("257", L, 145, 145, "Petitions in unorganized establishment")
    P("259", L, 147, 147, "Appeal from certification election orders")
    b.emit(b.repeal("259-a", "Sec. 26's new Art. 260 takes over the subject (provisions that ensure mutual observance of the agreement and a grievance machinery)."))
    P("260", L, 150, 152, "Grievance machinery and voluntary arbitration", note="Sec. 26 puts the grievance machinery and voluntary arbitration in one chapter; Arts. 260 and 261 of PD 850 and BP 130 are replaced.")
    P("261", L, 153, 154, "Jurisdiction of voluntary arbitrator and panel of voluntary arbitrators")
    P("262", L, 155, 155, "Jurisdiction over other labor disputes", after="261")
    # the page runs a quoted paragraph into the one before it, behind a stray quotation mark
    h, t = art(L, 156, 159, "Procedures")
    t = [y for x in t for y in x.replace('days from the date of submission of the dispute to voluntary arbitration. "The award', "days from the date of submission of the dispute to voluntary arbitration.\n\"The award").split("\n")]
    t = [x[1:] if x.startswith('"') else x for x in t]
    b.emit(b.put("262-A", h, t, "262", "Split at the page's stray quotation mark: the award paragraph is its own paragraph."))
    P("262-B", L, 160, 165, "Cost of voluntary arbitration and voluntary arbitrator's fee", after="262-A")

    def ra6715_263(ls):
        ls = setp(ls, "g", paras(L, 167, 169))
        return setp(ls, "i", paras(L, 170))

    PART("263", ra6715_263, "Sec. 27 replaces paragraphs (g) and (i).")
    P("265", L, 172, 173, "Improved offer balloting", after="264", note="Sec. 28 incorporates the article in lieu of Art. 265, which BP 130 repealed.")
    P("269", L, 175, 175, "Prohibition against aliens; Exceptions", after="265")
    PART("272", lambda ls: [strip_head(paras(L, 177)[0], "Penalties")] + ls[1:], "Sec. 30 replaces paragraph (a).")
    P("274", L, 179, 179, "Visitorial power")
    P("275", L, 181, 182, "Tripartism and tripartite conferences")

    def ra6715_277(ls):
        ls = setp(ls, "a", paras(L, 184))
        ls = setp(ls, "b", paras(L, 185))
        ls = setp(ls, "c", paras(L, 186))
        ls = setp(ls, "f", paras(L, 187, 189))
        ls = setp(ls, "h", paras(L, 190))
        return addp(ls, "h", paras(L, 191, 193))

    PART("277", ra6715_277, "Sec. 33 replaces paragraphs (a), (b), (c), (f) and (h) and adds (i).")
    P("279", L, 195, 195, "Security of Tenure")
    b.finish()

    # ---- RA 6725, 1989-06-01
    L = "ra6725"
    b.start(L)
    P("135", L, 6, 10, "Discrimination Prohibited")
    b.finish()

    # ---- RA 6727, 1989-06-30
    L = "ra6727"
    b.start(L)
    P("99", L, 9, 9, "Regional Minimum Wages")
    P("120", L, 10, 10, "Creation of the National Wages and Productivity Commission")
    P("121", L, 11, 23, "Powers and Functions of the Commission")
    P("122", L, 24, 34, "Creation of Regional Tripartite Wages and Productivity Boards", after="121")
    P("123", L, 35, 38, "Wage Order")
    b.emit(b.repeal("124-a", "Effectivity of the Wage Order: the new Art. 123 carries the effectivity of a Wage Order."))
    P("124", L, 39, 57, "Standards/Criteria for Minimum Wage Fixing")
    P("126", L, 58, 58, "Prohibition Against Injunction")
    P("127", L, 59, 59, "Non-diminution of Benefits")
    b.finish()

    # ---- RA 7641, 1992-12-29
    L = "ra7641"
    b.start(L, [("287", "not more than (10) employees", "not more than ten (10) employees", E + "ra7641")])
    P("287", L, 6, 11, "Retirement")
    b.finish()

    # ---- RA 7655, 1994-01-25
    L = "ra7655"
    b.start(L)

    def ra7655_143(ls):
        first = strip_head(paras(L, 6)[0], "Minimum wage")
        return [first] + [x for x in paras(L, 7, 9)] + paras(L, 10, 11)

    h = "Minimum Wage."
    b.emit(b.replace("143", h, ra7655_143(b.lines_of("143")), "Sec. 1 replaces subparagraphs (1) to (3) of paragraph (a) and adds the two provisos."))
    b.finish()

    # ---- RA 7700, 1994-08-09 (RA 7730 is 1994-07-14 and comes first)
    b.start("ra7700")
    PART("213", lambda ls: ls[:3] + paras("ra7700", 7) + ls[4:], "Sec. 1 replaces the fourth paragraph.")
    b.finish()

    # ---- RA 7730, 1994-07-14
    L = "ra7730"
    b.start(L)
    PART("128", lambda ls: setp(ls, "b", paras(L, 7, 8)), "Sec. 1 replaces paragraph (b).")
    b.finish()

    # ---- RA 8558, 1998-03-22
    L = "ra8558"
    b.start(L)
    P("287", L, 6, 13, "Retirement")
    b.finish()

    # ---- RA 9347, 2006-10-10
    L = "ra9347"
    b.start(L)
    P("213", L, 7, 17, "National Labor Relations Commission", cap=True)
    P("214", L, 19, 19, "Headquarters, Branches and Provincial Extension Units", cap=True)
    P("215", L, 21, 24, "Appointment and Qualifications", cap=True)
    P("216", L, 26, 26, "Salaries, benefits and other emoluments", cap=True)
    b.finish()

    # ---- RA 9481, 2007-06-14
    L = "ra9481"
    b.start(L, [("257", "its 1ocal/chapter participating", "its local/chapter participating", E + "ra9481")])
    P("234", L, 7, 12, "Requirements of Registration")
    P("234-A", L, 14, 18, "Chartering and Creation of a Local Chapter", after="234")
    P("238", L, 20, 20, "Cancellation of Registration")
    P("238-A", L, 22, 23, "Effect of a Petition for Cancellation of Registration", after="238")
    P("239", L, 25, 28, "Grounds for Cancellation of Union Registration")
    P("239-A", L, 30, 30, "Voluntary Cancellation of Registration", after="239")
    P("242-A", L, 32, 37, "Reportorial Requirements", after="242")
    P("245", L, 39, 39, "Ineligibility of Managerial Employees to Join any Labor Organization; Right of Supervisory Employees")
    P("245-A", L, 41, 41, "Effect of Inclusion as Members of Employees Outside the Bargaining Unit", after="245")
    P("256", L, 43, 44, "Representation Issue in Organized Establishments")
    P("257", L, 46, 46, "Petitions in Unorganized Establishments")
    P("258-A", L, 48, 48, "Employer as Bystander", after="258")
    b.finish()

    # ---- RA 10151, 2011-08-16: Chapter V of Book Three, Title III; printed Arts. 154 to 161 are 155-A to 155-H
    L = "ra10151"
    b.start(
        L,
        [
            ("155-C", "first\u00b7aid", "first-aid", E + "ra10151"),
            ("155-E", "work .at night", "work at night", E + "ra10151"),
            ("155-E", "winch a medical", "which a medical", E + "ra10151"),
        ],
    )
    names = [
        ("155-A", 11, 12, "Coverage"),
        ("155-B", 13, 17, "Health Assessment"),
        ("155-C", 18, 18, "Mandatory Facilities"),
        ("155-D", 19, 21, "Transfer"),
        ("155-E", 22, 32, "Women Night Workers"),
        ("155-F", 33, 33, "Compensation"),
        ("155-G", 34, 34, "Social Services"),
        ("155-H", 35, 35, "Night Work Schedules"),
    ]
    prev = "155"
    for k, (art_id, i, j, heading) in enumerate(names):
        printed = 154 + k
        P(art_id, L, i, j, heading, after=prev, note=f"Sec. 4 prints this article as Art. {printed}; Sec. 5 renumbers the later articles, and DOLE's 2015 numbering follows.")
        prev = art_id
    b.emit(b.repeal("130", "Sec. 1."))
    b.emit(b.repeal("131", "Sec. 2."))
    b.finish()

    # ---- RA 10361, 2013-02-09: Sec. 44 repeals Chapter III (Employment of Househelpers) of Book Three, Title III
    b.start("ra10361")
    for n in range(141, 153):
        b.emit(b.repeal(str(n), "Sec. 44: all articles of Chapter III (Employment of Househelpers) are expressly repealed."))
    b.finish()

    # ---- RA 10396, 2013-04-06: Art. 228 is restored (BP 130 repealed it)
    L = "ra10396"
    b.start(L, [("228", "authorized officer.1\u00e2wphi1", "authorized officer.", E + "ra10396")])
    P("228", L, 7, 8, "Mandatory Conciliation and Endorsement of Cases")
    b.finish()

    # ---- RA 10395, 2013-04-11
    L = "ra10395"
    b.start(L, [("275", "productivity.1\u00e2wphi1", "productivity.", E + "ra10395")])
    P("275", L, 7, 20, "Tripartism, Tripartite Conferences, and Tripartite Industrial Peace Councils")
    b.finish()

    # ---- RA 10741, 2016-03-08: prints Arts. 220 and 222, which are 213 and 215
    L = "ra10741"
    b.start(
        L,
        [
            ("213", "opinion.1\u00e2wphi1 It", "opinion. It", E + "ra10741"),
            ("213", "twenty-sis (SG 26)", "twenty-six (SG 26)", E + "ra10741"),
        ],
    )
    P("213", L, 7, 16, "National Labor Relations Commission", note="The page prints the 2015 number 220 (Sec. 3 renumbers Arts. 213 and 215 as 220 and 222).")
    P("215", L, 18, 21, "Appointment and Qualifications", note="The page prints the 2015 number 222.")
    b.finish()

    # ---- RA 10757, 2016-04-27: prints Art. 302 (Retirement), which is 287
    L = "ra10757"
    b.start(L, [("287", "may be .retired", "may be retired", E + "ra10757")])
    P("287", L, 8, 16, "Retirement", note="The page prints the 2015 number 302.")
    b.finish()

    # ---- RA 10789, 2016-06-28: Art. 302-A, after Retirement (287)
    L = "ra10789"
    b.start(
        L,
        [
            ("287-A", "fifty-fice (55)", "fifty-five (55)", E + "ra10789"),
            ("287-A", "this Act.\u2112\u03b1w\u03c1hi\u09f7", "this Act.", E + "ra10789"),
        ],
    )
    P("287-A", L, 9, 10, "Retirement Age of Racehorse Jockeys", after="287", note="The page prints the 2015 number 302-A.")
    b.finish()

    # ---- RA 11360, 2019-10-01
    L = "ra11360"
    b.start(L, [("96", "established.\u11c8W\u146dHIL If", "established. If", E + "ra11360")])
    P("96", L, 6, 9, "Service Charges")
    b.finish()

    b.write()
    print(len(b.files), "laws", sum(len(f["edits"]) for f in b.files.values()), "edits")


if __name__ == "__main__":
    main()
