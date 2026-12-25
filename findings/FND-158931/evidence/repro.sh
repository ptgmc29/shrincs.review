#!/bin/sh
set -eu

# Reproducer for default COMB_BLOCKS=11, COMB_TEETH=6 16-bit size_t allocation wrap
# in p521_ecmult_gen_compute_table (p521/src/ecmult_gen_compute_table_impl.h:18-28).
# Compiles unmodified p521/src/precompute_ecmult_gen.c to LLVM IR (-emit-llvm -S)
# for msp430-elf and avr-unknown-elf (16-bit int, 16-bit size_t, 32-bit long) and
# verifies exact arithmetic and controls in Python.
# Usage: sh repro.sh <path-to-libsecp521r1> [out-dir]

if [ "$#" -lt 1 ]; then
    echo "Usage: $0 <path-to-libsecp521r1> [out-dir]" >&2
    exit 1
fi

SRC="$1"
OUT="${2:-/tmp/p521_comb_16bit_repro}"
STUBS="$OUT/stubs"
mkdir -p "$OUT" "$STUBS"

cat > "$STUBS/stdlib.h" <<'EOF'
#ifndef _STUB_STDLIB_H
#define _STUB_STDLIB_H
#include <stddef.h>
void *malloc(size_t);
void free(void *);
void abort(void);
#endif
EOF

cat > "$STUBS/string.h" <<'EOF'
#ifndef _STUB_STRING_H
#define _STUB_STRING_H
#include <stddef.h>
void *memcpy(void *, const void *, size_t);
void *memset(void *, int, size_t);
int memcmp(const void *, const void *, size_t);
void *memmove(void *, const void *, size_t);
#endif
EOF

cat > "$STUBS/stdio.h" <<'EOF'
#ifndef _STUB_STDIO_H
#define _STUB_STDIO_H
#include <stddef.h>
typedef struct _FILE FILE;
extern FILE *stderr;
int fprintf(FILE *, const char *, ...);
int printf(const char *, ...);
FILE *fopen(const char *, const char *);
int fclose(FILE *);
#endif
EOF

cat > "$STUBS/stdint.h" <<'EOF'
#ifndef _STUB_STDINT_H
#define _STUB_STDINT_H
typedef signed char int8_t;
typedef unsigned char uint8_t;
typedef short int16_t;
typedef unsigned short uint16_t;
typedef __INT32_TYPE__ int32_t;
typedef __UINT32_TYPE__ uint32_t;
typedef __INT64_TYPE__ int64_t;
typedef __UINT64_TYPE__ uint64_t;
#define UINT32_MAX 0xffffffffUL
#define UINT64_MAX 0xffffffffffffffffULL
#define INT32_MAX 0x7fffffffL
#define INT32_MIN (-2147483647L-1)
#define INT64_MAX 0x7fffffffffffffffLL
#define INT64_MIN (-9223372036854775807LL-1)
#define SIZE_MAX __SIZE_MAX__
#endif
EOF

cat > "$STUBS/limits.h" <<'EOF'
#ifndef _STUB_LIMITS_H
#define _STUB_LIMITS_H
#define CHAR_BIT 8
#define INT_MAX __INT_MAX__
#define INT_MIN (-__INT_MAX__ - 1)
#define UINT_MAX (2U * __INT_MAX__ + 1U)
#endif
EOF

CLANG="${CLANG:-clang}"
echo "Compiler: $($CLANG --version | head -n 1)"

INC="-I$STUBS -I$SRC/p521/include -I$SRC/p521/src -I$SRC/src"

for tgt in msp430-elf avr-unknown-elf; do
    for mode in rel verify; do
        vflag=""
        [ "$mode" = "verify" ] && vflag="-DVERIFY"
        ll="$OUT/precompute_ecmult_gen_${tgt}_${mode}.ll"
        $CLANG --target="$tgt" -std=c89 -ffreestanding -O2 $vflag $INC \
            -emit-llvm -S "$SRC/p521/src/precompute_ecmult_gen.c" -o "$ll" 2>&1 | grep -v "no target microcontroller" || true
        echo "=== $tgt ($mode) @malloc calls ==="
        grep -n "call.*@malloc" "$ll"
    done
done

# Matched controls:
# 1) msp430-elf with COMB_BLOCKS=7, COMB_TEETH=6 (total=224 -> 56896 rel / 59584 verify, no wrap)
for mode in rel verify; do
    vflag=""
    [ "$mode" = "verify" ] && vflag="-DVERIFY"
    ll="$OUT/precompute_ecmult_gen_msp430_b7_${mode}.ll"
    $CLANG --target=msp430-elf -std=c89 -ffreestanding -O2 $vflag -DCOMB_BLOCKS=7 -DCOMB_TEETH=6 $INC \
        -emit-llvm -S "$SRC/p521/src/precompute_ecmult_gen.c" -o "$ll"
    echo "=== Control: msp430-elf COMB_BLOCKS=7 ($mode) @malloc calls ==="
    grep -n "call.*@malloc" "$ll"
done
# 2) 32-bit i686-linux-gnu at default COMB_BLOCKS=11, COMB_TEETH=6 (no wrap)
$CLANG --target=i686-linux-gnu -std=c89 -ffreestanding -O2 -DVERIFY $INC \
    -emit-llvm -S "$SRC/p521/src/precompute_ecmult_gen.c" -o "$OUT/precompute_ecmult_gen_i686_verify.ll"
echo "=== Control: i686-linux-gnu default (verify) @malloc calls ==="
grep -n "call.*@malloc" "$OUT/precompute_ecmult_gen_i686_verify.ll"

python3 - "$OUT" <<'PY'
import os, re, sys

out = sys.argv[1]
MOD16 = 1 << 16

# Exact default comb parameters (p521/src/precomputed_ecmult_gen.h:29-40)
blocks = 11
teeth = 6
points = 1 << (teeth - 1)
total = blocks * points
assert points == 32 and total == 352

# Exact struct layouts on 16-bit int / 16-bit size_t (21x25 backend selected by SIZE_MAX <= 0xffffffff)
# 2-byte/1-byte align (msp430-elf, avr-unknown-elf): sizeof(int)=2, no tail pad on p521_ge/p521_gej
cases = [
    ("21x25 release (msp430/avr, 2B/1B align)", 84, 254, 170, 23872, 59840),
    ("21x25 VERIFY  (msp430/avr, 2B/1B align)", 88, 266, 178, 28096, 62656),
    ("21x25 release (4B align, 2B tail pad)  ", 84, 256, 172, 24576, 60544),
    ("21x25 VERIFY  (4B align, 2B tail pad)  ", 88, 268, 180, 28800, 63360),
]

print("\n=== Exact 16-bit size_t Arithmetic Verification (default BLOCKS=11, TEETH=6, total=352) ===")
for label, fe_sz, gej_sz, ge_sz, exp_vs_wrap, exp_va in cases:
    req_vs = total * gej_sz
    alloc_vs = req_vs % MOD16
    first_oob = alloc_vs // gej_sz
    overrun = req_vs - alloc_vs
    req_va = total * ge_sz
    assert alloc_vs == exp_vs_wrap, (label, alloc_vs, exp_vs_wrap)
    assert req_va == exp_va and req_va < MOD16, (label, req_va)
    assert overrun == MOD16
    print(f"  {label}: vs req={req_vs:5d} -> alloc={alloc_vs:5d} (first OOB idx={first_oob:3d}, overrun={overrun}); va={req_va} (no wrap)")

# Verify LLVM IR emitted by clang matches the arithmetic model exactly
for tgt in ("msp430-elf", "avr-unknown-elf"):
    for mode, exp_vs_i16, exp_va_i16 in [("rel", 23872, 59840 - MOD16), ("verify", 28096, 62656 - MOD16)]:
        txt = open(os.path.join(out, f"precompute_ecmult_gen_{tgt}_{mode}.ll")).read()
        args = [int(m.group(1)) for m in re.finditer(r"call\b[^\n]*@malloc\(i16 noundef (-?\d+)\)", txt)]
        assert args == [exp_vs_i16, exp_va_i16], (tgt, mode, args, [exp_vs_i16, exp_va_i16])
print("LLVM IR assertions PASSED for both msp430-elf and avr-unknown-elf (release and VERIFY).")

# Verify matched controls:
# (a) msp430-elf COMB_BLOCKS=7 (total=224 -> 56896 rel / 59584 verify, no wrap)
for mode, exp_vs, exp_va in [("rel", 224 * 254, 224 * 170), ("verify", 224 * 266, 224 * 178)]:
    txt = open(os.path.join(out, f"precompute_ecmult_gen_msp430_b7_{mode}.ll")).read()
    raw = [int(m.group(1)) & 0xffff for m in re.finditer(r"call\b[^\n]*@malloc\(i16 noundef (-?\d+)\)", txt)]
    assert raw == [exp_vs, exp_va] and exp_vs < MOD16 and exp_va < MOD16, (mode, raw, [exp_vs, exp_va])
print("Control msp430-elf COMB_BLOCKS=7 IR verified: 56896/38080 (rel) and 59584/39872 (VERIFY), no wrap.")

# (b) i686-linux-gnu default (total=352, sizeof(p521_fe)=92, sizeof(p521_gej)=280, sizeof(p521_ge)=188 under VERIFY, 32-bit size_t, no wrap)
i686_txt = open(os.path.join(out, "precompute_ecmult_gen_i686_verify.ll")).read()
i686_args = [int(m.group(1)) for m in re.finditer(r"call\b[^\n]*@malloc\(i32 noundef (-?\d+)\)", i686_txt)]
assert i686_args == [352 * 280, 352 * 188], i686_args
print(f"Control i686-linux-gnu default VERIFY IR verified: malloc args = {i686_args} (no wrap).")

# First wrapping COMB_BLOCKS at default COMB_TEETH=6 (points=32)
for label, gej_sz, exp_first_b in [("release (254B)", 254, 9), ("VERIFY (266B)", 266, 8)]:
    first_b = next(b for b in range(1, 20) if b * 32 * gej_sz >= MOD16)
    assert first_b == exp_first_b
    print(f"First wrapping COMB_BLOCKS at TEETH=6 ({label}): blocks={first_b} (req={first_b*32*gej_sz}, alloc={(first_b*32*gej_sz)%MOD16})")
PY
