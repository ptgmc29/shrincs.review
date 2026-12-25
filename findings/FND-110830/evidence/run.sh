#!/bin/sh
# run.sh <pristine-tree> <workdir>: for one compiler setting (CC, OPT, WIDE) build the library object with the
# library's own flags and the scanner, and run it.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); T=$1; W=$2; mkdir -p "$W"
DEFS="-DECMULT_WINDOW_SIZE=13 $WIDE"
INC="-I$T/p521/include -I$T/p521/src -I$T/src"
LIBFL="${OPT:--O2} -std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function $DEFS"
${CC:-cc} $LIBFL $INC -c "$T/p521/src/secp521r1.c" -o "$W/lib.o"
${CC:-cc} $LIBFL $INC -c "$T/p521/src/precomputed_ecmult.c" -o "$W/pre.o"
${CC:-cc} $LIBFL $INC -c "$T/p521/src/precomputed_ecmult_gen.c" -o "$W/pregen.o"
${CC:-cc} ${OPT:--O2} -D_GNU_SOURCE -Wall -Wextra -I"$T/p521/include" "$HERE/scan_seckey_api.c" "$W/lib.o" "$W/pre.o" "$W/pregen.o" -o "$W/scan"
echo "===== ${CC:-cc} ${OPT:--O2} ${WIDE:-(128-bit build)}"
"${NONET:-env}" "$W/scan"
