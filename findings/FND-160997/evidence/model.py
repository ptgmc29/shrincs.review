#!/usr/bin/env python3
"""Independent Python model for secp521r1_ecdsa_recover aliasing.

Models p521/src/modules/recovery/main_impl.h at pinned commit
5576d1da62415864b2046e0e208ad63f89d95258:
- L133 memset(pubkey, 0, sizeof(*pubkey)) (132 bytes)
- L135 secp521r1_ecdsa_recoverable_signature_load
- L136 recid range check
- L137 p521_msghash64_to_scalar
- L138 secp521r1_ecdsa_sig_recover
- L139 pubkey save / return 1
The 133-byte signature object is at offset 0 and output pubkey at offset 67
in one 199-byte caller allocation (both are public byte arrays), so L133
zeroes signature bytes 67..132: s[1..65] and the recid byte, while r and s[0]
survive. Pure standard-library Python P-521 arithmetic; no upstream C code was
compiled or executed.
"""

P = 2**521 - 1
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
GY = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
G = (GX, GY)


def inv(a, m=P):
    return pow(a, m - 2, m)


def add(P1, P2):
    if P1 is None:
        return P2
    if P2 is None:
        return P1
    x1, y1 = P1
    x2, y2 = P2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if P1 == P2:
        lam = (3 * x1 * x1 - 3) * inv(2 * y1) % P
    else:
        lam = (y2 - y1) * inv(x2 - x1) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def mul(k, P1):
    R = None
    while k:
        if k & 1:
            R = add(R, P1)
        P1 = add(P1, P1)
        k >>= 1
    return R


def decompress(x, odd):
    if x >= P:
        return None
    rhs = (x * x * x - 3 * x + B) % P
    y = pow(rhs, (P + 1) // 4, P)
    if y * y % P != rhs:
        return None
    if (y & 1) != odd:
        y = (P - y) % P
    return (x, y)


def recover(r, s, recid, m):
    x = r
    if recid & 2:
        if x >= P - N:
            return None
        x += N
    Rpt = decompress(x, recid & 1)
    if Rpt is None or r % N == 0 or s % N == 0:
        return None
    rinv = inv(r, N)
    u1 = (-m * rinv) % N
    u2 = (s * rinv) % N
    return add(mul(u2, Rpt), mul(u1, G))


def main():
    assert mul(N, G) is None
    assert (GY * GY - (GX**3 - 3 * GX + B)) % P == 0
    print("P-521 curve and order constants verified")

    d = 0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef123456789012345678901234567890abcdefabcdef1234567890
    Q = mul(d, G)
    m = 0xabcdef1234567890fedcba9876543210abcdef1234567890fedcba9876543210 % N
    found = None
    for k in range(2, 20000):
        R = mul(k, G)
        r = R[0] % N
        if r == 0:
            continue
        s = (inv(k, N) * (m + r * d)) % N
        if s == 0:
            continue
        if (R[1] & 1) == 0 and (s >> 520) == 1:
            found = (k, r, s, R)
            break
    assert found is not None
    k, r, s, R = found
    print("valid signature: recid=0 (R.y even), s top byte 0x01, s < n:", s < N)
    print("r bytes:", r.to_bytes(66, "big").hex()[:16] + "...", "s bytes:", s.to_bytes(66, "big").hex()[:16] + "...")
    print("recover(r, s, 0, m) == Q:", recover(r, s, 0, m) == Q)

    sig = bytearray(r.to_bytes(66, "big") + s.to_bytes(66, "big") + bytes([0]))
    alloc = sig + bytearray(66)
    pub_off = 67
    alloc[pub_off:pub_off + 132] = bytes(132)  # L133 memset(pubkey, 0, 132)
    sig_after = bytes(alloc[:133])
    r2 = int.from_bytes(sig_after[0:66], "big")
    s2 = int.from_bytes(sig_after[66:132], "big")
    recid2 = sig_after[132]
    print("after L133 clear at pubkey = sig->data + 67:")
    print("  r unchanged:", r2 == r, " s2 == 2^520:", s2 == 2**520, " recid2:", recid2)
    Q2 = recover(r2, s2, recid2, m)
    print("  L136 recid in 0..3:", 0 <= recid2 <= 3, " L138 recover succeeds:", Q2 is not None, " Q2 != Q:", Q2 != Q)
    print("  L139 returns 1 with recovered pubkey Q2 instead of Q:", Q2 is not None and Q2 != Q)

    ok = 0
    for off in range(67, 133):
        a = bytearray(sig) + bytearray(off + 132 - 133)
        a[off:off + 132] = bytes(132)
        sa = bytes(a[:133])
        rr = int.from_bytes(sa[0:66], "big")
        ss = int.from_bytes(sa[66:132], "big")
        rc = sa[132]
        if rr < N and 0 < ss < N and rc <= 3 and recover(rr, ss, rc, m) is not None:
            ok += 1
    print("shifted start offsets 67..132 that keep r,s canonical and recover successfully:", ok, "of 66")


if __name__ == "__main__":
    main()
