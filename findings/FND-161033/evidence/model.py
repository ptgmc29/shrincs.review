#!/usr/bin/env python3
"""Independent model for secp521r1_ecdsa_recover clear-before-read.

Uses only Python stdlib. Computes an ECDSA recoverable signature for a
chosen key and hash, then models p521/src/modules/recovery/main_impl.h
L124-145 when msghash64 points at pubkey->data (offset 0 of a shared
132-byte workspace). Line 133 clears pubkey before L137 reads msghash64.
"""
import hashlib

P = (1 << 521) - 1
_N_LIMBS = [0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
            0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
            0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]
N = sum(limb << (64 * i) for i, limb in enumerate(_N_LIMBS))
GX = int('00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66', 16)
GY = int('011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650', 16)
B = int('0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00', 16)
G = (GX, GY)


def on_curve(pt):
    if pt is None:
        return False
    x, y = pt
    return (y * y - (x * x * x - 3 * x + B)) % P == 0


def pt_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    x1, y1 = a
    x2, y2 = b
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1 - 3) * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def pt_mul(k, a):
    k %= N
    r = None
    q = a
    while k:
        if k & 1:
            r = pt_add(r, q)
        q = pt_add(q, q)
        k >>= 1
    return r


def b66(v):
    return int(v).to_bytes(66, 'big')


def lift_x(x, odd):
    rhs = (x * x * x - 3 * x + B) % P
    y = pow(rhs, (P + 1) // 4, P)
    if (y * y - rhs) % P != 0:
        return None
    if (y & 1) != odd:
        y = P - y
    return (x, y)


def msghash64_to_scalar(h64):
    # p521_impl.h:448-455: buf[0:2]=0, buf[2:66]=h64, set_b66.
    return int.from_bytes(h64, 'big') % N


def sig_recover(r, s, m, recid):
    if r == 0 or s == 0:
        return None
    if r >= P:
        return None
    fx = r
    if recid & 2:
        if fx >= P - N:
            return None
        fx += N
    R = lift_x(fx, recid & 1)
    if R is None:
        return None
    rn = pow(r, N - 2, N)
    u1 = (-rn * m) % N
    u2 = (rn * s) % N
    Q = pt_add(pt_mul(u1, G), pt_mul(u2, R))
    if Q is None:
        return None
    return Q, (u1, u2, R)


def main():
    d = 1
    k = 2
    R = pt_mul(k, G)
    assert R is not None and on_curve(R)
    rx = R[0]
    r = rx % N
    recid = (1 if (R[1] & 1) else 0) | (2 if rx >= N else 0)
    h = bytes.fromhex('11' * 64)
    m_intended = msghash64_to_scalar(h)
    assert m_intended != 0 and m_intended < N
    s = (m_intended + r * d) * pow(k, N - 2, N) % N
    assert r != 0 and s != 0 and recid in (0, 1, 2, 3)
    sig = b66(r) + b66(s) + bytes([recid])

    # Shared 132-byte workspace: caller writes the 64-byte hash at offset 0.
    pub = bytearray(132)
    pub[0:64] = h
    before = bytes(pub[0:64])
    # recovery/main_impl.h:133 memset(pubkey, 0, 132)
    pub[:132] = b'\x00' * 132
    after = bytes(pub[0:64])
    assert before == h and after == b'\x00' * 64

    # L135 signature load + L136 recid check + L137 msghash -> m.
    r2, s2, recid2 = int.from_bytes(sig[0:66], 'big'), int.from_bytes(sig[66:132], 'big'), sig[132]
    assert (r2, s2, recid2) == (r, s, recid)
    m_actual = msghash64_to_scalar(after)
    assert m_actual == 0

    res_int = sig_recover(r, s, m_intended, recid)
    res_act = sig_recover(r, s, m_actual, recid)
    assert res_int is not None and res_act is not None
    Q_int, _ = res_int
    Q_act, dbg_act = res_act
    assert Q_int == G and Q_act != G
    assert on_curve(Q_act) and Q_act[1] != 0
    pub_int = b66(Q_int[0]) + b66(Q_int[1])
    pub_act = b66(Q_act[0]) + b66(Q_act[1])
    assert pub_int != pub_act

    print('P=2^521-1 n_below_P=', N < P)
    print('d=%d k=%d' % (d, k))
    print('R=kG on_curve=', on_curve(R), 'R.x>=n=', rx >= N, 'recid=', recid)
    print('r=', hex(r)[:80] + '...')
    print('s=', hex(s)[:80] + '...')
    print('msghash_before=', before.hex()[:64] + '...')
    print('msghash_after =', after.hex())
    print('m_intended=', hex(m_intended)[:80] + '...')
    print('m_actual  =', m_actual)
    print('Q_intended_is_G=', Q_int == G)
    print('Q_actual_is_G=', Q_act == G)
    print('Q_actual_on_curve=', on_curve(Q_act), 'Q_actual_y_zero=', Q_act[1] == 0)
    print('u1_actual=', dbg_act[0], 'u2_actual_nonzero=', dbg_act[1] != 0)
    print('pubkey_intended_sha256=', hashlib.sha256(pub_int).hexdigest())
    print('pubkey_actual_sha256  =', hashlib.sha256(pub_act).hexdigest())
    print('recover_returns_1_both_paths=', res_int is not None and res_act is not None)


if __name__ == '__main__':
    main()
