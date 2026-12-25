"""FND-140873 experiment suite: p521 0.13.3 vs 0.14.1 parity behavior on
small-y P-521 points (y in {5, 7, 9, 10, 14}), and the sign/verify parity
matrix for the candidate fixes.

Clean-room: no Rust is compiled or run. The fiat-crypto generated carry
chains of p521 0.14.1 src/arithmetic/field/p521_64.rs are executed through a
Python transcription (fiat521.py); those chains are arithmetically identical
in p521 0.13.3 (verified function-by-function, only codegen style differs).
"""

import hashlib
import random
import sys

sys.path.insert(0, '/work/w5/task/analysis')
import fiat521 as F

P = (1 << 521) - 1
N_ORDER = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
A3 = (-3) % P
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
Gx = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
G = (Gx, Gy)
X5_PARENT = 0x01ffd8039dc64fe6497ece809915d331305b319b4c0e3e4082a802fac04a1b7fee5817f10ac2d9aa339f4e38bd7400eadf0732f8849d50046864e77fd8040c523fe5

OUT = []


def log(s=''):
    print(s)
    OUT.append(str(s))


# ---------- canonical EC arithmetic ----------
def ec_add(Pt, Qt):
    if Pt is None:
        return Qt
    if Qt is None:
        return Pt
    x1, y1 = Pt
    x2, y2 = Qt
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if Pt == Qt:
        l = (3 * x1 * x1 + A3) * pow(2 * y1, -1, P) % P
    else:
        l = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (l * l - x1 - x2) % P
    y3 = (l * (x1 - x3) - y1) % P
    return (x3, y3)


def ec_neg(Pt):
    return None if Pt is None else (Pt[0], (-Pt[1]) % P)


def ec_sub(Pt, Qt):
    return ec_add(Pt, ec_neg(Qt))


def ec_mul(k, Pt):
    k %= N_ORDER
    R = None
    while k:
        if k & 1:
            R = ec_add(R, Pt)
        Pt = ec_add(Pt, Pt)
        k >>= 1
    return R


def on_curve(pt):
    x, y = pt
    return (y * y - (x * x * x + A3 * x + B)) % P == 0


def lift_even_x(x):
    """Canonical even-y lift (what bitcoin-dev LiftX returns)."""
    y2 = (x * x * x + A3 * x + B) % P
    y = pow(y2, (P + 1) // 4, P)
    assert (y * y - y2) % P == 0
    if y & 1:
        y = P - y
    return (x, y)


# ---------- E1: find x for each small y (roots of x^3 - 3x = y^2 - b) ----------
def poly_trim(a):
    while a and a[-1] % P == 0:
        a.pop()
    return a


def poly_mulmod(a, b, f):
    # multiply then reduce mod f (f monic)
    a = [c % P for c in poly_trim(list(a))]
    b = [c % P for c in poly_trim(list(b))]
    if not a or not b:
        return []
    res = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        if ca:
            for j, cb in enumerate(b):
                res[i + j] = (res[i + j] + ca * cb) % P
    # reduce mod f (degree df)
    df = len(f) - 1
    for i in range(len(res) - 1, df - 1, -1):
        c = res[i]
        if c:
            for j in range(df + 1):
                if f[j]:
                    res[i - df + j] = (res[i - df + j] - c * f[j]) % P
            res[i] = 0
    return [c % P for c in poly_trim(res[:df])]


def poly_powmod(base, exp, f):
    result = [1]
    base = [c % P for c in base]
    while exp:
        if exp & 1:
            result = poly_mulmod(result, base, f)
        base = poly_mulmod(base, base, f)
        exp >>= 1
    return result


def poly_gcd(a, b):
    a = [c % P for c in poly_trim(list(a))]
    b = [c % P for c in poly_trim(list(b))]
    while b:
        # polynomial division a = q*b + r
        db = len(b) - 1
        r = list(a)
        while len(poly_trim(r)) - 1 >= db >= 0 and poly_trim(r):
            r = poly_trim(r)
            dr = len(r) - 1
            if dr < db:
                break
            c = r[dr] * pow(b[db], -1, P) % P
            for j in range(db + 1):
                r[dr - db + j] = (r[dr - db + j] - c * b[j]) % P
        a, b = b, poly_trim(r)
    return poly_trim(a)


def cubic_roots(c):
    """Roots of x^3 - 3x - c = 0 mod P."""
    f = [(-c) % P, (-3) % P, 0, 1]  # ascending coefficients
    # h = x^P mod f
    h = poly_powmod([0, 1], P, f)
    # g = gcd(h - x, f)
    hx = list(h)
    while len(hx) < 2:
        hx.append(0)
    hx[1] = (hx[1] - 1) % P
    g = poly_gcd(hx, f)
    if not g:
        return []
    # split g into linear factors
    roots = []

    def extract_linear(poly):
        poly = poly_trim(poly)
        if len(poly) == 2:
            roots.append((-poly[0]) % P * pow(poly[1], -1, P) % P)
            return True
        return False

    if extract_linear(g):
        return roots
    # random splitting
    stack = [g]
    rng = random.Random(20261220)
    guard = 0
    while stack and guard < 200:
        guard += 1
        poly = stack.pop()
        poly = poly_trim(poly)
        if not poly:
            continue
        if extract_linear(poly):
            continue
        t = rng.randrange(1, P)
        # gcd(poly, (x+t)^((p-1)/2) - 1)
        half = poly_powmod([t % P, 1], (P - 1) // 2, poly)
        half = poly_trim(half)
        if not half:
            continue
        half[0] = (half[0] - 1) % P
        g1 = poly_gcd(poly, poly_trim(half))
        if g1 and len(poly_trim(g1)) > 0 and len(poly_trim(g1)) < len(poly):
            stack.append(g1)
            # poly / g1
            g2 = poly_gcd(poly, [(-x) % P for x in g1[::-1]] if False else g1)
            # compute poly/g1 by division
            import copy
            q, r = poly_divmod(poly, g1)
            if not poly_trim(r):
                stack.append(poly_trim(q))
            else:
                stack.append(poly)
        else:
            stack.append(poly)
    return roots


def poly_divmod(a, b):
    a = [x % P for x in poly_trim(list(a))]
    b = [x % P for x in poly_trim(list(b))]
    db = len(b) - 1
    q = [0] * max(0, len(a) - db)
    r = list(a)
    for i in range(len(a) - 1, db - 1, -1):
        if i >= len(r):
            continue
        if len(poly_trim(r)) - 1 != i:
            continue
        c = r[i] * pow(b[db], -1, P) % P
        q[i - db] = c
        for j in range(db + 1):
            r[i - db + j] = (r[i - db + j] - c * b[j]) % P
    return poly_trim(q), poly_trim(r)


# ---------- E2: decompress model on the 0.14.1 chains ----------
def decompress_model(x_int, requested_odd):
    xt = F.fe_from_canonical(x_int)
    t1 = F.fe_mul(xt, xt)
    t2 = F.fe_mul(t1, xt)
    A_const = F.fe_neg(F.fe_from_canonical(3))  # EQUATION_A = from_u64(3).neg()
    t3 = F.fe_mul(A_const, xt)
    t4 = F.fe_add(t2, t3)
    Bt = F.fe_from_canonical(B)
    alpha = F.fe_add(t4, Bt)
    beta = F.fe_sqrt_raw(alpha)  # sqn(519), identical chain in 0.13.3
    beta_is_odd = F.fe_is_odd_raw(beta)
    y = beta if int(beta_is_odd) == requested_odd else F.fe_neg(beta)
    return {
        'alpha_raw': F.fe_eval(alpha),
        'alpha_can': F.fe_canonical(alpha),
        'beta_raw': F.fe_eval(beta),
        'beta_can': F.fe_canonical(beta),
        'beta_raw_lsb': int(beta_is_odd),
        'beta_can_lsb': F.fe_canonical(beta) & 1,
        'y_raw': F.fe_eval(y),
        'y_can': F.fe_canonical(y),
        'y_raw_lsb': int(F.fe_is_odd_raw(y)),
    }


# ---------- E3: to_affine rawness (0.14.1 model) ----------
def to_affine_raw_y(x_c, y_c, Z_t):
    """Model ProjectivePoint(X:Y:Z).to_affine() on 0.14.1 chains:
    zinv = Z.invert()  (to_uint -> crypto-bigint invert_odd_mod -> from_uint_unchecked: canonical)
    y = Y * zinv via fiat carry_mul."""
    Xt = F.fe_mul(F.fe_from_canonical(x_c), Z_t)
    Yt = F.fe_mul(F.fe_from_canonical(y_c), Z_t)
    zc = F.fe_canonical(Z_t)
    zinv_c = pow(zc, P - 2, P)
    zt = F.fe_from_canonical(zinv_c)
    yaff = F.fe_mul(Yt, zt)
    xaff = F.fe_mul(Xt, zt)
    assert F.fe_canonical(yaff) == y_c % P and F.fe_canonical(xaff) == x_c % P
    return yaff


def rawness_stats(point, n_z=24, seed=None):
    x_c, y_c = point
    rng = random.Random(seed)
    ge_p = 0
    inverted = 0
    for i in range(n_z):
        if i % 2 == 0:
            z = rng.randrange(1, P)          # canonical random Z
            Z_t = F.fe_from_canonical(z)
        else:
            z1 = rng.randrange(1, P)
            z2 = rng.randrange(1, P)
            Z_t = F.fe_mul(F.fe_from_canonical(z1), F.fe_from_canonical(z2))  # raw (chain-like) Z
        yaff = to_affine_raw_y(x_c, y_c, Z_t)
        raw = F.fe_eval(yaff)
        if raw >= P:
            ge_p += 1
        if int(F.fe_is_odd_raw(yaff)) != (y_c & 1):
            inverted += 1
    return ge_p, inverted, n_z


# ---------- E4: scheme matrix (canonical arithmetic + parity models) ----------
def tagged_hash(tag, parts):
    th = hashlib.sha512(tag.encode()).digest()
    h = hashlib.sha512()
    h.update(th)
    h.update(th)
    for part in parts:
        h.update(part)
    return h.digest()


def scalar_from_512(b64):
    return int.from_bytes(b64, 'big') % (1 << 512) % N_ORDER


def challenge(r_bytes, pk_bytes, m):
    return int.from_bytes(tagged_hash('P521Schnorr/challenge', [r_bytes, pk_bytes, m]), 'big') % N_ORDER


def node_check(pk_x, m, r_int, delta_k, R_pt, delta_d, D_pt):
    """bitcoin-dev VerifySchnorr: canonical even lift, canonical parity read."""
    e = challenge(r_int.to_bytes(66, 'big'), pk_x.to_bytes(66, 'big'), m)
    P_node = lift_even_x(pk_x)
    sG = ec_add(ec_mul(delta_k % N_ORDER, R_pt), ec_mul(e, ec_mul(delta_d % N_ORDER, D_pt)))
    Rp = ec_sub(sG, ec_mul(e, P_node))
    if Rp is None:
        return False
    return (Rp[1] & 1 == 0) and Rp[0] == r_int


SMALL_Y_FLIP_LIMIT = 1 << 60  # measured: <=2^59 always flips, 2^60 mixed, >=2^61 never


def raw_parity_odd(y_value):
    """Measured law on the 0.13.3/0.14.1 generated chains: to_affine/mul
    outputs equal canonical + p when the canonical result is small, so the
    raw limb-0 LSB read is the COMPLEMENT of the canonical parity there."""
    if y_value < SMALL_Y_FLIP_LIMIT:
        return (y_value & 1) ^ 1
    return y_value & 1


def bdk_check(pk_x, m, r_int, delta_k, R_pt, delta_d, D_pt, lift_canonical, parity_canonical_for_verify):
    """bdk verify: lift via decompress (buggy or fixed), parity read at L270."""
    e = challenge(r_int.to_bytes(66, 'big'), pk_x.to_bytes(66, 'big'), m)
    if lift_canonical:
        P_bdk = lift_even_x(pk_x)
    else:
        dm = decompress_model(pk_x, 0)
        P_bdk = (pk_x, dm['y_can'])  # canonical value of the (possibly wrongly) selected root
    sG = ec_add(ec_mul(delta_k % N_ORDER, R_pt), ec_mul(e, ec_mul(delta_d % N_ORDER, D_pt)))
    Rp = ec_sub(sG, ec_mul(e, P_bdk))
    if Rp is None:
        return False
    if parity_canonical_for_verify:
        odd = Rp[1] & 1
    else:
        odd = raw_parity_odd(Rp[1])
    return (odd == 0) and Rp[0] == r_int


def signer_deltas(D_pt, R_pt, parity_mode):
    """Returns (delta_d, delta_k): -1 if the signer negates, else +1.
    Raw mode uses the measured value-dependent flip law on to_affine outputs."""
    def delta(point, mode):
        if mode == 'canonical':
            odd = point[1] & 1
        else:
            odd = raw_parity_odd(point[1])
        return -1 if odd else 1
    return delta(D_pt, parity_mode), delta(R_pt, parity_mode)


RANDOM_POINT_INVERT = 0  # set by E3 control experiment


def main():
    log('=== E1: small-y points (roots of x^3 - 3x = y^2 - b mod p) ===')
    points = {}
    for y in (5, 7, 9, 10, 14):
        c = (y * y - B) % P
        roots = cubic_roots(c)
        keep = []
        for r in roots:
            pt = (r, y)
            if on_curve(pt):
                keep.append(r)
        points[y] = keep
        log(f'y={y:2d}: {len(keep)} curve point(s) x found')
        for r in keep:
            log(f'      x = 0x{r:0132x}')
    assert X5_PARENT in points[5], 'parent x5 not reproduced for y=5!'
    log('parent x5 IS among the y=5 roots (cross-check OK)')
    log()

    # pick one point per y (the parent's x5 for y=5)
    chosen = {}
    for y in (5, 7, 9, 10, 14):
        xs = points[y]
        if y == 5:
            x = X5_PARENT
        else:
            x = xs[0]
        chosen[y] = (x, y)
        assert on_curve(chosen[y])

    log('=== E2: decompress(x, even) on the 0.14.1 chains (identical to 0.13.3) ===')
    log('requested root: EVEN canonical y (Choice::from(0), as lift_x does)')
    lifts = {}
    for y, (x, yc) in chosen.items():
        d = decompress_model(x, 0)
        y_can = d['y_can']
        correct_even = yc if yc % 2 == 0 else (P - yc)
        wrong = (y_can != correct_even)
        lifts[y] = y_can
        log(f'y={y:2d}: alpha_raw-p={d["alpha_raw"] - P if d["alpha_raw"] >= P else d["alpha_raw"]} '
            f'(alpha_can={d["alpha_can"]})')
        log(f'      beta raw = {d["beta_raw"] - P:+d} vs p  (raw LSB={d["beta_raw_lsb"]}, '
            f'canonical beta={d["beta_can"]} LSB={d["beta_can_lsb"]})')
        log(f'      selected y canonical = {y_can} ({"WRONG root" if wrong else "correct root"}) '
            f'[correct even root = {correct_even}]')
    log()

    log('=== E3: to_affine rawness on 0.14.1 chains (zinv canonical via crypto-bigint) ===')
    global RANDOM_POINT_INVERT
    for y, (x, yc) in chosen.items():
        ge_p, inv, n = rawness_stats((x, yc), 24, seed=1000 + y)
        log(f'small-y point y={y:2d}: raw >= p in {ge_p}/{n} Z-samples; '
            f'is_odd() wrong in {inv}/{n}')
    # random-y control points
    rng = random.Random(77)
    inv_total = 0
    ge_total = 0
    trials = 6
    for t in range(trials):
        d = rng.randrange(1, N_ORDER)
        pt = ec_mul(d, G)
        ge_p, inv, n = rawness_stats(pt, 24, seed=2000 + t)
        inv_total += inv
        ge_total += ge_p
    log(f'random-y control ({trials} points x 24 Z): raw >= p in {ge_total}/{trials*24}, '
        f'is_odd() wrong in {inv_total}/{trials*24}')
    RANDOM_POINT_INVERT = 1 if inv_total > (trials * 24) // 2 else 0
    log(f'random-point to_affine parity read: {"INVERTED" if RANDOM_POINT_INVERT else "correct"} '
        f'(majority model)')
    log()

    log('=== E4: sign/verify matrix (canonical arithmetic; delta = -1 means signer negated) ===')
    log('Scenarios: S0=0.13.3 baseline; S1=fix(a) full (canonical parity + canonical lift);')
    log('           S2=fix(a) narrow (canonical parity reads at L204/L220/L270, lift_x still buggy);')
    log('           S3=0.14.1 upgrade (raw parity reads + buggy decompress, per E2/E3).')
    log('A=accept R=reject; node=bitcoin-dev VerifySchnorr, bdk=bdk-dev verify.')
    m = b'FND-140873 test message'
    rng = random.Random(4242)
    random_pts = [ec_mul(rng.randrange(1, N_ORDER), G) for _ in range(4)]

    def row(label, D, R):
        pk_x = D[0]
        r_int = R[0]
        cells = []
        # S0: 0.13.3 raw parity, buggy lift, raw L270 read
        dd, dk = signer_deltas(D, R, 'raw')
        cells.append(('R' if not node_check(pk_x, m, r_int, dk, R, dd, D) else 'A',
                      'A' if bdk_check(pk_x, m, r_int, dk, R, dd, D, False, False) else 'R'))
        # S1: fix(a) full
        dd, dk = signer_deltas(D, R, 'canonical')
        cells.append(('R' if not node_check(pk_x, m, r_int, dk, R, dd, D) else 'A',
                      'A' if bdk_check(pk_x, m, r_int, dk, R, dd, D, True, True) else 'R'))
        # S2: fix(a) narrow (buggy lift kept)
        dd, dk = signer_deltas(D, R, 'canonical')
        cells.append(('R' if not node_check(pk_x, m, r_int, dk, R, dd, D) else 'A',
                      'A' if bdk_check(pk_x, m, r_int, dk, R, dd, D, False, True) else 'R'))
        # S3: 0.14.1 upgrade (measured raw law, buggy decompress)
        dd, dk = signer_deltas(D, R, 'raw')
        cells.append(('R' if not node_check(pk_x, m, r_int, dk, R, dd, D) else 'A',
                      'A' if bdk_check(pk_x, m, r_int, dk, R, dd, D, False, False) else 'R'))
        log(f'{label:34s} ' + '  '.join(
            f'S{i}: node={c[0]} bdk={c[1]}' for i, c in enumerate(cells)))

    log(f'{"case":34s} {"S0 0.13.3":>16s} {"S1 fix-full":>16s} {"S2 fix-narrow":>17s} {"S3 0.14.1":>16s}')
    for y in (5, 7, 9, 10, 14):
        row(f'small-y PUBKEY y={y:2d}, rand R', chosen[y], random_pts[0])
    for y in (5, 7, 9, 10, 14):
        row(f'small-y NONCE y={y:2d}, rand P', random_pts[1], chosen[y])
    # sanity: fully random keypair under all four scenarios must accept everywhere
    D = random_pts[2]
    R = random_pts[3]
    pk_x = D[0]
    r_int = R[0]
    ok = True
    for mode in ('raw', 'canonical'):
        dd, dk = signer_deltas(D, R, mode)
        ok &= node_check(pk_x, m, r_int, dk, R, dd, D)
        ok &= bdk_check(pk_x, m, r_int, dk, R, dd, D, False, mode == 'canonical')
    log(f'random D and R (control): all accept = {ok}')

    with open('/work/w5/task/analysis/experiments-output.txt', 'w') as fh:
        fh.write('\n'.join(OUT) + '\n')


if __name__ == '__main__':
    main()
