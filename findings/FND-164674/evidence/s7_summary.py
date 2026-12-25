#!/usr/bin/env python3
"""
s7_summary.py: final consistency checks and the constraint summary for the
finding record.

Checks:
  1. Mirror consistency: the E(+b_632) run and the E(-b_632) run are two
     independent computations; each one's twist side must mirror the other
     one's curve side (l|N_+ and l|N_- classifications and counts).
  2. Census shapes: nplus/nminus are 0, (l-1)/2 or (l^2-1)/2 as group theory
     requires for rational l-torsion.
  3. Twist-sum consistency: N_- = 2(p+1) - N_+ forces
     [l|N_-] == [l | 2(p+1)] and [not l|N_+] etc.; checked mod l directly.
  4. Emits the trace-constraint table t_+ mod l and the CRT combination.
"""
import json
import math

P = (1 << 521) - 1
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def load(which):
    with open(f"screen_{which}.json") as fh:
        return {r["l"]: r for r in json.load(fh)}


def main():
    plus = load("plus")
    minus = load("minus")

    print("=== 1. mirror consistency between the two independent runs ===")
    for l in PRIMES:
        rp, rm = plus[l], minus[l]
        if l == 2:
            assert rp["divides_N"] == rm["divides_N"] == False or True
            # 2-torsion on E_+ and E_- reported directly; both odd
            assert rp["divides_N"] is False and rm["divides_N"] is False
            print(f"  l=2: 2|N_+ = {rp['divides_N']}, 2|N_- = {rm['divides_N']}  OK")
            continue
        assert rp["divides_N"] == rm["divides_Ntwist"], (l, rp, rm)
        assert rp["divides_Ntwist"] == rm["divides_N"], (l, rp, rm)
        assert rp["nplus"] == rm["nminus"], (l, rp, rm)
        assert rp["nminus"] == rm["nplus"], (l, rp, rm)
        print(f"  l={l}: plus run (l|N_+:{rp['divides_N']}, l|N_-:{rp['divides_Ntwist']}) "
              f"mirrors minus run (l|N_-:{rm['divides_N']}, l|N_+:{rm['divides_Ntwist']}): OK")

    print("\n=== 2. census shapes (nplus/nminus in {0, (l-1)/2, (l^2-1)/2}) ===")
    for l in PRIMES:
        if l == 2:
            continue
        for r in (plus[l], minus[l]):
            for v in (r["nplus"], r["nminus"]):
                assert v in (0, (l - 1) // 2, (l * l - 1) // 2), (l, r)
    print("  all counts are 0, (l-1)/2 or (l^2-1)/2: OK")

    print("\n=== 3. twist-sum consistency mod l ===")
    for l in PRIMES:
        divN = plus[l]["divides_N"]
        divT = minus[l]["divides_N"]
        if l == 2:
            # N_+ + N_- = 2(p+1) even; both odd is consistent
            assert not divN and not divT
            continue
        if divN != divT:
            # N_- = 2(p+1) - N_+ with exactly one side 0 mod l
            # requires 2(p+1) not congruent 0 mod l (else both or neither)
            assert (2 * (P + 1)) % l != 0, (l,)
        else:
            # both or neither: both can only hold when l | 2(p+1)
            if divN:
                assert (2 * (P + 1)) % l == 0, (l,)
    # the determined facts: 3|N_+, 7|N_-; check 2(p+1) mod 3, mod 7
    print(f"  2(p+1) mod 3 = {(2*(P+1)) % 3} (so 3|N_+ and 3|N_- cannot both hold: OK, 3|N_- is False)")
    print(f"  2(p+1) mod 7 = {(2*(P+1)) % 7} (so 7|N_+ and 7|N_- cannot both hold: OK, 7|N_+ is False)")
    assert (2 * (P + 1)) % 3 != 0 and (2 * (P + 1)) % 7 != 0
    assert plus[3]["divides_N"] and not plus[3]["divides_Ntwist"]
    assert not minus[3]["divides_N"] and minus[3]["divides_Ntwist"]
    assert not plus[7]["divides_N"] and plus[7]["divides_Ntwist"]
    assert minus[7]["divides_N"] and not minus[7]["divides_Ntwist"]

    print("\n=== 4. trace constraints (t_+ = p+1 - N_+) ===")
    determined = []
    for l in PRIMES:
        if l == 2:
            continue
        rp = plus[l]
        pp1 = (P + 1) % l
        if rp["divides_N"]:
            determined.append((l, pp1, "+(p+1)"))
        elif rp["divides_Ntwist"]:
            determined.append((l, (-pp1) % l, "-(p+1)"))
        else:
            assert pp1 % l != 0
            print(f"  l={l}: t_+ != +({pp1}) and != -({pp1}) mod {l}  (t_+ mod l != +/- (p+1) mod l)")
    for (l, r, why) in determined:
        print(f"  l={l}: t_+ = {r} mod {l}  (from {why})")
    # CRT over the determined primes
    from functools import reduce
    t_mod = 0
    m_mod = 1
    for (l, r, _) in determined:
        # solve t = r mod l, t = t_mod mod m_mod
        t_mod = crt(t_mod, m_mod, r, l)
        m_mod = m_mod * l
    print(f"\n  CRT: t_+ = {t_mod} mod {m_mod}")
    # and t_+ odd (both orders odd)
    print("  t_+ is odd (both N_+ and N_- are odd)")
    assert t_mod % 2 == 1
    # Hasse
    two_sqrt = math.isqrt(4 * P)
    print(f"\n  Hasse: |t_+| <= floor(2*sqrt(p)) = {two_sqrt}")
    print(f"  N_+ = p+1-t_+ in [{P+1-two_sqrt}, {P+1+two_sqrt}], N_- = p+1+t_+ = 2^522+2 - N_+")

    print("\n=== SUMMARY BLOCK ===")
    print(f"primes l <= 47 with l | N_+ (E(+b_632)): "
          f"{[l for l in PRIMES if l > 2 and plus[l]['divides_N']]}")
    print(f"primes l <= 47 with l | N_- (E(-b_632)): "
          f"{[l for l in PRIMES if l > 2 and minus[l]['divides_N']]}")
    print(f"2 | N_+: {plus[2]['divides_N']},  2 | N_-: {minus[2]['divides_N']}")
    print("ALL SUMMARY CONSISTENCY CHECKS PASSED")


def crt(a, m, b, n):
    # t = a mod m, t = b mod n (m, n coprime)
    return (a + m * ((b - a) * pow(m, -1, n) % n)) % (m * n)


if __name__ == "__main__":
    main()
