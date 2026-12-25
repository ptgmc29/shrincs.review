#!/usr/bin/env python3
"""TASK-045388: stateless tree/leaf index reduction and hypertree layer addressing vectors (shrincs-vector/1), MIT.

Uses ONLY impl/shrincs.py at PIN-R4-bip-impl (SHRINCS/shrincs-bip aba7b302, blob 414ed01c), loaded from the
path given on the command line. Run it only inside the network-off sandbox (run.sh does).

  python3 -I gen_vectors.py gen    <impl/shrincs.py> <out-dir>   # grind, sign, mutate -> vectors.base.jsonl
  python3 -I gen_vectors.py verify <impl/shrincs.py> <out-dir>   # impl verdict per row -> py.tsv

Deterministic: fixed published seed, counter-suffixed messages, deterministic signing (opt_rand None).

R4 stateless digest (H_msg_sl, 32 bytes): bytes 0..16 FORS digest, bytes 17..21 the tree-index field (40 bits,
tree_index = field mod 2^36, so field bits 39..36 are discarded), bytes 22..23 the leaf-index field (16 bits,
leaf_index = field mod 2^9, field bits 15..9 discarded). The hypertree has 5 XMSS layers of height 9: layer 0
signs at (tree_index, leaf_index); layer j+1 signs at tree address tree_j >> 9 and leaf tree_j mod 2^9.

Positive rows (op shrincs_sign_verify, stateless path, ctx empty), one per kept grind message; a message is kept
when it fills a target not yet covered, and its row lists every target it hits:
  layer-leaf       - layer j (0..4) signs at leaf 0 or at leaf 511 (10 targets). Layer 0 is the bottom leaf
                     index; layer 1 is tree_index's low 9 bits; layer 4 is tree_index bits 35..27.
  layer-leaf-multi - layers 1 and 2 both at leaf 0, both at leaf 511 (tree_index low 18 bits all 0 / all 1).
  digest-high      - discarded bits on purpose: every discarded bit of both fields set; tree field first byte
                     0xf0 and 0x0f; leaf field first byte 0xfe and 0x01; tree field bits 39..27 all one and
                     all zero (discarded bits and layer 4's leaf together).
Negative rows (op shrincs_verify, expected invalid), all built from ONE fixed valid signature (the row that
filled `hi-all`), one change per row:
  neg-layer-swap  - the 704-byte XMSS signatures of two layers swapped.
  neg-auth-move   - one layer's 144-byte auth path written over the adjacent layer's auth path.
  neg-layer-count - the hypertree signature one layer short (drop the top or the bottom layer) or one layer
                    long (repeat the top or the bottom layer).
  neg-replay      - the fixed signature replayed unchanged with another message whose digest under the same R
                    keeps the reduced index bits named in the row but has different discarded high bits.
"""
import hashlib
import hmac
import importlib.util
import json
import os
import sys

FORMAT = "shrincs-vector/1"
TVS_PLACEHOLDER = "TVS-PENDING"     # merge_results.py --tvs-id rewrites it
SEED = (hashlib.sha256(b"TASK-045388 hypertree layer vectors / seed / 0").digest()
        + hashlib.sha256(b"TASK-045388 hypertree layer vectors / seed / 1").digest()[:16])
SF_STRUCTURE = bytes([0, 1])        # Unbalanced(1): cheapest keygen; the stateless path ignores it
CTX = b""
MSG_PREFIX = b"TASK-045388 hypertree grind #"
REPLAY_PREFIX = b"TASK-045388 replay #"
MAX_TRIES = 30_000_000
MAX_REPLAY_TRIES = 60_000_000

# R4 sizes; gen() asserts each against the loaded impl before anything is written.
N = 16
LAYERS = 5
XMSS_H = 9
TREE_BITS = 36
FORS_DIGEST_SIZE = 17
TREE_FIELD = 5
LEAF_FIELD = 2
WOTS_SIZE = 560
AUTH_SIZE = N * XMSS_H                      # 144
XMSS_SIG = WOTS_SIZE + AUTH_SIZE            # 704
FORS_SIG = 2240
HT_OFF = 1 + N + FORS_SIG                   # 2257: indicator byte, R, FORS signature
SIG_LEN = HT_OFF + LAYERS * XMSS_SIG        # 5777
TF_OFF = FORS_DIGEST_SIZE                   # tree-index field = digest[17:22]
LF_OFF = FORS_DIGEST_SIZE + TREE_FIELD      # leaf-index field = digest[22:24]
LEAF_MAX = 2 ** XMSS_H - 1
TOP_SHIFT = TREE_BITS - XMSS_H              # 27: tree field bits 35..27 are layer 4's leaf
SWAP_PAIRS = ((0, 1), (1, 2), (2, 3), (3, 4), (0, 4))


def sha256(b):
    return hashlib.sha256(b).digest()


def load_impl(path):
    spec = importlib.util.spec_from_file_location("bip_impl_shrincs", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def check_sizes(m):
    want = {"SPHX_LAYER_COUNT": LAYERS, "SPHX_XMSS_HEIGHT": XMSS_H, "SPHX_TREE_INDEX_BITS": TREE_BITS,
            "FORS_DIGEST_SIZE": FORS_DIGEST_SIZE, "SPHX_DIGEST_TREE_INDEX_SIZE": TREE_FIELD,
            "SPHX_DIGEST_LEAF_INDEX_SIZE": LEAF_FIELD, "WOTS_TW_CHAINS_SIZE": WOTS_SIZE,
            "SPHX_XMSS_SIGNATURE_SIZE": XMSS_SIG, "FORS_SIGNATURE_SIZE": FORS_SIG,
            "HYPERTREE_SIGNATURE_SIZE": LAYERS * XMSS_SIG, "SHRINCS_SL_SIGNATURE_SIZE": SIG_LEN,
            "FXMSS_HEIGHT": 255}
    for k, v in want.items():
        assert getattr(m, k) == v, f"{k}: impl {getattr(m, k)} != {v}"


def message(prefix, counter):
    return prefix + str(counter).encode()


class Key:
    def __init__(self, m):
        res = m.shrincs_keygen(SEED, SF_STRUCTURE)
        assert isinstance(res, tuple), f"keygen failed: {res!r}"
        self.sk, self.pk = res
        self.sk_seed, self.sk_prf, self.pk_seed = self.sk[0:16], self.sk[16:32], self.sk[32:48]
        self.sl_root, self.sf_root = self.sk[48:64], self.sk[66:82]
        assert self.pk == self.pk_seed + self.sl_root + self.sf_root
        self.head = bytes([0, len(CTX)]) + CTX + self.sf_root   # shrincs_sign -> slh_dsa_sign framing


# ---- index model (pure; no implementation code) ----

def split(d):
    """The stateless digest split as slh_dsa_digest_message does it, plus the discarded high bits."""
    tf, lf = d[TF_OFF:TF_OFF + TREE_FIELD], d[LF_OFF:LF_OFF + LEAF_FIELD]
    traw, lraw = int.from_bytes(tf, "big"), int.from_bytes(lf, "big")
    s = {"digest": d, "fors_digest": d[:FORS_DIGEST_SIZE], "tree_field": tf, "leaf_field": lf,
         "tree_raw": traw, "leaf_raw": lraw, "tree_index": traw % 2 ** TREE_BITS, "leaf_index": lraw % 2 ** XMSS_H,
         "tree_discarded": traw >> TREE_BITS, "leaf_discarded": lraw >> XMSS_H}
    s["walk"] = layer_walk(s["tree_index"], s["leaf_index"])
    return s


def layer_walk(tree_index, leaf_index):
    """(layer, tree address, leaf) for every hypertree layer, in the order hypertree_sign/verify use them."""
    out, t, l = [], tree_index, leaf_index
    for j in range(LAYERS):
        out.append((j, t, l))
        l, t = t % 2 ** XMSS_H, t >> XMSS_H
    return out


def adrs_prefix(layer, tree):
    """The 9-byte ADRS prefix every hash of that layer carries: layer (1 byte) || tree address (8 bytes, BE)."""
    return bytes([layer]) + tree.to_bytes(8, "big")


def _leaf_is(j, v):
    return lambda s: s["walk"][j][2] == v


TARGETS = []    # (name, class, predicate, description)
for _j in range(LAYERS):
    TARGETS.append((f"l{_j}-leaf0", "layer-leaf", _leaf_is(_j, 0), f"layer {_j} signs at leaf 0"))
    TARGETS.append((f"l{_j}-leaf511", "layer-leaf", _leaf_is(_j, LEAF_MAX), f"layer {_j} signs at leaf 511"))
TARGETS += [
    ("l12-leaf0", "layer-leaf-multi", lambda s: s["tree_index"] % 2 ** (2 * XMSS_H) == 0,
     "layers 1 and 2 both sign at leaf 0 (tree_index bits 17..0 all zero)"),
    ("l12-leaf511", "layer-leaf-multi", lambda s: s["tree_index"] % 2 ** (2 * XMSS_H) == 2 ** (2 * XMSS_H) - 1,
     "layers 1 and 2 both sign at leaf 511 (tree_index bits 17..0 all one)"),
    ("hi-all", "digest-high", lambda s: s["tree_discarded"] == 0xF and s["leaf_discarded"] == 0x7F,
     "every discarded bit set (tree field bits 39..36, leaf field bits 15..9)"),
    ("tree-f0", "digest-high", lambda s: s["tree_field"][0] == 0xF0,
     "tree field byte 0 = 0xf0: discarded bits 39..36 all one, kept bits 35..32 all zero (tree_index < 2^32)"),
    ("tree-0f", "digest-high", lambda s: s["tree_field"][0] == 0x0F,
     "tree field byte 0 = 0x0f: discarded bits all zero, kept bits 35..32 all one (tree_index >= 15 * 2^32)"),
    ("tree-top13-ones", "digest-high", lambda s: s["tree_raw"] >> TOP_SHIFT == 2 ** (40 - TOP_SHIFT) - 1,
     "tree field bits 39..27 all one: discarded bits set and layer 4 at leaf 511"),
    ("tree-top13-zero", "digest-high", lambda s: s["tree_raw"] >> TOP_SHIFT == 0,
     "tree field bits 39..27 all zero: discarded bits clear and layer 4 at leaf 0"),
    ("leaf-fe", "digest-high", lambda s: s["leaf_field"][0] == 0xFE,
     "leaf field byte 0 = 0xfe: discarded bits 15..9 all one, kept bit 8 zero (leaf_index < 256)"),
    ("leaf-01", "digest-high", lambda s: s["leaf_field"][0] == 0x01,
     "leaf field byte 0 = 0x01: discarded bits all zero, kept bit 8 one (leaf_index >= 256)"),
]
TARGET_TEXT = {t[0]: t[3] for t in TARGETS}
TARGET_CLASS = {t[0]: t[1] for t in TARGETS}
BASE_TARGET = "hi-all"


def hits_of(s):
    return [name for name, _, pred, _ in TARGETS if pred(s)]


def row_class(fills):
    classes = {TARGET_CLASS[f] for f in fills}
    for c in ("digest-high", "layer-leaf-multi", "layer-leaf"):
        if c in classes:
            return c
    raise AssertionError(fills)


# ---- grind ----

def grind(key):
    """Scan counters in order; keep a message when it fills a target not yet covered. Stdlib fast path:
    R = HMAC-SHA256(sk_prf, pk_seed || M)[:16] (deterministic, opt_rand = pk_seed) and H_msg_sl; every kept
    message is re-derived through the impl's own PRF_msg_sl / H_msg_sl / slh_dsa_digest_message in gen()."""
    prf0 = hmac.new(key.sk_prf, key.pk_seed + key.head + MSG_PREFIX, hashlib.sha256)
    inner0 = key.pk_seed + key.sl_root + key.head + MSG_PREFIX
    want = {t[0] for t in TARGETS}
    picked, tries = [], 0
    for c in range(MAX_TRIES):
        if not want:
            break
        tries = c + 1
        tail = str(c).encode()
        h = prf0.copy()
        h.update(tail)
        R = h.digest()[:N]
        d = sha256(R + key.pk_seed + sha256(R + inner0 + tail) + bytes(4))
        s = split(d)
        hits = hits_of(s)
        fills = [x for x in hits if x in want]
        if fills:
            want.difference_update(fills)
            picked.append(dict(counter=c, msg=MSG_PREFIX + tail, R=R, s=s, hits=hits, fills=fills))
    assert not want, f"grind incomplete after {tries} tries: {sorted(want)}"
    return picked, tries


def replay_targets(bs):
    """Targets for messages replayed with the base signature (same R): keep the named reduced bits, change
    the discarded ones. The base has every discarded bit set (hi-all), so 'cleared' is a change."""
    leaf_keep = bs["leaf_raw"] % 2 ** XMSS_H              # leaf field with bits 15..9 cleared
    top_keep = (bs["tree_raw"] >> TOP_SHIFT) % 2 ** XMSS_H  # tree field bits 39..27 with 39..36 cleared
    return [
        ("replay-leaf-hi", lambda s: s["leaf_raw"] == leaf_keep,
         "leaf field = base leaf field with discarded bits 15..9 cleared: same bottom leaf_index"),
        ("replay-tree-hi", lambda s: s["tree_raw"] >> TOP_SHIFT == top_keep,
         "tree field bits 39..27 = base bits with discarded bits 39..36 cleared: same layer-4 leaf"),
        ("replay-both-hi", lambda s: s["leaf_raw"] == leaf_keep and s["tree_discarded"] == 0,
         "leaf field as in replay-leaf-hi and tree field discarded bits 39..36 cleared: both fields' high bits changed"),
    ]


def grind_replay(key, R, bs):
    inner0 = hashlib.sha256(R + key.pk_seed + key.sl_root + key.head + REPLAY_PREFIX)
    outer0 = R + key.pk_seed
    targets = replay_targets(bs)
    want = {t[0] for t in targets}
    picked, tries = [], 0
    for c in range(MAX_REPLAY_TRIES):
        if not want:
            break
        tries = c + 1
        tail = str(c).encode()
        h = inner0.copy()
        h.update(tail)
        d = sha256(outer0 + h.digest() + bytes(4))
        tf, lf = d[TF_OFF:TF_OFF + TREE_FIELD], d[LF_OFF:LF_OFF + LEAF_FIELD]
        quick = {"tree_raw": int.from_bytes(tf, "big"), "leaf_raw": int.from_bytes(lf, "big")}
        quick["tree_discarded"] = quick["tree_raw"] >> TREE_BITS
        hits = [name for name, pred, _ in targets if pred(quick)]
        fills = [x for x in hits if x in want]
        if fills:
            want.difference_update(fills)
            picked.append(dict(counter=c, msg=REPLAY_PREFIX + tail, s=split(d), hits=hits, fills=fills))
    assert not want, f"replay grind incomplete after {tries} tries: {sorted(want)}"
    return picked, tries, {t[0]: t[2] for t in targets}


# ---- rows ----

def row(rid, cls, op, inp, expected, reason, ht):
    return {"format": FORMAT, "id": f"{TVS_PLACEHOLDER}/{rid}", "class": cls, "op": op, "input": inp,
            "expected": expected, "reason": reason, "ht": ht}


def ht_fields(s):
    return {"digest": s["digest"].hex(), "fors_digest": s["fors_digest"].hex(),
            "tree_field": s["tree_field"].hex(), "tree_discarded": s["tree_discarded"], "tree_index": s["tree_index"],
            "leaf_field": s["leaf_field"].hex(), "leaf_discarded": s["leaf_discarded"], "leaf_index": s["leaf_index"],
            "layers": [{"layer": j, "tree": t, "leaf": l, "adrs_prefix": adrs_prefix(j, t).hex(),
                        "sig_offset": HT_OFF + j * XMSS_SIG} for j, t, l in s["walk"]]}


def walk_text(s):
    return "; ".join(f"layer {j}: tree 0x{t:x} leaf {l}" for j, t, l in s["walk"])


def field_text(s):
    return (f"tree field (digest bytes 17..21) {s['tree_field'].hex()}, discarded bits 39..36 = "
            f"{s['tree_discarded']:04b}, tree_index 0x{s['tree_index']:09x}; leaf field (bytes 22..23) "
            f"{s['leaf_field'].hex()}, discarded bits 15..9 = {s['leaf_discarded']:07b}, leaf_index {s['leaf_index']}")


def lrange(j):
    a = HT_OFF + j * XMSS_SIG
    return a, a + XMSS_SIG


def arange(j):
    a = HT_OFF + j * XMSS_SIG + WOTS_SIZE
    return a, a + AUTH_SIZE


def model_check(m, key, msg, R, s):
    """The grind model must equal the impl's own derivation (catches a model error before anything is written)."""
    M = key.head + msg
    assert m.PRF_msg_sl(key.sk_prf, key.pk_seed, M) == R, f"{msg!r}: R differs from PRF_msg_sl"
    assert m.H_msg_sl(R, key.pk_seed, key.sl_root, M) == s["digest"], f"{msg!r}: digest differs from H_msg_sl"
    fd, ti, li = m.slh_dsa_digest_message(R, key.pk_seed, key.sl_root, M)
    assert (fd, ti, li) == (s["fors_digest"], s["tree_index"], s["leaf_index"]), f"{msg!r}: index split differs"


def layer_check(m, key, sig, s):
    """Unrolled hypertree_verify with the recorded per-layer (tree, leaf): must reach sl_root."""
    node = m.fors_pubkey_from_sig(sig[1 + N:HT_OFF], s["fors_digest"], key.pk_seed, 0, s["tree_index"],
                                  s["leaf_index"])
    for j, t, l in s["walk"]:
        a, b = lrange(j)
        node = m.xmss_pubkey_from_sig(l, sig[a:b], node, key.pk_seed, j, t)
    assert node == key.sl_root, "recorded layer addresses do not reach sl_root"


def gen(m, out):
    check_sizes(m)
    key = Key(m)
    picked, tries = grind(key)
    print(f"grind: {tries} tries, {len(picked)} messages", flush=True)
    rows, base = [], None
    for n, p in enumerate(picked):
        s = p["s"]
        model_check(m, key, p["msg"], p["R"], s)
        sig = m.shrincs_sign(p["msg"], CTX, key.sk, None, None)
        assert isinstance(sig, bytes) and len(sig) == SIG_LEN and sig[0] == 255, sig
        assert sig[1:17] == p["R"], "signer's R differs from the grind model"
        layer_check(m, key, sig, s)
        assert m.shrincs_verify(p["msg"], sig, CTX, key.pk) is True
        rid = f"pos-{n:02d}-" + "+".join(p["fills"])
        ht = {"counter": p["counter"], "R": p["R"].hex()}
        ht.update(ht_fields(s))
        ht["hits"], ht["fills"] = p["hits"], p["fills"]
        reason = (f"Stateless sign/verify, message {p['msg'].decode()!r}, kept for: "
                  + "; ".join(TARGET_TEXT[f] for f in p["fills"])
                  + (f" (also hits: {', '.join(h for h in p['hits'] if h not in p['fills'])})"
                     if len(p["hits"]) > len(p["fills"]) else "")
                  + f". {field_text(s)}. Layers: {walk_text(s)}. impl and wallet signatures must match byte for byte.")
        r = row(rid, row_class(p["fills"]), "shrincs_sign_verify",
                {"msg": p["msg"].hex(), "sig": sig.hex(), "ctx": CTX.hex(), "pubkey": key.pk.hex(),
                 "seed": SEED.hex(), "sf_structure": SF_STRUCTURE.hex(), "state_ctr": None},
                {"valid": True, "sig_match": True, "pk_match": True}, reason, ht)
        rows.append(r)
        if BASE_TARGET in p["fills"]:
            base = (r, sig, p)
        print(f"signed {n + 1}/{len(picked)} {rid}", flush=True)
    assert base is not None
    brow, S, bp = base
    bname, bs, bmsg = brow["id"].split("/", 1)[1], bp["s"], bp["msg"]

    def neg(rid, cls, msg, sig, reason, mutation, s=bs):
        # Every row records the digest a verifier derives from the row's own input (same R as the base).
        ht = {"base_id": brow["id"], "R": bp["R"].hex()}
        ht.update(ht_fields(s))
        ht["mutation"] = mutation
        return row(rid, cls, "shrincs_verify",
                   {"msg": msg.hex(), "sig": sig.hex(), "ctx": CTX.hex(), "pubkey": key.pk.hex()},
                   {"valid": False}, reason, ht)

    def changed(a, b):
        return sum(1 for x, y in zip(a, b) if x != y) + abs(len(a) - len(b))

    for a, b in SWAP_PAIRS:
        (a0, a1), (b0, b1) = lrange(a), lrange(b)
        bad = bytearray(S)
        bad[a0:a1], bad[b0:b1] = S[b0:b1], S[a0:a1]
        bc = changed(S, bad)
        assert bc > 0
        rows.append(neg(f"neg-swap-l{a}-l{b}", "neg-layer-swap", bmsg, bytes(bad),
                        f"Signature of {bname} with the full {XMSS_SIG}-byte XMSS signatures of hypertree layers {a} "
                        f"(bytes {a0}..{a1 - 1}, signed at tree 0x{bs['walk'][a][1]:x} leaf {bs['walk'][a][2]}) and {b} "
                        f"(bytes {b0}..{b1 - 1}, tree 0x{bs['walk'][b][1]:x} leaf {bs['walk'][b][2]}) swapped; "
                        f"{bc} bytes differ, length unchanged.",
                        {"kind": "layer-swap", "layers": [a, b], "ranges": [[a0, a1], [b0, b1]], "bytes_changed": bc,
                         "sig_len": SIG_LEN}))
    for j in range(LAYERS - 1):
        for src, dst in ((j, j + 1), (j + 1, j)):
            (s0, s1), (d0, d1) = arange(src), arange(dst)
            bad = bytearray(S)
            bad[d0:d1] = S[s0:s1]
            bc = changed(S, bad)
            assert bc > 0
            rows.append(neg(f"neg-auth-l{src}-to-l{dst}", "neg-auth-move", bmsg, bytes(bad),
                            f"Signature of {bname} with layer {src}'s {XMSS_H}-node auth path (bytes {s0}..{s1 - 1}) "
                            f"written over layer {dst}'s auth path (bytes {d0}..{d1 - 1}); layer {dst} keeps its WOTS-TW "
                            f"signature and is verified at tree 0x{bs['walk'][dst][1]:x} leaf {bs['walk'][dst][2]}; "
                            f"{bc} bytes differ.",
                            {"kind": "auth-move", "from_layer": src, "to_layer": dst, "range_from": [s0, s1],
                             "range_to": [d0, d1], "bytes_changed": bc, "sig_len": SIG_LEN}))
    top0, top1 = lrange(LAYERS - 1)
    bot0, bot1 = lrange(0)
    count_rows = [
        ("short-top", "drop", LAYERS - 1, S[:top0],
         f"layer {LAYERS - 1} (top, bytes {top0}..{top1 - 1}) removed: 4 layers, {top0} bytes"),
        ("short-bottom", "drop", 0, S[:bot0] + S[bot1:],
         f"layer 0 (bottom, bytes {bot0}..{bot1 - 1}) removed, layers 1..4 move down one slot: 4 layers, "
         f"{SIG_LEN - XMSS_SIG} bytes"),
        ("long-top", "dup", LAYERS - 1, S + S[top0:top1],
         f"layer {LAYERS - 1} appended again as a sixth layer: 6 layers, {SIG_LEN + XMSS_SIG} bytes"),
        ("long-bottom", "dup", 0, S[:bot0] + S[bot0:bot1] + S[bot0:],
         f"layer 0 repeated in front of itself, layers 0..4 move up one slot: 6 layers, {SIG_LEN + XMSS_SIG} bytes"),
    ]
    for tag, op, layer, sig, text in count_rows:
        assert len(sig) == SIG_LEN + (XMSS_SIG if op == "dup" else -XMSS_SIG)
        rows.append(neg(f"neg-count-{tag}", "neg-layer-count", bmsg, sig,
                        f"Signature of {bname} with the hypertree signature one layer "
                        f"{'short' if op == 'drop' else 'long'}: {text}. Indicator byte, R and FORS part unchanged.",
                        {"kind": "layer-count", "op": op, "layer": layer,
                         "layers_in_sig": LAYERS - 1 if op == "drop" else LAYERS + 1, "sig_len": len(sig)}))
    replays, rtries, rtext = grind_replay(key, bp["R"], bs)
    print(f"replay grind: {rtries} tries, {len(replays)} messages", flush=True)
    for q in replays:
        rs = q["s"]
        model_check_replay(m, key, q["msg"], bp["R"], rs)
        same = [w for w, ok in (("leaf_index", rs["leaf_index"] == bs["leaf_index"]),
                                ("layer4_leaf", rs["walk"][4][2] == bs["walk"][4][2]),
                                ("tree_index", rs["tree_index"] == bs["tree_index"])) if ok]
        rows.append(neg(f"neg-replay-{'+'.join(f.removeprefix('replay-') for f in q['fills'])}", "neg-replay",
                        q["msg"], S,
                        f"Signature of {bname} replayed unchanged with message {q['msg'].decode()!r} (replay counter "
                        f"{q['counter']}). Under the signature's R the new digest has: "
                        + "; ".join(rtext[f] for f in q["fills"])
                        + f". New {field_text(rs)} (base: tree field {bs['tree_field'].hex()}, leaf field "
                          f"{bs['leaf_field'].hex()}). The FORS digest changes too, so the signature must fail.",
                        {"kind": "replay", "counter": q["counter"], "same_as_base": same, "hits": q["hits"],
                         "fills": q["fills"]}, s=rs))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "vectors.base.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(", ", ": ")) + "\n")
    write_tsv(rows, os.path.join(out, "vectors.tsv"))
    counts = {}
    for r in rows:
        counts[r["class"]] = counts.get(r["class"], 0) + 1
    print(f"rows {len(rows)} {json.dumps(counts, sort_keys=True)} grind_tries {tries} replay_tries {rtries} "
          f"base {bname}", flush=True)


def model_check_replay(m, key, msg, R, s):
    M = key.head + msg
    assert m.H_msg_sl(R, key.pk_seed, key.sl_root, M) == s["digest"], f"{msg!r}: replay digest differs"
    fd, ti, li = m.slh_dsa_digest_message(R, key.pk_seed, key.sl_root, M)
    assert (fd, ti, li) == (s["fors_digest"], s["tree_index"], s["leaf_index"]), f"{msg!r}: replay split differs"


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
