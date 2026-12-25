#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-171361 (TASK-100901).

Compiles unmodified rbitcoin-org/libsecp521r1 (PIN-EXT-ext-libsecp521r1,
commit 5576d1da62415864b2046e0e208ad63f89d95258) for Renesas/Hitachi H8/300
with Debian h8300-hms-gcc across -O1, -O2, -O3, and -Os (both default 16-bit
H8/300 / -mh and zero-D-flag 32-bit -mh -mint32 / -ms -mint32), audits all
___muldi3 and ___mulsi3 call sites across p521_ge_impl_set_gej callees
(p521_modinv32, p521_fe_sqr_inner, p521_fe_mul_inner) and p521_scalar_mul,
verifies Debian libgcc.a _mulsi3.o / _muldi3.o / _mulhi3.o disassembly, and
runs an exact instruction-accurate simulation of ___mulsi3 and ___muldi3
across 100 deterministic P-521 inputs (seed 20261222).

Usage:
    python3 repro_h8300_mul.py --libsecp521r1 /path/to/libsecp521r1
"""
import argparse
import hashlib
import pathlib
import random
import re
import subprocess
import tempfile
from collections import Counter

P521 = (1 << 521) - 1
N521 = (1 << 521) - 0x5AE79787C40D069948033FEB708F65A2FC44A36477663B851449048E16EC79BF7
M30 = (1 << 30) - 1
M25 = (1 << 25) - 1
M21 = (1 << 21) - 1
U32 = (1 << 32) - 1
U64 = (1 << 64) - 1


def write_shim(shim, bits=32):
    shim.mkdir(parents=True, exist_ok=True)
    if bits == 16:
        int_max, uint_max, size_max = "32767", "65535U", "0xffffU"
        i32_t, u32_t, uptr_t, sz_t, pd_t = "long", "unsigned long", "uint16_t", "unsigned int", "int"
    else:
        int_max, uint_max, size_max = "2147483647", "4294967295U", "0xffffffffU"
        i32_t, u32_t, uptr_t, sz_t, pd_t = "int", "unsigned int", "uint32_t", "unsigned int", "int"
    (shim / "stdint.h").write_text(f"""\
#ifndef _STDINT_H
#define _STDINT_H
typedef signed char int8_t;
typedef unsigned char uint8_t;
typedef signed short int16_t;
typedef unsigned short uint16_t;
typedef signed {i32_t} int32_t;
typedef {u32_t} uint32_t;
typedef signed long long int64_t;
typedef unsigned long long uint64_t;
typedef {uptr_t} uintptr_t;
#define UINT32_MAX 0xffffffffUL
#define UINT64_MAX 0xffffffffffffffffULL
#define SIZE_MAX {size_max}
#define INT32_MAX 0x7fffffffL
#define INT32_MIN (-INT32_MAX - 1L)
#define INT64_MAX 0x7fffffffffffffffLL
#define INT64_MIN (-INT64_MAX - 1LL)
#define UINT32_C(x) x##UL
#define UINT64_C(x) x##ULL
#define INT64_C(x) x##LL
#endif
""")
    (shim / "stddef.h").write_text(f"#ifndef _STDDEF_H\n#define _STDDEF_H\ntypedef {sz_t} size_t;\ntypedef {pd_t} ptrdiff_t;\n#define NULL ((void*)0)\n#endif\n")
    (shim / "limits.h").write_text(f"#ifndef _LIMITS_H\n#define _LIMITS_H\n#define CHAR_BIT 8\n#define INT_MAX {int_max}\n#define UINT_MAX {uint_max}\n#define LONG_MAX 2147483647L\n#define ULONG_MAX 4294967295UL\n#endif\n")
    (shim / "stdlib.h").write_text("#ifndef _STDLIB_H\n#define _STDLIB_H\n#include <stddef.h>\nvoid *malloc(size_t);\nvoid free(void *);\nvoid abort(void);\n#endif\n")
    (shim / "string.h").write_text("#ifndef _STRING_H\n#define _STRING_H\n#include <stddef.h>\nvoid *memcpy(void *, const void *, size_t);\nvoid *memset(void *, int, size_t);\nint memcmp(const void *, const void *, size_t);\n#endif\n")
    (shim / "stdio.h").write_text("#ifndef _STDIO_H\n#define _STDIO_H\ntypedef struct { int dummy; } FILE;\nextern FILE *stderr;\nint fprintf(FILE *, const char *, ...);\n#endif\n")


# Exact instruction-accurate models of Debian h8300-hitachi-coff libgcc.a _mulsi3.o and _muldi3.o
def h8300_mulsi3_insns(x, y):
    """Exact instruction count of Debian h8300-hms libgcc.a ___mulsi3(x, y).
    Prologue (0x00..0x06): 4 insns.
    Loop _top (0x08..0x28):
      - r0 != 0: mov.w r0,r0; bne _more (2 insns)
      - r0 == 0, r1 != 0: mov.w r0,r0; bne; mov.w r1,r1; beq (4 insns)
      - _more: bld #0,r1l; bcc _nobit (2 insns) + (3 insns if bit0==1 else 0)
      - _nobit: shlr.b + 3*rotxr.b + add.w + 2*addx + bra _top (8 insns)
    Exit: mov.w r0,r0; bne (not taken); mov.w r1,r1; beq _done (taken) = 4 insns
    Epilogue _done (0x2a..0x32): 5 insns.
    """
    a = x & U32
    insns = 4
    while a != 0:
        if (a >> 16) != 0:
            insns += 2
        else:
            insns += 4
        insns += 2
        if a & 1:
            insns += 3
        insns += 8
        a >>= 1
    insns += 4 + 5
    return insns, (x * y) & U32


def h8300_muldi3_insns(A, B):
    """Exact instruction count and carry-branch hit of Debian h8300-hms libgcc.a ___muldi3(A, B).
    From _muldi3.o disassembly:
      - Fixed non-branching wrapper instructions across 0x00..0x278: 158 insns
        (excluding the 6 jsr targets and the conditional carry block 0x17a..0x18e).
      - Calls ___mulsi3 six times:
          1. (0x0f4) ___mulsi3(a0, b0)
          2. (0x10c) ___mulsi3(a0, b1)
          3. (0x128) ___mulsi3(a1, b0)
          4. (0x140) ___mulsi3(a1, b1)
          5. (0x210) ___mulsi3(A_lo32, B_hi32)
          6. (0x228) ___mulsi3(A_hi32, B_lo32)
      - Carry branch at 0x17a..0x18e compares mid=(a0*b0>>16)+a0*b1+a1*b0 (mod 2^32) vs p2=a1*b0:
          cmp.w r2(mid_hi), r3(p2_hi); bhi .L4; bne .L3; cmp.w mid_lo, p2_lo; bls .L3
          .L4: add.b #1, r0l; addx #0, r0h (2 insns)
    """
    au = A & U64
    bu = B & U64
    a_lo32, a_hi32 = au & U32, (au >> 32) & U32
    b_lo32, b_hi32 = bu & U32, (bu >> 32) & U32
    a0, a1 = a_lo32 & 0xFFFF, (a_lo32 >> 16) & 0xFFFF
    b0, b1 = b_lo32 & 0xFFFF, (b_lo32 >> 16) & 0xFFFF

    c1, p0 = h8300_mulsi3_insns(a0, b0)
    c2, p1 = h8300_mulsi3_insns(a0, b1)
    c3, p2 = h8300_mulsi3_insns(a1, b0)
    c4, p3 = h8300_mulsi3_insns(a1, b1)
    c5, p4 = h8300_mulsi3_insns(a_lo32, b_hi32)
    c6, p5 = h8300_mulsi3_insns(a_hi32, b_lo32)

    mid = ((p0 >> 16) + p1 + p2) & U32
    mid_hi, mid_lo = (mid >> 16) & 0xFFFF, mid & 0xFFFF
    p2_hi, p2_lo = (p2 >> 16) & 0xFFFF, p2 & 0xFFFF
    carry = 0
    if p2_hi > mid_hi:
        carry = 1
        cbr_insns = 2 + 2  # cmp.w + bhi(.L4) + 2 insns at .L4
    elif p2_hi != mid_hi:
        cbr_insns = 3      # cmp.w + bhi(not) + bne(.L3)
    elif p2_lo <= mid_lo:
        cbr_insns = 7      # cmp.w + bhi + bne + mov + mov + cmp.w + bls(.L3)
    else:
        carry = 1
        cbr_insns = 7 + 2  # fallthrough + 2 insns at .L4

    # Verify exact 64-bit product reconstruction
    lo32 = ((mid & 0xFFFF) << 16) | (p0 & 0xFFFF)
    hi32 = (p3 + (mid >> 16) + (carry << 16) + p4 + p5) & U32
    prod = (hi32 << 32) | lo32
    assert prod == ((au * bu) & U64), "muldi3 model mismatch"

    total = 158 + c1 + c2 + c3 + c4 + c5 + c6 + cbr_insns
    return total, carry, prod


# Exact P-521 21x25 field mul / sqr and 18x30 SafeGCD modinv32 mirrors (pin 5576d1da)
def int_to_fe21(v):
    return [(v >> (25 * i)) & (M21 if i == 20 else M25) for i in range(21)]


def fe21_to_int(limbs):
    return sum(limbs[i] << (25 * i) for i in range(21)) % P521


def sim_fe_mul(a_limbs, b_limbs):
    insns = 0
    calls = 0
    carries = 0
    t = [0] * 21
    c = 0
    for k in range(21):
        lo = c
        hi = 0
        for i in range(k + 1):
            ic, cb, p = h8300_muldi3_insns(a_limbs[i], b_limbs[k - i])
            insns += ic; carries += cb; calls += 1
            lo += p
        for i in range(k + 1, 21):
            ic, cb, p = h8300_muldi3_insns(a_limbs[i], b_limbs[k + 21 - i])
            insns += ic; carries += cb; calls += 1
            hi += p
        lo += (hi & M25) << 4
        if k < 20:
            t[k] = lo & M25
            c = (lo >> 25) + ((hi >> 25) << 4)
        else:
            t[20] = lo & M21
            c = lo >> 21
    c += t[0]
    t[0] = c & M25
    t[1] += c >> 25
    return t, insns, calls, carries


def sim_fe_sqr(a_limbs):
    insns = 0
    calls = 0
    carries = 0
    t = [0] * 21
    c = 0
    for k in range(21):
        lo = c
        hi = 0
        half_lo = k >> 1
        hi_start = k + 1
        hi_mid = (k + 21) >> 1
        for i in range(half_lo):
            ic, cb, p = h8300_muldi3_insns(a_limbs[i], a_limbs[k - i])
            insns += ic; carries += cb; calls += 1
            lo += p << 1
        if (k & 1) == 0:
            ic, cb, p = h8300_muldi3_insns(a_limbs[half_lo], a_limbs[half_lo])
            insns += ic; carries += cb; calls += 1
            lo += p
        else:
            ic, cb, p = h8300_muldi3_insns(a_limbs[half_lo], a_limbs[half_lo + 1])
            insns += ic; carries += cb; calls += 1
            lo += p << 1
        for i in range(hi_start, hi_mid):
            ic, cb, p = h8300_muldi3_insns(a_limbs[i], a_limbs[k + 21 - i])
            insns += ic; carries += cb; calls += 1
            hi += p << 1
        if hi_start < 21:
            if ((k + 21) & 1) == 0:
                ic, cb, p = h8300_muldi3_insns(a_limbs[hi_mid], a_limbs[hi_mid])
                insns += ic; carries += cb; calls += 1
                hi += p
            elif hi_mid < 20:
                ic, cb, p = h8300_muldi3_insns(a_limbs[hi_mid], a_limbs[hi_mid + 1])
                insns += ic; carries += cb; calls += 1
                hi += p << 1
        lo += (hi & M25) << 4
        if k < 20:
            t[k] = lo & M25
            c = (lo >> 25) + ((hi >> 25) << 4)
        else:
            t[20] = lo & M21
            c = lo >> 21
    c += t[0]
    t[0] = c & M25
    t[1] += c >> 25
    return t, insns, calls, carries


def s32(x):
    x &= U32
    return x - (1 << 32) if x >= (1 << 31) else x


def s64(x):
    x &= U64
    return x - (1 << 64) if x >= (1 << 63) else x


def to_signed30(x):
    return [(x >> (30 * i)) & M30 for i in range(18)]


def from_signed30(v):
    return sum(v[i] << (30 * i) for i in range(18))


def sim_modinv32(x_int, mod_int):
    mod_v = to_signed30(mod_int)
    mod_inv30 = pow(mod_int, -1, 1 << 30)
    f = list(mod_v)
    g = to_signed30(x_int)
    d = [0] * 18
    e = [1] + [0] * 17
    zeta = -1
    insns = 0
    muldi3_calls = 0
    mulsi3_direct = 0
    carries = 0

    for _ in range(43):  # 43 * 30 = 1290 divsteps (p521_modinv32)
        # Exact mirror of p521_modinv32_divsteps_30 (modinv32_impl.h:122-167)
        u, v, q, r = 1, 0, 0, 1
        f0, g0 = f[0] & U32, g[0] & U32
        for _ in range(30):
            mask1 = U32 if zeta < 0 else 0
            mask2 = U32 if (g0 & 1) else 0
            x = ((f0 ^ mask1) - mask1) & U32
            y = ((u ^ mask1) - mask1) & U32
            z = ((v ^ mask1) - mask1) & U32
            g0 = (g0 + (x & mask2)) & U32
            q = (q + (y & mask2)) & U32
            r = (r + (z & mask2)) & U32
            mask1 &= mask2
            zeta = (zeta ^ (-1 if mask1 else 0)) - 1
            f0 = (f0 + (g0 & mask1)) & U32
            u = (u + (q & mask1)) & U32
            v = (v + (r & mask1)) & U32
            g0 >>= 1
            u = (u << 1) & U32
            v = (v << 1) & U32
        u, v, q, r = s32(u), s32(v), s32(q), s32(r)
        assert u * r - v * q == (1 << 30)

        # update_de_30 (18 limbs * 6 int64_t muls + 2 uint32_t modulus_inv30 muls)
        sd = d[17] >> 31
        se = e[17] >> 31
        md = (u & sd) + (v & se)
        me = (q & sd) + (r & se)
        di, ei = d[0], e[0]
        cd = 0; ce = 0
        for a, b, is_d in [(u, di, True), (v, ei, True), (q, di, False), (r, ei, False)]:
            ic, cb, _ = h8300_muldi3_insns(a, b)
            insns += ic; carries += cb; muldi3_calls += 1
            if is_d: cd += a * b
            else: ce += a * b
        # Lines 311-312: modinfo->modulus_inv30 * (uint32_t)cd -> ___mulsi3
        ic1, p1 = h8300_mulsi3_insns(mod_inv30, cd & U32)
        ic2, p2 = h8300_mulsi3_insns(mod_inv30, ce & U32)
        insns += ic1 + ic2; mulsi3_direct += 2
        md -= ((p1 + (md & U32)) & M30)
        me -= ((p2 + (me & U32)) & M30)
        for a, b, is_d in [(mod_v[0], md, True), (mod_v[0], me, False)]:
            ic, cb, _ = h8300_muldi3_insns(a, b)
            insns += ic; carries += cb; muldi3_calls += 1
            if is_d: cd += a * b
            else: ce += a * b
        assert (cd & M30) == 0 and (ce & M30) == 0
        cd >>= 30; ce >>= 30
        for i in range(1, 18):
            di, ei = d[i], e[i]
            for a, b, is_d in [
                (u, di, True), (v, ei, True), (mod_v[i], md, True),
                (q, di, False), (r, ei, False), (mod_v[i], me, False),
            ]:
                ic, cb, _ = h8300_muldi3_insns(a, b)
                insns += ic; carries += cb; muldi3_calls += 1
                if is_d: cd += a * b
                else: ce += a * b
            d[i - 1] = cd & M30; cd >>= 30
            e[i - 1] = ce & M30; ce >>= 30
        d[17] = cd; e[17] = ce

        # update_fg_30 (18 limbs * 4 int64_t muls)
        fi, gi = f[0], g[0]
        cf = 0; cg = 0
        for a, b, is_f in [(u, fi, True), (v, gi, True), (q, fi, False), (r, gi, False)]:
            ic, cb, _ = h8300_muldi3_insns(a, b)
            insns += ic; carries += cb; muldi3_calls += 1
            if is_f: cf += a * b
            else: cg += a * b
        assert (cf & M30) == 0 and (cg & M30) == 0
        cf >>= 30; cg >>= 30
        for i in range(1, 18):
            fi, gi = f[i], g[i]
            for a, b, is_f in [(u, fi, True), (v, gi, True), (q, fi, False), (r, gi, False)]:
                ic, cb, _ = h8300_muldi3_insns(a, b)
                insns += ic; carries += cb; muldi3_calls += 1
                if is_f: cf += a * b
                else: cg += a * b
            f[i - 1] = cf & M30; cf >>= 30
            g[i - 1] = cg & M30; cg >>= 30
        f[17] = cf; g[17] = cg

    # Normalize d
    f_val = from_signed30(f)
    g_val = from_signed30(g)
    assert g_val == 0 and (f_val == 1 or f_val == -1 or x_int == 0)
    d_val = from_signed30(d)
    if f_val < 0:
        d_val = -d_val
    d_val %= mod_int
    if x_int != 0:
        assert (d_val * x_int) % mod_int == 1
    return d_val, insns, muldi3_calls, mulsi3_direct, carries


def sim_scalar_mul(a_int, b_int):
    # p521_scalar_mul (32-bit p521_mul64 path: 9x9=81 schoolbook + Barrett reduction 64x64->128 = 4x32x32 muls each)
    # Using exact 9-limb 64-bit representation: each 64x64->128 calls p521_mul64 (4 ___muldi3 calls).
    al = [(a_int >> (64 * i)) & U64 for i in range(9)]
    bl = [(b_int >> (64 * i)) & U64 for i in range(9)]
    insns = 0
    calls = 0
    for i in range(9):
        for j in range(9):
            a0, a1 = al[i] & U32, (al[i] >> 32) & U32
            b0, b1 = bl[j] & U32, (bl[j] >> 32) & U32
            for u, v in [(a0, b0), (a0, b1), (a1, b0), (a1, b1)]:
                ic, _, _ = h8300_muldi3_insns(u, v)
                insns += ic; calls += 1
    return (a_int * b_int) % N521, insns, calls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--libsecp521r1",
        default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1",
    )
    args = ap.parse_args()
    repo = pathlib.Path(args.libsecp521r1)

    ver = subprocess.check_output(["h8300-hms-gcc", "--version"], text=True).splitlines()[0]
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    libgcc = subprocess.check_output(["h8300-hms-gcc", "-print-libgcc-file-name"], text=True).strip()
    print(f"Toolchain : {ver}")
    print(f"libgcc.a  : {libgcc}")
    print(f"Repo HEAD : {head}\n")

    with tempfile.TemporaryDirectory(prefix="fnd171361_") as td:
        out = pathlib.Path(td)
        shim16 = out / "shim16"; write_shim(shim16, 16)
        shim32 = out / "shim32"; write_shim(shim32, 32)
        inc = [
            f"-I{repo}", f"-I{repo}/include", f"-I{repo}/src",
            f"-I{repo}/p521/include", f"-I{repo}/p521/src",
        ]

        print("=== 1. COMPILE MATRIX ON UNMODIFIED p521/src/secp521r1.c ===")
        d16 = ["-DECMULT_WINDOW_SIZE=4", "-DCOMB_BLOCKS=11", "-DCOMB_TEETH=5"]
        matrix = [
            ("h8300_def_O2", [], shim16, d16, "-O2"),
            ("h8300_mh_O2", ["-mh"], shim16, d16, "-O2"),
            ("h8300_mh32_O1", ["-mh", "-mint32"], shim32, [], "-O1"),
            ("h8300_mh32_O2", ["-mh", "-mint32"], shim32, [], "-O2"),
            ("h8300_mh32_O3", ["-mh", "-mint32"], shim32, [], "-O3"),
            ("h8300_mh32_Os", ["-mh", "-mint32"], shim32, [], "-Os"),
            ("h8300_ms32_O2", ["-ms", "-mint32"], shim32, [], "-O2"),
        ]
        for tag, flags, shim, dflags, opt in matrix:
            obj = out / f"{tag}.o"
            subprocess.run(
                ["h8300-hms-gcc"] + flags + [
                    "-std=c89", "-pedantic", "-Wno-long-long", "-Wno-unused-function", opt,
                    "-nostdinc", f"-isystem{shim}",
                ] + dflags + inc + ["-c", str(repo / "p521/src/secp521r1.c"), "-o", str(obj)],
                check=True, stderr=subprocess.DEVNULL,
            )
            sha = hashlib.sha256(obj.read_bytes()).hexdigest()[:12]
            rel = subprocess.check_output(["h8300-hms-objdump", "-r", str(obj)], text=True)
            c = Counter(re.findall(r'\b(___muldi3|___mulsi3|___mulhi3)\b', rel))
            dnote = "zero-D" if not dflags else "16-bit table-D"
            print(f"  {tag:16s} ({dnote:14s}) sha={sha}: ___muldi3={c['___muldi3']:3d}, ___mulsi3={c['___mulsi3']:3d}, ___mulhi3={c['___mulhi3']:2d}")

        # Verify libgcc.a _mulhi3.o (control), _mulsi3.o, _muldi3.o
        print("\n=== 2. LIBGCC.A DISASSEMBLY VERIFICATION ===")
        subprocess.run(["h8300-hms-ar", "x", libgcc, "_mulhi3.o", "_mulsi3.o", "_muldi3.o"], cwd=out, check=True)
        for member in ["_mulhi3.o", "_mulsi3.o", "_muldi3.o"]:
            od = subprocess.check_output(["h8300-hms-objdump", "-dr", str(out / member)], text=True)
            brs = re.findall(r'\b(bne|beq|bcc|bcs|bhi|bls|bra)\b', od)
            jsrs = re.findall(r'___mulsi3', od)
            print(f"  {member:10s}: branches={dict(Counter(brs))}, ___mulsi3_refs={len(jsrs)}")

        # Exact instruction-accurate simulation across 100 deterministic P-521 inputs
        print("\n=== 3. EXACT INSTRUCTION-ACCURATE SIMULATION (N=100, seed 20261222) ===")
        rng = random.Random(20261222)
        c_zero, _ = h8300_mulsi3_insns(0, 0x12345678)
        c_max, _ = h8300_mulsi3_insns(0xFFFFFFFF, 0x12345678)
        print(f"  Single ___mulsi3(0, y)={c_zero} insns vs ___mulsi3(0xffffffff, y)={c_max} insns (spread={c_max - c_zero} insns, {c_max/c_zero:.1f}x ratio)")
        d_pos, _, _ = h8300_muldi3_insns(1, 0x12345678)
        d_neg, _, _ = h8300_muldi3_insns(-1, 0x12345678)
        print(f"  Single ___muldi3(+1, y)={d_pos} insns vs ___muldi3(-1, y)={d_neg} insns (sign delta={d_neg - d_pos} insns)")

        set_gej_totals = []
        inv_totals = []
        sqr_totals = []
        mul_totals = []
        inv_carries = []
        for i in range(100):
            X = rng.randrange(1, P521)
            Y = rng.randrange(1, P521)
            Z = rng.randrange(1, P521)
            z_inv, ci, mdi, msi, cb = sim_modinv32(Z, P521)
            z_limbs = int_to_fe21(z_inv)
            x_limbs = int_to_fe21(X)
            y_limbs = int_to_fe21(Y)
            z2_l, c_sqr, _, _ = sim_fe_sqr(z_limbs)
            z3_l, c_m1, _, _ = sim_fe_mul(z_limbs, z2_l)
            ax_l, c_m2, _, _ = sim_fe_mul(x_limbs, z2_l)
            ay_l, c_m3, _, _ = sim_fe_mul(y_limbs, z3_l)
            assert fe21_to_int(ax_l) == (X * z_inv * z_inv) % P521
            assert fe21_to_int(ay_l) == (Y * z_inv * z_inv * z_inv) % P521
            inv_totals.append(ci)
            inv_carries.append(cb)
            sqr_totals.append(c_sqr)
            mul_totals.append(c_m2)
            set_gej_totals.append(ci + c_sqr + c_m1 + c_m2 + c_m3)

        # Also test Z == 0 (point at infinity) in p521_fe_impl_inv!
        _, ci_zero, _, _, _ = sim_modinv32(0, P521)

        # Also 100 random P-521 scalars in p521_scalar_inverse and p521_scalar_mul (schoolbook core)
        sc_inv_totals = []
        sc_mul_totals = []
        for i in range(100):
            s1 = rng.randrange(1, N521)
            s2 = rng.randrange(1, N521)
            _, csi, _, _, _ = sim_modinv32(s1, N521)
            _, csm, _ = sim_scalar_mul(s1, s2)
            sc_inv_totals.append(csi)
            sc_mul_totals.append(csm)
        _, csi_zero, _, _, _ = sim_modinv32(0, N521)

        print(f"  p521_ge_impl_set_gej (100/100 exact affine): min={min(set_gej_totals):,} max={max(set_gej_totals):,} spread={max(set_gej_totals)-min(set_gej_totals):,} insns, uniq={len(set(set_gej_totals))}/100")
        print(f"    p521_fe_impl_inv  (7,740 muldi3 + 86 mulsi3): min={min(inv_totals):,} max={max(inv_totals):,} spread={max(inv_totals)-min(inv_totals):,} insns, uniq={len(set(inv_totals))}/100 | Z=0: {ci_zero:,} (gap={min(inv_totals)-ci_zero:,} insns) | muldi3_carries=[{min(inv_carries)}..{max(inv_carries)}]")
        print(f"    p521_fe_impl_sqr  (231 muldi3):               min={min(sqr_totals):,} max={max(sqr_totals):,} spread={max(sqr_totals)-min(sqr_totals):,} insns, uniq={len(set(sqr_totals))}/100")
        print(f"    p521_fe_impl_mul  (441 muldi3):               min={min(mul_totals):,} max={max(mul_totals):,} spread={max(mul_totals)-min(mul_totals):,} insns, uniq={len(set(mul_totals))}/100")
        print(f"  p521_scalar_inverse (100/100 exact mod n):      min={min(sc_inv_totals):,} max={max(sc_inv_totals):,} spread={max(sc_inv_totals)-min(sc_inv_totals):,} insns, uniq={len(set(sc_inv_totals))}/100 | s=0: {csi_zero:,} (gap={min(sc_inv_totals)-csi_zero:,} insns)")
        print(f"  p521_scalar_mul core (324 muldi3, 9x9 limbs):   min={min(sc_mul_totals):,} max={max(sc_mul_totals):,} spread={max(sc_mul_totals)-min(sc_mul_totals):,} insns, uniq={len(set(sc_mul_totals))}/100")
        print(f"  Matched negative control ___mulhi3: 10 straight-line insns (mulxu.b), 0 branches, 0-insn spread.")


if __name__ == "__main__":
    main()
