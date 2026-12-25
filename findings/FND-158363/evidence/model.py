#!/usr/bin/env python3
"""Independent arithmetic model for the ec_pubkey_combine shifted-overlap follow-up.

No upstream C code is compiled or executed.  This script reconstructs the
P-521 field arithmetic and the byte layout of secp521r1_pubkey (66-byte
big-endian x || 66-byte big-endian y) at PIN-EXT-ext-libsecp521r1 commit
5576d1da62415864b2046e0e208ad63f89d95258, then models the 132-byte
memset(pubnonce, 0, 132) at p521/src/p521_impl.h:767 for a 263-byte
enclosing allocation with pubnonce at offset 0 and pubnonses[0] at offset 131.
"""

P = 2**521 - 1

# P521_B_LIMBS from p521/src/curves/secp521r1.h:40 (9 x 58-bit limbs, little-endian)
B_LIMBS = [
    0x03451fd46b503f00, 0x00f7e20f4b0d3c7b, 0x000bd3bb1bf07357,
    0x0147b1fa4dec594b, 0x018ef109e1561939, 0x026cc57cee2d2264,
    0x00540eea2da725b9, 0x02687e4a688682da, 0x0051953eb9618e1c,
]
B = sum(limb << (58 * i) for i, limb in enumerate(B_LIMBS))


def f(x):
    """Right-hand side of y^2 = x^3 - 3x + b over F_p."""
    return (x * x * x - 3 * x + B) % P


def sqrt_mod_p(a):
    """Square root mod p = 2^521 - 1 (p == 3 mod 4), or None if non-residue."""
    a %= P
    if a == 0:
        return 0
    if pow(a, (P - 1) // 2, P) != 1:
        return None
    return pow(a, (P + 1) // 4, P)


def b66(x):
    return x.to_bytes(66, "big")


def main():
    assert P == 2**521 - 1
    assert B < P
    inv6 = pow(6, -1, P)

    # Shift L = 1: clear only the most significant byte of x (a 0x01 in
    # byte 0).  x0 = xp + d, d = 2^520; f(xp) == f(x0) demands
    # 3*xp^2 + 3*d*xp + d^2 - 3 == 0 (mod P), with discriminant 36 - 3*d^2.
    L = 1
    base = 1 << (8 * (66 - L))   # 2^520
    for h in range(1, min((1 << (8 * L)) - 1, (P - 1) // base) + 1):
        d = h * base
        delta = (36 - 3 * d * d) % P
        s = sqrt_mod_p(delta)
        if s is None:
            continue
        for xp in ((-3 * d + s) * inv6 % P, (-3 * d - s) * inv6 % P):
            if xp >= base:
                continue
            x0 = xp + d
            if x0 >= P or x0 == xp:
                continue
            if f(xp) != f(x0):
                continue
            y = sqrt_mod_p(f(x0))
            if y in (None, 0):
                continue
            # We have a witness.
            assert x0 < P and xp < P and y < P and y != 0
            assert f(x0) == (y * y) % P
            assert f(xp) == (y * y) % P
            assert b66(x0)[0] == 0x01 and b66(xp)[0] == 0x00
            assert b66(x0)[1:] == b66(xp)[1:]
            print(f"L={L} h={h}")
            print(f"x0={b66(x0).hex()}")
            print(f"xp={b66(xp).hex()}")
            print(f"y ={b66(y).hex()}")
            print(f"f(x0)==f(xp)==y^2: {f(x0) == (y * y) % P}")
            print(f"x0<p: {x0 < P}  xp<p: {xp < P}  y<p: {y < P}  y!=0: {y != 0}")
            # Model the overlapping allocation: 263 bytes.
            #   pubnonce (out) at offset 0..131
            #   input pubkey P0 at offset 131..262
            alloc = bytearray(263)
            alloc[0:132] = b"\x00" * 132
            alloc[131:263] = b66(x0) + b66(y)
            before = bytes(alloc[131:263])
            # p521_impl.h:767: memset(pubnonce, 0, sizeof(*pubnonce)) = 132 bytes
            alloc[0:132] = b"\x00" * 132
            after = bytes(alloc[131:263])
            x_read = int.from_bytes(after[:66], "big")
            y_read = int.from_bytes(after[66:], "big")
            assert x_read == xp and y_read == y
            assert x_read < P and y_read < P and y_read != 0
            assert f(x_read) == (y_read * y_read) % P
            print(f"input x0 before clear byte0=0x{before[0]:02x}; after clear x_read byte0=0x{after[0]:02x}")
            print(f"load(x_read,y_read) valid: {f(x_read) == (y_read * y_read) % P}")
            # n=1 combine: Q = (xp, y), not infinity; save writes out=0..131
            out = b66(x_read) + b66(y_read)
            assert len(out) == 132
            assert out != b66(x0) + b66(y)
            print(f"out = xp||y (132 bytes), differs from input point: {out != b66(x0) + b66(y)}")
            print("combine n=1 returns 1 with the altered point")
            # final allocation after save overwrites out[0..131]
            alloc[0:132] = out
            print(f"final alloc[131] (input byte0 overwritten by out[131]=0x{alloc[131]:02x})")
            return
    raise SystemExit("no witness found")


if __name__ == "__main__":
    main()
