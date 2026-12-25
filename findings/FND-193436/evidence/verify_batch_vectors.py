#!/usr/bin/env python3
"""Clean-room NIST P-521 packed66 Schnorr single and batch verifier.

Written from scratch from bip-p521-schnorr.md (commit 621d3bb8e3ccf8643a1313177a997361cb538d52)
using only the Python 3 standard library. Does not import or copy upstream code.
Run with:
    python3 -I verify_batch_vectors.py <test-vectors.csv> <p521_schnorr_vectors.json>
"""
import csv
import hashlib
import json
import sys

# NIST P-521 domain parameters (SEC 2 section 2.6.1 / FIPS 186-5 / SP 800-186)
P = (1 << 521) - 1
B = (
    0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109
    * (1 << 264)
    + 0xE156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
)
N = (
    0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA
    * (1 << 256)
    + 0x51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
)
G = (
    0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66,
    0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650,
)


def pt_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    x1, y1 = a
    x2, y2 = b
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        slope = ((3 * x1 * x1 - 3) * pow(2 * y1, P - 2, P)) % P
    else:
        slope = ((y2 - y1) * pow(x2 - x1, P - 2, P)) % P
    x3 = (slope * slope - x1 - x2) % P
    y3 = (slope * (x1 - x3) - y1) % P
    return (x3, y3)


def pt_mul(pt, k):
    k %= N
    acc = None
    cur = pt
    while k > 0:
        if k & 1:
            acc = pt_add(acc, cur)
        cur = pt_add(cur, cur)
        k >>= 1
    return acc


def decode_packed66(raw: bytes):
    if len(raw) != 66 or (raw[0] & 0x7E) != 0:
        return None
    y_parity = raw[0] >> 7
    x = int.from_bytes(bytes([raw[0] & 1]) + raw[1:], "big")
    if x >= P:
        return None
    rhs = (pow(x, 3, P) - 3 * x + B) % P
    y = pow(rhs, 1 << 519, P)
    if (y * y) % P != rhs:
        return None
    if (y & 1) != y_parity:
        y = P - y
    return (x, y)


def u64_be(v: int) -> bytes:
    return v.to_bytes(8, "big")


def frame(data: bytes) -> bytes:
    return u64_be(len(data)) + data


def challenge(r: bytes, pk: bytes, msg: bytes) -> int:
    transcript = (
        frame(b"libp521/v4")
        + frame(b"SHAKE256")
        + frame(b"schnorr/challenge")
        + u64_be(66)
        + frame(r)
        + frame(pk)
        + frame(msg)
    )
    return int.from_bytes(hashlib.shake_256(transcript).digest(66), "big") % N


def single_verify(pk: bytes, msg: bytes, sig: bytes) -> bool:
    if len(pk) != 66 or len(sig) != 132:
        return False
    pt_p = decode_packed66(pk)
    pt_r = decode_packed66(sig[:66])
    s = int.from_bytes(sig[66:], "big")
    if pt_p is None or pt_r is None or s >= N:
        return False
    e = challenge(sig[:66], pk, msg)
    return pt_mul(G, s) == pt_add(pt_r, pt_mul(pt_p, e))


def batch_verify(triples, weights) -> bool:
    assert len(triples) == len(weights) and len(triples) >= 1
    assert weights[0] == 1
    for a in weights:
        assert 1 <= a < N
    lhs_s = 0
    rhs = None
    for (pk, msg, sig), a in zip(triples, weights):
        if len(pk) != 66 or len(sig) != 132:
            return False
        pt_p = decode_packed66(pk)
        pt_r = decode_packed66(sig[:66])
        s = int.from_bytes(sig[66:], "big")
        if pt_p is None or pt_r is None or s >= N:
            return False
        e = challenge(sig[:66], pk, msg)
        lhs_s = (lhs_s + a * s) % N
        rhs = pt_add(rhs, pt_mul(pt_r, a))
        rhs = pt_add(rhs, pt_mul(pt_p, (a * e) % N))
    return pt_mul(G, lhs_s) == rhs


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -I verify_batch_vectors.py <test-vectors.csv> <p521_schnorr_vectors.json>")
    csv_path, json_path = sys.argv[1], sys.argv[2]

    # Sanity-check generator and order
    assert (G[1] * G[1] - (pow(G[0], 3, P) - 3 * G[0] + B)) % P == 0
    assert pt_mul(G, N) is None

    with open(csv_path, newline="") as f:
        rows = list(csv.reader(f))
    header, data = rows[0], rows[1:]
    assert len(header) == 8 and len(data) == 23
    parsed = []
    for r in data:
        idx = int(r[0])
        pk, msg, sig = bytes.fromhex(r[2]), bytes.fromhex(r[4]), bytes.fromhex(r[5])
        exp = r[6] == "TRUE"
        assert single_verify(pk, msg, sig) == exp, f"CSV row {idx} mismatch"
        parsed.append((idx, pk, msg, sig, exp))
    assert sum(1 for x in parsed if x[4]) == 5
    assert sum(1 for x in parsed if not x[4]) == 18
    print("CSV: 23/23 single-signature rows verified (5 TRUE, 18 FALSE).")

    with open(json_path) as f:
        jrows = json.load(f)
    assert len(jrows) == 19
    for i, j in enumerate(jrows):
        _, pk, msg, sig, exp = parsed[i]
        assert bytes.fromhex(j["pubkey"]) == pk
        assert bytes.fromhex(j["msg"]) == msg
        assert bytes.fromhex(j["sig"]) == sig
        assert j["valid"] == exp
    print("JSON: 19/19 single-signature rows match CSV rows 0..18 decoded bytes.")

    valid5 = [(pk, msg, sig) for _, pk, msg, sig, _ in parsed[:5]]
    row5 = (parsed[5][1], parsed[5][2], parsed[5][3])
    row22 = (parsed[22][1], parsed[22][2], parsed[22][3])

    # Case 1: valid u=5 batch
    assert batch_verify(valid5, [1, 2, 3, 5, 7]) is True
    # Case 2: u=1 valid and invalid
    assert batch_verify([valid5[0]], [1]) is True
    assert batch_verify([row5], [1]) is False
    # Case 3: single invalid at position 1 (index 0, a_1=1)
    assert batch_verify([row5, valid5[0]], [1, 1]) is False
    assert batch_verify([row5, valid5[0]], [1, 0x123456789ABCDEF]) is False
    assert batch_verify([row5, valid5[0]], [1, N - 1]) is False
    # Case 4: unweighted-cancelling invalid pair (D_1 = +G, D_2 = -G)
    pk0, msg0, sig0 = valid5[0]
    pk1, msg1, sig1 = valid5[1]
    s0_plus = (int.from_bytes(sig0[66:], "big") + 1) % N
    s1_minus = (int.from_bytes(sig1[66:], "big") - 1) % N
    bad0 = (pk0, msg0, sig0[:66] + s0_plus.to_bytes(66, "big"))
    bad1 = (pk1, msg1, sig1[:66] + s1_minus.to_bytes(66, "big"))
    assert single_verify(*bad0) is False and single_verify(*bad1) is False
    assert batch_verify([bad0, bad1], [1, 1]) is True
    assert batch_verify([bad0, bad1], [1, 2]) is False
    assert batch_verify([bad0, bad1], [1, N - 1]) is False
    # Case 5: duplicate triples
    assert batch_verify([valid5[0], valid5[0]], [1, 2]) is True
    assert batch_verify([valid5[0], valid5[0]], [1, N - 1]) is True
    assert batch_verify([bad0, bad0], [1, 2]) is False
    assert batch_verify([bad0, bad0], [1, N - 1]) is True
    # Case 6: s_i = 0 (CSV row 22) inside a batch
    assert int.from_bytes(row22[2][66:], "big") == 0
    assert batch_verify([valid5[0], row22], [1, 2]) is False
    assert batch_verify([row22, valid5[0]], [1, 2]) is False
    print("Batch cases 1..6: all assertions passed.")


if __name__ == "__main__":
    main()
