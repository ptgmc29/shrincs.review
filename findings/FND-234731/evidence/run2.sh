#!/bin/sh
# Second, clean run: fresh copy of the pinned tree (re-hashed), wasm32 whole-program build, decoder,
# br_table dump; plus a density control (-jump-table-density=40) that must remove the steps br_table.
set -u
V=$(rustc +$SR_NIGHTLY --print sysroot)/lib/rustlib/src/rust/library/vendor
rm -rf /build/clean && mkdir -p /build/clean && cp -a /work/cn/notes/000002-fast-p521-p384/code/small /build/clean/fastp
cd /build/clean/fastp && for f in rust/src/words.rs rust/src/machine.rs rust/src/other.rs rust/src/lib.rs rust/README.md; do echo "$(git hash-object $f) $f"; done
mkdir -p /build/clean/wrap && cp -a /work/repro/wrap/. /build/clean/wrap/ && sed -i 's#/build/fastp#/build/clean/fastp#' /build/clean/wrap/Cargo.toml
for v in plain density40; do
  if [ $v = density40 ]; then F="-C llvm-args=-jump-table-density=40"; else F=""; fi
  TD=/build/t-clean-$v
  ( cd /build/clean/wrap && CARGO_TARGET_DIR=$TD RUSTFLAGS="$F" timeout 1500 cargo +$SR_NIGHTLY build --offline \
      --config "source.vendored-sources.directory=\"$V\"" --release -Zbuild-std=std,panic_abort --target wasm32-unknown-unknown ) > /work/logs/build-clean-$v.log 2>&1
  echo "== $v build exit=$?"
  cp $TD/wasm32-unknown-unknown/release/wrap.wasm /work/repro/out/wrap-clean-$v.wasm
  python3 /work/repro/wasmops.py /work/repro/out/wrap-clean-$v.wasm | grep -E "^(module|function|instructions|FP|SIMD|call_indirect)"
  echo "-- br_table in words::steps:"; python3 /work/repro/brtable.py /work/repro/out/wrap-clean-$v.wasm 5words5steps; echo "-- end"
done
sha256sum /work/repro/out/wrap-base.wasm /work/repro/out/wrap-clean-plain.wasm
