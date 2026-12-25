#!/usr/bin/env python3
"""Clean-room numerical verification for FND-155805.

Compares the two H_msg_sf bound terms in PIN-R4-libshrincs-full
(proof/theorem.v lines 128-129 and 211-212) against the classical ROM
bounds in PIN-R4-sa (SHRINCS-Security-Analysis.pdf, Claim 4.1 p. 51,
Corollary G.1 p. 123, Remark C.6 & Corollary C.3 pp. 99-100) and the
underlying free-read-back mechanism in reprogram_sep.v.
"""

from fractions import Fraction
import math

TWO_64 = 1 << 64
TWO_128 = 1 << 128
TWO_256 = 1 << 256


def log2_frac(x: Fraction) -> float:
    return math.log2(x.numerator) - math.log2(x.denominator)


def bits_sec(x: Fraction) -> str:
    if x == 0:
        return "+inf (exact 0)"
    return f"{-log2_frac(x):.2f} bits"


def main() -> None:
    print("=== 1. FXMSS Digest-Collision Bound (proof/theorem.v:128, 211) ===")
    print("libshrincs-full: 2^64 * (q_h + 1) / 2^256")
    print("PIN-R4-sa (Claim 4.1 / Corollary G.1, K=1): (q_h + 1) / 2^256")
    print()

    for label, q_h in [("q_h = 0", 0), ("q_h = 2^32", 1 << 32), ("q_h = 2^64", TWO_64)]:
        lib = Fraction(TWO_64 * (q_h + 1), TWO_256)
        sa = Fraction(q_h + 1, TWO_256)
        ratio = lib / sa
        loss_bits = log2_frac(ratio)
        print(
            f"  {label:10s}: libshrincs = {bits_sec(lib):13s} | "
            f"PIN-R4-sa = {bits_sec(sa):13s} | "
            f"inflation = {int(ratio)}x ({loss_bits:.2f} bits)"
        )

    print("\nStructure-size comparison at q_h = 2^64 (hardcoded 2^64 vs actual L vs per-leaf 1):")
    q_h = TWO_64
    lib_64 = Fraction(TWO_64 * (q_h + 1), TWO_256)
    for name, L in [("U6", 7), ("UXMSS-256", 256), ("BXMSS-20", 1 << 20), ("BXMSS-64", TWO_64)]:
        global_L = Fraction(L * (q_h + 1), TWO_256)
        sa = Fraction(q_h + 1, TWO_256)
        loss_vs_L = log2_frac(lib_64 / global_L)
        loss_vs_sa = log2_frac(lib_64 / sa)
        print(
            f"  {name:10s} (L={L:20d}): vs L-global = +{loss_vs_L:5.2f} bits | "
            f"vs PIN-R4-sa = +{loss_vs_sa:5.2f} bits"
        )

    print("\n=== 2. FXMSS Reprogramming Bound (proof/theorem.v:129, 212) ===")
    print("libshrincs-full: (q_h + q_s + 1) / 2^128")
    print("reprogram_sep.v (free read-backs, no +q_s): (q_h + 1) / 2^128")
    print("PIN-R4-sa (Remark C.6 / Corollary C.3, B1/B4): q_h / 2^128")
    print()

    cases = [
        ("q_h=0, q_s=2^64 (pure CMA)", 0, TWO_64),
        ("q_h=0, q_s=2^40 (U6 + stateless qs)", 0, 1 << 40),
        ("q_h=2^32, q_s=2^64", 1 << 32, TWO_64),
        ("q_h=2^64, q_s=2^64", TWO_64, TWO_64),
    ]
    for label, q_h, q_s in cases:
        lib = Fraction(q_h + q_s + 1, TWO_128)
        sep = Fraction(q_h + 1, TWO_128)
        sa = Fraction(q_h, TWO_128)
        loss_vs_sep = log2_frac(lib / sep)
        loss_vs_sa = "+inf" if sa == 0 else f"{log2_frac(lib / sa):.2f} bits"
        print(
            f"  {label:36s}: lib = {bits_sec(lib):12s} | "
            f"sep(q_h+1) = {bits_sec(sep):12s} (loss {loss_vs_sep:5.2f} bits) | "
            f"SA(q_h) = {bits_sec(sa):14s} (loss {loss_vs_sa})"
        )


if __name__ == "__main__":
    main()
