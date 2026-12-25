#!/usr/bin/env python3
"""Independent arithmetic/layout model for the aggnonce_parse overlap.

No upstream C code is compiled or run. Constants come from the pinned
rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258:
P = 2^521 - 1; curve y^2 = x^3 - 3x + b.
"""
P = (1 << 521) - 1
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
GY = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650


def inv(a):
    return pow(a, P - 2, P)


def add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    x1, y1 = p
    x2, y2 = q
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p == q:
        m = (3 * x1 * x1 - 3) * inv(2 * y1) % P
    else:
        m = (y2 - y1) * inv(x2 - x1) % P
    x3 = (m * m - x1 - x2) % P
    y3 = (m * (x1 - x3) - y1) % P
    return (x3, y3)


def on_curve(p):
    x, y = p
    return (y * y - (x * x * x - 3 * x + B)) % P == 0


def be66(n):
    return n.to_bytes(66, "big")


def packed66(p):
    x, y = p
    b = bytearray(be66(x))
    assert (b[0] & 0xfe) == 0
    if y & 1:
        b[0] |= 0x80
    return bytes(b)


def point_from_packed66(enc):
    assert len(enc) == 66
    assert (enc[0] & 0x7e) == 0
    odd = (enc[0] >> 7) & 1
    x = int.from_bytes(bytes([enc[0] & 1]) + enc[1:], "big")
    rhs = (x * x * x - 3 * x + B) % P
    y = pow(rhs, (P + 1) // 4, P)
    if (y * y) % P != rhs:
        return None
    if (y & 1) != odd:
        y = P - y
    return (x, y)


def main():
    G = (GX, GY)
    G2 = add(G, G)
    print("P = 2^521 - 1 =", P)
    print("b =", hex(B))
    print("legendre(b) =", pow(B, (P - 1) // 2, P))
    y_even = pow(B, (P + 1) // 4, P)
    print("y_even =", hex(y_even))
    print("y_even even =", (y_even & 1) == 0)
    print("y_even^2 mod P == b =", (y_even * y_even) % P == B)
    P0 = (0, y_even)
    print("P0 = (0, y_even) on curve =", on_curve(P0))
    print("P0 on curve =", on_curve(P0), "P0 != G =", P0 != G, "P0 != 2G =", P0 != G2)
    print("G on curve =", on_curve(G), "2G on curve =", on_curve(G2))

    original = packed66(G) + packed66(G2)
    print("packed66(G) first byte =", hex(original[0]), "len =", len(original))
    # Input half zeroed by memset(nonce, 0, 268) when in132 == nonce->data.
    inp = bytes(132)
    print("input after 268-byte clear all zero =", all(v == 0 for v in inp))
    p0 = point_from_packed66(inp[0:66])
    p1 = point_from_packed66(inp[66:132])
    print("both halves decode to P0 =", p0 == P0 and p1 == P0)
    print("decoded point equals original G/2G =", p0 == G and p1 == G2)
    magic = bytes([0xa8, 0xb7, 0xe8, 0x52])
    saved = magic + be66(P0[0]) + be66(P0[1]) + be66(P0[0]) + be66(P0[1])
    print("saved len =", len(saved))
    print("saved starts with aggnonce magic =", saved[:4] == magic)
    print("saved halves equal key(P0) =", saved[4:136] == be66(0) + be66(y_even))
    print("saved differs from magic||original packing =", saved[4:136] + saved[136:268] != original)
    print("parse_packed returns success for 0x00^66 =", point_from_packed66(bytes(66)) is not None)


if __name__ == "__main__":
    main()
