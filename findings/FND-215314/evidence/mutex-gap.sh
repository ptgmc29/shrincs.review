#!/bin/sh
# Coverage check: make the no-std Mutex::lock panic, then run (a) every pinned
# test target with --no-default-features --features no-std, and (b) the harness
# built against the mutant with no-std. Run inside sr-task-962075.
set -u
rm -f /build/target/debug/h-mx /build/target/debug/h-mxs
SRC=${1:-/build/rmd}
rm -rf /build/rmd-mx /build/rmd-mxt
cp -a "$SRC" /build/rmd-mx
# Mutation of src/lib.rs: the dummy no_std Mutex panics on every lock.
sed -i 's|                Ok(MutexGuard { lock: self.inner.borrow_mut() })|                { let _ = \&self.inner; panic!("no-std Mutex::lock reached") }|' /build/rmd-mx/src/lib.rs
git -C /build/rmd-mx diff | grep '^[-+] ' 
cp -a /build/rmd-mx /build/rmd-mxt
cd /build/rmd-mxt && sed -i '/^\[workspace\]/,$d; /^serde_test/d' Cargo.toml
echo "== all pinned tests (lib, doc), no-std, mutant Mutex"
cargo test --offline --no-default-features --features no-std 2>&1 | grep -E "test result|panicked|FAILED|^error" 
echo "== control: same mutant, harness built no-std"
mkdir -p /build/hmx && sed 's#/build/rmd"#/build/rmd-mx"#; s/h-nostd/h-mx/g' /work/repro/h-nostd/Cargo.toml > /build/hmx/Cargo.toml
sed -i 's#\.\./harness/src/main.rs#/work/repro/harness/src/main.rs#' /build/hmx/Cargo.toml
cd /build/hmx && cargo build --offline 2>&1 | grep -E "^error"; /build/target/debug/h-mx > /build/hmx/out.txt 2>&1; echo "harness exit $?"; grep -m1 -B1 "panicked" /build/hmx/out.txt; tail -1 /build/hmx/out.txt
echo "== control: same mutant, harness built std"
mkdir -p /build/hmxs && sed 's#/build/rmd"#/build/rmd-mx"#; s/h-std/h-mxs/g' /work/repro/h-std/Cargo.toml > /build/hmxs/Cargo.toml
sed -i 's#\.\./harness/src/main.rs#/work/repro/harness/src/main.rs#' /build/hmxs/Cargo.toml
cd /build/hmxs && cargo build --offline 2>&1 | grep -E "^error"; /build/target/debug/h-mxs > /build/hmxs/out.txt 2>&1; echo "harness exit $?"; cmp /build/hmxs/out.txt /work/repro/out-std.txt && echo "std output unchanged"
