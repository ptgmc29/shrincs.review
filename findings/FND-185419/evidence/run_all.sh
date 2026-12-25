#!/bin/sh
# Reproduces every result in findings/FND-185419 (run inside a --network none container with the
# pinned tree at /work/src). Prints toolchain, blob hashes, then the three experiments.
cd /work
echo "== toolchain"; uname -m; gcc --version | head -1; clang --version | head -1
echo "== pinned blobs (git hash-object)"
for p in p521/src/field_21x25_impl.h src/util.h p521/src/field_impl.h p521/README.md; do echo "$p $(git hash-object src/$p)"; done
echo "== 1. native aarch64, all registers (16 inputs per build; pin, mutant without L67)"
sh harness/run.sh
echo "== 2. aarch64 with registers reserved (mid: 17 reserved, x86-64-like; low: 22 reserved, gcc only); ctl = normalize not called"
CCS=gcc sh harness/run_fixed.sh; FIXES=mid CCS=clang sh harness/run_fixed.sh
echo "== 3. clang -S of wrap_normalize per target (hosted mode, minimal libc declaration shims)"
sh harness/asm.sh
