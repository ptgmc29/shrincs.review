#!/usr/bin/env python3
"""
s5_divpoly.py: rational small-torsion screens on E(+/-b_632) over F_p.

For each odd prime l:
  * build the l-division polynomial psi_l (x-polynomial) from the
    ODD/EVEN recurrence for psi_{2k+1}, psi_{2k}/(2y);
  * r = x^p mod psi_l  (520 x [square; reduce; times x]);
  * g = gcd(psi_l, r - x)  = the part of psi_l that splits over F_p;
    deg g > 0  <=>  l | N or l | N_twist;
  * classify: in A = F_p[x]/(g), w = f^((p-1)/2) where f = x^3+ax+b;
    Tr_A(w) = sum over roots x_i of g of chi(f(x_i)) = #plus - #minus,
    #plus = rational x with f(x) a QR  ->  l | N   (points (x, +/-y) in E(F_p));
    #minus = rational x with f(x) a non-QR -> l | N_twist (Frobenius = -1
             on the l-torsion over x_i).
For l = 2: rational 2-torsion exists iff gcd(x^3+ax+b, x^p-x) != 1.

Everything is control-tested in s5b_controls.py against brute force on toy
curves (orders, torsion, twist orders) before the real runs.
"""
import json
import sys

# ---------------------------------------------------------------------------
# polynomial arithmetic over F_p: lists of coefficients, c[i] = coeff of x^i
# ---------------------------------------------------------------------------

SLOT_BYTES = 133  # 1064 bits per coefficient slot; product coefficients
                  # <= 1105 * (p-1)^2 < 2^1053 < 2^1064 for p = 2^521-1


def _pack(c, slot=SLOT_BYTES):
    return int.from_bytes(b"".join(x.to_bytes(slot, "little") for x in c), "little")


def _unpack(v, n, slot=SLOT_BYTES):
    b = v.to_bytes(slot * n + 32, "little")
    return [int.from_bytes(b[i * slot:(i + 1) * slot], "little") for i in range(n)]


def pmod_strip(c, p):
    while c and c[-1] % p == 0:
        c.pop()
    return c


def pmul(a, b, p):
    if not a or not b:
        return []
    la, lb = len(a), len(b)
    out = _unpack(_pack(a) * _pack(b), la + lb - 1)
    return pmod_strip([x % p for x in out], p)


def psqr(a, p):
    if not a:
        return []
    out = _unpack(_pack(a) * _pack(a), 2 * len(a) - 1)
    return pmod_strip([x % p for x in out], p)


def padd(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i, x in enumerate(a):
        out[i] = x
    for i, x in enumerate(b):
        out[i] = (out[i] + x) % p
    return pmod_strip(out, p)


def psub(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i, x in enumerate(a):
        out[i] = x
    for i, x in enumerate(b):
        out[i] = (out[i] - x) % p
    return pmod_strip(out, p)


def pscale(k, a, p):
    k %= p
    if k == 0:
        return []
    return pmod_strip([k * x % p for x in a], p)


def prev(a, n):
    """Reverse: a(x) -> x^n a(1/x); a has degree <= n."""
    a = a + [0] * (n + 1 - len(a))
    return a[::-1]


def pdivmod_naive(A, B, p):
    """Reference long division."""
    A = [x % p for x in A]
    B = [x % p for x in B]
    pmod_strip(B, p)
    if not B:
        raise ZeroDivisionError
    db = len(B) - 1
    if len(A) - 1 < db:
        return [], A[:]
    q = [0] * (len(A) - db)
    inv_lead = pow(B[-1], -1, p)
    R = A[:]
    for i in range(len(q) - 1, -1, -1):
        c = R[i + db] % p
        if c:
            c = c * inv_lead % p
            q[i] = c
            for j in range(db + 1):
                R[i + j] = (R[i + j] - c * B[j]) % p
    return pmod_strip(q, p), pmod_strip(R[:db], p)


def pinv_series(Brev, prec, p):
    """Inverse of the power series Brev (constant term must be nonzero)
    modulo y^prec, by Newton iteration."""
    b0 = Brev[0] % p
    assert b0 != 0
    g = [pow(b0, -1, p)]
    k = 1
    while k < prec:
        k2 = min(2 * k, prec)
        # g = g * (2 - Brev * g) mod y^k2
        t = pmul(Brev[:k2], g, p)[:k2]
        t = psub([2 % p] + [0] * (k2 - 1), t, p)[:k2]
        g = pmul(g, t, p)[:k2]
        k = k2
    return g


class Reducer:
    """Fast reduction modulo a fixed monic polynomial B of degree d,
    via reversal + precomputed power-series inverse of rev(B)."""

    def __init__(self, B, p):
        self.B = B
        self.p = p
        self.d = len(B) - 1
        assert B[-1] == 1, "reducer wants monic B (make monic first)"
        # inverse of rev(B) to precision d-1  (covers dividends up to deg 2d-2)
        self.prec = max(1, self.d)
        self.inv = pinv_series(prev(B, self.d), self.prec, p)
        # x^d mod B
        self.red = [(-x) % p for x in B[:self.d]]
        pmod_strip(self.red, p)

    def reduce(self, A):
        """A mod B for any degree (fast path needs deg A <= 2d-2)."""
        p = self.p
        d = self.d
        A = A[:]
        pmod_strip(A, p)
        m = len(A) - 1
        if m < d:
            return A
        if m - d > self.prec - 1:
            # small-modulus fallback: naive division (g is tiny when this
            # happens in the classification stage)
            return pdivmod_naive(A, self.B, p)[1]
        # quotient via reversal
        Abar = prev(A, m)
        qbar = pmul(Abar, self.inv, p)[:m - d + 1]
        q = prev(qbar, m - d)
        R = psub(A, pmul(q, self.B, p), p)
        assert len(R) - 1 < d or not R, "reduction failed"
        return R

    def mulx(self, A):
        """x*A mod B."""
        p = self.p
        d = self.d
        if not A:
            return []
        top = A[-1] if len(A) == d else None
        if len(A) < d:
            return [0] + A
        # len == d
        out = [0] + A[:-1]
        if top:
            out = padd(out, pscale(top, self.red, p), p)
        return out


def pgcd(A, B, p):
    """Monic gcd, naive Euclid (sizes here make this cheap)."""
    A = A[:]
    B = B[:]
    pmod_strip(A, p)
    pmod_strip(B, p)
    while B:
        if len(B) - 1 > len(A) - 1:
            A, B = B, A
            continue
        _, R = pdivmod_naive(A, B, p)
        A, B = B, R
    if A:
        lead = pow(A[-1], -1, p)
        A = pscale(lead, A, p)
    return A


def pow_x_mod(x_exp_bits, red, p):
    """x^p mod B using the all-ones exponent structure of p = 2^521-1:
    r_1 = x; r_{k+1} = (r_k^2 mod B) * x mod B  ->  r_k = x^(2^k - 1)."""
    r = [0, 1]  # x
    for _ in range(x_exp_bits - 1):
        r = red.mulx(red.reduce(psqr(r, p)))
    return r


def pow_f_mod(f, red, p, exp_bits):
    """f^((p-1)/2) mod B, (p-1)/2 = 2^exp_bits - 1.
    r_0 = f = f^(2^0 ... ); each step r <- (r^2)*f maintains r = f^(2^j - 1)."""
    r = f[:]
    for _ in range(exp_bits - 1):
        r = red.reduce(psqr(r, p))
        r = red.reduce(pmul(r, f, p))
    return r


# ---------------------------------------------------------------------------
# division polynomials
# ---------------------------------------------------------------------------

def build_psi_odd(l, a, b, p):
    """psi_l for odd l, on y^2 = x^3 + a x + b, via the ODD/EVEN recurrences.
    ODD[k] = psi_{2k+1};  EVEN[k] = psi_{2k}/(2y);  f = x^3+ax+b.
      ODD[2k+1] = ODD[k+1]*ODD[k]^3 - 16 f^2 EVEN[k] EVEN[k+1]^3
      ODD[2k]   = 16 f^2 EVEN[k+1] EVEN[k]^3 - ODD[k-1]*ODD[k]^3
      EVEN[2k+1] = ODD[k]*(ODD[k+1] EVEN[k]^2 - ODD[k-1] EVEN[k+1]^2)
      EVEN[2k]   = EVEN[k]*(EVEN[k+1] ODD[k-1]^2 - EVEN[k-1] ODD[k]^2)
    Bases: ODD[0]=1, ODD[1]=psi_3, EVEN[1]=1, EVEN[2]=psi_4/(2y).
    """
    assert l >= 3 and l % 2 == 1
    J = (l - 1) // 2
    f = [b % p, a % p, 0, 1]
    f2 = psqr(f, p)
    f2_16 = pscale(16, f2, p)
    f_4 = pscale(4, f, p)
    # bases
    ODD = {0: [1]}
    ODD[1] = pmod_strip([(-a * a) % p, (12 * b) % p, (6 * a) % p, 0, 3], p)
    P = [(-(8 * b * b + a ** 3)) % p, (-4 * a * b) % p, (-5 * a * a) % p,
         (20 * b) % p, (5 * a) % p, 0, 1]
    EVEN = {1: [1], 2: pscale(2, P, p)}
    maxeven = J // 2 + 2
    for i in range(2, J + 1):
        if i % 2 == 0:
            k = i // 2
            t1 = pmul(f2_16, pmul(EVEN[k + 1], pmul(EVEN[k], psqr(EVEN[k], p), p), p), p)
            t2 = pmul(ODD[k - 1], pmul(ODD[k], psqr(ODD[k], p), p), p)
            ODD[i] = psub(t1, t2, p)
        else:
            k = (i - 1) // 2
            t1 = pmul(ODD[k + 1], pmul(ODD[k], psqr(ODD[k], p), p), p)
            t2 = pmul(f2_16, pmul(EVEN[k], pmul(EVEN[k + 1], psqr(EVEN[k + 1], p), p), p), p)
            ODD[i] = psub(t1, t2, p)
        # EVEN[i+1] if needed
        ie = i + 1
        if 3 <= ie <= maxeven:
            if ie % 2 == 1:
                k = (ie - 1) // 2
                t1 = pmul(ODD[k + 1], psqr(EVEN[k], p), p)
                t2 = pmul(ODD[k - 1], psqr(EVEN[k + 1], p), p)
                EVEN[ie] = pmul(ODD[k], psub(t1, t2, p), p)
            else:
                k = ie // 2
                assert k >= 2
                t1 = pmul(EVEN[k + 1], psqr(ODD[k - 1], p), p)
                t2 = pmul(EVEN[k - 1], psqr(ODD[k], p), p)
                EVEN[ie] = pmul(EVEN[k], psub(t1, t2, p), p)
    psi = ODD[J]
    # structural self-checks: deg psi_l = (l^2-1)/2, leading coeff = l
    assert len(psi) - 1 == (l * l - 1) // 2, (l, len(psi) - 1)
    assert psi[-1] % p == l % p, (l, psi[-1])
    return psi


# ---------------------------------------------------------------------------
# the screen
# ---------------------------------------------------------------------------

def screen_odd_prime(l, a, b, p, exp_bits=521, want_roots=False):
    """Returns dict with the psi-gcd screen and the plus/minus classification
    for curve y^2 = x^3+ax+b over F_p (p = 2^exp_bits - 1 prime, p%4==3)."""
    assert p % 4 == 3
    psi = build_psi_odd(l, a, b, p)
    d = len(psi) - 1
    # make monic for the Reducer
    lead = pow(psi[-1], -1, p)
    psi_m = pscale(lead, psi, p)
    red = Reducer(psi_m, p)
    r = pow_x_mod(exp_bits, red, p)
    g = pgcd(psi_m, psub(r, [0, 1], p), p)
    out = {"l": l, "deg_psi": d, "deg_g": len(g) - 1 if g else 0, "g_nontrivial": bool(g)}
    if not g:
        out["divides_N"] = False
        out["divides_Ntwist"] = False
        out["nplus"] = 0
        out["nminus"] = 0
        return out
    # classification: trace of f^((p-1)/2) in A = F_p[x]/(g)
    gm = g
    if gm[-1] != 1:
        gm = pscale(pow(gm[-1], -1, p), gm, p)
    redg = Reducer(gm, p)
    f = [b % p, a % p, 0, 1]
    w = pow_f_mod(f, redg, p, exp_bits - 1)
    m = len(gm) - 1
    tr = trace_from_power_sums(w, gm, m, p)
    nplus = (m + tr) // 2
    nminus = (m - tr) // 2
    assert nplus + nminus == m
    out["nplus"] = nplus
    out["nminus"] = nminus
    out["divides_N"] = nplus > 0
    out["divides_Ntwist"] = nminus > 0
    return out


def trace_from_power_sums(w, g, m, p):
    """Tr_{F_p[x]/(g)}(w) = sum over roots x_i of g of w(x_i).
    Newton's identities for monic g = x^m + c_{m-1} x^{m-1} + ... + c_0:
      j <= m:  p_j = -(c_{m-1} p_{j-1} + ... + c_{m-j+1} p_1) - j c_{m-j}
      j >  m:  p_j = -(c_{m-1} p_{j-1} + ... + c_0 p_{j-m})
    where p_j = sum_i x_i^j  (p_0 = m)."""
    c = [(g[i] if i < len(g) else 0) % p for i in range(m + 1)]
    ps = [m % p] + [0] * (m - 1) if m >= 1 else [0]
    for j in range(1, m):
        # p_j = -(sum_{k=1}^{j-1} c_{m-k} p_{j-k}) - j * c_{m-j}
        s = 0
        for k in range(1, j):
            s = (s + c[m - k] * ps[j - k]) % p
        s = (s + j * c[m - j]) % p
        ps[j] = (-s) % p
    tr = 0
    for j in range(min(len(w), m)):
        tr = (tr + w[j] * ps[j]) % p
    # lift to the integer in (-p/2, p/2]
    if tr > p // 2:
        tr -= p
    return tr


def screen_two_torsion(a, b, p, exp_bits=521):
    """Rational 2-torsion: roots of x^3+ax+b in F_p."""
    cubic = [b % p, a % p, 0, 1]
    red = Reducer(cubic, p)  # monic already
    r = pow_x_mod(exp_bits, red, p)
    g = pgcd(cubic, psub(r, [0, 1], p), p)
    deg = len(g) - 1 if g else 0
    return {"l": 2, "deg_g": deg, "divides_N": deg > 0}
