#!/bin/sh
# Builds and runs fe_inv_stack.c against a checkout of
# rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258.
# Usage: sh run.sh /path/to/libsecp521r1
# The test program is started through nonet (denies socket system calls).
set -eu
L="$1"
F="-g -std=gnu99 -Wno-unused-function -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ -I$L/p521/include -I$L/p521/src -I$L/src"
T="$L/p521/src/precomputed_ecmult.c $L/p521/src/precomputed_ecmult_gen.c"
gcc -O1 nonet.c -o nonet
for cc in gcc clang; do for w in "" "-DUSE_FORCE_WIDEMUL_INT64"; do for o in -O0 -O1 -O2 -O3 -Os; do
    $cc $o $w $F fe_inv_stack.c $T -o fe_inv_stack 2>/dev/null
    printf '%-5s %-3s %-26s ' "$cc" "$o" "${w:-128-bit}"
    ./nonet ./fe_inv_stack
done; done; done
