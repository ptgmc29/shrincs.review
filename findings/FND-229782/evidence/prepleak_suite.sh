#!/bin/sh
# prepleak_suite.sh <out-dir> [src]: builds the prepleak mutant of mutants.sh (fastp_ecdh_prepared copies the peer's
# stored seed into the work area before it returns) from a fresh copy and runs every pinned test of check-inner and
# check-memory, and check-rare, on it. A pass of all of them means no such pinned test catches the leak.
set -u
out=$1; SRC=${2:-/work/src}; mkdir -p "$out"
t=/tmp/suite-prepleak; rm -rf $t; mkdir -p $t; cp -a $SRC/small $SRC/parts $t/; cd $t/small
sed -i 's/^  return run(c, ECDH_PREPARED, m, k->tables, d, 0, shared);$/  int r = run(c, ECDH_PREPARED, m, k->tables, d, 0, shared); memcpy(m->w + 8, k->seed, 32); return r; \/* mutant *\//' c/curve.c
echo "mutant lines $(grep -c '/\* mutant \*/' c/curve.c)" > "$out/suite.applied"
for tst in compare_test field_test formula_test number_test program_test public_test refusal_test routine_test guard_test residue_test rare_test pace_test detect_test cpu_test; do
  (timeout 1800 make -j2 run-$tst; echo "exit=$?") > "$out/suite.$tst" 2>&1
  echo "$tst: $(tail -1 $out/suite.$tst) $(grep -m1 -E 'FAIL|seed stays|leaves' $out/suite.$tst)"
done
cd /; rm -rf $t
