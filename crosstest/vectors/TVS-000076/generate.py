#!/usr/bin/env python3
"""TASK-045387: stateless FORS boundary and per-tree mutation vectors (shrincs-vector/1), MIT.

Uses ONLY impl/shrincs.py at PIN-R4-bip-impl (SHRINCS/shrincs-bip aba7b302, blob 414ed01c), loaded from the
path given on the command line. Run it only inside the network-off sandbox (run.sh does).

  python3 -I gen_vectors.py gen    <impl/shrincs.py> <out-dir>   # grind, sign, mutate -> vectors.base.jsonl
  python3 -I gen_vectors.py verify <impl/shrincs.py> <out-dir>   # impl verdict per row -> py.tsv

Deterministic: fixed published seed, counter-suffixed messages, deterministic signing (opt_rand None).

Positive rows (op shrincs_sign_verify, stateless path, ctx empty):
  boundary  - for every FORS tree t, a message whose index for t is 0 and one whose index is 2^a - 1.
              The grind scans counters in order and keeps a message when it fills a target not yet
              covered; each row lists every (tree, min/max) it hits.
  straddle  - messages whose FORS digest byte shared by trees t and t+1 is all-ones/all-zeros across the
              tree boundary (both orientations), for boundaries after trees STRADDLE_TREES.
Negative rows (op shrincs_verify, expected invalid):
  neg-boundary - for every (tree, min/max) row, XOR 0xff into the first byte of that tree's revealed secret
                 value, of its bottom auth-path node (height 0) and of its top auth-path node (height a-1).
  neg-fixed    - the same three mutations for every tree, all on one fixed signature (the first straddle row).
  neg-swap     - the fixed signature with the auth paths of two adjacent trees swapped (multi-byte; listed
                 separately because the task's one-byte rule does not apply to it).
"""
import hashlib
import importlib.util
import json
import os
import sys

FORMAT = "shrincs-vector/1"
TVS_PLACEHOLDER = "TVS-PENDING"     # merge_results.py --tvs-id rewrites it
SEED = (hashlib.sha256(b"TASK-045387 FORS boundary vectors / seed / 0").digest()
        + hashlib.sha256(b"TASK-045387 FORS boundary vectors / seed / 1").digest()[:16])
SF_STRUCTURE = bytes([0, 1])        # Unbalanced(1): cheapest keygen; the stateless path ignores it
CTX = b""
MSG_PREFIX = b"TASK-045387 FORS grind #"
MAX_TRIES = 4_000_000
STRADDLE_TREES = (0, 4, 8)          # boundaries after tree 0 (bit 13), 4 (bit 65), 8 (bit 117)
SWAP_PAIRS = ((0, 1), (8, 9))
XOR = 0xFF


def load_impl(path):
    spec = importlib.util.spec_from_file_location("bip_impl_shrincs", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def message(counter):
    return MSG_PREFIX + str(counter).encode()


class Key:
    def __init__(self, m):
        res = m.shrincs_keygen(SEED, SF_STRUCTURE)
        assert isinstance(res, tuple), f"keygen failed: {res!r}"
        self.sk, self.pk = res
        self.sk_seed, self.sk_prf, self.pk_seed = self.sk[0:16], self.sk[16:32], self.sk[32:48]
        self.sl_root, self.sf_root = self.sk[48:64], self.sk[66:82]
        assert self.pk == self.pk_seed + self.sl_root + self.sf_root


def layout(m):
    a, k = m.SPHX_FORS_HEIGHT, m.SPHX_FORS_COUNT
    tree_size = 16 * (a + 1)
    fors_off = 1 + 16                                   # indicator byte, R
    assert m.FORS_SIGNATURE_SIZE == k * tree_size
    assert m.SHRINCS_SL_SIGNATURE_SIZE == 1 + 16 + m.FORS_SIGNATURE_SIZE + m.HYPERTREE_SIGNATURE_SIZE
    return a, k, tree_size, fors_off


def digest_for(m, key, msg):
    """What the impl's signer derives for msg: R, FORS digest, hypertree tree/leaf, FORS indexes."""
    cmsg = bytes([0, len(CTX)]) + CTX + key.sf_root + msg   # shrincs_sign -> slh_dsa_sign framing
    R = m.PRF_msg_sl(key.sk_prf, key.pk_seed, cmsg)
    fors_digest, ht_tree, ht_leaf = m.slh_dsa_digest_message(R, key.pk_seed, key.sl_root, cmsg)
    idx = m.base_2b(fors_digest, m.SPHX_FORS_HEIGHT, m.SPHX_FORS_COUNT)
    return R, fors_digest, ht_tree, ht_leaf, idx


def straddle_spec(t, a):
    """Byte shared by trees t and t+1, and the two patterns (tail of t all ones / head of t+1 all zeros, and
    the inverse). Returns None if the boundary is byte aligned."""
    bit = a * (t + 1)
    if bit % 8 == 0:
        return None
    byte, tail = bit // 8, bit % 8             # top `tail` bits of `byte` belong to tree t
    ones_then_zeros = (0xFF << (8 - tail)) & 0xFF
    return byte, tail, ones_then_zeros, (~ones_then_zeros) & 0xFF


def grind(m, key):
    a, k = m.SPHX_FORS_HEIGHT, m.SPHX_FORS_COUNT
    top = 2 ** a - 1
    want_bound = {(t, b) for t in range(k) for b in ("min", "max")}
    want_str = {}
    for t in STRADDLE_TREES:
        spec = straddle_spec(t, a)
        assert spec, f"boundary after tree {t} is byte aligned"
        byte, tail, p1, p2 = spec
        want_str[(t, "ones|zeros")] = (byte, p1, tail)
        want_str[(t, "zeros|ones")] = (byte, p2, tail)
    picked, tries = [], 0
    for c in range(MAX_TRIES):
        if not want_bound and not want_str:
            break
        tries = c + 1
        msg = message(c)
        R, fd, ht_tree, ht_leaf, idx = digest_for(m, key, msg)
        hits = [(t, "min") for t in range(k) if idx[t] == 0] + [(t, "max") for t in range(k) if idx[t] == top]
        new_b = [h for h in hits if h in want_bound]
        new_s = [s for s, (byte, pat, _) in want_str.items() if fd[byte] == pat]
        if new_b or new_s:
            for h in new_b:
                want_bound.discard(h)
            for s in new_s:
                del want_str[s]
            picked.append(dict(counter=c, msg=msg, R=R, fd=fd, ht_tree=ht_tree, ht_leaf=ht_leaf, idx=idx,
                               hits=hits, fills=new_b, straddles=new_s))
    assert not want_bound and not want_str, f"grind incomplete after {tries} tries: {want_bound} {want_str}"
    return picked, tries


def row(rid, cls, op, inp, expected, reason, fors):
    return {"format": FORMAT, "id": f"{TVS_PLACEHOLDER}/{rid}", "class": cls, "op": op, "input": inp,
            "expected": expected, "reason": reason, "fors": fors}


def gen(m, out):
    a, k, tree_size, fors_off = layout(m)
    key = Key(m)
    picked, tries = grind(m, key)
    print(f"grind: {tries} tries, {len(picked)} messages", flush=True)
    rows, bound_base, fixed = [], {}, None
    for n, p in enumerate(picked):
        sig = m.shrincs_sign(p["msg"], CTX, key.sk, None, None)
        assert isinstance(sig, bytes) and len(sig) == m.SHRINCS_SL_SIGNATURE_SIZE and sig[0] == 255, sig
        assert sig[1:17] == p["R"], "signer's R differs from the grind model"
        # The revealed value of every tree must be the secret of leaf t*2^a + idx[t] (catches an index model
        # error before anything is written).
        for t in range(k):
            off = fors_off + t * tree_size
            want = m.fors_sk_gen(key.sk_seed, key.pk_seed, 0, p["ht_tree"], p["ht_leaf"], t * 2 ** a + p["idx"][t])
            assert sig[off:off + 16] == want, f"tree {t}: revealed value is not leaf {p['idx'][t]}"
        assert m.shrincs_verify(p["msg"], sig, CTX, key.pk) is True
        names = [f"t{t}-{b}" for t, b in p["fills"]] + [f"straddle-t{t}-{'10' if o == 'ones|zeros' else '01'}"
                                                         for t, o in p["straddles"]]
        rid = f"pos-{n:02d}-" + "+".join(names)
        hit_txt = ", ".join(f"tree {t} index {0 if b == 'min' else 2 ** a - 1} ({b})" for t, b in p["hits"]) or "none"
        str_txt = "; ".join(
            f"digest byte {straddle_spec(t, a)[0]} = 0x{p['fd'][straddle_spec(t, a)[0]]:02x} straddles trees {t}|{t + 1} ({o})"
            for t, o in p["straddles"])
        cls = "fors-boundary" if p["fills"] else "fors-straddle"
        fors = {"counter": p["counter"], "R": p["R"].hex(), "fors_digest": p["fd"].hex(), "indexes": p["idx"],
                "ht_tree": p["ht_tree"], "ht_leaf": p["ht_leaf"],
                "hits": [{"tree": t, "index": 0 if b == "min" else 2 ** a - 1, "kind": b} for t, b in p["hits"]],
                "fills": [{"tree": t, "kind": b} for t, b in p["fills"]],
                "straddles": [{"tree": t, "next_tree": t + 1, "byte": straddle_spec(t, a)[0],
                               "tail_bits": straddle_spec(t, a)[1], "pattern": o,
                               "value": f"{p['fd'][straddle_spec(t, a)[0]]:02x}"} for t, o in p["straddles"]]}
        reason = (f"Stateless sign/verify, message {p['msg'].decode()!r}: FORS boundary hits: {hit_txt}"
                  + (f"; {str_txt}" if str_txt else "") + ". impl and wallet signatures must match byte for byte.")
        r = row(rid, cls, "shrincs_sign_verify",
                {"msg": p["msg"].hex(), "sig": sig.hex(), "ctx": CTX.hex(), "pubkey": key.pk.hex(),
                 "seed": SEED.hex(), "sf_structure": SF_STRUCTURE.hex(), "state_ctr": None},
                {"valid": True, "sig_match": True, "pk_match": True}, reason, fors)
        rows.append(r)
        for t, b in p["fills"]:
            bound_base[(t, b)] = (r, sig, p)
        if p["straddles"] and fixed is None:
            fixed = (r, sig, p)
        print(f"signed {n + 1}/{len(picked)} {rid}", flush=True)

    def mutate(base, sig, p, t, field, height, cls, tag):
        off = fors_off + t * tree_size + (0 if field == "sk" else 16 * (height + 1))
        bad = bytearray(sig)
        bad[off] ^= XOR
        what = "revealed secret value" if field == "sk" else f"auth-path node at height {height}"
        rid = f"{tag}-t{t}-{field}{'' if field == 'sk' else height}"
        return row(rid, cls, "shrincs_verify",
                   {"msg": base["input"]["msg"], "sig": bytes(bad).hex(), "ctx": CTX.hex(), "pubkey": key.pk.hex()},
                   {"valid": False},
                   f"Signature of {base['id'].split('/', 1)[1]} with byte {off} XOR 0x{XOR:02x}: first byte of FORS "
                   f"tree {t}'s {what} (tree {t} index {p['idx'][t]}). Exactly one byte changed.",
                   {"base_id": base["id"], "indexes": p["idx"],
                    "mutation": {"tree": t, "field": field, "height": None if field == "sk" else height,
                                 "sig_offset": off, "xor": f"{XOR:02x}", "bytes_changed": 1}})

    for t in range(k):
        for b in ("min", "max"):
            base, sig, p = bound_base[(t, b)]
            for field, h in (("sk", None), ("auth", 0), ("auth", a - 1)):
                rows.append(mutate(base, sig, p, t, field, h, "neg-boundary", f"neg-{b}"))
    base, sig, p = fixed
    for t in range(k):
        for field, h in (("sk", None), ("auth", 0), ("auth", a - 1)):
            rows.append(mutate(base, sig, p, t, field, h, "neg-fixed", "neg-fixed"))
    for t, u in SWAP_PAIRS:
        assert u == t + 1
        bad = bytearray(sig)
        pt, pu = fors_off + t * tree_size + 16, fors_off + u * tree_size + 16
        n = 16 * a
        bad[pt:pt + n], bad[pu:pu + n] = sig[pu:pu + n], sig[pt:pt + n]
        rows.append(row(f"neg-swap-auth-t{t}-t{u}", "neg-swap", "shrincs_verify",
                        {"msg": base["input"]["msg"], "sig": bytes(bad).hex(), "ctx": CTX.hex(), "pubkey": key.pk.hex()},
                        {"valid": False},
                        f"Signature of {base['id'].split('/', 1)[1]} with the {a}-node auth paths of FORS trees {t} and "
                        f"{u} swapped (bytes {pt}..{pt + n - 1} <-> {pu}..{pu + n - 1}); revealed values unchanged. "
                        f"Multi-byte by design.",
                        {"base_id": base["id"], "indexes": p["idx"],
                         "mutation": {"swap_trees": [t, u], "ranges": [[pt, pt + n], [pu, pu + n]],
                                      "bytes_changed": sum(1 for i in range(len(sig)) if sig[i] != bad[i])}}))

    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "vectors.base.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(", ", ": ")) + "\n")
    write_tsv(rows, os.path.join(out, "vectors.tsv"))
    counts = {}
    for r in rows:
        counts[r["class"]] = counts.get(r["class"], 0) + 1
    print(f"rows {len(rows)} {json.dumps(counts, sort_keys=True)} grind_tries {tries}", flush=True)


def write_tsv(rows, path):
    """Flat input for the C++ and Rust drivers: id op seed sf_structure msg ctx pubkey sig ('-' = empty)."""
    with open(path, "w", encoding="ascii", newline="\n") as f:
        for r in rows:
            i = r["input"]
            cols = [r["id"], r["op"], i.get("seed") or "-", i.get("sf_structure") or "-", i["msg"] or "-",
                    i["ctx"] or "-", i["pubkey"], i["sig"]]
            f.write("\t".join(cols) + "\n")


def verify(m, out):
    with open(os.path.join(out, "vectors.base.jsonl"), encoding="utf-8") as f, \
         open(os.path.join(out, "py.tsv"), "w", encoding="ascii", newline="\n") as g:
        for line in f:
            r = json.loads(line)
            i = r["input"]
            try:
                ok = m.shrincs_verify(bytes.fromhex(i["msg"]), bytes.fromhex(i["sig"]), bytes.fromhex(i["ctx"]),
                                      bytes.fromhex(i["pubkey"]))
                v = "1" if ok is True else "0" if ok is False else f"E:{ok!r}"
            except Exception as e:  # an exception is a verdict too (a divergence)
                v = f"X:{type(e).__name__}"
            g.write(f"{r['id']}\t{v}\n")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("gen", "verify"):
        sys.exit(__doc__)
    impl = load_impl(sys.argv[2])
    (gen if sys.argv[1] == "gen" else verify)(impl, sys.argv[3])
