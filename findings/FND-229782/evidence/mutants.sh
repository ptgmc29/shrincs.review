#!/bin/sh
# mutants.sh <out-dir>: from a fresh copy of /work/src (pinned code/small and code/parts of a9d52cd5), builds the
# pinned library as it is and under three mutants of c/curve.c, and runs the pinned residue_test, refusal_test and
# the repro seed_reuse.c on each. Outputs go to <out-dir>/<variant>.*.
#   pin        : unchanged
#   fixed      : factor() ignores the seed (curve.c L605: 0 bytes of seed), so the scale is always 2^256
#   prepleak   : fastp_ecdh_prepared copies the peer's stored seed into the work area before it returns (curve.c L872)
#   ecdhleak   : the control: fastp_ecdh does the same with its seed (curve.c L842)
set -u
out=$1; SRC=${2:-/work/src}; mkdir -p "$out"
F="-O2 -std=c99 -D_DEFAULT_SOURCE -Wall -Wextra -Ic -Itests"
for v in pin fixed prepleak ecdhleak; do
  t=/tmp/mut-$v; rm -rf $t; mkdir -p $t; cp -a $SRC/small $SRC/parts $t/
  cd $t/small
  case $v in
    fixed) sed -i 's/^  fastp_set_bytes(SLOT_AT(m, T2), seed, seed ? 32 : 0);$/  fastp_set_bytes(SLOT_AT(m, T2), seed, 0); \/* mutant *\//' c/curve.c ;;
    prepleak) sed -i 's/^  return run(c, ECDH_PREPARED, m, k->tables, d, 0, shared);$/  int r = run(c, ECDH_PREPARED, m, k->tables, d, 0, shared); memcpy(m->w + 8, k->seed, 32); return r; \/* mutant *\//' c/curve.c ;;
    ecdhleak) sed -i 's/^  return run(c, routine(c, TIMES) ? ECDH_BY : ECDH, m, m->tables, d, 0, shared);$/  int r = run(c, routine(c, TIMES) ? ECDH_BY : ECDH, m, m->tables, d, 0, shared); memcpy(m->w + 8, seed, 32); return r; \/* mutant *\//' c/curve.c ;;
  esac
  echo "$v: mutant lines $(grep -c '/\* mutant \*/' c/curve.c)" > "$out/$v.applied"
  diff $SRC/small/c/curve.c c/curve.c >> "$out/$v.applied"
  make -j2 build/libfastp.a > "$out/$v.build" 2>&1 || { echo "build failed" >> "$out/$v.build"; continue; }
  cc $F -o build/seed_reuse /work/repro/seed_reuse.c build/libfastp.a >> "$out/$v.build" 2>&1
  (build/seed_reuse; echo "exit=$?") > "$out/$v.seed_reuse" 2>&1
  (timeout 1200 make -j2 run-residue_test; echo "exit=$?") > "$out/$v.residue_test" 2>&1
  (timeout 1200 make -j2 run-refusal_test; echo "exit=$?") > "$out/$v.refusal_test" 2>&1
  echo "== $v: $(head -1 $out/$v.applied)"
  echo "   seed_reuse: $(tail -1 $out/$v.seed_reuse); $(grep -m1 ' B ' $out/$v.seed_reuse)"
  echo "   seed_reuse C (P-521 cpu 0): $(grep ' C ' $out/$v.seed_reuse | sed -n 2p)"
  echo "   residue_test: $(grep -E 'FAIL|nothing left|stays|leaves' $out/$v.residue_test | head -2 | tr '\n' ' ') $(tail -1 $out/$v.residue_test)"
  echo "   refusal_test: $(grep -E 'FAIL|seed|factor' $out/$v.refusal_test | head -2 | tr '\n' ' ') $(tail -1 $out/$v.refusal_test)"
  cd /; rm -rf $t
done
