#!/usr/bin/env python3
"""Clean-room check of the recovery identity in bip-p521-schnorr.md L83-84.

Uses a small prime modulus to show the algebra only; no upstream code is
imported or executed.
"""
N = 2**61 - 1  # a 521-bit-scale prime would behave the same; toy 61-bit prime

d = 0x123456789ABCDEF % N
k = 0x0FEDCBA987654321 % N
m = b"message"
e = 0x9E3779B97F4A7C15 % N  # stands in for hash_to_scalar("schnorr/challenge", r, pk, m)
assert e != 0

# Signer equation L84.
s = (k + e * d) % N
# Party that knows k and public (e): L84 rearranged.
d_recovered = ((s - k) * pow(e, -1, N)) % N
print("d            =", hex(d))
print("s            =", hex(s))
print("d_recovered  =", hex(d_recovered))
print("identity_ok  =", d_recovered == d)

# Seed-based alternative nonce: k = H(seed, m) mod N.
import hashlib
seed = b"supplier-seed"
k2 = int.from_bytes(hashlib.sha256(seed + m).digest(), "big") % N
s2 = (k2 + e * d) % N
d2 = ((s2 - k2) * pow(e, -1, N)) % N
print("k2           =", hex(k2))
print("d2_recovered =", hex(d2))
print("seed_case_ok =", d2 == d)
