"""Clean-room verifier for P2MR hash-type-0 vectors in p2mr_script_vectors.json.

Usage:
    python3 -I findings/FND-141663/evidence/verify_hashtype0.py <path/to/p2mr_script_vectors.json>

Uses only Python standard library modules (hashlib, json, struct, sys).
"""
import hashlib
import json
import struct
import sys

SECP_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
SECP_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
SECP_G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)

P521_P = (1 << 521) - 1
P521_B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
P521_N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
P521_G = (
    0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66,
    0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650,
)


def ec_add(p1, p2, a, p):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % p == 0:
            return None
        lam = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (lam * lam - x1 - x2) % p
    return (x3, (lam * (x1 - x3) - y1) % p)


def ec_mul(k, pt, a, p):
    r = None
    addend = pt
    while k:
        if k & 1:
            r = ec_add(r, addend, a, p)
        addend = ec_add(addend, addend, a, p)
        k >>= 1
    return r


def tagged256(tag, data):
    th = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(th + th + data).digest()


def tagged512(tag, data):
    th = hashlib.sha512(tag.encode()).digest()
    return hashlib.sha512(th + th + data).digest()


def verify_bip340(pk, sig, msg):
    x = int.from_bytes(pk, "big")
    if x >= SECP_P:
        return False
    c = (pow(x, 3, SECP_P) + 7) % SECP_P
    y = pow(c, (SECP_P + 1) // 4, SECP_P)
    if (y * y) % SECP_P != c:
        return False
    P = (x, y if y % 2 == 0 else SECP_P - y)
    r = int.from_bytes(sig[:32], "big")
    s = int.from_bytes(sig[32:], "big")
    if r >= SECP_P or s >= SECP_N:
        return False
    e = int.from_bytes(tagged256("BIP0340/challenge", sig[:32] + pk + msg), "big") % SECP_N
    R = ec_add(ec_mul(s, SECP_G, 0, SECP_P), ec_mul((SECP_N - e) % SECP_N, P, 0, SECP_P), 0, SECP_P)
    return R is not None and R[1] % 2 == 0 and R[0] == r


def verify_p521(pk, sig, msg):
    x = int.from_bytes(pk, "big")
    if x >= P521_P:
        return False
    c = (pow(x, 3, P521_P) - 3 * x + P521_B) % P521_P
    y = pow(c, (P521_P + 1) // 4, P521_P)
    if (y * y) % P521_P != c:
        return False
    P = (x, y if y % 2 == 0 else P521_P - y)
    r = int.from_bytes(sig[:66], "big")
    s = int.from_bytes(sig[66:], "big")
    if r >= P521_P or s >= P521_N:
        return False
    e = int.from_bytes(tagged512("P521Schnorr/challenge", sig[:66] + pk + msg), "big")
    R = ec_add(ec_mul(s, P521_G, -3, P521_P), ec_mul((P521_N - e) % P521_N, P, -3, P521_P), -3, P521_P)
    return R is not None and R[1] % 2 == 0 and R[0] == r


def verify_shrincs_stateful(pk, sig, msg, ctx=b""):
    assert len(pk) == 48
    pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:48]
    leaf_height = sig[0]
    assert leaf_height < 255
    leaf_depth = 255 - leaf_height
    idx_size = (min(leaf_depth, 64) + 7) // 8
    R = sig[1:17]
    leaf_index = int.from_bytes(sig[17:17 + idx_size], "big")
    fxmss_sig = sig[17 + idx_size:]
    assert len(fxmss_sig) == 2 + 32 * 16 + leaf_depth * 16

    leaf_bytes = bytes([leaf_height]) + struct.pack(">Q", leaf_index)
    ctx_prefix = bytes([0, len(ctx)]) + ctx
    inner = hashlib.sha256(R + pk_seed + sf_root + leaf_bytes + ctx_prefix + sl_root + msg).digest()
    msg_digest = hashlib.sha256(R + pk_seed + inner + leaf_bytes).digest()

    seeded = pk_seed + b"\x00" * 48
    counter = struct.unpack_from(">H", fxmss_sig, 0)[0]
    adrs_grind = bytes([leaf_height]) + struct.pack(">Q", leaf_index) + bytes([22])
    hashed = hashlib.sha256(seeded + adrs_grind + msg_digest + b"\x00" * 8 + struct.pack(">H", counter)).digest()[:16]
    nibbles = []
    for byte in hashed:
        nibbles.append(byte >> 4)
        nibbles.append(byte & 0x0F)
    if sum(nibbles) != 240:
        return False

    wots_pk = bytearray()
    for i in range(32):
        node = fxmss_sig[2 + i * 16:2 + (i + 1) * 16]
        for j in range(nibbles[i], 15):
            adrs = bytes([leaf_height]) + struct.pack(">Q", leaf_index) + bytes([16]) + struct.pack(">III", 0, i, j)
            node = hashlib.sha256(seeded + adrs + node).digest()[:16]
        wots_pk += node

    adrs_pk = bytes([leaf_height]) + struct.pack(">Q", leaf_index) + bytes([17]) + struct.pack(">III", 0, 0, 0)
    node = hashlib.sha256(seeded + adrs_pk + bytes(wots_pk)).digest()[:16]
    auth = fxmss_sig[2 + 32 * 16:]
    for level in range(leaf_depth):
        anc = (leaf_index >> level) if level < 64 else 0
        sib = auth[level * 16:(level + 1) * 16]
        adrs_tree = bytes([leaf_height + level + 1]) + struct.pack(">Q", anc >> 1) + bytes([18]) + struct.pack(">III", 0, 0, 0)
        pair = (sib + node) if (anc & 1) else (node + sib)
        node = hashlib.sha256(seeded + adrs_tree + pair).digest()[:16]
    return node == sf_root


def read_varint(b, pos):
    v = b[pos]
    pos += 1
    if v < 0xFD:
        return v, pos
    if v == 0xFD:
        return struct.unpack_from("<H", b, pos)[0], pos + 2
    if v == 0xFE:
        return struct.unpack_from("<I", b, pos)[0], pos + 4
    return struct.unpack_from("<Q", b, pos)[0], pos + 8


def ser_compact(n):
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


def parse_tx(tx_hex):
    b = bytes.fromhex(tx_hex)
    ver = struct.unpack_from("<I", b, 0)[0]
    assert b[4:6] == b"\x00\x01"
    pos = 6
    nin, pos = read_varint(b, pos)
    vins = []
    for _ in range(nin):
        prevout = b[pos:pos + 36]
        pos += 36
        sl, pos = read_varint(b, pos)
        pos += sl
        seq = b[pos:pos + 4]
        pos += 4
        vins.append((prevout, seq))
    nout, pos = read_varint(b, pos)
    vouts_raw = b""
    for _ in range(nout):
        start = pos
        pos += 8
        sl, pos = read_varint(b, pos)
        pos += sl
        vouts_raw += b[start:pos]
    wits = []
    for _ in range(nin):
        nitems, pos = read_varint(b, pos)
        items = []
        for _ in range(nitems):
            l, pos = read_varint(b, pos)
            items.append(b[pos:pos + l])
            pos += l
        wits.append(items)
    locktime = struct.unpack_from("<I", b, pos)[0]
    return ver, vins, vouts_raw, wits, locktime


def tap_sighash(tx_hex, prevout_hex, hash_type, key_version):
    ver, vins, vouts_raw, wits, locktime = parse_tx(tx_hex)
    pb = bytes.fromhex(prevout_hex)
    amt = pb[:8]
    spk_with_len = pb[8:]
    w = wits[0]
    ctrl = w[-1]
    script = w[-2]
    lv = ctrl[0] & 0xFE
    leaf_hash = tagged256("TapLeaf", bytes([lv]) + ser_compact(len(script)) + script)

    msg = bytearray()
    msg += b"\x00"
    msg += bytes([hash_type])
    msg += struct.pack("<II", ver, locktime)
    msg += hashlib.sha256(b"".join(p for p, _ in vins)).digest()
    msg += hashlib.sha256(amt).digest()
    msg += hashlib.sha256(spk_with_len).digest()
    msg += hashlib.sha256(b"".join(s for _, s in vins)).digest()
    msg += hashlib.sha256(vouts_raw).digest()
    msg += bytes([0x02])
    msg += struct.pack("<I", 0)
    msg += leaf_hash
    msg += bytes([key_version])
    msg += struct.pack("<I", 0xFFFFFFFF)
    return tagged256("TapSighash", bytes(msg)), w[0], script, ctrl


def extract_pk(scr):
    op = scr[0]
    if 1 <= op <= 75:
        return scr[1:1 + op]
    if op == 0x4C:
        return scr[2:2 + scr[1]]
    raise ValueError(op)


def main():
    vecs_path = sys.argv[1] if len(sys.argv) > 1 else "src/test/data/p2mr_script_vectors.json"
    with open(vecs_path, encoding="utf-8") as f:
        vecs = json.load(f)

    pqc_tail_00 = []
    for i, v in enumerate(vecs):
        _, _, _, wits, _ = parse_tx(v["tx"])
        w = wits[0]
        has_annex = len(w) >= 3 and len(w[-1]) > 0 and w[-1][0] == 0x50
        st = w[:-1] if has_annex else w
        ctrl = st[-1]
        if len(ctrl) >= 1 and (ctrl[0] & 0xFE) == 0xC2:
            for item_idx, item in enumerate(st[:-2]):
                if len(item) > 0 and item[-1] == 0x00:
                    pqc_tail_00.append((i, item_idx, len(item), v["comment"], v["error"]))
    print(f"All 0xc2 stack items ending in 0x00 across {len(vecs)} rows:")
    for row in pqc_tail_00:
        print(" ", row)

    targets = [
        (14, 0x01, "0xc2-0x01"),
        (35, 0x03, "0xc2-0x03"),
        (60, 0x07, "0xc2-0x07"),
        (99, 0x00, "0xc4-66"),
        (118, 0x06, "0xc4-98"),
    ]
    for idx, kv, kind in targets:
        v = vecs[idx]
        sh00, sig, scr, _ = tap_sighash(v["tx"], v["prevout"], 0x00, kv)
        sh01, _, _, _ = tap_sighash(v["tx"], v["prevout"], 0x01, kv)
        pk = extract_pk(scr)
        body = sig[:-1]
        print(f"\nRow {idx} ({kind}): {v['comment']!r} (sig_len={len(sig)}, tail=0x{sig[-1]:02x})")
        print(f"  sh(0x00)={sh00.hex()}")
        print(f"  sh(0x01)={sh01.hex()}")
        if kind == "0xc2-0x01":
            sh_pk = pk[1:49]
            ok00 = verify_shrincs_stateful(sh_pk, body, sh00)
            ok01 = verify_shrincs_stateful(sh_pk, body, sh01)
            print(f"  SHRINCS(sh00)={ok00}, SHRINCS(sh01)={ok01}")
            assert not ok00 and ok01
        elif kind == "0xc2-0x03":
            sh_pk, p521_pk = pk[1:49], pk[49:115]
            p521_sig, sh_sig = body[:132], body[132:]
            p00 = verify_p521(p521_pk, p521_sig, sh00)
            p01 = verify_p521(p521_pk, p521_sig, sh01)
            s00 = verify_shrincs_stateful(sh_pk, sh_sig, sh00 + p521_sig)
            s01 = verify_shrincs_stateful(sh_pk, sh_sig, sh01 + p521_sig)
            print(f"  P521(sh00)={p00}, P521(sh01)={p01}; SHRINCS(sh00||p521)={s00}, SHRINCS(sh01||p521)={s01}")
            assert not p00 and p01 and not s00 and s01
        elif kind == "0xc2-0x07":
            sh_pk, p521_pk, secp_pk = pk[1:49], pk[49:115], pk[115:147]
            secp_sig, p521_sig, sh_sig = body[:64], body[64:196], body[196:]
            k00 = verify_bip340(secp_pk, secp_sig, sh00)
            k01 = verify_bip340(secp_pk, secp_sig, sh01)
            p00 = verify_p521(p521_pk, p521_sig, sh00 + secp_sig)
            p01 = verify_p521(p521_pk, p521_sig, sh01 + secp_sig)
            s00 = verify_shrincs_stateful(sh_pk, sh_sig, sh00 + secp_sig + p521_sig)
            s01 = verify_shrincs_stateful(sh_pk, sh_sig, sh01 + secp_sig + p521_sig)
            print(f"  BIP340(sh00)={k00}, BIP340(sh01)={k01}; P521(sh00||k)={p00}, P521(sh01||k)={p01}; SHRINCS(sh00||k||p)={s00}, SHRINCS(sh01||k||p)={s01}")
            assert not k00 and k01 and not p00 and p01 and not s00 and s01
        elif kind == "0xc4-66":
            p00 = verify_p521(pk, body, sh00)
            p01 = verify_p521(pk, body, sh01)
            print(f"  P521(sh00)={p00}, P521(sh01)={p01}")
            assert p00 and not p01
        elif kind == "0xc4-98":
            p521_pk, secp_pk = pk[:66], pk[66:98]
            secp_sig, p521_sig = body[:64], body[64:196]
            k00 = verify_bip340(secp_pk, secp_sig, sh00)
            k01 = verify_bip340(secp_pk, secp_sig, sh01)
            p00 = verify_p521(p521_pk, p521_sig, sh00 + secp_sig)
            p01 = verify_p521(p521_pk, p521_sig, sh01 + secp_sig)
            print(f"  BIP340(sh00)={k00}, BIP340(sh01)={k01}; P521(sh00||k)={p00}, P521(sh01||k)={p01}")
            assert k00 and not k01 and p00 and not p01

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
