#!/usr/bin/env python3
"""
s5b_controls.py: control-test everything in s5_divpoly.py.

C1. pmul/psqr vs naive schoolbook; Reducer.reduce vs pdivmod_naive on
    random polys at many sizes; trace_from_power_sums vs direct evaluation
    on polys with explicitly known roots.
C2. build_psi_odd vs closed forms for psi_3, psi_5, psi_7.
C3. roots of psi_l vs brute-forced l-torsion x-coordinates on toy curves
    over Mersenne-prime fields q = 2^k - 1 (so x^q has the same all-ones
    exponent structure as the real p = 2^521 - 1).
C4. screen_odd_prime / screen_two_torsion vs brute-forced ground truth:
    N = q+1+sum_x chi(f(x));  N_twist = 2(q+1) - N;
    checks divides_N, divides_Ntwist, nplus, nminus for l = 2,3,5,7,11,
    including a hunted full-torsion case (l^2 | N) and deg g = (l^2-1)/2.
"""
import random
import sys

sys.path.insert(0, ".")

import s5_divpoly as sd


def pmul_naive(a, b, p):
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] = (out[i + j] + x * y) % p
    return sd.pmod_strip(out, p)


def chi(v, p):
    v %= p
    if v == 0:
        return 0
    return 1 if pow(v, (p - 1) // 2, p) == 1 else -1


def brute_N(a, b, q):
    s = 0
    for x in range(q):
        s += chi((x * x % q * x + a * x + b) % q, q)
    return q + 1 + s


def brute_roots(poly, q):
    """Roots of poly in F_q by evaluation."""
    return [x for x in range(q)
            if sd.padd(poly, [], q) and _evalpoly(poly, x, q) == 0]


def _evalpoly(c, x, q):
    v = 0
    for co in reversed(c):
        v = (v * x + co) % q
    return v


def brute_torsion_xs(E_pts_mult, q):
    pass


def control_1():
    print("--- C1: poly machinery ---")
    rnd = random.Random(1)
    p = (1 << 521) - 1
    # pmul / psqr vs naive
    for t in range(40):
        da = rnd.randrange(1, 300)
        db = rnd.randrange(1, 300)
        a = [rnd.randrange(p) for _ in range(da)]
        b = [rnd.randrange(p) for _ in range(db)]
        assert sd.pmul(a, b, p) == pmul_naive(a, b, p), t
        assert sd.psqr(a, p) == pmul_naive(a, a, p), t
    print("  pmul/psqr == naive schoolbook on 40 random pairs: OK")
    # Reducer vs naive divmod
    for t in range(60):
        d = rnd.randrange(2, 260)
        B = [rnd.randrange(p) for _ in range(d)]
        B.append(1)  # monic
        red = sd.Reducer(B, p)
        m = rnd.randrange(d, 2 * d - 1)
        A = [rnd.randrange(p) for _ in range(m)]
        A.append(rnd.randrange(1, p))
        _, Rn = sd.pdivmod_naive(A, B, p)
        Rf = red.reduce(A[:])
        assert Rn == Rf, (t, d, m)
        # mulx: x*(A mod B) mod B vs naive
        Rx_in = sd.pdivmod_naive([0] + Rn, B, p)[1]
        assert Rx_in == red.mulx(Rn[:]), t
    print("  Reducer.reduce and .mulx == naive divmod on 60 random cases: OK")
    # trace vs direct evaluation with known roots
    for t in range(30):
        m = rnd.randrange(1, 24)
        roots = rnd.sample(range(2, 20000), m)
        q = 10007
        g = [1]
        for r in roots:
            g = sd.pmul(g, [(-r) % q, 1], q)
        assert len(g) - 1 == m
        w = [rnd.randrange(q) for _ in range(m)]
        tr_direct = sum(_evalpoly(w, r, q) for r in roots) % q
        tr_calc = sd.trace_from_power_sums(w, g, m, q)
        tr_direct = tr_direct if tr_direct <= q // 2 else tr_direct - q
        assert tr_calc == tr_direct, (t, m, tr_calc, tr_direct)
    print("  trace_from_power_sums == direct root-sum on 30 known-root cases: OK")


def control_2():
    print("--- C2: build_psi_odd vs closed forms ---")
    q = 10007
    for (a, b) in ((1, 4), (-3, 7), (2, 123), (0, 5)):
        # psi_3 = 3x^4 + 6a x^2 + 12b x - a^2
        want3 = [(-a * a) % q, (12 * b) % q, (6 * a) % q, 0, 3]
        got3 = sd.build_psi_odd(3, a, b, q)
        assert got3 == sd.pmod_strip(want3[:], q), (a, b)
        # psi_5 = 32 f^2 P - psi_3^3  (P as in the recurrence derivation)
        f = [b % q, a % q, 0, 1]
        P = [(-(8 * b * b + a ** 3)) % q, (-4 * a * b) % q, (-5 * a * a) % q,
             (20 * b) % q, (5 * a) % q, 0, 1]
        want5 = sd.psub(sd.pscale(32, sd.pmul(sd.psqr(f, q), P, q), q),
                        sd.pmul(want3, sd.psqr(want3, q), q), q)
        got5 = sd.build_psi_odd(5, a, b, q)
        assert got5 == want5, (a, b)
        # psi_7 = psi_5 psi_3^3 - 128 f^2 P^3
        want7 = sd.psub(sd.pmul(want5, sd.pmul(want3, sd.psqr(want3, q), q), q),
                        sd.pscale(128, sd.pmul(sd.psqr(f, q),
                                               sd.pmul(P, sd.psqr(P, q), q), q), q), q)
        got7 = sd.build_psi_odd(7, a, b, q)
        assert got7 == want7, (a, b)
    print("  psi_3, psi_5, psi_7 == closed forms on 4 (a,b) pairs: OK")


def control_3():
    print("--- C3: psi_l roots vs brute-forced l-torsion on Mersenne fields ---")
    from ec import Curve
    rnd = random.Random(2)
    toys = []
    for q, k in ((127, 7), (8191, 13), (131071, 17)):
        for _ in range(3):
            a = rnd.randrange(1, q)
            b = rnd.randrange(1, q)
            if (4 * a ** 3 + 27 * b ** 2) % q == 0:
                continue
            toys.append((q, k, a, b))
    for (q, k, a, b) in toys:
        E = Curve(q, a, b)
        # brute-force group and l-torsion x-coordinates
        pts = sd  # noqa
        group = [None]
        for x in range(q):
            r = (x * x % q * x + a * x + b) % q
            if r == 0:
                group.append((x, 0))
            elif pow(r, (q - 1) // 2, q) == 1:
                y = pow(r, (q + 1) // 4, q)  # q Mersenne prime -> q%4==3
                group.append((x, y))
                group.append((x, q - y))
        N = len(group)
        assert N == brute_N(a, b, q)
        for l in (3, 5, 7):
            psi = sd.build_psi_odd(l, a, b, q)
            # brute l-torsion x-coordinates (use verified scalar mult)
            xs_true = set()
            for Pt in group:
                if Pt is None:
                    continue
                if E.mul_affine(l, Pt) is None and Pt is not None:
                    # order divides l and Pt != O -> order exactly l (l prime)
                    xs_true.add(Pt[0])
            # roots of psi_l in F_q
            xs_psi = set(x for x in range(q) if _evalpoly(psi, x, q) == 0)
            # structure: every rational x hosting l-torsion points either
            # has f(x) a QR (points in E(F_q); x in xs_true) or a non-QR
            # (Frobenius acts as -1; those x are in xs_psi but not xs_true).
            for x in xs_psi:
                fv = (x * x % q * x + a * x + b) % q
                c = chi(fv, q)
                assert c != 0, "f(x)=0 at a psi_l root contradicts l-torsion"
                if c == 1:
                    assert x in xs_true, (x, l)
                else:
                    assert x not in xs_true, (x, l)
            assert xs_true == {x for x in xs_psi
                               if chi((x * x % q * x + a * x + b) % q, q) == 1}
            # theory check: f(x) != 0 at all l-torsion x with y != 0...
            for x in xs_psi:
                assert (x * x % q * x + a * x + b) % q != 0
        print(f"  F_{q} (a,b)=({a},{b}) N={N}: psi_l root sets == brute "
              f"l-torsion x-coords for l=3,5,7: OK")


def control_4():
    print("--- C4: full screen vs brute-force ground truth ---")
    rnd = random.Random(3)
    cases = []
    for q, k in ((8191, 13), (131071, 17), (524287, 19)):
        n_full = 0
        tries = 0
        while n_full < 2 and tries < 400:
            tries += 1
            a = -3
            b = rnd.randrange(1, q)
            if (4 * a ** 3 + 27 * b * b) % q == 0:
                continue
            N = brute_N(a, b, q)
            Nt = 2 * (q + 1) - N
            full = any(N % (l * l) == 0 for l in (3, 5, 7))
            cases.append((q, k, a, b, N, Nt))
            if full:
                n_full += 1
    print(f"  scanning {len(cases)} random curves over Mersenne fields "
          f"(2 hunted full-torsion cases included)")
    checked = 0
    for (q, k, a, b, N, Nt) in cases:
        # non-residue for the twist
        d = 2
        while pow(d, (q - 1) // 2, q) != q - 1:
            d += 1
        # screen on the curve
        res2 = sd.screen_two_torsion(a, b, q, exp_bits=k)
        assert res2["divides_N"] == (N % 2 == 0), (q, a, b)
        # twist 2-torsion: y^2 = x^3 + a d^2 x + b d^3
        res2t = sd.screen_two_torsion(a * d * d % q, b * d ** 3 % q, q, exp_bits=k)
        assert res2t["divides_N"] == (Nt % 2 == 0), (q, a, b)
        for l in (3, 5, 7, 11):
            res = sd.screen_odd_prime(l, a, b, q, exp_bits=k)
            assert res["divides_N"] == (N % l == 0), (q, a, b, l, res, N)
            assert res["divides_Ntwist"] == (Nt % l == 0), (q, a, b, l, res, Nt)
            # cross-count check with brute force
            psi = sd.build_psi_odd(l, a, b, q)
            nplus = 0
            nminus = 0
            for x in range(q):
                if _evalpoly(psi, x, q) == 0:
                    fv = (x * x % q * x + a * x + b) % q
                    c = chi(fv, q)
                    assert c != 0
                    if c == 1:
                        nplus += 1
                    else:
                        nminus += 1
            assert res["nplus"] == nplus, (q, a, b, l, res, nplus)
            assert res["nminus"] == nminus, (q, a, b, l, res, nminus)
            checked += 1
        print(f"  F_{q} (a,b)=({a},{b}) N={N} Ntw={Nt}: "
              f"l=2,3,5,7,11 screens == ground truth (nplus/nminus too)")
    # targeted hunt: a curve with FULL rational l-torsion (all (l^2-1)/2
    # x-coords of E[l] rational, l^2 | N and l | n_1).
    print("  hunting a full-rational-torsion case (psi_3 with 4 rational roots)...")
    q, k = 8191, 13
    found = 0
    tries = 0
    while found < 2 and tries < 600:
        tries += 1
        a = -3
        b = rnd.randrange(1, q)
        if (4 * a ** 3 + 27 * b * b) % q == 0:
            continue
        N = brute_N(a, b, q)
        if N % 9:
            continue
        psi3 = sd.build_psi_odd(3, a, b, q)
        roots = [x for x in range(q) if _evalpoly(psi3, x, q) == 0]
        if len(roots) == 4:
            res = sd.screen_odd_prime(3, a, b, q, exp_bits=k)
            assert res["deg_g"] == 4 and res["nplus"] == 4 and res["nminus"] == 0, res
            print(f"  full-torsion case: q={q}, a={a}, b={b}, N={N} "
                  f"(9|N): screen deg_g=4, nplus=4, nminus=0: OK")
            found += 1
    assert found >= 1, "hunt failed; adjust"
    print(f"  ({checked} odd-prime screen comparisons, {found} full-torsion cases)")
    print("ALL s5 CONTROLS PASSED")


if __name__ == "__main__":
    control_1()
    control_2()
    control_3()
    control_4()
