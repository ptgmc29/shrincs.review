#!/usr/bin/env bash
set -euo pipefail
REPO="${1:-/tmp/src/libsecp521r1}"
OUT="/tmp/adaptor_poc/evidence_out"
mkdir -p "$OUT"

echo "Commit: $(git -C "$REPO" rev-parse HEAD)"
echo "Clang:  $(clang --version | head -n 1)"
echo "Blobs:"
echo "  p521/src/modules/schnorrsig/main_impl.h: $(git -C "$REPO" rev-parse HEAD:p521/src/modules/schnorrsig/main_impl.h)"
echo "  p521/src/ctime_tests.c:                  $(git -C "$REPO" rev-parse HEAD:p521/src/ctime_tests.c)"

for opt in -Oz -Os -O2; do
  clang --target=thumbv6m-none-eabi -mcpu=cortex-m0 -std=c89 -ffreestanding "$opt" \
    -DUSE_FORCE_WIDEMUL_INT64 -DSECP521R1_STATIC \
    -DENABLE_MODULE_EXTRAKEYS=1 -DENABLE_MODULE_SCHNORRSIG=1 \
    -isystem /usr/include/newlib \
    -I"$REPO/p521/include" -I"$REPO/p521/src" -I"$REPO/src" \
    -c "$REPO/p521/src/secp521r1.c" -o "$OUT/m0_${opt#-}.o"
done

for opt in -Oz -Os; do
  clang --target=powerpc-linux-gnu -std=c89 -ffreestanding "$opt" \
    -DUSE_FORCE_WIDEMUL_INT64 -DSECP521R1_STATIC \
    -DENABLE_MODULE_EXTRAKEYS=1 -DENABLE_MODULE_SCHNORRSIG=1 \
    -isystem /usr/include/newlib \
    -I"$REPO/p521/include" -I"$REPO/p521/src" -I"$REPO/src" \
    -c "$REPO/p521/src/secp521r1.c" -o "$OUT/ppc_${opt#-}.o"
done

echo ""
echo "=== Cortex-M0 Clang -Oz: secp521r1_adaptor_adapt (L262 branch) ==="
arm-none-eabi-objdump -d "$OUT/m0_Oz.o" | awk '/<secp521r1_adaptor_adapt>:/,/^$/' | grep -C 4 "beq.n" | tail -n 10

echo ""
echo "=== Cortex-M0 Clang -O2: secp521r1_adaptor_adapt (L262 branch) ==="
arm-none-eabi-objdump -d "$OUT/m0_O2.o" | awk '/<secp521r1_adaptor_adapt>:/,/^$/' | grep -C 4 "beq.n" | tail -n 10

echo ""
echo "=== Cortex-M0 Clang -Oz: secp521r1_adaptor_extract (L308 branch) ==="
arm-none-eabi-objdump -d "$OUT/m0_Oz.o" | awk '/<secp521r1_adaptor_extract>:/,/^$/' | grep -B 4 -A 6 "orrs.*r5, r0"

echo ""
echo "=== PowerPC32 Clang -Oz: secp521r1_adaptor_adapt (L262 branch) ==="
powerpc-linux-gnu-objdump -d "$OUT/ppc_Oz.o" | awk '/<secp521r1_adaptor_adapt>:/,/^$/' | grep -B 3 -A 3 "li.*r29,0" | head -n 10

echo ""
echo "=== PowerPC32 Clang -Oz: secp521r1_adaptor_extract (L308 branch) ==="
powerpc-linux-gnu-objdump -d "$OUT/ppc_Oz.o" | awk '/<secp521r1_adaptor_extract>:/,/^$/' | grep -B 4 -A 8 "p521_scalar_is_zero"

echo ""
echo "=== Independence check: p521_scalar_is_high borrow branches at -Oz ==="
echo -n "M0 -Oz cond branches in p521_scalar_is_high: "
arm-none-eabi-objdump -d "$OUT/m0_Oz.o" | awk '/<p521_scalar_is_high>:/,/^$/' | grep -cE '\tb(eq|ne|cs|cc|hs|lo|mi|pl|lt|gt|le|ge)(\.n|\.w)?\b' || true
echo -n "PPC32 -Oz cond branches in p521_scalar_is_high: "
powerpc-linux-gnu-objdump -d "$OUT/ppc_Oz.o" | awk '/<p521_scalar_is_high>:/,/^$/' | grep -cE '\t(beq|bne|blt|bgt|ble|bge|bdnz)\b' || true
