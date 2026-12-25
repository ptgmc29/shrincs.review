#!/bin/sh
# run.sh SRC OUT - SRC is the p521/ directory of an unmodified libsecp521r1 checkout at commit 5576d1da...,
# OUT an empty work directory. Compiles the library object and both tables with the Makefile's flags, once per
# field and per P521_WINDOW_A, prints the frames gcc reports, and runs stack_use in both modes.
set -eu
SRC=$1; OUT=$2; HERE=$(cd "$(dirname "$0")" && pwd); CC=${CC:-gcc}
WARN="-std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function"
MODS="-DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
INC="-I$SRC/include -I$SRC/src -I$SRC/../src"
FR='^(secp521r1_schnorrsig_verify|p521_schnorr_verify_equation[.a-z0-9]*|p521_ecmult_verify_antipa|p521_coz_odd_multiples_build[.a-z0-9]*|secp521r1_ecdsa_verify|secp521r1_ecdsa_recover|p521_ecmult|secp521r1_musig_pubkey_agg|p521_ecmult_multi_simple_var[.a-z0-9]*|secp521r1_schnorrsig_sign)$'
$CC --version | head -1
for cfg in "9x58 x86-64|" "21x25 x86-64|-DUSE_FORCE_WIDEMUL_INT64" "21x25 i386|-m32"; do
  name=${cfg%%|*}; fl=${cfg#*|}; tag=$(echo "$name" | tr ' ' '_')
  $CC -O2 $WARN $fl -DECMULT_WINDOW_SIZE=13 $MODS $INC -c "$SRC/src/precomputed_ecmult.c" -o "$OUT/pre_$tag.o"
  $CC -O2 $WARN $fl -DECMULT_WINDOW_SIZE=13 $MODS $INC -c "$SRC/src/precomputed_ecmult_gen.c" -o "$OUT/gen_$tag.o"
  $CC -O2 $fl -pthread -I"$SRC/include" -c "$HERE/stack_use.c" -o "$OUT/su_$tag.o"
  for w in ${WINDOWS:-6 4 2}; do
    $CC -O2 $WARN $fl -DECMULT_WINDOW_SIZE=13 -DP521_WINDOW_A=$w $MODS $INC -fstack-usage -c "$SRC/src/secp521r1.c" -o "$OUT/lib_${tag}_$w.o"
    $CC $fl -pthread "$OUT/su_$tag.o" "$OUT/lib_${tag}_$w.o" "$OUT/pre_$tag.o" "$OUT/gen_$tag.o" -o "$OUT/stack_use_${tag}_$w"
    echo "== $name, P521_WINDOW_A=$w, $CC -O2"
    printf '  frames:'; awk -F'\t' -v re="$FR" '{n=split($1,a,":"); if (a[n] ~ re) printf " %s=%s", a[n], $2}' "$OUT/lib_${tag}_$w.su"; echo
    ${RUNNER:-} "$OUT/stack_use_${tag}_$w" paint
    ${RUNNER:-} "$OUT/stack_use_${tag}_$w" guard
  done
done
