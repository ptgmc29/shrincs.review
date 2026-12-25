#!/bin/sh
# Runs inside a fresh --network none container with the pinned rust-miniscript-dev tree at
# /vendor/miniscript-12.3.8 (blobs checked below) and crates vendored for offline cargo.
# Usage: sh run.sh   (writes the two variants' output to stdout)
set -u
SRC=/vendor/miniscript-12.3.8
for f in src/descriptor/mr.rs src/descriptor/mux.rs src/descriptor/mod.rs src/descriptor/key.rs src/expression/mod.rs; do
  echo "blob $f $(git hash-object $SRC/$f)"
done
rm -rf /build/v-pinned /build/v-mutant
cp -a $SRC /build/v-pinned
cp -a $SRC /build/v-mutant
# Mutant: the three mr() key parsers stop copying the rejected text into the error.
sed -i 's/invalid x-only secp256k1 public key `{}`", s/invalid x-only secp256k1 public key"/; s/invalid P-521 public key `{}`", s/invalid P-521 public key"/' /build/v-mutant/src/descriptor/mr.rs
sed -i 's/invalid SHRINCS public key `{}`", s/invalid SHRINCS public key"/' /build/v-mutant/src/descriptor/mux.rs
echo "mutant diff lines: $(diff -r $SRC/src /build/v-mutant/src | grep -c '^>')"
for v in pinned mutant; do
  rm -rf /build/probe-$v; cp -a /work/probe /build/probe-$v
  sed -i "s#path = \"/build/ms\"#path = \"/build/v-$v\"#" /build/probe-$v/Cargo.toml
  echo "=== variant $v ==="
  (cd /build/probe-$v && cargo run --offline -q 2>&1; echo "exit=$?")
done
