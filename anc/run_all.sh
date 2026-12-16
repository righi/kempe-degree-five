#!/bin/sh
# run_all.sh: every check for Theorem 1.1 (the 87-vertex graph G_87), with one command.
# Usage (from this folder):  sh run_all.sh
# Needs Python >= 3.8 (standard library only) and Lean 4 (tested with v4.37.0-rc1 and v4.37.0; core library only, no Lake, no Mathlib).
# Environment: PYTHON (default python3), LEAN (default lean), SKIP_LEAN=1 to skip step 6 (then the script still
# exits nonzero, since not every check ran), SHA256SUM (default sha256sum).
# Exit code 0 iff every step passed; the last line is then "run_all: ALL CHECKS PASSED".
cd "$(dirname "$0")" || exit 2
PY=${PYTHON:-python3}; LN=${LEAN:-lean}; SH=${SHA256SUM:-sha256sum}
fails=0
step() { echo "== $1"; }
res() { if [ "$1" -eq 0 ]; then echo "-- ok"; else echo "-- FAILED (exit $1)" >&2; fails=$((fails+1)); fi; }

step "0. Python version (>= 3.8 required)"
$PY -I -c 'import sys; print(sys.version.split()[0]); sys.exit(0 if sys.version_info >= (3, 8) else 1)'; res $?

step "1. checksums: $SH -c SHA256SUMS"
$SH -c --quiet SHA256SUMS; res $?

step "2. verifier: triangulation, 5-connectivity, internal 6-connectivity (local tests), class of 20, all bad, switch graph, full 4-colouring"
$PY -I pi_verify.py witness87.txt --conn --i6c --switchgraph --expect 20 --full4col witness87_full4col.txt; res $?

step "3. verifier controls (corrupted inputs must be rejected)"
$PY -I pi_verify_controls.py witness87.txt witness87_full4col.txt; res $?

step "4. Kempe-Kittell replay: kk_check.py on witness87.txt and certificate87_mindeg.txt"
$PY -I kk_check.py witness87.txt certificate87_mindeg.txt; res $?

step "5. replay controls (corrupted certificates must be rejected)"
$PY -I kk_check_controls.py witness87.txt certificate87_mindeg.txt; res $?

step "6. Lean kernel: $LN Witness87.lean (six theorems)"
if [ "${SKIP_LEAN:-0}" = 1 ]; then echo "-- SKIPPED (SKIP_LEAN=1)" >&2; fails=$((fails+1))
elif command -v "$LN" >/dev/null 2>&1; then
  # First call on its own: a toolchain manager (elan) may download a toolchain here and print progress messages,
  # which must not be mistaken for output of the check below.
  "$LN" --version 2>&1 | tail -n 1
  out=$("$LN" Witness87.lean 2>&1); rc=$?
  [ -n "$out" ] && echo "$out"
  if [ $rc -eq 0 ] && [ -n "$out" ]; then rc=1; echo "unexpected Lean output" >&2; fi
  res $rc
else echo "-- lean not found (set LEAN=/path/to/lean)" >&2; fails=$((fails+1)); fi

if [ $fails -eq 0 ]; then echo "run_all: ALL CHECKS PASSED"; exit 0; fi
echo "run_all: $fails step(s) failed or skipped" >&2; exit 1
