#!/usr/bin/env python3
"""Clean-room model of secp521r1_ec_pubkey_serialize at 5576d1da for an
outputlen pointer placed inside the output buffer. Arithmetic only; no
upstream or contributor code is compiled or executed."""
import struct

P = 2**521 - 1
B = int('0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef10'
        '9e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00', 16)
GX = int('00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d'
         '3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66', 16)
GY = int('011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e'
         '662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650', 16)

assert (GY * GY - (GX**3 - 3 * GX + B)) % P == 0
assert GY % 2 == 0 and (GX >> 520) == 0

# Serialized forms of G (p521_eckey_pubkey_serialize, p521_impl.h:292-326).
X66 = GX.to_bytes(66, 'big')
Y66 = GY.to_bytes(66, 'big')
PACKED = bytes([((GX >> 520) & 1) | ((GY & 1) << 7)]) + X66[1:]
COMPRESSED = bytes([0x03 if (GY & 1) else 0x02]) + X66
UNCOMPRESSED = bytes([0x04]) + X66 + Y66
MODES = [('PACKED', PACKED), ('COMPRESSED', COMPRESSED), ('UNCOMPRESSED', UNCOMPRESSED)]
assert [len(x) for _, x in MODES] == [66, 67, 133]

SZ = 8  # 64-bit size_t: the pointer write at p521_impl.h:322 is 8 bytes

def serialize_with_aliased_outputlen(mode_bytes, k, capacity=None, buf_size=None):
    """Model: output=buf, outputlen=(size_t*)(buf+k), capacity = initial *outputlen."""
    size = len(mode_bytes)
    if capacity is None:
        capacity = size
    if buf_size is None:
        buf_size = capacity
    buf = bytearray(buf_size)
    # Initial *outputlen value as the bytes at buf[k .. k+7].
    buf[k:k + SZ] = struct.pack('<Q', capacity)
    assert int.from_bytes(buf[k:k + SZ], 'little') == capacity >= size
    # L301: *outputlen = 0
    buf[k:k + SZ] = b'\0' * SZ
    # L318: memset(output, 0, len), where len is the initial *outputlen.
    buf[0:capacity] = b'\0' * capacity
    # L320: p521_eckey_pubkey_serialize writes the serialization into output.
    buf[0:size] = mode_bytes
    # L322: *outputlen = len (local len becomes the serialized size).
    buf[k:k + SZ] = struct.pack('<Q', size)
    return bytes(buf)

for name, exp in MODES:
    size = len(exp)
    diffs = {}
    for k in range(0, size - SZ + 1):
        got = serialize_with_aliased_outputlen(exp, k)
        d = [i for i in range(size) if got[i] != exp[i]]
        diffs[k] = d
    keys = sorted(diffs)
    print('%s size=%d offsets k=0..%d: %d offsets return 1 with output != key' % (
        name, size, keys[-1], sum(1 for k in keys if diffs[k])))
    for k in (0, 8):
        got = serialize_with_aliased_outputlen(exp, k)
        print('  k=%d overwritten=%s got[0:16]=%s (expected %s)' % (
            k, diffs[k][:10], got[:16].hex(), exp[:16].hex()))
        assert got != exp and got[0] != exp[0] if k == 0 else got != exp
    # A larger caller buffer where capacity > serialized length.
    got = serialize_with_aliased_outputlen(exp, 8, capacity=size + 100, buf_size=size + 100)
    print('  capacity=%d k=8 overwritten key bytes=%s' % (size + 100, [i for i in range(size) if got[i] != exp[i]]))
