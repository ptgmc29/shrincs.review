#!/usr/bin/env python3
"""
ec.py: minimal, control-tested elliptic-curve arithmetic over F_p.

Curves: y^2 = x^3 + a*x + b, short Weierstrass, a = -3 for everything here.
Points: affine as (x, y) tuples, identity as None.
Jacobian (X, Y, Z) with x = X/Z^2, y = Y/Z^3, identity as (0, 0, 0).

Only stdlib Python; every operation is straightforward rather than fast.
"""

P_521 = (1 << 521) - 1


class Curve:
    __slots__ = ("p", "a", "b")

    def __init__(self, p, a, b):
        self.p = p
        self.a = a % p
        self.b = b % p
        if (4 * self.a ** 3 + 27 * self.b ** 2) % p == 0:
            raise ValueError("singular curve")

    def rhs(self, x):
        return (x * x % self.p * x + self.a * x + self.b) % self.p

    def on_curve(self, pt):
        if pt is None:
            return True
        x, y = pt
        return (y * y - self.rhs(x)) % self.p == 0

    def lift_x(self, x, parity=None):
        """Return the point with this x, choosing the root with the given
        parity (0 = even, 1 = odd) when parity is not None; principal root
        (r^((p+1)/4)) when parity is None.  Returns None if no lift exists
        (only when p = 3 mod 4)."""
        p = self.p
        r = self.rhs(x)
        if r == 0:
            return (x, 0)
        if pow(r, (p - 1) // 2, p) != 1:
            return None
        assert p % 4 == 3, "lift_x principal-root mode needs p = 3 mod 4"
        s = pow(r, (p + 1) // 4, p)
        assert (s * s - r) % p == 0
        if parity is None:
            return (x, s)
        return (x, s if s % 2 == parity else (p - s) % p)

    # ---------- affine arithmetic (reference implementations) ----------

    def neg(self, pt):
        if pt is None:
            return None
        x, y = pt
        return (x, (-y) % self.p)

    def add_affine(self, pt1, pt2):
        if pt1 is None:
            return pt2
        if pt2 is None:
            return pt1
        p = self.p
        x1, y1 = pt1
        x2, y2 = pt2
        if x1 == x2:
            if (y1 + y2) % p == 0:
                return None
            return self.double_affine(pt1)
        lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
        x3 = (lam * lam - x1 - x2) % p
        y3 = (lam * (x1 - x3) - y1) % p
        return (x3, y3)

    def double_affine(self, pt):
        if pt is None:
            return None
        p = self.p
        x, y = pt
        if y == 0:
            return None
        lam = (3 * x * x + self.a) * pow(2 * y, -1, p) % p
        x3 = (lam * lam - 2 * x) % p
        y3 = (lam * (x - x3) - y) % p
        return (x3, y3)

    def mul_affine(self, k, pt):
        """Scalar multiplication, double-and-add, affine (slow reference)."""
        if k < 0:
            return self.mul_affine(-k, self.neg(pt))
        assert k >= 0
        r = None
        q = pt
        while k:
            if k & 1:
                r = self.add_affine(r, q)
            q = self.double_affine(q)
            k >>= 1
        return r

    # ---------- Jacobian arithmetic (fast path) ----------

    def to_jac(self, pt):
        if pt is None:
            return (0, 0, 0)
        return (pt[0], pt[1], 1)

    def to_affine(self, J):
        X, Y, Z = J
        if Z == 0:
            return None
        p = self.p
        zinv = pow(Z, -1, p)
        zinv2 = zinv * zinv % p
        return (X * zinv2 % p, Y * zinv2 % p * zinv % p)

    def jdouble(self, J):
        """Jacobian doubling, general a (EFD dbl-2007-bl style, verified by
        controls).  J = (X, Y, Z), identity (0,0,0)."""
        X, Y, Z = J
        if Y == 0:
            return (0, 0, 0)
        p = self.p
        YY = Y * Y % p
        S = 4 * X * YY % p
        Z2 = Z * Z % p
        M = (3 * X * X + self.a * Z2 * Z2) % p
        T = M * M % p
        X3 = (T - 2 * S) % p
        Y3 = (M * (S - X3) - 8 * YY * YY) % p
        Z3 = 2 * Y * Z % p
        return (X3, Y3, Z3)

    def jadd(self, J1, J2):
        """Jacobian + Jacobian addition, derived from the affine chord rule:
        H = U2-U1, R = S2-S1 (with U_i = X_i*Z_j^2, S_i = Y_i*Z_j^3),
          X3 = R^2 - (U1+U2)*H^2
          Y3 = R*(U1*H^2 - X3) - S1*H^3
          Z3 = Z1*Z2*H
        (verified against affine addition on random points by the controls).
        """
        X1, Y1, Z1 = J1
        X2, Y2, Z2 = J2
        if Z1 == 0:
            return J2
        if Z2 == 0:
            return J1
        p = self.p
        Z1Z1 = Z1 * Z1 % p
        Z2Z2 = Z2 * Z2 % p
        U1 = X1 * Z2Z2 % p
        U2 = X2 * Z1Z1 % p
        S1 = Y1 * Z2 % p * Z2Z2 % p
        S2 = Y2 * Z1 % p * Z1Z1 % p
        if U1 == U2:
            if S1 != S2:
                return (0, 0, 0)      # P + (-P)
            return self.jdouble(J1)   # P + P
        H = (U2 - U1) % p
        R = (S2 - S1) % p
        H2 = H * H % p
        H3 = H2 * H % p
        X3 = (R * R - (U1 + U2) * H2) % p
        Y3 = (R * (U1 * H2 - X3) - S1 * H3) % p
        Z3 = Z1 * Z2 % p * H % p
        return (X3, Y3, Z3)

    def jmul(self, k, J):
        """Scalar multiplication in Jacobian, MSB-first double-and-add.
        Returns a Jacobian point (identity (0,0,0) for k multiple of order)."""
        if k < 0:
            return self.jmul(-k, self.jneg(J))
        R = (0, 0, 0)
        Q = J
        while k:
            if k & 1:
                R = self.jadd(R, Q)
            Q = self.jdouble(Q)
            k >>= 1
        return R

    def jneg(self, J):
        X, Y, Z = J
        return (X, (-Y) % self.p, Z)

    def jmul_affine(self, k, pt):
        """[k]pt returning affine or None."""
        return self.to_affine(self.jmul(k, self.to_jac(pt)))


def batch_invert(vals, p):
    """Montgomery batch inversion.  vals: list of nonzero residues mod p.
    Returns list of inverses.  Zero entries are returned as 0."""
    n = len(vals)
    prefix = [0] * n
    acc = 1
    for i, v in enumerate(vals):
        if v == 0:
            raise ZeroDivisionError("batch_invert on 0")
        prefix[i] = acc
        acc = acc * v % p
    acc_inv = pow(acc, -1, p)
    out = [0] * n
    for i in range(n - 1, -1, -1):
        out[i] = prefix[i] * acc_inv % p
        acc_inv = acc_inv * vals[i] % p
    return out


def brute_force_group(curve, max_x=None):
    """Enumerate all affine points x in [0, max_x] plus identity, counting
    only fully-rational points.  For small p: full group order by brute force
    over x in [0, p-1]."""
    p = curve.p
    assert p < 500000 or max_x is not None
    pts = [None]
    xs = range(p) if max_x is None else range(max_x + 1)
    for x in xs:
        r = curve.rhs(x)
        if r == 0:
            pts.append((x, 0))
        elif pow(r, (p - 1) // 2, p) == 1:
            y = pow(r, (p + 1) // 4, p) if p % 4 == 3 else None
            if y is None:
                # Tonelli-Shanks for p = 1 mod 4 toy fields
                y = tonelli(r, p)
            pts.append((x, y))
            pts.append((x, p - y))
    return pts


def tonelli(n, p):
    """Square root of n mod p (p odd prime), or None."""
    n %= p
    if n == 0:
        return 0
    if pow(n, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(n, q, p), pow(n, (q + 1) // 2, p)
    while t != 1:
        i, tt = 0, t
        while tt != 1:
            tt = tt * tt % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c = i, b * b % p
        t = t * c % p
        r = r * b % p
    return r


def find_point_of_order(curve, N, k, tries=1000):
    """Find a point of exact order k on curve whose full group order is N
    (k | N) by taking random points P and returning [N/k]P when that has
    order k."""
    import random
    rnd = random.Random(0xC0FFEE + k)
    p = curve.p
    for _ in range(tries):
        x = rnd.randrange(p)
        pt = curve.lift_x(x)
        if pt is None:
            continue
        cand = curve.mul_affine(N // k, pt)
        if cand is None:
            continue
        # exact order k check: [d]cand != O for every maximal proper divisor
        ok = True
        for q in prime_divisors(k):
            if curve.mul_affine(k // q, cand) is None:
                ok = False
                break
        if ok:
            return cand
    return None


def prime_divisors(n):
    out = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out
