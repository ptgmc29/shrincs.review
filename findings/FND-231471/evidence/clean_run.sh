#!/bin/sh
# Second run from a clean copy of the pinned tree: extract anew, make only the two build-config edits the
# offline image needs (drop workspace members bitcoind-tests/fuzz and the unvendored dev-dependency
# serde_test, and the bip-174 test that needs it), copy in only the repro test, then run baseline and mutant.
set -e
export CARGO_TARGET_DIR=/build/target-clean; rm -rf $CARGO_TARGET_DIR
rm -rf /work/ms2
cp -a /usr/local/cargo/git/checkouts/rust-miniscript-dev-a4f5a0aa07f68cc3/5365f5e /work/ms2
cd /work/ms2
sed -i 's/^members = \["bitcoind-tests", "fuzz"\]/members = []/; s/^exclude = \["embedded"\]/exclude = ["embedded", "bitcoind-tests", "fuzz"]/; /^serde_test = /d' Cargo.toml
rm -f tests/bip-174.rs
cp /work/repro/mr_lift.rs tests/mr_lift.rs
echo "pinned bitcoind-tests/tests/test_desc.rs mentions lift: $(grep -c 'lift' bitcoind-tests/tests/test_desc.rs)"
echo "== baseline"
cargo test --offline -j2 --lib 2>&1 | grep -E 'test result'
cargo test --offline -j2 --test mr_lift 2>&1 | grep -E 'test result'
echo "== mutant: Policy::Trivial -> Policy::Unsatisfiable in Mr::lift (src/descriptor/mr.rs:1127)"
sed -i '1122,1132s/Arc::new(Policy::Trivial)/Arc::new(Policy::Unsatisfiable)/' src/descriptor/mr.rs
grep -n 'Policy::Unsatisfiable' src/descriptor/mr.rs
cargo test --offline -j2 --lib 2>&1 | grep -E 'test result'
cargo test --offline -j2 --test mr_lift 2>&1 | grep -E 'test result' || true
