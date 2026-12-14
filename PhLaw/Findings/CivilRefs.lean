import PhLaw.Civil
import PhLaw.Const

/-!
# Civil Code references, fossils and reading findings

The code is the Civil Code of the Philippines (RA 386) as in force in its latest version,
dated 2018-08-17 (RA 11057). Each finding quotes the text with a dated `cite`, so a changed
text breaks the build. A theorem is added where a finding claims more than the presence of
a quote: a reference list computed from the whole text, an article that no law edited, or
the law that wrote the version in force.

Laws outside this repo (the Family Code, the Labor Code, the Administrative Code and
others) cannot be quoted by a `cite`. A finding names the law and its section in the
statement and quotes only the Civil Code side.

The findings describe wording only. None uses case law or says how a court would read a
provision.
-/

namespace PhLaw.Findings.CivilRefs
open PhLaw

/-- The date of the latest version. -/
def today : Date := date! 2018-08-17

/-- The date the Code took effect, the date of the base text. -/
def base : Date := date! 1950-08-30

/-! ## Helpers: a scanner for "article N" references

The scanner runs on the bytes of a text kept as one base-256 number. It reads the low byte,
then shifts by 8 bits. It finds "rticle" (so both "article" and "Article"), an optional
"s", one space and a number. It then reads a list: after each number it skips ", No. N" or
", paragraph N", and goes on when it finds ", and ", ", or ", ", ", " and ", " or " or
" to " followed by digits. " to " marks a range, and the range is read as every article
from the number before it to the number after it.

Limits, stated so no one reads more into the result: words such as "the preceding article"
are not read; "articles" followed by a comma is not read (Art. 1358 prints "articles,
1403, No. 2 and 1405", so that list is missed); a list is read for at most 13 numbers; a
number written after "Nos." is not read; and a reference to an article of another law would be read as a reference into the
Code (the text has none: every "article N" is followed by " of this Code", or by no law
name, or by words that are not a law name). -/

def isDigit (b : Nat) : Bool := decide (48 ≤ b) && decide (b ≤ 57)

/-- Digits at the low end of `v`: value, count, rest. -/
def readDigits : Nat → Nat → Nat → Nat × Nat × Nat
  | 0, v, acc => (acc, 0, v)
  | f + 1, v, acc =>
    if isDigit (v % 256) then
      let r := readDigits f (v >>> 8) (acc * 10 + (v % 256 - 48))
      (r.1, r.2.1 + 1, r.2.2)
    else (acc, 0, v)

/-- The low bytes of `v` are the bytes of `q`. -/
def startsWith (v : Nat) (q : Text) : Bool := v % (1 <<< (8 * q.len)) == q.val

/-- Skips ", No. " or ", paragraph " and the digits after it, when digits follow. -/
def skipNote (v : Nat) : Nat :=
  if startsWith v (text! ", No. ") then
    match readDigits 6 (v >>> 48) 0 with
    | (_, k, r) => if k == 0 then v else r
  else if startsWith v (text! ", paragraph ") then
    match readDigits 6 (v >>> 96) 0 with
    | (_, k, r) => if k == 0 then v else r
  else v

/-- The separator at the low end of `v`: its length (0 when none) and whether it is " to ". -/
def sepAt (v : Nat) : Nat × Bool :=
  if startsWith v (text! ", and ") then (6, false)
  else if startsWith v (text! ", or ") then (5, false)
  else if startsWith v (text! ", ") then (2, false)
  else if startsWith v (text! " and ") then (5, false)
  else if startsWith v (text! " or ") then (4, false)
  else if startsWith v (text! " to ") then (4, true)
  else (0, false)

/-- The rest of a list: each number with `true` when " to " came before it. -/
def readMore : Nat → Nat → List (Nat × Bool)
  | 0, _ => []
  | f + 1, v =>
    let w := skipNote v
    match sepAt w with
    | (l, rng) =>
      if l == 0 then [] else
      match readDigits 6 (w >>> (8 * l)) 0 with
      | (n, k, r) => if k == 0 then [] else (n, rng) :: readMore f r

/-- The list whose first number starts at the low end of `v`. -/
def readList (v : Nat) : Option (List (Nat × Bool)) :=
  match readDigits 6 v 0 with
  | (n, k, r) => if k == 0 then none else some ((n, false) :: readMore 12 r)

/-- The offset of the first place among the next `fuel` positions where the low bytes
of `v` equal `q` (`mask` bytes). `acc` counts the positions passed. -/
def findKey (q mask : Nat) : Nat → Nat → Nat → Option Nat
  | 0, _, _ => none
  | f + 1, v, acc => if v % mask == q then some acc else findKey q mask f (v >>> 8) (acc + 1)

/-- Every list whose "rticle" starts among the next `rem` positions of `v`. `h` bounds
the number of lists. -/
def scanWindow : Nat → Nat → Nat → List (List (Nat × Bool))
  | 0, _, _ => []
  | h + 1, rem, v =>
    match findKey (text! "rticle").val (1 <<< 48) rem v 0 with
    | none => []
    | some off =>
      let w := v >>> (8 * (off + 6))
      let rest := scanWindow h (rem - (off + 6)) w
      let w2 := if w % 256 == 115 then w >>> 8 else w
      if w2 % 256 == 32 then
        match readList (w2 >>> 8) with
        | some r => r :: rest
        | none => rest
      else rest

/-- Every list in a text. The text is cut into windows of 64 start positions, each cut
with 96 more bytes so that a list that starts at the end of a window is read whole (the
longest list in the Code, in Art. 2219, is under 50 bytes long). -/
def scanText (t : Text) : List (List (Nat × Bool)) :=
  (List.range (t.len / 64 + 1)).flatMap fun k =>
    scanWindow 8 64 ((t.val >>> (8 * 64 * k)) % (1 <<< (8 * 160)))

/-- The lists in the text of `a` on `today`. -/
def refsOf (a : Article) : List (List (Nat × Bool)) :=
  match a.at today with
  | none => []
  | some t => scanText t

/-- The lists of one article, tagged with its id. -/
def refsTagged (a : Article) : List (String × List (Nat × Bool)) :=
  (refsOf a).map fun r => (a.id, r)

/-- The article numbers a list names. `p` is the number before the first item. -/
def expand : List (Nat × Bool) → Nat → List Nat
  | [], _ => []
  | (n, false) :: r, _ => n :: expand r n
  | (n, true) :: r, p => (List.range (n - p)).map (fun i => p + 1 + i) ++ expand r n

/-- The article with number `n`: the `n`-th of `civil.articles`. `ids_match` shows the
`n`-th article has id `n`. -/
def nth (n : Nat) : Option Article :=
  if n == 0 then none else (civil.articles.drop (n - 1)).head?

/-- Article `n` has text on `d`. -/
def hasTextAt (d : Date) (n : Nat) : Bool :=
  match nth n with
  | none => false
  | some a => (a.at d).isSome

/-- Two lists agree from `c` on if they agree on the next `k` and from `c + k` on. -/
theorem drop_eq_of_slice {α : Type} (xs ys : List α) (c k : Nat)
    (h1 : (xs.drop c).take k = (ys.drop c).take k) (h2 : xs.drop (c + k) = ys.drop (c + k)) :
    xs.drop c = ys.drop c := by
  have a := List.take_append_drop k (xs.drop c)
  have b := List.take_append_drop k (ys.drop c)
  rw [List.drop_drop, Nat.add_comm] at a b
  rw [Nat.add_comm c k] at h2
  rw [← a, ← b, h1, h2]

/-! The kernel keeps the intermediate terms of a theorem until it ends, and `Nat.repr` of 2270
numbers in one theorem held 1.8 GB. The comparison is split into eight slices, one theorem each. -/

private theorem ids_slice_0 :
    ((civil.articles.map (fun a => a.id)).drop 0).take 300 =
      (((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 0).take 300 := by
  decide +kernel

private theorem ids_slice_1 :
    ((civil.articles.map (fun a => a.id)).drop 300).take 300 =
      (((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 300).take 300 := by
  decide +kernel

private theorem ids_slice_2 :
    ((civil.articles.map (fun a => a.id)).drop 600).take 300 =
      (((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 600).take 300 := by
  decide +kernel

private theorem ids_slice_3 :
    ((civil.articles.map (fun a => a.id)).drop 900).take 300 =
      (((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 900).take 300 := by
  decide +kernel

private theorem ids_slice_4 :
    ((civil.articles.map (fun a => a.id)).drop 1200).take 300 =
      (((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 1200).take 300 := by
  decide +kernel

private theorem ids_slice_5 :
    ((civil.articles.map (fun a => a.id)).drop 1500).take 300 =
      (((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 1500).take 300 := by
  decide +kernel

private theorem ids_slice_6 :
    ((civil.articles.map (fun a => a.id)).drop 1800).take 300 =
      (((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 1800).take 300 := by
  decide +kernel

private theorem ids_slice_7 :
    (civil.articles.map (fun a => a.id)).drop 2100 =
      ((List.range 2270).map (fun i => Nat.repr (i + 1))).drop 2100 := by
  decide +kernel


/-- The articles are numbered 1 to 2270, in order. -/
theorem ids_match : civil.articles.map (fun a => a.id) = (List.range 2270).map (fun i => Nat.repr (i + 1)) := by
  have h := ids_slice_7
  have h := drop_eq_of_slice _ _ 1800 300 ids_slice_6 h
  have h := drop_eq_of_slice _ _ 1500 300 ids_slice_5 h
  have h := drop_eq_of_slice _ _ 1200 300 ids_slice_4 h
  have h := drop_eq_of_slice _ _ 900 300 ids_slice_3 h
  have h := drop_eq_of_slice _ _ 600 300 ids_slice_2 h
  have h := drop_eq_of_slice _ _ 300 300 ids_slice_1 h
  have h := drop_eq_of_slice _ _ 0 300 ids_slice_0 h
  exact h

/-- The number of lists, the number of article numbers they name, and each (source,
target) pair whose target has no text on `today`. -/
def report (refs : List (String × List (Nat × Bool))) : Nat × Nat × List (String × Nat) :=
  (refs.length, (refs.flatMap fun p => expand p.2 0).length,
    refs.flatMap fun p => ((expand p.2 0).filter fun n => !hasTextAt today n).map fun n => (p.1, n))

/-- The law that wrote the version of `a` in force on `d`. -/
def lawAt (a : Article) (d : Date) : Option String :=
  a.history.foldl (fun acc (v : Version) => if v.date ≤ d then some v.law else acc) none

/-- The law that wrote the version of article `n` in force on `d`. -/
def lawOf (n : Nat) (d : Date) : Option String :=
  (nth n).bind fun a => lawAt a d

/-- Article `n` has one version: no law edited it. -/
def neverEdited (n : Nat) : Bool :=
  match nth n with
  | none => false
  | some a => a.history.length == 1

/-- `q` occurs in the text of article `n` on `d`. -/
def hasAt (d : Date) (n : Nat) (q : Text) : Bool :=
  match nth n with
  | none => false
  | some a =>
    match a.at d with
    | none => false
    | some t => contains q t

/-! ## 1. Computed check: "article N" references over the whole text

The scan reads the text of every article on 2018-08-17. The kernel keeps every
intermediate number of one proof in its cache, so the articles are cut into 14 groups of
at most 45 kB of text, in order, and each group has its own proof that its lists are the
ones written out below. A last proof joins the groups (`groups_cover`, by `rfl`) and the
report is computed from the written lists.
-/

/-- Arts. 1 to 427. -/
def group0 : List Article := [civil.art1, civil.art2, civil.art3, civil.art4, civil.art5, civil.art6, civil.art7, civil.art8, civil.art9, civil.art10, civil.art11, civil.art12, civil.art13, civil.art14, civil.art15, civil.art16, civil.art17, civil.art18, civil.art19, civil.art20, civil.art21, civil.art22, civil.art23, civil.art24, civil.art25, civil.art26, civil.art27, civil.art28, civil.art29, civil.art30, civil.art31, civil.art32, civil.art33, civil.art34, civil.art35, civil.art36, civil.art37, civil.art38, civil.art39, civil.art40, civil.art41, civil.art42, civil.art43, civil.art44, civil.art45, civil.art46, civil.art47, civil.art48, civil.art49, civil.art50, civil.art51, civil.art52, civil.art53, civil.art54, civil.art55, civil.art56, civil.art57, civil.art58, civil.art59, civil.art60, civil.art61, civil.art62, civil.art63, civil.art64, civil.art65, civil.art66, civil.art67, civil.art68, civil.art69, civil.art70, civil.art71, civil.art72, civil.art73, civil.art74, civil.art75, civil.art76, civil.art77, civil.art78, civil.art79, civil.art80, civil.art81, civil.art82, civil.art83, civil.art84, civil.art85, civil.art86, civil.art87, civil.art88, civil.art89, civil.art90, civil.art91, civil.art92, civil.art93, civil.art94, civil.art95, civil.art96, civil.art97, civil.art98, civil.art99, civil.art100, civil.art101, civil.art102, civil.art103, civil.art104, civil.art105, civil.art106, civil.art107, civil.art108, civil.art109, civil.art110, civil.art111, civil.art112, civil.art113, civil.art114, civil.art115, civil.art116, civil.art117, civil.art118, civil.art119, civil.art120, civil.art121, civil.art122, civil.art123, civil.art124, civil.art125, civil.art126, civil.art127, civil.art128, civil.art129, civil.art130, civil.art131, civil.art132, civil.art133, civil.art134, civil.art135, civil.art136, civil.art137, civil.art138, civil.art139, civil.art140, civil.art141, civil.art142, civil.art143, civil.art144, civil.art145, civil.art146, civil.art147, civil.art148, civil.art149, civil.art150, civil.art151, civil.art152, civil.art153, civil.art154, civil.art155, civil.art156, civil.art157, civil.art158, civil.art159, civil.art160, civil.art161, civil.art162, civil.art163, civil.art164, civil.art165, civil.art166, civil.art167, civil.art168, civil.art169, civil.art170, civil.art171, civil.art172, civil.art173, civil.art174, civil.art175, civil.art176, civil.art177, civil.art178, civil.art179, civil.art180, civil.art181, civil.art182, civil.art183, civil.art184, civil.art185, civil.art186, civil.art187, civil.art188, civil.art189, civil.art190, civil.art191, civil.art192, civil.art193, civil.art194, civil.art195, civil.art196, civil.art197, civil.art198, civil.art199, civil.art200, civil.art201, civil.art202, civil.art203, civil.art204, civil.art205, civil.art206, civil.art207, civil.art208, civil.art209, civil.art210, civil.art211, civil.art212, civil.art213, civil.art214, civil.art215, civil.art216, civil.art217, civil.art218, civil.art219, civil.art220, civil.art221, civil.art222, civil.art223, civil.art224, civil.art225, civil.art226, civil.art227, civil.art228, civil.art229, civil.art230, civil.art231, civil.art232, civil.art233, civil.art234, civil.art235, civil.art236, civil.art237, civil.art238, civil.art239, civil.art240, civil.art241, civil.art242, civil.art243, civil.art244, civil.art245, civil.art246, civil.art247, civil.art248, civil.art249, civil.art250, civil.art251, civil.art252, civil.art253, civil.art254, civil.art255, civil.art256, civil.art257, civil.art258, civil.art259, civil.art260, civil.art261, civil.art262, civil.art263, civil.art264, civil.art265, civil.art266, civil.art267, civil.art268, civil.art269, civil.art270, civil.art271, civil.art272, civil.art273, civil.art274, civil.art275, civil.art276, civil.art277, civil.art278, civil.art279, civil.art280, civil.art281, civil.art282, civil.art283, civil.art284, civil.art285, civil.art286, civil.art287, civil.art288, civil.art289, civil.art290, civil.art291, civil.art292, civil.art293, civil.art294, civil.art295, civil.art296, civil.art297, civil.art298, civil.art299, civil.art300, civil.art301, civil.art302, civil.art303, civil.art304, civil.art305, civil.art306, civil.art307, civil.art308, civil.art309, civil.art310, civil.art311, civil.art312, civil.art313, civil.art314, civil.art315, civil.art316, civil.art317, civil.art318, civil.art319, civil.art320, civil.art321, civil.art322, civil.art323, civil.art324, civil.art325, civil.art326, civil.art327, civil.art328, civil.art329, civil.art330, civil.art331, civil.art332, civil.art333, civil.art334, civil.art335, civil.art336, civil.art337, civil.art338, civil.art339, civil.art340, civil.art341, civil.art342, civil.art343, civil.art344, civil.art345, civil.art346, civil.art347, civil.art348, civil.art349, civil.art350, civil.art351, civil.art352, civil.art353, civil.art354, civil.art355, civil.art356, civil.art357, civil.art358, civil.art359, civil.art360, civil.art361, civil.art362, civil.art363, civil.art364, civil.art365, civil.art366, civil.art367, civil.art368, civil.art369, civil.art370, civil.art371, civil.art372, civil.art373, civil.art374, civil.art375, civil.art376, civil.art377, civil.art378, civil.art379, civil.art380, civil.art381, civil.art382, civil.art383, civil.art384, civil.art385, civil.art386, civil.art387, civil.art388, civil.art389, civil.art390, civil.art391, civil.art392, civil.art393, civil.art394, civil.art395, civil.art396, civil.art397, civil.art398, civil.art399, civil.art400, civil.art401, civil.art402, civil.art403, civil.art404, civil.art405, civil.art406, civil.art407, civil.art408, civil.art409, civil.art410, civil.art411, civil.art412, civil.art413, civil.art414, civil.art415, civil.art416, civil.art417, civil.art418, civil.art419, civil.art420, civil.art421, civil.art422, civil.art423, civil.art424, civil.art425, civil.art426, civil.art427]

/-- The references of `group0`. -/
def refs0 : List (String × List (Nat × Bool)) :=
  [("47", [(44, false)]), ("222", [(2035, false)]), ("223", [(232, false), (243, false)]), ("229", [(226, false)]), ("239", [(232, false)]), ("241", [(226, false)]), ("244", [(226, false), (228, true), (235, false), (238, true)]), ("245", [(243, false)]), ("245", [(243, false)]), ("246", [(231, false)]), ("247", [(243, false)]), ("247", [(231, false)]), ("249", [(231, false)]), ("249", [(231, false)]), ("250", [(231, false)]), ("251", [(243, false)]), ("251", [(231, false)]), ("251", [(247, false), (248, false), (249, false)]), ("305", [(294, false)]), ("308", [(294, false), (305, false)]), ("368", [(287, false)]), ("373", [(370, false)]), ("387", [(383, false)])]

theorem refs0_ok : group0.flatMap refsTagged = refs0 := by decide +kernel

/-- Arts. 428 to 579. -/
def group1 : List Article := [civil.art428, civil.art429, civil.art430, civil.art431, civil.art432, civil.art433, civil.art434, civil.art435, civil.art436, civil.art437, civil.art438, civil.art439, civil.art440, civil.art441, civil.art442, civil.art443, civil.art444, civil.art445, civil.art446, civil.art447, civil.art448, civil.art449, civil.art450, civil.art451, civil.art452, civil.art453, civil.art454, civil.art455, civil.art456, civil.art457, civil.art458, civil.art459, civil.art460, civil.art461, civil.art462, civil.art463, civil.art464, civil.art465, civil.art466, civil.art467, civil.art468, civil.art469, civil.art470, civil.art471, civil.art472, civil.art473, civil.art474, civil.art475, civil.art476, civil.art477, civil.art478, civil.art479, civil.art480, civil.art481, civil.art482, civil.art483, civil.art484, civil.art485, civil.art486, civil.art487, civil.art488, civil.art489, civil.art490, civil.art491, civil.art492, civil.art493, civil.art494, civil.art495, civil.art496, civil.art497, civil.art498, civil.art499, civil.art500, civil.art501, civil.art502, civil.art503, civil.art504, civil.art505, civil.art506, civil.art507, civil.art508, civil.art509, civil.art510, civil.art511, civil.art512, civil.art513, civil.art514, civil.art515, civil.art516, civil.art517, civil.art518, civil.art519, civil.art520, civil.art521, civil.art522, civil.art523, civil.art524, civil.art525, civil.art526, civil.art527, civil.art528, civil.art529, civil.art530, civil.art531, civil.art532, civil.art533, civil.art534, civil.art535, civil.art536, civil.art537, civil.art538, civil.art539, civil.art540, civil.art541, civil.art542, civil.art543, civil.art544, civil.art545, civil.art546, civil.art547, civil.art548, civil.art549, civil.art550, civil.art551, civil.art552, civil.art553, civil.art554, civil.art555, civil.art556, civil.art557, civil.art558, civil.art559, civil.art560, civil.art561, civil.art562, civil.art563, civil.art564, civil.art565, civil.art566, civil.art567, civil.art568, civil.art569, civil.art570, civil.art571, civil.art572, civil.art573, civil.art574, civil.art575, civil.art576, civil.art577, civil.art578, civil.art579]

/-- The references of `group1`. -/
def refs1 : List (String × List (Nat × Bool)) :=
  [("448", [(546, false), (548, false)]), ("454", [(447, false)]), ("455", [(450, false)]), ("456", [(2176, false)]), ("489", [(492, false)]), ("495", [(498, false)]), ("549", [(546, false)]), ("549", [(443, false)]), ("555", [(537, false)])]

theorem refs1_ok : group1.flatMap refsTagged = refs1 := by decide +kernel

/-- Arts. 580 to 718. -/
def group2 : List Article := [civil.art580, civil.art581, civil.art582, civil.art583, civil.art584, civil.art585, civil.art586, civil.art587, civil.art588, civil.art589, civil.art590, civil.art591, civil.art592, civil.art593, civil.art594, civil.art595, civil.art596, civil.art597, civil.art598, civil.art599, civil.art600, civil.art601, civil.art602, civil.art603, civil.art604, civil.art605, civil.art606, civil.art607, civil.art608, civil.art609, civil.art610, civil.art611, civil.art612, civil.art613, civil.art614, civil.art615, civil.art616, civil.art617, civil.art618, civil.art619, civil.art620, civil.art621, civil.art622, civil.art623, civil.art624, civil.art625, civil.art626, civil.art627, civil.art628, civil.art629, civil.art630, civil.art631, civil.art632, civil.art633, civil.art634, civil.art635, civil.art636, civil.art637, civil.art638, civil.art639, civil.art640, civil.art641, civil.art642, civil.art643, civil.art644, civil.art645, civil.art646, civil.art647, civil.art648, civil.art649, civil.art650, civil.art651, civil.art652, civil.art653, civil.art654, civil.art655, civil.art656, civil.art657, civil.art658, civil.art659, civil.art660, civil.art661, civil.art662, civil.art663, civil.art664, civil.art665, civil.art666, civil.art667, civil.art668, civil.art669, civil.art670, civil.art671, civil.art672, civil.art673, civil.art674, civil.art675, civil.art676, civil.art677, civil.art678, civil.art679, civil.art680, civil.art681, civil.art682, civil.art683, civil.art684, civil.art685, civil.art686, civil.art687, civil.art688, civil.art689, civil.art690, civil.art691, civil.art692, civil.art693, civil.art694, civil.art695, civil.art696, civil.art697, civil.art698, civil.art699, civil.art700, civil.art701, civil.art702, civil.art703, civil.art704, civil.art705, civil.art706, civil.art707, civil.art708, civil.art709, civil.art710, civil.art711, civil.art712, civil.art713, civil.art714, civil.art715, civil.art716, civil.art717, civil.art718]

/-- The references of `group2`. -/
def refs2 : List (String × List (Nat × Bool)) :=
  [("598", [(758, false), (759, false)]), ("657", [(640, false), (641, false)]), ("669", [(670, false)]), ("672", [(670, false)]), ("673", [(671, false)]), ("673", [(670, false)]), ("718", [(438, false)])]

theorem refs2_ok : group2.flatMap refsTagged = refs2 := by decide +kernel

/-- Arts. 719 to 884. -/
def group3 : List Article := [civil.art719, civil.art720, civil.art721, civil.art722, civil.art723, civil.art724, civil.art725, civil.art726, civil.art727, civil.art728, civil.art729, civil.art730, civil.art731, civil.art732, civil.art733, civil.art734, civil.art735, civil.art736, civil.art737, civil.art738, civil.art739, civil.art740, civil.art741, civil.art742, civil.art743, civil.art744, civil.art745, civil.art746, civil.art747, civil.art748, civil.art749, civil.art750, civil.art751, civil.art752, civil.art753, civil.art754, civil.art755, civil.art756, civil.art757, civil.art758, civil.art759, civil.art760, civil.art761, civil.art762, civil.art763, civil.art764, civil.art765, civil.art766, civil.art767, civil.art768, civil.art769, civil.art770, civil.art771, civil.art772, civil.art773, civil.art774, civil.art775, civil.art776, civil.art777, civil.art778, civil.art779, civil.art780, civil.art781, civil.art782, civil.art783, civil.art784, civil.art785, civil.art786, civil.art787, civil.art788, civil.art789, civil.art790, civil.art791, civil.art792, civil.art793, civil.art794, civil.art795, civil.art796, civil.art797, civil.art798, civil.art799, civil.art800, civil.art801, civil.art802, civil.art803, civil.art804, civil.art805, civil.art806, civil.art807, civil.art808, civil.art809, civil.art810, civil.art811, civil.art812, civil.art813, civil.art814, civil.art815, civil.art816, civil.art817, civil.art818, civil.art819, civil.art820, civil.art821, civil.art822, civil.art823, civil.art824, civil.art825, civil.art826, civil.art827, civil.art828, civil.art829, civil.art830, civil.art831, civil.art832, civil.art833, civil.art834, civil.art835, civil.art836, civil.art837, civil.art838, civil.art839, civil.art840, civil.art841, civil.art842, civil.art843, civil.art844, civil.art845, civil.art846, civil.art847, civil.art848, civil.art849, civil.art850, civil.art851, civil.art852, civil.art853, civil.art854, civil.art855, civil.art856, civil.art857, civil.art858, civil.art859, civil.art860, civil.art861, civil.art862, civil.art863, civil.art864, civil.art865, civil.art866, civil.art867, civil.art868, civil.art869, civil.art870, civil.art871, civil.art872, civil.art873, civil.art874, civil.art875, civil.art876, civil.art877, civil.art878, civil.art879, civil.art880, civil.art881, civil.art882, civil.art883, civil.art884]

/-- The references of `group3`. -/
def refs3 : List (String × List (Nat × Bool)) :=
  [("747", [(749, false)]), ("752", [(750, false)]), ("763", [(760, false)]), ("768", [(760, false)]), ("771", [(752, false)]), ("771", [(911, false), (912, false)]), ("809", [(805, false)]), ("820", [(805, false)]), ("867", [(863, false)]), ("867", [(863, false)]), ("869", [(863, false)])]

theorem refs3_ok : group3.flatMap refsTagged = refs3 := by decide +kernel

/-- Arts. 885 to 1028. -/
def group4 : List Article := [civil.art885, civil.art886, civil.art887, civil.art888, civil.art889, civil.art890, civil.art891, civil.art892, civil.art893, civil.art894, civil.art895, civil.art896, civil.art897, civil.art898, civil.art899, civil.art900, civil.art901, civil.art902, civil.art903, civil.art904, civil.art905, civil.art906, civil.art907, civil.art908, civil.art909, civil.art910, civil.art911, civil.art912, civil.art913, civil.art914, civil.art915, civil.art916, civil.art917, civil.art918, civil.art919, civil.art920, civil.art921, civil.art922, civil.art923, civil.art924, civil.art925, civil.art926, civil.art927, civil.art928, civil.art929, civil.art930, civil.art931, civil.art932, civil.art933, civil.art934, civil.art935, civil.art936, civil.art937, civil.art938, civil.art939, civil.art940, civil.art941, civil.art942, civil.art943, civil.art944, civil.art945, civil.art946, civil.art947, civil.art948, civil.art949, civil.art950, civil.art951, civil.art952, civil.art953, civil.art954, civil.art955, civil.art956, civil.art957, civil.art958, civil.art959, civil.art960, civil.art961, civil.art962, civil.art963, civil.art964, civil.art965, civil.art966, civil.art967, civil.art968, civil.art969, civil.art970, civil.art971, civil.art972, civil.art973, civil.art974, civil.art975, civil.art976, civil.art977, civil.art978, civil.art979, civil.art980, civil.art981, civil.art982, civil.art983, civil.art984, civil.art985, civil.art986, civil.art987, civil.art988, civil.art989, civil.art990, civil.art991, civil.art992, civil.art993, civil.art994, civil.art995, civil.art996, civil.art997, civil.art998, civil.art999, civil.art1000, civil.art1001, civil.art1002, civil.art1003, civil.art1004, civil.art1005, civil.art1006, civil.art1007, civil.art1008, civil.art1009, civil.art1010, civil.art1011, civil.art1012, civil.art1013, civil.art1014, civil.art1015, civil.art1016, civil.art1017, civil.art1018, civil.art1019, civil.art1020, civil.art1021, civil.art1022, civil.art1023, civil.art1024, civil.art1025, civil.art1026, civil.art1027, civil.art1028]

/-- The references of `group4`. -/
def refs4 : List (String × List (Nat × Bool)) :=
  [("887", [(287, false)]), ("957", [(928, false)]), ("962", [(1006, false)]), ("962", [(987, false)]), ("983", [(895, false)]), ("995", [(1001, false)]), ("1025", [(41, false)]), ("1028", [(739, false)])]

theorem refs4_ok : group4.flatMap refsTagged = refs4 := by decide +kernel

/-- Arts. 1029 to 1192. -/
def group5 : List Article := [civil.art1029, civil.art1030, civil.art1031, civil.art1032, civil.art1033, civil.art1034, civil.art1035, civil.art1036, civil.art1037, civil.art1038, civil.art1039, civil.art1040, civil.art1041, civil.art1042, civil.art1043, civil.art1044, civil.art1045, civil.art1046, civil.art1047, civil.art1048, civil.art1049, civil.art1050, civil.art1051, civil.art1052, civil.art1053, civil.art1054, civil.art1055, civil.art1056, civil.art1057, civil.art1058, civil.art1059, civil.art1060, civil.art1061, civil.art1062, civil.art1063, civil.art1064, civil.art1065, civil.art1066, civil.art1067, civil.art1068, civil.art1069, civil.art1070, civil.art1071, civil.art1072, civil.art1073, civil.art1074, civil.art1075, civil.art1076, civil.art1077, civil.art1078, civil.art1079, civil.art1080, civil.art1081, civil.art1082, civil.art1083, civil.art1084, civil.art1085, civil.art1086, civil.art1087, civil.art1088, civil.art1089, civil.art1090, civil.art1091, civil.art1092, civil.art1093, civil.art1094, civil.art1095, civil.art1096, civil.art1097, civil.art1098, civil.art1099, civil.art1100, civil.art1101, civil.art1102, civil.art1103, civil.art1104, civil.art1105, civil.art1106, civil.art1107, civil.art1108, civil.art1109, civil.art1110, civil.art1111, civil.art1112, civil.art1113, civil.art1114, civil.art1115, civil.art1116, civil.art1117, civil.art1118, civil.art1119, civil.art1120, civil.art1121, civil.art1122, civil.art1123, civil.art1124, civil.art1125, civil.art1126, civil.art1127, civil.art1128, civil.art1129, civil.art1130, civil.art1131, civil.art1132, civil.art1133, civil.art1134, civil.art1135, civil.art1136, civil.art1137, civil.art1138, civil.art1139, civil.art1140, civil.art1141, civil.art1142, civil.art1143, civil.art1144, civil.art1145, civil.art1146, civil.art1147, civil.art1148, civil.art1149, civil.art1150, civil.art1151, civil.art1152, civil.art1153, civil.art1154, civil.art1155, civil.art1156, civil.art1157, civil.art1158, civil.art1159, civil.art1160, civil.art1161, civil.art1162, civil.art1163, civil.art1164, civil.art1165, civil.art1166, civil.art1167, civil.art1168, civil.art1169, civil.art1170, civil.art1171, civil.art1172, civil.art1173, civil.art1174, civil.art1175, civil.art1176, civil.art1177, civil.art1178, civil.art1179, civil.art1180, civil.art1181, civil.art1182, civil.art1183, civil.art1184, civil.art1185, civil.art1186, civil.art1187, civil.art1188, civil.art1189, civil.art1190, civil.art1191, civil.art1192]

/-- The references of `group5`. -/
def refs5 : List (String × List (Nat × Bool)) :=
  [("1029", [(1013, false)]), ("1034", [(1032, false)]), ("1044", [(1030, false)]), ("1059", [(2239, false), (2251, true)]), ("1059", [(2244, false)]), ("1083", [(494, false)]), ("1128", [(526, false), (527, false), (528, false), (529, false)]), ("1132", [(559, false), (1505, false)]), ("1140", [(1132, false)]), ("1140", [(559, false), (1505, false), (1133, false)]), ("1143", [(649, false)]), ("1148", [(1140, false), (1142, true), (1144, false), (1147, true)]), ("1161", [(2177, false)]), ("1165", [(1170, false)]), ("1173", [(1171, false), (2201, false)]), ("1180", [(1197, false)]), ("1190", [(1187, false)]), ("1191", [(1385, false), (1388, false)])]

theorem refs5_ok : group5.flatMap refsTagged = refs5 := by decide +kernel

/-- Arts. 1193 to 1365. -/
def group6 : List Article := [civil.art1193, civil.art1194, civil.art1195, civil.art1196, civil.art1197, civil.art1198, civil.art1199, civil.art1200, civil.art1201, civil.art1202, civil.art1203, civil.art1204, civil.art1205, civil.art1206, civil.art1207, civil.art1208, civil.art1209, civil.art1210, civil.art1211, civil.art1212, civil.art1213, civil.art1214, civil.art1215, civil.art1216, civil.art1217, civil.art1218, civil.art1219, civil.art1220, civil.art1221, civil.art1222, civil.art1223, civil.art1224, civil.art1225, civil.art1226, civil.art1227, civil.art1228, civil.art1229, civil.art1230, civil.art1231, civil.art1232, civil.art1233, civil.art1234, civil.art1235, civil.art1236, civil.art1237, civil.art1238, civil.art1239, civil.art1240, civil.art1241, civil.art1242, civil.art1243, civil.art1244, civil.art1245, civil.art1246, civil.art1247, civil.art1248, civil.art1249, civil.art1250, civil.art1251, civil.art1252, civil.art1253, civil.art1254, civil.art1255, civil.art1256, civil.art1257, civil.art1258, civil.art1259, civil.art1260, civil.art1261, civil.art1262, civil.art1263, civil.art1264, civil.art1265, civil.art1266, civil.art1267, civil.art1268, civil.art1269, civil.art1270, civil.art1271, civil.art1272, civil.art1273, civil.art1274, civil.art1275, civil.art1276, civil.art1277, civil.art1278, civil.art1279, civil.art1280, civil.art1281, civil.art1282, civil.art1283, civil.art1284, civil.art1285, civil.art1286, civil.art1287, civil.art1288, civil.art1289, civil.art1290, civil.art1291, civil.art1292, civil.art1293, civil.art1294, civil.art1295, civil.art1296, civil.art1297, civil.art1298, civil.art1299, civil.art1300, civil.art1301, civil.art1302, civil.art1303, civil.art1304, civil.art1305, civil.art1306, civil.art1307, civil.art1308, civil.art1309, civil.art1310, civil.art1311, civil.art1312, civil.art1313, civil.art1314, civil.art1315, civil.art1316, civil.art1317, civil.art1318, civil.art1319, civil.art1320, civil.art1321, civil.art1322, civil.art1323, civil.art1324, civil.art1325, civil.art1326, civil.art1327, civil.art1328, civil.art1329, civil.art1330, civil.art1331, civil.art1332, civil.art1333, civil.art1334, civil.art1335, civil.art1336, civil.art1337, civil.art1338, civil.art1339, civil.art1340, civil.art1341, civil.art1342, civil.art1343, civil.art1344, civil.art1345, civil.art1346, civil.art1347, civil.art1348, civil.art1349, civil.art1350, civil.art1351, civil.art1352, civil.art1353, civil.art1354, civil.art1355, civil.art1356, civil.art1357, civil.art1358, civil.art1359, civil.art1360, civil.art1361, civil.art1362, civil.art1363, civil.art1364, civil.art1365]

/-- The references of `group6`. -/
def refs6 : List (String × List (Nat × Bool)) :=
  [("1194", [(1189, false)]), ("1215", [(1219, false)]), ("1239", [(1427, false)]), ("1265", [(1165, false)]), ("1287", [(301, false)]), ("1290", [(1279, false)]), ("1293", [(1236, false), (1237, false)]), ("1329", [(1327, false)]), ("1358", [(1403, false), (1405, false)])]

theorem refs6_ok : group6.flatMap refsTagged = refs6 := by decide +kernel

/-- Arts. 1366 to 1509. -/
def group7 : List Article := [civil.art1366, civil.art1367, civil.art1368, civil.art1369, civil.art1370, civil.art1371, civil.art1372, civil.art1373, civil.art1374, civil.art1375, civil.art1376, civil.art1377, civil.art1378, civil.art1379, civil.art1380, civil.art1381, civil.art1382, civil.art1383, civil.art1384, civil.art1385, civil.art1386, civil.art1387, civil.art1388, civil.art1389, civil.art1390, civil.art1391, civil.art1392, civil.art1393, civil.art1394, civil.art1395, civil.art1396, civil.art1397, civil.art1398, civil.art1399, civil.art1400, civil.art1401, civil.art1402, civil.art1403, civil.art1404, civil.art1405, civil.art1406, civil.art1407, civil.art1408, civil.art1409, civil.art1410, civil.art1411, civil.art1412, civil.art1413, civil.art1414, civil.art1415, civil.art1416, civil.art1417, civil.art1418, civil.art1419, civil.art1420, civil.art1421, civil.art1422, civil.art1423, civil.art1424, civil.art1425, civil.art1426, civil.art1427, civil.art1428, civil.art1429, civil.art1430, civil.art1431, civil.art1432, civil.art1433, civil.art1434, civil.art1435, civil.art1436, civil.art1437, civil.art1438, civil.art1439, civil.art1440, civil.art1441, civil.art1442, civil.art1443, civil.art1444, civil.art1445, civil.art1446, civil.art1447, civil.art1448, civil.art1449, civil.art1450, civil.art1451, civil.art1452, civil.art1453, civil.art1454, civil.art1455, civil.art1456, civil.art1457, civil.art1458, civil.art1459, civil.art1460, civil.art1461, civil.art1462, civil.art1463, civil.art1464, civil.art1465, civil.art1466, civil.art1467, civil.art1468, civil.art1469, civil.art1470, civil.art1471, civil.art1472, civil.art1473, civil.art1474, civil.art1475, civil.art1476, civil.art1477, civil.art1478, civil.art1479, civil.art1480, civil.art1481, civil.art1482, civil.art1483, civil.art1484, civil.art1485, civil.art1486, civil.art1487, civil.art1488, civil.art1489, civil.art1490, civil.art1491, civil.art1492, civil.art1493, civil.art1494, civil.art1495, civil.art1496, civil.art1497, civil.art1498, civil.art1499, civil.art1500, civil.art1501, civil.art1502, civil.art1503, civil.art1504, civil.art1505, civil.art1506, civil.art1507, civil.art1508, civil.art1509]

/-- The references of `group7`. -/
def refs7 : List (String × List (Nat × Bool)) :=
  [("1386", [(1381, false)]), ("1404", [(1317, false)]), ("1405", [(1403, false)]), ("1406", [(1357, false)]), ("1447", [(1442, false)]), ("1480", [(1163, false), (1165, true), (1262, false)]), ("1489", [(290, false)]), ("1490", [(191, false)]), ("1496", [(1497, false), (1501, true)]), ("1501", [(1498, false)])]

theorem refs7_ok : group7.flatMap refsTagged = refs7 := by decide +kernel

/-- Arts. 1510 to 1598. -/
def group8 : List Article := [civil.art1510, civil.art1511, civil.art1512, civil.art1513, civil.art1514, civil.art1515, civil.art1516, civil.art1517, civil.art1518, civil.art1519, civil.art1520, civil.art1521, civil.art1522, civil.art1523, civil.art1524, civil.art1525, civil.art1526, civil.art1527, civil.art1528, civil.art1529, civil.art1530, civil.art1531, civil.art1532, civil.art1533, civil.art1534, civil.art1535, civil.art1536, civil.art1537, civil.art1538, civil.art1539, civil.art1540, civil.art1541, civil.art1542, civil.art1543, civil.art1544, civil.art1545, civil.art1546, civil.art1547, civil.art1548, civil.art1549, civil.art1550, civil.art1551, civil.art1552, civil.art1553, civil.art1554, civil.art1555, civil.art1556, civil.art1557, civil.art1558, civil.art1559, civil.art1560, civil.art1561, civil.art1562, civil.art1563, civil.art1564, civil.art1565, civil.art1566, civil.art1567, civil.art1568, civil.art1569, civil.art1570, civil.art1571, civil.art1572, civil.art1573, civil.art1574, civil.art1575, civil.art1576, civil.art1577, civil.art1578, civil.art1579, civil.art1580, civil.art1581, civil.art1582, civil.art1583, civil.art1584, civil.art1585, civil.art1586, civil.art1587, civil.art1588, civil.art1589, civil.art1590, civil.art1591, civil.art1592, civil.art1593, civil.art1594, civil.art1595, civil.art1596, civil.art1597, civil.art1598]

/-- The references of `group8`. -/
def refs8 : List (String × List (Nat × Bool)) :=
  [("1523", [(1503, false)]), ("1525", [(1525, false), (1535, true)]), ("1536", [(1198, false)]), ("1538", [(1189, false)]), ("1543", [(1539, false), (1542, false)]), ("1567", [(1561, false), (1562, false), (1564, false), (1565, false), (1566, false)]), ("1580", [(1567, false)]), ("1588", [(1523, false)]), ("1591", [(1191, false)]), ("1595", [(1596, false)])]

theorem refs8_ok : group8.flatMap refsTagged = refs8 := by decide +kernel

/-- Arts. 1599 to 1737. -/
def group9 : List Article := [civil.art1599, civil.art1600, civil.art1601, civil.art1602, civil.art1603, civil.art1604, civil.art1605, civil.art1606, civil.art1607, civil.art1608, civil.art1609, civil.art1610, civil.art1611, civil.art1612, civil.art1613, civil.art1614, civil.art1615, civil.art1616, civil.art1617, civil.art1618, civil.art1619, civil.art1620, civil.art1621, civil.art1622, civil.art1623, civil.art1624, civil.art1625, civil.art1626, civil.art1627, civil.art1628, civil.art1629, civil.art1630, civil.art1631, civil.art1632, civil.art1633, civil.art1634, civil.art1635, civil.art1636, civil.art1637, civil.art1638, civil.art1639, civil.art1640, civil.art1641, civil.art1642, civil.art1643, civil.art1644, civil.art1645, civil.art1646, civil.art1647, civil.art1648, civil.art1649, civil.art1650, civil.art1651, civil.art1652, civil.art1653, civil.art1654, civil.art1655, civil.art1656, civil.art1657, civil.art1658, civil.art1659, civil.art1660, civil.art1661, civil.art1662, civil.art1663, civil.art1664, civil.art1665, civil.art1666, civil.art1667, civil.art1668, civil.art1669, civil.art1670, civil.art1671, civil.art1672, civil.art1673, civil.art1674, civil.art1675, civil.art1676, civil.art1677, civil.art1678, civil.art1679, civil.art1680, civil.art1681, civil.art1682, civil.art1683, civil.art1684, civil.art1685, civil.art1686, civil.art1687, civil.art1688, civil.art1689, civil.art1690, civil.art1691, civil.art1692, civil.art1693, civil.art1694, civil.art1695, civil.art1696, civil.art1697, civil.art1698, civil.art1699, civil.art1700, civil.art1701, civil.art1702, civil.art1703, civil.art1704, civil.art1705, civil.art1706, civil.art1707, civil.art1708, civil.art1709, civil.art1710, civil.art1711, civil.art1712, civil.art1713, civil.art1714, civil.art1715, civil.art1716, civil.art1717, civil.art1718, civil.art1719, civil.art1720, civil.art1721, civil.art1722, civil.art1723, civil.art1724, civil.art1725, civil.art1726, civil.art1727, civil.art1728, civil.art1729, civil.art1730, civil.art1731, civil.art1732, civil.art1733, civil.art1734, civil.art1735, civil.art1736, civil.art1737]

/-- The references of `group9`. -/
def refs9 : List (String × List (Nat × Bool)) :=
  [("1599", [(1191, false)]), ("1599", [(1526, false)]), ("1601", [(1616, false)]), ("1604", [(1602, false)]), ("1605", [(1602, false), (1604, false)]), ("1606", [(1601, false)]), ("1607", [(1616, false)]), ("1611", [(498, false)]), ("1624", [(1475, false)]), ("1628", [(1616, false)]), ("1646", [(1490, false), (1491, false)]), ("1659", [(1654, false), (1657, false)]), ("1663", [(1654, false)]), ("1670", [(1682, false), (1687, false)]), ("1673", [(1682, false), (1687, false)]), ("1673", [(1657, false)]), ("1674", [(539, false)]), ("1675", [(1673, false)]), ("1675", [(1682, false), (1687, false)]), ("1679", [(1251, false)]), ("1733", [(1734, false), (1735, false), (1745, false)]), ("1733", [(1755, false), (1756, false)]), ("1735", [(1733, false)]), ("1736", [(1738, false)])]

theorem refs9_ok : group9.flatMap refsTagged = refs9 := by decide +kernel

/-- Arts. 1738 to 1838. -/
def group10 : List Article := [civil.art1738, civil.art1739, civil.art1740, civil.art1741, civil.art1742, civil.art1743, civil.art1744, civil.art1745, civil.art1746, civil.art1747, civil.art1748, civil.art1749, civil.art1750, civil.art1751, civil.art1752, civil.art1753, civil.art1754, civil.art1755, civil.art1756, civil.art1757, civil.art1758, civil.art1759, civil.art1760, civil.art1761, civil.art1762, civil.art1763, civil.art1764, civil.art1765, civil.art1766, civil.art1767, civil.art1768, civil.art1769, civil.art1770, civil.art1771, civil.art1772, civil.art1773, civil.art1774, civil.art1775, civil.art1776, civil.art1777, civil.art1778, civil.art1779, civil.art1780, civil.art1781, civil.art1782, civil.art1783, civil.art1784, civil.art1785, civil.art1786, civil.art1787, civil.art1788, civil.art1789, civil.art1790, civil.art1791, civil.art1792, civil.art1793, civil.art1794, civil.art1795, civil.art1796, civil.art1797, civil.art1798, civil.art1799, civil.art1800, civil.art1801, civil.art1802, civil.art1803, civil.art1804, civil.art1805, civil.art1806, civil.art1807, civil.art1808, civil.art1809, civil.art1810, civil.art1811, civil.art1812, civil.art1813, civil.art1814, civil.art1815, civil.art1816, civil.art1817, civil.art1818, civil.art1819, civil.art1820, civil.art1821, civil.art1822, civil.art1823, civil.art1824, civil.art1825, civil.art1826, civil.art1827, civil.art1828, civil.art1829, civil.art1830, civil.art1831, civil.art1832, civil.art1833, civil.art1834, civil.art1835, civil.art1836, civil.art1837, civil.art1838]

/-- The references of `group10`. -/
def refs10 : List (String × List (Nat × Bool)) :=
  [("1739", [(1734, false)]), ("1754", [(1733, false), (1753, true)]), ("1754", [(1998, false), (2000, false), (2003, true)]), ("1756", [(1733, false), (1755, false)]), ("1757", [(1733, false), (1755, false)]), ("1764", [(2206, false)]), ("1768", [(1772, false)]), ("1769", [(1825, false)]), ("1792", [(1252, false)]), ("1803", [(1801, false)]), ("1809", [(1807, false)]), ("1811", [(291, false)]), ("1814", [(1827, false)]), ("1819", [(1818, false)]), ("1819", [(1818, false)]), ("1819", [(1818, false)]), ("1819", [(1818, false)]), ("1824", [(1822, false), (1823, false)]), ("1831", [(1813, false), (1814, false)]), ("1832", [(1833, false)]), ("1832", [(1834, false)]), ("1834", [(1825, false)]), ("1837", [(1835, false)])]

theorem refs10_ok : group10.flatMap refsTagged = refs10 := by decide +kernel

/-- Arts. 1839 to 1946. -/
def group11 : List Article := [civil.art1839, civil.art1840, civil.art1841, civil.art1842, civil.art1843, civil.art1844, civil.art1845, civil.art1846, civil.art1847, civil.art1848, civil.art1849, civil.art1850, civil.art1851, civil.art1852, civil.art1853, civil.art1854, civil.art1855, civil.art1856, civil.art1857, civil.art1858, civil.art1859, civil.art1860, civil.art1861, civil.art1862, civil.art1863, civil.art1864, civil.art1865, civil.art1866, civil.art1867, civil.art1868, civil.art1869, civil.art1870, civil.art1871, civil.art1872, civil.art1873, civil.art1874, civil.art1875, civil.art1876, civil.art1877, civil.art1878, civil.art1879, civil.art1880, civil.art1881, civil.art1882, civil.art1883, civil.art1884, civil.art1885, civil.art1886, civil.art1887, civil.art1888, civil.art1889, civil.art1890, civil.art1891, civil.art1892, civil.art1893, civil.art1894, civil.art1895, civil.art1896, civil.art1897, civil.art1898, civil.art1899, civil.art1900, civil.art1901, civil.art1902, civil.art1903, civil.art1904, civil.art1905, civil.art1906, civil.art1907, civil.art1908, civil.art1909, civil.art1910, civil.art1911, civil.art1912, civil.art1913, civil.art1914, civil.art1915, civil.art1916, civil.art1917, civil.art1918, civil.art1919, civil.art1920, civil.art1921, civil.art1922, civil.art1923, civil.art1924, civil.art1925, civil.art1926, civil.art1927, civil.art1928, civil.art1929, civil.art1930, civil.art1931, civil.art1932, civil.art1933, civil.art1934, civil.art1935, civil.art1936, civil.art1937, civil.art1938, civil.art1939, civil.art1940, civil.art1941, civil.art1942, civil.art1943, civil.art1944, civil.art1945, civil.art1946]

/-- The references of `group11`. -/
def refs11 : List (String × List (Nat × Bool)) :=
  [("1839", [(1797, false)]), ("1840", [(1837, false)]), ("1841", [(1837, false)]), ("1841", [(1840, false)]), ("1847", [(1865, false)]), ("1849", [(1865, false)]), ("1851", [(1856, false), (1857, false)]), ("1852", [(1848, false)]), ("1853", [(1844, false)]), ("1859", [(1865, false)]), ("1859", [(1847, false), (1858, false)]), ("1864", [(1860, false)]), ("1865", [(1844, false)]), ("1867", [(1844, false)]), ("1916", [(1544, false)]), ("1944", [(1951, false)])]

theorem refs11_ok : group11.flatMap refsTagged = refs11 := by decide +kernel

/-- Arts. 1947 to 2150. -/
def group12 : List Article := [civil.art1947, civil.art1948, civil.art1949, civil.art1950, civil.art1951, civil.art1952, civil.art1953, civil.art1954, civil.art1955, civil.art1956, civil.art1957, civil.art1958, civil.art1959, civil.art1960, civil.art1961, civil.art1962, civil.art1963, civil.art1964, civil.art1965, civil.art1966, civil.art1967, civil.art1968, civil.art1969, civil.art1970, civil.art1971, civil.art1972, civil.art1973, civil.art1974, civil.art1975, civil.art1976, civil.art1977, civil.art1978, civil.art1979, civil.art1980, civil.art1981, civil.art1982, civil.art1983, civil.art1984, civil.art1985, civil.art1986, civil.art1987, civil.art1988, civil.art1989, civil.art1990, civil.art1991, civil.art1992, civil.art1993, civil.art1994, civil.art1995, civil.art1996, civil.art1997, civil.art1998, civil.art1999, civil.art2000, civil.art2001, civil.art2002, civil.art2003, civil.art2004, civil.art2005, civil.art2006, civil.art2007, civil.art2008, civil.art2009, civil.art2010, civil.art2011, civil.art2012, civil.art2013, civil.art2014, civil.art2015, civil.art2016, civil.art2017, civil.art2018, civil.art2019, civil.art2020, civil.art2021, civil.art2022, civil.art2023, civil.art2024, civil.art2025, civil.art2026, civil.art2027, civil.art2028, civil.art2029, civil.art2030, civil.art2031, civil.art2032, civil.art2033, civil.art2034, civil.art2035, civil.art2036, civil.art2037, civil.art2038, civil.art2039, civil.art2040, civil.art2041, civil.art2042, civil.art2043, civil.art2044, civil.art2045, civil.art2046, civil.art2047, civil.art2048, civil.art2049, civil.art2050, civil.art2051, civil.art2052, civil.art2053, civil.art2054, civil.art2055, civil.art2056, civil.art2057, civil.art2058, civil.art2059, civil.art2060, civil.art2061, civil.art2062, civil.art2063, civil.art2064, civil.art2065, civil.art2066, civil.art2067, civil.art2068, civil.art2069, civil.art2070, civil.art2071, civil.art2072, civil.art2073, civil.art2074, civil.art2075, civil.art2076, civil.art2077, civil.art2078, civil.art2079, civil.art2080, civil.art2081, civil.art2082, civil.art2083, civil.art2084, civil.art2085, civil.art2086, civil.art2087, civil.art2088, civil.art2089, civil.art2090, civil.art2091, civil.art2092, civil.art2093, civil.art2094, civil.art2095, civil.art2096, civil.art2097, civil.art2098, civil.art2099, civil.art2100, civil.art2101, civil.art2102, civil.art2103, civil.art2104, civil.art2105, civil.art2106, civil.art2107, civil.art2108, civil.art2109, civil.art2110, civil.art2111, civil.art2112, civil.art2113, civil.art2114, civil.art2115, civil.art2116, civil.art2117, civil.art2118, civil.art2119, civil.art2120, civil.art2121, civil.art2122, civil.art2123, civil.art2124, civil.art2125, civil.art2126, civil.art2127, civil.art2128, civil.art2129, civil.art2130, civil.art2131, civil.art2132, civil.art2133, civil.art2134, civil.art2135, civil.art2136, civil.art2137, civil.art2138, civil.art2139, civil.art2140, civil.art2141, civil.art2142, civil.art2143, civil.art2144, civil.art2145, civil.art2146, civil.art2147, civil.art2148, civil.art2149, civil.art2150]

/-- The references of `group12`. -/
def refs12 : List (String × List (Nat × Bool)) :=
  [("1948", [(765, false)]), ("1950", [(1941, false), (1949, false)]), ("1955", [(1249, false), (1250, false)]), ("1959", [(2212, false)]), ("1983", [(1896, false)]), ("1985", [(1212, false), (1214, false)]), ("1997", [(2168, false)]), ("2003", [(1998, false), (2001, true)]), ("2012", [(739, false)]), ("2017", [(2014, false), (2016, false)]), ("2038", [(1330, false)]), ("2044", [(2038, false), (2039, false), (2040, false)]), ("2050", [(1236, false), (1237, false)]), ("2062", [(2059, false)]), ("2062", [(2058, false)]), ("2082", [(2056, false)]), ("2086", [(2052, false)]), ("2125", [(2085, false)]), ("2139", [(2085, false)]), ("2139", [(2089, false), (2091, true)]), ("2144", [(1317, false), (1403, false), (1404, false)])]

theorem refs12_ok : group12.flatMap refsTagged = refs12 := by decide +kernel

/-- Arts. 2151 to 2270. -/
def group13 : List Article := [civil.art2151, civil.art2152, civil.art2153, civil.art2154, civil.art2155, civil.art2156, civil.art2157, civil.art2158, civil.art2159, civil.art2160, civil.art2161, civil.art2162, civil.art2163, civil.art2164, civil.art2165, civil.art2166, civil.art2167, civil.art2168, civil.art2169, civil.art2170, civil.art2171, civil.art2172, civil.art2173, civil.art2174, civil.art2175, civil.art2176, civil.art2177, civil.art2178, civil.art2179, civil.art2180, civil.art2181, civil.art2182, civil.art2183, civil.art2184, civil.art2185, civil.art2186, civil.art2187, civil.art2188, civil.art2189, civil.art2190, civil.art2191, civil.art2192, civil.art2193, civil.art2194, civil.art2195, civil.art2196, civil.art2197, civil.art2198, civil.art2199, civil.art2200, civil.art2201, civil.art2202, civil.art2203, civil.art2204, civil.art2205, civil.art2206, civil.art2207, civil.art2208, civil.art2209, civil.art2210, civil.art2211, civil.art2212, civil.art2213, civil.art2214, civil.art2215, civil.art2216, civil.art2217, civil.art2218, civil.art2219, civil.art2220, civil.art2221, civil.art2222, civil.art2223, civil.art2224, civil.art2225, civil.art2226, civil.art2227, civil.art2228, civil.art2229, civil.art2230, civil.art2231, civil.art2232, civil.art2233, civil.art2234, civil.art2235, civil.art2236, civil.art2237, civil.art2238, civil.art2239, civil.art2240, civil.art2241, civil.art2242, civil.art2243, civil.art2244, civil.art2245, civil.art2246, civil.art2247, civil.art2248, civil.art2249, civil.art2250, civil.art2251, civil.art2252, civil.art2253, civil.art2254, civil.art2255, civil.art2256, civil.art2257, civil.art2258, civil.art2259, civil.art2260, civil.art2261, civil.art2262, civil.art2263, civil.art2264, civil.art2265, civil.art2266, civil.art2267, civil.art2268, civil.art2269, civil.art2270]

/-- The references of `group13`. -/
def refs13 : List (String × List (Nat × Bool)) :=
  [("2153", [(2144, false)]), ("2158", [(1984, false)]), ("2171", [(719, false), (720, false)]), ("2172", [(546, false)]), ("2173", [(1236, false), (1237, false)]), ("2178", [(1172, false), (1174, true)]), ("2180", [(2176, false)]), ("2180", [(2176, false)]), ("2184", [(2180, false)]), ("2192", [(1723, false)]), ("2195", [(1157, false)]), ("2206", [(291, false)]), ("2219", [(309, false)]), ("2219", [(21, false), (26, false), (27, false), (28, false), (29, false), (30, false), (32, false), (34, false), (35, false)]), ("2222", [(1157, false)]), ("2243", [(2241, false)]), ("2243", [(2242, false)]), ("2244", [(2241, false), (2242, false)]), ("2244", [(2241, false), (2242, false)]), ("2244", [(2241, false), (2242, false)]), ("2251", [(2244, false)]), ("2251", [(2245, false)]), ("2261", [(302, false)]), ("2262", [(320, false)]), ("2264", [(89, false)]), ("2264", [(287, false)]), ("2266", [(315, false)]), ("2266", [(101, false), (88, false)]), ("2266", [(283, false), (284, false), (289, false)]), ("2266", [(838, false)]), ("2266", [(1359, false), (1369, true)]), ("2266", [(476, false), (481, true)]), ("2266", [(2029, false), (2031, true)]), ("2267", [(29, false)]), ("2267", [(33, false)])]

theorem refs13_ok : group13.flatMap refsTagged = refs13 := by decide +kernel


set_option maxRecDepth 100000 in
/-- The groups are the articles of the Code, in order. -/
theorem groups_cover : group0 ++ group1 ++ group2 ++ group3 ++ group4 ++ group5 ++ group6 ++ group7 ++ group8 ++ group9 ++ group10 ++ group11 ++ group12 ++ group13 = civil.articles := rfl

/-- Every list of every article, written out. -/
def allRefs : List (String × List (Nat × Bool)) :=
  refs0 ++ refs1 ++ refs2 ++ refs3 ++ refs4 ++ refs5 ++ refs6 ++ refs7 ++ refs8 ++ refs9 ++ refs10 ++ refs11 ++ refs12 ++ refs13

/-- The lists written out are those the scan finds in all 2270 articles. -/
theorem allRefs_ok : civil.articles.flatMap refsTagged = allRefs := by
  rw [← groups_cover]
  simp only [List.flatMap_append, refs0_ok, refs1_ok, refs2_ok, refs3_ok, refs4_ok, refs5_ok, refs6_ok, refs7_ok, refs8_ok, refs9_ok, refs10_ok, refs11_ok, refs12_ok, refs13_ok]
  rfl

/-- The pairs the scan flags: each source article with the number of an article that has
no text on 2018-08-17. -/
def flaggedPairs : List (String × Nat) :=
  [("305", 294), ("308", 294), ("368", 287), ("887", 287), ("1287", 301), ("1489", 290), ("1490", 191),
    ("1811", 291), ("2206", 291), ("2261", 302), ("2262", 320), ("2264", 89), ("2264", 287),
    ("2266", 315), ("2266", 101), ("2266", 88), ("2266", 283), ("2266", 284), ("2266", 289)]

/-- `report` of two lists joined: the counts add and the flagged pairs join. -/
private theorem report_append (xs ys : List (String × List (Nat × Bool))) :
    report (xs ++ ys) = ((report xs).1 + (report ys).1, (report xs).2.1 + (report ys).2.1,
      (report xs).2.2 ++ (report ys).2.2) := by
  simp only [report, List.length_append, List.flatMap_append]

private theorem rep0 : report refs0 = (((23, 33, [("305", 294), ("308", 294), ("368", 287)])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep1 : report refs1 = (((9, 10, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep2 : report refs2 = (((7, 9, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep3 : report refs3 = (((11, 12, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep4 : report refs4 = (((8, 8, [("887", 287)])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep5 : report refs5 = (((18, 44, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep6 : report refs6 = (((9, 11, [("1287", 301)])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep7 : report refs7 = (((10, 17, [("1489", 290), ("1490", 191)])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep8 : report refs8 = (((10, 25, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep9 : report refs9 = (((24, 33, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep10 : report refs10 = (((23, 51, [("1811", 291)])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep11 : report refs11 = (((16, 18, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep12 : report refs12 = (((21, 35, [])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

private theorem rep13 : report refs13 = (((35, 70, [("2206", 291), ("2261", 302), ("2262", 320), ("2264", 89), ("2264", 287), ("2266", 315),
    ("2266", 101), ("2266", 88), ("2266", 283), ("2266", 284), ("2266", 289)])) : Nat × Nat × List (String × Nat)) := by
  decide +kernel

/-- The scan reads 224 lists in the 1968 articles with text, naming 376 article numbers.
19 of those name an article with no text on 2018-08-17. -/
theorem report_table : report allRefs = (224, 376, flaggedPairs) := by
  simp only [allRefs, report_append, rep0, rep1, rep2, rep3, rep4, rep5, rep6, rep7, rep8, rep9, rep10, rep11, rep12, rep13]
  rfl

/-- The same, stated over the text of the whole Code. -/
theorem report_eq : report (civil.articles.flatMap refsTagged) = (224, 376, flaggedPairs) := by
  rw [allRefs_ok]
  exact report_table

/-- The 15 distinct target articles that have no text. -/
def deadTargets : List Nat := [88, 89, 101, 191, 283, 284, 287, 289, 290, 291, 294, 301, 302, 315, 320]

/-- The 13 articles that name them. -/
def deadSources : List Nat := [305, 308, 368, 887, 1287, 1489, 1490, 1811, 2206, 2261, 2262, 2264, 2266]

/-- Every dead target had text on 1950-08-30 and was repealed by EO 209 (the Family Code),
and no flagged pair names a number outside 1 to 2270. -/
theorem dead_targets_eo209 :
    deadTargets.all (fun n => hasTextAt base n && !hasTextAt today n && lawOf n today == some "eo209") = true ∧
    (flaggedPairs.map (fun p => p.2)).all (fun n => deadTargets.contains n) = true ∧
    deadTargets.all (fun n => (flaggedPairs.map (fun p => p.2)).contains n) = true := by
  decide +kernel

/-- No law edited any of the source articles: each has the one version of 1950. -/
theorem dead_sources_never_edited :
    deadSources.all neverEdited = true ∧
    (flaggedPairs.map (fun p => p.1)).all (fun s => (deadSources.map Nat.repr).contains s) = true := by
  decide +kernel

/-- No list names an article of Title XIII of Book IV that RA 11057 repealed (pledge,
Arts. 2093 to 2123, and chattel mortgage, Arts. 2140 and 2141). -/
theorem no_reference_to_ra11057_repeals :
    (allRefs.flatMap fun p => expand p.2 0).all (fun n => decide (n < 2093) || (decide (2123 < n) && decide (n < 2140)) || decide (2141 < n)) = true := by
  decide +kernel

/-! ### 1a. The 19 flagged pairs, quoted -/

cite ref_305 : civil.art305 at 2018-08-17 says "in accordance with the order established for support, under article 294."
cite ref_308 : civil.art308 at 2018-08-17 says "without the consent of the persons mentioned in articles 294 and 305."
cite ref_368 : civil.art368 at 2018-08-17 says "Illegitimate children referred to in article 287 shall bear the surname of the mother."
cite ref_887 : civil.art887 at 2018-08-17 says "(5) Other illegitimate children referred to in article 287."
cite ref_1287 : civil.art1287 at 2018-08-17 says "without prejudice to the provisions of paragraph 2 of article 301."
cite ref_1489 : civil.art1489 at 2018-08-17 says "Necessaries are those referred to in article 290."
cite ref_1490 : civil.art1490 at 2018-08-17 says "(2) When there has been a judicial separation of property under article 191."
cite ref_1811 : civil.art1811 at 2018-08-17 says "is not subject to legal support under article 291"
cite ref_2206 : civil.art2206 at 2018-08-17 says "If the deceased was obliged to give support according to the provisions of article 291"
cite ref_2261 : civil.art2261 at 2018-08-17 says "The exemption prescribed in article 302 shall also be applicable"
cite ref_2262 : civil.art2262 at 2018-08-17 says "shall continue to act as such, notwithstanding the provisions of article 320."
cite ref_2264 : civil.art2264 at 2018-08-17 says "natural children by legal fiction referred to in article 89 and illegitimate children mentioned in article 287"
cite ref_2266_1 : civil.art2266 at 2018-08-17 says "(1) Article 315, whereby a descendant cannot be compelled, in a criminal case, to testify against his parents and ascendants;"
cite ref_2266_2 : civil.art2266 at 2018-08-17 says "(2) Articles 101 and 88, providing against collusion in cases of legal separation and annulment of marriage;"
cite ref_2266_3 : civil.art2266 at 2018-08-17 says "(3) Articles 283, 284, and 289, concerning the proof of illegitimate filiation;"

cite ref_1358_comma : civil.art1358 at 2018-08-17 says "are governed by articles, 1403, No. 2 and 1405."
cite target_294_before : civil.art294 at 1988-08-02 says "The claim for support, when proper and two or more persons are obliged to give it"
cite target_294_gone : civil.art294 at 2018-08-17 is repealed
cite target_287_gone : civil.art287 at 2018-08-17 is repealed
cite target_315_gone : civil.art315 at 2018-08-17 is repealed

/-! ## 2. Which articles were edited -/

/-- Only Arts. 2 and 1146 have text on 2018-08-17 and more than one version. Every other
article with text is the 1950 text, never edited. 302 articles have no text. -/
theorem only_2_and_1146_edited :
    (civil.articles.filter fun a => (a.at today).isSome && a.history.length != 1).map (fun a => a.id) = ["2", "1146"] ∧
    (civil.articles.filter fun a => (a.at today).isNone).length = 302 := by
  decide +kernel

/-- Every number in `[a, b]` satisfies `p`. -/
def allIn (a b : Nat) (p : Nat → Bool) : Bool :=
  (List.range (b + 1 - a)).all fun i => p (a + i)

/-! ## 3. "Twenty-one years" after RA 6809 -/

cite age_39 : civil.art39 at 2018-08-17 says "A married woman, twenty-one years of age or over, is qualified for all acts of civil life, except in cases specified by law."
cite age_1426 : civil.art1426 at 2018-08-17 says "When a minor between eighteen and twenty-one years of age who has entered into a contract without the consent of the parent or guardian"
cite age_1427 : civil.art1427 at 2018-08-17 says "When a minor between eighteen and twenty-one years of age, who has entered into a contract without the consent of the parent or guardian"
cite age_402_before : civil.art402 at 1988-08-02 says "Majority commences upon the attainment of the age of twenty-one years."
cite age_402_gone : civil.art402 at 2018-08-17 is repealed

/-- Art. 402, which set majority at twenty-one, was repealed by EO 209 (Title XV of Book I). -/
theorem art402_eo209 : lawOf 402 today = some "eo209" ∧ hasTextAt base 402 = true := by decide +kernel

/-! ## 4. Courts that no longer exist -/

cite cfi_225 : civil.art225 at 2018-08-17 says "a verified petition to the Court of First Instance"
cite cfi_234 : civil.art234 at 2018-08-17 says "may petition the Court of First Instance for the creation of the family home"
cite cfi_247 : civil.art247 at 2018-08-17 says "he may apply to the Court of First Instance for an order directing the sale"
cite cfi_252 : civil.art252 at 2018-08-17 says "The Court of First Instance may, upon application of any member of the family"
cite cfi_1030 : civil.art1030 at 2018-08-17 says "by the justice of the peace, the mayor, and the municipal treasurer"
cite cfi_1030_approval : civil.art1030 at 2018-08-17 says "In all these cases, the approval of the Court of First Instance shall be necessary."
cite jp_35 : civil.art35 at 2018-08-17 says "but the justice of the peace finds no reasonable grounds to believe that a crime has been committed"
cite const_lower_courts : const.art8.sec1 says "such lower courts as may be established by law"

/-! ## 5. Book I titles that the Family Code did not name -/

cite family_224 : civil.art224 at 2018-08-17 says "The family home may be established judicially or extrajudicially."
cite family_223 : civil.art223 at 2018-08-17 says "If constituted as herein provided, the family home shall be exempt from execution, forced sale or attachment"
cite surname_364 : civil.art364 at 2018-08-17 says "Legitimate and legitimated children shall principally use the surname of the father."
cite child_356 : civil.art356 at 2018-08-17 says "(2) Shall receive at least elementary education;"

/-- The Book I articles with text on 2018-08-17 are Arts. 37 to 51 (Titles I and II),
216 to 254 (Title VII), 305 to 310 (Title X), 356 to 396 (Titles XII to XIV) and 407 to 413
(Title XVI), and EO 209 repealed every article of Book I in between except Arts. 334 to 348,
which PD 603 repealed. -/
theorem book1_what_stands :
    allIn 37 51 (hasTextAt today) = true ∧ allIn 216 254 (hasTextAt today) = true ∧
    allIn 305 310 (hasTextAt today) = true ∧ allIn 356 396 (hasTextAt today) = true ∧
    allIn 407 413 (hasTextAt today) = true ∧
    allIn 52 215 (fun n => lawOf n today == some "eo209") = true ∧
    allIn 255 304 (fun n => lawOf n today == some "eo209") = true ∧
    allIn 311 333 (fun n => lawOf n today == some "eo209") = true ∧
    allIn 334 348 (fun n => lawOf n today == some "pd603") = true ∧
    allIn 349 355 (fun n => lawOf n today == some "eo209") = true ∧
    allIn 397 406 (fun n => lawOf n today == some "eo209") = true := by
  decide +kernel

/-! ## 6. Arts. 376 and 412 and RA 9048 -/

cite name_376 : civil.art376 at 2018-08-17 says "No person can change his name or surname without judicial authority."
cite register_412 : civil.art412 at 2018-08-17 says "No entry in a civil register shall be changed or corrected, without a judicial order."

/-! ## 7. Waters and the Water Code -/

cite water_504 : civil.art504 at 2018-08-17 says "The use of public waters is acquired:\n(1) By administrative concession;\n(2) By prescription for ten years."
cite water_507 : civil.art507 at 2018-08-17 says "their use shall be governed by the Special Law of Waters of August 3, 1866, and by the Irrigation Law."
cite water_513 : civil.art513 at 2018-08-17 says "Waters artificially brought forth in accordance with the Special Law of Waters of August 3, 1866"
cite water_518 : civil.art518 at 2018-08-17 says "All matters not expressly determined by the provisions of this Chapter shall be governed by the Special Law of Waters of August 3, 1866, and by the Irrigation Law."
cite water_648 : civil.art648 at 2018-08-17 says "The establishment, extent, form and conditions of the servitudes of waters, to which this section refers"

/-! ## 8. Art. 1673(1) and rent control -/

cite lease_1673 : civil.art1673 at 2018-08-17 says "(1) When the period agreed upon, or that which is fixed for the duration of leases under articles 1682 and 1687, has expired;"

/-! ## 9. RA 11057 Sec. 66(b): articles named and left standing -/

cite pledge_2085 : civil.art2085 at 2018-08-17 says "The following requisites are essential to the contracts of pledge and mortgage:"
cite pledge_2092 : civil.art2092 at 2018-08-17 says "A promise to constitute a pledge or mortgage gives rise only to a personal action between the contracting parties"
cite pledge_2241 : civil.art2241 at 2018-08-17 says "(4) Credits guaranteed with a pledge so long as the things pledged are in the hands of the creditor, or those guaranteed by a chattel mortgage, upon the things pledged or mortgaged, up to the value thereof;"
cite pledge_2243 : civil.art2243 at 2018-08-17 says "shall be considered as mortgages or pledges of real or personal property"
cite chattel_1484 : civil.art1484 at 2018-08-17 says "(3) Foreclose the chattel mortgage on the thing sold, if one has been constituted"
cite chattel_2124 : civil.art2124 at 2018-08-17 says "Nevertheless, movables may be the object of a chattel mortgage."
cite pledge_2093_before : civil.art2093 at 2018-08-16 says "In addition to the requisites prescribed in article 2085"
cite pledge_2093_gone : civil.art2093 at 2018-08-17 is repealed
cite chattel_2140_gone : civil.art2140 at 2018-08-17 is repealed

/-- The articles Sec. 66(b) names besides pledge and chattel mortgage (2085 to 2092, 2127,
2241, 2243, 2246, 2247) have text on 2018-08-17, and the pledge and chattel mortgage
articles (2093 to 2123, 2140, 2141) have none, by RA 11057. -/
theorem ra11057_named_articles :
    allIn 2085 2092 (hasTextAt today) = true ∧
    [2127, 2241, 2243, 2246, 2247].all (hasTextAt today) = true ∧
    allIn 2093 2123 (fun n => lawOf n today == some "ra11057" && !hasTextAt today n) = true ∧
    allIn 2140 2141 (fun n => lawOf n today == some "ra11057" && !hasTextAt today n) = true := by
  decide +kernel

/-! ## 10. Art. 2244 and Labor Code Art. 110 -/

cite pref_2244_intro : civil.art2244 at 2018-08-17 says "the following claims or credits shall be preferred in the order named:"
cite pref_2244_funeral : civil.art2244 at 2018-08-17 says "(1) Proper funeral expenses for the debtor"
cite pref_2244_labor : civil.art2244 at 2018-08-17 says "(2) Credits for services rendered the insolvent by employees, laborers, or household helpers for one year preceding the commencement of the proceedings in insolvency;"
cite pref_2244_taxes : civil.art2244 at 2018-08-17 says "(9) Taxes and assessments due the national government"

/-! ## 11. Art. 13 and the Administrative Code -/

cite year_13 : civil.art13 at 2018-08-17 says "years are of three hundred sixty-five days each; months, of thirty days"
cite year_13_months : civil.art13 at 2018-08-17 says "If months are designated by their name, they shall be computed by the number of days which they respectively have."

/-! ## 12. Art. 2: the second sentence after EO 200 -/

cite art2_1950 : civil.art2 at 1950-08-30 says "Laws shall take effect after fifteen days following the completion of their publication in the Official Gazette, unless it is otherwise provided. This Code shall take effect one year after such publication."
cite art2_now : civil.art2 at 2018-08-17 says "either in the Official Gazette or in a newspaper of general circulation in the Philippines, unless it is otherwise provided. This Code shall take effect one year after such publication."

/-- EO 200 wrote the version of Art. 2 in force, from 1987-06-29, and the version before
it was the 1950 text. -/
theorem art2_from_eo200 :
    lawOf 2 today = some "eo200" ∧ lawOf 2 (date! 1987-06-28) = some "ra386" ∧
    (nth 2).map (fun a => a.history.length) = some 2 := by
  decide +kernel

/-! ## 13. Art. 1146: the Martial Law proviso -/

cite ml_1146 : civil.art1146 at 2018-08-17 says "However, when the action arises from or out of any act, activity, or conduct of any public officer involving the exercise of powers or authority arising from Martial Law including the arrest, detention and/or trial of the plaintiff, the same must be brought within one (1) year."
cite ml_1146_before : civil.art1146 at 1980-12-23 says "(2) Upon a quasi-delict."

/-- PD 1755 wrote the version of Art. 1146 in force, from 1980-12-24, and the text before
that day has no "Martial Law". -/
theorem art1146_from_pd1755 :
    lawOf 1146 today = some "pd1755" ∧ lawOf 1146 (date! 1980-12-23) = some "ra386" ∧
    hasAt (date! 1980-12-23) 1146 (text! "Martial Law") = false := by
  decide +kernel

/-! ## 14. Art. 48 and Art. IV, Sec. 1 of the 1987 Constitution -/

cite cit_48_adoption : civil.art48 at 2018-08-17 says "(1) Those who were citizens of the Philippines at the time of the adoption of the Constitution of the Philippines;"
cite cit_48_elected : civil.art48 at 2018-08-17 says "(2) Those born in the Philippines of foreign parents who, before the adoption of said Constitution, had been elected to public office in the Philippines;"
cite cit_48_fathers : civil.art48 at 2018-08-17 says "(3) Those whose fathers are citizens of the Philippines;"
cite cit_48_mothers : civil.art48 at 2018-08-17 says "(4) Those whose mothers are citizens of the Philippines and, upon reaching the age of majority, elect Philippine citizenship;"
cite const_cit_adoption : const.art4.sec1 says "(1) Those who are citizens of the Philippines at the time of the adoption of this Constitution;"
cite const_cit_parents : const.art4.sec1 says "(2) Those whose fathers or mothers are citizens of the Philippines;"
cite const_cit_1973 : const.art4.sec1 says "(3) Those born before January 17, 1973, of Filipino mothers, who elect Philippine Citizenship upon reaching the age of majority; and"

/-- Art. 48 has the one 1950 version. -/
theorem art48_never_edited : neverEdited 48 = true := by decide +kernel

/-- Art. IV, Sec. 1 of the Constitution has no "elected" and no "public office": it has no
rule on persons elected to public office. -/
theorem const_art4_sec1_no_office :
    contains (text! "elected") const.art4.sec1.text = false ∧
    contains (text! "public office") const.art4.sec1.text = false := by
  decide +kernel

end PhLaw.Findings.CivilRefs
