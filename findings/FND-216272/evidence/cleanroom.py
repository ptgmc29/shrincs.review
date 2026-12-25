#!/usr/bin/env python3
"""Clean-room SHRINCS 0.2.0 verifier (standard library only), written for LSE-252652.

Reads verify.csv (path in argv[1]); checks every row; reports the stage at which each FALSE row is
rejected; runs a set of faulty variants of the stateful verifier against all rows; and perturbs the
verifier inputs (sf_root, sl_root, message, ctx, leaf index) of every valid stateful row.
"""
import csv, hashlib, sys
from collections import Counter, defaultdict

def sha(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    return h.digest()

def adrs(level, index, typ, w1=0, w2=0, w3=0):
    return (bytes([level]) + index.to_bytes(8, "big") + bytes([typ])
            + w1.to_bytes(4, "big") + w2.to_bytes(4, "big") + w3.to_bytes(4, "big"))

def th(seed, a, data):
    return sha(seed, bytes(48), a, data)[:16]

def nibbles(b):
    out = []
    for x in b:
        out += [x >> 4, x & 15]
    return out

# ---------------- stateless (SLH-DSA-SHA2 n=16, d=5, h'=9, a=13, k=10) ----------------
def sl_verify(pk, msg, ctx, sig):
    if len(sig) != 5777:
        return False, "length"
    seed, sl, sf = pk[:16], pk[16:32], pk[32:48]
    R = sig[1:17]
    inner = sha(R, seed, sl, bytes([0, len(ctx) % 256]), ctx, sf, msg)
    dg = sha(R, seed, inner, bytes(4))
    tree = int.from_bytes(dg[17:22], "big") % 2**36
    key = int.from_bytes(dg[22:24], "big") % 512
    x = int.from_bytes(dg[:17], "big")
    p, roots = 17, b""
    for i in range(10):
        leaf = i * 8192 + ((x >> (136 - 13 * (i + 1))) % 8192)
        node = th(seed, adrs(0, tree, 3, key, 0, leaf), sig[p:p + 16])
        for j in range(13):
            sib = sig[p + 16 + 16 * j: p + 32 + 16 * j]
            pair = sib + node if (leaf >> j) & 1 else node + sib
            node = th(seed, adrs(0, tree, 3, key, j + 1, leaf >> (j + 1)), pair)
        roots += node
        p += 224
    node = th(seed, adrs(0, tree, 4, key), roots)
    for layer in range(5):
        d = nibbles(node)
        cs = 480 - sum(d)
        d += [cs >> 8, (cs >> 4) & 15, cs & 15]
        ends = b""
        for i in range(35):
            v = sig[p + 16 * i: p + 16 * i + 16]
            for link in range(d[i], 15):
                v = th(seed, adrs(layer, tree, 0, key, i, link), v)
            ends += v
        node = th(seed, adrs(layer, tree, 1, key), ends)
        for j in range(9):
            sib = sig[p + 560 + 16 * j: p + 576 + 16 * j]
            pair = sib + node if (key >> j) & 1 else node + sib
            node = th(seed, adrs(layer, tree, 2, 0, j + 1, key >> (j + 1)), pair)
        key, tree, p = tree % 512, tree >> 9, p + 704
    return (node == sl), ("accept" if node == sl else "root")

# ---------------- stateful (WOTS+C leaf, FXMSS path) with optional faults ----------------
def sf_verify(pk, msg, ctx, sig, f=frozenset(), skip=None, keep=None):
    height = sig[0]
    depth = 255 - height
    width = (min(depth, 64) + 7) // 8
    if len(sig) != 17 + width + 2 + 512 + 16 * depth and "no_length" not in f:
        return False, "length"
    seed, sl, sf = pk[:16], pk[16:32], pk[32:48]
    R = sig[1:17]
    idx = int.from_bytes(sig[17:17 + width], "big")
    if depth < 64 and idx >= 2**depth:
        if "mask_index" in f:
            idx &= 2**depth - 1
        elif "no_range" not in f:
            return False, "range"
    if "trunc32" in f:
        idx &= 2**32 - 1
    p = 17 + width
    counter, chains, path = sig[p:p + 2], sig[p + 2:p + 514], sig[p + 514:]
    i_dig = 0 if "idx0_digest" in f else idx
    at = bytes([height]) + i_dig.to_bytes(8, "big")
    sf_d = bytes(16) if "sf0_digest" in f else (sl if "sl_for_sf_digest" in f else sf)
    sl_d = b"" if "no_sl_digest" in f else sl
    m = b"" if "no_msg" in f else (msg[:-1] if "drop_last_msg_byte" in f else msg)
    c = b"" if "no_ctx_bytes" in f else ctx
    head = bytes([0, len(ctx) % 256])
    inner = sha(R, seed, sf_d, at, head, c, sl_d, m)
    dg = sha(R, seed, inner) if "no_outer_at" in f else sha(R, seed, inner, at)
    i_g = 0 if "idx0_grind" in f else idx
    g = sha(seed, bytes(48), adrs(height, i_g, 22)[:10], dg, bytes(8), counter)[:16]
    d = nibbles(g)
    if sum(d) != 240 and "no_sum" not in f:
        return False, "sum"
    i_c = 0 if "idx0_chain" in f else idx
    ends = b""
    for i in range(32):
        v = chains[16 * i:16 * i + 16]
        for link in range(d[i], 15):
            v = th(seed, adrs(height, i_c, 16, 0, i, link), v)
        ends += v
    i_l = 0 if "idx0_leaf" in f else idx
    node = th(seed, adrs(height, i_l, 17), ends)
    i_dir = 0 if "idx0_dir" in f else idx
    i_pa = 0 if "idx0_path_adrs" in f else idx
    for j in range(depth):
        sib = path[16 * j:16 * j + 16]
        pair = sib + node if (i_dir >> j) & 1 else node + sib
        node = th(seed, adrs((height + j + 1) % 256, i_pa >> (j + 1), 18), pair)
    if "no_cmp" in f:
        return True, "accept"
    target = sl if "cmp_sl" in f else sf
    pos = range(16)
    if skip is not None:
        pos = [q for q in range(16) if q != skip]
    if keep is not None:
        pos = range(keep)
    ok = all(node[q] == target[q] for q in pos)
    return ok, ("accept" if ok else "root")

def verify(pk, msg, ctx, sig, f=frozenset(), skip=None, keep=None):
    if len(ctx) > 255:
        return False, "ctx"
    if len(pk) != 48:
        return False, "pklen"
    if len(sig) == 0:
        return False, "empty"
    if sig[0] == 255:
        return sl_verify(pk, msg, ctx, sig)
    return sf_verify(pk, msg, ctx, sig, f, skip, keep)

def main(path):
    rows = []
    with open(path, newline="") as fh:
        for n, r in enumerate(csv.DictReader(fh), start=2):
            rows.append((n, bytes.fromhex(r["pubkey"]), bytes.fromhex(r["message"]),
                         bytes.fromhex(r["ctx"]), bytes.fromhex(r["signature"]),
                         r["result"] == "TRUE", r["comment"]))
    # 1. calibration
    stages, agree = {}, 0
    for n, pk, msg, ctx, sig, exp, com in rows:
        got, st = verify(pk, msg, ctx, sig)
        agree += got == exp
        stages[n] = st
        if got != exp:
            print("MISMATCH", n, com)
    print(f"calibration: {agree}/{len(rows)} rows agree")
    sfrows = [r for r in rows if r[6].startswith("stateful")]
    print(f"stateful rows: {len(sfrows)} ({sum(r[5] for r in sfrows)} TRUE)")
    print("rejection stage of every FALSE row:")
    for n, pk, msg, ctx, sig, exp, com in rows:
        if not exp:
            print(f"  {n:3d} {stages[n]:6s} {com}")
    print("stage counts (FALSE rows):", dict(Counter(stages[r[0]] for r in rows if not r[5])))

    # 2. faulty stateful verifiers
    faults = [("no_cmp", {}), ("cmp_sl", {}), ("sf0_digest", {}), ("sl_for_sf_digest", {}),
              ("no_sl_digest", {}), ("no_msg", {}), ("drop_last_msg_byte", {}), ("no_ctx_bytes", {}),
              ("idx0_digest", {}), ("no_outer_at", {}), ("idx0_grind", {}), ("idx0_chain", {}),
              ("idx0_leaf", {}), ("idx0_dir", {}), ("idx0_path_adrs", {}), ("mask_index", {}),
              ("no_range", {}), ("trunc32", {}), ("no_sum", {})]
    faults += [(f"keep_first_{k}", {"keep": k}) for k in (1, 8, 15)]
    faults += [(f"skip_byte_{q}", {"skip": q}) for q in range(16)]
    print("faulty stateful verifiers: rows whose result changes (FA = FALSE row accepted, VR = TRUE row rejected)")
    for name, kw in faults:
        fl = frozenset() if name.startswith(("keep", "skip")) else frozenset([name])
        fa, vr = [], []
        for n, pk, msg, ctx, sig, exp, com in rows:
            got, _ = verify(pk, msg, ctx, sig, fl, kw.get("skip"), kw.get("keep"))
            if got and not exp:
                fa.append(n)
            if exp and not got:
                vr.append(n)
        print(f"  {name:20s} caught={'yes' if fa or vr else 'NO '} FA={len(fa):3d} {fa if len(fa) <= 25 else str(fa[:25]) + '...'} VR={len(vr):3d}")

    # 3. perturb verifier inputs of every valid stateful row
    valid_sf = [r for r in sfrows if r[5]]
    tally = defaultdict(lambda: [0, 0, Counter()])
    def trial(kind, pk, msg, ctx, sig):
        got, st = verify(pk, msg, ctx, sig)
        t = tally[kind]
        t[0] += 1
        t[1] += got
        t[2][st] += 1
    for n, pk, msg, ctx, sig, exp, com in valid_sf:
        for b in range(128):
            q = bytearray(pk); q[32 + b // 8] ^= 0x80 >> (b % 8); trial("sf_root bit flip", bytes(q), msg, ctx, sig)
            q = bytearray(pk); q[16 + b // 8] ^= 0x80 >> (b % 8); trial("sl_root bit flip", bytes(q), msg, ctx, sig)
        for b in range(8 * len(msg)):
            q = bytearray(msg); q[b // 8] ^= 0x80 >> (b % 8); trial("message bit flip", pk, bytes(q), ctx, sig)
        trial("message byte appended", pk, msg + b"\0", ctx, sig)
        if msg:
            trial("message last byte removed", pk, msg[:-1], ctx, sig)
        for b in range(8 * len(ctx)):
            q = bytearray(ctx); q[b // 8] ^= 0x80 >> (b % 8); trial("ctx bit flip", pk, msg, bytes(q), sig)
        if len(ctx) < 255:
            trial("ctx byte appended", pk, msg, ctx + b"\0", sig)
        depth = 255 - sig[0]
        width = (min(depth, 64) + 7) // 8
        idx = int.from_bytes(sig[17:17 + width], "big")
        for b in range(min(depth, 64)):
            j = idx ^ (1 << b)
            s2 = sig[:17] + j.to_bytes(width, "big") + sig[17 + width:]
            trial("in-range index bit flip", pk, msg, ctx, s2)
    print("perturbations of the verifier inputs of the", len(valid_sf), "valid stateful rows:")
    for kind, (t, acc, st) in tally.items():
        print(f"  {kind:26s} trials={t:6d} accepted={acc} stages={dict(st)}")

if __name__ == "__main__":
    main(sys.argv[1])
