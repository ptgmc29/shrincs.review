#!/usr/bin/env python3
"""Clean-room NIST P-521 witness for FND-154020 (TASK-931873).

Demonstrates a valid non-zero t_0 and valid non-zero label_tweak = n - t_0
whose modular sum in secp521r1_silentpayments_recipient_scan_outputs (line 691)
is 0 mod n, causing 0x00^66 to be written to found_outputs[0]->tweak with return 1.
"""
import hashlib
import struct

P = (1 << 521) - 1
A = P - 3
B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
GX = 0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
GY = 0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
G = (GX, GY)


def point_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1 + A) * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def point_mul(pt, k):
    r = None
    q = pt
    while k > 0:
        if k & 1:
            r = point_add(r, q)
        q = point_add(q, q)
        k >>= 1
    return r


def encode_packed(pt):
    x, y = pt
    b = bytearray(x.to_bytes(66, "big"))
    if y & 1:
        b[0] |= 0x80
    return bytes(b)


def frame(data: bytes) -> bytes:
    return struct.pack(">Q", len(data)) + data


def derive(size: int, tag: str, parts) -> bytes:
    h = hashlib.shake_256()
    h.update(frame(b"libp521/v4"))
    h.update(frame(b"SHAKE256"))
    h.update(frame(tag.encode("ascii")))
    h.update(struct.pack(">Q", size))
    for part in parts:
        h.update(frame(part))
    return h.digest(size)


def main() -> None:
    a, b_scan, b_spend = 7, 11, 13
    A_sum = point_mul(G, a)
    B_spend = point_mul(G, b_spend)
    outpoint = b"\x01" * 36

    ih_b = bytearray(derive(66, "sp/inputs", [outpoint, encode_packed(A_sum)]))
    ih_b[0] &= 0x01
    ih = int.from_bytes(ih_b, "big")
    assert 0 < ih < N

    ss66 = encode_packed(point_mul(A_sum, (b_scan * ih) % N))
    tk_b = bytearray(derive(66, "sp/sharedsecret", [ss66, struct.pack(">I", 0)]))
    tk_b[0] &= 0x01
    t_0 = int.from_bytes(tk_b, "big")
    assert 0 < t_0 < N

    label_tweak = N - t_0
    assert 0 < label_tweak < N
    L_pt = point_mul(G, label_tweak)

    unlabeled_out = point_add(B_spend, point_mul(G, t_0))
    tx_out = point_add(unlabeled_out, L_pt)
    assert tx_out == B_spend
    assert tx_out != unlabeled_out

    cand_label = point_add(tx_out, (unlabeled_out[0], (-unlabeled_out[1]) % P))
    assert cand_label == L_pt

    combined = (t_0 + label_tweak) % N
    assert combined == 0
    tweak_out = combined.to_bytes(66, "big")
    assert tweak_out == bytes(66)
    print(f"t_0         = {t_0:0132x}")
    print(f"label_tweak = {label_tweak:0132x}")
    print(f"combined    = {tweak_out.hex()} (ALL ZERO, 66 bytes)")


if __name__ == "__main__":
    main()
