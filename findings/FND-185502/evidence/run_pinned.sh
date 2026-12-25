#!/bin/sh
# Run the pinned wallet.py and checks.py unmodified and compare with the pinned transcripts.
set -e
cd /work/pin/scripts/backup
export PYTHONPATH=/work/stub:/work/pin/scripts/schnorr
for p in wallet checks; do
  start=$(date +%s)
  python3 $p.py > /work/out/$p.got
  echo "$p.py: $(( $(date +%s) - start )) s, diff against $p.out:"
  diff $p.out /work/out/$p.got && echo "  identical"
done
