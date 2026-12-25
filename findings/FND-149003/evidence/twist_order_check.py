#!/usr/bin/env python3
"""Verify the P-521 twist-order factorization cited by finding FND-149003.

CURVE_N below is the ParseHex string constant of the node, transcribed
verbatim from src/crypto/p521.cpp lines 109-112 of shrincsnet/bitcoin-dev
at commit d8b78453361927175ce9c3c4465bd9294659f26a
(blob bb13073c6608fbb56b3ed24eea569e7374ad8bae), where the file states the
curve is y^2 = x^3 - 3x + b over the field of p = 2^521 - 1 elements, with
a group of prime order n and cofactor 1.

The script only does integer arithmetic; it runs no upstream code and uses
no network. Written by the finder for this record. Run: python3 -U
twist_order_check.py (CPython 3, no dependencies).
"""
import math
import random

CURVE_N_HEX = (
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409"
)

# The four small factors claimed by this record (and by the record it cites).
SMALL_FACTORS = [5, 7, 69697531, 635884237]


def miller_rabin(m, rounds=40):
    """Probable-prime test; True for every prime, heuristic for composites."""
    if m < 2:
        return False
    for sp in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if m % sp == 0:
            return m == sp
    d, s = m - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = random.randrange(2, m - 1)
        x = pow(a, d, m)
        if x in (1, m - 1):
            continue
        for _ in range(s - 1):
            x = x * x % m
            if x == m - 1:
                break
        else:
            return False
    return True


def main():
    n = int(CURVE_N_HEX, 16)
    p = 2**521 - 1
    assert n.bit_length() == 521, "curve order should be 521 bits"
    twist_order = 2 * p + 2 - n
    print("n bits:                %d" % n.bit_length())
    print("twist order 2p+2-n:    %d bits" % twist_order.bit_length())

    rest = twist_order
    for f in SMALL_FACTORS:
        q, r = divmod(rest, f)
        assert r == 0, "claimed small factor %d does not divide" % f
        rest = q
    q = rest
    product = 1
    for f in SMALL_FACTORS:
        product *= f
    assert product * q == twist_order, "product check failed"
    print("factorization:         %s * q, q a %d-bit number"
          % (" * ".join(str(f) for f in SMALL_FACTORS), q.bit_length()))
    print("small factors prime:   %s"
          % all(miller_rabin(f) for f in SMALL_FACTORS))
    print("q prime (MR, 40 rnd):  %s" % miller_rabin(q))
    print("full product check:    True")
    print("leaked bits log2(prod): %.4f" % math.log2(product))
    print("q bits remaining:      %d (about 2^%d work to finish the key)"
          % (q.bit_length(), q.bit_length() // 2))


if __name__ == "__main__":
    main()
