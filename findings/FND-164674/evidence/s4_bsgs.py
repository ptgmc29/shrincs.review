#!/usr/bin/env python3
"""
s4_bsgs.py: baby-step giant-step order determination / lower bound.

  bsgs_order(E, P, s):
      baby steps [j]P for 1 <= j < s, giant steps [i*s]P for 1 <= i <= s.
      If ord(P) <= s^2, returns the exact order; else returns None, which
      proves ord(P) > s^2.

Self-tests: exact orders are established on toy curves by brute force and
must be reproduced by bsgs_order, both in "found" cases (s large enough) and
in "bound" cases (s small so that the order exceeds s^2, must return None
and not some wrong number).
"""
import sys

from ec import Curve, batch_invert, P_521

K = 1024  # batch-conversion block size


def _exact_order_from_multiple(E, P, m):
    """Given [m]P = O, return the exact order of P (descent on prime factors)."""
    assert m >= 1
    # factor m (m <= 2^63 in practice here)
    n = m
    qs = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            qs.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        qs.append(n)
    for q in qs:
        while m % q == 0:
            cand = m // q
            if E.jmul_affine(cand, P) is None:
                m = cand
            else:
                break
    return m


def bsgs_order(E, P, s, progress=None):
    """Return exact ord(P) if ord(P) <= s*s, else None (proving ord > s^2)."""
    if P is None:
        return 1
    p = E.p
    PJ = E.to_jac(P)

    # ---------------- baby steps ----------------
    table = {}
    cur = PJ  # [1]P
    buf = []
    order_hit = None
    for j in range(1, s):
        if cur[2] == 0:  # [j]P = O
            order_hit = j  # first hit => exact order
            break
        buf.append((j, cur))
        if len(buf) >= K:
            hit = _flush_baby(E, table, buf, P)
            if hit:
                return hit
            buf = []
        cur = E.jadd(cur, PJ)
    if order_hit is not None:
        return order_hit
    if buf:
        hit = _flush_baby(E, table, buf, P)
        if hit:
            return hit

    # ---------------- giant steps ----------------
    Q = E.jmul(s, PJ)          # [s]P
    if Q[2] == 0:
        # ord divides s
        return _exact_order_from_multiple(E, P, s)
    Qaff = E.to_affine(Q)
    QJ = E.to_jac(Qaff)        # Z = 1 for mixed additions
    gcur = QJ                  # [i*s]P, i = 1
    buf = []
    for i in range(1, s + 1):
        if gcur[2] == 0:
            return _exact_order_from_multiple(E, P, i * s)
        buf.append((i, gcur))
        if len(buf) >= K:
            hit = _flush_giant(E, table, buf, s, P)
            if hit:
                return hit
            buf = []
            if progress and (i // K) % 32 == 0:
                progress(i)
        if i < s:
            gcur = E.jadd(gcur, QJ)
    if buf:
        hit = _flush_giant(E, table, buf, s, P)
        if hit:
            return hit
    return None  # no order <= s^2


def _flush_baby(E, table, buf, P):
    """Convert buffered Jacobian baby steps to affine, insert into table.
    Returns an exact order if an x-collision or identity is resolved."""
    p = E.p
    pts = [(j, X, Y, Z) for (j, (X, Y, Z)) in buf]
    zs = [Z for (_, _, _, Z) in pts]
    invs = batch_invert(zs, p)
    for (j, X, Y, Z), zi in zip(pts, invs):
        zi2 = zi * zi % p
        x = X * zi2 % p
        if x in table:
            j2 = table[x]
            # [j]P = +/- [j2]P
            for m in (abs(j - j2), j + j2):
                if m >= 1 and E.jmul_affine(m, P) is None:
                    return _exact_order_from_multiple(E, P, m)
            raise AssertionError("x-collision without order?!")
        table[x] = j
    return None


def _flush_giant(E, table, buf, s, P):
    p = E.p
    pts = [(i, X, Y, Z) for (i, (X, Y, Z)) in buf]
    zs = [Z for (_, _, _, Z) in pts]
    invs = batch_invert(zs, p)
    for (i, X, Y, Z), zi in zip(pts, invs):
        zi2 = zi * zi % p
        x = X * zi2 % p
        if x in table:
            j = table[x]
            for m in (i * s - j, i * s + j):
                if m >= 1 and E.jmul_affine(m, P) is None:
                    return _exact_order_from_multiple(E, P, m)
            raise AssertionError("giant x-collision without order?!")
    return None


# ---------------------------------------------------------------- self-tests

def _brute_order(E, P, N):
    """Exact order by iterating multiples (toy sizes only).
    cur = [k]P throughout; loop exits with k = ord."""
    cur = P
    k = 1
    while cur is not None:
        cur = E.add_affine(cur, P)
        k += 1
        assert k <= N + 2
    return k


def self_test():
    print("--- BSGS self-tests (brute-force ground truth) ---")
    cases = [(101, 1, 4), (997, -3, 7), (4999, 1, 2), (2003, -3, 12345)]
    import random
    for (q, a, b) in cases:
        E = Curve(q, a, b)
        from ec import brute_force_group
        pts = brute_force_group(E)
        N = len(pts)
        rnd = random.Random(q + a + b)
        for _ in range(8):
            P = rnd.choice(pts)
            if P is None:
                continue
            true_ord = _brute_order(E, P, N)
            # found case: s a bit larger than sqrt(order)
            s = 1
            while s * s < true_ord:
                s *= 2
            s *= 2
            got = bsgs_order(E, P, s)
            assert got == true_ord, (q, P, true_ord, got, s)
            # bound case: s^2 < true_ord must give None
            s2 = 2
            while s2 * s2 >= true_ord:
                s2 = (s2 // 2) or 1
                if s2 == 1:
                    break
            if s2 * s2 < true_ord and s2 > 1:
                got2 = bsgs_order(E, P, s2)
                assert got2 is None, (q, P, true_ord, got2, s2)
        print(f"  F_{q}: N={N}: 8 random points, exact orders reproduced; "
              f"bound cases correctly return None")
    # negative control at full size: deployed G has order n >> any B we use
    E = Curve(P_521, -3,
               0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00)
    G = (0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66,
         0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650)
    got = bsgs_order(E, G, 1 << 12)  # B = 2^24; true order ~ 2^521
    print(f"  deployed P-521 G with B=2^24: returns {got} (expected None)")
    assert got is None
    # positive control at full size: [k]G has order n/gcd(n,k)=n (n prime),
    # so still None; instead test a *small* multiple: take Q=[n]G... identity.
    # A true positive full-size control: point of order 2 is impossible (a2!=0);
    # use the toy cases above for positives.
    print("  BSGS self-tests passed.\n")


def real_run(which, s_exp):
    B632 = 0x35c435ac393bb2da2e4e3677d842a9c64db5994fa9c10d852c98bccc8d5735a1b27755f6c08947bc5b7e31405967ab5629f456f9f6aedc7940031c04fc37cbe5ce
    GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
    Y_PLUS = 0xd68b26450ce5ca9586447d4a19bbbf02a4f0f3e2e8146d1c7f99f28ae0c00a532cc8184bb13df492367967f7de365c961b0992d386b0b369199ca4030d1423b91d
    Y_MINUS = 0xc2214b4b401613f111ac314765b30724a792993ce99fa911259b87d23ea9ba925b5e6655defc84d5c65389f491cbe76e40a12cab6c892ce7912b26d550727289a4
    if which == "plus":
        E = Curve(P_521, -3, B632)
        P = (GX, Y_PLUS)
    else:
        E = Curve(P_521, -3, (-B632) % P_521)
        P = (GX, Y_MINUS)
    assert E.on_curve(P)
    s = 1 << s_exp
    import time
    t0 = time.time()

    def progress(i):
        el = time.time() - t0
        print(f"  [{which}] giant {i}/{s} ({el:.0f}s)", flush=True)

    r = bsgs_order(E, P, s, progress=progress)
    dt = time.time() - t0
    if r is None:
        print(f"[{which}] RESULT: no order <= 2^{2*s_exp}; "
              f"i.e. ord(P_{which}) > 2^{2*s_exp}   [{dt:.0f}s]", flush=True)
    else:
        print(f"[{which}] RESULT: ord(P_{which}) = {r} (factors: "
              f"{_facstr(r)})   [{dt:.0f}s]", flush=True)


def _facstr(m):
    qs = []
    n = m
    d = 2
    while d * d <= n and d < 10 ** 6:
        if n % d == 0:
            qs.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        qs.append(n)
    return " * ".join(str(x) for x in qs)


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        self_test()
    elif sys.argv[1] == "run":
        real_run(sys.argv[2], int(sys.argv[3]))
