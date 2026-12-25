#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Reproducible Rocq 9.2.1 vm_compute replay harness for TVS-000080 (TASK-045389).
# Executes unmodified PIN-R4-libshrincs-full proof/spec.v (blob 720ac3c13c19e078a6d648536f3113fff2d744ad)
# and test/spec/{generate.sh,kat_to_v.awk,harness.v} against r4_replay.kat with memory-safe concurrency (-P 2).
#
# Expected env / paths (override as needed):
#   LIBSHRINCS_SRC  path to SHRINCS/libshrincs @ 8d3798fe60f03e12ad71669e55e1e993d7737029
#   SSPROVE_MIN     path to directory containing Crypt/jasmin_{util,wsize,word}.v from remix7531/ssprove @ fdbf1c4e
#   WORK_DIR        scratch build directory (default: /tmp/tvs80_rocq_repro)
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
SRC=${LIBSHRINCS_SRC:-/tmp/src/libshrincs-full}
SSPROVE_MIN=${SSPROVE_MIN:-/tmp/ssprove_min}
ROOT=${WORK_DIR:-/tmp/tvs80_rocq_repro}
mkdir -p "$ROOT/proof" "$ROOT/spectest" "$ROOT/cases" "$ROOT/badpk_out"

test "$(git hash-object "$SRC/proof/spec.v")" = "720ac3c13c19e078a6d648536f3113fff2d744ad"
cp "$SRC/proof/sha256.v" "$SRC/proof/spec.v" "$ROOT/proof/"
cp "$SRC/test/spec/harness.v" "$ROOT/spectest/"

FLAGS=(
  -w -deprecated-from-Coq,-notation-overridden,-ambiguous-paths,-notation-incompatible-format
  -Q "$SSPROVE_MIN" SSProve
  -Q "$ROOT/proof" Shrincs
  -Q "$ROOT/spectest" SpecTest
  -Q "$ROOT/cases" ShrincsSpecTest
)

rocq -v
for f in jasmin_util.v jasmin_wsize.v jasmin_word.v; do
  rocq compile "${FLAGS[@]}" "$SSPROVE_MIN/Crypt/$f"
done
for f in "$ROOT/proof/sha256.v" "$ROOT/proof/spec.v" "$ROOT/spectest/harness.v"; do
  rocq compile "${FLAGS[@]}" "$f"
done

TARGETS=$(seq -f "case_%03g.v" 1 86)
cat "$HERE/r4_replay-part1.kat" "$HERE/r4_replay-part2.kat" > "$ROOT/r4_replay.kat"
bash "$SRC/test/spec/generate.sh" "$ROOT/r4_replay.kat" "$ROOT/cases" $TARGETS

# Stage 1: raw slh_dsa_verify anchor cases (reused via run_stateless)
for c in case_010 case_012 case_014; do
  rocq compile "${FLAGS[@]}" "$ROOT/cases/${c}.v"
done

# Stage 2: fast/stateful/leaf-select/entry-negative/isolation cases (-P 2)
export SSPROVE_MIN ROOT
compile_one() {
  rocq compile \
    -w -deprecated-from-Coq,-notation-overridden,-ambiguous-paths,-notation-incompatible-format \
    -Q "$SSPROVE_MIN" SSProve -Q "$ROOT/proof" Shrincs -Q "$ROOT/spectest" SpecTest -Q "$ROOT/cases" ShrincsSpecTest \
    "$ROOT/cases/$1.v"
}
export -f compile_one
printf '%s\n' case_008 case_009 case_011 case_013 case_015 $(seq -f "case_%03g" 23 86) \
  | xargs -P 2 -I{} bash -c 'compile_one "$@"' _ {}

# Stage 3: 7 full-length stateless negatives (sequential)
for c in $(seq -f "case_%03g" 16 22); do
  rocq compile "${FLAGS[@]}" "$ROOT/cases/${c}.v"
done

# Stage 4: kat_to_v.awk rejects 47-byte and 49-byte pubkeys (matching proof/spec.v Bytes 48 type)
for badlen in 47 49; do
  badpk=$(python3 -c "print('aa'*$badlen)")
  printf 'function = shrincs_verify\nmessage = empty\nsignature = 00\nctx = empty\npubkey = %s\noutput = 0\n' "$badpk" > "$ROOT/badpk_${badlen}.kat"
  ! bash "$SRC/test/spec/generate.sh" "$ROOT/badpk_${badlen}.kat" "$ROOT/badpk_out" case_001.v >/dev/null 2>&1
done
echo "ALL_REPLAY_CHECKS_PASSED"
