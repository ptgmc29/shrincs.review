#!/usr/bin/env python3
# Clean-room Python model of p521_modinv32 (modinv32_impl.h at 5576d1da) for modulus p = 2^521-1.
# Reproduces the volatile mask values assigned in p521_modinv32_normalize_30.
M30 = 0x3FFFFFFF
MOD = [M30]*17 + [0x7ff]
INV30 = 0x3fffffff

def u32(x): return x & 0xFFFFFFFF
def s32(x):
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x & 0x80000000 else x
def sgn(x): return 1 if x < 0 else 0

def divsteps_30(zeta, f0, g0):
    u, v, q, r = 1, 0, 0, 1
    f, g = u32(f0), u32(g0)
    for i in range(30):
        assert (f & 1) == 1
        c1 = (u32(zeta) if zeta < 0 else 0) >> 31  # zeta >> 31 arithmetic -> all ones if negative
        c1 = 0xFFFFFFFF if zeta < 0 else 0
        mask1 = c1
        c2 = g & 1
        mask2 = (-c2) & 0xFFFFFFFF
        x = ((f ^ mask1) - mask1) & 0xFFFFFFFF
        y = ((u ^ mask1) - mask1) & 0xFFFFFFFF
        z = ((v ^ mask1) - mask1) & 0xFFFFFFFF
        g = (g + (x & mask2)) & 0xFFFFFFFF
        q = (q + (y & mask2)) & 0xFFFFFFFF
        r = (r + (z & mask2)) & 0xFFFFFFFF
        mask1 &= mask2
        zeta = s32((u32(zeta ^ mask1) - 1))
        f = (f + (g & mask1)) & 0xFFFFFFFF
        u = (u + (q & mask1)) & 0xFFFFFFFF
        v = (v + (r & mask1)) & 0xFFFFFFFF
        g >>= 1
        u = (u << 1) & 0xFFFFFFFF
        v = (v << 1) & 0xFFFFFFFF
    return zeta, (s32(u), s32(v), s32(q), s32(r))

def update_fg(f, g, t):
    u, v, q, r = t
    fi, gi = f[0], g[0]
    cf = u*fi + v*gi
    cg = q*fi + r*gi
    cf >>= 30
    cg >>= 30
    for i in range(1, 18):
        fi, gi = f[i], g[i]
        cf += u*fi + v*gi
        cg += q*fi + r*gi
        f[i-1] = s32(cf) & M30
        g[i-1] = s32(cg) & M30
        cf >>= 30
        cg >>= 30
    f[17] = s32(cf)
    g[17] = s32(cg)

def update_de(d, e, t):
    u, v, q, r = t
    sd = d[17] >> 31
    se = e[17] >> 31
    md = (u & sd) + (v & se)
    me = (q & sd) + (r & se)
    di, ei = d[0], e[0]
    cd = u*di + v*ei
    ce = q*di + r*ei
    md -= s32((INV30 * u32(cd) + u32(md)) & u32(M30))
    me -= s32((INV30 * u32(ce) + u32(me)) & u32(M30))
    cd += MOD[0]*md
    ce += MOD[0]*me
    assert (s32(cd) & M30) == 0 and (s32(ce) & M30) == 0
    cd >>= 30; ce >>= 30
    for i in range(1, 18):
        di, ei = d[i], e[i]
        cd += u*di + v*ei + MOD[i]*md
        ce += q*di + r*ei + MOD[i]*me
        d[i-1] = s32(cd) & M30
        e[i-1] = s32(ce) & M30
        cd >>= 30; ce >>= 30
    d[17] = s32(cd)
    e[17] = s32(ce)

def normalize_trace(d, sign):
    v = list(d)
    out = {}
    cond_add = v[17] >> 31          # volatile int32_t cond_add (L77)
    out['cond_add_1'] = cond_add
    for i in range(18): v[i] = s32(v[i] + (MOD[i] & cond_add))
    vcond_negate = sign >> 31        # volatile int32_t vcond_negate (L80)
    out['vcond_negate'] = vcond_negate
    cond_negate = vcond_negate
    for i in range(18): v[i] = s32((v[i] ^ cond_negate) - cond_negate)
    for i in range(17):
        v[i+1] = s32(v[i+1] + (v[i] >> 30)); v[i] &= M30
    cond_add = v[17] >> 31           # reassigned (L90)
    out['cond_add_2'] = cond_add
    for i in range(18): v[i] = s32(v[i] + (MOD[i] & cond_add))
    for i in range(17):
        v[i+1] = s32(v[i+1] + (v[i] >> 30)); v[i] &= M30
    out['result'] = v
    return out

def run(x):
    d = [0]*18
    e = [0]*18; e[0] = 1
    f = list(MOD)
    g = [x if i == 0 else 0 for i in range(18)]
    zeta = -1
    for _ in range(43):
        zeta, t = divsteps_30(zeta, f[0], g[0])
        update_de(d, e, t)
        update_fg(f, g, t)
    sign = f[17] >> 31
    tr = normalize_trace(d, f[17])
    val = sum(tr['result'][i] << (30*i) for i in range(18))
    P = 2**521 - 1
    inv_ok = (x * val) % P == 1
    print('x=%d zeta=%d f_top=%d g_top=%d sign=%d masks: cond_add_1=%d vcond_negate=%d cond_add_2=%d inverse_ok=%s' % (
        x, zeta, f[17], g[17], sign, tr['cond_add_1'], tr['vcond_negate'], tr['cond_add_2'], inv_ok))

for x in (1, 3, 2, 5, 7, 11):
    run(x)
