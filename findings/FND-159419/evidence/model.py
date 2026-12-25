"""Static byte-layout model for TASK-931917 (FND-159419).

Models the pinned 64-bit little-endian layout of one allocation holding both
the 132-byte pubnonce output (offset 0) and a one-entry pubnonces pointer
array (offset 128), the memset(pubnonce, 0, 132) at p521/src/p521_impl.h:767,
and the pointer read at line 773/774.  Curve arithmetic is independent Python
and no upstream C is compiled or run.
"""
import struct

P = (1 << 521) - 1
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
Gx = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650

def rhs(x): return (pow(x, 3, P) - 3 * x + B) % P
def inv(a): return pow(a, P - 2, P)

def add(p1, p2):
    x1, y1 = p1; x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    lam = ((3 * x1 * x1 - 3) * inv(2 * y1) if p1 == p2 else (y2 - y1) * inv(x2 - x1)) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)

def mulG(k):
    r = None; base = (Gx, Gy)
    while k:
        if k & 1:
            r = base if r is None else add(r, base)
        base = add(base, base); k >>= 1
    return r

def key_bytes(x, y): return x.to_bytes(66, 'big') + y.to_bytes(66, 'big')
def load_ok(data):
    if len(data) != 132: return False
    x = int.from_bytes(data[:66], 'big'); y = int.from_bytes(data[66:], 'big')
    return x < P and y < P and y != 0 and (y * y - rhs(x)) % P == 0

def packed(data):
    if not load_ok(data): return bytes(66)
    x = int.from_bytes(data[:66], 'big'); y = int.from_bytes(data[66:], 'big')
    out = bytearray(x.to_bytes(66, 'big'))
    if y & 1: out[0] |= 0x80
    return bytes(out)

# Caller-chosen 64-bit little-endian address layout (e.g. fixed mappings).
A0 = 0x00007f0000000000   # unintended object
A1 = 0x00007f0000000100   # intended object
Q1 = mulG(1)              # generator G at A1
Q0 = mulG(2)              # 2G at A0
K1 = key_bytes(*Q1)
K0 = key_bytes(*Q0)
assert load_ok(K1) and load_ok(K0)

# One allocation: pubnonce at offset 0 (132 bytes), pubnonces[0] at offset 128.
buf = bytearray(136)
buf[0:132] = b'\x00' * 132
struct.pack_into('<Q', buf, 128, A1)
ptr_before = struct.unpack_from('<Q', buf, 128)[0]
print('pointer before memset: 0x%016x' % ptr_before)

# Line 767: memset(pubnonce, 0, sizeof(*pubnonce)) zeroes offsets 0..131.
buf[0:132] = b'\x00' * 132
ptr_after = struct.unpack_from('<Q', buf, 128)[0]
print('pointer after memset:  0x%016x' % ptr_after)
print('pointer is non-NULL:', ptr_after != 0)
print('pointer changed:', ptr_after != ptr_before)
print('low 32 bits cleared:', ptr_after == ptr_before & ~0xffffffff)

objects = {A0: (Q0, K0), A1: (Q1, K1)}
loaded = objects.get(ptr_after)
print('dereferenced object address present:', loaded is not None)
print('loaded object is intended:', ptr_after == A1)
loaded_pt, loaded_bytes = loaded if loaded is not None else (None, None)
print('loaded key load_ok:', load_ok(loaded_bytes) if loaded_bytes is not None else None)
print('loaded key equals 2G:', loaded_bytes == K0)
print('intended key equals G:', K1 == key_bytes(*Q1))
print('loaded differs from intended:', loaded_bytes != K1)

# n = 1: Qj starts at infinity, one add of the loaded point, non-infinity,
# save loaded point into pubnonce, return 1.
Qj = loaded_pt
res = Qj
print('n=1 result non-infinity:', res is not None)
print('combine return value:', 1 if res is not None else 0)
print('result equals unintended 2G:', res == Q0)
print('result equals intended G:', res == Q1)
print('result packed:', packed(key_bytes(*res)).hex())
print('intended packed:', packed(K1).hex())
