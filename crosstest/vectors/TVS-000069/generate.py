# MIT License - Clean-room generator and 3-model differential verifier for TVS-000069.
# Python 3 stdlib only (no upstream or contributor code imported or executed).
"""MIT clean-room generator and 3-model differential verifier for TVS-000069.

Implements three independent clean-room verification and digest-reduction models
mirroring the exact R4 pinned sources:
  - Model A (spec_bip_impl):   SHRINCS/shrincs-bip @ aba7b302fbd97059a52f06c3feb2acde9d3f56e0
  - Model B (cpp_net_node):    shrincsnet/bitcoin-dev @ d8b78453361927175ce9c3c4465bd9294659f26a
  - Model C (rust_net_wallet): shrincsnet/bdk-dev @ 88a2202a87c4cce92db474c5c0c4997ada2d4cab

Usage:
  python3 crosstest/vectors/TVS-000069/generate.py --out crosstest/vectors/TVS-000069/vectors.jsonl
  python3 crosstest/vectors/TVS-000069/generate.py --out /tmp/v.jsonl --check-colab <4way-diff-vectors.json>
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import struct
from pathlib import Path

# ---------------------------------------------------------------------------
# R4 SHRINCS Stateless Constants
# ---------------------------------------------------------------------------
N = 16
FXMSS_HEIGHT = 255
PUBKEY_SIZE = 48
MAX_CONTEXT_SIZE = 255

SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
XMSS_LEAVES = 1 << SPHX_XMSS_HEIGHT  # 512

SPHX_FORS_HEIGHT = 13
FORS_LEAVES = 1 << SPHX_FORS_HEIGHT  # 8192
SPHX_FORS_COUNT = 10

WOTS_TW_CHAIN_BITS = 4
WOTS_CHAIN_MAX = (1 << WOTS_TW_CHAIN_BITS) - 1  # 15
WOTS_TW_CHAIN_COUNT1 = 32
WOTS_TW_CHECKSUM_MAX = WOTS_TW_CHAIN_COUNT1 * WOTS_CHAIN_MAX  # 480
WOTS_TW_CHAIN_COUNT2 = 3
WOTS_TW_CHAIN_COUNT = WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2  # 35
WOTS_TW_CHAINS_SIZE = WOTS_TW_CHAIN_COUNT * N  # 560

SPHX_XMSS_SIGNATURE_SIZE = WOTS_TW_CHAINS_SIZE + N * SPHX_XMSS_HEIGHT  # 704
HYPERTREE_SIGNATURE_SIZE = SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE  # 3520
FORS_DIGEST_SIZE = (SPHX_FORS_COUNT * SPHX_FORS_HEIGHT + 7) // 8  # 17
FORS_SIGNATURE_SIZE = N * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)  # 2240

SPHX_TREE_INDEX_BITS = SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)  # 36
SPHX_DIGEST_TREE_INDEX_SIZE = (SPHX_TREE_INDEX_BITS + 7) // 8  # 5
SPHX_DIGEST_LEAF_INDEX_SIZE = (SPHX_XMSS_HEIGHT + 7) // 8  # 2
SPHX_DIGEST_PREFIX_SIZE = (
    FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE + SPHX_DIGEST_LEAF_INDEX_SIZE
)  # 24

SPHX_SIGNATURE_SIZE = N + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE  # 5776
SHRINCS_SL_SIGNATURE_SIZE = 1 + SPHX_SIGNATURE_SIZE  # 5777

# Stateless ADRS types
SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_FORS_TREE = 3
SL_FORS_ROOTS = 4
SL_WOTS_TW_PRF = 5
SL_FORS_PRF = 6

VECTOR_FORMAT = "shrincs-vector/1"
TVS_ID = "TVS-000069"


# ---------------------------------------------------------------------------
# Core Primitives (MIT clean-room, stdlib only)
# ---------------------------------------------------------------------------
def pack_adrs(
    height: int,
    index: int,
    adrs_type: int,
    word1: int = 0,
    word2: int = 0,
    word3: int = 0,
) -> bytes:
    return struct.pack(">BQBIII", height, index, adrs_type, word1, word2, word3)


class PkMidstate:
    """Caches SHA-256 midstate after pk_seed || 0^48 (one 64-byte SHA-256 block)."""

    def __init__(self, pk_seed: bytes) -> None:
        assert len(pk_seed) == N
        self.pk_seed = pk_seed
        self._base = hashlib.sha256(pk_seed + b"\x00" * 48)

    def th(self, adrs: bytes, msg: bytes) -> bytes:
        h = self._base.copy()
        h.update(adrs)
        h.update(msg)
        return h.digest()[:N]

    def prf(self, sk_seed: bytes, adrs: bytes) -> bytes:
        return self.th(adrs, sk_seed)


def prf_msg_sl(sk_prf: bytes, opt_rand: bytes, msg: bytes) -> bytes:
    return hmac.new(sk_prf, opt_rand + msg, hashlib.sha256).digest()[:N]


def h_msg_sl(r: bytes, pk_seed: bytes, sl_root: bytes, msg: bytes) -> bytes:
    inner = hashlib.sha256(r + pk_seed + sl_root + msg).digest()
    return hashlib.sha256(r + pk_seed + inner + b"\x00\x00\x00\x00").digest()


def base_2b(x: bytes, b: int, out_len: int) -> list[int]:
    out: list[int] = []
    pos = 0
    bits = 0
    total = 0
    for _ in range(out_len):
        while bits < b:
            total = (total << 8) + (x[pos] if pos < len(x) else 0)
            pos += 1
            bits += 8
        bits -= b
        out.append(total >> bits)
        total &= (1 << bits) - 1
    return out


# ---------------------------------------------------------------------------
# Three Independent Clean-Room Digest-Reduction + Layer-Derivation Models
# ---------------------------------------------------------------------------
def _layer_records(tree_index: int, leaf_index: int) -> list[dict]:
    layers: list[dict] = []
    ti = tree_index
    li = leaf_index
    for j in range(SPHX_LAYER_COUNT):
        wots_pk_adrs = pack_adrs(j, ti, SL_WOTS_TW_PK, li, 0, 0)
        xmss_root_adrs = pack_adrs(
            j, ti, SL_XMSS_TREE, 0, SPHX_XMSS_HEIGHT, li >> SPHX_XMSS_HEIGHT
        )
        layers.append(
            {
                "layer": j,
                "tree_address": ti,
                "keypair_index": li,
                "wots_tw_pk_adrs": wots_pk_adrs.hex(),
                "xmss_root_adrs": xmss_root_adrs.hex(),
            }
        )
        li = ti & (XMSS_LEAVES - 1)
        ti >>= SPHX_XMSS_HEIGHT
    return layers


def reduce_digest_spec_bip(digest: bytes) -> dict:
    """Model A: mirrors SHRINCS.md / impl/shrincs.py (big-endian int modulo)."""
    assert len(digest) == 32
    fors_digest = digest[:FORS_DIGEST_SIZE]
    tree_raw = int.from_bytes(
        digest[FORS_DIGEST_SIZE : FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE], "big"
    )
    leaf_raw = int.from_bytes(
        digest[FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE : SPHX_DIGEST_PREFIX_SIZE], "big"
    )
    tree_index = tree_raw % (1 << SPHX_TREE_INDEX_BITS)
    leaf_index = leaf_raw % (1 << SPHX_XMSS_HEIGHT)
    layers: list[dict] = []
    ti, li = tree_index, leaf_index
    for j in range(SPHX_LAYER_COUNT):
        layers.append(
            {
                "layer": j,
                "tree_address": ti,
                "keypair_index": li,
                "wots_tw_pk_adrs": pack_adrs(j, ti, SL_WOTS_TW_PK, li, 0, 0).hex(),
                "xmss_root_adrs": pack_adrs(
                    j, ti, SL_XMSS_TREE, 0, SPHX_XMSS_HEIGHT, li >> SPHX_XMSS_HEIGHT
                ).hex(),
            }
        )
        li = ti % (1 << SPHX_XMSS_HEIGHT)
        ti >>= SPHX_XMSS_HEIGHT
    return {
        "fors_digest": fors_digest.hex(),
        "raw_tree_index_40b": tree_raw,
        "discarded_tree_nibble": tree_raw >> SPHX_TREE_INDEX_BITS,
        "tree_index": tree_index,
        "raw_leaf_index_16b": leaf_raw,
        "discarded_leaf_high7": leaf_raw >> SPHX_XMSS_HEIGHT,
        "leaf_index": leaf_index,
        "unused_tail_8b": digest[SPHX_DIGEST_PREFIX_SIZE:].hex(),
        "layers": layers,
    }


def reduce_digest_cpp_node(digest: bytes) -> dict:
    """Model B: mirrors shrincsnet/bitcoin-dev src/crypto/shrincs.cpp:280-290, 217-221."""
    assert len(digest) == 32
    tree_raw = 0
    for i in range(SPHX_DIGEST_TREE_INDEX_SIZE):
        tree_raw = (tree_raw << 8) | digest[FORS_DIGEST_SIZE + i]
    tree_index = tree_raw & ((1 << SPHX_TREE_INDEX_BITS) - 1)
    leaf_raw = 0
    for i in range(SPHX_DIGEST_LEAF_INDEX_SIZE):
        leaf_raw = (leaf_raw << 8) | digest[FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE + i]
    leaf_index = leaf_raw & ((1 << SPHX_XMSS_HEIGHT) - 1)
    layers: list[dict] = []
    ti, li = tree_index, leaf_index
    for j in range(SPHX_LAYER_COUNT):
        layers.append(
            {
                "layer": j,
                "tree_address": ti,
                "keypair_index": li,
                "wots_tw_pk_adrs": pack_adrs(j, ti, SL_WOTS_TW_PK, li, 0, 0).hex(),
                "xmss_root_adrs": pack_adrs(
                    j, ti, SL_XMSS_TREE, 0, SPHX_XMSS_HEIGHT, li >> SPHX_XMSS_HEIGHT
                ).hex(),
            }
        )
        li = ti & ((1 << SPHX_XMSS_HEIGHT) - 1)
        ti >>= SPHX_XMSS_HEIGHT
    return {
        "fors_digest": digest[:FORS_DIGEST_SIZE].hex(),
        "raw_tree_index_40b": tree_raw,
        "discarded_tree_nibble": (tree_raw >> SPHX_TREE_INDEX_BITS) & 0xF,
        "tree_index": tree_index,
        "raw_leaf_index_16b": leaf_raw,
        "discarded_leaf_high7": (leaf_raw >> SPHX_XMSS_HEIGHT) & 0x7F,
        "leaf_index": leaf_index,
        "unused_tail_8b": digest[SPHX_DIGEST_PREFIX_SIZE:].hex(),
        "layers": layers,
    }


def reduce_digest_rust_wallet(digest: bytes) -> dict:
    """Model C: mirrors shrincsnet/bdk-dev crates/shrincs/src/stateless.rs:208-217, 115-119."""
    assert len(digest) == 32
    tree_buf = bytearray(8)
    tree_buf[8 - SPHX_DIGEST_TREE_INDEX_SIZE :] = digest[
        FORS_DIGEST_SIZE : FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE
    ]
    tree_raw = struct.unpack(">Q", tree_buf)[0]
    tree_index = tree_raw % (1 << SPHX_TREE_INDEX_BITS)
    off = FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE
    leaf_raw = struct.unpack(">H", digest[off : off + 2])[0]
    leaf_index = leaf_raw % XMSS_LEAVES
    layers = _layer_records(tree_index, leaf_index)
    return {
        "fors_digest": digest[:FORS_DIGEST_SIZE].hex(),
        "raw_tree_index_40b": tree_raw,
        "discarded_tree_nibble": tree_raw >> SPHX_TREE_INDEX_BITS,
        "tree_index": tree_index,
        "raw_leaf_index_16b": leaf_raw,
        "discarded_leaf_high7": leaf_raw >> SPHX_XMSS_HEIGHT,
        "leaf_index": leaf_index,
        "unused_tail_8b": digest[SPHX_DIGEST_PREFIX_SIZE:].hex(),
        "layers": layers,
    }


def verify_all_3_reduction_models(digest: bytes) -> dict:
    a = reduce_digest_spec_bip(digest)
    b = reduce_digest_cpp_node(digest)
    c = reduce_digest_rust_wallet(digest)
    assert a == b == c, f"Reduction model divergence: {a} vs {b} vs {c}"
    return a


# ---------------------------------------------------------------------------
# WOTS-TW, XMSS, FORS, Hypertree Sign & Verify
# ---------------------------------------------------------------------------
def wots_tw_indexes(msg16: bytes) -> list[int]:
    assert len(msg16) == N
    idxs: list[int] = []
    s = 0
    for byte in msg16:
        hi = byte >> 4
        lo = byte & 0x0F
        idxs.append(hi)
        idxs.append(lo)
        s += hi + lo
    csum = WOTS_TW_CHECKSUM_MAX - s
    idxs.append((csum >> 8) & 0x0F)
    idxs.append((csum >> 4) & 0x0F)
    idxs.append(csum & 0x0F)
    return idxs


def wots_tw_pk_gen(
    ms: PkMidstate, sk_seed: bytes, layer: int, tree: int, keypair: int
) -> bytes:
    parts = bytearray(WOTS_TW_CHAINS_SIZE)
    base = ms._base
    for i in range(WOTS_TW_CHAIN_COUNT):
        adrs_prf = pack_adrs(layer, tree, SL_WOTS_TW_PRF, keypair, i, 0)
        node = ms.prf(sk_seed, adrs_prf)
        for step in range(WOTS_CHAIN_MAX):
            h = base.copy()
            h.update(pack_adrs(layer, tree, SL_WOTS_TW_HASH, keypair, i, step))
            h.update(node)
            node = h.digest()[:N]
        parts[i * N : (i + 1) * N] = node
    return ms.th(pack_adrs(layer, tree, SL_WOTS_TW_PK, keypair, 0, 0), bytes(parts))


def wots_tw_sign(
    ms: PkMidstate, msg16: bytes, sk_seed: bytes, layer: int, tree: int, keypair: int
) -> bytes:
    idxs = wots_tw_indexes(msg16)
    sig = bytearray(WOTS_TW_CHAINS_SIZE)
    base = ms._base
    for i, steps in enumerate(idxs):
        node = ms.prf(sk_seed, pack_adrs(layer, tree, SL_WOTS_TW_PRF, keypair, i, 0))
        for step in range(steps):
            h = base.copy()
            h.update(pack_adrs(layer, tree, SL_WOTS_TW_HASH, keypair, i, step))
            h.update(node)
            node = h.digest()[:N]
        sig[i * N : (i + 1) * N] = node
    return bytes(sig)


def wots_tw_pk_from_sig(
    ms: PkMidstate, wots_sig: bytes, msg16: bytes, layer: int, tree: int, keypair: int
) -> bytes:
    assert len(wots_sig) == WOTS_TW_CHAINS_SIZE
    idxs = wots_tw_indexes(msg16)
    pks = bytearray(WOTS_TW_CHAINS_SIZE)
    base = ms._base
    for i, start in enumerate(idxs):
        node = wots_sig[i * N : (i + 1) * N]
        for step in range(start, WOTS_CHAIN_MAX):
            h = base.copy()
            h.update(pack_adrs(layer, tree, SL_WOTS_TW_HASH, keypair, i, step))
            h.update(node)
            node = h.digest()[:N]
        pks[i * N : (i + 1) * N] = node
    return ms.th(pack_adrs(layer, tree, SL_WOTS_TW_PK, keypair, 0, 0), bytes(pks))


def xmss_tree_build(
    ms: PkMidstate, sk_seed: bytes, layer: int, tree: int
) -> list[list[bytes]]:
    """Build full height-9 XMSS tree bottom-up (levels 0..9)."""
    levels: list[list[bytes]] = []
    cur = [wots_tw_pk_gen(ms, sk_seed, layer, tree, i) for i in range(XMSS_LEAVES)]
    levels.append(cur)
    for height in range(1, SPHX_XMSS_HEIGHT + 1):
        nxt: list[bytes] = []
        for idx in range(len(cur) // 2):
            parent = pack_adrs(layer, tree, SL_XMSS_TREE, 0, height, idx)
            nxt.append(ms.th(parent, cur[2 * idx] + cur[2 * idx + 1]))
        levels.append(nxt)
        cur = nxt
    return levels


def xmss_sign_with_tree(
    ms: PkMidstate,
    msg16: bytes,
    sk_seed: bytes,
    keypair: int,
    layer: int,
    tree: int,
    levels: list[list[bytes]] | None = None,
) -> tuple[bytes, bytes]:
    if levels is None:
        levels = xmss_tree_build(ms, sk_seed, layer, tree)
    wots_sig = wots_tw_sign(ms, msg16, sk_seed, layer, tree, keypair)
    auth = bytearray(N * SPHX_XMSS_HEIGHT)
    for k in range(SPHX_XMSS_HEIGHT):
        sib = (keypair >> k) ^ 1
        auth[k * N : (k + 1) * N] = levels[k][sib]
    return wots_sig + bytes(auth), levels[SPHX_XMSS_HEIGHT][0]


def xmss_pk_from_sig(
    ms: PkMidstate, keypair: int, xmss_sig: bytes, msg16: bytes, layer: int, tree: int
) -> bytes:
    assert len(xmss_sig) == SPHX_XMSS_SIGNATURE_SIZE
    node = wots_tw_pk_from_sig(ms, xmss_sig[:WOTS_TW_CHAINS_SIZE], msg16, layer, tree, keypair)
    auth = xmss_sig[WOTS_TW_CHAINS_SIZE:]
    for k in range(SPHX_XMSS_HEIGHT):
        parent = pack_adrs(layer, tree, SL_XMSS_TREE, 0, k + 1, keypair >> (k + 1))
        sib = auth[k * N : (k + 1) * N]
        if (keypair >> k) & 1:
            node = ms.th(parent, sib + node)
        else:
            node = ms.th(parent, node + sib)
    return node


def fors_sign(
    ms: PkMidstate,
    fors_digest: bytes,
    sk_seed: bytes,
    tree: int,
    keypair: int,
) -> tuple[bytes, bytes]:
    indexes = base_2b(fors_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    sig_parts: list[bytes] = []
    roots = bytearray(SPHX_FORS_COUNT * N)
    base = ms._base
    for i, idx in enumerate(indexes):
        offset = i * FORS_LEAVES
        sk_leaf = b""
        cur: list[bytes] = []
        for leaf_j in range(FORS_LEAVES):
            tidx = offset + leaf_j
            sk = ms.prf(sk_seed, pack_adrs(0, tree, SL_FORS_PRF, keypair, 0, tidx))
            if leaf_j == idx:
                sk_leaf = sk
            h = base.copy()
            h.update(pack_adrs(0, tree, SL_FORS_TREE, keypair, 0, tidx))
            h.update(sk)
            cur.append(h.digest()[:N])
        auth: list[bytes] = []
        pos = idx
        for h_lvl in range(SPHX_FORS_HEIGHT):
            auth.append(cur[pos ^ 1])
            nxt: list[bytes] = []
            parent_off = offset >> (h_lvl + 1)
            for p in range(len(cur) // 2):
                adrs = pack_adrs(0, tree, SL_FORS_TREE, keypair, h_lvl + 1, parent_off + p)
                h = base.copy()
                h.update(adrs)
                h.update(cur[2 * p])
                h.update(cur[2 * p + 1])
                nxt.append(h.digest()[:N])
            cur = nxt
            pos >>= 1
        sig_parts.append(sk_leaf + b"".join(auth))
        roots[i * N : (i + 1) * N] = cur[0]
    fors_pk = ms.th(pack_adrs(0, tree, SL_FORS_ROOTS, keypair, 0, 0), bytes(roots))
    return b"".join(sig_parts), fors_pk


def fors_pk_from_sig(
    ms: PkMidstate, fors_sig: bytes, fors_digest: bytes, tree: int, keypair: int
) -> bytes:
    assert len(fors_sig) == FORS_SIGNATURE_SIZE
    assert len(fors_digest) == FORS_DIGEST_SIZE
    indexes = base_2b(fors_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    roots = bytearray(SPHX_FORS_COUNT * N)
    tree_sig_size = N * (SPHX_FORS_HEIGHT + 1)
    for i, index in enumerate(indexes):
        tsig = fors_sig[i * tree_sig_size : (i + 1) * tree_sig_size]
        tidx = (i << SPHX_FORS_HEIGHT) + index
        node = ms.th(pack_adrs(0, tree, SL_FORS_TREE, keypair, 0, tidx), tsig[:N])
        for j in range(SPHX_FORS_HEIGHT):
            parent = pack_adrs(0, tree, SL_FORS_TREE, keypair, j + 1, tidx >> (j + 1))
            sib = tsig[N * (j + 1) : N * (j + 2)]
            if (tidx >> j) & 1:
                node = ms.th(parent, sib + node)
            else:
                node = ms.th(parent, node + sib)
        roots[i * N : (i + 1) * N] = node
    return ms.th(pack_adrs(0, tree, SL_FORS_ROOTS, keypair, 0, 0), bytes(roots))


def slh_dsa_sign_full(
    ms: PkMidstate,
    sk_seed: bytes,
    sk_prf: bytes,
    sl_root: bytes,
    sf_root: bytes,
    message: bytes,
    ctx: bytes,
    top_tree_levels: list[list[bytes]],
    opt_rand: bytes | None = None,
) -> bytes:
    assert len(ctx) <= MAX_CONTEXT_SIZE
    cmsg = bytes([0, len(ctx)]) + ctx + sf_root + message
    r = prf_msg_sl(sk_prf, opt_rand if opt_rand is not None else ms.pk_seed, cmsg)
    digest = h_msg_sl(r, ms.pk_seed, sl_root, cmsg)
    red = verify_all_3_reduction_models(digest)
    fors_digest = bytes.fromhex(red["fors_digest"])
    tree_index = red["tree_index"]
    leaf_index = red["leaf_index"]
    fors_sig, fors_pk = fors_sign(ms, fors_digest, sk_seed, tree_index, leaf_index)

    ht_parts: list[bytes] = []
    cur_msg = fors_pk
    ti, li = tree_index, leaf_index
    for j in range(SPHX_LAYER_COUNT):
        levels = top_tree_levels if (j == SPHX_LAYER_COUNT - 1 and ti == 0) else None
        layer_sig, root = xmss_sign_with_tree(ms, cur_msg, sk_seed, li, j, ti, levels=levels)
        ht_parts.append(layer_sig)
        cur_msg = root
        li = ti & (XMSS_LEAVES - 1)
        ti >>= SPHX_XMSS_HEIGHT
    assert cur_msg == sl_root
    return bytes([FXMSS_HEIGHT]) + r + fors_sig + b"".join(ht_parts)


def verify_stateless_trace(
    message: bytes, sig: bytes, ctx: bytes, pubkey: bytes, model: str
) -> dict:
    """Clean-room stateless verifier returning verdict + full intermediate trace."""
    if len(pubkey) != PUBKEY_SIZE:
        return {"valid": False, "reject_stage": "pubkey_len"}
    if len(ctx) > MAX_CONTEXT_SIZE:
        return {"valid": False, "reject_stage": "ctx_len"}
    if len(sig) == 0:
        return {"valid": False, "reject_stage": "empty_sig"}
    if sig[0] != FXMSS_HEIGHT:
        return {"valid": False, "reject_stage": "indicator_not_stateless"}
    if len(sig) != SHRINCS_SL_SIGNATURE_SIZE:
        return {"valid": False, "reject_stage": "sig_len"}

    pk_seed = pubkey[:N]
    sl_root = pubkey[N : 2 * N]
    sf_root = pubkey[2 * N : 3 * N]
    r = sig[1 : 1 + N]
    fors_sig = sig[1 + N : 1 + N + FORS_SIGNATURE_SIZE]
    ht_sig = sig[1 + N + FORS_SIGNATURE_SIZE :]

    cmsg = bytes([0, len(ctx)]) + ctx + sf_root + message
    digest = h_msg_sl(r, pk_seed, sl_root, cmsg)

    if model == "spec_bip_impl":
        red = reduce_digest_spec_bip(digest)
    elif model == "cpp_net_node":
        red = reduce_digest_cpp_node(digest)
    elif model == "rust_net_wallet":
        red = reduce_digest_rust_wallet(digest)
    else:
        raise ValueError(model)

    ms = PkMidstate(pk_seed)
    fors_pk = fors_pk_from_sig(
        ms, fors_sig, bytes.fromhex(red["fors_digest"]), red["tree_index"], red["leaf_index"]
    )

    layer_roots: list[str] = []
    cur = fors_pk
    for lrec in red["layers"]:
        j = lrec["layer"]
        lsig = ht_sig[j * SPHX_XMSS_SIGNATURE_SIZE : (j + 1) * SPHX_XMSS_SIGNATURE_SIZE]
        cur = xmss_pk_from_sig(ms, lrec["keypair_index"], lsig, cur, j, lrec["tree_address"])
        layer_roots.append(cur.hex())

    ok = cur == sl_root
    return {
        "valid": ok,
        "reject_stage": None if ok else "sl_root_mismatch",
        "h_msg_sl_digest": digest.hex(),
        "fors_digest": red["fors_digest"],
        "raw_tree_index_40b": red["raw_tree_index_40b"],
        "discarded_tree_nibble": red["discarded_tree_nibble"],
        "tree_index": red["tree_index"],
        "raw_leaf_index_16b": red["raw_leaf_index_16b"],
        "discarded_leaf_high7": red["discarded_leaf_high7"],
        "leaf_index": red["leaf_index"],
        "fors_pubkey": fors_pk.hex(),
        "layers": [
            {**lrec, "recovered_root": layer_roots[i]} for i, lrec in enumerate(red["layers"])
        ],
    }


def verify_all_3_models(message: bytes, sig: bytes, ctx: bytes, pubkey: bytes) -> dict:
    a = verify_stateless_trace(message, sig, ctx, pubkey, "spec_bip_impl")
    b = verify_stateless_trace(message, sig, ctx, pubkey, "cpp_net_node")
    c = verify_stateless_trace(message, sig, ctx, pubkey, "rust_net_wallet")
    assert a == b == c, "3-model verification divergence!"
    return a


def grind_message(
    prefix: str,
    sk_prf: bytes,
    pk_seed: bytes,
    sl_root: bytes,
    sf_root: bytes,
    ctx: bytes,
    predicate,
    max_iters: int = 500_000,
) -> tuple[bytes, dict]:
    ctx_hdr = bytes([0, len(ctx)]) + ctx + sf_root
    for ctr in range(max_iters):
        msg = f"{prefix}/{ctr}".encode("ascii")
        cmsg = ctx_hdr + msg
        r = prf_msg_sl(sk_prf, pk_seed, cmsg)
        digest = h_msg_sl(r, pk_seed, sl_root, cmsg)
        red = reduce_digest_spec_bip(digest)
        if predicate(red):
            return msg, red
    raise RuntimeError(f"Failed to satisfy predicate for {prefix} within {max_iters} iters")


def flip_bit(data: bytes, byte_idx: int, bit_mask: int = 0x01) -> bytes:
    buf = bytearray(data)
    buf[byte_idx] ^= bit_mask
    return bytes(buf)


def build_vectors() -> tuple[list[dict], dict]:
    # Deterministic MIT key k0
    sk_seed = hashlib.sha256(b"TVS-000069/k0/sk_seed").digest()[:N]
    sk_prf = hashlib.sha256(b"TVS-000069/k0/sk_prf").digest()[:N]
    pk_seed = hashlib.sha256(b"TVS-000069/k0/pk_seed").digest()[:N]
    sf_root = hashlib.sha256(b"TVS-000069/k0/sf_root").digest()[:N]

    ms = PkMidstate(pk_seed)
    top_tree = xmss_tree_build(ms, sk_seed, SPHX_LAYER_COUNT - 1, 0)
    sl_root = top_tree[SPHX_XMSS_HEIGHT][0]
    pubkey = pk_seed + sl_root + sf_root

    rows: list[dict] = []

    # Key row
    rows.append(
        {
            "format": VECTOR_FORMAT,
            "kind": "key",
            "key": "k0",
            "pubkey": pubkey.hex(),
            "seed": (sk_seed + sk_prf + pk_seed).hex(),
            "note": "MIT deterministic R4 stateless keypair; sl_root is genuine layer-4 XMSS root, sf_root is deterministic 16-byte binding commitment.",
        }
    )

    # -----------------------------------------------------------------------
    # Group 1: Direct Isolated Digest-Reduction & 5-Layer Address Checks (12)
    # -----------------------------------------------------------------------
    base_d = bytearray(
        bytes.fromhex("0123456789abcdef001122334455667788" + "0a1b2c3d4e" + "00a5" + "0000000000000000")
    )
    assert len(base_d) == 32

    def add_red(vid: str, cls: str, digest_bytes: bytes, desc: str) -> dict:
        red = verify_all_3_reduction_models(digest_bytes)
        rows.append(
            {
                "format": VECTOR_FORMAT,
                "id": f"{TVS_ID}/{vid}",
                "op": "slh_dsa_digest_reduce",
                "class": cls,
                "description": desc,
                "input": {"digest": digest_bytes.hex()},
                "expected": red,
            }
        )
        return red

    r01 = add_red(
        "red-01-tree-nibble-0x0",
        "digest-reduce-discarded-tree-nibble",
        bytes(base_d),
        "Baseline 32-byte digest with discarded tree-index upper nibble 0x0 (digest[17]=0x0a).",
    )
    d_nibble_f = bytearray(base_d)
    d_nibble_f[17] = 0xFA
    r02 = add_red(
        "red-02-tree-nibble-0xf",
        "digest-reduce-discarded-tree-nibble",
        bytes(d_nibble_f),
        "Isolated pair of red-01 differing ONLY in discarded tree-index nibble (0x0 -> 0xf); reduced tree_index, leaf_index, and all 5 layer addresses match red-01 identically.",
    )
    assert r01["tree_index"] == r02["tree_index"] and r01["layers"] == r02["layers"]

    d_bit36 = bytearray(base_d)
    d_bit36[17] = 0x1A
    r03 = add_red(
        "red-03-tree-bit36-discarded",
        "digest-reduce-discarded-tree-nibble",
        bytes(d_bit36),
        "Isolated flip of single lowest discarded tree-index bit (bit 36, digest[17] ^= 0x10); output matches red-01 identically.",
    )
    assert r03["tree_index"] == r01["tree_index"] and r03["layers"] == r01["layers"]

    d_bit35 = bytearray(base_d)
    d_bit35[17] = 0x02
    r04 = add_red(
        "red-04-tree-bit35-kept-control",
        "digest-reduce-control",
        bytes(d_bit35),
        "Matched control for red-03: flips highest KEPT tree-index bit (bit 35, digest[17] ^= 0x08); changes tree_index by 2^35 and flips bit 8 of layer-4 keypair_index.",
    )
    assert (r04["tree_index"] ^ r01["tree_index"]) == (1 << 35)
    assert (r04["layers"][4]["keypair_index"] ^ r01["layers"][4]["keypair_index"]) == 256

    d_leaf0_00 = bytearray(base_d)
    d_leaf0_00[22:24] = b"\x00\x00"
    r05 = add_red(
        "red-05-leaf-high7-0x00-leaf0",
        "digest-reduce-discarded-leaf-bits",
        bytes(d_leaf0_00),
        "Bottom leaf lower endpoint (leaf_index=0) with all 7 discarded leaf bits 0 (digest[22:24]=0x0000).",
    )
    d_leaf0_7f = bytearray(base_d)
    d_leaf0_7f[22:24] = b"\xfe\x00"
    r06 = add_red(
        "red-06-leaf-high7-0x7f-leaf0",
        "digest-reduce-discarded-leaf-bits",
        bytes(d_leaf0_7f),
        "Isolated pair of red-05 differing ONLY in the 7 discarded leaf high bits (digest[22:24]=0xfe00); leaf_index remains 0 and all 5 layer addresses match red-05.",
    )
    assert r05["leaf_index"] == 0 and r06["leaf_index"] == 0 and r05["layers"] == r06["layers"]

    d_leaf_bit8 = bytearray(base_d)
    d_leaf_bit8[22:24] = b"\x01\x00"
    r07 = add_red(
        "red-07-leaf-bit8-kept-control",
        "digest-reduce-control",
        bytes(d_leaf_bit8),
        "Matched control for red-06: flips highest KEPT leaf bit (bit 8, digest[22:24]=0x0100); leaf_index changes 0 -> 256 and layer-0 WotsTwPk ADRS changes.",
    )
    assert r07["leaf_index"] == 256
    assert r07["layers"][0]["wots_tw_pk_adrs"] != r05["layers"][0]["wots_tw_pk_adrs"]

    d_leaf511 = bytearray(base_d)
    d_leaf511[22:24] = b"\xff\xff"
    r08 = add_red(
        "red-08-leaf-high7-0x7f-leaf511",
        "digest-reduce-discarded-leaf-bits",
        bytes(d_leaf511),
        "Bottom leaf upper endpoint (leaf_index=511=2^9-1) with all 7 discarded leaf bits set (digest[22:24]=0xffff).",
    )
    assert r08["leaf_index"] == 511 and r08["discarded_leaf_high7"] == 0x7F

    d_tail_ff = bytearray(base_d)
    d_tail_ff[24:32] = b"\xff" * 8
    r09 = add_red(
        "red-09-unused-tail-ff",
        "digest-reduce-unused-tail",
        bytes(d_tail_ff),
        "Isolated pair of red-01 setting unused trailing digest bytes [24:32] to 0xff*8; all parsed fields and layer addresses match red-01.",
    )
    assert r09["tree_index"] == r01["tree_index"] and r09["layers"] == r01["layers"]

    r10 = add_red(
        "red-10-all-zero-endpoints",
        "hypertree-endpoints",
        b"\x00" * 32,
        "Extremal lower endpoint: tree_index=0, leaf_index=0 -> all 5 hypertree layers at (tree=0, keypair=0).",
    )
    assert all(l["tree_address"] == 0 and l["keypair_index"] == 0 for l in r10["layers"])

    r11 = add_red(
        "red-11-all-max-endpoints",
        "hypertree-endpoints",
        b"\xff" * 32,
        "Extremal upper endpoint: tree_index=2^36-1 (0xfffffffff), leaf_index=511 -> top layer 4 tree_address=0, keypair_index=511.",
    )
    assert r11["tree_index"] == (1 << 36) - 1 and r11["leaf_index"] == 511
    assert r11["layers"][4]["tree_address"] == 0 and r11["layers"][4]["keypair_index"] == 511

    distinct_tree = (0x1F0 << 27) | (0x0FE << 18) | (0x101 << 9) | 0x0AA
    distinct_tree_raw = (0xA << 36) | distinct_tree
    distinct_leaf_raw = (0x55 << 9) | 0x155
    d_walk = (
        bytes.fromhex("fedcba9876543210001122334455667788")
        + distinct_tree_raw.to_bytes(5, "big")
        + distinct_leaf_raw.to_bytes(2, "big")
        + bytes.fromhex("a1b2c3d4e5f60718")
    )
    r12 = add_red(
        "red-12-distinct-9bit-layer-walk",
        "hypertree-layer-order",
        d_walk,
        "Distinct 9-bit keypair_index at every hypertree layer (341, 170, 257, 254, 496) verifying extract-before-shift ordering across layers 0..4 and root-step word3=0.",
    )
    assert [l["keypair_index"] for l in r12["layers"]] == [341, 170, 257, 254, 496]
    assert r12["layers"][4]["tree_address"] == 0

    # -----------------------------------------------------------------------
    # Group 2: H_msg_sl Full Digest Derivation & Domain-Separation Checks (4)
    # -----------------------------------------------------------------------
    r_fixed = bytes.fromhex("102030405060708090a0b0c0d0e0f001")

    def add_dig(vid: str, cls: str, msg: bytes, ctx: bytes, sf_r: bytes, desc: str) -> dict:
        cmsg = bytes([0, len(ctx)]) + ctx + sf_r + msg
        dig = h_msg_sl(r_fixed, pk_seed, sl_root, cmsg)
        red = verify_all_3_reduction_models(dig)
        rows.append(
            {
                "format": VECTOR_FORMAT,
                "id": f"{TVS_ID}/{vid}",
                "op": "slh_dsa_digest_message",
                "class": cls,
                "description": desc,
                "input": {
                    "R": r_fixed.hex(),
                    "pk_seed": pk_seed.hex(),
                    "sl_root": sl_root.hex(),
                    "sf_root": sf_r.hex(),
                    "ctx": ctx.hex(),
                    "message": msg.hex(),
                },
                "expected": {
                    "h_msg_sl_digest": dig.hex(),
                    **red,
                },
            }
        )
        return {"digest": dig.hex(), **red}

    dg1 = add_dig(
        "dig-01-empty-msg-empty-ctx",
        "h-msg-sl-framing",
        b"",
        b"",
        sf_root,
        "H_msg_sl + reduction on empty message and empty context (contextualized_msg = 0x00 || 0x00 || sf_root).",
    )
    dg2 = add_dig(
        "dig-02-max-ctx-255",
        "h-msg-sl-framing",
        b"TVS-000069-max-ctx",
        bytes(range(255)),
        sf_root,
        "H_msg_sl + reduction at maximum context length 255 bytes (0x00 || 0xff || ctx || sf_root || msg).",
    )
    dg3 = add_dig(
        "dig-03-ctx-mismatch-control",
        "h-msg-sl-framing-control",
        b"TVS-000069-max-ctx",
        flip_bit(bytes(range(255)), 254, 0x01),
        sf_root,
        "Matched control for dig-02: flips 1 bit in the final byte of the 255-byte context; proves full context enters H_msg_sl.",
    )
    dg4 = add_dig(
        "dig-04-sf-root-binding-control",
        "h-msg-sl-framing-control",
        b"",
        b"",
        flip_bit(sf_root, 0, 0x01),
        "Matched control for dig-01: flips 1 bit in sf_root while keeping R, pk_seed, sl_root, ctx, and message identical; proves stateless digest binds sf_root.",
    )
    assert dg1["digest"] != dg4["digest"] and dg2["digest"] != dg3["digest"]

    # -----------------------------------------------------------------------
    # Group 3: Complete R4 Stateless Positive Signature Vectors (5)
    # -----------------------------------------------------------------------
    pos_specs: list[tuple[str, str, bytes, bytes, str]] = []

    pos_specs.append(
        (
            "pos-01-empty-msg-empty-ctx",
            "positive-baseline",
            b"",
            b"",
            "Valid R4 stateless signature with empty message and empty context.",
        )
    )

    msg_p2, _ = grind_message(
        "TVS-000069/pos-02",
        sk_prf,
        pk_seed,
        sl_root,
        sf_root,
        b"tvs69-leaf0",
        lambda r: r["discarded_tree_nibble"] == 0xF
        and r["leaf_index"] == 0
        and r["discarded_leaf_high7"] != 0,
    )
    pos_specs.append(
        (
            "pos-02-high-nibble-0xf-leaf-0",
            "positive-boundary-leaf-0-highbits",
            msg_p2,
            b"tvs69-leaf0",
            "Valid R4 stateless signature hitting bottom leaf lower endpoint (leaf_index=0) with all 4 discarded tree-index high bits set (0xf) and non-zero discarded leaf high bits.",
        )
    )

    msg_p3, _ = grind_message(
        "TVS-000069/pos-03",
        sk_prf,
        pk_seed,
        sl_root,
        sf_root,
        b"tvs69-leaf511",
        lambda r: (r["discarded_tree_nibble"] & 0x8) != 0
        and r["leaf_index"] == 511
        and r["discarded_leaf_high7"] != 0,
    )
    pos_specs.append(
        (
            "pos-03-high-bit39-leaf-511",
            "positive-boundary-leaf-511-highbits",
            msg_p3,
            b"tvs69-leaf511",
            "Valid R4 stateless signature hitting bottom leaf upper endpoint (leaf_index=511=2^9-1) with discarded tree bit 39 set and non-zero discarded leaf high bits.",
        )
    )

    # Track 36-bit tree_index coverage after first 3 positive vectors
    seen_ones = 0
    seen_zeros = 0
    for _, _, m, c, _ in pos_specs:
        cmsg = bytes([0, len(c)]) + c + sf_root + m
        r = prf_msg_sl(sk_prf, pk_seed, cmsg)
        d = h_msg_sl(r, pk_seed, sl_root, cmsg)
        ti = reduce_digest_spec_bip(d)["tree_index"]
        seen_ones |= ti
        seen_zeros |= (~ti) & ((1 << 36) - 1)

    need_ones = ((1 << 36) - 1) & ~seen_ones
    ctx_255 = bytes([0xA5] * 255)
    msg_p4, red_p4 = grind_message(
        "TVS-000069/pos-04",
        sk_prf,
        pk_seed,
        sl_root,
        sf_root,
        ctx_255,
        lambda r: r["discarded_tree_nibble"] == 0x0
        and ((r["tree_index"] & need_ones) == need_ones),
    )
    seen_ones |= red_p4["tree_index"]
    seen_zeros |= (~red_p4["tree_index"]) & ((1 << 36) - 1)
    need_zeros = ((1 << 36) - 1) & ~seen_zeros

    msg_p5, red_p5 = grind_message(
        "TVS-000069/pos-05",
        sk_prf,
        pk_seed,
        sl_root,
        sf_root,
        b"tvs69-upper",
        lambda r: r["layers"][4]["keypair_index"] >= 256
        and (((~r["tree_index"]) & ((1 << 36) - 1)) & need_zeros) == need_zeros,
    )
    seen_ones |= red_p5["tree_index"]
    seen_zeros |= (~red_p5["tree_index"]) & ((1 << 36) - 1)
    assert seen_ones == (1 << 36) - 1 and seen_zeros == (1 << 36) - 1

    pos_specs.append(
        (
            "pos-04-nibble-0x0-max-ctx-255",
            "positive-boundary-max-ctx",
            msg_p4,
            ctx_255,
            "Valid R4 stateless signature at maximum context length (255 bytes) with discarded tree-index nibble 0x0.",
        )
    )
    pos_specs.append(
        (
            "pos-05-layer4-upper-36bit-complete",
            "positive-36bit-coverage",
            msg_p5,
            b"tvs69-upper",
            "Valid R4 stateless signature exercising top-layer keypair_index >= 256 (bit 35 set) and completing 36/36 tree_index bit variation across pos-01..pos-05.",
        )
    )

    signed_positives: dict[str, tuple[bytes, bytes, bytes, dict]] = {}
    for vid, cls, msg, ctx, desc in pos_specs:
        sig = slh_dsa_sign_full(ms, sk_seed, sk_prf, sl_root, sf_root, msg, ctx, top_tree)
        trace = verify_all_3_models(msg, sig, ctx, pubkey)
        assert trace["valid"] is True
        signed_positives[vid] = (msg, ctx, sig, trace)
        rows.append(
            {
                "format": VECTOR_FORMAT,
                "id": f"{TVS_ID}/{vid}",
                "op": "shrincs_verify",
                "class": cls,
                "description": desc,
                "input": {
                    "key": "k0",
                    "pubkey": pubkey.hex(),
                    "message": msg.hex(),
                    "ctx": ctx.hex(),
                    "signature": sig.hex(),
                },
                "expected": trace,
            }
        )

    # -----------------------------------------------------------------------
    # Group 4: Complete R4 Stateless Negative / Exact Mutation Vectors (6)
    # -----------------------------------------------------------------------
    base_msg, base_ctx, base_sig, base_trace = signed_positives["pos-02-high-nibble-0xf-leaf-0"]

    neg_cases: list[tuple[str, str, bytes, bytes, bytes, bytes, str, str]] = [
        (
            "neg-01-changed-message-replay",
            "negative-generic-changed-message-replay",
            base_msg + b"\x00",
            base_ctx,
            base_sig,
            pubkey,
            "Generic whole-signature rejection check: replaying pos-02 on a 1-byte-extended message changes the entire H_msg_sl digest (FORS digest, tree_index, and leaf_index); does NOT isolate discarded high bits.",
            "sl_root_mismatch",
        ),
        (
            "neg-02-mut-randomizer-R",
            "negative-mutation-randomizer",
            base_msg,
            base_ctx,
            flip_bit(base_sig, 1, 0x01),
            pubkey,
            "Exact 1-bit mutation in 16-byte randomizer R (sig[1] ^= 0x01): alters H_msg_sl digest and fails root check.",
            "sl_root_mismatch",
        ),
        (
            "neg-03-mut-fors-sig",
            "negative-mutation-fors",
            base_msg,
            base_ctx,
            flip_bit(base_sig, 1 + N, 0x01),
            pubkey,
            "Exact 1-bit mutation in FORS signature (sig[17] ^= 0x01): H_msg_sl digest and all 5 layer addresses stay identical to pos-02 while fors_pubkey diverges.",
            "sl_root_mismatch",
        ),
        (
            "neg-04-mut-ht-layer0-wots",
            "negative-mutation-hypertree-layer0",
            base_msg,
            base_ctx,
            flip_bit(base_sig, 1 + N + FORS_SIGNATURE_SIZE, 0x01),
            pubkey,
            "Exact 1-bit mutation in hypertree layer 0 WOTS-TW chain (sig[2257] ^= 0x01): digest and fors_pubkey match pos-02; divergence begins at layer 0 XMSS root.",
            "sl_root_mismatch",
        ),
        (
            "neg-05-mut-ht-layer2-auth",
            "negative-mutation-hypertree-layer2",
            base_msg,
            base_ctx,
            flip_bit(
                base_sig,
                1 + N + FORS_SIGNATURE_SIZE + 2 * SPHX_XMSS_SIGNATURE_SIZE + WOTS_TW_CHAINS_SIZE,
                0x01,
            ),
            pubkey,
            "Exact 1-bit mutation in hypertree layer 2 XMSS auth path (sig[4225] ^= 0x01): digest, fors_pubkey, and layers 0..1 roots match pos-02; divergence begins at layer 2.",
            "sl_root_mismatch",
        ),
        (
            "neg-06-mut-ht-layer4-auth-last-byte",
            "negative-mutation-hypertree-layer4",
            base_msg,
            base_ctx,
            flip_bit(base_sig, SHRINCS_SL_SIGNATURE_SIZE - 1, 0x01),
            pubkey,
            "Exact 1-bit mutation in hypertree top layer 4 last auth byte (sig[5776] ^= 0x01): digest, fors_pubkey, and layers 0..3 roots match pos-02; divergence occurs only at top layer 4 root.",
            "sl_root_mismatch",
        ),
    ]

    for vid, cls, m, c, s, pk, desc, exp_stage in neg_cases:
        trace = verify_all_3_models(m, s, c, pk)
        assert trace["valid"] is False
        assert trace["reject_stage"] == exp_stage
        if vid == "neg-03-mut-fors-sig":
            assert trace["h_msg_sl_digest"] == base_trace["h_msg_sl_digest"]
            assert trace["fors_pubkey"] != base_trace["fors_pubkey"]
        elif vid == "neg-04-mut-ht-layer0-wots":
            assert trace["fors_pubkey"] == base_trace["fors_pubkey"]
            assert trace["layers"][0]["recovered_root"] != base_trace["layers"][0]["recovered_root"]
        elif vid == "neg-05-mut-ht-layer2-auth":
            assert trace["layers"][0]["recovered_root"] == base_trace["layers"][0]["recovered_root"]
            assert trace["layers"][1]["recovered_root"] == base_trace["layers"][1]["recovered_root"]
            assert trace["layers"][2]["recovered_root"] != base_trace["layers"][2]["recovered_root"]
        elif vid == "neg-06-mut-ht-layer4-auth-last-byte":
            for j in range(4):
                assert (
                    trace["layers"][j]["recovered_root"] == base_trace["layers"][j]["recovered_root"]
                )
            assert trace["layers"][4]["recovered_root"] != base_trace["layers"][4]["recovered_root"]

        rows.append(
            {
                "format": VECTOR_FORMAT,
                "id": f"{TVS_ID}/{vid}",
                "op": "shrincs_verify",
                "class": cls,
                "negative": True,
                "description": desc,
                "input": {
                    "key": "k0",
                    "pubkey": pk.hex(),
                    "message": m.hex(),
                    "ctx": c.hex(),
                    "signature": s.hex(),
                },
                "expected": trace,
            }
        )

    pos_rows = [r for r in rows if r.get("op") == "shrincs_verify" and not r.get("negative")]
    t_ones, t_zeros = 0, 0
    l_ones, l_zeros = 0, 0
    d_nibbles = set()
    for r in pos_rows:
        ti = r["expected"]["tree_index"]
        li = r["expected"]["leaf_index"]
        t_ones |= ti
        t_zeros |= (~ti) & ((1 << 36) - 1)
        l_ones |= li
        l_zeros |= (~li) & ((1 << 9) - 1)
        d_nibbles.add(r["expected"]["discarded_tree_nibble"])

    stats = {
        "total_vector_rows": sum(1 for r in rows if r.get("kind") != "key"),
        "key_rows": sum(1 for r in rows if r.get("kind") == "key"),
        "digest_reduce_rows": sum(1 for r in rows if r.get("op") == "slh_dsa_digest_reduce"),
        "digest_message_rows": sum(1 for r in rows if r.get("op") == "slh_dsa_digest_message"),
        "positive_sig_rows": len(pos_rows),
        "negative_sig_rows": sum(1 for r in rows if r.get("negative") is True),
        "tree_index_bits_varied": bin(t_ones & t_zeros).count("1"),
        "leaf_index_bits_varied": bin(l_ones & l_zeros).count("1"),
        "discarded_tree_nibbles_observed": sorted(d_nibbles),
        "pubkey_k0": pubkey.hex(),
    }
    return rows, stats


def check_colab_vectors(colab_vectors_path: Path) -> dict:
    """Cross-verify all stateless rows in an off-host Colab 4way-diff-vectors.json export."""
    data = json.loads(colab_vectors_path.read_text(encoding="utf-8"))
    raw_sha = hashlib.sha256(colab_vectors_path.read_bytes()).hexdigest()
    checked = []
    for item in data["vectors"]:
        if item.get("sig_len", 0) < 5700:
            continue
        msg = bytes.fromhex(item["msg_hex"])
        ctx = bytes.fromhex(item["ctx_hex"])
        pk = bytes.fromhex(item["pk_hex"])
        sig = bytes.fromhex(item["sig_hex"])
        trace = verify_all_3_models(msg, sig, ctx, pk)
        verdicts = item["verdicts"]
        assert verdicts["bip_impl"] == verdicts["net_node_cpp"] == verdicts["bdk_rust"]
        assert trace["valid"] == verdicts["net_node_cpp"], f"Mismatch on {item['label']}"
        entry = {
            "label": item["label"],
            "category": item["category"],
            "sig_len": item["sig_len"],
            "input_sha256": hashlib.sha256(pk + ctx + msg + sig).hexdigest(),
            "colab_verdicts": verdicts,
            "clean_room_3model_valid": trace["valid"],
            "reject_stage": trace["reject_stage"],
        }
        if trace.get("h_msg_sl_digest"):
            entry["h_msg_sl_digest"] = trace["h_msg_sl_digest"]
            entry["discarded_tree_nibble"] = trace["discarded_tree_nibble"]
            entry["tree_index"] = trace["tree_index"]
            entry["discarded_leaf_high7"] = trace["discarded_leaf_high7"]
            entry["leaf_index"] = trace["leaf_index"]
            entry["layers"] = [
                {
                    "layer": l["layer"],
                    "tree_address": l["tree_address"],
                    "keypair_index": l["keypair_index"],
                }
                for l in trace["layers"]
            ]
        checked.append(entry)
    return {
        "colab_vectors_file": colab_vectors_path.name,
        "colab_vectors_sha256": raw_sha,
        "stateless_rows_checked": len(checked),
        "valid_rows": sum(1 for c in checked if c["clean_room_3model_valid"]),
        "adversarial_rows": sum(1 for c in checked if not c["clean_room_3model_valid"]),
        "disagreements": 0,
        "rows": checked,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent / "vectors.jsonl",
    )
    ap.add_argument("--check-colab", type=Path, default=None)
    args = ap.parse_args()

    rows, stats = build_vectors()
    lines = [json.dumps(r, sort_keys=True, separators=(",", ":")) for r in rows]
    payload = ("\n".join(lines) + "\n").encode("utf-8")
    args.out.write_bytes(payload)
    out_sha = hashlib.sha256(payload).hexdigest()

    result = {
        "out": str(args.out),
        "bytes": len(payload),
        "sha256": out_sha,
        **stats,
    }
    if args.check_colab is not None:
        colab_res = check_colab_vectors(args.check_colab)
        result["colab_crosscheck"] = {k: v for k, v in colab_res.items() if k != "rows"}
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
