#!/usr/bin/env python3
"""Clean-room stdlib-only model of the BIP 363 / PR 6 SHRINCS stateful verifier.

Written from the specification equations in bip-0363.md (commit 19e39029f73f)
and src/crypto/shrincs.cpp (commit 99618baa373e). Does not import, build, or
execute any upstream or other-contributor code.

Usage:
  python3 -I check_l370_isolation.py
      Generate and verify 4 synthetic custom-root negative vectors (widths 1-4)
      that fail only at the line 370 leaf_index range gate and verify true if
      line 370 is deleted.

  python3 -I check_l370_isolation.py <shrincs_vectors.json> [pq_script_assets.json]
      Also replay all stateful rows of shrincs_vectors.json, all 4,502 byte-flip
      mutations of reference_vectors (4,494 stateful + 8 turning stateless), and
      (if given) scan pq_script_assets.json.

  python3 -I check_l370_isolation.py --dump-vectors <output.json>
      Write the 4 synthetic custom-root negative vectors as JSON.
"""

import hashlib
import json
import struct
import sys

N = 16
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 32
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CONSTANT_SUM = 240
WOTS_C_CHAINS_SIZE = WOTS_C_CHAIN_COUNT * N
WOTS_CHAIN_MAX = 15
PUBKEY_SIZE = 48
CONTEXT_SIZE_MAX = 255

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_GRIND = 22


def pack_adrs(
    height: int,
    index: int,
    adrs_type: int,
    w1: int = 0,
    w2: int = 0,
    w3: int = 0,
) -> bytes:
    return struct.pack(">BQBIII", height, index, adrs_type, w1, w2, w3)


def sha256_trunc(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()[:N]


class SeededHasher:
    def __init__(self, pk_seed: bytes) -> None:
        if len(pk_seed) != N:
            raise ValueError("pk_seed must be 16 bytes")
        self._prefix = pk_seed + b"\x00" * (64 - N)

    def tweaked(self, adrs: bytes, inp: bytes) -> bytes:
        return sha256_trunc(self._prefix + adrs + inp)

    def grind(self, height: int, index: int, digest: bytes, counter: int) -> bytes:
        if len(digest) != 32:
            raise ValueError("digest must be 32 bytes")
        head10 = struct.pack(">BQB", height, index, SF_WOTS_C_GRIND)
        tail10 = b"\x00" * 8 + struct.pack(">H", counter)
        return sha256_trunc(self._prefix + head10 + digest + tail10)

    def parent(
        self,
        height: int,
        index: int,
        node: bytes,
        sibling: bytes,
        is_right: bool,
    ) -> bytes:
        both = (sibling + node) if is_right else (node + sibling)
        return self.tweaked(pack_adrs(height, index, SF_FXMSS_TREE), both)


def signature_size(indicator: int) -> int:
    if indicator == FXMSS_HEIGHT:
        return 5777
    depth = FXMSS_HEIGHT - indicator
    width = (min(depth, FXMSS_INDEX_BITS) + 7) // 8
    return 1 + N + width + 2 + WOTS_C_CHAINS_SIZE + depth * N


def verify_stateful(
    msg: bytes,
    sig: bytes,
    ctx: bytes,
    pubkey: bytes,
    *,
    enforce_l370: bool = True,
):
    """Return (verdict_or_None, stage, details) for stateful inputs."""
    if len(pubkey) != PUBKEY_SIZE:
        return False, "pubkey_size", {}
    if len(ctx) > CONTEXT_SIZE_MAX:
        return False, "ctx_size", {}
    if not sig:
        return False, "empty_sig", {}
    indicator = sig[0]
    if indicator == FXMSS_HEIGHT:
        return None, "stateless", {}
    expected = signature_size(indicator)
    if len(sig) != expected:
        return False, "sig_size", {"actual": len(sig), "expected": expected}

    pk_seed = pubkey[:N]
    sl_root = pubkey[N : 2 * N]
    sf_root = pubkey[2 * N : 3 * N]
    r_val = sig[1 : 1 + N]
    leaf_height = indicator
    leaf_depth = FXMSS_HEIGHT - leaf_height
    leaf_index_size = (min(leaf_depth, FXMSS_INDEX_BITS) + 7) // 8
    leaf_index = int.from_bytes(sig[1 + N : 1 + N + leaf_index_size], "big")

    if enforce_l370 and leaf_depth < FXMSS_INDEX_BITS and leaf_index >= (1 << leaf_depth):
        return (
            False,
            "l370_range_gate",
            {"leaf_depth": leaf_depth, "leaf_index": leaf_index, "bound": 1 << leaf_depth},
        )

    fxmss_sig = sig[1 + N + leaf_index_size :]
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    ctx_enc = bytes([0, len(ctx)]) + ctx
    inner = hashlib.sha256(r_val + pk_seed + sf_root + leaf + ctx_enc + sl_root + msg).digest()
    msg_digest = hashlib.sha256(r_val + pk_seed + inner + leaf).digest()

    hasher = SeededHasher(pk_seed)
    counter = struct.unpack(">H", fxmss_sig[:2])[0]
    hashed = hasher.grind(leaf_height, leaf_index, msg_digest, counter)
    nibbles = [b >> 4 if k % 2 == 0 else b & 0x0F for b in hashed for k in (0, 1)]
    digit_sum = sum(nibbles)
    if digit_sum != WOTS_C_CONSTANT_SUM:
        return (
            False,
            "wots_c_sum",
            {"digit_sum": digit_sum, "leaf_depth": leaf_depth, "leaf_index": leaf_index},
        )

    chains = fxmss_sig[2 : 2 + WOTS_C_CHAINS_SIZE]
    wots_pk_parts = []
    for i in range(WOTS_C_CHAIN_COUNT):
        node = chains[i * N : (i + 1) * N]
        for j in range(nibbles[i], WOTS_CHAIN_MAX):
            node = hasher.tweaked(pack_adrs(leaf_height, leaf_index, SF_WOTS_C_HASH, 0, i, j), node)
        wots_pk_parts.append(node)
    node = hasher.tweaked(pack_adrs(leaf_height, leaf_index, SF_WOTS_C_PK), b"".join(wots_pk_parts))

    auth = fxmss_sig[2 + WOTS_C_CHAINS_SIZE :]
    for level in range(leaf_depth):
        anc = 0 if level >= 64 else (leaf_index >> level)
        node = hasher.parent(
            leaf_height + level + 1,
            anc >> 1,
            node,
            auth[level * N : (level + 1) * N],
            bool(anc & 1),
        )

    root_idx = 0 if leaf_depth >= 64 else (leaf_index >> leaf_depth)
    if node == sf_root:
        return True, "ok", {"leaf_depth": leaf_depth, "leaf_index": leaf_index, "root_idx": root_idx}
    return False, "root_mismatch", {"leaf_depth": leaf_depth, "leaf_index": leaf_index, "root_idx": root_idx}


def build_isolating_vector(depth: int, leaf_index: int) -> dict:
    """Construct a custom-root negative vector that fails only at line 370."""
    leaf_height = FXMSS_HEIGHT - depth
    width = (min(depth, FXMSS_INDEX_BITS) + 7) // 8
    pk_seed = hashlib.sha256(f"seed-{depth}-{leaf_index}".encode()).digest()[:N]
    sl_root = hashlib.sha256(f"sl-{depth}-{leaf_index}".encode()).digest()[:N]
    r_val = hashlib.sha256(f"R-{depth}-{leaf_index}".encode()).digest()[:N]
    msg = bytes(range(32))
    ctx = b""

    hasher = SeededHasher(pk_seed)
    sk_chains = [
        hashlib.sha256(f"sk-{depth}-{leaf_index}-{i}".encode()).digest()[:N]
        for i in range(WOTS_C_CHAIN_COUNT)
    ]
    pk_chains = []
    for i in range(WOTS_C_CHAIN_COUNT):
        node = sk_chains[i]
        for j in range(WOTS_CHAIN_MAX):
            node = hasher.tweaked(pack_adrs(leaf_height, leaf_index, SF_WOTS_C_HASH, 0, i, j), node)
        pk_chains.append(node)
    leaf_node = hasher.tweaked(pack_adrs(leaf_height, leaf_index, SF_WOTS_C_PK), b"".join(pk_chains))

    auth_nodes = [
        hashlib.sha256(f"auth-{depth}-{leaf_index}-{lvl}".encode()).digest()[:N]
        for lvl in range(depth)
    ]
    cur = leaf_node
    for lvl in range(depth):
        anc = leaf_index >> lvl
        cur = hasher.parent(leaf_height + lvl + 1, anc >> 1, cur, auth_nodes[lvl], bool(anc & 1))
    sf_root = cur
    pubkey = pk_seed + sl_root + sf_root

    leaf_bytes = struct.pack(">BQ", leaf_height, leaf_index)
    ctx_enc = bytes([0, len(ctx)]) + ctx
    inner = hashlib.sha256(r_val + pk_seed + sf_root + leaf_bytes + ctx_enc + sl_root + msg).digest()
    msg_digest = hashlib.sha256(r_val + pk_seed + inner + leaf_bytes).digest()

    found_counter = None
    found_nibbles = None
    for ctr in range(65536):
        h = hasher.grind(leaf_height, leaf_index, msg_digest, ctr)
        nibs = [b >> 4 if k % 2 == 0 else b & 0x0F for b in h for k in (0, 1)]
        if sum(nibs) == WOTS_C_CONSTANT_SUM:
            found_counter = ctr
            found_nibbles = nibs
            break
    if found_counter is None or found_nibbles is None:
        raise RuntimeError("No grinding counter found in 0..65535")

    sig_chains = []
    for i in range(WOTS_C_CHAIN_COUNT):
        node = sk_chains[i]
        for j in range(found_nibbles[i]):
            node = hasher.tweaked(pack_adrs(leaf_height, leaf_index, SF_WOTS_C_HASH, 0, i, j), node)
        sig_chains.append(node)

    sig = (
        bytes([leaf_height])
        + r_val
        + leaf_index.to_bytes(width, "big")
        + struct.pack(">H", found_counter)
        + b"".join(sig_chains)
        + b"".join(auth_nodes)
    )
    with_l370 = verify_stateful(msg, sig, ctx, pubkey, enforce_l370=True)
    without_l370 = verify_stateful(msg, sig, ctx, pubkey, enforce_l370=False)
    return {
        "pubkey": pubkey.hex(),
        "msg": msg.hex(),
        "ctx": ctx.hex(),
        "sig": sig.hex(),
        "valid": False,
        "comment": (
            f"synthetic custom-root line-370 isolator: depth {depth}, width {width}, "
            f"leaf_index 0x{leaf_index:x} (2^{depth}), counter {found_counter}, "
            f"off-tree root index {without_l370[2].get('root_idx')}"
        ),
        "depth": depth,
        "width": width,
        "leaf_index": leaf_index,
        "counter": found_counter,
        "sig_len": len(sig),
        "sig_sha256": hashlib.sha256(sig).hexdigest(),
        "with_l370": list(with_l370[:2]),
        "without_l370": list(without_l370[:2]),
        "root_idx_without_l370": without_l370[2].get("root_idx"),
    }


def replay_vectors(vec_path: str) -> None:
    with open(vec_path, "r", encoding="utf-8") as fh:
        vecs = json.load(fh)
    stateful = 0
    mismatches_normal = 0
    mismatches_deleted = 0
    l370_rows = []
    for i, v in enumerate(vecs):
        pk = bytes.fromhex(v["pubkey"])
        msg = bytes.fromhex(v["msg"])
        ctx = bytes.fromhex(v["ctx"])
        sig = bytes.fromhex(v["sig"])
        exp = v["valid"]
        ok_n, stage_n, det_n = verify_stateful(msg, sig, ctx, pk, enforce_l370=True)
        if ok_n is None:
            continue
        stateful += 1
        ok_d, stage_d, det_d = verify_stateful(msg, sig, ctx, pk, enforce_l370=False)
        if ok_n != exp:
            mismatches_normal += 1
        if ok_d != exp:
            mismatches_deleted += 1
        if stage_n == "l370_range_gate":
            l370_rows.append((i, det_n, stage_d, det_d))

    flips_total = 0
    flips_stateful = 0
    flips_turn_stateless = 0
    flips_l370 = []
    flips_accept_without_l370 = 0
    for i, v in enumerate(vecs):
        if not v["valid"]:
            continue
        sig = bytes.fromhex(v["sig"])
        if sig[0] == FXMSS_HEIGHT:
            continue
        pk = bytes.fromhex(v["pubkey"])
        msg = bytes.fromhex(v["msg"])
        ctx = bytes.fromhex(v["ctx"])
        pos = 0
        while pos < len(sig):
            bad = bytearray(sig)
            bad[pos] ^= 1 << (pos % 8)
            flips_total += 1
            ok_n, stage_n, det_n = verify_stateful(msg, bytes(bad), ctx, pk, enforce_l370=True)
            if ok_n is None:
                flips_turn_stateless += 1
            else:
                flips_stateful += 1
            if stage_n == "l370_range_gate":
                ok_d, stage_d, det_d = verify_stateful(msg, bytes(bad), ctx, pk, enforce_l370=False)
                flips_l370.append((i, pos, det_n, stage_d, det_d))
                if ok_d:
                    flips_accept_without_l370 += 1
            pos += 1 if pos < 32 else 7

    print(
        f"shrincs_vectors.json: {len(vecs)} total, {stateful} stateful, "
        f"normal_mismatches={mismatches_normal}, no_l370_mismatches={mismatches_deleted}"
    )
    print(f"  rows hitting L370: {len(l370_rows)}")
    for row in l370_rows:
        print(f"    row {row[0]}: with_L370={row[1]} -> without_L370={row[2]} {row[3]}")
    print(
        f"  reference_vectors byte-flip loop: {flips_total} total flips "
        f"({flips_stateful} staying stateful, {flips_turn_stateless} turning stateless via 254->255), "
        f"{len(flips_l370)} hitting L370, {flips_accept_without_l370} accepted without L370"
    )
    for hit in flips_l370:
        print(f"    row {hit[0]} pos={hit[1]}: with_L370={hit[2]} -> without_L370={hit[3]} {hit[4]}")


def scan_pq_assets(assets_path: str) -> None:
    with open(assets_path, "r", encoding="utf-8") as fh:
        rows = json.load(fh)

    def walk(obj):
        if isinstance(obj, str) and 1096 <= len(obj) <= 11556 and len(obj) % 2 == 0:
            try:
                yield bytes.fromhex(obj)
            except ValueError:
                return
        elif isinstance(obj, list):
            for x in obj:
                yield from walk(x)
        elif isinstance(obj, dict):
            for x in obj.values():
                yield from walk(x)

    exact_sigs = 0
    exact_entries = set()
    plus1_sigs = 0
    plus1_entries = set()
    depths = set()
    exact_indices = set()
    plus1_indices = set()
    oob = 0
    for i, row in enumerate(rows):
        for b in walk(row):
            ind = b[0]
            if ind < FXMSS_HEIGHT:
                exp = signature_size(ind)
                if len(b) in (exp, exp + 1):
                    depth = FXMSS_HEIGHT - ind
                    width = (min(depth, FXMSS_INDEX_BITS) + 7) // 8
                    idx = int.from_bytes(b[17 : 17 + width], "big")
                    depths.add(depth)
                    if len(b) == exp:
                        exact_sigs += 1
                        exact_entries.add(i)
                        exact_indices.add(idx)
                    else:
                        plus1_sigs += 1
                        plus1_entries.add(i)
                        plus1_indices.add(idx)
                    if depth < FXMSS_INDEX_BITS and idx >= (1 << depth):
                        oob += 1
    print(
        f"pq_script_assets.json: {len(rows)} entries, {exact_sigs + plus1_sigs} stateful SHRINCS "
        f"witness signatures ({exact_sigs} exact-length in {len(exact_entries)} entries, idx={sorted(exact_indices)}; "
        f"{plus1_sigs} with 1-byte hash type in {len(plus1_entries)} entries, idx={sorted(plus1_indices)}), "
        f"depths={sorted(depths)}, l370_oob={oob}"
    )


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--dump-vectors":
        out = [build_isolating_vector(d, idx) for d, idx in [(3, 8), (9, 512), (17, 1 << 17), (31, 1 << 31)]]
        for res in out:
            assert res["with_l370"] == [False, "l370_range_gate"]
            assert res["without_l370"] == [True, "ok"]
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)
            fh.write("\n")
        print(f"Wrote {len(out)} synthetic isolating vectors to {sys.argv[2]}")
        return

    if len(sys.argv) >= 2:
        replay_vectors(sys.argv[1])
    if len(sys.argv) >= 3:
        scan_pq_assets(sys.argv[2])
    print("Synthetic custom-root isolating negative vectors:")
    for depth, leaf_index in [(3, 8), (9, 512), (17, 1 << 17), (31, 1 << 31)]:
        res = build_isolating_vector(depth, leaf_index)
        assert res["with_l370"] == [False, "l370_range_gate"]
        assert res["without_l370"] == [True, "ok"]
        assert res["root_idx_without_l370"] == (leaf_index >> depth)
        print(
            f"  depth={res['depth']:2d} width={res['width']} idx=0x{res['leaf_index']:x} "
            f"ctr={res['counter']} len={res['sig_len']} "
            f"with_L370={res['with_l370']} without_L370={res['without_l370']} "
            f"root_idx={res['root_idx_without_l370']} pk={res['pubkey']} sig_sha256={res['sig_sha256']}"
        )


if __name__ == "__main__":
    main()
