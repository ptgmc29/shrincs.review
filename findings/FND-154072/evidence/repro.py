#!/usr/bin/env python3
"""Clean-room probe for FND-154072 (TASK-927083) against pinned bitcoin-dev P-521 vectors.

Usage:
  python3 repro.py /path/to/p521_schnorr_vectors.json
"""
import hashlib
import json
import pathlib
import sys

EXPECTED_VEC_SHA1 = "b7e2538f9e42af02f2ecfc4106abf69eb37e7239"
P = (1 << 521) - 1
B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
GX = 0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
GY = 0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
ORDER = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
G = (GX, GY)


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def tagged_hash(tag: str, data: bytes) -> bytes:
    th = hashlib.sha512(tag.encode()).digest()
    return hashlib.sha512(th + th + data).digest()


def point_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0]:
        if (a[1] + b[1]) % P == 0:
            return None
        lam = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, P) % P
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (lam * lam - a[0] - b[0]) % P
    return (x, (lam * (a[0] - x) - a[1]) % P)


def point_mul(k, a):
    r = None
    for i in reversed(range(k.bit_length())):
        r = point_add(r, r)
        if (k >> i) & 1:
            r = point_add(r, a)
    return r


def lift_x(x: int):
    if x >= P:
        return None
    c = (pow(x, 3, P) - 3 * x + B) % P
    y = pow(c, (P + 1) // 4, P)
    if (y * y) % P != c:
        return None
    return (x, y if y % 2 == 0 else P - y)


def verify(pubkey: bytes, sig: bytes, msg: bytes, drop_inf_check: bool = False) -> bool:
    if len(pubkey) != 66 or len(sig) != 132:
        return False
    pt = lift_x(int.from_bytes(pubkey, "big"))
    if pt is None:
        return False
    r = int.from_bytes(sig[:66], "big")
    s = int.from_bytes(sig[66:], "big")
    if r >= P or s >= ORDER:
        return False
    e = int.from_bytes(tagged_hash("P521Schnorr/challenge", sig[:66] + pubkey + msg), "big")
    R = point_add(point_mul(s, G), point_mul(ORDER - e, pt))
    if R is None:
        if not drop_inf_check:
            return False
        rx, ry = 0, 0
    else:
        rx, ry = R
    return (ry % 2 == 0) and (rx == r)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 repro.py /path/to/p521_schnorr_vectors.json")
    vp = pathlib.Path(sys.argv[1])
    assert git_blob_sha1(vp) == EXPECTED_VEC_SHA1
    vecs = json.loads(vp.read_text(encoding="utf-8"))
    assert len(vecs) == 64
    assert int(vecs[63]["sig"][:132], 16) != 0

    for i, v in enumerate(vecs):
        pk_b, msg_b, sig_b = bytes.fromhex(v["pubkey"]), bytes.fromhex(v["msg"]), bytes.fromhex(v["sig"])
        assert verify(pk_b, sig_b, msg_b, drop_inf_check=False) == v["valid"], f"honest row {i}"
        assert verify(pk_b, sig_b, msg_b, drop_inf_check=True) == v["valid"], f"mutant row {i}"
    print("CONFIRMED: mutant verifier (omitting R.infinity check, default (0,0)) passes 64/64 shipped vectors")

    pk = GX.to_bytes(66, "big")
    msg = bytes.fromhex("400f1a3633b4e5aa26771a2459347980b497150858f2b7ea67e4f44f231ed713")
    r_bytes = bytes(66)
    e = int.from_bytes(tagged_hash("P521Schnorr/challenge", r_bytes + pk + msg), "big")
    s = e % ORDER
    sig = r_bytes + s.to_bytes(66, "big")
    assert verify(pk, sig, msg, drop_inf_check=False) is False
    assert verify(pk, sig, msg, drop_inf_check=True) is True
    print("CONFIRMED: r=0 infinity witness rejected by honest verifier (False), ACCEPTED by mutant (True)")


if __name__ == "__main__":
    main()
