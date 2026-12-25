#!/usr/bin/env python3
"""Clean-room BIP 340 secp256k1 and NIST P-521 Schnorr verifier for
shrincsnet/bitcoin-dev src/test/data/p2mr_hybrid_secp256k1_vectors.json
at PIN-R4-net-node (d8b78453361927175ce9c3c4465bd9294659f26a).

Usage: python3 -I verify_row7_hybrid_vectors.py <path/to/p2mr_hybrid_secp256k1_vectors.json>
"""
import hashlib
import json
import sys

# secp256k1 (BIP 340)
P_SECP = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N_SECP = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G_SECP = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)

# NIST P-521 (secp521r1)
P_521 = (1 << 521) - 1
A_521 = P_521 - 3
B_521 = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
N_521 = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
G_521 = (
    0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66,
    0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650,
)


def lift_x(x_bytes, p, a, b):
    x = int.from_bytes(x_bytes, "big")
    if x >= p:
        return None
    y2 = (pow(x, 3, p) + a * x + b) % p
    y = pow(y2, (p + 1) >> 2, p)
    if (y * y) % p != y2:
        return None
    return (x, p - y if (y & 1) else y)


def point_add(p1, p2, p, a):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % p == 0:
            return None
        lam = ((3 * x1 * x1 + a) * pow(2 * y1, -1, p)) % p
    else:
        lam = ((y2 - y1) * pow(x2 - x1, -1, p)) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)


def point_mul(k, pt, p, a):
    res = None
    addend = pt
    while k > 0:
        if k & 1:
            res = point_add(res, addend, p, a)
        addend = point_add(addend, addend, p, a)
        k >>= 1
    return res


def tagged_hash(algo, tag, data):
    th = algo(tag.encode()).digest()
    return algo(th + th + data).digest()


def verify_bip340(msg32, sig64, pk32):
    pt = lift_x(pk32, P_SECP, 0, 7)
    if pt is None or len(sig64) != 64 or len(msg32) != 32:
        return False, "bad_input"
    r = int.from_bytes(sig64[:32], "big")
    s = int.from_bytes(sig64[32:], "big")
    if r >= P_SECP or s >= N_SECP:
        return False, "range"
    e = int.from_bytes(tagged_hash(hashlib.sha256, "BIP0340/challenge", sig64[:32] + pk32 + msg32), "big") % N_SECP
    R = point_add(point_mul(s, G_SECP, P_SECP, 0), point_mul((N_SECP - e) % N_SECP, pt, P_SECP, 0), P_SECP, 0)
    if R is None:
        return False, "infinity"
    if R[1] & 1:
        return False, "odd_y"
    if R[0] != r:
        return False, "x_mismatch"
    return True, "ok"


def verify_p521(msg, sig132, pk66):
    pt = lift_x(pk66, P_521, A_521, B_521)
    if pt is None or len(sig132) != 132 or len(pk66) != 66:
        return False, "bad_input"
    r_bytes, s_bytes = sig132[:66], sig132[66:]
    r = int.from_bytes(r_bytes, "big")
    s = int.from_bytes(s_bytes, "big")
    if r >= P_521 or s >= N_521:
        return False, "range"
    e = int.from_bytes(tagged_hash(hashlib.sha512, "P521Schnorr/challenge", r_bytes + pk66 + msg), "big") % N_521
    R = point_add(point_mul(s, G_521, P_521, A_521), point_mul((N_521 - e) % N_521, pt, P_521, A_521), P_521, A_521)
    if R is None:
        return False, "infinity"
    if R[1] & 1:
        return False, "odd_y"
    if R[0] != r:
        return False, "x_mismatch"
    return True, "ok"


def main():
    path = sys.argv[1]
    data = json.load(open(path))
    secp_pk = bytes.fromhex(data["keys"]["secp256k1_pubkey"])
    p521_pk = bytes.fromhex(data["keys"]["p521_pubkey"])
    for idx, v in enumerate(data["vectors"]):
        sh = bytes.fromhex(v["sighash"])
        sm = bytes.fromhex(v["secp256k1_msg"])
        ss = bytes.fromhex(v["secp256k1_sig"])
        pm = bytes.fromhex(v["p521_msg"])
        ps = bytes.fromhex(v["p521_sig"])
        s_rec = verify_bip340(sm, ss, secp_pk)
        s_con = verify_bip340(sh, ss, secp_pk)
        p_rec = verify_p521(pm, ps, p521_pk)
        p_con = verify_p521(sh + ss, ps, p521_pk)
        print(
            f"row={idx} leaf=0x{v['leaf_version']:02x} kv=0x{v['key_version']:02x} "
            f"bip340(rec)={s_rec[0]}({s_rec[1]}) bip340(con)={s_con[0]}({s_con[1]}) "
            f"p521(rec)={p_rec[0]}({p_rec[1]}) p521(con)={p_con[0]}({p_con[1]}) "
            f"err={v['error']!r}"
        )


if __name__ == "__main__":
    main()
