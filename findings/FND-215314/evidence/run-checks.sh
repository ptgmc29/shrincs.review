#!/bin/sh
# Control mutation and pinned plan tests, run inside sr-task-962075.
set -u
rm -rf /build/rmd-mut /build/rmd-t
cp -a /build/rmd /build/rmd-mut
# Mutation: a no-std-only change to Plan::witness_size.
sed -i 's|    pub fn witness_size(&self) -> usize {|    pub fn witness_size(\&self) -> usize {\n        #[cfg(not(feature = "std"))]\n        { return 1; }|' /build/rmd-mut/src/plan.rs
git -C /build/rmd-mut diff --stat
cd /work/repro/h-nostd-mut && cargo build --offline 2>&1 | grep -E "^error" ; /build/target/debug/h-nostd-mut > /work/repro/out-nostd-mut.txt 2>&1
echo "mutant vs std: $(diff /work/repro/out-std.txt /work/repro/out-nostd-mut.txt | grep -c '^>') differing lines"
diff /work/repro/out-std.txt /work/repro/out-nostd-mut.txt | head -4
# Pinned unit tests of the planner, both feature sets (copy without workspace and serde_test).
cp -a /build/rmd /build/rmd-t
cd /build/rmd-t && sed -i '/^\[workspace\]/,$d; /^serde_test/d' Cargo.toml
echo "== cargo test std"; cargo test --offline --lib plan:: 2>&1 | grep -E "^test |test result|^error" 
echo "== cargo test no-std"; cargo test --offline --no-default-features --features no-std --lib plan:: 2>&1 | grep -E "^test |test result|^error"
echo "== lib check no-std"; cargo check --offline --no-default-features --features no-std --lib 2>&1 | tail -2
