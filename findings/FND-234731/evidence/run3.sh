#!/bin/sh
# Control where the defect is absent: two fresh copies of the pinned tree with words.rs codes offset by 2
# before the fourth power (smallest values 16, 81, 256: no dense cluster), rebuilt for wasm32; then the
# pinned vectors test natively on the unmodified and the fixed tree (no-default-features: portable path only).
set -u
V=$(rustc +$SR_NIGHTLY --print sysroot)/lib/rustlib/src/rust/library/vendor
for k in 1 2; do
  R=/build/fix$k; rm -rf $R && mkdir -p $R && cp -a /work/cn/notes/000002-fast-p521-p384/code/small $R/fastp
  cd $R/fastp && cp /work/repro/words-fix.patch . && patch -p0 < words-fix.patch > /dev/null && echo "fix$k patched: $(grep -c '+ 2).pow(4)' rust/src/words.rs) lines"
  mkdir -p $R/wrap && cp -a /work/repro/wrap/. $R/wrap/ && sed -i "s#/build/fastp#$R/fastp#" $R/wrap/Cargo.toml
  ( cd $R/wrap && CARGO_TARGET_DIR=/build/t-fix$k timeout 1500 cargo +$SR_NIGHTLY build --offline \
      --config "source.vendored-sources.directory=\"$V\"" --release -Zbuild-std=std,panic_abort --target wasm32-unknown-unknown ) > /work/logs/build-fix$k.log 2>&1
  echo "== fix$k build exit=$?"
  cp /build/t-fix$k/wasm32-unknown-unknown/release/wrap.wasm /work/repro/out/wrap-fix$k.wasm
  python3 /work/repro/wasmops.py /work/repro/out/wrap-fix$k.wasm | grep -E "^(instructions|FP|SIMD)"
  echo "-- br_table in words::steps:"; python3 /work/repro/brtable.py /work/repro/out/wrap-fix$k.wasm 5words5steps; echo "-- end"
done
for tree in /build/clean/fastp /build/fix1/fastp; do
  ( cd $tree && CARGO_TARGET_DIR=/build/t-test timeout 1700 cargo test --offline --release --no-default-features --test vectors ) > /work/tests/vectors-$(basename $(dirname $tree)).log 2>&1
  echo "== vectors on $tree exit=$?"; grep -E "^test |test result" /work/tests/vectors-$(basename $(dirname $tree)).log
done
