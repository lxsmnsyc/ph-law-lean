#!/usr/bin/env bash
# Trust audit. Exit 0 when clean, 1 on any violation.
# 1. Source scan: flags the whole words `sorry`, `native_decide` and `axiom`
#    anywhere in the Lean files under PhLaw/ and PhLawTest/, in PhLaw.lean,
#    PhLawTest.lean and Audit.lean. Comments and strings are not stripped,
#    so a hit in a comment fails too. That is accepted for a trust gate.
# 2. Axiom check: runs tools/audit_axioms.py when it exists.
set -u
cd "$(dirname "$0")/.."

fail=0
files=$(find PhLaw PhLawTest -name '*.lean' 2>/dev/null; ls PhLaw.lean PhLawTest.lean Audit.lean 2>/dev/null)

if [ -n "$files" ]; then
  # shellcheck disable=SC2086
  hits=$(grep -nwE 'sorry|native_decide|axiom' $files /dev/null)
  if [ -n "$hits" ]; then
    echo "audit: forbidden word (sorry, native_decide or axiom):"
    echo "$hits"
    fail=1
  fi
fi

if [ -f tools/audit_axioms.py ]; then
  uv run python tools/audit_axioms.py || fail=1
fi

if [ "$fail" -eq 0 ]; then
  echo "audit: ok"
fi
exit "$fail"
