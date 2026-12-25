#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room deterministic generator for TVS-000073 (TASK-116137).

Generates 1 key row (`kind: "key"`) and 54 `shrincs-vector/1` vector rows
under one fixed public test key, covering R4 FORS tree-index boundaries,
digest byte splits, single-byte signature mutations, and 208-byte FORS
authentication-path swaps:
  1. fors-boundary    (20 rows): index 0 and index 8191 for each of the 10 FORS trees
  2. fors-bytesplit   ( 2 rows): cross-byte 13-bit FORS digest extraction (empty & non-empty ctx)
  3. sig-mut-1byte    (30 rows): targeted single-byte flips across indicator, R,
                                 FORS sk/auth (all 10 trees), and hypertree WOTS-TW/XMSS
  4. sig-mut-swap208  ( 2 rows): exact 208-byte FORS auth-path swaps (tree 0<->1 and 0<->9)

Standard library only (Python 3.10+). Zero upstream code imported or copied.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path
from typing import Any

TVS_ID = "TVS-000073"
VECTOR_FORMAT = "shrincs-vector/1"
KEY_NAME = "tvs73-key-0"

# SHRINCS stateless SLH-DSA / FORS / FXMSS specification constants.
N = 16
SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
XMSS_LEAVES = 1 << SPHX_XMSS_HEIGHT  # 512
SPHX_FORS_HEIGHT = 13
FORS_LEAVES = 1 << SPHX_FORS_HEIGHT  # 8192
SPHX_FORS_COUNT = 10
FORS_DIGEST_SIZE = 17
FORS_TREE_SIG_SIZE = N * (SPHX_FORS_HEIGHT + 1)  # 224 bytes (16 sk + 208 auth)
FORS_AUTH_PATH_SIZE = N * SPHX_FORS_HEIGHT  # 208 bytes
FORS_SIGNATURE_SIZE = SPHX_FORS_COUNT * FORS_TREE_SIG_SIZE  # 2240 bytes
WOTS_TW_CHAIN_COUNT = 35
WOTS_TW_CHAIN_MAX = 15
WOTS_TW_SIG_SIZE = WOTS_TW_CHAIN_COUNT * N  # 560 bytes
XMSS_SIG_SIZE = WOTS_TW_SIG_SIZE + N * SPHX_XMSS_HEIGHT  # 704 bytes
HYPERTREE_SIG_SIZE = SPHX_LAYER_COUNT * XMSS_SIG_SIZE  # 3520 bytes
STATELESS_SIG_SIZE = 1 + N + FORS_SIGNATURE_SIZE + HYPERTREE_SIG_SIZE  # 5777 bytes

SPHX_TREE_INDEX_BITS = SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)  # 36
SPHX_DIGEST_TREE_INDEX_SIZE = 5
SPHX_DIGEST_LEAF_INDEX_SIZE = 2
FXMSS_HEIGHT = 255

# ADRS types
SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_FORS_TREE = 3
SL_FORS_ROOTS = 4
SL_WOTS_TW_PRF = 5
SL_FORS_PRF = 6
SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21


def seed_bytes(label: str, length: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < length:
        out.extend(hashlib.sha256(f"{TVS_ID}:{label}:{ctr}".encode("ascii")).digest())
        ctr += 1
    return bytes(out[:length])


def pack_adrs(h: int, idx: int, t: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return struct.pack(">BQBIII", h, idx, t, w1, w2, w3)


def base_2b(data: bytes, b: int, out_len: int) -> list[int]:
    """Big-endian bit-stream extraction into `out_len` b-bit unsigned integers."""
    in_idx = 0
    bits = 0
    total = 0
    mask = (1 << b) - 1
    out: list[int] = []
    for _ in range(out_len):
        while bits < b:
            total = (total << 8) | data[in_idx]
            in_idx += 1
            bits += 8
        bits -= b
        out.append((total >> bits) & mask)
    return out


def hmac_sha256_n(key: bytes, msg: bytes) -> bytes:
    b_key = key + bytes(64 - len(key))
    ipad = bytes(x ^ 0x36 for x in b_key)
    opad = bytes(x ^ 0x5C for x in b_key)
    return hashlib.sha256(opad + hashlib.sha256(ipad + msg).digest()).digest()[:N]


class CleanHasher:
    """Seeded SHA-256 tweakable hasher (pre-hashes pk_seed || 0^48 once)."""

    def __init__(self, pk_seed: bytes) -> None:
        assert len(pk_seed) == N
        self.pk_seed = pk_seed
        self._base = hashlib.sha256(pk_seed + bytes(48))

    def thash(self, adrs: bytes, msg: bytes) -> bytes:
        h = self._base.copy()
        h.update(adrs)
        h.update(msg)
        return h.digest()[:N]


def wots_tw_map_digest(digest: bytes) -> list[int]:
    assert len(digest) == N
    msg_digits = base_2b(digest, 4, 32)
    csum = sum(WOTS_TW_CHAIN_MAX - d for d in msg_digits)
    csum_bytes = ((csum << 4) & 0xFFFF).to_bytes(2, "big")
    csum_digits = base_2b(csum_bytes, 4, 3)
    return msg_digits + csum_digits


def wots_tw_pubkey_gen(h: CleanHasher, sk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    tips = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        node = h.thash(pack_adrs(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        for j in range(WOTS_TW_CHAIN_MAX):
            node = h.thash(pack_adrs(layer, tree, SL_WOTS_TW_HASH, kp, i, j), node)
        tips.extend(node)
    return h.thash(pack_adrs(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), bytes(tips))


def wots_tw_sign(h: CleanHasher, msg: bytes, sk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    idxs = wots_tw_map_digest(msg)
    sig = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        node = h.thash(pack_adrs(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        for j in range(idxs[i]):
            node = h.thash(pack_adrs(layer, tree, SL_WOTS_TW_HASH, kp, i, j), node)
        sig.extend(node)
    return bytes(sig)


def wots_tw_pubkey_from_sig(h: CleanHasher, sig: bytes, msg: bytes, layer: int, tree: int, kp: int) -> bytes:
    idxs = wots_tw_map_digest(msg)
    tips = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        node = sig[i * N : (i + 1) * N]
        for j in range(idxs[i], WOTS_TW_CHAIN_MAX):
            node = h.thash(pack_adrs(layer, tree, SL_WOTS_TW_HASH, kp, i, j), node)
        tips.extend(node)
    return h.thash(pack_adrs(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), bytes(tips))


def xmss_build(
    h: CleanHasher,
    sk_seed: bytes,
    layer: int,
    tree: int,
    cache: dict[tuple[int, int], list[list[bytes]]],
) -> list[list[bytes]]:
    key = (layer, tree)
    if key in cache:
        return cache[key]
    level = [wots_tw_pubkey_gen(h, sk_seed, layer, tree, kp) for kp in range(XMSS_LEAVES)]
    levels = [level]
    height = 0
    while len(level) > 1:
        height += 1
        level = [
            h.thash(pack_adrs(layer, tree, SL_XMSS_TREE, 0, height, idx), level[2 * idx] + level[2 * idx + 1])
            for idx in range(len(level) // 2)
        ]
        levels.append(level)
    cache[key] = levels
    return levels


def xmss_sign(
    h: CleanHasher,
    msg: bytes,
    sk_seed: bytes,
    kp: int,
    layer: int,
    tree: int,
    cache: dict[tuple[int, int], list[list[bytes]]],
) -> tuple[bytes, bytes]:
    levels = xmss_build(h, sk_seed, layer, tree, cache)
    sig = bytearray(wots_tw_sign(h, msg, sk_seed, layer, tree, kp))
    idx = kp
    for lvl in levels[:-1]:
        sig.extend(lvl[idx ^ 1])
        idx >>= 1
    return bytes(sig), levels[-1][0]


def xmss_pubkey_from_sig(h: CleanHasher, kp: int, sig: bytes, msg: bytes, layer: int, tree: int) -> bytes:
    wots_sig = sig[:WOTS_TW_SIG_SIZE]
    auth = sig[WOTS_TW_SIG_SIZE:]
    node = wots_tw_pubkey_from_sig(h, wots_sig, msg, layer, tree, kp)
    for k in range(SPHX_XMSS_HEIGHT):
        sib = auth[k * N : (k + 1) * N]
        parent = pack_adrs(layer, tree, SL_XMSS_TREE, 0, k + 1, kp >> (k + 1))
        node = h.thash(parent, sib + node) if ((kp >> k) & 1) else h.thash(parent, node + sib)
    return node


def fors_sign_clean(h: CleanHasher, fors_digest: bytes, sk_seed: bytes, layer: int, tree: int, kp: int) -> tuple[bytes, bytes]:
    index_set = base_2b(fors_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    sig = bytearray()
    roots = bytearray()
    for i, index in enumerate(index_set):
        base = i * FORS_LEAVES
        sk_leaf = h.thash(pack_adrs(layer, tree, SL_FORS_PRF, kp, 0, base + index), sk_seed)
        sig.extend(sk_leaf)
        level = []
        for j in range(FORS_LEAVES):
            sk_j = h.thash(pack_adrs(layer, tree, SL_FORS_PRF, kp, 0, base + j), sk_seed)
            level.append(h.thash(pack_adrs(layer, tree, SL_FORS_TREE, kp, 0, base + j), sk_j))
        cur_idx = index
        for height in range(1, SPHX_FORS_HEIGHT + 1):
            sig.extend(level[cur_idx ^ 1])
            offset = base >> height
            level = [
                h.thash(pack_adrs(layer, tree, SL_FORS_TREE, kp, height, offset + m), level[2 * m] + level[2 * m + 1])
                for m in range(len(level) // 2)
            ]
            cur_idx >>= 1
        roots.extend(level[0])
    pk = h.thash(pack_adrs(layer, tree, SL_FORS_ROOTS, kp, 0, 0), bytes(roots))
    return bytes(sig), pk


def fors_pubkey_from_sig_clean(h: CleanHasher, sig: bytes, fors_digest: bytes, layer: int, tree: int, kp: int) -> bytes:
    index_set = base_2b(fors_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    roots = bytearray()
    for i, index in enumerate(index_set):
        tsig = sig[i * FORS_TREE_SIG_SIZE : (i + 1) * FORS_TREE_SIG_SIZE]
        tree_index = i * FORS_LEAVES + index
        node = h.thash(pack_adrs(layer, tree, SL_FORS_TREE, kp, 0, tree_index), tsig[:N])
        for j in range(SPHX_FORS_HEIGHT):
            sib = tsig[N * (j + 1) : N * (j + 2)]
            parent = pack_adrs(layer, tree, SL_FORS_TREE, kp, j + 1, tree_index >> (j + 1))
            node = h.thash(parent, sib + node) if ((tree_index >> j) & 1) else h.thash(parent, node + sib)
        roots.extend(node)
    return h.thash(pack_adrs(layer, tree, SL_FORS_ROOTS, kp, 0, 0), bytes(roots))


def sf_root_unbal_d1(h: CleanHasher, sk_seed: bytes) -> bytes:
    """Compute sf_root for unbalanced depth-1 FXMSS (2 leaves: (254,0) and (254,1))."""
    def wots_c_pk(nh: int, ni: int) -> bytes:
        tips = bytearray()
        w1 = (0 << 24) | (1 << 16)
        for i in range(32):
            node = h.thash(pack_adrs(nh, ni, SF_WOTS_C_PRF, w1, i, 0), sk_seed)
            for j in range(15):
                node = h.thash(pack_adrs(nh, ni, SF_WOTS_C_HASH, 0, i, j), node)
            tips.extend(node)
        return h.thash(pack_adrs(nh, ni, SF_WOTS_C_PK, 0, 0, 0), bytes(tips))

    left = wots_c_pk(254, 0)
    right = wots_c_pk(254, 1)
    return h.thash(pack_adrs(255, 0, SF_FXMSS_TREE, 0, 0, 0), left + right)


def bind_stateless_msg(sf_root: bytes, ctx: bytes, message: bytes) -> bytes:
    return b"\x00" + bytes([len(ctx)]) + ctx + sf_root + message


def digest_stateless_clean(
    r: bytes, pk_seed: bytes, sl_root: bytes, bound_msg: bytes
) -> tuple[bytes, bytes, list[int], int, int]:
    inner = hashlib.sha256(r + pk_seed + sl_root + bound_msg).digest()
    full_digest = hashlib.sha256(r + pk_seed + inner + bytes(4)).digest()
    fors_digest = full_digest[:FORS_DIGEST_SIZE]
    fors_indices = base_2b(fors_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    tree_index = int.from_bytes(
        full_digest[FORS_DIGEST_SIZE : FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE], "big"
    ) % (1 << SPHX_TREE_INDEX_BITS)
    off = FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE
    leaf_index = int.from_bytes(full_digest[off : off + SPHX_DIGEST_LEAF_INDEX_SIZE], "big") % XMSS_LEAVES
    return full_digest, fors_digest, fors_indices, tree_index, leaf_index


def sign_stateless_clean(
    h: CleanHasher,
    sk_seed: bytes,
    sk_prf: bytes,
    sl_root: bytes,
    sf_root: bytes,
    message: bytes,
    ctx: bytes,
    xmss_cache: dict[tuple[int, int], list[list[bytes]]],
) -> tuple[bytes, dict[str, Any]]:
    bound = bind_stateless_msg(sf_root, ctx, message)
    r = hmac_sha256_n(sk_prf, h.pk_seed + bound)
    full_digest, fors_digest, fors_indices, tree_index, leaf_index = digest_stateless_clean(
        r, h.pk_seed, sl_root, bound
    )
    fors_sig, fors_pk = fors_sign_clean(h, fors_digest, sk_seed, 0, tree_index, leaf_index)
    ht_sig = bytearray()
    cur_msg = fors_pk
    ti = tree_index
    li = leaf_index
    for layer in range(SPHX_LAYER_COUNT):
        lsig, cur_msg = xmss_sign(h, cur_msg, sk_seed, li, layer, ti, xmss_cache)
        ht_sig.extend(lsig)
        li = ti % XMSS_LEAVES
        ti >>= SPHX_XMSS_HEIGHT
    assert cur_msg == sl_root
    sig = bytes([FXMSS_HEIGHT]) + r + fors_sig + bytes(ht_sig)
    assert len(sig) == STATELESS_SIG_SIZE
    meta = {
        "r": r.hex(),
        "h_msg_sl": full_digest.hex(),
        "fors_digest": fors_digest.hex(),
        "fors_indices": fors_indices,
        "tree_index": tree_index,
        "leaf_index": leaf_index,
        "fors_pubkey": fors_pk.hex(),
    }
    return sig, meta


def verify_stateless_clean(pubkey: bytes, message: bytes, ctx: bytes, sig: bytes) -> bool:
    if len(pubkey) != 3 * N or len(ctx) > 255 or len(sig) != STATELESS_SIG_SIZE or sig[0] != FXMSS_HEIGHT:
        return False
    pk_seed, sl_root, sf_root = pubkey[:N], pubkey[N : 2 * N], pubkey[2 * N : 3 * N]
    h = CleanHasher(pk_seed)
    r = sig[1 : 1 + N]
    fors_sig = sig[1 + N : 1 + N + FORS_SIGNATURE_SIZE]
    ht_sig = sig[1 + N + FORS_SIGNATURE_SIZE :]
    bound = bind_stateless_msg(sf_root, ctx, message)
    _, fors_digest, _, tree_index, leaf_index = digest_stateless_clean(r, pk_seed, sl_root, bound)
    cur = fors_pubkey_from_sig_clean(h, fors_sig, fors_digest, 0, tree_index, leaf_index)
    ti, li = tree_index, leaf_index
    for layer in range(SPHX_LAYER_COUNT):
        lsig = ht_sig[layer * XMSS_SIG_SIZE : (layer + 1) * XMSS_SIG_SIZE]
        cur = xmss_pubkey_from_sig(h, li, lsig, cur, layer, ti)
        li = ti % XMSS_LEAVES
        ti >>= SPHX_XMSS_HEIGHT
    return cur == sl_root


def find_boundary_message(
    sk_prf: bytes,
    pk_seed: bytes,
    sl_root: bytes,
    sf_root: bytes,
    ctx: bytes,
    prefix: str,
    predicate: Any,
) -> tuple[bytes, int]:
    """Deterministically find the smallest counter n whose H_msg_sl satisfies predicate."""
    for n in range(1_000_000):
        msg = f"{prefix}:{n}".encode("ascii")
        bound = bind_stateless_msg(sf_root, ctx, msg)
        r = hmac_sha256_n(sk_prf, pk_seed + bound)
        _, fors_digest, fors_indices, tree_index, leaf_index = digest_stateless_clean(r, pk_seed, sl_root, bound)
        if predicate(fors_digest, fors_indices, tree_index, leaf_index):
            return msg, n
    raise RuntimeError(f"Search exhausted for {prefix}")


def verify_mutation_diff(base_sig: bytes, mut_sig: bytes, expected_ranges: list[list[int]]) -> None:
    """Strictly verify exact changed byte ranges and unaffected bytes."""
    assert len(base_sig) == len(mut_sig) == STATELESS_SIG_SIZE
    in_ranges = set()
    for lo, hi in expected_ranges:
        assert 0 <= lo < hi <= STATELESS_SIG_SIZE
        in_ranges.update(range(lo, hi))
    for i in range(STATELESS_SIG_SIZE):
        if i not in in_ranges:
            assert base_sig[i] == mut_sig[i], f"Unexpected diff at unaffected offset {i}"
    if len(expected_ranges) == 1 and expected_ranges[0][1] - expected_ranges[0][0] == 1:
        pos = expected_ranges[0][0]
        assert base_sig[pos] != mut_sig[pos]
    elif len(expected_ranges) == 2:
        (a0, a1), (b0, b1) = expected_ranges
        assert (a1 - a0) == (b1 - b0) == FORS_AUTH_PATH_SIZE
        assert mut_sig[a0:a1] == base_sig[b0:b1]
        assert mut_sig[b0:b1] == base_sig[a0:a1]
        assert mut_sig[a0:a1] != base_sig[a0:a1]


def build_all_rows() -> list[dict[str, Any]]:
    seed48 = seed_bytes("master-seed48", 48)
    sk_seed, sk_prf, pk_seed = seed48[:16], seed48[16:32], seed48[32:48]
    sf_structure = bytes([0, 1])  # unbalanced depth 1 (fast deterministic keygen)
    h = CleanHasher(pk_seed)
    xmss_cache: dict[tuple[int, int], list[list[bytes]]] = {}
    sl_root = xmss_build(h, sk_seed, SPHX_LAYER_COUNT - 1, 0, xmss_cache)[-1][0]
    sf_root = sf_root_unbal_d1(h, sk_seed)
    pubkey = pk_seed + sl_root + sf_root

    rows: list[dict[str, Any]] = [
        {
            "format": VECTOR_FORMAT,
            "kind": "key",
            "key": KEY_NAME,
            "seed": seed48.hex(),
            "sf_structure": sf_structure.hex(),
            "pubkey": pubkey.hex(),
        }
    ]

    # ------------------------------------------------------------------
    # CLASS 1: 20 FORS boundary vectors (trees 0..9 at index 0 and 8191)
    # ------------------------------------------------------------------
    baseline_sig: bytes | None = None
    baseline_msg: bytes | None = None
    baseline_ctx: bytes = b""
    baseline_vid: str = ""

    for t in range(SPHX_FORS_COUNT):
        for tag, target_idx in [("min-0", 0), ("max-8191", FORS_LEAVES - 1)]:
            msg, ctr = find_boundary_message(
                sk_prf, pk_seed, sl_root, sf_root, b"",
                f"{TVS_ID}:fors-t{t}-{tag}",
                lambda _fd, idxs, _ti, _li, t=t, ti=target_idx: idxs[t] == ti,
            )
            sig, meta = sign_stateless_clean(h, sk_seed, sk_prf, sl_root, sf_root, msg, b"", xmss_cache)
            assert meta["fors_indices"][t] == target_idx
            assert verify_stateless_clean(pubkey, msg, b"", sig)
            vid = f"{TVS_ID}/c1-fors-t{t}-{tag}"
            if baseline_sig is None:
                baseline_sig = sig
                baseline_msg = msg
                baseline_vid = vid
            rows.append({
                "format": VECTOR_FORMAT,
                "id": vid,
                "class": "fors-boundary",
                "op": "verify",
                "key": KEY_NAME,
                "input": {
                    "pubkey": pubkey.hex(),
                    "message": msg.hex(),
                    "ctx": "",
                    "signature": sig.hex(),
                },
                "expected": {
                    "valid": True,
                    "target_tree": t,
                    "target_index": target_idx,
                    "search_counter": ctr,
                    **meta,
                },
            })

    assert baseline_sig is not None and baseline_msg is not None

    # ------------------------------------------------------------------
    # CLASS 2: 2 digest byte-split vectors (empty ctx + non-empty ctx)
    # ------------------------------------------------------------------
    def bytesplit_pred(fd: bytes, idxs: list[int], ti: int, li: int) -> bool:
        # Every byte of fors_digest non-zero, mixed high/low 13-bit values across
        # alternating trees, non-zero discarded 6 LSBs of byte 16, and non-zero ti/li.
        return (
            all(b != 0 and b != 0xFF for b in fd)
            and (fd[16] & 0x3F) != 0
            and sum(1 for x in idxs if x >= 4096) == 5
            and all(0 < x < 8191 for x in idxs)
            and ti > (1 << 32)
            and li > 0
        )

    for b_idx, ctx_b in [(0, b""), (1, b"TVS-000073-bytesplit")]:
        msg_bs, ctr_bs = find_boundary_message(
            sk_prf, pk_seed, sl_root, sf_root, ctx_b,
            f"{TVS_ID}:bytesplit-{b_idx}",
            bytesplit_pred,
        )
        sig_bs, meta_bs = sign_stateless_clean(h, sk_seed, sk_prf, sl_root, sf_root, msg_bs, ctx_b, xmss_cache)
        assert verify_stateless_clean(pubkey, msg_bs, ctx_b, sig_bs)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c2-bytesplit-{b_idx}",
            "class": "fors-bytesplit",
            "op": "verify",
            "key": KEY_NAME,
            "input": {
                "pubkey": pubkey.hex(),
                "message": msg_bs.hex(),
                "ctx": ctx_b.hex(),
                "signature": sig_bs.hex(),
            },
            "expected": {
                "valid": True,
                "search_counter": ctr_bs,
                "byte16_discarded_low6bits": bytes.fromhex(meta_bs["fors_digest"])[16] & 0x3F,
                **meta_bs,
            },
        })

    # ------------------------------------------------------------------
    # CLASS 3: 30 targeted single-byte mutations from baseline_sig
    # ------------------------------------------------------------------
    # Stateless layout: [0]=indicator(0xff), [1..17)=R, [17..2257)=10x224 FORS, [2257..5777)=5x704 HT
    single_mut_specs: list[tuple[str, int, int, str]] = [
        ("indicator-0", 0, 0x01, "indicator byte 0xff -> 0xfe"),
        ("r-first", 1, 0x80, "randomizer R byte 0"),
        ("r-last", 16, 0x01, "randomizer R byte 15"),
    ]
    # 10 FORS sk mutations (one per tree 0..9, alternating offset +0 and +15)
    for t in range(SPHX_FORS_COUNT):
        off = 17 + t * FORS_TREE_SIG_SIZE + (0 if t % 2 == 0 else 15)
        single_mut_specs.append((f"fors-t{t}-sk", off, 0x01, f"FORS tree {t} secret value byte {0 if t % 2 == 0 else 15}"))
    # 12 FORS auth-path mutations (all 10 trees + extra boundary levels on tree 0 & tree 9)
    auth_specs = [
        (0, 0, 0), (0, 12, 15),
        (1, 0, 7), (2, 3, 0), (3, 6, 8), (4, 9, 15),
        (5, 12, 0), (6, 1, 4), (7, 5, 11), (8, 10, 2),
        (9, 0, 0), (9, 12, 15),
    ]
    for t, lvl, b_off in auth_specs:
        off = 17 + t * FORS_TREE_SIG_SIZE + N + lvl * N + b_off
        single_mut_specs.append((f"fors-t{t}-auth-l{lvl}", off, 0x40, f"FORS tree {t} auth level {lvl} byte {b_off}"))
    # 5 hypertree mutations (WOTS-TW & XMSS auth across layers 0, 2, 4)
    ht_base = 1 + N + FORS_SIGNATURE_SIZE  # 2257
    single_mut_specs.extend([
        ("ht-l0-wots-start", ht_base + 0, 0x01, "Hypertree layer 0 WOTS-TW chain 0 byte 0"),
        ("ht-l2-wots-mid", ht_base + 2 * XMSS_SIG_SIZE + 17 * N + 3, 0x08, "Hypertree layer 2 WOTS-TW chain 17 byte 3"),
        ("ht-l4-wots-end", ht_base + 4 * XMSS_SIG_SIZE + WOTS_TW_SIG_SIZE - 1, 0x80, "Hypertree layer 4 WOTS-TW last byte"),
        ("ht-l0-xmss-auth", ht_base + WOTS_TW_SIG_SIZE, 0x02, "Hypertree layer 0 XMSS auth level 0 byte 0"),
        ("ht-l4-xmss-auth-end", STATELESS_SIG_SIZE - 1, 0x01, "Hypertree layer 4 XMSS auth final byte"),
    ])
    assert len(single_mut_specs) == 30

    for m_i, (mname, off, mask, desc) in enumerate(single_mut_specs):
        mb = bytearray(baseline_sig)
        mb[off] ^= mask
        mut_sig = bytes(mb)
        ranges = [[off, off + 1]]
        verify_mutation_diff(baseline_sig, mut_sig, ranges)
        assert not verify_stateless_clean(pubkey, baseline_msg, baseline_ctx, mut_sig)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c3-mut1b-{m_i:02d}-{mname}",
            "class": "sig-mut-1byte",
            "op": "verify",
            "key": KEY_NAME,
            "base_vector_id": baseline_vid,
            "mutation": {
                "kind": "single_byte_xor",
                "description": desc,
                "offset": off,
                "xor_mask": mask,
                "changed_ranges": ranges,
                "changed_byte_count": 1,
                "unchanged_byte_count": STATELESS_SIG_SIZE - 1,
            },
            "input": {
                "pubkey": pubkey.hex(),
                "message": baseline_msg.hex(),
                "ctx": "",
                "signature": mut_sig.hex(),
            },
            "expected": {
                "valid": False,
            },
        })

    # ------------------------------------------------------------------
    # CLASS 4: 2 exact 208-byte FORS auth-path swap mutations (0<->1, 0<->9)
    # ------------------------------------------------------------------
    swap_pairs = [(0, 1), (0, 9)]
    for s_i, (ta, tb) in enumerate(swap_pairs):
        off_a = 17 + ta * FORS_TREE_SIG_SIZE + N
        off_b = 17 + tb * FORS_TREE_SIG_SIZE + N
        mb = bytearray(baseline_sig)
        slice_a = bytes(mb[off_a : off_a + FORS_AUTH_PATH_SIZE])
        slice_b = bytes(mb[off_b : off_b + FORS_AUTH_PATH_SIZE])
        mb[off_a : off_a + FORS_AUTH_PATH_SIZE] = slice_b
        mb[off_b : off_b + FORS_AUTH_PATH_SIZE] = slice_a
        mut_sig = bytes(mb)
        ranges = [[off_a, off_a + FORS_AUTH_PATH_SIZE], [off_b, off_b + FORS_AUTH_PATH_SIZE]]
        verify_mutation_diff(baseline_sig, mut_sig, ranges)
        assert not verify_stateless_clean(pubkey, baseline_msg, baseline_ctx, mut_sig)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c4-swap208-{s_i:02d}-t{ta}-t{tb}",
            "class": "sig-mut-swap208",
            "op": "verify",
            "key": KEY_NAME,
            "base_vector_id": baseline_vid,
            "mutation": {
                "kind": "swap_fors_auth_paths",
                "description": f"Swap 208-byte FORS auth paths of tree {ta} [{off_a},{off_a+208}) and tree {tb} [{off_b},{off_b+208})",
                "tree_a": ta,
                "tree_b": tb,
                "range_length": FORS_AUTH_PATH_SIZE,
                "changed_ranges": ranges,
                "changed_byte_count": 2 * FORS_AUTH_PATH_SIZE,
                "unchanged_byte_count": STATELESS_SIG_SIZE - 2 * FORS_AUTH_PATH_SIZE,
            },
            "input": {
                "pubkey": pubkey.hex(),
                "message": baseline_msg.hex(),
                "ctx": "",
                "signature": mut_sig.hex(),
            },
            "expected": {
                "valid": False,
            },
        })

    # 1 key row + 54 vector rows
    assert len(rows) == 55
    return rows


def shard_for_row(row: dict[str, Any], idx: int) -> str:
    if row.get("kind") == "key":
        return "vectors.jsonl"
    cls = row["class"]
    if cls == "fors-boundary":
        return "vectors.jsonl" if row["expected"]["target_tree"] < 6 else "vectors-boundary-2.jsonl"
    if cls == "fors-bytesplit":
        return "vectors-boundary-2.jsonl"
    if cls == "sig-mut-1byte":
        # 30 single-byte mutations split 16 + 14
        m_num = int(row["id"].split("/")[1].split("-")[2])
        return "vectors-mut-a.jsonl" if m_num < 16 else "vectors-mut-b.jsonl"
    return "vectors-mut-b.jsonl"


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate sharded TVS-000073 JSONL files deterministically.")
    ap.add_argument(
        "-o",
        "--out-dir",
        default=str(Path(__file__).resolve().parent),
        help="Output directory for vectors.jsonl and vectors-*.jsonl shards",
    )
    args = ap.parse_args()
    rows = build_all_rows()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    grouped: dict[str, list[dict[str, Any]]] = {}
    for i, row in enumerate(rows):
        grouped.setdefault(shard_for_row(row, i), []).append(row)
    shard_names = ["vectors.jsonl", "vectors-boundary-2.jsonl", "vectors-mut-a.jsonl", "vectors-mut-b.jsonl"]
    total_vecs = 0
    for fname in shard_names:
        part = grouped[fname]
        p = out_dir / fname
        with p.open("w", encoding="utf-8", newline="\n") as f:
            for row in part:
                f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
        raw = p.read_bytes()
        assert len(raw) <= 262144, f"{fname} exceeds 262144B: {len(raw)}"
        n_v = sum(1 for r in part if r.get("kind") != "key")
        total_vecs += n_v
        print(f"SHARD {fname}: {len(part)} lines ({n_v} vectors), {len(raw)} bytes, SHA-256 {hashlib.sha256(raw).hexdigest()}")
    assert total_vecs == 54
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
