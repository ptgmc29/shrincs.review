#!/bin/sh
# run.sh <path to a checkout of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258>
# Builds the two programs of this directory against that source under several compiler settings and
# prints what each finds. Nothing is downloaded; every build and run goes through ./nonet, which
# refuses socket creation (seccomp), so the work stays offline.
set -e
LIB=${1:?usage: run.sh <libsecp521r1 checkout>}
P=$LIB/p521
HERE=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d)
cc -O2 -o "$W/nonet" "$HERE/nonet.c"
N="$W/nonet"
INC="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_ECDH -DENABLE_MODULE_HD -I$P/include -I$P/src -I$LIB/src"
TABLES="$P/src/precomputed_ecmult.c $P/src/precomputed_ecmult_gen.c"
echo "source: $(git -C "$LIB" rev-parse HEAD)"
echo "machine: $(uname -sm)"; gcc --version | head -1; clang --version | head -1
echo
echo "##### 1. p521_keccak_f1600 alone (perm_only.c)"
for cfg in "gcc -O0" "gcc -O1" "gcc -O2" "gcc -Os" "gcc -O3" "gcc -O3 -fno-tree-vectorize" "gcc -O3 -fno-unroll-loops -fno-peel-loops" \
           "clang -O0" "clang -O1" "clang -O2" "clang -Os" "clang -O3" "clang -O3 -fno-vectorize -fno-slp-vectorize" "clang -O3 -fno-unroll-loops"; do
  $N $cfg -w $INC "$HERE/perm_only.c" $TABLES -o "$W/perm"
  echo "--- $cfg"; $N "$W/perm"
done
echo
echo "##### 2. public functions (shake_residue.c)"
for cfg in "gcc -O0" "gcc -O1" "gcc -O2" "gcc -Os" "gcc -O3" "gcc -O3 -fno-tree-vectorize" "gcc -O3 -flto" "gcc -O3 -march=native" \
           "gcc -O3 -DUSE_FORCE_WIDEMUL_INT64" "clang -O0" "clang -O1" "clang -O2" "clang -Os" "clang -O3"; do
  $N $cfg -w $INC "$HERE/shake_residue.c" $TABLES -o "$W/sr"
  echo "--- $cfg"; $N "$W/sr"
done
echo
echo "##### 3. two changes that were tried (experiments, not reviewed patches)"
echo "--- gcc -O3, with p521_keccak_f1600 alone compiled at O2 (function attribute added in a scratch copy)"
cp -r "$P" "$W/p521"
sed -i 's/^static void p521_keccak_f1600(uint64_t st\[25\]) {$/__attribute__((optimize("O2"))) static void p521_keccak_f1600(uint64_t st[25]) {/' "$W/p521/src/shake256_impl.h"
grep -c 'optimize("O2")' "$W/p521/src/shake256_impl.h" | sed 's/^/lines changed in the scratch copy: /'
$N gcc -O3 -w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_ECDH -DENABLE_MODULE_HD -I$W/p521/include -I$W/p521/src -I$LIB/src "$HERE/shake_residue.c" $W/p521/src/precomputed_ecmult.c $W/p521/src/precomputed_ecmult_gen.c -o "$W/sr"
$N "$W/sr"
echo "--- clang -O3 -fno-unroll-loops, unchanged source"
$N clang -O3 -fno-unroll-loops -w $INC "$HERE/shake_residue.c" $TABLES -o "$W/sr"
$N "$W/sr"
echo
echo "##### 4. shape of the compiled p521_keccak_f1600 (objdump of perm_only.c built with gcc)"
for O in -O2 -O3; do
  $N gcc $O -w $INC -c "$HERE/perm_only.c" -o "$W/perm.o"
  objdump -d --no-show-raw-insn "$W/perm.o" | awk '/^[0-9a-f]+ <p521_keccak_f1600>:/{f=1; next} f && /^[0-9a-f]+ <.*>:/{f=0} f' > "$W/kf.txt"
  echo "gcc $O: instructions=$(grep -c ':' "$W/kf.txt") jumps=$(grep -cE '[[:space:]]j[a-z]+ ' "$W/kf.txt") stores to stack slots=$(grep -cE 'mov +%r[a-z0-9]+,-?(0x)?[0-9a-f]*\(%rsp\)' "$W/kf.txt") distinct slots=$(grep -oE 'mov +%r[a-z0-9]+,-?(0x)?[0-9a-f]*\(%rsp\)' "$W/kf.txt" | grep -oE '[-0-9a-fx]*\(%rsp\)' | sort -u | wc -l)"
done
rm -rf "$W"
