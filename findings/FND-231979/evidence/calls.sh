#!/usr/bin/env bash
# TASK-966050: run check.sh's own step() on 'make check-steps' with CALLS=1 in the environment and
# without CALLS, from a fresh copy of the pinned note tree. Output per case in /work/repro/.
set -u
rm -rf /build/cn && mkdir -p /build/cn && cp -a /work/pin/. /build/cn/ && cd /build/cn || exit 1
sh code/parts/join.sh || { echo "join.sh failed"; exit 1; }
export JOBS=${JOBS:-2}
failed=0 open=0
eval "$(sed -n '13,29p' check.sh)"          # 'other=' lines and step() exactly as check.sh has them
type step | head -3
( cd code/small && make check-signing ) > /work/repro/build.log 2>&1   # builds step_test (and follows signing once)
echo "build exit $?"; tail -5 /work/repro/build.log
for case in narrowed full; do
  if [ $case = narrowed ]; then export CALLS=1; else unset CALLS; fi
  echo "== $case (CALLS=${CALLS-unset})"
  failed=0 open=0
  ( cd code/small && timeout 2400 make check-steps ) > /work/repro/steps.$case.log 2>&1; echo "raw exit $?"
  step code/small make check-steps | tee /work/repro/step.$case.out
  echo "failed=$failed open=$open -> $( [ $failed = 0 ] && { [ $open = 0 ] && echo PASS || echo INCOMPLETE; } || echo FAIL)"
  echo "calls followed: $(grep -oE 'cpu [0-9]+, [a-z_0-9]+:' /work/repro/steps.$case.log | sed 's/.*, //' | sort | uniq -c | tr '\n' ' ')"
  echo "lines the L18 pattern sees: $(grep -cE 'SKIPPED|^ *skipped[,:] needs|left out, no |^open: ' /work/repro/steps.$case.log)"
done
