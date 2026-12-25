#!/usr/bin/env python3
"""Own clean-room driver for bip-p521-schnorr (spec bip-p521-schnorr.md L44-108).

Implements the scheme from the spec text only (constants retyped from the pinned
reference.py listing, validated against the pinned CSV's 23 rows below). No
contributor code is executed.
"""
import csv, hashlib, json, sys

P = 2**521 - 1
B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
GX = 0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
GY = 0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
SIZE = 66
G = (GX, GY)

def is_on_curve(p):
    if p is None: return True
    x, y = p
    return 0 <= x < P and 0 <= y < P and (y*y - (x*x*x - 3*x + B)) % P == 0

def point_add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2:
        if (y1 + y2) % P == 0: return None
        lam = (3*x1*x1 - 3) * pow(2*y1, P-2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P-2, P) % P
    x3 = (lam*lam - x1 - x2) % P
    return (x3, (lam*(x1 - x3) - y1) % P)

def point_mul(p, k):
    r = None
    for i in reversed(range(k.bit_length())):
        r = point_add(r, r)
        if (k >> i) & 1:
            r = point_add(r, p)
    return r

def bytes_from_int(x): return x.to_bytes(SIZE, "big")
def int_from_bytes(b): return int.from_bytes(b, "big")

def encode_point(p):
    assert p is not None
    x, y = p
    b = bytearray(bytes_from_int(x))
    if y & 1: b[0] |= 0x80
    return bytes(b)

def decode_point(b, parity_rule=None):
    """parity_rule: None = spec (bit 7). Else a function(b0, spec_parity) -> parity."""
    if len(b) != SIZE or b[0] & 0x7E: return None
    spec_parity = b[0] >> 7
    parity = spec_parity if parity_rule is None else parity_rule(b[0], spec_parity)
    x = int_from_bytes(bytes([b[0] & 1]) + b[1:])
    if x >= P: return None
    c = (x*x*x - 3*x + B) % P
    y = pow(c, 2**519, P)
    if y*y % P != c: return None
    if y & 1 != parity: y = P - y
    if y & 1 != parity: return None
    return (x, y)

def frame(data): return len(data).to_bytes(8, "big") + data

def expand(tag, size, *parts):
    t = frame(b"libp521/v4") + frame(b"SHAKE256") + frame(tag.encode()) + size.to_bytes(8, "big")
    for part in parts: t += frame(part)
    return hashlib.shake_256(t).digest(size)

def hash_to_scalar(tag, *parts): return int_from_bytes(expand(tag, SIZE, *parts)) % N
def challenge(r, pk, msg): return hash_to_scalar("schnorr/challenge", r, pk, msg)

def pubkey_gen(sk):
    d = int_from_bytes(sk)
    if len(sk) != SIZE or not 1 <= d < N: raise ValueError("bad sk")
    return encode_point(point_mul(G, d))

def sign(msg, sk, aux=bytes(32)):
    d = int_from_bytes(sk)
    pk = pubkey_gen(sk)
    mask = expand("schnorr/aux", SIZE, aux)
    masked = bytes(a ^ b for a, b in zip(bytes_from_int(d), mask))
    k = hash_to_scalar("schnorr/nonce", masked, pk, msg)
    if k == 0: raise RuntimeError("nonce zero")
    r = encode_point(point_mul(G, k))
    e = challenge(r, pk, msg)
    return r + bytes_from_int((k + e*d) % N)

def verify(msg, pk, sig, parity_rule=None, r_parity_rule=None):
    if len(pk) != SIZE or len(sig) != 2*SIZE: return False
    P_ = decode_point(pk, parity_rule)
    r = decode_point(sig[:SIZE], r_parity_rule if r_parity_rule is not None else parity_rule)
    s = int_from_bytes(sig[SIZE:])
    if P_ is None or r is None or s >= N: return False
    e = challenge(sig[:SIZE], pk, msg)
    return point_mul(G, s) == point_add(r, point_mul(P_, e))

def check_curve():
    assert is_on_curve(G) and point_mul(G, N) is None
    assert P % 4 == 3 and (P + 1) // 4 == 2**519

if __name__ == "__main__":
    out = {}
    check_curve()
    out["curve_checks"] = "G on curve; n*G = infinity; (P+1)/4 = 2^519"

    WD = "/home/seth/.hermes/profiles/shrincs-review/cache/scratch/hashstone-LSE-223907"
    rows = list(csv.DictReader(open(WD + "/test-vectors.csv")))
    # 1. validate the port against all 23 published rows
    mismatches = []
    for r in rows:
        pk = bytes.fromhex(r["public key"]); sig = bytes.fromhex(r["signature"])
        msg = bytes.fromhex(r["message"])
        got = verify(msg, pk, sig)
        want = r["verification result"] == "TRUE"
        if got != want: mismatches.append((r["index"], got, want))
    out["csv_validation"] = f"{len(rows)} rows checked, mismatches: {mismatches}"

    # 2. byte-0 census over pk and R (R = first 66 bytes of the signature)
    def b0(hexstr): return hexstr[:2]
    true_rows = [r for r in rows if r["verification result"] == "TRUE"]
    census = {}
    for role, col in (("pk", "public key"), ("R", "signature")):
        vals = [b0(r[col]) for r in true_rows]
        census[role] = {"true_rows_b0": vals, "present": sorted(set(vals)),
                        "missing": sorted({"00", "01", "80", "81"} - set(vals))}
    allrows_pk00 = [r["index"] for r in rows if b0(r["public key"]) == "00"]
    allrows_R80 = [r["index"] for r in rows if b0(r["signature"]) == "80"]
    census["pk_b0_00_rows_all"] = allrows_pk00
    census["R_b0_80_rows_all"] = allrows_R80
    census["pk_b0_00_rows_true"] = [r["index"] for r in true_rows if b0(r["public key"]) == "00"]
    census["R_b0_80_rows_true"] = [r["index"] for r in true_rows if b0(r["signature"]) == "80"]
    out["census"] = census

    # 3. search one (sk, aux, msg=b"") row with pk b0 = 0x00 AND R b0 = 0x80
    found = None
    tries = 0
    for d in range(1, 60):
        sk = bytes_from_int(d)
        pk = pubkey_gen(sk)
        if pk[0] != 0x00: continue
        for a in range(256):
            tries += 1
            aux = a.to_bytes(32, "big")
            sig = sign(b"", sk, aux)
            if sig[0] == 0x80:
                found = {"sk": sk.hex().upper(), "pk": pk.hex().upper(), "aux": aux.hex().upper(),
                         "msg": "", "sig": sig.hex().upper(),
                         "sk_int": d, "aux_int": a,
                         "pk_b0": hex(pk[0]), "R_b0": hex(sig[0])}
                break
        if found: break
    out["proposed_row"] = found
    out["search_tries"] = tries
    if found:
        ok = verify(b"", bytes.fromhex(found["pk"]), bytes.fromhex(found["sig"]))
        out["proposed_row_verifies"] = ok

    # 4. bug-class demos
    # Variant A: reads R's parity from the wrong bit (bit 0) only when x < 2^520.
    def ruleA(b0, spec_parity):
        return spec_parity if (b0 & 1) else (b0 & 1)
    varA_pub = []
    for r in rows:
        pk = bytes.fromhex(r["public key"]); sig = bytes.fromhex(r["signature"])
        msg = bytes.fromhex(r["message"])
        got = verify(msg, pk, sig, r_parity_rule=ruleA)
        want = r["verification result"] == "TRUE"
        varA_pub.append((r["index"], got, want))
    out["variantA_published_agreement"] = all(g == w for _, g, w in varA_pub)
    out["variantA_disagreements_on_published"] = [t for t in varA_pub if t[1] != t[2]]
    if found:
        gotA = verify(b"", bytes.fromhex(found["pk"]), bytes.fromhex(found["sig"]), parity_rule=ruleA)
        out["variantA_on_proposed_row"] = gotA  # False = valid signature rejected -> caught

    # Variant B: rejects any packed66 public key whose byte 0 is 0x00.
    def verifyB(msg, pk, sig):
        if len(pk) == SIZE and pk[0] == 0x00: return False
        return verify(msg, pk, sig)
    varB_pub = []
    for r in rows:
        pk = bytes.fromhex(r["public key"]); sig = bytes.fromhex(r["signature"])
        msg = bytes.fromhex(r["message"])
        got = verifyB(msg, pk, sig)
        want = r["verification result"] == "TRUE"
        varB_pub.append((r["index"], got, want))
    out["variantB_published_agreement"] = all(g == w for _, g, w in varB_pub)
    out["variantB_disagreements_on_published"] = [t for t in varB_pub if t[1] != t[2]]
    if found:
        out["variantB_on_proposed_row"] = verifyB(b"", bytes.fromhex(found["pk"]), bytes.fromhex(found["sig"]))

    json.dump(out, open(WD + "/driver_out.json", "w"), indent=1)
    for k, v in out.items():
        if k == "proposed_row" and v:
            v = dict(v); v["sig"] = v["sig"][:16] + "..."; v["pk"] = v["pk"][:16] + "..."; v["sk"] = v["sk"][:16] + "..."
        print(k, "=", json.dumps(v)[:400])
