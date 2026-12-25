#!/usr/bin/env python3
"""
s8_roots.py: extract the actual rational torsion x-coordinates that the
census found, for cross-confirmation with the earlier lane record
(GRV-058211: one psi_3 root on E(+b_632), three psi_7 roots on E(-b_632)),
and record them untruncated.

Also runs an independent second-implementation spot check of the census
booleans via direct root search on a small-degree case.
"""
import sys

sys.path.insert(0, ".")
import s5_divpoly as sd

P = (1 << 521) - 1
B632 = 0x35c435ac393bb2da2e4e3677d842a9c64db5994fa9c10d852c98bccc8d5735a1b27755f6c08947bc5b7e31405967ab5629f456f9f6aedc7940031c04fc37cbe5ce


def cz_split_roots(g, p, tries=64):
    """Roots of a poly g that splits into distinct linear factors over F_p
    (Cantor-Zassenhaus equal-degree split).  Returns sorted list of roots."""
    import random
    rnd = random.Random(0xC2)
    # monic copy
    lead_inv = pow(g[-1], -1, p)
    g = sd.pscale(lead_inv, g, p)
    polys = [g]
    roots = []
    while polys:
        f = polys.pop()
        n = len(f) - 1
        if n <= 0:
            continue
        if n == 1:
            roots.append((-f[0]) % p)
            continue
        split = False
        for _ in range(tries):
            r = [rnd.randrange(p) for _ in range(n)]  # deg < n
            sd.pmod_strip(r, p)
            if len(r) <= 1:
                continue
            # h = r^((p-1)/2) mod f;  (p-1)/2 = 2^520 - 1 (all ones):
            # rr <- (rr^2 mod f)*r mod f, 519 times from rr = r.
            rr = r[:]
            for _ in range(519):
                rr = sd.pdivmod_naive(sd.psqr(rr, p), f, p)[1]
                rr = sd.pdivmod_naive(sd.pmul(rr, r, p), f, p)[1]
            h0 = sd.psub(rr, [1], p)       # r^((p-1)/2) - 1
            h1 = sd.padd(rr, [1], p)       # r^((p-1)/2) + 1
            for hh in (h0, h1):
                gi = sd.pgcd(f, hh, p)
                if gi and 0 < len(gi) - 1 < n:
                    q = sd.pdivmod_naive(f, gi, p)[0]
                    sd.pmod_strip(q, p)
                    polys.append(gi)
                    if q and len(q) > 1:
                        polys.append(sd.pscale(pow(q[-1], -1, p), q, p))
                    split = True
                    break
            if split:
                break
        if not split:
            raise RuntimeError("split failed")
    # dedupe + verify against the original g (any scalar multiple)
    out = []
    for r in roots:
        if all(x != r for x in out):
            out.append(r)
    for r in out:
        assert _eval(g, r, P) == 0
    return sorted(out)


def _eval(c, x, p):
    v = 0
    for co in reversed(c):
        v = (v * x + co) % p
    return v


def reduce_poly(c, mod, p):
    """generic poly mod (mod may be non-monic; naive)."""
    return sd.pdivmod_naive(c, mod, p)[1]


def main():
    a = -3
    # --- l = 3 on E(+b_632): g is linear -> direct root
    psi3 = sd.build_psi_odd(3, a, B632, P)
    red = sd.Reducer(sd.pscale(pow(psi3[-1], -1, P), psi3, P), P)
    r = sd.pow_x_mod(521, red, P)
    g = sd.pgcd(sd.pscale(pow(psi3[-1], -1, P), psi3, P), sd.psub(r, [0, 1], P), P)
    print(f"E(+b_632) psi_3: deg g = {len(g)-1}")
    assert len(g) == 2
    x0 = (-g[0]) % P
    print(f"  rational order-3 x-coordinate: {hex(x0)}")
    f = (x0 * x0 % P * x0 + a * x0 + B632) % P
    print(f"  legendre(f(x0)) = {1 if pow(f, (P-1)//2, P) == 1 else -1} (must be +1)")
    assert pow(f, (P - 1) // 2, P) == 1
    y0 = pow(f, (P + 1) // 4, P)
    # [3]P = O direct verification with the ec module
    from ec import Curve
    E = Curve(P, a, B632)
    Pt = (x0, y0)
    assert E.on_curve(Pt)
    assert E.jmul_affine(3, Pt) is None
    assert E.jmul_affine(1, Pt) is not None
    print(f"  point (x0, y0) verified: on-curve, [3]P = O, P != O")

    # --- l = 7 on E(-b_632): g is cubic -> full split + direct [7]P = O
    bm = (-B632) % P
    psi7 = sd.build_psi_odd(7, a, bm, P)
    red7 = sd.Reducer(sd.pscale(pow(psi7[-1], -1, P), psi7, P), P)
    r7 = sd.pow_x_mod(521, red7, P)
    g7 = sd.pgcd(sd.pscale(pow(psi7[-1], -1, P), psi7, P), sd.psub(r7, [0, 1], P), P)
    print(f"\nE(-b_632) psi_7: deg g = {len(g7)-1}")
    assert len(g7) - 1 == 3
    roots = cz_split_roots(g7, P)
    print(f"  split into {len(roots)} rational roots:")
    Em = Curve(P, a, bm)
    for x in roots:
        f7 = (x * x % P * x + a * x + bm) % P
        assert pow(f7, (P - 1) // 2, P) == 1
        y = pow(f7, (P + 1) // 4, P)
        Pt = (x, y)
        assert Em.on_curve(Pt)
        assert Em.jmul_affine(7, Pt) is None
        assert Em.jmul_affine(1, Pt) is not None
        print(f"    x = {hex(x)}  (legendre +1, [7]P = O verified)")
    print("\nrecorded prefixes from the earlier lane record (GRV-058211):")
    print("  psi_3 root on E(+b_632): 0x73c673d0529a3a4d...")
    print("  psi_7 roots on E(-b_632): 0x6baac3167d7e26bacb..., 0x144be9547bf41acf2a..., 0x175fac0129a2c1c416...")


if __name__ == "__main__":
    main()
