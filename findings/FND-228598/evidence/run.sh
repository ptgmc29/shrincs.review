#!/usr/bin/env bash
# Repro for: hashsig.cpp encode() checks too few zero bits when l*log2(w) <= 96 (WOTS+C, sum > 0).
# Usage: bash run.sh /path/to/crypto-notes   (checked out at a9d52cd52f439085d5bcb306a8c318cd258878e9)
set -u
NOTE="$1/notes/000011-bitcoin-upgrade/scripts/frontier"
W=$(mktemp -d)
g++ -O2 -w -mavx2 "$NOTE/hashsig.cpp" -o "$W/hashsig"
g++ -O1 -g -w -mavx2 -fsanitize=undefined -fno-sanitize-recover=all "$NOTE/hashsig.cpp" -o "$W/hashsig_ubsan"
echo "g++: $(g++ --version | head -1)"
for set in "8 2 16 20 150 8 512 0" "8 2 16 24 180 8 512 0" "8 2 256 12 1530 8 512 0" "41 5 32 24 386 11 81920 111"; do
  echo "== h d w l sum k t m = $set"
  start=$(date +%s.%N); timeout 120 "$W/hashsig" vector $set > "$W/v.hex"; echo "C signer rc=$? in $(echo "$(date +%s.%N) - $start" | bc) s"
  timeout 120 "$W/hashsig" count $set > /dev/null; echo "C count mode (asserts C verify accepts) rc=$?"
  python3 -I "$(dirname "$0")/check.py" "$NOTE" "$W/v.hex" $set
  timeout 120 "$W/hashsig_ubsan" vector $set 2>&1 >/dev/null | head -1
  timeout 300 "$W/hashsig" test $set > /dev/null 2>&1; echo "C test mode rc=$?"
done
