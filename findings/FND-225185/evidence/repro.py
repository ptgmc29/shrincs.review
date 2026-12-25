#!/usr/bin/env python3
"""Clean-room FORS index census for the pinned anthropics/crypto-notes verify.csv.

Reads verify.csv (blob 53656185491d8e6fd4d9635c6e4ede0024e3928c at
a9d52cd52f439085d5bcb306a8c318cd258878e9) and recomputes, for every row whose
stateless message digest is reachable, the ten 13-bit FORS leaf indices from
the pinned formulas (copied by reading, not imported):

  H_msg_sl(R, pk_seed, sl_root, message) =
      SHA256(R || pk_seed || SHA256(R || pk_seed || sl_root || message) || 0^32)
  message = uint16_be(len(ctx)) || ctx || sf_root || msg
  base_2b(digest[:17], 13, 10), index_j = j * 8192 + digit_j

No upstream code is executed.  Usage: python3 -I repro.py verify.csv
"""
import csv
import hashlib
import sys

csv.field_size_limit(10**8)


def base_2b(data, b, count):
    x = int.from_bytes(data, "big")
    bits = 8 * len(data)
    return [(x >> (bits - b * (i + 1))) % (1 << b) for i in range(count)]


def h_msg_sl(r, pk_seed, sl_root, message):
    inner = hashlib.sha256(r + pk_seed + sl_root + message).digest()
    return hashlib.sha256(r + pk_seed + inner + bytes(4)).digest()


def main(path):
    rows = list(csv.DictReader(open(path, newline="")))
    per_tree = {j: {"min": None, "max": None, "n": 0} for j in range(10)}
    hits = []
    stats = []
    skipped = []
    for i, row in enumerate(rows):
        line = i + 2
        sig = row["signature"]
        if sig[:2].lower() != "ff" or len(sig) < 34:
            continue
        pk = bytes.fromhex(row["pubkey"])
        ctx = bytes.fromhex(row["ctx"])
        msg = bytes.fromhex(row["message"])
        if len(pk) != 48 or len(bytes.fromhex(sig)) < 17 or len(ctx) > 255:
            skipped.append((line, row["result"], len(pk), len(ctx), row["comment"]))
            continue
        sigb = bytes.fromhex(sig)
        pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:]
        encoded = len(ctx).to_bytes(2, "big") + ctx + sf_root + msg
        digest = h_msg_sl(sigb[1:17], pk_seed, sl_root, encoded)[:17]
        digits = base_2b(digest, 13, 10)
        flat = [j * 8192 + d for j, d in enumerate(digits)]
        for j, k in enumerate(flat):
            per_tree[j]["n"] += 1
            per_tree[j]["min"] = k if per_tree[j]["min"] is None else min(per_tree[j]["min"], k)
            per_tree[j]["max"] = k if per_tree[j]["max"] is None else max(per_tree[j]["max"], k)
            if k % 8192 in (0, 8191):
                hits.append((line, row["result"], j, k, row["comment"]))
        stats.append((line, row["result"], flat))
    print("rows:", len(rows))
    print("stateless rows with reachable digest:", len(stats),
          "(valid", sum(1 for _, r, _ in stats if r == "TRUE"), ")")
    print("stateless indicator rows skipped before FORS digest:", len(skipped))
    for s in skipped:
        print("  skipped line %d (%s): pk_len=%d ctx_len=%d | %s" % s)
    print("boundary hits (leaf index 0 or 8191):")
    for h in hits:
        print("  line %d result=%s tree=%d flat=%d | %s" % h)
    print("per-tree span over all reachable stateless rows:")
    for j in range(10):
        print("  tree %d: n=%d min_flat=%d max_flat=%d has0=%s has8191=%s" % (
            j, per_tree[j]["n"], per_tree[j]["min"], per_tree[j]["max"],
            any(h[2] == j and h[3] % 8192 == 0 for h in hits),
            any(h[2] == j and h[3] % 8192 == 8191 for h in hits)))
    allflat = [k for _, _, f in stats for k in f]
    print("total samples:", len(allflat), "min flat:", min(allflat),
          "max flat:", max(allflat), "count 81919:", allflat.count(81919),
          "count 0:", allflat.count(0))
    print("trees that ever take index 0:", sorted({h[2] for h in hits if h[3] % 8192 == 0}))
    print("trees that ever take index 8191:", sorted({h[2] for h in hits if h[3] % 8192 == 8191}))


if __name__ == "__main__":
    main(sys.argv[1])
