#!/bin/sh
# Reproduce the key observation of FND-183197 (compile only; no linking or execution).
# Requires: clang 21.1.8 with PowerPC and Thumb-6M backends, git, python3.
# 1. Obtain rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258
#    (e.g. gh api repos/rbitcoin-org/libsecp521r1/tarball/5576d1da62415864b2046e0e208ad63f89d95258 | tar xz).
# 2. Put h_nz.c (from this directory) in p521/src/ and run from the repository root:
#    INC="-I. -Isrc -Ip521/src -Ip521/include"
#    clang --target=powerpc-unknown-linux-gnu -mcpu=ppc $INC -std=c89 -ffreestanding \
#          -DUSE_FORCE_WIDEMUL_INT128_STRUCT -O2 -S p521/src/h_nz.c -o ppc32-9x58-O2.s
#    clang --target=thumbv6m-none-eabi -mcpu=cortex-m0 $INC -std=c89 -ffreestanding \
#          -DUSE_FORCE_WIDEMUL_INT128_STRUCT -O2 -S p521/src/h_nz.c -o thumbv6m-9x58-O2.s
#    clang --target=powerpc-unknown-linux-gnu -mcpu=ppc $INC -std=c89 -ffreestanding \
#          -DUSE_FORCE_WIDEMUL_INT64 -O2 -S p521/src/h_nz.c -o ppc32-21x25-O2.s
# 3. Inspect the p521_fe_impl_normalizes_to_zero body in each .s:
#    awk '/^p521_fe_impl_normalizes_to_zero:/{f=1} f{print} f&&/^\.Lfunc_end/{exit}' ppc32-9x58-O2.s
# Expected: ppc32-9x58-O2.s has crnor 20, 6, 2 followed by bc 12, 20 over li 3, 1;
#           thumbv6m-9x58-O2.s has zero conditional branches and uses rsbs/adcs pairs.
# A minimal freestanding stdio/stdlib/string/limits.h stub directory is needed for
# cross targets without libc; only declarations are provided, no semantics change.
