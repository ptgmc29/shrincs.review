#!/usr/bin/env python3
"""Evidence for FND-099942: bit 40 and bit 39 of H[0] = SHA1(S_1135), and the
c * b^2 = -27 mod p verification under 39-bit vs 40-bit vs 41-bit masks on the
top block of the FIPS 186-2 / SP 800-186 seed expansion for P-521.
Python 3 stdlib only; milliseconds."""
import hashlib

p = 2**521 - 1
S = bytes.fromhex("d09e8800291cb85396cc6717393284aaa0da64ba")
t, hashlen = 521, 160
s = (t - 1) // hashlen  # = 3
v = t - s * hashlen     # = 41; standard keeps v-1 = 40 bits of H[0]

S_int = int.from_bytes(S, "big")
H = [int.from_bytes(hashlib.sha1(((S_int + j) % (1 << 160)).to_bytes(20, "big")).digest(), "big")
     for j in range(s + 1)]

b = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00

def c_at(keep_bits):
    """Compose c with W_0 = H[0] mod 2^keep_bits followed by H[1..s]."""
    W0 = H[0] % (1 << keep_bits)
    return (W0 << (s * hashlen)) | (H[1] << ((s - 1) * hashlen)) | (H[2] << ((s - 2) * hashlen)) | H[3]

def verify(c):
    """c * b^2 == -27 mod p (i.e. c * b^2 = a^3 with a = -3)."""
    return (c * b * b) % p == (-27) % p

def main():
    print("H[0]              =", hex(H[0]))
    print("bit 40 of H[0]    =", (H[0] >> 40) & 1)
    print("bit 39 of H[0]    =", (H[0] >> 39) & 1)
    print("bit 41 of H[0]    =", (H[0] >> 41) & 1)
    print("W_0 (40 bits)     =", hex(H[0] % (1 << 40)))
    print("H[0] mod 2^39     =", hex(H[0] % (1 << 39)))
    print("H[0] mod 2^41     =", hex(H[0] % (1 << 41)))
    print()
    for kb, name in [(39, "v = 39 (mask keeps 39 bits)"),
                     (40, "v = 41 (standard, keeps 40 bits)"),
                     (41, "v = 42 (keeps 41 bits; nonzero only if bit 40 = 1)")]:
        c = c_at(kb)
        print(f"{name:44s} -> c bit 519 = {(c >> 519) & 1}  c*b^2 == -27 mod p? {verify(c)}")
        print(f"   c_[starts: 0x{c >> (520 - 40):010x}] ... c_[ends: 0x{c % (1 << 40):010x}]")
    # inline assertion per the claim
    assert verify(c_at(40)) is True
    assert verify(c_at(41)) is True  # because bit 40 of H[0] is 0
    assert verify(c_at(39)) is False
    print("OK: 40-bit and 41-bit masks verify; 39-bit mask breaks.")


if __name__ == "__main__":
    main()
