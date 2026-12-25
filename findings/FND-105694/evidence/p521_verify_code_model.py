#!/usr/bin/env python3
"""Clean-room stdlib model of wolfSSL ecc_verify_hash's final point add.

Pinned source: wolfSSL/wolfssl f1bb58b3c66576dd626e5f1537071ca8dddcefec,
wolfcrypt/src/ecc.c blob ae953ca896b37bd901d143aa7ea89dac7ff0478a:
  ecc_verify_hash L10271-10625; two wc_ecc_mulmod_ex calls at L10523/L10536;
  _ecc_projective_add_point_safe at L10553; ecc_map at L10576;
  v = mG->x mod order at L10589; compare with r at L10593.
  _ecc_projective_add_point formula at L2420-2531 (mont_mul/mont_sqr).
Under WOLFSSL_STM32_PKA + WC_STM32_PKA_SIGN_ONLY:
  ecc.c L329-341 defines HAVE_ECC_VERIFY_HELPER;
  stm32.c (blob 099480f12c57405f5ccaba0bc61fbd4d97e346e1) L6426-6541 wc_ecc_mulmod_ex2/eq
  return affine (x, y, z=1) from PKA; L6543-6551 ecc_map_ex returns MP_OKAY and
  does not touch the point (the ecc.c ecc_map_ex at L2991 is compiled out under
  WOLFSSL_STM32_PKA by the guard L2979-2980 unless WC_STM32_PKA_VERIFY_ONLY).
For P-521 with SP integer math (WOLFSSL_SP_MATH_ALL), sp.h L1408 maps
mp_montgomery_calc_normalization to sp_mont_norm (sp_int.c L19170-19215):
norm = 2^count_bits(m) - m = 2^521 - (2^521 - 1) = 1, so ecc_mont_mul is
ordinary multiplication mod p.  This model uses that equality.
"""
from hashlib import sha512

p = 2**521 - 1
a = p - 3
b = 0x51953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
Gx = 0xc6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy = 0x11839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
n = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409

def inv(x, m): return pow(x, -1, m)

def eadd(P, Q):
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2:
        if (y1 + y2) % p == 0: return None
        l = (3 * x1 * x1 + a) * inv(2 * y1, p) % p
    else:
        l = (y2 - y1) * inv(x2 - x1, p) % p
    x3 = (l * l - x1 - x2) % p
    y3 = (l * (x1 - x3) - y1) % p
    return x3, y3

def mul(k, P):
    R = None; Q = P
    while k:
        if k & 1: R = eadd(R, Q)
        Q = eadd(Q, Q); k >>= 1
    return R

G = (Gx, Gy)
assert (Gy*Gy - (Gx**3 + a*Gx + b)) % p == 0
assert mul(n, G) is None and mul(n + 1, G) == G
print("P-521 params ok; n*G = O")

d = 0x0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
k = 0x0fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210f
Q = mul(d, G)
r = mul(k, G)[0] % n
e = int.from_bytes(sha512(b"test message").digest(), "big")
s = inv(k, n) * (e + r * d) % n
assert 0 < r < n and 0 < s < n and e < n
w = inv(s, n)
u1 = e * w % n
u2 = r * w % n
assert u1 and u2
A = mul(u1, G)          # what the PKA returns for u1*G: affine z=1
B = mul(u2, Q)          # what the PKA returns for u2*Q: affine z=1
S = eadd(A, B)
print("valid signature: r =", hex(r)[:24] + "...")
print("true affine sum x mod n == r:", S[0] % n == r)

def code_add_affine(P, Q):
    """Exact sequence of _ecc_projective_add_point (ecc.c L2420-2531) with
    ecc_mont_mul = multiplication mod p (R=1), inputs P,Q affine (z=1)."""
    x1, y1 = P; x2, y2 = Q
    x, y, z = x1, y1, 1
    z1, z2 = 1, 1               # both PKA products are affine (z=1)
    # if (Q->z != 0): T1=Qz^2; X=X*T1; T1=Qz*T1; Y=Y*T1  (identities here)
    t1 = z2 * z2 % p
    x = t1 * x % p
    t1 = z2 * t1 % p
    y = t1 * y % p
    # T1 = z*z ; T2 = Qx*T1 ; T1 = z*T1 ; T1 = Qy*T1
    t1 = z1 * z1 % p
    t2 = x2 * t1 % p
    t1 = z1 * t1 % p
    t1 = y2 * t1 % p
    y = (y - t1) % p            # r = Y1' - Y2'
    t1 = (t1 + t1) % p
    t1 = (t1 + y) % p           # Y1' + Y2'
    x = (x - t2) % p            # h = X1' - X2'
    t2 = (t2 + t2) % p
    t2 = (t2 + x) % p           # X1' + X2'
    z = z * z2 % p              # Z = Z * Q->z
    z = z * x % p               # Z = Z * h
    t1 = t1 * x % p
    x = x * x % p
    t2 = t2 * x % p
    t1 = t1 * x % p
    x = y * y % p
    x = (x - t2) % p
    t2 = (t2 - x) % p
    t2 = (t2 - x) % p
    t2 = t2 * y % p
    y = (t2 - t1) % p
    y = y * inv(2, p) % p
    return x, y, z

X3, Y3, Z3 = code_add_affine(A, B)
v = X3 % n                       # mp_mod(mG->x, curve->order, v) at L10589
print("code add: Z3 == 1 ?", Z3 == 1)
print("code compares v = X3 mod n: v == r ?", v == r)
Xa = X3 * inv(Z3 * Z3 % p, p) % p
Ya = Y3 * inv(Z3 ** 3 % p, p) % p
print("(X3/Z3^2, Y3/Z3^3) == true affine sum:", (Xa, Ya) == S)
print("affine x mod n == r:", Xa % n == r)
print("X3 == r ?", X3 == r, "; X3 == r*Z3^2 mod p ?", X3 == r * Z3 * Z3 % p)
print("ecc_map is a no-op in stm32.c under WC_STM32_PKA_SIGN_ONLY -> res stays 0")
