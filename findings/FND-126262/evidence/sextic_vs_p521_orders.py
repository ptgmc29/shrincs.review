#!/usr/bin/env python3
"""Clean-room check: GRV-083086 orders vs NIST P-521 n vs a=0 sextic orders.

Written for FND-126262. Does not import contributor or upstream code.
"""
from __future__ import annotations

import math

p = (1 << 521) - 1
n_nist = int(
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e9138"
    "6409",
    16,
)
record_orders = [
    6864797660130609714981900799081393217269435300143305409394463459185543183397660855733390222003640881452757724686275561834525072281111086741303654067088678991,
    6864797660130609714981900799081393217269435300143305409394463459185543183397651836926612326331085875275575523964329558722487627021602218166194093302954941236,
    6864797660130609714981900799081393217269435300143305409394463459185543183397655463707676373649636908203555685523837453554353264696436626530224337503301551229,
]


def cornacchia_p_eq_x2_plus_3y2(p: int) -> tuple[int, int]:
    assert p % 4 == 3
    r = pow((-3) % p, (p + 1) // 4, p)
    assert (r * r + 3) % p == 0
    if r > p // 2:
        r = p - r
    a, b = p, r
    limit = math.isqrt(p)
    while b > limit:
        a, b = b, a % b
    x = b
    y2 = (p - x * x) // 3
    y = math.isqrt(y2)
    assert y * y == y2
    assert x * x + 3 * y * y == p
    return x, y


def trial(n: int, bound: int = 10**6) -> tuple[dict[int, int], int]:
    fac: dict[int, int] = {}
    x = n
    d = 2
    while d * d <= x and d <= bound:
        while x % d == 0:
            fac[d] = fac.get(d, 0) + 1
            x //= d
        d += 1 if d == 2 else 2
    return fac, x


def main() -> None:
    assert p % 12 == 7
    x, y = cornacchia_p_eq_x2_plus_3y2(p)
    L, M = 2 * x, 2 * y
    assert L * L + 3 * M * M == 4 * p
    traces = [L, -L, (L + 3 * M) // 2, -(L + 3 * M) // 2, (L - 3 * M) // 2, -(L - 3 * M) // 2]
    six = [p + 1 - t for t in traces]
    assert len(set(six)) == 6
    assert n_nist not in six
    assert all(n in six for n in record_orders)
    print("six a=0 orders:")
    for n in six:
        print(n)
    print("record orders match three of six:", [n in six for n in record_orders])
    print("nist n in six:", n_nist in six)

    # NIST j-invariant for a = -3 is nonzero
    b = int(
        "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1"
        "09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b50"
        "3f00",
        16,
    )
    a = -3
    den = (4 * pow(a, 3, p) + 27 * pow(b, 2, p)) % p
    j = (1728 * 4 * pow(a, 3, p) * pow(den, -1, p)) % p
    assert j != 0
    print("NIST j nonzero")

    expected_nm1 = [
        {2: 1, 5: 1, 151: 1, 419: 1, 503: 1, 3041: 1},
        {5: 1, 103: 1, 127: 1, 859: 1, 607339: 1},
        {2: 2, 7: 1},
    ]
    expected_np1 = [
        {2: 4, 101: 1, 233: 1, 15289: 1, 57803: 1},
        {24071: 1, 145069: 1},
        {2: 1, 5: 1, 167: 1, 1181: 1},
    ]
    for i, n in enumerate(record_orders):
        f1, _ = trial(n - 1)
        f2, _ = trial(n + 1)
        assert f1 == expected_nm1[i], (i, f1)
        assert f2 == expected_np1[i], (i, f2)
        print(f"order {i+1} trial factors match the record")
    print("ok")


if __name__ == "__main__":
    main()
