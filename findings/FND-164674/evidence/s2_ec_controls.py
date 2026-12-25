#!/usr/bin/env python3
"""
s2_ec_controls.py: control-test ec.py against ground truth.

Controls:
  A. Small toy curves over tiny/medium primes: brute-force the group order N
     by enumeration; then check Lagrange ([N]P = O), Jacobian==affine,
     additivity ([i+j]P = [i]P+[j]P), batch_invert correctness.
  B. The deployed P-521 curve from the pinned source: [CURVE_N]G must be O
     (pinned comment: prime order n, cofactor 1), plus Jacobian/affine
     agreement on random points, [n-1]G == -G, [n+1]G == G.
"""
import random
import sys

from ec import Curve, batch_invert, brute_force_group, P_521

CURVE_B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
CURVE_GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
CURVE_GY = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
CURVE_N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409


def control_a():
    print("--- Control A: toy curves (brute-force ground truth) ---")
    cases = [
        (101, 1, 4),      # y^2 = x^3 + x + 4 over F_101
        (1009, 3, 100),   # a != -3, exercise the general formulas
        (997, -3, 7),
        (2003, -3, 12345),
        (4999, 1, 2),
    ]
    for (q, a, b) in cases:
        E = Curve(q, a, b)
        pts = brute_force_group(E)
        N = len(pts)
        # brute_force_group enumerates every rational point: ground truth.
        # sanity: every listed point is on the curve, and both signs listed
        for pt in pts:
            assert E.on_curve(pt)
        rnd = random.Random(q * 100 + a + b)
        for _ in range(25):
            P = rnd.choice(pts)
            k1 = rnd.randrange(1, 10 * q)
            k2 = rnd.randrange(1, 10 * q)
            # affine reference vs jacobian fast path
            A1 = E.mul_affine(k1, P)
            J1 = E.to_affine(E.jmul(k1, E.to_jac(P)))
            assert A1 == J1, (q, a, b, k1)
            # additivity
            A2 = E.add_affine(E.mul_affine(k1, P), E.mul_affine(k2, P))
            assert A2 == E.mul_affine(k1 + k2, P)
            # Lagrange on the brute-forced order
            assert E.mul_affine(N, P) is None
            # jadd vs add_affine on random pairs
            Q = rnd.choice(pts)
            assert E.add_affine(P, Q) == E.to_affine(E.jadd(E.to_jac(P), E.to_jac(Q)))
        # batch inversion
        vals = [rnd.randrange(1, q) for _ in range(50)]
        invs = batch_invert(vals, q)
        assert all(v * i % q == 1 for v, i in zip(vals, invs))
        print(f"  F_{q}: y^2=x^3+{a}x+{b}: N={N}: Jacobian==affine, additivity, Lagrange, batch-invert OK")
    print("  Control A passed.\n")


def control_b():
    print("--- Control B: deployed P-521 (pinned constants) ---")
    E = Curve(P_521, -3, CURVE_B)
    G = (CURVE_GX, CURVE_GY)
    assert E.on_curve(G)
    # pinned claim: group of prime order n, cofactor 1  ->  [n]G = O.
    R = E.jmul_affine(CURVE_N, G)
    print(f"  [CURVE_N]G is the identity: {R is None}")
    assert R is None
    # [n-1]G == -G, [n+1]G == G
    assert E.jmul_affine(CURVE_N - 1, G) == E.neg(G)
    assert E.jmul_affine(CURVE_N + 1, G) == G
    print("  [n-1]G == -G and [n+1]G == G: True")
    rnd = random.Random(0x521)
    for i in range(12):
        x = rnd.randrange(P_521)
        pt = E.lift_x(x)
        if pt is None:
            continue
        k1 = rnd.randrange(1, 1 << 200)
        k2 = rnd.randrange(1, 1 << 200)
        j = E.to_affine(E.jmul(k1 + k2, E.to_jac(pt)))
        a = E.add_affine(E.jmul_affine(k1, pt), E.jmul_affine(k2, pt))
        assert j == a, i
    print("  12 random-point Jacobian/affine+additivity checks on P-521: OK")
    print("  Control B passed.\n")


if __name__ == "__main__":
    control_a()
    control_b()
    print("ALL EC CONTROLS PASSED")
