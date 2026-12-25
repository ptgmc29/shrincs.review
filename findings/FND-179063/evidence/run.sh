#!/bin/sh
# Usage: run.sh <variant>. Copies the pinned tree, applies one mutation, runs the shipped
# lib tests and the probe. Runs only inside the --network none container.
set -u
export PATH=/work/toolchain/rust/bin:$PATH CARGO_HOME=/work/cargo-home CARGO_BUILD_JOBS=2 CARGO_TARGET_DIR=/work/target-$1
v=$1; d=/work/var/$v
rm -rf "$d"; mkdir -p /work/var; cp -a /work/repo "$d"; cp /work/probe/mr_vector_probe.rs "$d/tests/"
f="$d/src/descriptor/mr.rs"
case $v in
  pinned) ;;
  m1-leafver)  # leaf hashes with the taproot leaf version 0xc0 instead of 0xc2/0xc4
    sed -i 's|TapLeafHash::from_script(&self.encode(), self.leaf_version().to_leaf_version())|TapLeafHash::from_script(\&self.encode(), LeafVersion::TapScript)|' "$f" ;;
  m2-regtest)  # regtest addresses encoded with the testnet prefix
    sed -i 's|Address::from_witness_program(self.witness_program(), network)|Address::from_witness_program(self.witness_program(), if network == Network::Regtest { Network::Testnet } else { network })|' "$f" ;;
  m3-shared)   # to_leaf_version returns the taproot leaf version for both P2MR versions
    sed -i 's|LeafVersion::from_consensus(self.to_consensus()).expect("valid future leaf versions")|LeafVersion::TapScript|' "$f" ;;
  c1-v3)       # control: witness version 3 instead of 2
    sed -i 's|WitnessProgram::new(WitnessVersion::V2, self.merkle_root|WitnessProgram::new(WitnessVersion::V3, self.merkle_root|' "$f" ;;
esac
echo "== $v: diff lines vs pinned: $(diff /work/repo/src/descriptor/mr.rs "$f" | grep -c '^[<>]')"
cd "$d"
cargo test --offline --lib -q 2>&1 | grep -E "^test result|panicked|FAILED|error(\[|:)" | head -12
echo "-- probe"
cargo test --offline --test mr_vector_probe -- --nocapture 2>&1 | grep -E "RUST |^test result|panicked|left:|right:|error(\[|:)" | head -12
