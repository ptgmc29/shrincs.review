#!/bin/sh
# TASK-045388 sandbox job. Phase 1 (online, done by the el-sandbox-cargo wrapper before this script):
# `cargo fetch` for the wallet driver; no package code runs there. Everything below is phase 2: offline.
# Usage inside the job: sh run.sh
set -u
OUT=out
mkdir -p "$OUT"
t0=$(date +%s)
st=0
echo "== start $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "== harness files (sha256)"
sha256sum gen_vectors.py check_indexes.py merge_results.py node_verify.cpp src/main.rs Cargo.toml Cargo.lock run.sh
echo "== tools"; python3 --version; g++ --version | head -1; rustc --version; cargo --version; uname -m; nproc

echo "== pinned file check (git blob ids of every copied upstream file)"
python3 -I - <<'EOF' || exit 10
import hashlib, sys
bad = n = 0
for line in open("pins.txt", encoding="ascii"):
    blob, path, src = line.split()
    data = open(path, "rb").read()
    have = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    n += 1
    if have != blob:
        bad += 1; print("BLOB MISMATCH", path, have, blob)
print(f"checked {n} files, mismatches {bad}")
sys.exit(1 if bad else 0)
EOF

echo "== build node driver (shrincs.cpp + sha256.cpp from d8b78453, portable SHA-256, asserts on)"
g++ -std=c++20 -O2 -Wall -DDISABLE_OPTIMIZED_SHA256 -Iupstream/node/src -o node-verify \
    node_verify.cpp upstream/node/src/crypto/shrincs.cpp upstream/node/src/crypto/sha256.cpp 2>&1 | tail -20
[ -x node-verify ] || { echo "node build failed"; exit 11; }
echo "node-verify sha256 $(sha256sum node-verify | cut -c1-16)"

echo "== build wallet driver (bdk_shrincs 88a2202a, release + debug-assertions + overflow-checks, offline)"
cargo build -q --release --offline --locked 2>&1 | tail -20
W=${CARGO_TARGET_DIR:-$PWD/target}/release/digest-layer-driver
[ -x "$W" ] || { echo "wallet build failed"; exit 12; }
echo "resolved crates:"; grep -A1 '^name = ' Cargo.lock | grep -v '^--' | paste - - | sed 's/name = //; s/version = //'

echo "== generate (impl/shrincs.py aba7b302): grind, sign, mutate"
t=$(date +%s)
python3 -I gen_vectors.py gen upstream/bip/impl/shrincs.py "$OUT" || { echo "generator failed"; exit 13; }
echo "generate took $(( $(date +%s) - t ))s"

echo "== verdicts"
t=$(date +%s); python3 -I gen_vectors.py verify upstream/bip/impl/shrincs.py "$OUT"; echo "impl verify exit $? in $(( $(date +%s) - t ))s"
t=$(date +%s); ./node-verify < "$OUT/vectors.tsv" > "$OUT/node.tsv"; echo "node exit $? in $(( $(date +%s) - t ))s"
t=$(date +%s); "$W" < "$OUT/vectors.tsv" > "$OUT/wallet.tsv"; echo "wallet exit $? in $(( $(date +%s) - t ))s"
echo "verdict lines: impl $(wc -l < "$OUT/py.tsv") node $(wc -l < "$OUT/node.tsv") wallet $(wc -l < "$OUT/wallet.tsv") of $(wc -l < "$OUT/vectors.tsv")"

echo "== independent index checker (stdlib, no implementation imported)"
python3 -I check_indexes.py "$OUT/vectors.base.jsonl" || st=4

echo "== results table (expected column is never edited; any DIVERGENCE goes to a finding)"
python3 -I merge_results.py "$OUT"; m=$?
[ $m = 0 ] || st=$m
python3 -I check_indexes.py "$OUT/vectors.jsonl" > /dev/null || st=4

echo "== files"
for f in vectors.jsonl results.tsv; do
  echo "=====BEGIN FILE $f sha256=$(sha256sum "$OUT/$f" | cut -c1-64)====="
  cat "$OUT/$f"
  echo "=====END FILE $f====="
done
echo "=====BEGIN FILE Cargo.lock sha256=$(sha256sum Cargo.lock | cut -c1-64)====="
cat Cargo.lock
echo "=====END FILE Cargo.lock====="
echo "== done $(date -u +%Y-%m-%dT%H:%M:%SZ) total $(( $(date +%s) - t0 ))s status $st"
exit $st
