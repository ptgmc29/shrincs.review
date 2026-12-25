#!/bin/sh
# Builds wrap (pinned fastp, whole program, fat LTO) and control for wasm32-unknown-unknown,
# baseline and with +simd128, and keeps the emitted .s of each under /work/repro/out.
set -u
V=$(rustc +$SR_NIGHTLY --print sysroot)/lib/rustlib/src/rust/library/vendor
mkdir -p /work/repro/out
for crate in wrap control; do
  for feat in base simd128; do
    if [ $feat = simd128 ]; then F="-C target-feature=+simd128"; else F=""; fi
    TD=/build/t-$crate-$feat
    rm -rf /build/$crate-$feat; cp -a /work/repro/$crate /build/$crate-$feat
    ( cd /build/$crate-$feat && CARGO_TARGET_DIR=$TD RUSTFLAGS="$F --emit=asm,llvm-ir,link" timeout 1500 cargo +$SR_NIGHTLY build --offline \
        --config "source.vendored-sources.directory=\"$V\"" --release -Zbuild-std=std,panic_abort --target wasm32-unknown-unknown ) \
        > /work/logs/build-$crate-$feat.log 2>&1
    echo "$crate $feat exit=$?"
    s=$(ls -S $TD/wasm32-unknown-unknown/release/deps/$crate-*.s 2>/dev/null | head -1)
    l=$(ls -S $TD/wasm32-unknown-unknown/release/deps/$crate-*.ll 2>/dev/null | head -1)
    [ -z "$s" ] && s=$(find $TD -name "$crate-*.s" | head -1) && l=$(find $TD -name "$crate-*.ll" | head -1)
    cp "$s" /work/repro/out/$crate-$feat.s; cp "$l" /work/repro/out/$crate-$feat.ll
    w=$(find $TD -name "$crate.wasm" | head -1); [ -n "$w" ] && cp "$w" /work/repro/out/$crate-$feat.wasm
  done
done
