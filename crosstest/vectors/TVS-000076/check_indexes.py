#!/usr/bin/env python3
"""Second, independent checker for the TASK-045387 vectors (stdlib only; imports no implementation).

  python3 -I check_indexes.py <vectors.jsonl> [--tvs-md TVS-nnnnnn.md]

For every positive row it recomputes, from public data only (pubkey, msg, ctx and R = sig[1:17]):
  H_msg_sl = SHA256(R || pk_seed || SHA256(R || pk_seed || sl_root || M) || 0x00000000),
  M = 0x00 || len(ctx) || ctx || sf_root || msg,
then splits the first 17 digest bytes into ten 13-bit indexes as ONE big integer (not the streaming loop the
implementations use), and the hypertree tree (5 bytes mod 2^36) and leaf (2 bytes mod 2^9) indexes. It checks
the recorded indexes, hits, straddle bytes, that every tree has a min and a max row, and for every negative row
that the signature differs from its base row in exactly the recorded bytes. It also checks the
shrincs-vector/1 row shape (format, unique id, op, non-empty input, expected) and, with --tvs-md, `count:`.
Exit 0 iff everything holds.
"""
import hashlib
import json
import re
import sys

A, K = 13, 10
FORS_DIGEST_SIZE = (A * K + 7) // 8           # 17
TREE_BYTES, TREE_BITS, LEAF_BYTES, LEAF_BITS = 5, 36, 2, 9
SIG_LEN = 5777
FORS_OFF, TREE_SIZE = 17, 16 * (A + 1)
OP_RE = re.compile(r"[a-z][a-z0-9_-]{0,48}")


def h_msg_sl(R, pk_seed, sl_root, M):
    inner = hashlib.sha256(R + pk_seed + sl_root + M).digest()
    return hashlib.sha256(R + pk_seed + inner + bytes(4)).digest()


def split(fd):
    x = int.from_bytes(fd, "big")
    total = 8 * len(fd)
    return [(x >> (total - A * (t + 1))) & ((1 << A) - 1) for t in range(K)]


def main(argv):
    path = argv[1]
    md = argv[argv.index("--tvs-md") + 1] if "--tvs-md" in argv else None
    errs, rows, ids = [], [], set()
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("format") != "shrincs-vector/1":
                errs.append(f"line {n}: format")
            if not isinstance(r.get("id"), str) or r["id"] in ids:
                errs.append(f"line {n}: id missing or duplicate")
            ids.add(r.get("id"))
            if not isinstance(r.get("op"), str) or not OP_RE.fullmatch(r["op"]):
                errs.append(f"line {n}: op")
            if not isinstance(r.get("input"), dict) or not r["input"]:
                errs.append(f"line {n}: input")
            if r.get("expected") is None:
                errs.append(f"line {n}: expected")
            for k, v in r.get("input", {}).items():
                if isinstance(v, str) and (len(v) % 2 or re.fullmatch(r"[0-9a-f]*", v) is None):
                    errs.append(f"line {n}: input.{k} not lowercase even-length hex")
            rows.append(r)
    by_id = {r["id"]: r for r in rows}
    covered = set()
    for r in rows:
        i, fo, rid = r["input"], r.get("fors", {}), r["id"]
        sig = bytes.fromhex(i["sig"])
        if len(sig) != SIG_LEN or sig[0] != 0xFF:
            errs.append(f"{rid}: not a stateless signature")
            continue
        if r["op"] == "shrincs_sign_verify":
            if r["expected"] != {"valid": True, "sig_match": True, "pk_match": True}:
                errs.append(f"{rid}: expected")
            pk, msg, ctx = bytes.fromhex(i["pubkey"]), bytes.fromhex(i["msg"]), bytes.fromhex(i["ctx"])
            pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:48]
            R = sig[1:17]
            d = h_msg_sl(R, pk_seed, sl_root, bytes([0, len(ctx)]) + ctx + sf_root + msg)
            fd = d[:FORS_DIGEST_SIZE]
            idx = split(fd)
            ht_tree = int.from_bytes(d[FORS_DIGEST_SIZE:FORS_DIGEST_SIZE + TREE_BYTES], "big") % (1 << TREE_BITS)
            ht_leaf = int.from_bytes(d[FORS_DIGEST_SIZE + TREE_BYTES:FORS_DIGEST_SIZE + TREE_BYTES + LEAF_BYTES],
                                     "big") % (1 << LEAF_BITS)
            if fo.get("R") != R.hex():
                errs.append(f"{rid}: R")
            if fo.get("fors_digest") != fd.hex():
                errs.append(f"{rid}: fors_digest {fo.get('fors_digest')} != {fd.hex()}")
            if fo.get("indexes") != idx:
                errs.append(f"{rid}: indexes {fo.get('indexes')} != {idx}")
            if (fo.get("ht_tree"), fo.get("ht_leaf")) != (ht_tree, ht_leaf):
                errs.append(f"{rid}: hypertree tree/leaf")
            hits = sorted((t, "min" if v == 0 else "max") for t, v in enumerate(idx) if v in (0, (1 << A) - 1))
            rec = sorted((h["tree"], h["kind"]) for h in fo.get("hits", []))
            if hits != rec:
                errs.append(f"{rid}: hits {rec} != {hits}")
            covered.update(hits)
            for s in fo.get("straddles", []):
                bit = A * (s["tree"] + 1)
                byte, tail = bit // 8, bit % 8
                ones = (0xFF << (8 - tail)) & 0xFF
                want = ones if s["pattern"] == "ones|zeros" else (~ones) & 0xFF
                if s["byte"] != byte or s["tail_bits"] != tail or fd[byte] != want:
                    errs.append(f"{rid}: straddle {s}")
                # the shared byte really holds the tail of tree t and the head of tree t+1
                t, u = s["tree"], s["tree"] + 1
                if s["pattern"] == "ones|zeros":
                    ok = idx[t] & ((1 << tail) - 1) == (1 << tail) - 1 and idx[u] >> (A - (8 - tail)) == 0
                else:
                    ok = idx[t] & ((1 << tail) - 1) == 0 and idx[u] >> (A - (8 - tail)) == (1 << (8 - tail)) - 1
                if not ok:
                    errs.append(f"{rid}: straddle bits not as recorded")
        else:
            if r["expected"] != {"valid": False}:
                errs.append(f"{rid}: expected")
            base = by_id.get(fo.get("base_id"))
            if base is None:
                errs.append(f"{rid}: base row missing")
                continue
            if base["input"]["msg"] != i["msg"] or base["input"]["pubkey"] != i["pubkey"] or base["input"]["ctx"] != i["ctx"]:
                errs.append(f"{rid}: msg/pubkey/ctx differ from base")
            bsig = bytes.fromhex(base["input"]["sig"])
            diff = [j for j in range(SIG_LEN) if sig[j] != bsig[j]]
            mu = fo.get("mutation", {})
            if "swap_trees" in mu:
                t, u = mu["swap_trees"]
                pt, pu, n = FORS_OFF + t * TREE_SIZE + 16, FORS_OFF + u * TREE_SIZE + 16, 16 * A
                ok = (sig[pt:pt + n] == bsig[pu:pu + n] and sig[pu:pu + n] == bsig[pt:pt + n]
                      and all(pt <= j < pt + n or pu <= j < pu + n for j in diff) and mu["bytes_changed"] == len(diff))
                if not ok or not diff:
                    errs.append(f"{rid}: swap not as recorded")
            else:
                t = mu["tree"]
                off = FORS_OFF + t * TREE_SIZE + (0 if mu["field"] == "sk" else 16 * (mu["height"] + 1))
                if diff != [off] or mu["sig_offset"] != off or sig[off] ^ bsig[off] != int(mu["xor"], 16):
                    errs.append(f"{rid}: mutation {mu} but diff at {diff[:5]}")
    missing = {(t, b) for t in range(K) for b in ("min", "max")} - covered
    if missing:
        errs.append(f"trees without a boundary row: {sorted(missing)}")
    if md:
        text = open(md, encoding="utf-8").read()
        m = re.search(r"^count:\s*(\d+)\s*$", text.split("\n---", 1)[0], re.M)
        if not m or int(m.group(1)) != len(rows):
            errs.append(f"{md}: count {m.group(1) if m else None} != {len(rows)} rows")
    print(json.dumps({"checker": "check_indexes.py", "rows": len(rows),
                      "positive": sum(r["op"] == "shrincs_sign_verify" for r in rows),
                      "negative": sum(r["op"] != "shrincs_sign_verify" for r in rows),
                      "boundary_targets_covered": len(covered), "errors": errs[:50], "error_count": len(errs)}))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
