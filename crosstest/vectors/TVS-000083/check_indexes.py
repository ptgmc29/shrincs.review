#!/usr/bin/env python3
"""Second, independent checker for the TASK-045388 vectors (stdlib only; imports no implementation and no
harness module).

  python3 -I check_indexes.py <vectors.jsonl> [--tvs-md TVS-nnnnnn.md]

Positive rows: from public data only (pubkey, msg, ctx and R = sig[1:17]) it recomputes
  H_msg_sl = SHA256(R || pk_seed || SHA256(R || pk_seed || sl_root || M) || 0x00000000),
  M = 0x00 || len(ctx) || ctx || sf_root || msg,
reads the whole 256-bit digest as ONE integer and cuts the fields out of it by bit position (tree field = bits
119..80, leaf field = bits 79..64), reduces them with bit masks (not `%`), and derives every layer's tree address
and leaf by slicing the 36-character binary string of tree_index (not by shifting). It checks the recorded
digest, fields, discarded bits, indexes, per-layer tree/leaf, ADRS prefix (layer byte || 8-byte tree address)
and signature offset; it recomputes every grind target from its own definitions and checks `hits`, that each
target is filled by exactly one row, and the task's acceptance rows.

Every row, negative ones too, records the digest a verifier derives from that row's own input; it is
recomputed and checked the same way. Negative rows: one base row for all of them (the `hi-all` row); every
mutation is rebuilt from the base signature and compared byte for byte (layer swap, auth-path move, one layer
short or long); replay rows must carry the base signature unchanged and a message whose digest under the base R
has the recorded relation to the base digest. It also checks the shrincs-vector/1 row shape and, with --tvs-md, `count:`. Exit 0 iff all holds.
"""
import hashlib
import json
import re
import sys

SIG_LEN, HT_OFF, LAYER_SIG, WOTS, AUTH = 5777, 2257, 704, 560, 144
OP_RE = re.compile(r"[a-z][a-z0-9_-]{0,48}")
POS_TARGETS = ([f"l{j}-leaf{v}" for j in range(5) for v in (0, 511)]
               + ["l12-leaf0", "l12-leaf511", "hi-all", "tree-f0", "tree-0f", "tree-top13-ones", "tree-top13-zero",
                  "leaf-fe", "leaf-01"])
REPLAY_TARGETS = ["replay-leaf-hi", "replay-tree-hi", "replay-both-hi"]
ACCEPTANCE = {"high discarded bits set": "hi-all", "bottom leaf 0": "l0-leaf0", "bottom leaf maximum": "l0-leaf511",
              "tree index low 9 bits all zero": "l1-leaf0", "tree index low 9 bits all one": "l1-leaf511"}


def digest_of(pk, msg, ctx, R):
    pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:48]
    M = bytes([0, len(ctx)]) + ctx + sf_root + msg
    inner = hashlib.sha256(R + pk_seed + sl_root + M).digest()
    return hashlib.sha256(R + pk_seed + inner + b"\0\0\0\0").digest()


def fields(d):
    D = int.from_bytes(d, "big")
    tf = (D >> 80) & ((1 << 40) - 1)
    lf = (D >> 64) & 0xFFFF
    fors = D >> 120
    ti, li = tf & ((1 << 36) - 1), lf & 0x1FF
    bits = format(ti, "036b")
    layers = [(0, ti, li)]
    for j in range(1, 5):
        keep = 36 - 9 * j
        layers.append((j, int(bits[:keep], 2) if keep else 0, int(bits[keep:keep + 9], 2)))
    return {"fors": fors, "tf": tf, "lf": lf, "ti": ti, "li": li, "td": tf >> 36, "ld": lf >> 9, "bits": bits,
            "layers": layers}


def targets(f):
    tb = format(f["tf"], "040b")
    hit = set()
    for j, _, leaf in f["layers"]:
        if leaf in (0, 511):
            hit.add(f"l{j}-leaf{leaf}")
    if f["bits"][18:] == "0" * 18:
        hit.add("l12-leaf0")
    if f["bits"][18:] == "1" * 18:
        hit.add("l12-leaf511")
    if tb[:4] == "1111" and format(f["lf"], "016b")[:7] == "1" * 7:
        hit.add("hi-all")
    if tb[:8] == "11110000":
        hit.add("tree-f0")
    if tb[:8] == "00001111":
        hit.add("tree-0f")
    if tb[:13] == "1" * 13:
        hit.add("tree-top13-ones")
    if tb[:13] == "0" * 13:
        hit.add("tree-top13-zero")
    if format(f["lf"], "016b")[:8] == "11111110":
        hit.add("leaf-fe")
    if format(f["lf"], "016b")[:8] == "00000001":
        hit.add("leaf-01")
    return hit


def check_fields(rid, rec, d, f, errs):
    want = {"digest": d.hex(), "fors_digest": d[:17].hex(), "tree_field": f"{f['tf']:010x}",
            "tree_discarded": f["td"], "tree_index": f["ti"], "leaf_field": f"{f['lf']:04x}",
            "leaf_discarded": f["ld"], "leaf_index": f["li"]}
    if int(want["fors_digest"], 16) != f["fors"]:
        errs.append(f"{rid}: internal fors split")
    for k, v in want.items():
        if rec.get(k) != v:
            errs.append(f"{rid}: {k} {rec.get(k)!r} != {v!r}")
    layers = rec.get("layers", [])
    if len(layers) != 5:
        errs.append(f"{rid}: {len(layers)} layers recorded")
        return
    for (j, tree, leaf), L in zip(f["layers"], layers):
        exp = {"layer": j, "tree": tree, "leaf": leaf, "adrs_prefix": (bytes([j]) + tree.to_bytes(8, "big")).hex(),
               "sig_offset": HT_OFF + LAYER_SIG * j}
        if L != exp:
            errs.append(f"{rid}: layer {j} {L} != {exp}")


def lay(sig, j):
    return sig[HT_OFF + LAYER_SIG * j:HT_OFF + LAYER_SIG * (j + 1)]


def main(argv):
    path = argv[1]
    md = argv[argv.index("--tvs-md") + 1] if "--tvs-md" in argv else None
    errs, rows, ids = [], [], set()
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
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
    fill_count = {t: 0 for t in POS_TARGETS + REPLAY_TARGETS}
    pos_n = neg_n = 0
    bases = set()
    for r in rows:
        i, ht, rid = r["input"], r.get("ht", {}), r["id"]
        sig = bytes.fromhex(i["sig"])
        pk, msg, ctx = bytes.fromhex(i["pubkey"]), bytes.fromhex(i["msg"]), bytes.fromhex(i["ctx"])
        if len(sig) < 17 or sig[0] != 0xFF:
            errs.append(f"{rid}: no stateless header")
            continue
        # Every row: the digest a verifier derives from this row's own input.
        if ht.get("R") != sig[1:17].hex():
            errs.append(f"{rid}: R")
        d = digest_of(pk, msg, ctx, sig[1:17])
        f = fields(d)
        check_fields(rid, ht, d, f, errs)
        if r["op"] == "shrincs_sign_verify":
            pos_n += 1
            if r["expected"] != {"valid": True, "sig_match": True, "pk_match": True}:
                errs.append(f"{rid}: expected")
            if len(sig) != SIG_LEN:
                errs.append(f"{rid}: not a stateless signature")
                continue
            hit = targets(f)
            if set(ht.get("hits", [])) != hit or len(ht.get("hits", [])) != len(hit):
                errs.append(f"{rid}: hits {sorted(ht.get('hits', []))} != {sorted(hit)}")
            fills = ht.get("fills", [])
            if not fills or not set(fills) <= hit:
                errs.append(f"{rid}: fills {fills} not a non-empty subset of hits")
            for t in fills:
                fill_count[t] = fill_count.get(t, 0) + 1
            continue
        neg_n += 1
        if r["expected"] != {"valid": False}:
            errs.append(f"{rid}: expected")
        base = by_id.get(ht.get("base_id"))
        if base is None or base["op"] != "shrincs_sign_verify":
            errs.append(f"{rid}: base row missing or not positive")
            continue
        bases.add(base["id"])
        bi = base["input"]
        bsig, bmsg = bytes.fromhex(bi["sig"]), bytes.fromhex(bi["msg"])
        if bi["pubkey"] != i["pubkey"] or bi["ctx"] != i["ctx"]:
            errs.append(f"{rid}: pubkey/ctx differ from base")
        mu = ht.get("mutation", {})
        kind = mu.get("kind")
        if kind != "replay" and (msg != bmsg or ht.get("digest") != base.get("ht", {}).get("digest")):
            errs.append(f"{rid}: message or digest differs from base")
        if kind == "layer-swap":
            a, b = mu["layers"]
            L = [lay(bsig, j) for j in range(5)]
            L[a], L[b] = L[b], L[a]
            want = bsig[:HT_OFF] + b"".join(L)
            diff = sum(1 for x, y in zip(sig, bsig) if x != y)
            ra = [HT_OFF + LAYER_SIG * a, HT_OFF + LAYER_SIG * (a + 1)]
            rb = [HT_OFF + LAYER_SIG * b, HT_OFF + LAYER_SIG * (b + 1)]
            if sig != want or mu.get("ranges") != [ra, rb] or mu.get("bytes_changed") != diff or not diff \
                    or mu.get("sig_len") != len(sig) or a == b:
                errs.append(f"{rid}: layer swap not as recorded")
        elif kind == "auth-move":
            src, dst = mu["from_layer"], mu["to_layer"]
            rs = [HT_OFF + LAYER_SIG * src + WOTS, HT_OFF + LAYER_SIG * src + WOTS + AUTH]
            rd = [HT_OFF + LAYER_SIG * dst + WOTS, HT_OFF + LAYER_SIG * dst + WOTS + AUTH]
            want = bsig[:rd[0]] + bsig[rs[0]:rs[1]] + bsig[rd[1]:]
            diff = sum(1 for x, y in zip(sig, bsig) if x != y)
            if sig != want or abs(src - dst) != 1 or mu.get("range_from") != rs or mu.get("range_to") != rd \
                    or mu.get("bytes_changed") != diff or not diff or mu.get("sig_len") != len(sig):
                errs.append(f"{rid}: auth move not as recorded")
        elif kind == "layer-count":
            j = mu["layer"]
            L = [lay(bsig, k) for k in range(5)]
            if mu.get("op") == "drop":
                L = L[:j] + L[j + 1:]
            elif mu.get("op") == "dup":
                L = L[:j + 1] + [L[j]] + L[j + 1:]
            else:
                errs.append(f"{rid}: layer-count op")
                continue
            want = bsig[:HT_OFF] + b"".join(L)
            if sig != want or mu.get("layers_in_sig") != len(L) or mu.get("sig_len") != len(sig) or j not in (0, 4):
                errs.append(f"{rid}: layer count not as recorded")
        elif kind == "replay":
            if sig != bsig or msg == bmsg:
                errs.append(f"{rid}: replay must reuse the base signature with another message")
            bf = fields(digest_of(pk, bmsg, ctx, bsig[1:17]))
            rel = set()
            if f["lf"] == bf["lf"] & 0x1FF and f["ld"] != bf["ld"]:
                rel.add("replay-leaf-hi")
            if f["tf"] >> 27 == (bf["tf"] >> 27) & 0x1FF and f["td"] != bf["td"]:
                rel.add("replay-tree-hi")
            if f["lf"] == bf["lf"] & 0x1FF and f["td"] == 0 and f["ld"] != bf["ld"] and f["td"] != bf["td"]:
                rel.add("replay-both-hi")
            if set(mu.get("hits", [])) != rel or not mu.get("fills") or not set(mu["fills"]) <= rel:
                errs.append(f"{rid}: replay relation {sorted(rel)} vs hits {mu.get('hits')} fills {mu.get('fills')}")
            for t in mu.get("fills", []):
                fill_count[t] = fill_count.get(t, 0) + 1
            same = [w for w, ok in (("leaf_index", f["li"] == bf["li"]), ("layer4_leaf", f["layers"][4][2] == bf["layers"][4][2]),
                                    ("tree_index", f["ti"] == bf["ti"])) if ok]
            if mu.get("same_as_base") != same:
                errs.append(f"{rid}: same_as_base {mu.get('same_as_base')} != {same}")
        else:
            errs.append(f"{rid}: unknown mutation kind {kind!r}")
    for t, c in fill_count.items():
        if c != 1:
            errs.append(f"target {t} filled by {c} rows (want exactly 1)")
    if len(bases) != 1:
        errs.append(f"negatives use {len(bases)} base rows (want one fixed signature)")
    else:
        b = by_id[next(iter(bases))]
        if "hi-all" not in b.get("ht", {}).get("fills", []):
            errs.append("the negatives' base row is not the hi-all row")
    acc = {k: any(t in r.get("ht", {}).get("hits", []) for r in rows if r["op"] == "shrincs_sign_verify")
           for k, t in ACCEPTANCE.items()}
    for k, ok in acc.items():
        if not ok:
            errs.append(f"acceptance row missing: {k}")
    if md:
        text = open(md, encoding="utf-8").read()
        m = re.search(r"^count:\s*(\d+)\s*$", text.split("\n---", 1)[0], re.M)
        if not m or int(m.group(1)) != len(rows):
            errs.append(f"{md}: count {m.group(1) if m else None} != {len(rows)} rows")
    print(json.dumps({"checker": "check_indexes.py", "rows": len(rows), "positive": pos_n, "negative": neg_n,
                      "targets_filled": sum(1 for t in POS_TARGETS if fill_count.get(t) == 1),
                      "replay_targets_filled": sum(1 for t in REPLAY_TARGETS if fill_count.get(t) == 1),
                      "acceptance": acc, "errors": errs[:50], "error_count": len(errs)}))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
