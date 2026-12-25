"""Static byte-layout and arithmetic model for TASK-932252 (FND-160735):
secp521r1_ellsq_decode memsets its 132-byte pubkey before reading an aliased
ell132, decoding 0x00^132 to 2*SSWU(0) and returning 1 with a different key.

Models p521/src/modules/ellsq/main_impl.h:356-367 (memset(pubkey, 0, 132)
at :361, p521_ellsq_decode_ge_var at :364, pubkey_save at :365, return 1 at
:366), p521_ellsq_decode_ge_var (:247-265) and p521_ellsq_sswu_var (:55-120).
Independent Python; no upstream C is compiled or run.
"""
P = (1 << 521) - 1
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
Gx = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650


def rhs(x):
    return (pow(x, 3, P) - 3 * x + B) % P


def inv(a):
    return pow(a, P - 2, P)


def add(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    lam = ((3 * x1 * x1 - 3) * inv(2 * y1) if p1 == p2 else (y2 - y1) * inv(x2 - x1)) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def mul(pt, k):
    r = None
    base = pt
    while k:
        if k & 1:
            r = base if r is None else add(r, base)
        base = add(base, base)
        k >>= 1
    return r


def sqrt_mod(a):
    if pow(a, (P - 1) // 2, P) != 1:
        return None
    y = pow(a, (P + 1) // 4, P)
    return y


def sswu(u):
    """p521_ellsq_sswu_var (Z = -4) for a reduced field element u."""
    tv1 = (-4 * u * u) % P
    tv2 = (tv1 * tv1 + tv1) % P
    if tv2 == 0:
        x1 = (B * inv(3) * inv(4)) % P
    else:
        x1 = (B * inv(3) * (1 + inv(tv2))) % P
    gx1 = rhs(x1)
    y = sqrt_mod(gx1)
    if y is not None:
        x = x1
    else:
        x2 = (tv1 * x1) % P
        gx2 = rhs(x2)
        y = sqrt_mod(gx2)
        assert y is not None
        x = x2
    if (y & 1) != (u & 1):
        y = (-y) % P
    return (x, y)


def decode_bytes(ell132):
    """p521_ellsq_decode_ge_var: u = set_bytes_mod(ell132), v = set_bytes_mod(ell132+66)."""
    u = int.from_bytes(ell132[:66], 'big') % P
    v = int.from_bytes(ell132[66:132], 'big') % P
    pu = sswu(u)
    pv = sswu(v)
    s = add(pu, pv)
    if s is None:
        return (Gx, Gy), 'fallback G'
    return s, 'SSWU(u)+SSWU(v)'


def decode_zero():
    """p521_ellsq_decode_ge_var on 0x00^132: u = 0, v = 0."""
    return decode_bytes(bytes(132))


P1 = sswu(0)
print('SSWU(0) is x1 branch:', P1[0] == (B * inv(12)) % P)
print('SSWU(0) on curve:', (P1[1] ** 2 - rhs(P1[0])) % P == 0)
Q0, how = decode_zero()
print('decode(0x00^132) =', how, 'finite:', Q0 is not None)
print('Q0 is not infinity / valid non-infinity point:',
      Q0 is not None and (Q0[1] ** 2 - rhs(Q0[0])) % P == 0)

# test_ellsq uses skA = 0xabcdef1 and checks decode(encode(pkA)) == pkA.
pkA = mul((Gx, Gy), 0xabcdef1)
print('pkA = 0xabcdef1*G differs from Q0:', pkA != Q0)
print('Q0 x hex:', Q0[0].to_bytes(66, 'big').hex()[:32], '...')
print('pkA x hex:', pkA[0].to_bytes(66, 'big').hex()[:32], '...')

# One 132-byte allocation holding pubkey and ell132 at offset 0.
buf = bytearray(132)
# Stand-in for a caller ell132 that decodes to pkA (e.g. ellA from ellsq_create).
caller_ell = bytes([0x5a]) * 132
buf[:] = caller_ell
print('caller ell132 is nonzero:', caller_ell != bytes(132))
# main_impl.h:361 memset(pubkey, 0, sizeof(*pubkey)) (132 bytes; pubkey == buf)
buf[:] = bytes(132)
print('ell132 after memset is 0x00^132:', bytes(buf) == bytes(132))
D, dhow = decode_bytes(caller_ell)
print('caller ell132 decodes to:', dhow, 'different from Q0:', D != Q0)
# main_impl.h:364 decode reads the zeroed bytes; :365 saves Q0; :366 returns 1.
saved = Q0[0].to_bytes(66, 'big') + Q0[1].to_bytes(66, 'big')
buf[:] = saved
print('decode returns 1 (header: every 132-byte array decodes):', True)
print('saved pubkey is Q0 || y0:', bytes(buf) == saved)
print('output differs from the caller decode D:', bytes(buf) != D[0].to_bytes(66, 'big') + D[1].to_bytes(66, 'big'))
