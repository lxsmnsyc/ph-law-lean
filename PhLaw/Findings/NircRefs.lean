import PhLaw.Nirc
import PhLaw.Kernel.Search

/-!
# NIRC references, fossils and reading findings

The code is the National Internal Revenue Code as in force on 2026-04-09, the date
of the latest version (RA 12253 took effect on 2025-09-20 and RA 12316 is the last
law listed). Each finding quotes the text with a dated `cite`, so a changed text
breaks the build. A theorem is added where a finding claims more than the presence
of a quote: an absent paragraph, a reference list computed from the whole text, or
the law that wrote the version in force.

The findings describe wording only. None uses case law or says how a court would
read a provision.
-/

namespace PhLaw.Findings.NircRefs
open PhLaw

/-- The date of the latest version. -/
def today : Date := date! 2026-04-09

/-! ## Helpers: a scanner for "Section N" references

The scanner runs on the bytes of a text kept as one base-256 number. It reads the
low byte, then shifts by 8 bits, so each step is one GMP operation. It finds
"Section " and "Sections " followed by digits, an optional "-" and one capital
letter (as in "125-A"), and an optional "(" letters ")" paragraph label. A label is
kept as printed, one byte per letter, first letter lowest.

Limits, stated so no one reads more into the result: it reads only the first
number after "Section" or "Sections", only a label made of letters (not "(2)"),
and a reference to a section of another law with the same number as a section of
the Code cannot be told apart, except by the words " of Republic", " of Presidential"
or " of Executive" that follow it (the `outside` flag). -/

def isDigit (b : Nat) : Bool := decide (48 ≤ b) && decide (b ≤ 57)
def isUpper (b : Nat) : Bool := decide (65 ≤ b) && decide (b ≤ 90)
def isLetter (b : Nat) : Bool := isUpper b || (decide (97 ≤ b) && decide (b ≤ 122))

/-- Digits at the low end of `v`: value, count, rest. -/
def readDigits : Nat → Nat → Nat → Nat × Nat × Nat
  | 0, v, acc => (acc, 0, v)
  | f + 1, v, acc =>
    if isDigit (v % 256) then
      let r := readDigits f (v >>> 8) (acc * 10 + (v % 256 - 48))
      (r.1, r.2.1 + 1, r.2.2)
    else (acc, 0, v)

/-- Letters up to ")": label, length, rest. -/
def readLabel : Nat → Nat → Nat → Nat → Option (Nat × Nat × Nat)
  | 0, _, _, _ => none
  | f + 1, v, acc, len =>
    let b := v % 256
    if b == 41 then (if len == 0 then none else some (acc, len, v >>> 8))
    else if isLetter b then
      readLabel f (v >>> 8) (acc + b * 256 ^ len) (len + 1)
    else none

/-- Drops through the next ")". -/
def dropGroup : Nat → Nat → Nat
  | 0, v => v
  | f + 1, v => if v % 256 == 41 then v >>> 8 else dropGroup f (v >>> 8)

/-- Drops up to three "(...)" groups. -/
def skipGroups : Nat → Nat → Nat
  | 0, v => v
  | f + 1, v => if v % 256 == 40 then skipGroups f (dropGroup 8 v) else v

/-- The text goes on with " of Republic", " of Presidential", " of Executive", " of R.A",
" of Act" or ", Chapter" (after up to three "(...)" groups). These name a section of
another law or of another part of a law. -/
def isOutside (v : Nat) : Bool :=
  let w := skipGroups 3 v
  w % (1 <<< 56) == (text! " of Rep").val || w % (1 <<< 56) == (text! " of Pre").val ||
    w % (1 <<< 56) == (text! " of Exe").val || w % (1 <<< 56) == (text! " of R.A").val ||
    w % (1 <<< 56) == (text! " of Act").val || w % (1 <<< 72) == (text! ", Chapter").val

/-- One reference. `sfx` is the capital letter of "125-A" as a byte, or 0.
`lab` and `len` are the label and its length, or 0 and 0. -/
structure Ref where
  n : Nat
  sfx : Nat
  lab : Nat
  len : Nat
  outside : Bool
  deriving DecidableEq, Repr

/-- Reads the reference whose number starts at the low end of `r`. -/
def readRef (r : Nat) : Option Ref :=
  match readDigits 6 r 0 with
  | (n, k, r) =>
    if k == 0 then none else
    let sfxr := if r % 256 == 45 && isUpper ((r >>> 8) % 256) then ((r >>> 8) % 256, r >>> 16) else (0, r)
    let lr := if sfxr.2 % 256 == 32 && (sfxr.2 >>> 8) % 256 == 40 then sfxr.2 >>> 8 else sfxr.2
    match (if lr % 256 == 40 then readLabel 3 (lr >>> 8) 0 0 else none) with
    | some (lab, len, r2) => some ⟨n, sfxr.1, lab, len, isOutside r2⟩
    | none => some ⟨n, sfxr.1, 0, 0, isOutside sfxr.2⟩

/-- The offset of the first place among the next `fuel` positions where the low bytes
of `v` equal `q` (`mask` bytes). `acc` counts the positions passed. -/
def findKey (q mask : Nat) : Nat → Nat → Nat → Option Nat
  | 0, _, _ => none
  | f + 1, v, acc => if v % mask == q then some acc else findKey q mask f (v >>> 8) (acc + 1)

/-- Every reference whose "Section" starts among the next `rem` positions of `v`.
`hits` bounds the number of references. -/
def scanWindow : Nat → Nat → Nat → List Ref
  | 0, _, _ => []
  | h + 1, rem, v =>
    match findKey (text! "Section").val (1 <<< 56) rem v 0 with
    | none => []
    | some off =>
      let w := v >>> (8 * (off + 7))
      let rest := scanWindow h (rem - (off + 7)) w
      let w2 := if w % 256 == 115 then w >>> 8 else w
      if w2 % 256 == 32 then
        match readRef (w2 >>> 8) with
        | some r => r :: rest
        | none => rest
      else rest

/-- Every reference in a text. The text is cut into windows of 64 positions, each cut
with 40 more bytes so that a reference at the end of a window is read whole. Each shift
then works on a number of 104 bytes and not on the whole text, which keeps the kernel's
cache of intermediate numbers small. -/
def scanText (t : Text) : List Ref :=
  (List.range (t.len / 64 + 1)).flatMap fun k =>
    scanWindow 8 64 ((t.val >>> (8 * 64 * k)) % (1 <<< (8 * 104)))

/-- The references in the text of `a` on `today`. -/
def refsOf (a : Article) : List Ref :=
  match a.at today with
  | none => []
  | some t => scanText t

/-- One key per article of the Code, `(number, suffix byte)`, in the order of
`nirc.articles`. `keys_match` checks it against the ids. -/
def keys : List (Nat × Nat) := [
  (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (8, 0),
  (9, 0), (10, 0), (11, 0), (12, 0), (13, 0), (14, 0), (15, 0), (16, 0),
  (17, 0), (18, 0), (19, 0), (20, 0), (21, 0), (22, 0), (23, 0), (24, 0),
  (25, 0), (26, 0), (27, 0), (28, 0), (29, 0), (30, 0), (31, 0), (32, 0),
  (33, 0), (34, 0), (35, 0), (36, 0), (37, 0), (38, 0), (39, 0), (40, 0),
  (41, 0), (42, 0), (43, 0), (44, 0), (45, 0), (46, 0), (47, 0), (48, 0),
  (49, 0), (50, 0), (51, 0), (51, 65), (52, 0), (53, 0), (54, 0), (55, 0),
  (56, 0), (57, 0), (58, 0), (59, 0), (60, 0), (61, 0), (62, 0), (63, 0),
  (64, 0), (65, 0), (66, 0), (67, 0), (68, 0), (69, 0), (70, 0), (71, 0),
  (72, 0), (73, 0), (74, 0), (75, 0), (76, 0), (77, 0), (78, 0), (79, 0),
  (80, 0), (81, 0), (82, 0), (83, 0), (84, 0), (85, 0), (86, 0), (87, 0),
  (88, 0), (89, 0), (90, 0), (91, 0), (92, 0), (93, 0), (94, 0), (95, 0),
  (96, 0), (97, 0), (98, 0), (99, 0), (100, 0), (101, 0), (102, 0), (103, 0),
  (104, 0), (105, 0), (106, 0), (107, 0), (108, 0), (108, 65), (108, 66), (109, 0),
  (110, 0), (111, 0), (112, 0), (112, 65), (113, 0), (114, 0), (115, 0), (116, 0),
  (117, 0), (118, 0), (119, 0), (120, 0), (121, 0), (122, 0), (123, 0), (124, 0),
  (125, 0), (125, 65), (126, 0), (127, 0), (128, 0), (129, 0), (130, 0), (131, 0),
  (132, 0), (133, 0), (134, 0), (135, 0), (135, 65), (136, 0), (137, 0), (138, 0),
  (139, 0), (140, 0), (141, 0), (142, 0), (143, 0), (144, 0), (145, 0), (146, 0),
  (147, 0), (148, 0), (148, 65), (149, 0), (150, 0), (150, 65), (150, 66), (151, 0),
  (151, 65), (151, 66), (151, 67), (151, 68), (152, 0), (153, 0), (154, 0), (155, 0),
  (156, 0), (157, 0), (158, 0), (159, 0), (160, 0), (161, 0), (162, 0), (163, 0),
  (164, 0), (165, 0), (166, 0), (167, 0), (168, 0), (169, 0), (170, 0), (171, 0),
  (172, 0), (173, 0), (174, 0), (175, 0), (176, 0), (177, 0), (178, 0), (179, 0),
  (180, 0), (181, 0), (182, 0), (183, 0), (184, 0), (185, 0), (186, 0), (187, 0),
  (188, 0), (189, 0), (190, 0), (191, 0), (192, 0), (193, 0), (194, 0), (195, 0),
  (196, 0), (197, 0), (198, 0), (199, 0), (200, 0), (201, 0), (202, 0), (203, 0),
  (204, 0), (205, 0), (206, 0), (207, 0), (208, 0), (209, 0), (210, 0), (211, 0),
  (212, 0), (213, 0), (214, 0), (215, 0), (216, 0), (217, 0), (218, 0), (219, 0),
  (220, 0), (221, 0), (222, 0), (223, 0), (224, 0), (225, 0), (226, 0), (227, 0),
  (228, 0), (229, 0), (230, 0), (231, 0), (232, 0), (233, 0), (234, 0), (235, 0),
  (236, 0), (237, 0), (237, 65), (238, 0), (239, 0), (240, 0), (241, 0), (242, 0),
  (243, 0), (244, 0), (245, 0), (246, 0), (247, 0), (248, 0), (249, 0), (250, 0),
  (251, 0), (252, 0), (253, 0), (254, 0), (255, 0), (256, 0), (257, 0), (258, 0),
  (259, 0), (260, 0), (261, 0), (262, 0), (263, 0), (263, 65), (264, 0), (264, 65),
  (264, 66), (265, 0), (265, 65), (265, 66), (266, 0), (267, 0), (268, 0), (269, 0),
  (270, 0), (271, 0), (272, 0), (273, 0), (274, 0), (275, 0), (276, 0), (277, 0),
  (278, 0), (279, 0), (280, 0), (281, 0), (282, 0), (283, 0), (284, 0), (285, 0),
  (286, 0), (287, 0), (287, 65), (288, 0), (288, 65), (289, 0), (289, 65), (290, 0),
  (290, 65), (291, 0), (292, 0), (293, 0), (294, 0), (295, 0), (295, 65), (296, 0),
  (296, 65), (297, 0), (297, 65), (298, 0), (299, 0), (300, 0), (301, 0), (302, 0),
  (303, 0), (304, 0), (305, 0), (306, 0), (307, 0), (308, 0), (309, 0), (310, 0),
  (311, 0), (312, 0), (313, 0)]

def keyId (k : Nat × Nat) : String :=
  if k.2 == 0 then Nat.repr k.1 else Nat.repr k.1 ++ "-" ++ String.singleton (Char.ofNat k.2)

theorem keys_match : nirc.articles.map (fun a => a.id) = keys.map keyId := by decide +kernel

/-- The article a reference names. -/
def target (r : Ref) : Option Article :=
  ((nirc.articles.zip keys).find? (fun p => p.2 == (r.n, r.sfx))).map (fun p => p.1)

/-- The target has text on `today`. -/
def present (r : Ref) : Bool :=
  match target r with
  | none => false
  | some a => (a.at today).isSome

/-- `q` occurs in `t`. The text is cut into windows of 512 start positions, so that each
shift works on a short number and not on the whole text. A quote of at most 40 bytes. -/
def containsWindowed (q t : Text) : Bool :=
  (List.range (t.len / 512 + 1)).any fun k =>
    containsRec q ⟨512 + q.len, (t.val >>> (8 * 512 * k)) % (1 <<< (8 * (512 + q.len)))⟩

/-- `containsWindowed` searches with `containsRec`, the cheap form of `contains`; this says it is
the same search. -/
theorem containsWindowed_eq (q t : Text) : containsWindowed q t =
    (List.range (t.len / 512 + 1)).any fun k =>
      contains q ⟨512 + q.len, (t.val >>> (8 * 512 * k)) % (1 <<< (8 * (512 + q.len)))⟩ := by
  simp only [containsWindowed, containsRec_eq]

/-- The text has a paragraph whose label is `lab` of length `len` at the start of
a line, in the same case. -/
def hasLabel (t : Text) (lab len : Nat) : Bool :=
  let mk (l : Nat) : Nat := 40 + 256 * l + 256 ^ (len + 1) * 41
  let mkn (l : Nat) : Nat := 10 + 256 * 40 + 256 ^ 2 * l + 256 ^ (len + 2) * 41
  t.val % 256 ^ (len + 2) == mk lab || containsWindowed ⟨len + 3, mkn lab⟩ t

/-- The target has a paragraph with the label. -/
def labelPresent (r : Ref) : Bool :=
  match target r with
  | none => false
  | some a =>
    match a.at today with
    | none => false
    | some t => hasLabel t r.lab r.len

/-- What is wrong with a reference, as a number: 0 names no section with text, 1 names a
paragraph label that the target does not print, 3 names another law (so the target is not
checked). 4 means the reference is fine. Class 2 is not used. -/
def classify (r : Ref) : Nat :=
  if r.outside then 3
  else if !present r then 0
  else if r.len == 0 || labelPresent r then 4
  else 1

/-- The flagged references of a list of references tagged with the id of the section they
come from. The triple is the number of references, the number that name Sec. 291 or
292 and, for each flagged reference, the source id, the class, the target number, the
suffix byte and the label. -/
def reportOf (refs : List (String × Ref)) : Nat × Nat × List (String × Nat × Nat × Nat × Nat) :=
  refs.foldl (fun (acc : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) p =>
    (acc.1 + 1, acc.2.1 + (if p.2.n == 291 || p.2.n == 292 then 1 else 0),
      acc.2.2 ++ (if classify p.2 == 4 then [] else [(p.1, classify p.2, p.2.n, p.2.sfx, p.2.lab)])))
    (0, 0, [])

/-- The references of one section, tagged with its id. -/
def refsTagged (a : Article) : List (String × Ref) := (refsOf a).map fun r => (a.id, r)

/-- The text of `a` on `today` has no paragraph labelled `lab`. -/
def lacksLabel (a : Article) (lab len : Nat) : Bool :=
  match a.at today with
  | none => false
  | some t => !hasLabel t lab len

/-- The text of `a` on `today` does not contain `q`. A section with no text lacks everything. -/
def lacks (a : Article) (q : Text) : Bool :=
  match a.at today with
  | none => true
  | some t => !containsWindowed q t

/-- The law that wrote the version of `a` in force on `d`. -/
def lawAt (a : Article) (d : Date) : Option String :=
  a.history.foldl (fun acc (v : Version) => if v.date ≤ d then some v.law else acc) none

/-- Some version of `a` was made by `law`. -/
def editedBy (law : String) (a : Article) : Bool :=
  a.history.any (fun v => v.law == law)

/-! ## 1. Computed check: "Section N" references over the whole text

The scan reads the text of every section on 2026-04-09. The kernel keeps every
intermediate number of one proof in its cache, so one proof over all 745 kB of text needs
over a gigabyte. The sections are therefore cut into 18 groups of about 45 kB, in order,
and each group has its own proof that its references are the ones written out below. A
last proof joins the groups (`groups_cover`, by `rfl`) and the flagged references are
computed from the written lists.
-/

/-- Sections 1 to 23. -/
def group0 : List Article := [nirc.sec1, nirc.sec2, nirc.sec3, nirc.sec4, nirc.sec5, nirc.sec6, nirc.sec7, nirc.sec8, nirc.sec9, nirc.sec10, nirc.sec11, nirc.sec12, nirc.sec13, nirc.sec14, nirc.sec15, nirc.sec16, nirc.sec17, nirc.sec18, nirc.sec19, nirc.sec20, nirc.sec21, nirc.sec22, nirc.sec23]

/-- Sections 24 to 29. -/
def group1 : List Article := [nirc.sec24, nirc.sec25, nirc.sec26, nirc.sec27, nirc.sec28, nirc.sec29]

/-- Sections 30 to 33. -/
def group2 : List Article := [nirc.sec30, nirc.sec31, nirc.sec32, nirc.sec33]

/-- Sections 34 to 36. -/
def group3 : List Article := [nirc.sec34, nirc.sec35, nirc.sec36]

/-- Sections 37 to 55. -/
def group4 : List Article := [nirc.sec37, nirc.sec38, nirc.sec39, nirc.sec40, nirc.sec41, nirc.sec42, nirc.sec43, nirc.sec44, nirc.sec45, nirc.sec46, nirc.sec47, nirc.sec48, nirc.sec49, nirc.sec50, nirc.sec51, nirc.sec51A, nirc.sec52, nirc.sec53, nirc.sec54, nirc.sec55]

/-- Sections 56 to 84. -/
def group5 : List Article := [nirc.sec56, nirc.sec57, nirc.sec58, nirc.sec59, nirc.sec60, nirc.sec61, nirc.sec62, nirc.sec63, nirc.sec64, nirc.sec65, nirc.sec66, nirc.sec67, nirc.sec68, nirc.sec69, nirc.sec70, nirc.sec71, nirc.sec72, nirc.sec73, nirc.sec74, nirc.sec75, nirc.sec76, nirc.sec77, nirc.sec78, nirc.sec79, nirc.sec80, nirc.sec81, nirc.sec82, nirc.sec83, nirc.sec84]

/-- Sections 85 to 106. -/
def group6 : List Article := [nirc.sec85, nirc.sec86, nirc.sec87, nirc.sec88, nirc.sec89, nirc.sec90, nirc.sec91, nirc.sec92, nirc.sec93, nirc.sec94, nirc.sec95, nirc.sec96, nirc.sec97, nirc.sec98, nirc.sec99, nirc.sec100, nirc.sec101, nirc.sec102, nirc.sec103, nirc.sec104, nirc.sec105, nirc.sec106]

/-- Sections 107 to 114. -/
def group7 : List Article := [nirc.sec107, nirc.sec108, nirc.sec108A, nirc.sec108B, nirc.sec109, nirc.sec110, nirc.sec111, nirc.sec112, nirc.sec112A, nirc.sec113, nirc.sec114]

/-- Sections 115 to 140. -/
def group8 : List Article := [nirc.sec115, nirc.sec116, nirc.sec117, nirc.sec118, nirc.sec119, nirc.sec120, nirc.sec121, nirc.sec122, nirc.sec123, nirc.sec124, nirc.sec125, nirc.sec125A, nirc.sec126, nirc.sec127, nirc.sec128, nirc.sec129, nirc.sec130, nirc.sec131, nirc.sec132, nirc.sec133, nirc.sec134, nirc.sec135, nirc.sec135A, nirc.sec136, nirc.sec137, nirc.sec138, nirc.sec139, nirc.sec140]

/-- Sections 141 to 147. -/
def group9 : List Article := [nirc.sec141, nirc.sec142, nirc.sec143, nirc.sec144, nirc.sec145, nirc.sec146, nirc.sec147]

/-- Sections 148 to 151-A. -/
def group10 : List Article := [nirc.sec148, nirc.sec148A, nirc.sec149, nirc.sec150, nirc.sec150A, nirc.sec150B, nirc.sec151, nirc.sec151A]

/-- Sections 151-B to 202. -/
def group11 : List Article := [nirc.sec151B, nirc.sec151C, nirc.sec151D, nirc.sec152, nirc.sec153, nirc.sec154, nirc.sec155, nirc.sec156, nirc.sec157, nirc.sec158, nirc.sec159, nirc.sec160, nirc.sec161, nirc.sec162, nirc.sec163, nirc.sec164, nirc.sec165, nirc.sec166, nirc.sec167, nirc.sec168, nirc.sec169, nirc.sec170, nirc.sec171, nirc.sec172, nirc.sec173, nirc.sec174, nirc.sec175, nirc.sec176, nirc.sec177, nirc.sec178, nirc.sec179, nirc.sec180, nirc.sec181, nirc.sec182, nirc.sec183, nirc.sec184, nirc.sec185, nirc.sec186, nirc.sec187, nirc.sec188, nirc.sec189, nirc.sec190, nirc.sec191, nirc.sec192, nirc.sec193, nirc.sec194, nirc.sec195, nirc.sec196, nirc.sec197, nirc.sec198, nirc.sec199, nirc.sec200, nirc.sec201, nirc.sec202]

/-- Sections 203 to 235. -/
def group12 : List Article := [nirc.sec203, nirc.sec204, nirc.sec205, nirc.sec206, nirc.sec207, nirc.sec208, nirc.sec209, nirc.sec210, nirc.sec211, nirc.sec212, nirc.sec213, nirc.sec214, nirc.sec215, nirc.sec216, nirc.sec217, nirc.sec218, nirc.sec219, nirc.sec220, nirc.sec221, nirc.sec222, nirc.sec223, nirc.sec224, nirc.sec225, nirc.sec226, nirc.sec227, nirc.sec228, nirc.sec229, nirc.sec230, nirc.sec231, nirc.sec232, nirc.sec233, nirc.sec234, nirc.sec235]

/-- Sections 236 to 263-A. -/
def group13 : List Article := [nirc.sec236, nirc.sec237, nirc.sec237A, nirc.sec238, nirc.sec239, nirc.sec240, nirc.sec241, nirc.sec242, nirc.sec243, nirc.sec244, nirc.sec245, nirc.sec246, nirc.sec247, nirc.sec248, nirc.sec249, nirc.sec250, nirc.sec251, nirc.sec252, nirc.sec253, nirc.sec254, nirc.sec255, nirc.sec256, nirc.sec257, nirc.sec258, nirc.sec259, nirc.sec260, nirc.sec261, nirc.sec262, nirc.sec263, nirc.sec263A]

/-- Sections 264 to 288. -/
def group14 : List Article := [nirc.sec264, nirc.sec264A, nirc.sec264B, nirc.sec265, nirc.sec265A, nirc.sec265B, nirc.sec266, nirc.sec267, nirc.sec268, nirc.sec269, nirc.sec270, nirc.sec271, nirc.sec272, nirc.sec273, nirc.sec274, nirc.sec275, nirc.sec276, nirc.sec277, nirc.sec278, nirc.sec279, nirc.sec280, nirc.sec281, nirc.sec282, nirc.sec283, nirc.sec284, nirc.sec285, nirc.sec286, nirc.sec287, nirc.sec287A, nirc.sec288]

/-- Sections 288-A to 294. -/
def group15 : List Article := [nirc.sec288A, nirc.sec289, nirc.sec289A, nirc.sec290, nirc.sec290A, nirc.sec291, nirc.sec292, nirc.sec293, nirc.sec294]

/-- Sections 295 to 298. -/
def group16 : List Article := [nirc.sec295, nirc.sec295A, nirc.sec296, nirc.sec296A, nirc.sec297, nirc.sec297A, nirc.sec298]

/-- Sections 299 to 313. -/
def group17 : List Article := [nirc.sec299, nirc.sec300, nirc.sec301, nirc.sec302, nirc.sec303, nirc.sec304, nirc.sec305, nirc.sec306, nirc.sec307, nirc.sec308, nirc.sec309, nirc.sec310, nirc.sec311, nirc.sec312, nirc.sec313]

/-- The references of `group0`. -/
def refs0 : List (String × Ref) :=
  [("5", { n := 6, sfx := 0, lab := 70, len := 1, outside := false }), ("6", { n := 113, sfx := 0, lab := 0, len := 0, outside := false }), ("12", { n := 269, sfx := 0, lab := 0, len := 0, outside := false }), ("17", { n := 16, sfx := 0, lab := 0, len := 0, outside := false }), ("20", { n := 270, sfx := 0, lab := 0, len := 0, outside := false }), ("20", { n := 270, sfx := 0, lab := 0, len := 0, outside := false }), ("20", { n := 204, sfx := 0, lab := 0, len := 0, outside := false }), ("20", { n := 290, sfx := 0, lab := 0, len := 0, outside := false }), ("22", { n := 57, sfx := 0, lab := 0, len := 0, outside := false }), ("22", { n := 2, sfx := 0, lab := 0, len := 0, outside := true }), ("22", { n := 2, sfx := 0, lab := 68, len := 1, outside := true }), ("22", { n := 39, sfx := 0, lab := 65, len := 1, outside := false }), ("22", { n := 39, sfx := 0, lab := 65, len := 1, outside := false })]

theorem refs0_ok : group0.flatMap refsTagged = refs0 := by decide +kernel

/-- The references of `group1`. -/
def refs1 : List (String × Ref) :=
  [("24", { n := 31, sfx := 0, lab := 0, len := 0, outside := false }), ("24", { n := 31, sfx := 0, lab := 0, len := 0, outside := false }), ("24", { n := 23, sfx := 0, lab := 0, len := 0, outside := false }), ("24", { n := 31, sfx := 0, lab := 0, len := 0, outside := false }), ("24", { n := 51, sfx := 0, lab := 68, len := 1, outside := false }), ("24", { n := 22, sfx := 0, lab := 18504, len := 2, outside := false }), ("24", { n := 109, sfx := 0, lab := 16962, len := 2, outside := false }), ("24", { n := 116, sfx := 0, lab := 0, len := 0, outside := false }), ("24", { n := 109, sfx := 0, lab := 16962, len := 2, outside := false }), ("24", { n := 116, sfx := 0, lab := 0, len := 0, outside := false }), ("24", { n := 109, sfx := 0, lab := 16962, len := 2, outside := false }), ("24", { n := 24, sfx := 0, lab := 0, len := 0, outside := false }), ("24", { n := 39, sfx := 0, lab := 66, len := 1, outside := false }), ("24", { n := 127, sfx := 0, lab := 65, len := 1, outside := false }), ("24", { n := 39, sfx := 0, lab := 66, len := 1, outside := false }), ("24", { n := 6, sfx := 0, lab := 69, len := 1, outside := false }), ("24", { n := 24, sfx := 0, lab := 65, len := 1, outside := false }), ("25", { n := 24, sfx := 0, lab := 0, len := 0, outside := false }), ("25", { n := 22, sfx := 0, lab := 71, len := 1, outside := false }), ("25", { n := 28, sfx := 0, lab := 0, len := 0, outside := false }), ("25", { n := 24, sfx := 0, lab := 0, len := 0, outside := false }), ("25", { n := 22, sfx := 0, lab := 18761, len := 2, outside := false }), ("25", { n := 27, sfx := 0, lab := 71, len := 1, outside := false }), ("27", { n := 22, sfx := 0, lab := 66, len := 1, outside := false }), ("27", { n := 294, sfx := 0, lab := 67, len := 1, outside := false }), ("27", { n := 127, sfx := 0, lab := 65, len := 1, outside := false }), ("27", { n := 125, sfx := 65, lab := 0, len := 0, outside := false }), ("27", { n := 27, sfx := 0, lab := 65, len := 1, outside := false }), ("27", { n := 22, sfx := 0, lab := 18761, len := 2, outside := false }), ("28", { n := 294, sfx := 0, lab := 67, len := 1, outside := false }), ("28", { n := 27, sfx := 0, lab := 65, len := 1, outside := false }), ("28", { n := 27, sfx := 0, lab := 68, len := 1, outside := false }), ("28", { n := 27, sfx := 0, lab := 69, len := 1, outside := false }), ("28", { n := 57, sfx := 0, lab := 0, len := 0, outside := false }), ("28", { n := 22, sfx := 0, lab := 17476, len := 2, outside := false }), ("28", { n := 22, sfx := 0, lab := 17733, len := 2, outside := false }), ("28", { n := 28, sfx := 0, lab := 65, len := 1, outside := false }), ("28", { n := 57, sfx := 0, lab := 65, len := 1, outside := false }), ("28", { n := 28, sfx := 0, lab := 66, len := 1, outside := false })]

theorem refs1_ok : group1.flatMap refsTagged = refs1 := by decide +kernel

/-- The references of `group2`. -/
def refs2 : List (String × Ref) :=
  [("32", { n := 22, sfx := 0, lab := 16962, len := 2, outside := false }), ("33", { n := 57, sfx := 0, lab := 65, len := 1, outside := false }), ("33", { n := 25, sfx := 0, lab := 0, len := 0, outside := false }), ("33", { n := 25, sfx := 0, lab := 0, len := 0, outside := false })]

theorem refs2_ok : group2.flatMap refsTagged = refs2 := by decide +kernel

/-- The references of `group3`. -/
def refs3 : List (String × Ref) :=
  [("34", { n := 24, sfx := 0, lab := 65, len := 1, outside := false }), ("34", { n := 33, sfx := 0, lab := 0, len := 0, outside := false }), ("34", { n := 27, sfx := 0, lab := 66, len := 1, outside := false }), ("34", { n := 36, sfx := 0, lab := 66, len := 1, outside := false }), ("34", { n := 39, sfx := 0, lab := 0, len := 0, outside := false }), ("34", { n := 22, sfx := 0, lab := 84, len := 1, outside := false }), ("34", { n := 38, sfx := 0, lab := 0, len := 0, outside := false }), ("34", { n := 36, sfx := 0, lab := 66, len := 1, outside := false }), ("34", { n := 22, sfx := 0, lab := 84, len := 1, outside := false }), ("34", { n := 24, sfx := 0, lab := 0, len := 0, outside := false }), ("34", { n := 27, sfx := 0, lab := 65, len := 1, outside := false }), ("34", { n := 32, sfx := 0, lab := 0, len := 0, outside := false }), ("34", { n := 32, sfx := 0, lab := 0, len := 0, outside := false }), ("36", { n := 34, sfx := 0, lab := 0, len := 0, outside := false })]

theorem refs3_ok : group3.flatMap refsTagged = refs3 := by decide +kernel

/-- The references of `group4`. -/
def refs4 : List (String × Ref) :=
  [("38", { n := 34, sfx := 0, lab := 0, len := 0, outside := false }), ("39", { n := 34, sfx := 0, lab := 0, len := 0, outside := false }), ("43", { n := 22, sfx := 0, lab := 81, len := 1, outside := false }), ("44", { n := 43, sfx := 0, lab := 0, len := 0, outside := false }), ("46", { n := 47, sfx := 0, lab := 0, len := 0, outside := false }), ("51", { n := 24, sfx := 0, lab := 65, len := 1, outside := false }), ("51", { n := 32, sfx := 0, lab := 65, len := 1, outside := false }), ("51", { n := 79, sfx := 0, lab := 0, len := 0, outside := false }), ("51", { n := 57, sfx := 0, lab := 65, len := 1, outside := false }), ("51", { n := 22, sfx := 0, lab := 18504, len := 2, outside := false }), ("51", { n := 23, sfx := 0, lab := 67, len := 1, outside := false }), ("51", { n := 3, sfx := 0, lab := 71, len := 1, outside := true }), ("51", { n := 31, sfx := 0, lab := 0, len := 0, outside := false }), ("51", { n := 24, sfx := 0, lab := 66, len := 1, outside := false }), ("51", { n := 24, sfx := 0, lab := 66, len := 1, outside := false }), ("52", { n := 31, sfx := 0, lab := 0, len := 0, outside := false }), ("52", { n := 47, sfx := 0, lab := 0, len := 0, outside := false }), ("52", { n := 27, sfx := 0, lab := 68, len := 1, outside := false }), ("53", { n := 56, sfx := 0, lab := 0, len := 0, outside := false }), ("55", { n := 32, sfx := 0, lab := 66, len := 1, outside := false })]

theorem refs4_ok : group4.flatMap refsTagged = refs4 := by decide +kernel

/-- The references of `group5`. -/
def refs5 : List (String × Ref) :=
  [("56", { n := 24, sfx := 0, lab := 66, len := 1, outside := false }), ("56", { n := 49, sfx := 0, lab := 0, len := 0, outside := false }), ("57", { n := 24, sfx := 0, lab := 66, len := 1, outside := false }), ("57", { n := 58, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 57, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 57, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 57, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 68, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 57, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 204, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 56, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 40, sfx := 0, lab := 0, len := 0, outside := false }), ("58", { n := 269, sfx := 0, lab := 0, len := 0, outside := false }), ("60", { n := 63, sfx := 0, lab := 0, len := 0, outside := false }), ("60", { n := 64, sfx := 0, lab := 0, len := 0, outside := false }), ("68", { n := 69, sfx := 0, lab := 0, len := 0, outside := false }), ("73", { n := 27, sfx := 0, lab := 65, len := 1, outside := false }), ("74", { n := 24, sfx := 0, lab := 0, len := 0, outside := false }), ("76", { n := 27, sfx := 0, lab := 0, len := 0, outside := false }), ("77", { n := 75, sfx := 0, lab := 0, len := 0, outside := false }), ("77", { n := 76, sfx := 0, lab := 0, len := 0, outside := false }), ("77", { n := 75, sfx := 0, lab := 0, len := 0, outside := false }), ("79", { n := 22, sfx := 0, lab := 18504, len := 2, outside := false }), ("79", { n := 24, sfx := 0, lab := 65, len := 1, outside := false }), ("79", { n := 49, sfx := 0, lab := 0, len := 0, outside := true }), ("79", { n := 24, sfx := 0, lab := 65, len := 1, outside := false }), ("83", { n := 68, sfx := 0, lab := 0, len := 0, outside := false }), ("84", { n := 85, sfx := 0, lab := 0, len := 0, outside := false })]

theorem refs5_ok : group5.flatMap refsTagged = refs5 := by decide +kernel

/-- The references of `group6`. -/
def refs6 : List (String × Ref) :=
  [("86", { n := 91, sfx := 0, lab := 0, len := 0, outside := false }), ("90", { n := 86, sfx := 0, lab := 0, len := 0, outside := false }), ("90", { n := 86, sfx := 0, lab := 0, len := 0, outside := false }), ("90", { n := 84, sfx := 0, lab := 0, len := 0, outside := false }), ("91", { n := 84, sfx := 0, lab := 0, len := 0, outside := false }), ("91", { n := 203, sfx := 0, lab := 0, len := 0, outside := false }), ("91", { n := 84, sfx := 0, lab := 0, len := 0, outside := false }), ("92", { n := 203, sfx := 0, lab := 0, len := 0, outside := false }), ("98", { n := 99, sfx := 0, lab := 0, len := 0, outside := false }), ("100", { n := 24, sfx := 0, lab := 68, len := 1, outside := false }), ("102", { n := 88, sfx := 0, lab := 66, len := 1, outside := false }), ("103", { n := 101, sfx := 0, lab := 0, len := 0, outside := false }), ("105", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("106", { n := 125, sfx := 65, lab := 0, len := 0, outside := false })]

theorem refs6_ok : group6.flatMap refsTagged = refs6 := by decide +kernel

/-- The references of `group7`. -/
def refs7 : List (String × Ref) :=
  [("108", { n := 119, sfx := 0, lab := 0, len := 0, outside := false }), ("108", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("108", { n := 125, sfx := 65, lab := 0, len := 0, outside := false }), ("108", { n := 27, sfx := 0, lab := 71, len := 1, outside := false }), ("108-A", { n := 114, sfx := 0, lab := 68, len := 1, outside := false }), ("108-B", { n := 236, sfx := 0, lab := 70, len := 1, outside := false }), ("108-B", { n := 114, sfx := 0, lab := 68, len := 1, outside := false }), ("109", { n := 40, sfx := 0, lab := 67, len := 1, outside := false }), ("109", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("110", { n := 113, sfx := 0, lab := 0, len := 0, outside := false }), ("110", { n := 111, sfx := 0, lab := 0, len := 0, outside := false }), ("110", { n := 236, sfx := 0, lab := 0, len := 0, outside := false }), ("110", { n := 112, sfx := 0, lab := 0, len := 0, outside := false }), ("110", { n := 34, sfx := 0, lab := 69, len := 1, outside := false }), ("112", { n := 106, sfx := 0, lab := 65, len := 1, outside := false }), ("112", { n := 108, sfx := 0, lab := 66, len := 1, outside := false }), ("112", { n := 108, sfx := 0, lab := 66, len := 1, outside := false }), ("112", { n := 106, sfx := 0, lab := 67, len := 1, outside := false }), ("112", { n := 269, sfx := 0, lab := 0, len := 0, outside := false }), ("112-A", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 113, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 233, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 248, sfx := 0, lab := 66, len := 1, outside := false }), ("113", { n := 110, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 109, sfx := 0, lab := 0, len := 0, outside := false }), ("113", { n := 110, sfx := 0, lab := 0, len := 0, outside := false }), ("114", { n := 236, sfx := 0, lab := 0, len := 0, outside := false }), ("114", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("114", { n := 236, sfx := 0, lab := 0, len := 0, outside := false })]

theorem refs7_ok : group7.flatMap refsTagged = refs7 := by decide +kernel

/-- The references of `group8`. -/
def refs8 : List (String × Ref) :=
  [("115", { n := 114, sfx := 0, lab := 0, len := 0, outside := false }), ("115", { n := 236, sfx := 0, lab := 0, len := 0, outside := false }), ("116", { n := 109, sfx := 0, lab := 17219, len := 2, outside := false }), ("119", { n := 236, sfx := 0, lab := 0, len := 0, outside := false }), ("119", { n := 128, sfx := 0, lab := 0, len := 0, outside := false }), ("121", { n := 32, sfx := 0, lab := 0, len := 0, outside := false }), ("124", { n := 123, sfx := 0, lab := 0, len := 0, outside := false }), ("124", { n := 123, sfx := 0, lab := 0, len := 0, outside := false }), ("127", { n := 24, sfx := 0, lab := 67, len := 1, outside := false }), ("128", { n := 116, sfx := 0, lab := 0, len := 0, outside := false }), ("130", { n := 148, sfx := 0, lab := 0, len := 0, outside := false }), ("130", { n := 151, sfx := 0, lab := 0, len := 0, outside := false }), ("134", { n := 168, sfx := 0, lab := 0, len := 0, outside := false }), ("134", { n := 141, sfx := 0, lab := 0, len := 0, outside := false }), ("134", { n := 106, sfx := 0, lab := 65, len := 1, outside := false }), ("134", { n := 148, sfx := 0, lab := 100, len := 1, outside := false }), ("134", { n := 141, sfx := 0, lab := 0, len := 0, outside := false }), ("135", { n := 135, sfx := 65, lab := 0, len := 0, outside := false }), ("135-A", { n := 135, sfx := 0, lab := 0, len := 0, outside := false }), ("135-A", { n := 269, sfx := 0, lab := 0, len := 0, outside := false })]

theorem refs8_ok : group8.flatMap refsTagged = refs8 := by decide +kernel

/-- The references of `group9`. -/
def refs9 : List (String × Ref) :=
  [("141", { n := 133, sfx := 0, lab := 0, len := 0, outside := false }), ("141", { n := 254, sfx := 0, lab := 0, len := 0, outside := false }), ("142", { n := 254, sfx := 0, lab := 0, len := 0, outside := false }), ("143", { n := 254, sfx := 0, lab := 0, len := 0, outside := false }), ("144", { n := 254, sfx := 0, lab := 0, len := 0, outside := false }), ("144", { n := 254, sfx := 0, lab := 0, len := 0, outside := false }), ("145", { n := 254, sfx := 0, lab := 0, len := 0, outside := false }), ("146", { n := 147, sfx := 0, lab := 0, len := 0, outside := false }), ("146", { n := 12, sfx := 0, lab := 0, len := 0, outside := true })]

theorem refs9_ok : group9.flatMap refsTagged = refs9 := by decide +kernel

/-- The references of `group10`. -/
def refs10 : List (String × Ref) :=
  [("148-A", { n := 171, sfx := 0, lab := 0, len := 0, outside := false }), ("150-B", { n := 130, sfx := 0, lab := 0, len := 0, outside := false }), ("150-B", { n := 130, sfx := 0, lab := 99, len := 1, outside := false }), ("150-B", { n := 268, sfx := 0, lab := 0, len := 0, outside := false }), ("150-B", { n := 254, sfx := 0, lab := 0, len := 0, outside := false }), ("151", { n := 32, sfx := 0, lab := 66, len := 1, outside := false }), ("151-A", { n := 151, sfx := 0, lab := 66, len := 1, outside := false }), ("151-A", { n := 34, sfx := 0, lab := 66, len := 1, outside := false }), ("151-A", { n := 151, sfx := 66, lab := 0, len := 0, outside := false }), ("151-A", { n := 34, sfx := 0, lab := 67, len := 1, outside := false }), ("151-A", { n := 151, sfx := 0, lab := 0, len := 0, outside := false }), ("151-A", { n := 5, sfx := 0, lab := 0, len := 0, outside := true })]

theorem refs10_ok : group10.flatMap refsTagged = refs10 := by decide +kernel

/-- The references of `group11`. -/
def refs11 : List (String × Ref) :=
  [("151-B", { n := 31, sfx := 0, lab := 0, len := 0, outside := false }), ("151-B", { n := 151, sfx := 0, lab := 66, len := 1, outside := false }), ("151-B", { n := 151, sfx := 65, lab := 66, len := 1, outside := false }), ("151-B", { n := 151, sfx := 65, lab := 0, len := 0, outside := false }), ("151-B", { n := 34, sfx := 0, lab := 76, len := 1, outside := false }), ("151-C", { n := 151, sfx := 65, lab := 0, len := 0, outside := false }), ("151-D", { n := 14, sfx := 0, lab := 0, len := 0, outside := false }), ("163", { n := 235, sfx := 0, lab := 0, len := 0, outside := false }), ("171", { n := 148, sfx := 65, lab := 0, len := 0, outside := false }), ("196", { n := 6, sfx := 0, lab := 69, len := 1, outside := false }), ("196", { n := 101, sfx := 0, lab := 97, len := 1, outside := false }), ("199", { n := 40, sfx := 0, lab := 99, len := 1, outside := false })]

theorem refs11_ok : group11.flatMap refsTagged = refs11 := by decide +kernel

/-- The references of `group12`. -/
def refs12 : List (String × Ref) :=
  [("203", { n := 222, sfx := 0, lab := 0, len := 0, outside := false }), ("204", { n := 229, sfx := 0, lab := 0, len := 0, outside := false }), ("204", { n := 269, sfx := 0, lab := 0, len := 0, outside := false }), ("204", { n := 230, sfx := 0, lab := 0, len := 0, outside := false }), ("209", { n := 208, sfx := 0, lab := 0, len := 0, outside := false }), ("222", { n := 203, sfx := 0, lab := 0, len := 0, outside := false }), ("223", { n := 203, sfx := 0, lab := 0, len := 0, outside := false }), ("229", { n := 204, sfx := 0, lab := 0, len := 0, outside := false }), ("234", { n := 232, sfx := 0, lab := 0, len := 0, outside := false }), ("235", { n := 5, sfx := 0, lab := 66, len := 1, outside := false })]

theorem refs12_ok : group12.flatMap refsTagged = refs12 := by decide +kernel

/-- The references of `group13`. -/
def refs13 : List (String × Ref) :=
  [("236", { n := 109, sfx := 0, lab := 65, len := 1, outside := false }), ("236", { n := 109, sfx := 0, lab := 17219, len := 2, outside := false }), ("236", { n := 109, sfx := 0, lab := 65, len := 1, outside := false }), ("236", { n := 109, sfx := 0, lab := 17219, len := 2, outside := false }), ("236", { n := 109, sfx := 0, lab := 65, len := 1, outside := false }), ("236", { n := 109, sfx := 0, lab := 17219, len := 2, outside := false }), ("236", { n := 109, sfx := 0, lab := 65, len := 1, outside := false }), ("236", { n := 109, sfx := 0, lab := 17219, len := 2, outside := false }), ("236", { n := 275, sfx := 0, lab := 0, len := 0, outside := false }), ("237-A", { n := 34, sfx := 0, lab := 65, len := 1, outside := false }), ("237-A", { n := 21, sfx := 0, lab := 66, len := 1, outside := false }), ("237-A", { n := 21, sfx := 0, lab := 98, len := 1, outside := false }), ("237-A", { n := 270, sfx := 0, lab := 0, len := 0, outside := false }), ("245", { n := 248, sfx := 0, lab := 0, len := 0, outside := false }), ("257", { n := 232, sfx := 0, lab := 65, len := 1, outside := false }), ("257", { n := 232, sfx := 0, lab := 66, len := 1, outside := false }), ("257", { n := 232, sfx := 0, lab := 0, len := 0, outside := false }), ("257", { n := 234, sfx := 0, lab := 0, len := 0, outside := false }), ("258", { n := 236, sfx := 0, lab := 0, len := 0, outside := false }), ("259", { n := 67, sfx := 0, lab := 0, len := 0, outside := false })]

theorem refs13_ok : group13.flatMap refsTagged = refs13 := by decide +kernel

/-- The references of `group14`. -/
def refs14 : List (String × Ref) :=
  [("264", { n := 237, sfx := 0, lab := 0, len := 0, outside := false }), ("265-A", { n := 1401, sfx := 0, lab := 0, len := 0, outside := true }), ("265-B", { n := 164, sfx := 0, lab := 0, len := 0, outside := false }), ("269", { n := 112, sfx := 0, lab := 0, len := 0, outside := false }), ("270", { n := 6, sfx := 0, lab := 70, len := 1, outside := false }), ("270", { n := 26, sfx := 0, lab := 0, len := 0, outside := true }), ("270", { n := 6, sfx := 0, lab := 70, len := 1, outside := false }), ("273", { n := 207, sfx := 0, lab := 0, len := 0, outside := false }), ("283", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("283", { n := 150, sfx := 0, lab := 0, len := 0, outside := true }), ("284", { n := 21, sfx := 0, lab := 0, len := 0, outside := true }), ("286", { n := 123, sfx := 0, lab := 0, len := 0, outside := false }), ("286", { n := 418, sfx := 0, lab := 0, len := 0, outside := true }), ("287-A", { n := 151, sfx := 65, lab := 65, len := 1, outside := false }), ("287-A", { n := 5, sfx := 0, lab := 0, len := 0, outside := true }), ("287-A", { n := 8, sfx := 0, lab := 0, len := 0, outside := true }), ("288", { n := 3, sfx := 0, lab := 0, len := 0, outside := true }), ("288", { n := 8, sfx := 0, lab := 0, len := 0, outside := true }), ("288", { n := 138, sfx := 0, lab := 0, len := 0, outside := false }), ("288", { n := 108, sfx := 0, lab := 0, len := 0, outside := false })]

theorem refs14_ok : group14.flatMap refsTagged = refs14 := by decide +kernel

/-- The references of `group15`. -/
def refs15 : List (String × Ref) :=
  [("288-A", { n := 288, sfx := 65, lab := 0, len := 0, outside := false }), ("289", { n := 3, sfx := 0, lab := 0, len := 0, outside := true }), ("289", { n := 3, sfx := 0, lab := 0, len := 0, outside := true }), ("289", { n := 3, sfx := 0, lab := 0, len := 0, outside := true }), ("293", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("294", { n := 295, sfx := 0, lab := 0, len := 0, outside := false }), ("294", { n := 296, sfx := 0, lab := 0, len := 0, outside := false }), ("294", { n := 27, sfx := 0, lab := 69, len := 1, outside := false }), ("294", { n := 294, sfx := 0, lab := 65, len := 1, outside := false })]

theorem refs15_ok : group15.flatMap refsTagged = refs15 := by decide +kernel

/-- The references of `group16`. -/
def refs16 : List (String × Ref) :=
  [("295", { n := 296, sfx := 0, lab := 0, len := 0, outside := false }), ("295", { n := 296, sfx := 0, lab := 0, len := 0, outside := false }), ("295", { n := 294, sfx := 0, lab := 67, len := 1, outside := false }), ("295", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("295", { n := 294, sfx := 0, lab := 69, len := 1, outside := false }), ("295", { n := 109, sfx := 0, lab := 85, len := 1, outside := false }), ("296", { n := 294, sfx := 0, lab := 66, len := 1, outside := false }), ("296", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("296", { n := 294, sfx := 0, lab := 67, len := 1, outside := false }), ("296", { n := 294, sfx := 0, lab := 69, len := 1, outside := false }), ("296", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("296", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("296", { n := 300, sfx := 0, lab := 0, len := 0, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 66, len := 1, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 69, len := 1, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 67, len := 1, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 69, len := 1, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 69, len := 1, outside := false }), ("296-A", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("296-A", { n := 293, sfx := 0, lab := 74, len := 1, outside := false }), ("296-A", { n := 106, sfx := 0, lab := 0, len := 0, outside := false }), ("297", { n := 297, sfx := 0, lab := 65, len := 1, outside := false }), ("297-A", { n := 9, sfx := 0, lab := 0, len := 0, outside := true })]

theorem refs16_ok : group16.flatMap refsTagged = refs16 := by decide +kernel

/-- The references of `group17`. -/
def refs17 : List (String × Ref) :=
  [("300", { n := 296, sfx := 0, lab := 0, len := 0, outside := false }), ("301", { n := 295, sfx := 0, lab := 0, len := 0, outside := false }), ("304", { n := 237, sfx := 0, lab := 0, len := 0, outside := false }), ("305", { n := 294, sfx := 0, lab := 0, len := 0, outside := false }), ("305", { n := 3, sfx := 0, lab := 0, len := 0, outside := true }), ("308", { n := 305, sfx := 0, lab := 0, len := 0, outside := false }), ("308", { n := 306, sfx := 0, lab := 0, len := 0, outside := false }), ("311", { n := 294, sfx := 0, lab := 68, len := 1, outside := false }), ("311", { n := 294, sfx := 0, lab := 69, len := 1, outside := false })]

theorem refs17_ok : group17.flatMap refsTagged = refs17 := by decide +kernel

set_option maxRecDepth 100000 in
/-- The groups are the sections of the Code, in order. -/
theorem groups_cover : group0 ++ group1 ++ group2 ++ group3 ++ group4 ++ group5 ++ group6 ++ group7 ++ group8 ++ group9 ++ group10 ++ group11 ++ group12 ++ group13 ++ group14 ++ group15 ++ group16 ++ group17 = nirc.articles := rfl

/-- Every reference of every section, written out. -/
def allRefs : List (String × Ref) :=
  refs0 ++ refs1 ++ refs2 ++ refs3 ++ refs4 ++ refs5 ++ refs6 ++ refs7 ++ refs8 ++ refs9 ++ refs10 ++ refs11 ++ refs12 ++ refs13 ++ refs14 ++ refs15 ++ refs16 ++ refs17

/-- The references written out are those the scan finds in all 339 sections. -/
theorem allRefs_ok : nirc.articles.flatMap refsTagged = allRefs := by
  rw [← groups_cover]
  simp only [List.flatMap_append, refs0_ok, refs1_ok, refs2_ok, refs3_ok, refs4_ok, refs5_ok, refs6_ok, refs7_ok, refs8_ok, refs9_ok, refs10_ok, refs11_ok, refs12_ok, refs13_ok, refs14_ok, refs15_ok, refs16_ok, refs17_ok]
  rfl

/-- The flagged references of the whole Code. -/
def report : Nat × Nat × List (String × Nat × Nat × Nat × Nat) :=
  reportOf (nirc.articles.flatMap refsTagged)

/-- `reportOf` over a list, from any starting value: the counts add and the flagged lists join. -/
private theorem reportFold (refs : List (String × Ref)) (acc : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) :
    refs.foldl (fun (acc : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) p =>
    (acc.1 + 1, acc.2.1 + (if p.2.n == 291 || p.2.n == 292 then 1 else 0),
      acc.2.2 ++ (if classify p.2 == 4 then [] else [(p.1, classify p.2, p.2.n, p.2.sfx, p.2.lab)])))
    acc =
    (acc.1 + (reportOf refs).1, acc.2.1 + (reportOf refs).2.1, acc.2.2 ++ (reportOf refs).2.2) := by
  induction refs generalizing acc with
  | nil => simp [reportOf]
  | cons p refs ih =>
    have h3 := ih ((0 : Nat) + 1, 0 + (if p.2.n == 291 || p.2.n == 292 then 1 else 0),
      [] ++ (if classify p.2 == 4 then [] else
        [(p.1, classify p.2, p.2.n, p.2.sfx, p.2.lab)]))
    have h4 : reportOf (p :: refs) = _ := h3
    simp only [List.foldl_cons]
    rw [ih, h4]
    simp [Nat.add_assoc, List.append_assoc]

private theorem reportOf_append (xs ys : List (String × Ref)) :
    reportOf (xs ++ ys) = ((reportOf xs).1 + (reportOf ys).1,
      (reportOf xs).2.1 + (reportOf ys).2.1, (reportOf xs).2.2 ++ (reportOf ys).2.2) := by
  unfold reportOf
  rw [List.foldl_append, reportFold]
  exact rfl

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep0 : reportOf refs0 = ((13, 0, [("22", 3, 2, 0, 0), ("22", 3, 2, 0, 68)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep1 : reportOf refs1 = ((39, 0, [("24", 1, 6, 0, 69)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep2 : reportOf refs2 = ((4, 0, []) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep3 : reportOf refs3 = ((14, 0, []) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep4 : reportOf refs4 = ((20, 0, [("51", 3, 3, 0, 71)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep5 : reportOf refs5 = ((28, 0, [("79", 3, 49, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep6 : reportOf refs6 = ((14, 0, [("100", 1, 24, 0, 68)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep7 : reportOf refs7 = ((32, 0, []) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep8 : reportOf refs8 = ((20, 0, [("127", 1, 24, 0, 67)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep9 : reportOf refs9 = ((9, 0, [("146", 3, 12, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep10 : reportOf refs10 = ((12, 0, [("150-B", 1, 130, 0, 99), ("151-A", 3, 5, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep11 : reportOf refs11 = ((12, 0, [("151-B", 1, 34, 0, 76), ("196", 1, 6, 0, 69)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep12 : reportOf refs12 = ((10, 0, []) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep13 : reportOf refs13 = ((20, 0, [("237-A", 1, 21, 0, 66)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep14 : reportOf refs14 = ((20, 0, [("265-A", 3, 1401, 0, 0), ("270", 3, 26, 0, 0), ("283", 3, 150, 0, 0), ("284", 3, 21, 0, 0), ("286", 3, 418, 0, 0),
    ("287-A", 3, 5, 0, 0), ("287-A", 3, 8, 0, 0), ("288", 3, 3, 0, 0), ("288", 3, 8, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep15 : reportOf refs15 = ((9, 0, [("289", 3, 3, 0, 0), ("289", 3, 3, 0, 0), ("289", 3, 3, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep16 : reportOf refs16 = ((25, 0, [("295", 1, 109, 0, 85), ("297-A", 3, 9, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
private theorem rep17 : reportOf refs17 = ((9, 0, [("305", 3, 3, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by decide +kernel

set_option synthInstance.maxSize 4096 in
set_option synthInstance.maxHeartbeats 200000 in
/-- The scan finds 310 references in the 339 sections and flags 28. Class 3 entries
name another law, class 1 a label that the target does not print, class 0 a section with
no text. -/
theorem report_table : reportOf allRefs = ((310, 0, [("22", 3, 2, 0, 0), ("22", 3, 2, 0, 68), ("24", 1, 6, 0, 69), ("51", 3, 3, 0, 71), ("79", 3, 49, 0, 0),
    ("100", 1, 24, 0, 68), ("127", 1, 24, 0, 67), ("146", 3, 12, 0, 0), ("150-B", 1, 130, 0, 99),
    ("151-A", 3, 5, 0, 0), ("151-B", 1, 34, 0, 76), ("196", 1, 6, 0, 69), ("237-A", 1, 21, 0, 66),
    ("265-A", 3, 1401, 0, 0), ("270", 3, 26, 0, 0), ("283", 3, 150, 0, 0), ("284", 3, 21, 0, 0),
    ("286", 3, 418, 0, 0), ("287-A", 3, 5, 0, 0), ("287-A", 3, 8, 0, 0), ("288", 3, 3, 0, 0), ("288", 3, 8, 0, 0),
    ("289", 3, 3, 0, 0), ("289", 3, 3, 0, 0), ("289", 3, 3, 0, 0), ("295", 1, 109, 0, 85), ("297-A", 3, 9, 0, 0),
    ("305", 3, 3, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by
  simp only [allRefs, reportOf_append, rep0, rep1, rep2, rep3, rep4, rep5, rep6, rep7, rep8, rep9, rep10, rep11, rep12, rep13, rep14, rep15, rep16, rep17]
  rfl

theorem report_eq : report = ((310, 0, [("22", 3, 2, 0, 0), ("22", 3, 2, 0, 68), ("24", 1, 6, 0, 69), ("51", 3, 3, 0, 71), ("79", 3, 49, 0, 0),
    ("100", 1, 24, 0, 68), ("127", 1, 24, 0, 67), ("146", 3, 12, 0, 0), ("150-B", 1, 130, 0, 99),
    ("151-A", 3, 5, 0, 0), ("151-B", 1, 34, 0, 76), ("196", 1, 6, 0, 69), ("237-A", 1, 21, 0, 66),
    ("265-A", 3, 1401, 0, 0), ("270", 3, 26, 0, 0), ("283", 3, 150, 0, 0), ("284", 3, 21, 0, 0),
    ("286", 3, 418, 0, 0), ("287-A", 3, 5, 0, 0), ("287-A", 3, 8, 0, 0), ("288", 3, 3, 0, 0), ("288", 3, 8, 0, 0),
    ("289", 3, 3, 0, 0), ("289", 3, 3, 0, 0), ("289", 3, 3, 0, 0), ("295", 1, 109, 0, 85), ("297-A", 3, 9, 0, 0),
    ("305", 3, 3, 0, 0)]) : Nat × Nat × List (String × Nat × Nat × Nat × Nat)) := by
  unfold report
  rw [allRefs_ok]
  exact report_table

/-- No reference in the Code points at a section that is absent or has no text. This
covers the four sections the text shows as repealed (29, 35, 62, 89): none of them is
named by the first number after "Section" or "Sections". -/
theorem no_reference_to_absent_section : (report.2.2.filter fun e => e.2.1 == 0) = [] := by
  rw [report_eq] <;> rfl

/-- Twenty references are followed, after up to three "(...)" groups, by " of Republic",
" of Presidential", " of Executive", " of R.A", " of Act" or ", Chapter". The scan sets them
aside. Two of them name a number that is not a section of the Code: Sec. 265-A to
"Section 1401 of Republic Act No. 10863" and Sec. 286 to "Section 418 of Presidential
Decree No. 612". The rest name a number that is also a section of the Code, so the scan
cannot check them; they are not counted as references into the Code. -/
theorem outside_refs : (report.2.2.filter fun e => e.2.1 == 3).map (fun e => e.1) =
    ["22", "22", "51", "79", "146", "151-A", "265-A", "270", "283", "284", "286", "287-A", "287-A", "288",
      "288", "289", "289", "289", "297-A", "305"] := by
  rw [report_eq] <;> rfl

cite outside_22 : nirc.sec22 at 2026-04-09 says "Section 2(D)(C) of Republic Act No. 337"
cite outside_51 : nirc.sec51 at 2026-04-09 says "Section 3(G) of Republic Act No. 11641"
cite outside_265A : nirc.sec265A at 2026-04-09 says "Section 1401 of Republic Act No. 10863"
cite outside_286 : nirc.sec286 at 2026-04-09 says "Section 418 of Presidential Decree No. 612"

/-- Eight references name a paragraph label that the target section does not print:
Sec. 24 and Sec. 196 to 6(E), Sec. 100 to 24(D), Sec. 127 to 24(C), Sec. 150-B to 130(c),
Sec. 151-B to 34(L), Sec. 237-A to 21(B) and Sec. 295 to 109(U). The label bytes are the
letters E, E, D, C, c, L, B and U. In three of them (150-B, 237-A, 295) the target prints the same
letter in the other case, which is a misprinted label and not counted in the findings.
Sec. 24 does print a "(c)" under (A)(1), a different paragraph from the "(C)" that
Sec. 127 names. -/
theorem dangling_labels :
    (report.2.2.filter fun e => e.2.1 == 1).map (fun e => (e.1, e.2.2.1, e.2.2.2.2)) =
      [("24", 6, 69), ("100", 24, 68), ("127", 24, 67), ("150-B", 130, 99), ("151-B", 34, 76),
        ("196", 6, 69), ("237-A", 21, 66), ("295", 109, 85)] := by
  rw [report_eq] <;> rfl

/-- The three case-only matches: the target prints the letter in the other case, and not
in the case that the reference uses. Sec. 130 prints (C) and not (c), Sec. 21 prints (b)
and not (B), Sec. 109 prints (u) and not (U). -/
theorem case_only_matches :
    lacksLabel nirc.sec130 (text! "c").val 1 = true ∧ lacksLabel nirc.sec130 (text! "C").val 1 = false ∧
    lacksLabel nirc.sec21 (text! "B").val 1 = true ∧ lacksLabel nirc.sec21 (text! "b").val 1 = false ∧
    lacksLabel nirc.sec109 (text! "U").val 1 = true ∧ lacksLabel nirc.sec109 (text! "u").val 1 = false := by
  decide +kernel

cite case_130 : nirc.sec150B at 2026-04-09 says "the sworn statement provided in Section 130(c) of the NIRC"
cite case_109 : nirc.sec295 at 2026-04-09 says "shall be covered by the provisions of Sections 109(U) and 135(A) of this Code"
cite case_21 : nirc.sec237A at 2026-04-09 says "micro and small taxpayers as defined under Section 21(B) of this Code"

cite ref_100 : nirc.sec100 at 2026-04-09 says "Where property, other than real property referred to in Section 24(D), is transferred"
cite ref_127 : nirc.sec127 at 2026-04-09 says "shall be exempt from the tax imposed in Sections 24(C), 27(D)(2), 28(A)(8)(c), and 28(B)(5)(c) of this Code"
cite ref_151B : nirc.sec151B at 2026-04-09 says "the optional standard deduction under Section 34(L) of this Code shall not be used"

/-! ## 2. Sec. 24 has no Subsections (C) and (D) -/

cite sec24_cd_refs : nirc.sec24 at 2026-04-09 says "other than income subject to tax under Subsections (B), (C), and (D) of this Section"
cite sec24_b : nirc.sec24 at 2026-04-09 says "(B) Rates of Tax on Certain Passive Income. -"
cite sec24_b3 : nirc.sec24 at 2026-04-09 says "(3) Capital Gains from the Sale, Exchange, or Disposition of Shares of Stock not Traded in a Local or Foreign Stock Exchange."
cite sec24_b4 : nirc.sec24 at 2026-04-09 says "(4) Capital Gains from Sale of Real Property. -"

/-- Sec. 24 has paragraphs (A) and (B) only. Neither (C) nor (D) is printed. -/
theorem sec24_no_c_no_d :
    lacksLabel nirc.sec24 (text! "C").val 1 = true ∧ lacksLabel nirc.sec24 (text! "D").val 1 = true := by
  decide +kernel

/-- Sec. 24 does print (A) and (B). -/
theorem sec24_has_a_and_b :
    lacksLabel nirc.sec24 (text! "A").val 1 = false ∧ lacksLabel nirc.sec24 (text! "B").val 1 = false := by
  decide +kernel

/-! ## 3. Sec. 34 skips (L) and Sec. 151-B cites (L) -/

cite sec34_k_osd : nirc.sec34 at 2026-04-09 says "(K) Optional Standard Deduction (OSD). - In lieu of the deductions allowed under the preceding Subsections"
cite sec34_l_osd_2021 : nirc.sec34 at 2021-12-10 says "(L) Optional Standard Deduction (OSD). - In lieu of the deductions allowed under the preceding Subsections"

/-- Sec. 34 prints (K) and (M) and no (L). The two (M) paragraphs are in `NircTypos`. -/
theorem sec34_no_l :
    lacksLabel nirc.sec34 (text! "L").val 1 = true ∧ lacksLabel nirc.sec34 (text! "K").val 1 = false ∧
      lacksLabel nirc.sec34 (text! "M").val 1 = false := by
  decide +kernel

/-- The version before RA 11976 (2024-01-22) printed the optional standard deduction as (L) and
the version after it as (K), and the law that wrote the version in force is RA 12214. -/
theorem sec34_relettered :
    lawAt nirc.sec34 (date! 2021-12-10) ≠ some "ra11976" ∧ lawAt nirc.sec34 (date! 2024-01-22) = some "ra11976" := by
  decide +kernel

/-! ## 3a. Secs. 24 and 196 cite Sec. 6(E), which RA 12001 repealed -/

cite sec6_e_before : nirc.sec6 at 2024-01-22 says "(E) Authority of the Commissioner to Prescribe Real Property Values."
cite sec24_cites_6e : nirc.sec24 at 2026-04-09 says "gross selling price or current fair market value as determined in accordance with Section 6(E) of this Code"
cite sec196_cites_6e : nirc.sec196 at 2026-04-09 says "its fair market value determined in accordance with Section 6(E) of this Code"
cite sec6_d_now : nirc.sec6 at 2026-04-09 says "(D) Authority to Terminate Taxable Period."
cite sec6_f_now : nirc.sec6 at 2026-04-09 says "(F) Authority of the Commissioner to Inquire into Bank Deposit Accounts"

/-- Sec. 6 prints (D) and (F) and no (E), and RA 12001 wrote the version in force. -/
theorem sec6_no_e :
    lacksLabel nirc.sec6 (text! "E").val 1 = true ∧ lacksLabel nirc.sec6 (text! "D").val 1 = false ∧
      lawAt nirc.sec6 today = some "ra12001" ∧ lawAt nirc.sec6 (date! 2024-07-04) ≠ some "ra12001" := by
  decide +kernel

/-! ## 4. RA 11590 text that stays after RA 12312 -/

cite gaming_125A : nirc.sec125A at 2026-04-09 says "shall be levied, assessed, and collected a gaming tax equivalent to five percent (5%)"
cite gaming_27 : nirc.sec27 at 2026-04-09 says "(F) Offshore Gaming Licensees."
cite gaming_28 : nirc.sec28 at 2026-04-09 says "(7) Offshore Gaming Licenses."
cite gaming_25 : nirc.sec25 at 2026-04-09 says "(G) Alien Individuals Employed by an Offshore Gaming Licensee and Service Providers."
cite gaming_22 : nirc.sec22 at 2026-04-09 says "The term ‘offshore gaming licensee’ shall refer to the offshore gaming operator"
cite gaming_106 : nirc.sec106 at 2026-04-09 says "Sales to offshore gaming licensees subject to gaming tax under Section 125-A of this Code."
cite gaming_108 : nirc.sec108 at 2026-04-09 says "Services rendered to offshore gaming licensees subject to gaming tax under Section 125-A of this Code"
cite gaming_288 : nirc.sec288 at 2026-04-09 says "Disposition of Revenues from Gaming Tax on Offshore Gaming Licensees."

/-- Sec. 125-A was inserted by RA 11590 and no later law edited it. -/
theorem sec125A_only_ra11590 :
    lawAt nirc.sec125A today = some "ra11590" ∧ nirc.sec125A.history.length = 1 := by decide +kernel

/-- The law that wrote the version in force of each of Secs. 22, 25, 27, 28, 106, 108 and
288, which carry offshore gaming wording. RA 11590 wrote the gaming wording into each of
them, and the version in force came from a later law: RA 12214, RA 12066 or RA 12023. -/
theorem gaming_sections_last_law :
    [lawAt nirc.sec22 today, lawAt nirc.sec25 today, lawAt nirc.sec27 today, lawAt nirc.sec28 today,
      lawAt nirc.sec106 today, lawAt nirc.sec108 today, lawAt nirc.sec288 today] =
    [some "ra12214", some "ra12214", some "ra12214", some "ra12214", some "ra12066", some "ra12066", some "ra12023"] := by
  decide +kernel

/-! ## 5. Sec. 151-A(A) has no paragraph for operations outside mineral reservations -/

cite royalty_a1 : nirc.sec151A at 2026-04-09 says "(1) Operations Within Mineral Reservations. - Large-scale metallic mining operations within mineral reservations"
cite royalty_proviso : nirc.sec151A at 2026-04-09 says "Provided, That if the margin of large-scale metallic mining operations outside mineral reservations is less than or equal to zero percent (0%)"
cite royalty_a_intro : nirc.sec151A at 2026-04-09 says "shall be levied on large-scale metallic mining operations, or the exploration, development, and utilization of metallic minerals under a mineral agreement or financial or technical assistance agreement"

/-- Sec. 151-A has no heading for operations outside mineral reservations, and the
only mention of them in the section is the proviso and the filing rule. -/
theorem royalty_no_outside_paragraph :
    lacks nirc.sec151A (text! "Operations Outside Mineral Reservations") = true ∧
      lacks nirc.sec151A (text! "(2) Operations") = true := by
  decide +kernel

/-- The text before the first place where `q` occurs. -/
def prefixBefore (t q : Text) : Option Text :=
  (findKey q.val (1 <<< (8 * q.len)) t.len t.val 0).map fun off => ⟨off, t.val % (1 <<< (8 * off))⟩

/-- Between the opening of Sec. 151-A and its Subsection (B) no line starts with "(2)",
and the text does not start with it. -/
theorem royalty_no_para2_in_a :
    (match nirc.sec151A.at today with
      | none => none
      | some t => (prefixBefore t (text! "\n(B) For purposes of this section, the term:")).map
          fun p => !(containsWindowed (text! "\n(2)") p) && !(containsWindowed (text! "(2) ") ⟨4, p.val % (1 <<< 32)⟩)) =
      some true := by
  decide +kernel

/-! ## 6. Sec. 144(B): two prohibitions and two penalties for a sale to a person under eighteen -/

cite tobacco_minors : nirc.sec144 at 2026-04-09 says "The sale and distribution, or transfer of heated tobacco products by any person to minors"
cite tobacco_minor_18 : nirc.sec144 at 2026-04-09 says "refers to any person below eighteen (18) years old. Any violation of this provision shall be punishable with the same penalties provided for in Republic Act No. 9211"
cite tobacco_21 : nirc.sec144 at 2026-04-09 says "Selling heated tobacco products to persons below twenty-one (21) years old shall be prohibited, and shall be punished with a fine of Ten thousand pesos (P10,000.00) and imprisonment of thirty (30) days."
cite vapor_minors : nirc.sec144 at 2026-04-09 says "The sale and distribution, or transfer of vapor products by any person to minors"
cite vapor_21 : nirc.sec144 at 2026-04-09 says "Selling vapor products to persons below twenty-one (21) years old shall be prohibited, and shall be punished with a fine of Ten thousand pesos (P10,000.00)"

/-! ## Rejected lead: CREATE moved old Secs. 291 and 292 to 312 and 313 -/

/-- No reference names Sec. 291 or Sec. 292 by its number. After CREATE those numbers are
the new Title XIII (Tax Incentives); the old sections are Secs. 312 and 313. The scan reads
the first number after "Section" or "Sections". -/
theorem no_reference_to_old_291_292 : report.2.1 = 0 := by
  rw [report_eq] <;> rfl

end PhLaw.Findings.NircRefs
