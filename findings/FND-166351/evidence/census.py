#!/usr/bin/env python3
"""Census of first-difference byte positions of the P-521 scalar s against CURVE_N.

Reads a checkout of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a
(the PIN-R4-net-node tree) and prints, for every shipped test value that reaches the
s < n compare of p521::VerifySchnorr (src/crypto/p521.cpp line 468), the index of its
first differing byte against the 66-byte group order and the direction of the difference.

Usage: python3 census.py <bitcoin-dev-root>

Standard library only. The pinned byte strings are read from the tree; nothing is built
or executed except the test-only Python module test/functional/test_framework/crypto/p521.py,
which is imported to reproduce the four keys of its TestFrameworkP521.test_sign_verify.
"""
import importlib.util
import json
import os
import sys
from collections import Counter

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
P = (1 << 521) - 1


def read(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return f.read()


def order_bytes():
    """The 66 bytes of CURVE_N as written in src/crypto/p521.cpp lines 109-112."""
    src = read("src/crypto/p521.cpp").decode()
    i = src.index("CURVE_N{ParseHex(")
    j = src.index(")};", i)
    # collect the quoted hex runs between the opening paren and the closing brace
    seg = src[i:j]
    quoted = []
    k = 0
    while True:
        a = seg.find('"', k)
        if a < 0:
            break
        b = seg.find('"', a + 1)
        quoted.append(seg[a + 1:b])
        k = b + 1
    hx = "".join(quoted)
    assert len(hx) == 132, len(hx)
    return bytes.fromhex(hx)


NB = order_bytes()
N = int.from_bytes(NB, "big")


def fd(s):
    """(first differing byte index, '<' or '>' or '=') of 66-byte s against the order."""
    for i in range(66):
        if s[i] != NB[i]:
            return (i, "<" if s[i] < NB[i] else ">")
    return (66, "=")


def fe_ok(b):
    """src/crypto/p521.cpp FeFromBytes: 66 bytes and value below p = 2^521 - 1."""
    return len(b) == 66 and int.from_bytes(b, "big") < P


def lift_x(x):
    """p521.cpp LiftX: x below p and x^3 - 3x + b a quadratic residue."""
    if x >= P:
        return None
    b = int(
        "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1"
        "09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00", 16)
    rhs = (x * x % P * x - 3 * x + b) % P
    y = pow(rhs, (P + 1) // 4, P)
    return y if y * y % P == rhs else None


def q_p521():
    path = os.path.join(ROOT, "test/functional/test_framework/crypto/p521.py")
    spec = importlib.util.spec_from_file_location("pinned_p521", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.ORDER == N
    return mod


def census_vectors():
    vec = json.loads(read("src/test/data/p521_schnorr_vectors.json"))
    reach = Counter()
    prereject = Counter()
    for r in vec:
        sig = bytes.fromhex(r["sig"])
        pk = bytes.fromhex(r["pubkey"])
        if len(sig) != 132 or len(pk) != 66:
            prereject["size"] += 1
            continue
        if lift_x(int.from_bytes(pk, "big")) is None:
            prereject["pubkey"] += 1
            continue
        if not fe_ok(sig[:66]):
            prereject["r"] += 1
            continue
        reach[fd(sig[66:])] += 1
    return len(vec), reach, prereject


def census_bitflips():
    vec = json.loads(read("src/test/data/p521_schnorr_vectors.json"))
    valid = [(i, bytes.fromhex(r["sig"])) for i, r in enumerate(vec) if r["valid"]]
    dist = Counter()
    sflip = Counter()
    rreject = 0
    for idx, sig in valid:
        for pos in range(132):
            bad = bytearray(sig)
            bad[pos] ^= 1 << (pos % 8)
            if int.from_bytes(bad[:66], "big") >= P:
                rreject += 1
                continue
            rel = fd(bytes(bad[66:]))
            dist[rel] += 1
            if pos >= 66:
                sflip[rel] += 1
    return len(valid), dist, sflip, rreject


def census_python_unittest():
    m = q_p521()
    import hashlib

    dist = Counter()
    calls = 0
    for i in range(4):
        seckey, pubkey = m.generate_key(bytes([i]))
        msg = hashlib.sha256(bytes([i])).digest()
        sig = m.sign_schnorr(seckey, msg)
        samples = [sig, sig,
                   m.sign_schnorr(seckey, msg, flip_p=True),
                   m.sign_schnorr(seckey, msg, flip_r=True)]
        for pos in (0, 65, 66, 131):
            bad = bytearray(sig)
            bad[pos] ^= 1
            samples.append(bytes(bad))
        for smp in samples:
            dist[fd(smp[66:])] += 1
            calls += 1
    return calls, dist


def census_hybrid_vectors():
    doc = json.loads(read("src/test/data/p2mr_hybrid_secp256k1_vectors.json"))
    dist = Counter()
    for v in doc["vectors"]:
        sig = bytes.fromhex(v["p521_sig"])
        dist[fd(sig[66:132])] += 1
    return len(doc["vectors"]), dist


def rv(b, i):
    x = b[i]
    if x < 0xFD:
        return x, i + 1
    if x == 0xFD:
        return int.from_bytes(b[i + 1:i + 3], "little"), i + 3
    if x == 0xFE:
        return int.from_bytes(b[i + 1:i + 5], "little"), i + 5
    return int.from_bytes(b[i + 1:i + 9], "little"), i + 9


def parse_tx(hexs):
    b = bytes.fromhex(hexs)
    i = 4
    segwit = b[i] == 0 and b[i + 1] == 1
    if segwit:
        i += 2
    nin, i = rv(b, i)
    for _ in range(nin):
        i += 36
        sl, i = rv(b, i)
        i += sl + 4
    nout, i = rv(b, i)
    for _ in range(nout):
        i += 8
        sl, i = rv(b, i)
        i += sl
    wits = []
    if segwit:
        for _ in range(nin):
            cnt, i = rv(b, i)
            st = []
            for _ in range(cnt):
                l, i = rv(b, i)
                st.append(b[i:i + l])
                i += l
            wits.append(st)
    return wits


def pushes(sc):
    i = 0
    out = []
    while i < len(sc):
        op = sc[i]
        i += 1
        if 1 <= op <= 75:
            out.append(sc[i:i + op])
            i += op
        elif op == 0x4C:
            l = sc[i]
            i += 1
            out.append(sc[i:i + l])
            i += l
        elif op == 0x4D:
            l = int.from_bytes(sc[i:i + 2], "little")
            i += 2
            out.append(sc[i:i + l])
            i += l
        elif op == 0x4E:
            l = int.from_bytes(sc[i:i + 4], "little")
            i += 4
            out.append(sc[i:i + l])
            i += l
    return out


def keykind(p):
    if len(p) == 66 and p[0] <= 1:
        return "ecc521"
    if len(p) == 98:
        return "ecchybrid"
    if len(p) == 147 and p[0] == 0x07:
        return "pqc07"
    if len(p) == 115 and p[0] == 0x03:
        return "pqc03"
    if len(p) == 49 and p[0] == 0x01:
        return "shrincs"
    return None


def shrincs_size_ok(sz):
    # src/crypto/shrincs.h: STATELESS_SIGNATURE_SIZE 5777, stateful 548..4619
    return sz == 5777 or 548 <= sz <= 4619


def p521_part(kind, x):
    """The 66-byte s the node reads for this key kind, or None if a gate fails first."""
    if kind == "ecc521":
        if len(x) in (132, 133) and not (len(x) == 133 and x[-1] == 0):
            return x[66:132]
    elif kind == "ecchybrid":
        if len(x) in (196, 197) and not (len(x) == 197 and x[-1] == 0):
            return x[130:196]
    elif kind == "pqc03":
        if len(x) >= 133 and x[-1] != 0:
            body = len(x) - 1
            if body >= 132 and shrincs_size_ok(body - 132):
                return x[66:132]
    elif kind == "pqc07":
        if len(x) >= 197 and x[-1] != 0:
            body = len(x) - 1
            if body >= 196 and shrincs_size_ok(body - 196):
                return x[130:196]
    return None


def census_script_vectors():
    vec = json.loads(read("src/test/data/p2mr_script_vectors.json"))
    dist = Counter()
    fields = 0
    for v in vec:
        err = v.get("error")
        for st in parse_tx(v["tx"]):
            ci = None
            for k, x in enumerate(st):
                if len(x) >= 33 and x[0] in (0xC3, 0xC5):
                    ci = k
                    break
            if ci is None:
                continue
            ks = [keykind(p) for p in pushes(st[ci - 1])]
            ks = [k for k in ks if k]
            sigs = st[:ci - 1]
            if not any(k in ("ecc521", "ecchybrid", "pqc03", "pqc07") for k in ks):
                continue
            if len(sigs) != len(ks):
                continue
            for j, kind in enumerate(ks):
                x = sigs[len(ks) - 1 - j]
                s = p521_part(kind, x)
                if s is None:
                    continue
                if err == "Invalid secp256k1 Schnorr signature of a P2MR hybrid key" and kind in ("ecchybrid", "pqc07"):
                    continue
                dist[fd(s)] += 1
                fields += 1
    return len(vec), fields, dist


def show(name, dist, total=None):
    tot = total if total is not None else sum(dist.values())
    print(f"{name}: {tot} values")
    for k in sorted(dist, key=str):
        print(f"    first-diff byte {k[0]:>2} {k[1]}  {dist[k]}")


if __name__ == "__main__":
    print("order n:", NB.hex())
    print("order bytes: [0]=0x%02x, 32 x 0xff at 1..32, bytes 33..65 all 0x01..0xfe" % NB[0])
    print("non-final bytes strictly between 0x00 and 0xff:",
          [i for i in range(65) if 0 < NB[i] < 0xFF])
    n, reach, prerej = census_vectors()
    print(f"\np521_schnorr_vectors.json: {n} rows, {sum(reach.values())} reach line 468, "
          f"pre-rejected before it: {dict(prerej)}")
    show("vector rows reaching the compare", reach)
    nv, dist, sflip, rrej = census_bitflips()
    print(f"\np521_tests.cpp bit loop: {nv} valid rows x 132 edits")
    show("all single-bit edits reaching the compare", dist)
    print("  r-half edits rejected before compare:", rrej)
    show("s-half edits only", sflip)
    calls, pyd = census_python_unittest()
    print(f"\np521.py TestFrameworkP521.test_sign_verify: {calls} verify_schnorr calls")
    show("their s values", pyd)
    nh, hyd = census_hybrid_vectors()
    print(f"\np2mr_hybrid_secp256k1_vectors.json: {nh} vectors (direct VerifySchnorr each)")
    show("their p521_sig s values", hyd)
    ns, fields, sd = census_script_vectors()
    print(f"\np2mr_script_vectors.json: {ns} vectors, {fields} P-521 scalar fields pass the size gates")
    show("their s values", sd)
