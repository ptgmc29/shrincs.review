#!/usr/bin/env python3
"""Evidence for FND-101783: 160 x 40 SAC matrix on S_1135 = d09e...
Python 3 stdlib; about 2 s."""
import hashlib

S = int("d09e8800291cb85396cc6717393284aaa0da64ba", 16)


def h0_low(s_int):
    return int.from_bytes(hashlib.sha1(s_int.to_bytes(20, "big")).digest(), "big") & ((1 << 40) - 1)


def main():
    base = h0_low(S)
    print(f"W_0 (bottom 40 bits of SHA1(S)) = 0x{base:010x}")
    cols = [0] * 40
    for i in range(160):
        mutant = h0_low(S ^ (1 << i))
        diff = base ^ mutant
        for b in range(40):
            if (diff >> b) & 1:
                cols[b] += 1
    print(f"per-bit flip counts at 160 mutations: min={min(cols)}, max={max(cols)}, mean={sum(cols)/40:.2f}")
    # chi^2 against binomial expectation 80 (sigma^2 = 20):
    chi2 = sum((c - 80) ** 2 for c in cols) / 20
    print(f"chi^2 = {chi2:.2f}  df = 39")
    for b in range(40):
        if cols[b] > 90 or cols[b] < 70:
            print(f"  notable: bit {b} -> {cols[b]} flips")
    # no assertion against an absolute total; the value is free




if __name__ == "__main__":
    main()
