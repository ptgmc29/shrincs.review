#!/bin/sh
set -eu

# Reproducer for MIPS-III (mips64 / mips64el / n32) clang 14 lowering of
# native-int128 p521_u64_subb (p521/src/scalar_impl.h:59-63) to secret branches.
# Usage: sh repro.sh <path-to-libsecp521r1> [out-dir]

if [ "$#" -lt 1 ]; then
    echo "Usage: $0 <path-to-libsecp521r1> [out-dir]" >&2
    exit 1
fi

SRC="$1"
OUT="${2:-/tmp/p521_mips3_repro}"
STUBS="$OUT/stubs"
mkdir -p "$OUT" "$STUBS"

cat > "$STUBS/stdlib.h" <<'EOF'
#include <stddef.h>
void *malloc(size_t);
void free(void *);
void abort(void);
EOF

cat > "$STUBS/string.h" <<'EOF'
#include <stddef.h>
void *memcpy(void *, const void *, size_t);
void *memset(void *, int, size_t);
int memcmp(const void *, const void *, size_t);
void *memmove(void *, const void *, size_t);
EOF

cat > "$STUBS/stdio.h" <<'EOF'
#include <stddef.h>
typedef struct _FILE FILE;
extern FILE *stderr;
int fprintf(FILE *, const char *, ...);
EOF

CLANG="${CLANG:-clang}"
echo "Compiler: $($CLANG --version | head -n 1)"

COMMON="-std=c89 -ffreestanding -g \
  -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG \
  -DENABLE_MODULE_HD -DENABLE_MODULE_SILENTPAYMENTS \
  -I$STUBS -I$SRC/include -I$SRC/src -I$SRC/p521/src \
  -S $SRC/p521/src/secp521r1.c"

for opt in O1 O2 O3 Os Oz; do
    $CLANG --target=mips64-linux-gnu -mips3 -$opt $COMMON -o "$OUT/mips64_mips3_${opt}.s"
done
$CLANG --target=mips64el-linux-gnu -mips3 -O2 $COMMON -o "$OUT/mips64el_mips3_O2.s"
$CLANG --target=mips64el-linux-gnu -mips3 -O3 $COMMON -o "$OUT/mips64el_mips3_O3.s"
$CLANG --target=mips64-linux-gnuabin32 -mips3 -O2 $COMMON -o "$OUT/mips64n32_mips3_O2.s"

# Matched controls
$CLANG --target=mips64-linux-gnu -mips4 -O2 $COMMON -o "$OUT/mips64_mips4_O2.s"
$CLANG --target=mips64-linux-gnu -mips64 -O2 $COMMON -o "$OUT/mips64_mips64_O2.s"
$CLANG --target=mips64-linux-gnu -mips64r6 -O2 $COMMON -o "$OUT/mips64_mips64r6_O2.s"
$CLANG --target=mips64-linux-gnu -mips3 -DUSE_FORCE_WIDEMUL_INT64 -O2 $COMMON -o "$OUT/mips64_mips3_int64_O2.s"

python3 - "$OUT" <<'PY'
import os, re, sys, random, math
from collections import Counter

out = sys.argv[1]
br_re = re.compile(r"^\s+(b(eq|ne|eqz|nez|gtz|gez|ltz|lez|eql|nel|eqzl|nezl|gtzl|gezl|ltzl|lezl))\b")

def parse_asm(path):
    s = open(path).read()
    files = {}
    for m in re.finditer(r"\.file\s+(\d+)\s+(?:\"([^\"]+)\"\s+)?\"([^\"]+)\"", s):
        files[int(m.group(1))] = m.group(3)
    funcs = {}
    cur = None
    cur_loc = "?"
    for line in s.splitlines():
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):(?:\s|$)", line)
        if m:
            cur = m.group(1)
            funcs[cur] = []
            continue
        ml = re.match(r"^\s*\.loc\s+(\d+)\s+(\d+)\s+(\d+)", line)
        if ml:
            fname = files.get(int(ml.group(1)), "?").split("/")[-1]
            cur_loc = fname + ":" + ml.group(2)
            continue
        if cur and br_re.match(line):
            funcs[cur].append((cur_loc, line.strip()))
    return s, funcs

def extract_fn(s, fn):
    m = re.search(rf"^{fn}:.*?(?=^\t\.end\t{fn}\b)", s, re.M | re.S)
    return m.group(0) + f"\n\t.end\t{fn}\n" if m else ""

cases = [
    ("mips64-mips3 -O1",     "mips64_mips3_O1.s"),
    ("mips64-mips3 -O2",     "mips64_mips3_O2.s"),
    ("mips64-mips3 -O3",     "mips64_mips3_O3.s"),
    ("mips64-mips3 -Os",     "mips64_mips3_Os.s"),
    ("mips64-mips3 -Oz",     "mips64_mips3_Oz.s"),
    ("mips64el-mips3 -O2",   "mips64el_mips3_O2.s"),
    ("mips64el-mips3 -O3",   "mips64el_mips3_O3.s"),
    ("mips64n32-mips3 -O2",  "mips64n32_mips3_O2.s"),
    ("mips64-mips4 -O2",     "mips64_mips4_O2.s"),
    ("mips64-mips64 -O2",    "mips64_mips64_O2.s"),
    ("mips64-mips64r6 -O2",  "mips64_mips64r6_O2.s"),
    ("mips64-mips3 int64",   "mips64_mips3_int64_O2.s"),
]

print("\n=== Conditional branch counts (total / scalar_impl.h:61,63) ===")
for label, fname in cases:
    _, funcs = parse_asm(os.path.join(out, fname))
    parts = []
    for fn in ["p521_scalar_add", "p521_scalar_set_b66", "p521_scalar_set_b66_wide", "p521_scalar_mul", "p521_sc_gte_n", "p521_scalar_is_high"]:
        if fn in funcs:
            brs = funcs[fn]
            subb = sum(1 for loc, _ in brs if loc in ("scalar_impl.h:61", "scalar_impl.h:63"))
            short = fn.replace("p521_scalar_", "").replace("p521_", "")
            parts.append(f"{short}={len(brs)}(subb:{subb})")
    print(f"  {label:22s}: " + " ".join(parts))

# Extract key function slices
for src_f, fn, dst_f in [
    ("mips64_mips3_O2.s",       "p521_scalar_add",     "p521_scalar_add_mips3_O2.s"),
    ("mips64_mips3_O2.s",       "p521_scalar_set_b66", "p521_scalar_set_b66_mips3_O2.s"),
    ("mips64_mips3_Oz.s",       "p521_sc_gte_n",       "p521_sc_gte_n_mips3_Oz.s"),
    ("mips64_mips4_O2.s",       "p521_scalar_add",     "p521_scalar_add_mips4_O2.s"),
    ("mips64_mips3_int64_O2.s", "p521_scalar_add",     "p521_scalar_add_mips3_int64_O2.s"),
]:
    txt = open(os.path.join(out, src_f)).read()
    # Strip verbose #DEBUG_VALUE lines to keep evidence compact while keeping .loc directives
    fn_txt = "\n".join(l for l in extract_fn(txt, fn).splitlines() if "#DEBUG_VALUE" not in l) + "\n"
    open(os.path.join(out, dst_f), "w").write(fn_txt)

# 50,000-trial simulation of SEC 2 P-521 limb borrow rates
N_LIMBS = [
    0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
    0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
    0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff,
]
N = sum(l << (64 * i) for i, l in enumerate(N_LIMBS))
rng = random.Random(20261221)
TRIALS = 50000
for label, gen in [
    ("Random key in [1, n-1] (set_b66)", lambda: rng.randrange(1, N)),
    ("Random sum a+b (scalar_add)",      lambda: rng.randrange(1, N) + rng.randrange(1, N)),
]:
    counts = [0] * 9
    vec4 = Counter()
    for _ in range(TRIALS):
        x = gen()
        b = 0
        bits = []
        for i in range(9):
            w = (x >> (64 * i)) & 0xffffffffffffffff
            b = 1 if w < N_LIMBS[i] + b else 0
            counts[i] += b
            if i < 4:
                bits.append(b)
        vec4[tuple(bits)] += 1
    H = -sum((c / TRIALS) * math.log2(c / TRIALS) for c in vec4.values())
    print(f"\n=== Simulation: {label} (N={TRIALS}) ===")
    for i in range(5):
        print(f"  limb[{i}] borrow==1: {counts[i]:5d}/{TRIALS} ({100.0*counts[i]/TRIALS:6.2f}%)")
    print(f"  limb[0..3] vectors: {len(vec4)}/16, Shannon entropy = {H:.3f} bits")
PY
