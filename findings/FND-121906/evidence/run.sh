#!/bin/sh
# run.sh <path to a checkout of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258>
# Counts how often the library's fuzz harness (p521/fuzz/fuzz_p521.c, unmodified) calls each function
# it is meant to exercise, in the two ways the library's CI runs it: the standalone runner
# (make check-fuzz, 4000 fixed inputs) and libFuzzer with -runs=5000 -max_len=256 (make fuzz-libfuzzer).
# Call counts come from clang's source-based coverage. Nothing is downloaded; every compiler and
# program runs through ./nonet, which refuses socket creation (seccomp).
set -e
LIB=${1:?usage: run.sh <libsecp521r1 checkout>}
P=$LIB/p521
HERE=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d)
cc -O2 -o "$W/nonet" "$HERE/nonet.c"
N="$W/nonet"
PD=$(command -v llvm-profdata || command -v llvm-profdata-19)
MODS="-DENABLE_MODULE_ECDH -DENABLE_MODULE_RECOVERY -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG -DENABLE_MODULE_MUSIG -DENABLE_MODULE_SILENTPAYMENTS -DENABLE_MODULE_ELLSQ"
COMMON="-O1 -w -fprofile-instr-generate -fcoverage-mapping -DECMULT_WINDOW_SIZE=13 $MODS -DSECP521R1_STATIC -I$P/include -I$P/src -I$LIB/src"
SRC="$P/fuzz/fuzz_p521.c $P/src/secp521r1.c $P/src/precomputed_ecmult.c $P/src/precomputed_ecmult_gen.c"
FUNCS="LLVMFuzzerTestOneInput secp521r1_ec_pubkey_parse secp521r1_ec_pubkey_serialize secp521r1_schnorrsig_verify secp521r1_adaptor_preverify p521_schnorr_challenge p521_schnorr_verify_equation p521_ecmult_verify_antipa secp521r1_hd_xpriv_parse secp521r1_hd_xpriv_serialize secp521r1_hd_xpub_parse secp521r1_hd_xpub_serialize secp521r1_silentpayments_recipient_label_parse secp521r1_silentpayments_recipient_label_serialize secp521r1_silentpayments_recipient_scan_outputs"
counts() { for f in $FUNCS; do c=$($N "$PD" show --function="$f" "$1" 2>/dev/null | grep -m1 "Function count" | awk '{print $3}'); printf '  %-52s %s\n' "$f" "${c:-0}"; done; }
echo "source: $(git -C "$LIB" rev-parse HEAD)"; clang --version | head -1
echo
echo "##### 1. standalone runner (as make check-fuzz builds it, -DFUZZ_STANDALONE), 4000 fixed inputs"
$N clang $COMMON -DFUZZ_STANDALONE $SRC -o "$W/sa"
( cd "$W" && LLVM_PROFILE_FILE=sa.profraw $N ./sa | tail -1 )
$N "$PD" merge -o "$W/sa.profdata" "$W/sa.profraw"; counts "$W/sa.profdata"
$N clang $COMMON -fsanitize=fuzzer $SRC -o "$W/lf"
for seed in 1 2 3 4 5; do
  echo
  echo "##### 2. libFuzzer, -runs=5000 -max_len=256 (the Makefile's fuzz-libfuzzer setting), -seed=$seed"
  ( cd "$W" && LLVM_PROFILE_FILE=lf.profraw $N ./lf -runs=5000 -max_len=256 -seed=$seed > lf.log 2>&1 )
  $N "$PD" merge -o "$W/lf.profdata" "$W/lf.profraw"; counts "$W/lf.profdata"
done
for runs in 100000 2000000; do
  echo
  echo "##### 3. libFuzzer, -runs=$runs -max_len=256 -seed=1 (for comparison)"
  ( cd "$W" && LLVM_PROFILE_FILE=lf.profraw $N ./lf -runs=$runs -max_len=256 -seed=1 > lf.log 2>&1 )
  $N "$PD" merge -o "$W/lf.profdata" "$W/lf.profraw"; counts "$W/lf.profdata"
done
rm -rf "$W"
