#!/usr/bin/env python3
"""
s6_cm.py: CM screens for E(+/-b_632) over F_p, p = 2^521-1.

1. j-invariant of E(+/-b_632) vs the thirteen class-number-one CM orders
   (the nine Heegner discriminants plus conductors 2,2,3,2 in -3,-4,-7).
2. Cornacchia census: which negative discriminants D = 0,1 mod 4,
   |D| <= 500, admit 4p = t^2 + |D| v^2 at all.  A curve over F_p with CM
   by an order of discriminant D must satisfy this norm equation, so any D
   with no representation is impossible for ANY curve over this p.
3. For each feasible D, the possible traces t (which pin N = p+1-+t for a
   CM curve with that D).

Controls (control_cm_toy): Cornacchia vs brute-force enumeration of all
|t| <= 2*sqrt(q) on Mersenne-prime toy fields; j formula vs known j=0,
j=1728 curves; j(E) == j(twist).
"""
import math
import sys


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def sqrt_mod_p(a, p):
    """p = 3 mod 4 prime."""
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    r = pow(a, (p + 1) // 4, p)
    assert r * r % p == a
    return r


def cornacchia(d, m, p):
    """All x >= 0 with x^2 + d y^2 = m for some y >= 1 (d >= 1, gcd side
    conditions ignored; validated by brute force in the toy control)."""
    # need sqrt of -d mod m; m is p or 4p (p = 3 mod 4)
    # returns sorted list of distinct x values
    xs = []
    cands = []
    rp = sqrt_mod_p((-d) % p, p)
    if rp is None:
        return []
    if m == p:
        cands = [rp, p - rp]
    elif m == 4 * p:
        # -d mod 4 is 0 or 1; CRT with each square root mod 4
        for s4 in (0, 1, 2, 3):
            if s4 * s4 % 4 != (-d) % 4:
                continue
            # x = s4 mod 4, x = +-rp mod p
            for rpp in (rp, p - rp):
                # CRT: x = s4 + 4k, s4 + 4k = rpp mod p
                k = (rpp - s4) * pow(4, -1, p) % p
                x0 = s4 + 4 * k
                cands.append(x0 % (4 * p))
    else:
        raise ValueError
    s = math.isqrt(m)
    for x0 in cands:
        x0 = min(x0, m - x0) if x0 != 0 else m  # x0 in [1, m/2] preferred
        if x0 == 0:
            continue
        r0, r1 = m, x0
        while r1 * r1 > m:
            r0, r1 = r1, r0 % r1
            if r1 == 0:
                break
        if r1 == 0:
            continue
        x = r1
        if x > s:
            continue
        rem = m - x * x
        if rem % d:
            continue
        y2 = rem // d
        y = math.isqrt(y2)
        if y * y == y2 and y >= 1 and x * x + d * y * y == m:
            xs.append((x, y))
    # dedupe
    return sorted(set(xs))


def feasible_traces(D_abs, p):
    """D_abs = |D| with D = -D_abs = 0 or 1 mod 4 (so D_abs % 4 in {0,3}).
    Return all (t, v), t >= 0, v >= 1, with t^2 + D_abs v^2 = 4p.
    gcd(t,v) can be 1 or 2; g=2 reps are exactly doubled reps of p."""
    if D_abs % 4 not in (0, 3):
        raise ValueError("not a discriminant absolute value")
    if D_abs % 4 == 0:
        # t even forced: t = 2t', t'^2 + (D_abs/4) v^2 = p (all primitive)
        reps = cornacchia(D_abs // 4, p, p)
        return sorted(set((2 * x, y) for (x, y) in reps))
    # D_abs % 4 == 3: primitive reps of 4p (gcd 1) ...
    out = set()
    for (x, y) in cornacchia(D_abs, 4 * p, p):
        out.add((x, y))
    # ... plus doubled reps of p (gcd(t,v) = 2)
    for (x, y) in cornacchia(D_abs, p, p):
        out.add((2 * x, 2 * y))
    return sorted(out)


# the thirteen class-number-one orders (Heegner D and conductors)
CM1 = {
    -3: 0,
    -4: 1728,
    -7: -3375,
    -8: 8000,
    -11: -32768,
    -12: 54000,
    -16: 287496,
    -19: -884736,
    -27: -12288000,
    -28: 16581375,
    -43: -884736000,
    -67: -147197952000,
    -163: -262537412640768000,
}


def j_invariant(a, b, p):
    """j = 1728 * 4a^3 / (4a^3 + 27b^2) for y^2 = x^3 + a x + b."""
    num = 1728 * 4 * a ** 3 % p
    den = (4 * a ** 3 + 27 * b * b) % p
    assert den != 0
    return num * pow(den, -1, p) % p


def control_cm_toy():
    print("--- CM controls on toy fields ---")
    # j formula basics
    q = 8191
    assert j_invariant(1, 0, q) == 1728
    assert j_invariant(0, 1, q) == 0
    # twist-invariance of j
    for (a, b) in ((1, 4), (-3, 7), (5, 12345)):
        d = 2
        while pow(d, (q - 1) // 2, q) != q - 1:
            d += 1
        j1 = j_invariant(a, b, q)
        j2 = j_invariant(a * d * d % q, b * d ** 3 % q, q)
        assert j1 == j2, (a, b)
    print(f"  j(1,0)=1728, j(0,1)=0, j(twist)=j(curve) over F_{q}: OK")
    # Cornacchia vs brute force on Mersenne toys
    for q in (127, 8191, 131071):
        tmax = 2 * math.isqrt(q) + 2
        dmax = min(129, q - 1)  # need gcd(D_abs, q) = 1; q prime, so D_abs < q
        brute = {}
        for D_abs in range(3, dmax + 1):
            if D_abs % 4 in (1, 2):
                continue  # D = -D_abs must be 0 or 1 mod 4 -> D_abs 0 or 3 mod 4
            brute[D_abs] = []
            for t in range(0, tmax + 1):
                rem = 4 * q - t * t
                if rem <= 0:
                    continue
                if rem % D_abs:
                    continue
                v2 = rem // D_abs
                v = math.isqrt(v2)
                if v * v == v2 and v >= 1:
                    brute[D_abs].append((t, v))
        ok_all = True
        for D_abs in range(3, dmax + 1):
            if D_abs % 4 in (1, 2):
                continue
            got = feasible_traces(D_abs, q)
            want = sorted(set(brute[D_abs]))
            if got != want:
                ok_all = False
                print(f"  MISMATCH q={q} D={D_abs}: cornacchia {got} brute {want}")
        assert ok_all
        print(f"  q={q}: Cornacchia == brute-force representation sets "
              f"for all |D| in [3,129], D_abs = 0 or 3 mod 4: OK")
    print("  CM controls passed.\n")


def real():
    p = (1 << 521) - 1
    assert p % 4 == 3
    B632 = 0x35c435ac393bb2da2e4e3677d842a9c64db5994fa9c10d852c98bccc8d5735a1b27755f6c08947bc5b7e31405967ab5629f456f9f6aedc7940031c04fc37cbe5ce
    a = -3
    print("=== j-invariants and class-number-one CM check ===")
    js = {}
    for nm, b in (("E(+b_632)", B632), ("E(-b_632)", (-B632) % p)):
        js[nm] = j_invariant(a, b, p)
        print(f"  j({nm}) mod p = {js[nm]}")
    # twist-invariance
    assert js["E(+b_632)"] == js["E(-b_632)"]
    print("  j(E(+b_632)) == j(E(-b_632))  (twist pair): True")
    hits = [D for D, jv in CM1.items() if jv % p in js.values()]
    print(f"  matches among the 13 class-number-one CM j-values: "
          f"{hits if hits else 'NONE'}")
    for D, jv in CM1.items():
        assert jv % p not in js.values()
    print("  -> no CM by any class-number-one order (for either twist)")
    print("\n=== Cornacchia census: |D| <= 500, D = 0,1 mod 4 ===")
    feasible = {}
    for D_abs in range(3, 501):
        if D_abs % 4 in (1, 2):
            continue
        reps = feasible_traces(D_abs, p)
        if reps:
            feasible[-D_abs] = reps
    print(f"  discriminants with a representation 4p = t^2 + |D| v^2:")
    for D in sorted(feasible):
        reps = feasible[D]
        print(f"    D = {D}: traces t in "
              f"{sorted(set([t for (t, v) in reps] + [-t for (t, v) in reps]))}")
    cm1_feasible = [D for D in CM1 if D in feasible]
    print(f"  class-number-one discriminants that are even feasible: "
          f"{cm1_feasible if cm1_feasible else 'none of the 13 by trace-set'}")
    # CM-1 j check remains decisive for those
    print("\n=== summary ===")
    print("  - j(E(+/-b_632)) matches no class-number-one CM j-value")
    feas_list = sorted(feasible)
    print(f"  - feasible |D|<=500 discriminants at all: {feas_list}")
    print("  - any CM of E(+/-b_632) would need disc in the feasible list;")
    print("    for feasible D with class number >= 2 the CM j-check above")
    print("    does not exclude, but the point-count shortcut would still")
    print("    require the Hilbert class polynomial for that D.")


if __name__ == "__main__":
    control_cm_toy()
    real()
