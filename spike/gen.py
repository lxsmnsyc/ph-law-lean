"""Write the kernel-spike test files to spike/gen/.

Usage: python3 spike/gen.py

Each file is self-contained: a prelude for one encoding, then the data, then
at most one theorem. Time each with `/usr/bin/time -p lake env lean <file>`.
"""

from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
OUT = HERE / "gen"

WORDS = (
    "the of and to in a shall be any person who penalty article by or for "
    "with crime offender prision correccional mayor reclusion temporal "
    "perpetua arresto menor fine not exceeding pesos imposed upon public "
    "officer committed act law provided that than period minimum medium "
    "maximum degree circumstances aggravating mitigating court same"
).split()


def make_text(rng: random.Random, size: int) -> str:
    """Return ASCII prose of exactly `size` bytes."""
    parts = []
    length = 0
    while length < size:
        w = rng.choice(WORDS)
        if rng.random() < 0.08:
            w += ","
        parts.append(w)
        length += len(w) + 1
    return " ".join(parts)[:size]


def lean_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


HEADER = "import Lean\nopen Lean Elab Term Meta\n\nset_option maxRecDepth 200000\n"

# Base-256 Nat with the byte length stored next to it. Little endian: byte i
# of the text is digit i. Storing the length avoids `Nat.log2`, which the
# kernel does not compute with GMP (about 22 ms on a 600-byte number).
NAT = HEADER + r'''
structure Text where
  len : Nat
  val : Nat
  deriving DecidableEq

elab "text!" s:str : term => do
  let b := s.getString.toUTF8
  let mut n : Nat := 0
  for i in [0:b.size] do
    n := n * 256 + (b.get! (b.size - 1 - i)).toNat
  return mkApp2 (mkConst ``Text.mk) (mkRawNatLit b.size) (mkRawNatLit n)

instance : Inhabited Text := ⟨⟨0, 0⟩⟩

def natSearch (q mask : Nat) : Nat → Nat → Bool
  | 0, t => t % mask == q
  | k + 1, t => t % mask == q || natSearch q mask k (t >>> 8)

def contains (q t : Text) : Bool :=
  natSearch q.val (1 <<< (8 * q.len)) (t.len - q.len) t.val

def containsAt (q t : Text) (i : Nat) : Bool :=
  decide (i + q.len ≤ t.len) && (t.val >>> (8 * i)) % (1 <<< (8 * q.len)) == q.val
'''

# The first version: a bare Nat, length from `Nat.log2`.
NATLOG = HEADER + r'''
abbrev Text := Nat

elab "text!" s:str : term => do
  let b := s.getString.toUTF8
  let mut n : Nat := 0
  for i in [0:b.size] do
    n := n * 256 + (b.get! (b.size - 1 - i)).toNat
  return mkRawNatLit n

def byteLen (n : Nat) : Nat := if n = 0 then 0 else n.log2 / 8 + 1

def natSearch (q mask : Nat) : Nat → Nat → Bool
  | 0, t => t % mask == q
  | k + 1, t => t % mask == q || natSearch q mask k (t >>> 8)

def contains (q t : Text) : Bool :=
  natSearch q (1 <<< (8 * byteLen q)) (byteLen t - byteLen q) t

def containsAt (q t : Text) (i : Nat) : Bool :=
  (t >>> (8 * i)) % (1 <<< (8 * byteLen q)) == q
'''

LIST_FNS = r'''
def isPre {α} [BEq α] : List α → List α → Bool
  | [], _ => true
  | _ :: _, [] => false
  | a :: as, b :: bs => a == b && isPre as bs

def lContains {α} [BEq α] (q : List α) : List α → Bool
  | [] => isPre q []
  | t@(_ :: ts) => isPre q t || lContains q ts
'''

LU8 = HEADER + r'''
abbrev Text := List UInt8

elab "text!" s:str : term => do
  let b := s.getString.toUTF8
  let es := b.toList.map fun x => mkApp (mkConst ``UInt8.ofNat) (mkRawNatLit x.toNat)
  mkListLit (mkConst ``UInt8) es
''' + LIST_FNS + r'''
def contains (q t : Text) : Bool := lContains q t
def containsAt (q t : Text) (i : Nat) : Bool := isPre q (t.drop i)
'''

LNAT = HEADER + r'''
abbrev Text := List Nat

elab "text!" s:str : term => do
  let b := s.getString.toUTF8
  let es := b.toList.map fun x => mkRawNatLit x.toNat
  mkListLit (mkConst ``Nat) es
''' + LIST_FNS + r'''
def contains (q t : Text) : Bool := lContains q t
def containsAt (q t : Text) (i : Nat) : Bool := isPre q (t.drop i)
'''

STR = HEADER + r'''
abbrev Text := String

elab "text!" s:str : term => return mkStrLit s.getString
''' + LIST_FNS + r'''
def contains (q t : Text) : Bool := lContains q.toList t.toList
def containsAt (q t : Text) (i : Nat) : Bool := isPre q.toList (t.toList.drop i)
'''

ENCODINGS = {"nat": NAT, "natlog": NATLOG, "lu8": LU8, "lnat": LNAT, "str": STR}


def write(name: str, body: str) -> None:
    (OUT / name).write_text(body)


def gen_cite() -> None:
    rng = random.Random(1)
    text = make_text(rng, 10_000)
    for enc, prelude in ENCODINGS.items():
        write(f"{enc}_prelude.lean", prelude)
        base = prelude + f"\ndef T : Text := text! {lean_str(text)}\n"
        write(f"{enc}_lit10k.lean", base)
        for m in (20, 200, 2000):
            # Quote near the end: the worst case for a left-to-right search.
            off = len(text) - m - 7
            q = text[off : off + m]
            qbase = base + f"\ndef Q : Text := text! {lean_str(q)}\n"
            write(f"{enc}_q{m}_base.lean", qbase)
            write(
                f"{enc}_q{m}_hint.lean",
                qbase + f"\ntheorem h : containsAt Q T {off} = true := by decide +kernel\n",
            )
            write(
                f"{enc}_q{m}_search.lean",
                qbase + "\ntheorem h : contains Q T = true := by decide +kernel\n",
            )


REPLAY_FNS = r'''
def replay : List Text → List (Nat × Text) → List Text
  | s, [] => s
  | s, (i, x) :: es => replay (s.set i x) es
'''


def gen_replay(n_art: int = 400, size: int = 600, n_edit: int = 300) -> None:
    rng = random.Random(2)
    init = [make_text(rng, size) for _ in range(n_art)]
    edits = [(rng.randrange(n_art), make_text(rng, size)) for _ in range(n_edit)]
    final = list(init)
    for i, x in edits:
        final[i] = x

    def lst(xs: list[str]) -> str:
        return "[\n  " + ",\n  ".join(f"text! {lean_str(x)}" for x in xs) + "]"

    data = (
        f"\ndef init : List Text := {lst(init)}\n"
        + "\ndef edits : List (Nat × Text) := [\n  "
        + ",\n  ".join(f"({i}, text! {lean_str(x)})" for i, x in edits)
        + "]\n"
        + f"\ndef final : List Text := {lst(final)}\n"
    )
    for enc, prelude in ENCODINGS.items():
        base = prelude + REPLAY_FNS + data
        write(f"{enc}_replay_base.lean", base)
        write(
            f"{enc}_replay_decide.lean",
            base + "\ntheorem replay_ok : replay init edits = final := by decide +kernel\n",
        )
        write(
            f"{enc}_replay_rfl.lean",
            base + "\ntheorem replay_ok : replay init edits = final := rfl\n",
        )


SPLICE_FNS = r'''
/-- Replace `del` bytes at offset `i` of `t` with `ins`. -/
def splice (t : Text) (i del : Nat) (ins : Text) : Text := ⟨t.len - del + ins.len,
  t.val % (1 <<< (8 * i)) + (ins.val <<< (8 * i)) + ((t.val >>> (8 * (i + del))) <<< (8 * (i + ins.len)))⟩

def replaySplice : List Text → List (Nat × Nat × Nat × Text) → List Text
  | s, [] => s
  | s, (a, i, d, x) :: es => replaySplice (s.set a (splice (s.getD a default) i d x)) es
'''


def gen_replay_splice(n_art: int = 400, size: int = 600, n_edit: int = 300) -> None:
    """Nat only: 300 in-place edits (delete 40 bytes, insert 50) by byte offset."""
    rng = random.Random(3)
    init = [make_text(rng, size) for _ in range(n_art)]
    edits = []
    state = list(init)
    for _ in range(n_edit):
        a = rng.randrange(n_art)
        i = rng.randrange(len(state[a]) - 40)
        ins = make_text(rng, 50)
        edits.append((a, i, 40, ins))
        state[a] = state[a][:i] + ins + state[a][i + 40 :]

    def lst(xs: list[str]) -> str:
        return "[\n  " + ",\n  ".join(f"text! {lean_str(x)}" for x in xs) + "]"

    body = (
        NAT
        + SPLICE_FNS
        + f"\ndef init : List Text := {lst(init)}\n"
        + "\ndef edits : List (Nat × Nat × Nat × Text) := [\n  "
        + ",\n  ".join(f"({a}, {i}, {d}, text! {lean_str(x)})" for a, i, d, x in edits)
        + "]\n"
        + f"\ndef final : List Text := {lst(state)}\n"
    )
    write("nat_splice_base.lean", body)
    # Same data, grouped per article: each article folds its own edits.
    per = r'''
def applyAll (t : Text) : List (Nat × Nat × Nat × Text) → Text
  | [] => t
  | (_, i, d, x) :: es => applyAll (splice t i d x) es

def perArticle : Nat → List Text → List Text → Bool
  | _, [], [] => true
  | a, t :: ts, f :: fs => applyAll t (edits.filter (·.1 == a)) == f && perArticle (a + 1) ts fs
  | _, _, _ => false
'''
    write(
        "nat_splice_per.lean",
        body + per + "\ntheorem replay_ok : perArticle 0 init final = true := by decide +kernel\n",
    )
    write(
        "nat_splice_decide.lean",
        body + "\ntheorem replay_ok : replaySplice init edits = final := by decide +kernel\n",
    )


def gen_cite_cmd() -> None:
    """Whole `cite` commands from CiteNat.lean on a 10,000-byte article."""
    proto = (HERE / "CiteNat.lean").read_text()
    proto = proto[: proto.index("end Spike")] + "end Spike\nopen Spike\n"
    text = make_text(random.Random(1), 10_000)
    base = proto + (
        f'\ndef big : Article := article "1" [(date! 1932-01-01, some (text! {lean_str(text)}))]\n'
    )
    write("cmd_base.lean", base)
    for m in (20, 200, 2000):
        off = len(text) - m - 7
        q = text[off : off + m]
        write(
            f"cmd_q{m}.lean",
            base + f"\ncite c : big at date! 2026-01-01 says {lean_str(q)}\n",
        )


def gen_replay_wrong() -> None:
    """The Nat replay with one byte of one final text changed: must fail."""
    src = (OUT / "nat_replay_decide.lean").read_text()
    head, tail = src.split("def final : List Text := [", 1)
    i = tail.index('"') + 1
    tail = tail[:i] + ("X" if tail[i] != "X" else "Y") + tail[i + 1 :]
    write("nat_replay_wrong.lean", head + "def final : List Text := [" + tail)


def gen_ops() -> None:
    """50 copies of one kernel check per file, to price single operations."""
    ops = {
        "add": "(5 : Nat) + 3 = 8",
        "shl": "(1 <<< 4800) >>> 4800 = 1",
        "log2": "Nat.log2 (1 <<< 4800) = 4800",
        "pow": "(2 : Nat) ^ 4800 > 0",
        "ite": "(if (1 <<< 4800 : Nat) = 0 then 0 else 1) = 1",
        "strid": '("266-A" == "266-B") = false',
    }
    for name, prop in ops.items():
        body = "".join(f"theorem t{i} : {prop} := by decide +kernel\n" for i in range(50))
        write(f"op_{name}.lean", body)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    gen_cite()
    gen_replay()
    gen_cite_cmd()
    gen_replay_wrong()
    gen_replay_splice()
    gen_ops()


if __name__ == "__main__":
    main()
