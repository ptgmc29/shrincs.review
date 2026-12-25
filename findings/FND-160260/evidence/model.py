"""Static byte-layout and arithmetic model for TASK-934269 (finding on
secp521r1_musig_pubkey_agg).

Models one 144-byte allocation holding the 132-byte secp521r1_pubkey agg_pk
(offset 0) and a two-entry pubkeys pointer array (offset 128), the
memset(agg_pk, 0, 132) at p521/src/modules/musig/keyagg_impl.h:107, and the
later pubkeys[i] reads at lines 122-143.  Curve arithmetic and SHAKE256 are
independent Python (hashlib) and no upstream C is compiled or run.
"""
import hashlib
import struct

P = (1 << 521) - 1
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
Gx = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409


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
    k %= N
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


def frame(data):
    return len(data).to_bytes(8, 'big') + data


def v4_stream(tag, out_len):
    return frame(b'libp521/v4') + frame(b'SHAKE256') + frame(tag) + out_len.to_bytes(8, 'big')


def musig_list_hash(key_bytes_list):
    s = v4_stream(b'musig/list', 64)
    s += (len(key_bytes_list) * 66).to_bytes(8, 'big')
    for kb in key_bytes_list:
        s += kb
    return hashlib.shake_256(s).digest(64)


def musig_weight(pks_hash, pk_enc66):
    s = v4_stream(b'musig/weight', 66) + frame(pks_hash) + frame(pk_enc66)
    return int.from_bytes(hashlib.shake_256(s).digest(66), 'big') % N


G = (Gx, Gy)
P2 = mul(G, 2)
P3 = mul(G, 3)
K1 = key_bytes(G)
K2 = key_bytes(P2)
K3 = key_bytes(P3)
assert load_ok(K1) and load_ok(K2) and load_ok(K3)

# Caller-chosen 64-bit little-endian addresses in mapped objects.
A0 = 0x00007f0000000000   # unintended object (holds 2G)
A1 = 0x00007f0000000100   # intended object (holds G)
A2 = 0x00007f0000000200   # second participant object (holds 3G)

# One allocation: agg_pk at offset 0 (132 bytes), pubkeys[0..1] at 128 and 136.
buf = bytearray(144)
struct.pack_into('<Q', buf, 128, A1)   # pubkeys[0] -> G
struct.pack_into('<Q', buf, 136, A2)   # pubkeys[1] -> 3G
ptr0_before = struct.unpack_from('<Q', buf, 128)[0]
ptr1_before = struct.unpack_from('<Q', buf, 136)[0]
print('pubkeys[0] before memset: 0x%016x' % ptr0_before)
print('pubkeys[1] before memset: 0x%016x' % ptr1_before)

# Line 107: memset(agg_pk, 0, sizeof(*agg_pk)) zeroes offsets 0..131.
buf[0:132] = b'\x00' * 132
ptr0_after = struct.unpack_from('<Q', buf, 128)[0]
ptr1_after = struct.unpack_from('<Q', buf, 136)[0]
print('pubkeys[0] after memset:  0x%016x' % ptr0_after)
print('pubkeys[1] after memset:  0x%016x' % ptr1_after)
print('pubkeys[0] non-NULL:', ptr0_after != 0)
print('pubkeys[0] changed:', ptr0_after != ptr0_before)
print('pubkeys[0] low 32 bits cleared:', ptr0_after == (ptr0_before & ~0xffffffff))
print('pubkeys[1] unchanged:', ptr1_after == ptr1_before)

objects = {A0: (P2, K2), A1: (G, K1), A2: (P3, K3)}
loaded = objects.get(ptr0_after)
print('dereferenced address present:', loaded is not None)
print('loaded object is intended:', ptr0_after == A1)
loaded_pt, loaded_bytes = loaded if loaded is not None else (None, None)
print('loaded key load_ok:', load_ok(loaded_bytes) if loaded_bytes is not None else None)
print('loaded key equals 2G:', loaded_bytes == K2)

# Intended aggregation over (G, 3G).
hash_int = musig_list_hash([packed66(K1), packed66(K3)])
w_int = musig_weight(hash_int, packed66(K1))
q_int = add(mul(G, w_int), P3)
print('intended weight zero:', w_int == 0)
print('intended aggregate finite:', q_int is not None)

# Actual aggregation after the clear: pubkeys[0] now points at 2G.
hash_act = musig_list_hash([packed66(K2), packed66(K3)])
w_act = musig_weight(hash_act, packed66(K2))
q_act = add(mul(P2, w_act), P3)
print('actual weight zero:', w_act == 0)
print('actual aggregate finite:', q_act is not None)
print('actual aggregate loadable:', load_ok(key_bytes(q_act)) if q_act is not None else None)
print('actual aggregate differs from intended:',
      q_act is not None and q_int is not None and key_bytes(q_act) != key_bytes(q_int))

# Validate the SHAKE256 framing/weight/curve code against the published vector
# p521/vectors/roasbeef_packed66/shake256.txt line 7 (keys 3G,5G, aggregate).
p5 = mul(G, 5)
h_v = musig_list_hash([packed66(key_bytes(P3)), packed66(key_bytes(p5))])
w_v = musig_weight(h_v, packed66(key_bytes(P3)))
q_v = add(mul(P3, w_v), p5)
vec = '81e9b110dbe8e0dca75d0c469a63fa2f56c06fc7c3fd10fc0356a68e16afc8b69b62e0b8f0f09192779e016cb97476365f6781eb64ec888297c65c2d24b066ea1fcb'
print('published aggregate vector reproduced:', packed66(key_bytes(q_v)).hex() == vec)

# keyagg_cache memset at line 108 covers offsets 0..397 of a 398-byte object;
# check the straddling-entry behaviour at its far edge for completeness.
buf2 = bytearray(408)
struct.pack_into('<Q', buf2, 392, A1)
p_edge_before = struct.unpack_from('<Q', buf2, 392)[0]
buf2[0:398] = b'\x00' * 398
p_edge_after = struct.unpack_from('<Q', buf2, 392)[0]
print('cache-edge entry before: 0x%016x after: 0x%016x' % (p_edge_before, p_edge_after))
print('cache-edge entry becomes NULL:', p_edge_after == 0)
