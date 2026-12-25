#!/bin/sh
# build.sh -- builds the three variants. Usage: build.sh <pristine-tree> <fix-tree> <log-tree>
# Each tree is a checkout of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258
# (fix-tree and log-tree with the changes described in README.txt applied).
set -e
PRISTINE=$1; FIX=$2; LOG=$3
DEFS="-DUSE_FORCE_WIDEMUL_INT64 -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_SILENTPAYMENTS"
LIBFL="${OPT:--O2} -std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function $DEFS"   # the library Makefile's flags
inc() { echo "-I$1/p521/include -I$1/p521/src -I$1/src"; }
lib() { # tree outdir
    mkdir -p "$2"
    ${CC:-cc} $LIBFL $(inc "$1") -c "$1/p521/src/secp521r1.c" -o "$2/secp521r1.o"
    ${CC:-cc} $LIBFL $(inc "$1") -c "$1/p521/src/precomputed_ecmult.c" -o "$2/pre.o"
    ${CC:-cc} $LIBFL $(inc "$1") -c "$1/p521/src/precomputed_ecmult_gen.c" -o "$2/pregen.o"
}
tu() { # tree out extra...
    t=$1; o=$2; shift 2
    ${CC:-cc} ${OPT:--O2} -D_GNU_SOURCE -std=gnu99 -Wall -Wextra -Wno-unused-function -Wno-long-long $DEFS $(inc "$t") "$@" poc_t21.c "$t/p521/src/precomputed_ecmult.c" "$t/p521/src/precomputed_ecmult_gen.c" -o "$o"
}
lib "$PRISTINE" lib_pristine
lib "$FIX" lib_fix
tu "$PRISTINE" poc_field_pristine
tu "$FIX" poc_field_fix
tu "$LOG" poc_recorder -DPOC_LOGGING
for v in pristine fix; do
    ${CC:-cc} ${OPT:--O2} -D_GNU_SOURCE -Wall -Wextra -I"$PRISTINE/p521/include" poc_api.c lib_$v/secp521r1.o lib_$v/pre.o lib_$v/pregen.o -o poc_api_$v
done
