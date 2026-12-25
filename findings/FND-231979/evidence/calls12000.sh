#!/usr/bin/env bash
# TASK-966050: CALLS=12000 (bench/uarch/run.sh's documented default count) and CALLS=9 (control: not a call digit)
# through check.sh's own step(), in the tree that calls.sh copied fresh into /build/cn.
cd /build/cn || exit 1
export JOBS=2; failed=0 open=0
eval "$(sed -n '13,29p' check.sh)"
for v in 12000 9; do
  export CALLS=$v
  ( cd code/small && timeout 2400 make check-steps ) > /work/repro/steps.calls$v.log 2>&1; echo "CALLS=$v raw exit $?"
  step code/small make check-steps > /work/repro/step.calls$v.out; head -2 /work/repro/step.calls$v.out
  echo "calls followed: $(grep -oE 'cpu [0-9]+, [a-z_0-9]+:' /work/repro/steps.calls$v.log | sed 's/.*, //' | sort | uniq -c | tr '\n' ' ')"
  tail -2 /work/repro/steps.calls$v.log
done
