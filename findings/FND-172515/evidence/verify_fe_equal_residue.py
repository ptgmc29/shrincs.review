"""Clean-room NIST P-521 algebraic verifier for libsecp521r1 p521_fe_equal stack residue.

Models p521_fe_equal (p521/src/field_impl.h:25-35) on both 9x58 and 21x25 Mersenne
backends at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258
using Python stdlib only (zero upstream or contributor code executed).
"""

P = (1 << 521) - 1
A_CURVE = P - 3
B_CURVE = int(
    "0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF1"
    "09E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00",
    16,
)
GX = int(
    "00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D"
    "3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66",
    16,
)
GY = int(
    "011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E"
    "662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650",
    16,
)
G = (GX, GY)

M58 = (1 << 58) - 1
TOPM57 = (1 << 57) - 1
M25 = (1 << 25) - 1
TOPM21 = (1 << 21) - 1


def on_curve(pt):
    x, y = pt
    return (y * y - (x * x * x + A_CURVE * x + B_CURVE)) % P == 0


def pt_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1 + A_CURVE) * pow(2 * y1, -1, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def pt_mul(k, pt):
    acc = None
    cur = pt
    while k > 0:
        if k & 1:
            acc = pt_add(acc, cur)
        cur = pt_add(cur, cur)
        k >>= 1
    return acc


def to_limbs(v, count, bits, mask, top_mask):
    return [(v >> (bits * i)) & mask for i in range(count - 1)] + [
        (v >> (bits * (count - 1))) & top_mask
    ]


def from_limbs(limbs, bits):
    return sum(limb << (bits * i) for i, limb in enumerate(limbs))


def fe_equal_na(a_limbs, b_limbs, mask, top_mask):
    # p521_fe_negate(&na, a, 1) -> k = 2 * (1 + 1) = 4; then p521_fe_add(&na, b)
    n = len(a_limbs)
    na = [4 * mask - a_limbs[i] + b_limbs[i] for i in range(n - 1)]
    na.append(4 * top_mask - a_limbs[n - 1] + b_limbs[n - 1])
    return na


def normalizes_to_zero(na, bits, top_bits, mask, top_mask):
    t = list(na)
    n = len(t)
    x = t[n - 1] >> top_bits
    t[n - 1] &= top_mask
    t[0] += x
    z0 = 0
    z1 = mask
    for i in range(n - 1):
        t[i + 1] += t[i] >> bits
        t[i] &= mask
        z0 |= t[i]
        z1 &= t[i]
    z0 |= t[n - 1]
    return int(z0 == 0) | (int(z1 == mask) & int(t[n - 1] == top_mask))


def recover_from_na(na, b_limbs, mask, top_mask):
    n = len(na)
    rec = [4 * mask + b_limbs[i] - na[i] for i in range(n - 1)]
    rec.append(4 * top_mask + b_limbs[n - 1] - na[n - 1])
    return rec


def main():
    assert on_curve(G)
    p2g = pt_mul(2, G)
    assert on_curve(p2g)

    backends = [
        ("9x58", 9, 58, 57, M58, TOPM57),
        ("21x25", 21, 25, 21, M25, TOPM21),
    ]

    print("Case 1: Mismatched adaptor point (check_T = 2*G vs public T = G)")
    for coord_name, check_v, t_v in [("x", p2g[0], G[0]), ("y", p2g[1], G[1])]:
        for bname, cnt, bits, tbits, mask, tmask in backends:
            a_l = to_limbs(check_v, cnt, bits, mask, tmask)
            b_l = to_limbs(t_v, cnt, bits, mask, tmask)
            na = fe_equal_na(a_l, b_l, mask, tmask)
            eq = normalizes_to_zero(na, bits, tbits, mask, tmask)
            rec = recover_from_na(na, b_l, mask, tmask)
            assert eq == 0
            assert rec == a_l and from_limbs(rec, bits) == check_v
            print(
                f"  [{bname:5s}] coord={coord_name} eq={eq} "
                f"na[0]={hex(na[0])} na[-1]={hex(na[-1])} exact_recovery=True"
            )

    print("Case 2: Matching adaptor point (check_T = T = 2*G -> na == 4*p)")
    for bname, cnt, bits, tbits, mask, tmask in backends:
        a_l = to_limbs(p2g[0], cnt, bits, mask, tmask)
        na = fe_equal_na(a_l, a_l, mask, tmask)
        eq = normalizes_to_zero(na, bits, tbits, mask, tmask)
        assert eq == 1
        assert na == [4 * mask] * (cnt - 1) + [4 * tmask]
        assert from_limbs(na, bits) == 4 * P
        print(
            f"  [{bname:5s}] coord=x eq={eq} "
            f"na[0]={hex(na[0])} na[-1]={hex(na[-1])} equals_4p=True"
        )

    print("Case 3: Overflow/zero-t fallback (t_eff = 1 -> check_T = G vs public T = 2*G)")
    for coord_name, check_v, t_v in [("x", G[0], p2g[0]), ("y", G[1], p2g[1])]:
        for bname, cnt, bits, tbits, mask, tmask in backends:
            a_l = to_limbs(check_v, cnt, bits, mask, tmask)
            b_l = to_limbs(t_v, cnt, bits, mask, tmask)
            na = fe_equal_na(a_l, b_l, mask, tmask)
            eq = normalizes_to_zero(na, bits, tbits, mask, tmask)
            rec = recover_from_na(na, b_l, mask, tmask)
            assert eq == 0
            assert rec == a_l and from_limbs(rec, bits) == check_v
            print(
                f"  [{bname:5s}] coord={coord_name} eq={eq} "
                f"na[0]={hex(na[0])} na[-1]={hex(na[-1])} recovers_G=True"
            )

    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
