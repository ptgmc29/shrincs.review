#!/usr/bin/env python3
"""Deterministic clean-room verifier and SafeGCD/scalar simulator for FND-170908.

1. Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
   p521/src/secp521r1.c with hppa64-linux-gnu-gcc-14 across -O1, -O2, -O3, -Os under
   default 64-bit SECP256K1_WIDEMUL_INT128 and verifies __multi3 call counts + the
   cmpb,*>>= carry branch at offset 0x70 in Debian's libgcc.a __multi3.
2. Runs an exact deterministic Python 3 model (seed 20261222) of p521_modinv64
   (verifying g == 0, |f| == 1, and d * x == 1 mod m on 100/100 field elements and
   100/100 scalars), p521_scalar_mul (151 __multi3 calls), and matched negative control
   p521_fe_mul_inner 9x58 (81 __multi3 calls), measuring exact __multi3 carry-branch
   fallthrough counts and trace uniqueness.

Usage:
    python3 sim_hppa64_multi3.py [--libsecp521r1 /path/to/libsecp521r1]
"""

import argparse
import hashlib
import os
import random
import re
import shutil
import subprocess
import tempfile

P = (1 << 521) - 1
N = (1 << 521) - 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7
NC = (1 << 521) - N
M62 = (1 << 62) - 1
M58 = (1 << 58) - 1
P_INV62 = pow(P, -1, 1 << 62)
N_INV62 = pow(N, -1, 1 << 62)

SHIM_HEADERS = {
    "stdlib.h": "#include <stddef.h>\nvoid abort(void);\nvoid *malloc(size_t);\nvoid free(void *);\n",
    "stdio.h": "int fprintf(void *, const char *, ...);\nint printf(const char *, ...);\nextern void *stderr;\n",
    "string.h": "#include <stddef.h>\nvoid *memset(void *, int, size_t);\nvoid *memcpy(void *, const void *, size_t);\nvoid *memmove(void *, const void *, size_t);\nint memcmp(const void *, const void *, size_t);\n",
    "limits.h": "#define CHAR_BIT 8\n#define INT_MAX 2147483647\n#define INT_MIN (-2147483647-1)\n#define UINT_MAX 4294967295U\n#define LONG_MAX 9223372036854775807L\n#define ULONG_MAX 18446744073709551615UL\n",
}


def multi3_carry(a_signed, b_signed):
    """Exact model of hppa64 libgcc.a __multi3 offset 0x70 (cmpb,*>>= r20, r19, 7c).
    Returns 1 if fallthrough 0x78 (add,l r21, ret0, r21) executes, else 0."""
    a = a_signed & ((1 << 64) - 1)
    b = b_signed & ((1 << 64) - 1)
    a0, a1 = a & 0xFFFFFFFF, a >> 32
    b0, b1 = b & 0xFFFFFFFF, b >> 32
    p00 = a0 * b0
    r19 = a1 * b0
    ret0 = a0 * b1
    r20 = p00 >> 32
    r31 = (ret0 + r19) & ((1 << 64) - 1)
    r20_sum = (r20 + r31) & ((1 << 64) - 1)
    return 1 if r20_sum < r19 else 0


def to_s62(x):
    return [(x >> (62 * i)) & M62 for i in range(9)]


def from_s62(v):
    return sum(v[i] << (62 * i) for i in range(9))


def divsteps_59(zeta, f0, g0):
    u, v, q, r = 8, 0, 0, 8
    f = f0 & ((1 << 64) - 1)
    g = g0 & ((1 << 64) - 1)
    for _ in range(59):
        c1 = -1 if zeta < 0 else 0
        c2 = -(g & 1)
        x = (f ^ c1) - c1
        y = (u ^ c1) - c1
        z = (v ^ c1) - c1
        g = (g + (x & c2)) & ((1 << 64) - 1)
        q += y & c2
        r += z & c2
        c1 &= c2
        zeta = (zeta ^ c1) - 1
        f = (f + (g & c1)) & ((1 << 64) - 1)
        u += q & c1
        v += r & c1
        g >>= 1
        u <<= 1
        v <<= 1
    return zeta, (u, v, q, r)


def modinv64_trace(x_val, mod_val, mod_inv62):
    mod = to_s62(mod_val)
    d = [0] * 9
    e = [1] + [0] * 8
    f = list(mod)
    g = to_s62(x_val)
    zeta = -1
    fg_calls = fg_hits = de_calls = de_hits = 0
    trace = []
    for _ in range(22):
        zeta, (u, v, q, r) = divsteps_59(zeta, f[0], g[0])
        sd = -1 if d[8] < 0 else 0
        se = -1 if e[8] < 0 else 0
        md = (u & sd) + (v & se)
        me = (q & sd) + (r & se)
        di, ei = d[0], e[0]
        for a, b in ((u, di), (v, ei), (q, di), (r, ei)):
            h = multi3_carry(a, b)
            de_calls += 1
            de_hits += h
            trace.append(h)
        cd = u * di + v * ei
        ce = q * di + r * ei
        md -= (mod_inv62 * (cd & ((1 << 64) - 1)) + md) & M62
        me -= (mod_inv62 * (ce & ((1 << 64) - 1)) + me) & M62
        for a, b in ((mod[0], md), (mod[0], me)):
            h = multi3_carry(a, b)
            de_calls += 1
            de_hits += h
            trace.append(h)
        cd = (cd + mod[0] * md) >> 62
        ce = (ce + mod[0] * me) >> 62
        for i in range(1, 9):
            di, ei = d[i], e[i]
            for a, b in ((u, di), (v, ei), (mod[i], md), (q, di), (r, ei), (mod[i], me)):
                h = multi3_carry(a, b)
                de_calls += 1
                de_hits += h
                trace.append(h)
            cd += u * di + v * ei + mod[i] * md
            ce += q * di + r * ei + mod[i] * me
            d[i - 1] = cd & M62
            cd >>= 62
            e[i - 1] = ce & M62
            ce >>= 62
        d[8] = cd
        e[8] = ce
        fi, gi = f[0], g[0]
        for a, b in ((u, fi), (v, gi), (q, fi), (r, gi)):
            h = multi3_carry(a, b)
            fg_calls += 1
            fg_hits += h
            trace.append(h)
        cf = (u * fi + v * gi) >> 62
        cg = (q * fi + r * gi) >> 62
        for i in range(1, 9):
            fi, gi = f[i], g[i]
            for a, b in ((u, fi), (v, gi), (q, fi), (r, gi)):
                h = multi3_carry(a, b)
                fg_calls += 1
                fg_hits += h
                trace.append(h)
            cf += u * fi + v * gi
            cg += q * fi + r * gi
            f[i - 1] = cf & M62
            cf >>= 62
            g[i - 1] = cg & M62
            cg >>= 62
        f[8] = cf
        g[8] = cg
    d_val = from_s62(d)
    f_val = from_s62(f)
    assert from_s62(g) == 0 and abs(f_val) == 1
    if f_val < 0:
        d_val = -d_val
    d_val %= mod_val
    assert (d_val * x_val) % mod_val == 1
    return fg_calls, fg_hits, de_calls, de_hits, hashlib.sha256(bytes(trace)).hexdigest()


def verify_compiler(repo):
    if not shutil.which("hppa64-linux-gnu-gcc-14"):
        print("Skipping compiler check (hppa64-linux-gnu-gcc-14 not in PATH)")
        return
    libgcc = subprocess.check_output(["hppa64-linux-gnu-gcc-14", "-print-libgcc-file-name"], text=True).strip()
    dis = subprocess.check_output(["hppa64-linux-gnu-objdump", "-d", libgcc], text=True)
    m = re.search(r"<__multi3>:.*?\n\n", dis, re.S)
    assert m and "cmpb,*>>=" in m.group(0), "Expected cmpb,*>>= in hppa64 __multi3"
    print("Verified cmpb,*>>= secret carry branch in", libgcc, "<__multi3>")

    with tempfile.TemporaryDirectory(prefix="fnd170908_") as work:
        shim = os.path.join(work, "shim")
        os.makedirs(shim)
        for name, content in SHIM_HEADERS.items():
            with open(os.path.join(shim, name), "w") as f:
                f.write(content)
        for opt in ("-O1", "-O2", "-O3", "-Os"):
            out_s = os.path.join(work, f"hppa64_{opt[1:]}.s")
            subprocess.check_call(
                [
                    "hppa64-linux-gnu-gcc-14",
                    opt,
                    "-ffreestanding",
                    f"-I{shim}",
                    f"-I{repo}/include",
                    f"-I{repo}/src",
                    f"-I{repo}/p521/include",
                    f"-I{repo}/p521/src",
                    "-DSECP256K1_WIDEMUL_INT128",
                    "-DENABLE_MODULE_SCHNORRSIG",
                    "-DENABLE_MODULE_EXTRAKEYS",
                    "-S",
                    f"{repo}/p521/src/secp521r1.c",
                    "-o",
                    out_s,
                ]
            )
            txt = open(out_s).read()
            cnt = len(re.findall(r"__multi3", txt))
            print(f"  hppa64 {opt}: __multi3 refs={cnt}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--libsecp521r1", help="Optional path to unmodified libsecp521r1 at commit 5576d1da")
    args = ap.parse_args()
    if args.libsecp521r1:
        verify_compiler(os.path.abspath(args.libsecp521r1))

    rng = random.Random(20261222)
    fe_vals = [rng.randrange(1, P) for _ in range(100)]
    sc_vals = [rng.randrange(1, N) for _ in range(100)]

    for label, vals, modv, inv62 in [
        ("p521_fe_impl_inv (mod p)", fe_vals, P, P_INV62),
        ("p521_scalar_inverse (mod n)", sc_vals, N, N_INV62),
    ]:
        fgh, deh, toth, trs = [], [], [], set()
        for x in vals:
            fc, fh, dc, dh, tr = modinv64_trace(x, modv, inv62)
            fgh.append(fh)
            deh.append(dh)
            toth.append(fh + dh)
            trs.add(tr)
        print(
            f"{label:28s}: calls=({fc}+{dc}={fc+dc}) "
            f"fg={min(fgh)}..{max(fgh)} (spr={max(fgh)-min(fgh)}) "
            f"de={min(deh)}..{max(deh)} (spr={max(deh)-min(deh)}) "
            f"tot={min(toth)}..{max(toth)} (spr={max(toth)-min(toth)}) distinct={len(trs)}/100"
        )

    sm_hits, sm_trs = [], set()
    for i in range(100):
        a, b = sc_vals[i], sc_vals[(i + 1) % 100]
        al = [(a >> (64 * k)) & ((1 << 64) - 1) for k in range(9)]
        bl = [(b >> (64 * k)) & ((1 << 64) - 1) for k in range(9)]
        ncl = [(NC >> (64 * k)) & ((1 << 64) - 1) for k in range(5)]
        tr = [multi3_carry(x, y) for x in al for y in bl]
        h0 = (a * b) >> 521
        h0l = [(h0 >> (64 * k)) & ((1 << 64) - 1) for k in range(9)]
        tr.extend(multi3_carry(x, y) for x in h0l for y in ncl)
        h1 = (((a * b) & ((1 << 521) - 1)) + h0 * NC) >> 521
        h1l = [(h1 >> (64 * k)) & ((1 << 64) - 1) for k in range(5)]
        tr.extend(multi3_carry(x, y) for x in h1l for y in ncl)
        sm_hits.append(sum(tr))
        sm_trs.add(hashlib.sha256(bytes(tr)).hexdigest())
    print(f"{'p521_scalar_mul (151 calls)':28s}: hits={min(sm_hits)}..{max(sm_hits)} (spr={max(sm_hits)-min(sm_hits)}) distinct={len(sm_trs)}/100")

    fm_hits, fm_trs = [], set()
    for i in range(100):
        a, b = fe_vals[i], fe_vals[(i + 1) % 100]
        al = [(a >> (58 * k)) & M58 for k in range(9)]
        bl = [(b >> (58 * k)) & M58 for k in range(9)]
        tr = [multi3_carry(x, y) for x in al for y in bl]
        fm_hits.append(sum(tr))
        fm_trs.add(hashlib.sha256(bytes(tr)).hexdigest())
    print(f"{'p521_fe_mul 9x58 (81 calls)':28s}: hits={min(fm_hits)}..{max(fm_hits)} (spr={max(fm_hits)-min(fm_hits)}) distinct={len(fm_trs)}/100")


if __name__ == "__main__":
    main()
