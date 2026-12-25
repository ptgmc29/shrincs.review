#!/usr/bin/env python3
# Faithful Python model of p521/src/modinv64_impl.h p521_jacobi64_maybe_var at
# commit 5576d1da62415864b2046e0e208ad63f89d95258 (blob b86d0964...).
MASK64 = (1 << 64) - 1
M62 = (1 << 62) - 1
LIMBS = 9
P = (1 << 521) - 1
P_LIMBS = [M62] * 8 + [0x1ffffff]
P_INV62 = M62
ITERS = (3 * 521) // 62  # VERIFY build: 25

def s64(x):
    x &= MASK64
    return x - (1 << 64) if x >= (1 << 63) else x

def ctz64(x):
    x &= MASK64
    if x == 0:
        return 64
    return (x & -x).bit_length() - 1

def posdivsteps_62_var(eta, f0, g0, jac):
    u, v, q, r = 1, 0, 0, 1
    f, g = f0 & MASK64, g0 & MASK64
    i = 62
    errs = []
    while True:
        zeros = ctz64(g | ((MASK64 << i) & MASK64))
        g >>= zeros
        u = (u << zeros) & MASK64
        v = (v << zeros) & MASK64
        eta -= zeros
        i -= zeros
        jac ^= (zeros & ((f >> 1) ^ (f >> 2))) & 1
        if i == 0:
            break
        if (f & 1) != 1:
            errs.append('f&1 at i=%d' % i)
        if (g & 1) != 1:
            errs.append('g&1 at i=%d' % i)
        if ((u * f0 + v * g0) & MASK64) != ((f << (62 - i)) & MASK64):
            errs.append('uf+vg at i=%d' % i)
        if ((q * f0 + r * g0) & MASK64) != ((g << (62 - i)) & MASK64):
            errs.append('qf+rg at i=%d' % i)
        if eta < 0:
            eta = -eta
            f, g = g, f
            u, q = q, u
            v, r = r, v
            jac ^= ((f & g) >> 1) & 1
            limit = i if (eta + 1) > i else (eta + 1)
            if not (0 < limit <= 62):
                errs.append('limit=%d' % limit)
            m = ((MASK64 >> (64 - limit)) & 63)
            w = ((f * g * ((f * f - 2) & MASK64)) & MASK64) & m
        else:
            limit = i if (eta + 1) > i else (eta + 1)
            if not (0 < limit <= 62):
                errs.append('limit=%d' % limit)
            m = ((MASK64 >> (64 - limit)) & 15)
            w = (f + (((f + 1) & 4) << 1)) & 0xffffffff
            w = (((-w) & MASK64) * g) & MASK64
            w = w & m
        g = (g + f * w) & MASK64
        q = (q + u * w) & MASK64
        r = (r + v * w) & MASK64
        if (g & m) != 0:
            errs.append('g&m at i=%d' % i)
        if errs:
            break
    t = (s64(u), s64(v), s64(q), s64(r))
    return eta, t, jac, errs

def val(limbs, alen=None):
    n = alen if alen is not None else len(limbs)
    return sum(limbs[k] << (62 * k) for k in range(n))

def update_fg_62_var(length, f, g, t):
    u, v, q, r = t
    errs = []
    fi, gi = f[0], g[0]
    cf = u * fi + v * gi
    cg = q * fi + r * gi
    if cf & M62: errs.append('cf low bits')
    if cg & M62: errs.append('cg low bits')
    cf >>= 62; cg >>= 62
    for i in range(1, length):
        fi, gi = f[i], g[i]
        cf += u * fi + v * gi
        cg += q * fi + r * gi
        f[i - 1] = cf & M62
        g[i - 1] = cg & M62
        cf >>= 62; cg >>= 62
    f[length - 1] = cf
    g[length - 1] = cg
    return f, g, errs

def jacobi64(x_limbs, verbose=False):
    f = list(P_LIMBS)
    g = list(x_limbs)
    length = LIMBS
    eta = -1
    jac = 0
    allerrs = []
    # initial VERIFY checks (lines 632-641)
    v_errs = []
    for j in range(LIMBS):
        if g[j] < 0:
            v_errs.append('g.v[%d]=%d < 0' % (j, g[j]))
    if not any(g):
        v_errs.append('nonzero == 0')
    if v_errs:
        return {'ok': False, 'verify': v_errs, 'stage': 'entry'}
    gv, g_minus_p = val(g), val(g) - P
    if gv <= 0:
        v_errs.append('g>0 fails: %d' % gv)
    if gv >= P:
        v_errs.append('g<modulus fails: g-p=%d' % (gv - P))
    if v_errs:
        return {'ok': False, 'verify': v_errs, 'stage': 'entry-range'}
    for count in range(ITERS):
        f0 = ((f[0] & MASK64) | ((f[1] & MASK64) << 62)) & MASK64
        g0 = ((g[0] & MASK64) | ((g[1] & MASK64) << 62)) & MASK64
        eta, t, jac, perr = posdivsteps_62_var(eta, f0, g0, jac)
        if perr:
            return {'ok': False, 'verify': perr, 'stage': 'posdivsteps', 'count': count, 'f': f, 'g': g, 'len': length}
        fv, gv = val(f, length), val(g, length)
        if not (fv > 0): v_errs.append('c%d f>0' % count)
        if not (fv <= P): v_errs.append('c%d f<=p' % count)
        if not (gv > 0): v_errs.append('c%d g>0' % count)
        if not (gv < P): v_errs.append('c%d g<p (g-p=%d)' % (count, gv - P))
        if v_errs:
            return {'ok': False, 'verify': v_errs, 'stage': 'pre-update', 'count': count}
        f, g, uerr = update_fg_62_var(length, f, g, t)
        if uerr:
            return {'ok': False, 'verify': uerr, 'stage': 'update_fg', 'count': count}
        if f[0] == 1:
            cond = 0
            for j in range(1, length):
                cond |= f[j]
            if cond == 0:
                return {'ok': True, 'result': 1 - 2 * (jac & 1), 'count': count,
                        'value_ok': fv > 0, 'flen': length}
        fn, gn = f[length - 1], g[length - 1]
        cond = (-1 if length - 2 < 0 else 0) | fn | gn
        if cond == 0:
            length -= 1
        fv, gv = val(f, length), val(g, length)
        if not (fv > 0): v_errs.append('c%d post f>0' % count)
        if not (fv <= P): v_errs.append('c%d post f<=p' % count)
        if not (gv > 0): v_errs.append('c%d post g>0' % count)
        if not (gv < P): v_errs.append('c%d post g<p (g-p=%d)' % (count, gv - P))
        if v_errs:
            return {'ok': False, 'verify': v_errs, 'stage': 'post-update', 'count': count}
    return {'ok': True, 'result': 0, 'count': ITERS}

def true_jacobi(a):
    r = pow(a % P, (P - 1) // 2, P)
    return 1 if r == 1 else (-1 if r == P - 1 else 0)

if __name__ == '__main__':
    cases = {
        'noncanon_5x2^61 {0x6000000000000000,1,0..}': [0x6000000000000000, 1] + [0] * 7,
        'question_value {0xc000000000000000,1,0..}': [0xc000000000000000, 1] + [0] * 7,
        'canonical 5*2^61 split': [0, 1, 1] + [0] * 6,
        'small 7': [7] + [0] * 8,
        'limb0=2^62+1, v1=1': [0x4000000000000001, 1] + [0] * 7,
    }
    for name, limbs in cases.items():
        # signed int64 interpretation of each limb as passed in C
        sl = [s64(x) for x in limbs]
        r = jacobi64(sl)
        v = val(sl)
        print(name)
        print('  limbs64:', [hex(x & MASK64) for x in sl])
        print('  value mod p:', v if 0 <= v < P else (v - P), ' (5*2^61 =', 5 * 2**61, ')')
        print('  sim:', r)
        if 0 < v < P:
            print('  true jacobi:', true_jacobi(v))
