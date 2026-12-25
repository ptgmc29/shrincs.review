#!/usr/bin/env python3
"""Root comparison made only in some cases.

1. Checks the clean-room verifier (cleanroom.py) against verify.csv and verify_long.csv.
2. Lists the shape of every stateful row that cleanroom.py rejects only at the final root comparison.
3. Runs verifiers whose stateful root comparison is made only in some cases (the way wider.py makes the
   digit-sum check only in some cases) against both files.
4. Builds, from nothing but row 2's public key, a stateful signature at depth 2 and one at depth 64 for a
   message of our choosing; shows that the correct verifier rejects them and the conditional ones accept.
"""
import csv, hashlib, sys
sys.path.insert(0, ".")
import cleanroom as C

csv.field_size_limit(2**24)
VEC = sys.argv[1]

def load(name):
    out = []
    with open(f"{VEC}/{name}", newline="") as fh:
        for n, r in enumerate(csv.DictReader(fh), start=2):
            out.append((name, n, bytes.fromhex(r["pubkey"]), bytes.fromhex(r["message"]),
                        bytes.fromhex(r["ctx"]), bytes.fromhex(r["signature"]), r["result"] == "TRUE", r["comment"]))
    return out

rows = load("verify.csv") + load("verify_long.csv")
for name in ("verify.csv", "verify_long.csv"):
    sel = [r for r in rows if r[0] == name]
    ok = sum(C.verify(r[2], r[3], r[4], r[5])[0] == r[6] for r in sel)
    print(f"{name}: clean-room verifier agrees on {ok}/{len(sel)} rows")

print("stateful rows rejected only at the final root comparison:")
shapes = set()
for name, n, pk, msg, ctx, sig, exp, com in rows:
    got, stage = C.verify(pk, msg, ctx, sig)
    if stage == "root" and sig[0] != 255:
        depth = 255 - sig[0]; width = (min(depth, 64) + 7) // 8
        idx = int.from_bytes(sig[17:17 + width], "big")
        ctr = int.from_bytes(sig[17 + width:19 + width], "big")
        shapes.add((depth, idx, width, len(msg), len(ctx)))
        print(f"  {name}:{n} depth={depth} index={idx} width={width} counter={ctr:#06x} msg={len(msg)} ctx={len(ctx)}  {com}")
print("  distinct (depth, index, index bytes, message bytes, context bytes):", sorted(shapes))

def conditional(cond):
    """A stateful verifier that makes the root comparison only when cond(depth, index) holds."""
    def v(pk, msg, ctx, sig):
        if len(ctx) > 255 or len(pk) != 48 or len(sig) == 0:
            return False
        if sig[0] == 255:
            return C.sl_verify(pk, msg, ctx, sig)[0]
        depth = 255 - sig[0]; width = (min(depth, 64) + 7) // 8
        idx = int.from_bytes(sig[17:17 + width], "big") if len(sig) > 17 + width else 0
        ok, stage = C.sf_verify(pk, msg, ctx, sig)
        return ok or (stage == "root" and not cond(depth, idx))
    return v

variants = {
    "compare only at depth 1": lambda d, i: d == 1,
    "compare only below depth 64": lambda d, i: d < 64,
    "compare only for a 1-byte index field": lambda d, i: d <= 8,
    "compare only for index < 2": lambda d, i: i < 2,
    "compare only for index < 2^32": lambda d, i: i < 2**32,
}
for label, cond in variants.items():
    v = conditional(cond)
    wrong = [f"{r[0]}:{r[1]}" for r in rows if v(r[2], r[3], r[4], r[5]) != r[6]]
    print(f"{label:40s}: rows with a wrong result = {len(wrong)} {wrong[:10]}")

# 4. forgeries under row 2's key, without any secret
name, n, pk, *_ = rows[0]
seed = pk[:16]; sl = pk[16:32]; sf = pk[32:48]
msg = b"any message the forger chooses"; ctx = b""
def forge(depth, index):
    height = 255 - depth; width = (min(depth, 64) + 7) // 8
    R = hashlib.sha256(b"R").digest()[:16]
    at = bytes([height]) + index.to_bytes(8, "big")
    inner = C.sha(R, seed, sf, at, bytes([0, len(ctx)]), ctx, sl, msg)
    dg = C.sha(R, seed, inner, at)
    for ctr in range(2**16):
        g = C.sha(seed, bytes(48), C.adrs(height, index, 22)[:10], dg, bytes(8), ctr.to_bytes(2, "big"))[:16]
        if sum(C.nibbles(g)) == 240:
            break
    chains = hashlib.shake_128(b"chains").digest(512)
    path = hashlib.shake_128(b"path").digest(16 * depth)
    return bytes([height]) + R + index.to_bytes(width, "big") + ctr.to_bytes(2, "big") + chains + path, ctr
for depth, index, label in [(2, 3, "compare only at depth 1"), (64, 2**63 + 12345, "compare only below depth 64")]:
    sig, ctr = forge(depth, index)
    print(f"forged depth-{depth} signature (index {index:#x}, counter {ctr}, {len(sig)} bytes) under row 2's key:",
          f"correct verifier {C.verify(pk, msg, ctx, sig)}, '{label}' accepts: {conditional(variants[label])(pk, msg, ctx, sig)}")
