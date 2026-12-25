#!/usr/bin/env python3
"""Independent model for the ellsq_decode aliasing check.

Uses only Python's standard library. No pinned or contributor code is
imported or executed. Parameters are the NIST P-521 curve a = -3 and the
b constant quoted in the pinned tree's curve header, plus the C branch
order of p521_ellsq_sswu_var read statically from ellsq/main_impl.h.
"""
p = (1 << 521) - 1
a = -3
b = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00


def g(x):
    return (x * x * x + a * x + b) % p


def sqrt_mod(x):
    # p = 3 mod 4
    y = pow(x, (p + 1) // 4, p)
    return y if (y * y - x) % p == 0 else None


def sswu(u):
    """Mirror of p521_ellsq_sswu_var for the given u (0 in the alias case)."""
    tv1 = (-4 * u * u) % p
    tv2 = (tv1 * tv1 + tv1) % p
    if tv2 == 0:
        x1 = (b * pow(12, -1, p)) % p  # b/(Z*a) = b/12
    else:
        x1 = (b * pow(3, -1, p) * (1 + pow(tv2, -1, p))) % p
    y1 = sqrt_mod(g(x1))
    if y1 is not None:
        x = x1
        y = y1
    else:
        x2 = (tv1 * x1) % p
        x = x2
        y = sqrt_mod(g(x2))
    # parity adjustment: u = 0 is even
    if y & 1:
        y = p - y
    return x, y


def add(P, Q):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if (x1 - x2) % p == 0:
        if (y1 + y2) % p == 0:
            return None
        lam = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)


def main():
    P0 = sswu(0)
    assert P0 is not None
    assert (P0[1] * P0[1] - g(P0[0])) % p == 0
    two = add(P0, P0)
    assert two is not None, "2*P0 unexpectedly infinity"
    assert (two[1] * two[1] - g(two[0])) % p == 0
    print("p = 2^521 - 1; p mod 4 =", p % 4)
    x0 = (b * pow(12, -1, p)) % p
    print("Legendre(g(0)) =", "square" if pow(g(0), (p - 1) // 2, p) == 1 else "non-square")
    print("Legendre(g(b/12)) =", "square" if pow(g(x0), (p - 1) // 2, p) == 1 else "non-square")
    print("P0 = sswu(0):")
    print("  x =", hex(P0[0]))
    print("  y =", hex(P0[1]))
    print("2*P0 (decode of 132 zero bytes, both halves u = v = 0):")
    print("  x =", hex(two[0]))
    print("  y =", hex(two[1]))
    print("2*P0 finite:", two is not None)
    print("2*P0 differs from P0:", two != P0)
    print("2*P0 x bytes:", (two[0].bit_length() + 7) // 8, "y bytes:", (two[1].bit_length() + 7) // 8)


if __name__ == "__main__":
    main()
