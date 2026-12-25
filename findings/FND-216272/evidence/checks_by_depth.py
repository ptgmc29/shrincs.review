#!/usr/bin/env python3
"""For each stateful check, a verifier that makes it only at depth 1, or only below depth 64:
which rows of verify.csv and verify_long.csv catch it? Uses cleanroom.py's stages: a row is accepted by
the variant when the correct verifier rejects it at that check's stage, the variant skips that check for
the row's depth, and with the check skipped every later check passes."""
import csv, sys
sys.path.insert(0, ".")
import cleanroom as C
csv.field_size_limit(2**24)
VEC = sys.argv[1]
rows = []
for name in ("verify.csv", "verify_long.csv"):
    with open(f"{VEC}/{name}", newline="") as fh:
        for n, r in enumerate(csv.DictReader(fh), start=2):
            rows.append((f"{name}:{n}", bytes.fromhex(r["pubkey"]), bytes.fromhex(r["message"]),
                         bytes.fromhex(r["ctx"]), bytes.fromhex(r["signature"]), r["result"] == "TRUE"))

def skipping(check, pk, msg, ctx, sig):
    """Result of a stateful verification with one check removed (stateful rows only)."""
    if check != "ctx" and len(ctx) > 255: return False
    if check != "pklen" and len(pk) != 48: return False
    if len(sig) == 0 or sig[0] == 255: return None
    pk2 = (pk + bytes(48))[:48]          # a verifier without the key-length check reads 48 bytes
    ctx2 = ctx
    f = {"length": {"no_length"}, "range": {"no_range"}, "sum": {"no_sum"}, "root": {"no_cmp"}}.get(check, set())
    try:
        return C.sf_verify(pk2, msg, ctx2, sig, frozenset(f))[0]
    except Exception:
        return False                       # a crash counts as caught

for check in ("range", "sum", "root"):
    for label, made in (("only at depth 1", lambda d: d == 1), ("only below depth 64", lambda d: d < 64)):
        caught = []
        for name, pk, msg, ctx, sig, exp in rows:
            if not sig or sig[0] == 255: continue
            depth = 255 - sig[0]
            if made(depth): continue        # the check is made for this row, as in the correct verifier
            got = skipping(check, pk, msg, ctx, sig)
            if got is not None and got != exp: caught.append(name)
        print(f"{check:6s} check {label:20s}: caught by {len(caught)} rows {caught[:8]}")
