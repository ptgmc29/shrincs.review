"""Static byte-layout and arithmetic model for TASK-932348 (FND-160409):
secp521r1_musig_pubnonce_parse memset before parsing an aliased in132.

Models p521/src/modules/musig/session_impl.h:232 memset(nonce, 0, 268) and
:236 parse of in132 == nonce->data.  Independent Python; no upstream C is
compiled or run.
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


def key_bytes(pt):
    x, y = pt
    return x.to_bytes(66, 'big') + y.to_bytes(66, 'big')


def load_ok(data):
    if len(data) != 132:
        return False
    x = int.from_bytes(data[:66], 'big')
    y = int.from_bytes(data[66:], 'big')
    return x < P and y < P and y != 0 and (y * y - rhs(x)) % P == 0


def packed66(data):
    x = int.from_bytes(data[:66], 'big')
    y = int.from_bytes(data[66:], 'big')
    out = bytearray(x.to_bytes(66, 'big'))
    if y & 1:
        out[0] |= 0x80
    return bytes(out)


G = (Gx, Gy)
P2 = mul(G, 2)

# x = 0 is a valid P-521 x-coordinate: b is a quadratic residue mod p.
print('b quadratic residue mod p (legendre == 1):', pow(B, (P - 1) // 2, P) == 1)
y0 = pow(B, (P + 1) // 4, P)  # p == 3 mod 4
print('y_even^2 == b mod p:', (y0 * y0 - B) % P == 0)
print('y_even is even:', y0 % 2 == 0)
P0 = (0, y0)
print('P0 on curve:', (y0 * y0 - rhs(0)) % P == 0)
print('P0 != G and P0 != 2G:', P0 != G and P0 != P2)
print('P0 y != 0:', y0 != 0)


def parse_packed_zero66():
    """p521_eckey_pubkey_parse_packed on 0x00^66: x = 0, y_odd = 0."""
    pub66 = bytes(66)
    assert (pub66[0] & 0x7e) == 0
    y_odd = (pub66[0] >> 7) & 1
    x = pub66[0] & 0x01
    assert x == 0
    return (x, y0 if y_odd == 0 else (P - y0) % P)


print('0x00^66 decodes to P0:', parse_packed_zero66() == P0)

intended = packed66(key_bytes(G)) + packed66(key_bytes(P2))
print('intended public nonce input length:', len(intended))
print('intended packed66(G) is not 0x00^66:', intended[:66] != bytes(66))
print('intended input loadable as two P-521 points:',
      load_ok(key_bytes(G)) and load_ok(key_bytes(P2)))

# One 268-byte secp521r1_musig_pubnonce; caller passes in132 = nonce->data.
nonce = bytearray(268)
nonce[0:132] = intended
print('input before clear first bytes: %02x %02x' % (nonce[0], nonce[1]))
# session_impl.h:232 memset(nonce, 0, sizeof(*nonce))
nonce[:] = b'\x00' * 268
in132_after = bytes(nonce[0:132])
print('alias in132 after memset is all zero:', in132_after == bytes(132))
print('both halves are 0x00^66:',
      in132_after[0:66] == bytes(66) and in132_after[66:132] == bytes(66))
r0 = parse_packed_zero66()
r1 = parse_packed_zero66()
print('both parsed halves are P0:', r0 == P0 and r1 == P0)

# Saved pubnonce: magic 0xf57a3d52 || key_bytes(R1) || key_bytes(R2).
saved = bytes([0xf5, 0x7a, 0x3d, 0x52]) + key_bytes(r0) + key_bytes(r1)
print('saved nonce length:', len(saved), 'magic ok:', saved[:4] == bytes([0xf5, 0x7a, 0x3d, 0x52]))
print('saved nonce encodes P0||P0:',
      saved[4:136] == key_bytes(P0) and saved[136:268] == key_bytes(P0))
print('saved nonce differs from intended:',
      saved[4:268] != key_bytes(G) + key_bytes(P2))
print('P0 x hex:', key_bytes(P0)[:66].hex())
print('P0 y hex:', key_bytes(P0)[66:].hex())
