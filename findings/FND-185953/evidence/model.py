#!/usr/bin/env python3
"""Static byte-layout model for FND-185953 (no upstream C code compiled or run).

Models secp521r1_musig_partial_sign's `memset(partial_sig, 0, 70)` when the
70-byte partial_sig output shares the address of the 198-byte keypair input:
keypair = secret scalar (66 B) || public key x (66 B) || public key y (66 B).
"""
p = (1 << 521) - 1
b = int('0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109'
        'e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00', 16)
gx = int('00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3'
         'dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66', 16)
gy = int('011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e6'
         '62c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650', 16)


def on_curve(x, y):
    return (y * y - (x * x * x - 3 * x + b)) % p == 0


def be66(v):
    return v.to_bytes(66, 'big')


sk = be66(0x01)  # any valid secret scalar 1 <= d < n (here d = 1)
x = be66(gx)
y = be66(gy)
keypair = bytearray(sk + x + y)
assert len(keypair) == 198 and on_curve(gx, gy)

print('generator on curve:', on_curve(gx, gy))
print('keypair layout: secret[0..65], x[66..131], y[132..197]')

# Case 1: partial_sig == keypair->data (offset 0); memset 70 bytes.
kp = bytearray(keypair)
kp[0:70] = b'\x00' * 70
sk2 = bytes(kp[0:66]); x2 = int.from_bytes(kp[66:132], 'big'); y2 = int.from_bytes(kp[132:198], 'big')
print('offset 0: sk all zero:', sk2 == b'\x00' * 66)
print('offset 0: x first 4 bytes zero:', bytes(kp[66:70]) == b'\x00' * 4)
print('offset 0: corrupted pk on curve:', on_curve(x2, y2))
print('offset 0: scalar_set_b66_seckey(0) accepts:', sk2 != b'\x00' * 66)

# Case 2: partial_sig == keypair->data + 66 (offset 66); memset 70 bytes.
kp2 = bytearray(keypair)
kp2[66:136] = b'\x00' * 70
x3 = int.from_bytes(kp2[66:132], 'big'); y3 = int.from_bytes(kp2[132:198], 'big')
print('offset 66: x all zero:', kp2[66:132] == b'\x00' * 66)
print('offset 66: y first 4 bytes zero:', bytes(kp2[132:136]) == b'\x00' * 4)
print('offset 66: corrupted pk on curve:', on_curve(x3, y3))

# Disjoint buffers: keypair untouched.
print('disjoint: keypair unchanged:', bytes(keypair) == sk + x + y)
