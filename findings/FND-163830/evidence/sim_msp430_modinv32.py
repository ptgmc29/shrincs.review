#!/usr/bin/env python3
"""Exact deterministic model of Clang 22.1.8 MSP430 64-bit carry jeq sites in p521_modinv32.

Models rbitcoin-org/libsecp521r1 @ 5576d1da62415864b2046e0e208ad63f89d95258
(p521/src/modinv32_impl.h: p521_modinv32_divsteps_30, p521_modinv32_update_de_30,
and p521_modinv32_update_fg_30).

On MSP430 (--target=msp430-unknown-none-elf, Clang 22.1.8 -O1/-O2/-O3/-Os, with
both software multiply libcalls and -mhwmult=f5series hardware multiplier), LLVM
splits each 64-bit signed accumulation into 32-bit halves and computes the low
half's carry-out via `cmp a.w1, sum.w1; jeq skip`, which is taken exactly when
(b.w1 + c0) mod 2^16 == 0, where b is the non-cmp-source addend and
c0 = (a.w0 + b.w0) >> 16.
"""
import random

M30 = (1 << 30) - 1
P521_P = (1 << 521) - 1
P521_N = int(
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409",
    16,
)
assert P521_N.bit_length() == 521
P521_P_INV30 = 0x3FFFFFFF
P521_N_INV30 = 0x06566A39


def to_s30(val: int) -> list[int]:
    return [(val >> (30 * i)) & M30 for i in range(18)]


def s32(x: int) -> int:
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x & 0x80000000 else x


def divsteps_30(zeta: int, f0: int, g0: int):
    u, v, q, r = 1, 0, 0, 1
    f, g = f0 & 0xFFFFFFFF, g0 & 0xFFFFFFFF
    for _ in range(30):
        c1 = -1 if zeta < 0 else 0
        c2 = -(g & 1)
        x = (f ^ c1) - c1
        y = (u ^ c1) - c1
        z = (v ^ c1) - c1
        g = (g + (x & c2)) & 0xFFFFFFFF
        q = s32(q + (y & c2))
        r = s32(r + (z & c2))
        c1 &= c2
        zeta = (zeta ^ c1) - 1
        f = (f + (g & c1)) & 0xFFFFFFFF
        u = s32(u + (q & c1))
        v = s32(v + (r & c1))
        g >>= 1
        u <<= 1
        v <<= 1
    return zeta, (u, v, q, r)


def jeq_taken(a: int, b: int) -> int:
    """Return 1 iff `cmp a.w1, sum.w1; jeq skip` is taken for sum = a + b (mod 2^64).
    Taken iff (b.w1 + c0) mod 2^16 == 0 where c0 = ((a.w0 + b.w0) >> 16)."""
    au = a & 0xFFFFFFFFFFFFFFFF
    bu = b & 0xFFFFFFFFFFFFFFFF
    c0 = ((au & 0xFFFF) + (bu & 0xFFFF)) >> 16
    return 1 if ((((bu >> 16) & 0xFFFF) + c0) & 0xFFFF) == 0 else 0


def simulate(modulus: int, modinv30: int, label: str, seed: int = 20261221, count: int = 100):
    rng = random.Random(seed)
    mod_v = to_s30(modulus)
    fg_hits, de_hits, tot_hits = [], [], []
    fg_traces, tot_traces = set(), set()

    for _ in range(count):
        x = rng.randrange(1, modulus)
        d = [0] * 18
        e = [1] + [0] * 17
        f = list(mod_v)
        g = to_s30(x)
        zeta = -1
        tr_fg, tr_de = [], []

        for _it in range(43):
            zeta, (u, v, q, r) = divsteps_30(zeta, f[0], g[0])

            # p521_modinv32_update_de_30 (lines 308, 309, 314, 315, 322x3, 323x3 at -Os)
            sd = -1 if d[17] < 0 else 0
            se = -1 if e[17] < 0 else 0
            md = (u & sd) + (v & se)
            me = (q & sd) + (r & se)
            di, ei = d[0], e[0]
            tr_de.append(jeq_taken(u * di, v * ei))
            cd = u * di + v * ei
            tr_de.append(jeq_taken(q * di, r * ei))
            ce = q * di + r * ei
            md -= (modinv30 * (cd & M30) + md) & M30
            me -= (modinv30 * (ce & M30) + me) & M30
            tr_de.append(jeq_taken(mod_v[0] * md, cd))
            cd += mod_v[0] * md
            tr_de.append(jeq_taken(mod_v[0] * me, ce))
            ce += mod_v[0] * me
            assert (cd & M30) == 0 and (ce & M30) == 0
            cd >>= 30
            ce >>= 30

            for i in range(1, 18):
                di, ei = d[i], e[i]
                p1, p2, p3 = u * di, v * ei, mod_v[i] * md
                tr_de.append(jeq_taken(p1, p2))
                s12 = p1 + p2
                tr_de.append(jeq_taken(s12, cd))
                s12c = cd + s12
                tr_de.append(jeq_taken(p3, s12c))
                cd = s12c + p3

                q1, q2, q3 = q * di, r * ei, mod_v[i] * me
                tr_de.append(jeq_taken(q1, q2))
                t12 = q1 + q2
                tr_de.append(jeq_taken(t12, ce))
                t12c = ce + t12
                tr_de.append(jeq_taken(q3, t12c))
                ce = t12c + q3

                d[i - 1] = cd & M30
                cd >>= 30
                e[i - 1] = ce & M30
                ce >>= 30
            d[17] = cd
            e[17] = ce

            # p521_modinv32_update_fg_30 (lines 377, 378, 385x2, 386x2)
            fi, gi = f[0], g[0]
            tr_fg.append(jeq_taken(u * fi, v * gi))
            cf = (u * fi + v * gi) >> 30
            tr_fg.append(jeq_taken(q * fi, r * gi))
            cg = (q * fi + r * gi) >> 30
            for i in range(1, 18):
                fi, gi = f[i], g[i]
                tr_fg.append(jeq_taken(u * fi, v * gi))
                tr_fg.append(jeq_taken(u * fi + v * gi, cf))
                cf = cf + u * fi + v * gi
                f[i - 1] = cf & M30
                cf >>= 30

                tr_fg.append(jeq_taken(q * fi, r * gi))
                tr_fg.append(jeq_taken(q * fi + r * gi, cg))
                cg = cg + q * fi + r * gi
                g[i - 1] = cg & M30
                cg >>= 30
            f[17] = cf
            g[17] = cg

        fval = sum(f[i] << (30 * i) for i in range(18))
        gval = sum(g[i] << (30 * i) for i in range(18))
        dval = sum(d[i] << (30 * i) for i in range(18))
        assert fval in (1, -1) and gval == 0
        if fval == -1:
            dval = -dval
        assert (dval * x) % modulus == 1

        fg_hits.append(sum(tr_fg))
        de_hits.append(sum(tr_de))
        tot_hits.append(sum(tr_fg) + sum(tr_de))
        fg_traces.add(tuple(tr_fg))
        tot_traces.add(tuple(tr_fg) + tuple(tr_de))

    print(f"{label} (seed={seed}, n={count}, verified {count}/{count} inverses):")
    fg_sp = max(fg_hits) - min(fg_hits)
    de_sp = max(de_hits) - min(de_hits)
    tot_sp = max(tot_hits) - min(tot_hits)
    print(f"  update_fg_30 (6 sites):  min={min(fg_hits)} max={max(fg_hits)} mean={sum(fg_hits)/count:.1f} spread={fg_sp} (~{fg_sp*2} cycles) distinct={len(fg_traces)}/{count}")
    print(f"  update_de_30 (10 sites): min={min(de_hits)} max={max(de_hits)} mean={sum(de_hits)/count:.1f} spread={de_sp} (~{de_sp*2} cycles)")
    print(f"  combined (16 sites):     min={min(tot_hits)} max={max(tot_hits)} mean={sum(tot_hits)/count:.1f} spread={tot_sp} (~{tot_sp*2} cycles) distinct={len(tot_traces)}/{count}")


if __name__ == "__main__":
    simulate(P521_P, P521_P_INV30, "Field inverse mod p (p521_fe_impl_inv)")
    simulate(P521_N, P521_N_INV30, "Scalar inverse mod n (p521_scalar_inverse)")
