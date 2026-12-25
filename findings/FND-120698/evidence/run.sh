#!/bin/sh
# Builds and runs scan_output_overlap.c against a checkout of
# rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258.
# Usage: ./run.sh /path/to/libsecp521r1
# The test program is started through nonet (denies socket system calls).
set -eu
L="$1"
F="-g -std=gnu99 -Wno-unused-function -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ -I$L/p521/include -I$L/p521/src -I$L/src"
T="$L/p521/src/precomputed_ecmult.c $L/p521/src/precomputed_ecmult_gen.c"
gcc -O1 nonet.c -o nonet
for cfg in "-O2" "-O0" "-O3" "-O2 -DUSE_FORCE_WIDEMUL_INT64"; do
    echo "=== gcc $cfg"
    gcc $cfg $F scan_output_overlap.c $T -o scan_output_overlap
    ./nonet ./scan_output_overlap
    echo "exit status: $?"
done
