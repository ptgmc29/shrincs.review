#!/bin/sh
# run.sh <path to a checkout of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258>
# Part 1: per-function stack frames as gcc reports them (-fstack-usage), the README's own method.
# Part 2: deepest stack use of public calls, measured by running each call on a marked stack.
# Nothing is downloaded; compilers and test programs run through ./nonet, which refuses socket
# creation (seccomp, x86-64 and i386), so the work stays offline. Needs gcc with -m32 support.
set -e
LIB=${1:?usage: run.sh <libsecp521r1 checkout>}
P=$LIB/p521
HERE=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d)
cc -O2 -o "$W/nonet" "$HERE/nonet.c"
N="$W/nonet"
INC="-I$P/include -I$P/src -I$LIB/src"
ALLMODS="-DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
echo "source: $(git -C "$LIB" rev-parse HEAD)"
echo "machine: $(uname -sm)"; gcc --version | head -1
echo
echo "##### 1. frames in bytes, gcc -O2 -fstack-usage (function names as gcc emits them)"
for WA in 6 4; do for G in 13 17; do
  for B in "x86-64 9x58|" "x86-64 21x25|-DUSE_FORCE_WIDEMUL_INT64" "i386 21x25|-m32"; do
    name=${B%%|*}; flag=${B##*|}
    ( cd "$W" && $N gcc -std=c89 -w -O2 -fstack-usage $ALLMODS $INC $flag -DP521_WINDOW_A=$WA -DECMULT_WINDOW_SIZE=$G -c "$P/src/secp521r1.c" -o o.o )
    printf '%s, P521_WINDOW_A=%s, ECMULT_WINDOW_SIZE=%s:' "$name" "$WA" "$G"
    for f in p521_ecmult p521_ecmult_verify_antipa p521_schnorr_verify_equation.part.0 secp521r1_schnorrsig_verify secp521r1_schnorrsig_sign secp521r1_adaptor_preverify secp521r1_adaptor_presign; do
      v=$(awk -F'\t' -v f="$f" '{n=split($1,a,":"); if (a[n]==f) print $2}' "$W/o.su" | head -1)
      printf ' %s=%s' "$f" "${v:-inlined}"
    done
    echo
  done
done; done
echo
echo "##### 2. deepest stack use of public calls, gcc -O2, ECMULT_WINDOW_SIZE=13 (stack_depth.c)"
for WA in 6 4 2; do
  for B in "x86-64 9x58|" "x86-64 21x25|-DUSE_FORCE_WIDEMUL_INT64" "i386 21x25|-m32"; do
    name=${B%%|*}; flag=${B##*|}
    $N gcc -w -pthread -O2 $flag -DP521_WINDOW_A=$WA -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG $INC "$HERE/stack_depth.c" "$P/src/precomputed_ecmult.c" "$P/src/precomputed_ecmult_gen.c" -o "$W/sd"
    echo "--- $name, P521_WINDOW_A=$WA"; $N "$W/sd"
  done
done
rm -rf "$W"
