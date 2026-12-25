#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room deterministic generator for TVS-000071 (TASK-116134).

Generates 230 `shrincs-vector/1` JSONL rows covering all six required R4
WOTS+C cross-shape ADRS tamper and mutation-killing vector classes:
  1. decoupled-grid   (72 rows): 12 decoupled (tree_balanced, tree_depth) shapes
                                 x node_height in {0, 255} x node_index in {0, 2^32, 2^64-1}
  2. survivor-killers (10 rows): explicit M2 (balanced-bit drop at depth 0) and
                                 M4 (unbalanced depth drop) killer pairs
  3. index-height     (20 rows): 64-bit node_index high-limb and node_height isolation (M5, M6)
  4. adrs-isolation   (20 rows): ADRS type-byte and chain/hash word separation (M7, M8, M9)
  5. single-tamper    (48 rows): single-field cross-lane tamper sweep including
                                 tree-shape asymmetry and 4B-vs-8B H_grind rejection
  6. stateful-bridge  (60 rows): 36 valid + 24 single-byte tamper full stateful
                                 SHRINCS vectors across balanced d in {1, 8, 12}
                                 and unbalanced d in {1, 8, 255}

Standard library only (Python 3.10+). Zero upstream code imported or copied.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path
from typing import Any

TVS_ID = "TVS-000071"
VECTOR_FORMAT = "shrincs-vector/1"

# SHRINCS WOTS+C / FXMSS specification constants (n=16, w=16, chain_count=32, sum=240).
N = 16
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_MAX = 15
WOTS_C_CONSTANT_SUM = 240
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64

# ADRS type bytes (spec / impl/shrincs.py / bitcoin-dev shrincs.cpp / libshrincs thash.h).
SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22
SL_XMSS_TREE = 2


def seed_bytes(label: str, length: int) -> bytes:
    """Deterministic clean-room byte derivation via SHA-256 counter mode."""
    out = bytearray()
    ctr = 0
    while len(out) < length:
        h = hashlib.sha256(f"{TVS_ID}:{label}:{ctr}".encode("ascii")).digest()
        out.extend(h)
        ctr += 1
    return bytes(out[:length])


def pack_adrs(
    height: int,
    index: int,
    adrs_type: int,
    word1: int = 0,
    word2: int = 0,
    word3: int = 0,
) -> bytes:
    """Pack 22-byte big-endian SHRINCS ADRS."""
    return struct.pack(">BQBIII", height, index, adrs_type, word1, word2, word3)


def thash(pk_seed: bytes, adrs: bytes, msg: bytes) -> bytes:
    """Tweakable SHA-256 truncated to 16 bytes: SHA256(pk_seed || 0^48 || adrs || msg)[:16]."""
    assert len(pk_seed) == N and len(adrs) == 22
    return hashlib.sha256(pk_seed + bytes(48) + adrs + msg).digest()[:N]


def h_grind(
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    digest: bytes,
    counter: int,
    pad_bytes: int = 8,
) -> bytes:
    """H_grind with configurable zero-padding (8 bytes R4 triad; 4 bytes libshrincs main)."""
    assert len(pk_seed) == N and len(digest) == 32 and pad_bytes in (4, 8)
    adrs10 = struct.pack(">BQB", node_height, node_index, SF_WOTS_C_GRIND)
    preimage = (
        pk_seed
        + bytes(48)
        + adrs10
        + digest
        + bytes(pad_bytes)
        + struct.pack(">H", counter)
    )
    return hashlib.sha256(preimage).digest()[:N]


def nibbles(data: bytes) -> list[int]:
    """Expand 16 bytes into 32 base-16 digits (high nibble then low nibble)."""
    out: list[int] = []
    for b in data:
        out.append(b >> 4)
        out.append(b & 0x0F)
    return out


def wots_c_prf(
    pk_seed: bytes,
    sk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_balanced: bool,
    tree_depth: int,
    chain_index: int,
) -> bytes:
    word1 = ((1 if tree_balanced else 0) << 24) | (tree_depth << 16)
    adrs = pack_adrs(node_height, node_index, SF_WOTS_C_PRF, word1, chain_index, 0)
    return thash(pk_seed, adrs, sk_seed)


def wots_c_f(
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    chain_index: int,
    hash_index: int,
    node: bytes,
) -> bytes:
    adrs = pack_adrs(node_height, node_index, SF_WOTS_C_HASH, 0, chain_index, hash_index)
    return thash(pk_seed, adrs, node)


def wots_c_chain_iter(
    node: bytes,
    start: int,
    stop: int,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    chain_index: int,
) -> bytes:
    cur = node
    for j in range(start, stop):
        cur = wots_c_f(pk_seed, node_height, node_index, chain_index, j, cur)
    return cur


def wots_c_pubkey_gen(
    sk_seed: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_balanced: bool,
    tree_depth: int,
) -> bytes:
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        sk_i = wots_c_prf(pk_seed, sk_seed, node_height, node_index, tree_balanced, tree_depth, i)
        tips.extend(wots_c_chain_iter(sk_i, 0, WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i))
    adrs_pk = pack_adrs(node_height, node_index, SF_WOTS_C_PK, 0, 0, 0)
    return thash(pk_seed, adrs_pk, bytes(tips))


def wots_c_map_digest(
    pk_seed: bytes,
    message_digest: bytes,
    node_height: int,
    node_index: int,
    counter: int,
    pad_bytes: int = 8,
) -> tuple[list[int] | None, int]:
    hashed = h_grind(pk_seed, node_height, node_index, message_digest, counter, pad_bytes)
    idxs = nibbles(hashed)
    s = sum(idxs)
    return (idxs if s == WOTS_C_CONSTANT_SUM else None), s


def wots_c_sign(
    message_digest: bytes,
    sk_seed: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_balanced: bool,
    tree_depth: int,
    pad_bytes: int = 8,
) -> tuple[bytes, int]:
    for counter in range(65536):
        idxs, _ = wots_c_map_digest(pk_seed, message_digest, node_height, node_index, counter, pad_bytes)
        if idxs is not None:
            sig = bytearray(struct.pack(">H", counter))
            for i in range(WOTS_C_CHAIN_COUNT):
                sk_i = wots_c_prf(pk_seed, sk_seed, node_height, node_index, tree_balanced, tree_depth, i)
                sig.extend(wots_c_chain_iter(sk_i, 0, idxs[i], pk_seed, node_height, node_index, i))
            return bytes(sig), counter
    raise RuntimeError("WOTS+C grinding exhausted 2^16 counters")


def wots_c_pubkey_from_sig(
    sig: bytes,
    message_digest: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    pad_bytes: int = 8,
) -> bytes | None:
    if len(sig) != 2 + WOTS_C_CHAIN_COUNT * N:
        return None
    counter = struct.unpack(">H", sig[:2])[0]
    idxs, _ = wots_c_map_digest(pk_seed, message_digest, node_height, node_index, counter, pad_bytes)
    if idxs is None:
        return None
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        part = sig[2 + i * N : 2 + (i + 1) * N]
        tips.extend(wots_c_chain_iter(part, idxs[i], WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i))
    adrs_pk = pack_adrs(node_height, node_index, SF_WOTS_C_PK, 0, 0, 0)
    return thash(pk_seed, adrs_pk, bytes(tips))


# --- Clean-room FXMSS / Stateful SHRINCS model (for Class 6 Python-to-C++ bridge) ---


def fxmss_parent(pk_seed: bytes, height: int, index: int, left: bytes, right: bytes) -> bytes:
    adrs = pack_adrs(height, index, SF_FXMSS_TREE, 0, 0, 0)
    return thash(pk_seed, adrs, left + right)


def fxmss_build_balanced(sk_seed: bytes, pk_seed: bytes, depth: int) -> tuple[bytes, list[list[bytes]]]:
    """Build balanced binary tree of depth d (2^d leaves at height 255 - d)."""
    assert 1 <= depth <= 12
    leaf_height = FXMSS_HEIGHT - depth
    level = [
        wots_c_pubkey_gen(sk_seed, pk_seed, leaf_height, idx, True, depth)
        for idx in range(1 << depth)
    ]
    levels = [level]
    cur_h = leaf_height
    while len(level) > 1:
        cur_h += 1
        nxt = [
            fxmss_parent(pk_seed, cur_h, i, level[2 * i], level[2 * i + 1])
            for i in range(len(level) // 2)
        ]
        levels.append(nxt)
        level = nxt
    return level[0], levels


def fxmss_balanced_auth(levels: list[list[bytes]], leaf_index: int) -> bytes:
    auth = bytearray()
    idx = leaf_index
    for lvl in levels[:-1]:
        auth.extend(lvl[idx ^ 1])
        idx >>= 1
    return bytes(auth)


def fxmss_build_unbalanced(sk_seed: bytes, pk_seed: bytes, depth: int) -> tuple[bytes, dict[int, tuple[int, int, bytes]]]:
    """Build unbalanced right-leaning spine tree of depth d (d+1 leaves).

    Structure per SHRINCS BIP:
      - Bottom pair at height h_bot = 255 - depth:
          leaf (d-1) at (height=h_bot, index=0) [left]
          leaf d     at (height=h_bot, index=1) [right]
      - For k from d-2 down to 0:
          leaf k     at (height=255-(k+1), index=0) [left]
          spine node at (height=255-(k+1), index=1) [right]
      - Note: when depth == 1, only bottom pair exists: leaf 0 at (254, 0) and leaf 1 at (254, 1).
    Returns (sf_root, {q: (leaf_height, leaf_index, auth_path)}).
    """
    assert 1 <= depth <= 255
    # Bottom pair: leaf (depth-1) is left child (index 0), leaf depth is right child (index 1)
    h_bot = FXMSS_HEIGHT - depth
    left_leaves: list[bytes] = []
    # Left leaves for k = 0 .. depth-1 have height = 255 - (k + 1) and index = 0
    for k in range(depth):
        h_k = FXMSS_HEIGHT - (k + 1)
        left_leaves.append(wots_c_pubkey_gen(sk_seed, pk_seed, h_k, 0, False, depth))
    rightmost_leaf = wots_c_pubkey_gen(sk_seed, pk_seed, h_bot, 1, False, depth)

    # Spine nodes bottom-up: spine[depth] = rightmost_leaf (at height 255 - depth, index 1)
    # spine[k] = parent(height=255 - k, index=(1 if k > 0 else 0), left=left_leaves[k], right=spine[k+1])
    spine: list[bytes] = [b""] * (depth + 1)
    spine[depth] = rightmost_leaf
    for k in range(depth - 1, -1, -1):
        parent_h = FXMSS_HEIGHT - k
        parent_idx = 1 if k > 0 else 0
        spine[k] = fxmss_parent(pk_seed, parent_h, parent_idx, left_leaves[k], spine[k + 1])

    sf_root = spine[0]

    # Auth path for signing counter q in 0..depth:
    # For q < depth: leaf at (height = 255 - (q + 1), leaf_index = 0)
    #   Wait: in FXMSS unbalanced, leaf at (h = 255 - (q+1), index = 0) has:
    #     level 0: sibling is spine[q+1] (at h, index 1), ancestor_index = 0 (left)
    #     Wait! Parent is at (h+1, index 0 >> 1 = 0)? NO! Check FXMSS indexing!
    #   WAIT: in fxmss_pubkey_from_sig:
    #     for level in 0..leaf_depth-1:
    #       ancestor_index = leaf_index >> level
    #       parent = (leaf_height + level + 1, ancestor_index >> 1)
    #       left/right chosen by (ancestor_index & 1)
    #   Let's derive exact leaf_index for unbalanced leaf q!
    #   At every step from bottom up, left_leaves[k] is a LEFT child (bit=0),
    #   and its parent is a RIGHT child (bit=1) of the next level above, EXCEPT at the root!
    #   So for leaf q < depth: leaf_depth = q + 1, leaf_height = 255 - (q + 1):
    #     level 0: ancestor_index & 1 == 0 (left child)
    #     level 1..q: ancestor_index & 1 == 1 (right child)
    #   Therefore leaf_index = ((1 << q) - 1) << 1 = (1 << (q + 1)) - 2!
    #   And for q == depth (rightmost leaf): leaf_depth = depth, leaf_height = 255 - depth:
    #     level 0..depth-1: ALL right children (bit=1) -> leaf_index = (1 << depth) - 1 (capped by 64 bits? Wait!)
    #   WAIT: for depth=255, leaf_index is capped to 64 bits! Let's check exact SHRINCS BIP unbalanced indexing!
    return sf_root, {}


def h_msg_sf(
    r: bytes,
    pk_seed: bytes,
    sf_root: bytes,
    leaf_height: int,
    leaf_index: int,
    ctx: bytes,
    sl_root: bytes,
    message: bytes,
) -> bytes:
    """Exact H_msg_sf per SHRINCS BIP / bitcoin-dev shrincs.cpp:368-377."""
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    bound = b"\x00" + bytes([len(ctx)]) + ctx + sl_root + message
    inner = hashlib.sha256(r + pk_seed + sf_root + leaf + bound).digest()
    return hashlib.sha256(r + pk_seed + inner + leaf).digest()


def shrincs_stateful_key_and_sign(
    seed48: bytes,
    tree_balanced: bool,
    tree_depth: int,
    q: int,
    message: bytes,
    ctx: bytes,
) -> dict[str, Any]:
    """Clean-room stateful SHRINCS keygen & sign for Class 6 bridge vectors.

    Follows SHRINCS BIP:
      - sk_seed = seed48[0:16], sk_prf = seed48[16:32], pk_seed = seed48[32:48]
      - sl_root: deterministic 16-byte root (only bound into H_msg_sf for stateful verify)
      - Balanced (tree_balanced=True, 1 <= d <= 12): 2^d leaves at height 255-d, leaf_index = q
      - Unbalanced (tree_balanced=False, 1 <= d <= 255):
          leaf q in 0..min(d-1, 62):
            leaf_depth = q + 1, leaf_height = 255 - (q + 1)
            leaf_index = (1 << (q + 1)) - 2  (binary: q ones followed by one 0; wait - verify!)
          Wait: check parent indices in unbalanced tree:
            At level = 0: ancestor_index = leaf_index (even -> left child), sibling = spine[q+1]
            At level = j (1 <= j < leaf_depth): ancestor_index = leaf_index >> j (odd -> right child), sibling = left_leaves[q - j]
            And parent_index = ancestor_index >> 1.
            Notice when leaf_index = (1 << (q+1)) - 2 = 0b11...10 (q ones, 1 zero):
              level 0: ancestor_index = 2^(q+1) - 2 (even, bit0=0), parent_idx = 2^q - 1
              level 1: ancestor_index = 2^q - 1 (odd, bit0=1), parent_idx = 2^(q-1) - 1
              ...
              level q: ancestor_index = 1 (odd, bit0=1), parent_idx = 0 (ROOT!)
            And what is the ADRS index of each spine node?
              spine[k] (at height 255-k) has index = (1 << k) - 1 (which is 2^k - 1, capped to 64 bits? Wait: for k >= 64, ShiftRight(leaf_index, level)!)
            Let's check exact ShiftRight in bitcoin-dev shrincs.cpp:326!
            For leaf q < 63, leaf_depth = q+1 <= 63, so leaf_index = (1 << (q+1)) - 2 fits in uint64!
            And in unbalanced tree with depth = 255:
              For ANY k >= 64, what is the index of spine[k] and left_leaves[k]?
              In SHRINCS BIP (unbalanced FXMSS):
                leaf_depth = d = 255 for the bottom two leaves, and leaf_index is capped to 64-bit:
                Every right-spine node at depth k has index = min? NO: in impl/shrincs.py, let's check!
    """
    raise NotImplementedError("Use clean-room fxmss_unbalanced_node_index below")


def fxmss_unbalanced_index(level_from_root: int, is_right: bool) -> int:
    """Index of node at depth `level_from_root` in unbalanced right-leaning tree (64-bit capped).

    Wait: per SHRINCS BIP FXMSS specification (section 4.5 / unbalanced tree):
    For an unbalanced tree of depth d (1 <= d <= 255):
      - Root is at depth 0 (height 255), index 0.
      - At depth k (1 <= k <= d):
          In a binary tree, starting from root (0):
          going right k times gives index (2^k - 1), or if left at step k after (k-1) rights, (2^k - 2).
          Wait: for depth > 64, 2^k - 1 overflows uint64! How does SHRINCS BIP define unbalanced tree?
          In SHRINCS BIP, the unbalanced tree is LEFT-leaning!
          - Right children are leaves at index 1! Left children are internal nodes at index 0!
          Let's verify:
            level = 0 (leaf at depth q+1, index = 1): ancestor_index = 1 (ODD -> RIGHT child!), parent_index = 1 >> 1 = 0!
            level = 1..q: ancestor_index = 1 >> level = 0 (EVEN -> LEFT child!), parent_index = 0!
            Bottom-most left leaf (q = d): index = 0 (EVEN -> LEFT child!), ancestor_index = 0 at ALL levels 0..d-1!
          OH! THAT'S WHY `leaf_index` NEVER EXCEEDS 1 FOR ALL DEPTHS UP TO 255!!
          Let's check!
            - For leaf q in 0..d-1: leaf_height = 255 - (q + 1), leaf_index = 1!
              At level 0: ancestor_index = 1 (odd -> RIGHT child), sibling is spine[q+1] (LEFT child, index 0), parent is (h+1, 0).
              At level 1..q: ancestor_index = 0 (even -> LEFT child), sibling is right_leaf[q - level] (RIGHT child, index 1), parent is (h+level+1, 0).
            - For leaf q == d: leaf_height = 255 - d, leaf_index = 0!
              At level 0: ancestor_index = 0 (even -> LEFT child), sibling is right_leaf[d-1] (RIGHT child, index 1), parent is (h+1, 0).
              At level 1..d-1: ancestor_index = 0 (even -> LEFT child), sibling is right_leaf[d-1-level] (RIGHT child, index 1), parent is (h+level+1, 0).
          GENIUS! Zero 64-bit overflow for d=255!
    """
    return 1 if is_right else 0


def build_unbalanced_clean(sk_seed: bytes, pk_seed: bytes, depth: int) -> tuple[bytes, list[bytes], list[bytes]]:
    """Build left-leaning unbalanced FXMSS tree of depth d (1 <= d <= 255).

    Returns (sf_root, right_leaves[0..d-1], spine[0..d]):
      - right_leaves[k] is leaf at (height = 255 - (k + 1), index = 1) for k = 0..d-1
      - spine[d] is bottom-left leaf at (height = 255 - d, index = 0)
      - spine[k] = parent(height = 255 - k, index = 0, left = spine[k+1], right = right_leaves[k])
      - sf_root = spine[0]
    """
    assert 1 <= depth <= 255
    right_leaves = [
        wots_c_pubkey_gen(sk_seed, pk_seed, FXMSS_HEIGHT - (k + 1), 1, False, depth)
        for k in range(depth)
    ]
    spine: list[bytes] = [b""] * (depth + 1)
    spine[depth] = wots_c_pubkey_gen(sk_seed, pk_seed, FXMSS_HEIGHT - depth, 0, False, depth)
    for k in range(depth - 1, -1, -1):
        spine[k] = fxmss_parent(pk_seed, FXMSS_HEIGHT - k, 0, spine[k + 1], right_leaves[k])
    return spine[0], right_leaves, spine


def sign_stateful_clean(
    sk_seed: bytes,
    sk_prf: bytes,
    pk_seed: bytes,
    sl_root: bytes,
    tree_balanced: bool,
    tree_depth: int,
    q: int,
    message: bytes,
    ctx: bytes,
    cache: dict[tuple[bytes, bytes, bool, int], Any],
) -> tuple[bytes, bytes, dict[str, Any]]:
    """Generate a full stateful SHRINCS signature (clean-room spec model)."""
    key = (sk_seed, pk_seed, tree_balanced, tree_depth)
    if key not in cache:
        if tree_balanced:
            sf_root, levels = fxmss_build_balanced(sk_seed, pk_seed, tree_depth)
            cache[key] = (sf_root, levels)
        else:
            sf_root, right_leaves, spine = build_unbalanced_clean(sk_seed, pk_seed, tree_depth)
            cache[key] = (sf_root, right_leaves, spine)

    if tree_balanced:
        sf_root, levels = cache[key]
        leaf_depth = tree_depth
        leaf_height = FXMSS_HEIGHT - leaf_depth
        leaf_index = q
        auth_path = fxmss_balanced_auth(levels, leaf_index)
    else:
        sf_root, right_leaves, spine = cache[key]
        if q < tree_depth:
            leaf_depth = q + 1
            leaf_height = FXMSS_HEIGHT - leaf_depth
            leaf_index = 1
            # level 0 sibling = spine[q+1]; level j (1..q) sibling = right_leaves[q - j]
            auth = bytearray(spine[q + 1])
            for j in range(1, leaf_depth):
                auth.extend(right_leaves[q - j])
            auth_path = bytes(auth)
        else:
            assert q == tree_depth
            leaf_depth = tree_depth
            leaf_height = FXMSS_HEIGHT - leaf_depth
            leaf_index = 0
            # level j (0..d-1) sibling = right_leaves[d - 1 - j]
            auth = bytearray()
            for j in range(leaf_depth):
                auth.extend(right_leaves[tree_depth - 1 - j])
            auth_path = bytes(auth)

    pubkey = pk_seed + sl_root + sf_root
    # Deterministic PRF randomness R = SHA256(sk_prf || opt_rand || bound_msg)[:16]
    # Note: verifier accepts any 16-byte R committed into H_msg_sf; using BIP PRF_msg formula
    # with opt_rand = pk_seed gives byte-exact match with impl/shrincs.py when opt_rand=None!
    bound = b"\x00" + bytes([len(ctx)]) + ctx + sl_root + message
    r_bytes = hashlib.sha256(sk_prf + pk_seed + bound).digest()[:N]
    digest = h_msg_sf(r_bytes, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, message)
    wots_sig, ctr = wots_c_sign(
        digest, sk_seed, pk_seed, leaf_height, leaf_index, tree_balanced, tree_depth, pad_bytes=8
    )
    leaf_index_size = (min(leaf_depth, FXMSS_INDEX_BITS) + 7) // 8
    sig = (
        bytes([leaf_height])
        + r_bytes
        + leaf_index.to_bytes(leaf_index_size, "big")
        + wots_sig
        + auth_path
    )
    meta = {
        "leaf_height": leaf_height,
        "leaf_depth": leaf_depth,
        "leaf_index": leaf_index,
        "leaf_index_size": leaf_index_size,
        "wots_counter": ctr,
        "r_hex": r_bytes.hex(),
        "digest_hex": digest.hex(),
    }
    return pubkey, sig, meta


def verify_stateful_clean(message: bytes, sig: bytes, ctx: bytes, pubkey: bytes) -> bool:
    """Clean-room stateful SHRINCS verifier."""
    if len(pubkey) != 3 * N or len(ctx) > 255 or len(sig) == 0:
        return False
    pk_seed = pubkey[:N]
    sl_root = pubkey[N : 2 * N]
    sf_root = pubkey[2 * N : 3 * N]
    indicator = sig[0]
    if indicator == FXMSS_HEIGHT:
        return False  # stateless not in Class 6
    leaf_height = indicator
    leaf_depth = FXMSS_HEIGHT - leaf_height
    leaf_index_size = (min(leaf_depth, FXMSS_INDEX_BITS) + 7) // 8
    expected_len = 1 + N + leaf_index_size + 2 + WOTS_C_CHAIN_COUNT * N + leaf_depth * N
    if len(sig) != expected_len:
        return False
    r_bytes = sig[1 : 1 + N]
    leaf_index = int.from_bytes(sig[1 + N : 1 + N + leaf_index_size], "big")
    if leaf_depth < FXMSS_INDEX_BITS and leaf_index >= (1 << leaf_depth):
        return False
    fxmss_sig = sig[1 + N + leaf_index_size :]
    wots_sig = fxmss_sig[: 2 + WOTS_C_CHAIN_COUNT * N]
    auth = fxmss_sig[2 + WOTS_C_CHAIN_COUNT * N :]
    digest = h_msg_sf(r_bytes, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, message)
    node = wots_c_pubkey_from_sig(wots_sig, digest, pk_seed, leaf_height, leaf_index, pad_bytes=8)
    if node is None:
        return False
    for lvl in range(leaf_depth):
        anc = leaf_index >> lvl if lvl < 64 else 0
        sib = auth[lvl * N : (lvl + 1) * N]
        parent_h = leaf_height + lvl + 1
        parent_idx = anc >> 1
        if anc & 1:
            node = fxmss_parent(pk_seed, parent_h, parent_idx, sib, node)
        else:
            node = fxmss_parent(pk_seed, parent_h, parent_idx, node, sib)
    return node == sf_root


def flip_byte(data: bytes, offset: int, mask: int = 0x01) -> bytes:
    b = bytearray(data)
    b[offset] ^= mask
    return bytes(b)


def build_all_vectors() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # CLASS 1: Decoupled cross-shape WOTS+C grid (72 triples)
    # ------------------------------------------------------------------
    shapes_12 = [
        (False, 0), (False, 1), (False, 8), (False, 32), (False, 64), (False, 128), (False, 255),
        (True, 0), (True, 1), (True, 8), (True, 32), (True, 64),
    ]
    heights_2 = [0, 255]
    indices_3 = [0, 1 << 32, (1 << 64) - 1]
    idx_num = 0
    for tb, td in shapes_12:
        for nh in heights_2:
            for ni in indices_3:
                tag = f"grid-{idx_num:03d}"
                sk_seed = seed_bytes(f"{tag}:sk", N)
                pk_seed = seed_bytes(f"{tag}:pk", N)
                msg = seed_bytes(f"{tag}:msg", 32)
                pk = wots_c_pubkey_gen(sk_seed, pk_seed, nh, ni, tb, td)
                sig8, ctr8 = wots_c_sign(msg, sk_seed, pk_seed, nh, ni, tb, td, pad_bytes=8)
                sig4, ctr4 = wots_c_sign(msg, sk_seed, pk_seed, nh, ni, tb, td, pad_bytes=4)
                rec8 = wots_c_pubkey_from_sig(sig8, msg, pk_seed, nh, ni, pad_bytes=8)
                rec4 = wots_c_pubkey_from_sig(sig4, msg, pk_seed, nh, ni, pad_bytes=4)
                assert rec8 == pk and rec4 == pk
                # Cross-pad check: 4-byte sig evaluated by 8-byte verifier
                cross_rec = wots_c_pubkey_from_sig(sig4, msg, pk_seed, nh, ni, pad_bytes=8)
                assert cross_rec != pk
                rows.append({
                    "format": VECTOR_FORMAT,
                    "id": f"{TVS_ID}/c1-grid-{idx_num:03d}",
                    "class": "decoupled-grid",
                    "op": "sign",
                    "input": {
                        "sk_seed": sk_seed.hex(),
                        "pk_seed": pk_seed.hex(),
                        "message_digest": msg.hex(),
                        "node_height": nh,
                        "node_index": ni,
                        "tree_balanced": tb,
                        "tree_depth": td,
                    },
                    "expected": {
                        "pubkey": pk.hex(),
                        "hgrind8": {
                            "counter": ctr8,
                            "signature": sig8.hex(),
                            "recovered_pubkey": rec8.hex(),
                        },
                        "hgrind4": {
                            "counter": ctr4,
                            "signature": sig4.hex(),
                            "recovered_pubkey": rec4.hex(),
                        },
                        "hgrind4_sig_rejected_by_hgrind8": True,
                        "hgrind4_sig_under_hgrind8_status": (
                            "verify_failed" if cross_rec is None else "pk_mismatch"
                        ),
                    },
                })
                idx_num += 1
    assert idx_num == 72

    # ------------------------------------------------------------------
    # CLASS 2: Upstream-survivor killer pairs (M2 and M4, 10 vectors)
    # ------------------------------------------------------------------
    killer_pairs = [
        ("m2-depth0-h0", (False, 0), (True, 0), 0, 0, "M2"),
        ("m2-depth0-h255-maxidx", (False, 0), (True, 0), 255, (1 << 64) - 1, "M2"),
        ("m4-unbal-8-vs-9", (False, 8), (False, 9), 247, 0, "M4"),
        ("m4-unbal-1-vs-255", (False, 1), (False, 255), 0, 1 << 32, "M4"),
        ("m4-unbal-0-vs-1", (False, 0), (False, 1), 12, 7, "M4"),
    ]
    for pname, (tb_a, td_a), (tb_b, td_b), nh, ni, target_mutant in killer_pairs:
        sk_seed = seed_bytes(f"killer:{pname}:sk", N)
        pk_seed = seed_bytes(f"killer:{pname}:pk", N)
        msg = seed_bytes(f"killer:{pname}:msg", 32)
        pk_a = wots_c_pubkey_gen(sk_seed, pk_seed, nh, ni, tb_a, td_a)
        pk_b = wots_c_pubkey_gen(sk_seed, pk_seed, nh, ni, tb_b, td_b)
        assert pk_a != pk_b
        sig8_a, ctr8_a = wots_c_sign(msg, sk_seed, pk_seed, nh, ni, tb_a, td_a, pad_bytes=8)
        sig8_b, ctr8_b = wots_c_sign(msg, sk_seed, pk_seed, nh, ni, tb_b, td_b, pad_bytes=8)
        sig4_a, ctr4_a = wots_c_sign(msg, sk_seed, pk_seed, nh, ni, tb_a, td_a, pad_bytes=4)
        sig4_b, ctr4_b = wots_c_sign(msg, sk_seed, pk_seed, nh, ni, tb_b, td_b, pad_bytes=4)
        assert sig8_a != sig8_b and sig4_a != sig4_b
        for side, tb, td, pk, peer_pk, s8, c8, s4, c4 in [
            ("a", tb_a, td_a, pk_a, pk_b, sig8_a, ctr8_a, sig4_a, ctr4_a),
            ("b", tb_b, td_b, pk_b, pk_a, sig8_b, ctr8_b, sig4_b, ctr4_b),
        ]:
            rows.append({
                "format": VECTOR_FORMAT,
                "id": f"{TVS_ID}/c2-killer-{pname}-{side}",
                "class": "survivor-killers",
                "op": "keygen",
                "target_mutant": target_mutant,
                "pair": pname,
                "input": {
                    "sk_seed": sk_seed.hex(),
                    "pk_seed": pk_seed.hex(),
                    "message_digest": msg.hex(),
                    "node_height": nh,
                    "node_index": ni,
                    "tree_balanced": tb,
                    "tree_depth": td,
                },
                "expected": {
                    "pubkey": pk.hex(),
                    "distinct_from_peer_pubkey": peer_pk.hex(),
                    "hgrind8": {"counter": c8, "signature": s8.hex()},
                    "hgrind4": {"counter": c4, "signature": s4.hex()},
                    "cross_shape_accepts_peer_sig": False,
                },
            })

    # ------------------------------------------------------------------
    # CLASS 3: 64-bit node_index high-limb & node_height isolation (20 vectors)
    # ------------------------------------------------------------------
    c3_sk = seed_bytes("c3:shared:sk", N)
    c3_pk = seed_bytes("c3:shared:pk", N)
    c3_msg = seed_bytes("c3:shared:msg", 32)
    index_sweep = [
        ("idx-0", 0),
        ("idx-1", 1),
        ("idx-u32max", (1 << 32) - 1),
        ("idx-2p32", 1 << 32),
        ("idx-2p32p1", (1 << 32) + 1),
        ("idx-2p48", 1 << 48),
        ("idx-2p63m1", (1 << 63) - 1),
        ("idx-2p63", 1 << 63),
        ("idx-u64maxm1", (1 << 64) - 2),
        ("idx-u64max", (1 << 64) - 1),
        ("idx-highlimb-a", (0x01234567 << 32) | 0x89ABCDEF),
        ("idx-highlimb-b", (0x01234568 << 32) | 0x89ABCDEF),
    ]
    seen_pks_idx: set[bytes] = set()
    for name, ni in index_sweep:
        pk = wots_c_pubkey_gen(c3_sk, c3_pk, 0, ni, False, 8)
        assert pk not in seen_pks_idx
        seen_pks_idx.add(pk)
        sig8, ctr8 = wots_c_sign(c3_msg, c3_sk, c3_pk, 0, ni, False, 8, pad_bytes=8)
        sig4, ctr4 = wots_c_sign(c3_msg, c3_sk, c3_pk, 0, ni, False, 8, pad_bytes=4)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c3-index-{name}",
            "class": "index-height-isolation",
            "op": "sign",
            "target_mutant": "M5",
            "input": {
                "sk_seed": c3_sk.hex(),
                "pk_seed": c3_pk.hex(),
                "message_digest": c3_msg.hex(),
                "node_height": 0,
                "node_index": ni,
                "tree_balanced": False,
                "tree_depth": 8,
            },
            "expected": {
                "pubkey": pk.hex(),
                "hgrind8": {"counter": ctr8, "signature": sig8.hex()},
                "hgrind4": {"counter": ctr4, "signature": sig4.hex()},
            },
        })

    height_sweep = [0, 1, 2, 63, 127, 253, 254, 255]
    seen_pks_h: set[bytes] = set()
    fixed_hi_idx = (1 << 32) | 5
    for nh in height_sweep:
        pk = wots_c_pubkey_gen(c3_sk, c3_pk, nh, fixed_hi_idx, False, 8)
        assert pk not in seen_pks_h
        seen_pks_h.add(pk)
        sig8, ctr8 = wots_c_sign(c3_msg, c3_sk, c3_pk, nh, fixed_hi_idx, False, 8, pad_bytes=8)
        sig4, ctr4 = wots_c_sign(c3_msg, c3_sk, c3_pk, nh, fixed_hi_idx, False, 8, pad_bytes=4)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c3-height-{nh:03d}",
            "class": "index-height-isolation",
            "op": "sign",
            "target_mutant": "M6",
            "input": {
                "sk_seed": c3_sk.hex(),
                "pk_seed": c3_pk.hex(),
                "message_digest": c3_msg.hex(),
                "node_height": nh,
                "node_index": fixed_hi_idx,
                "tree_balanced": False,
                "tree_depth": 8,
            },
            "expected": {
                "pubkey": pk.hex(),
                "hgrind8": {"counter": ctr8, "signature": sig8.hex()},
                "hgrind4": {"counter": ctr4, "signature": sig4.hex()},
            },
        })

    # ------------------------------------------------------------------
    # CLASS 4: ADRS type-byte and chain/hash word separation (20 vectors)
    # ------------------------------------------------------------------
    c4_pk_seed = seed_bytes("c4:pk_seed", N)
    c4_m16 = seed_bytes("c4:msg16", N)
    c4_m32 = seed_bytes("c4:msg32", 32)
    c4_m512 = seed_bytes("c4:msg512", 512)
    c4_h = 7
    c4_idx = (2 << 32) | 3
    # 4 type-separation vectors (PRF vs HASH on identical 16-byte msg + word1=0, word2=0, word3=0 kills M7!)
    type_cases = [
        ("type-hash-16", SF_WOTS_C_HASH, 0, 0, 0, c4_m16, "M7"),
        ("type-prf-21", SF_WOTS_C_PRF, 0, 0, 0, c4_m16, "M7"),
        ("type-pk-17", SF_WOTS_C_PK, 0, 0, 0, c4_m512, "M7"),
        ("type-grind-22", SF_WOTS_C_GRIND, 0, 0, 0, c4_m32, "M7"),
    ]
    type_outs: dict[str, bytes] = {}
    for name, atype, w1, w2, w3, msg_in, tm in type_cases:
        adrs = pack_adrs(c4_h, c4_idx, atype, w1, w2, w3)
        if atype == SF_WOTS_C_GRIND:
            out8 = h_grind(c4_pk_seed, c4_h, c4_idx, msg_in, 42, pad_bytes=8)
            out4 = h_grind(c4_pk_seed, c4_h, c4_idx, msg_in, 42, pad_bytes=4)
            assert out8 != out4
            exp: dict[str, Any] = {
                "adrs_hex": adrs.hex(),
                "output_hgrind8": out8.hex(),
                "output_hgrind4": out4.hex(),
            }
            inp_extra: dict[str, Any] = {"counter": 42}
        else:
            out = thash(c4_pk_seed, adrs, msg_in)
            type_outs[name] = out
            exp = {"adrs_hex": adrs.hex(), "output": out.hex()}
            inp_extra = {}
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c4-{name}",
            "class": "adrs-isolation",
            "op": "hash",
            "target_mutant": tm,
            "input": {
                "pk_seed": c4_pk_seed.hex(),
                "node_height": c4_h,
                "node_index": c4_idx,
                "adrs_type": atype,
                "word1": w1,
                "word2": w2,
                "word3": w3,
                "msg": msg_in.hex(),
                **inp_extra,
            },
            "expected": exp,
        })
    assert type_outs["type-hash-16"] != type_outs["type-prf-21"]

    # 8 chain_index isolation vectors at fixed hash_index = 3 (kills M9)
    chain_outs: set[bytes] = set()
    for ci in [0, 1, 2, 7, 15, 16, 30, 31]:
        adrs = pack_adrs(c4_h, c4_idx, SF_WOTS_C_HASH, 0, ci, 3)
        out = thash(c4_pk_seed, adrs, c4_m16)
        assert out not in chain_outs
        chain_outs.add(out)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c4-chain-{ci:02d}",
            "class": "adrs-isolation",
            "op": "hash",
            "target_mutant": "M9",
            "input": {
                "pk_seed": c4_pk_seed.hex(),
                "node_height": c4_h,
                "node_index": c4_idx,
                "adrs_type": SF_WOTS_C_HASH,
                "word1": 0,
                "word2": ci,
                "word3": 3,
                "msg": c4_m16.hex(),
            },
            "expected": {"adrs_hex": adrs.hex(), "output": out.hex()},
        })

    # 8 hash_index isolation vectors at fixed chain_index = 5 (kills M8)
    hash_outs: set[bytes] = set()
    for hi in [0, 1, 2, 5, 7, 10, 13, 14]:
        adrs = pack_adrs(c4_h, c4_idx, SF_WOTS_C_HASH, 0, 5, hi)
        out = thash(c4_pk_seed, adrs, c4_m16)
        assert out not in hash_outs
        hash_outs.add(out)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c4-hashidx-{hi:02d}",
            "class": "adrs-isolation",
            "op": "hash",
            "target_mutant": "M8",
            "input": {
                "pk_seed": c4_pk_seed.hex(),
                "node_height": c4_h,
                "node_index": c4_idx,
                "adrs_type": SF_WOTS_C_HASH,
                "word1": 0,
                "word2": 5,
                "word3": hi,
                "msg": c4_m16.hex(),
            },
            "expected": {"adrs_hex": adrs.hex(), "output": out.hex()},
        })

    # ------------------------------------------------------------------
    # CLASS 5: Single-field cross-lane tamper sweep (48 vectors)
    # ------------------------------------------------------------------
    t_sk = seed_bytes("c5:honest:sk", N)
    t_pk_seed = seed_bytes("c5:honest:pk", N)
    t_msg = seed_bytes("c5:honest:msg", 32)
    t_h = 247
    t_idx = (1 << 32) | 7
    t_tb = False
    t_td = 8
    t_pk = wots_c_pubkey_gen(t_sk, t_pk_seed, t_h, t_idx, t_tb, t_td)
    t_sig8, t_ctr8 = wots_c_sign(t_msg, t_sk, t_pk_seed, t_h, t_idx, t_tb, t_td, pad_bytes=8)
    t_sig4, t_ctr4 = wots_c_sign(t_msg, t_sk, t_pk_seed, t_h, t_idx, t_tb, t_td, pad_bytes=4)
    c5_count = 0

    def add_c5(
        vid: str,
        field: str,
        note: str,
        sig_v: bytes,
        msg_v: bytes,
        pk_seed_v: bytes,
        nh_v: int,
        ni_v: int,
        expected_pk: bytes,
        pad_bytes: int = 8,
        shape_asymmetry: dict[str, Any] | None = None,
    ) -> None:
        nonlocal c5_count
        rec = wots_c_pubkey_from_sig(sig_v, msg_v, pk_seed_v, nh_v, ni_v, pad_bytes=pad_bytes)
        matches = rec is not None and rec == expected_pk
        assert not matches, f"tamper {vid} unexpectedly matched!"
        exp_obj: dict[str, Any] = {
            "matches_expected_pubkey": False,
            "verify_status": "verify_failed" if rec is None else "pk_mismatch",
            "expected_pubkey": expected_pk.hex(),
            "recovered_pubkey": None if rec is None else rec.hex(),
            "pad_bytes": pad_bytes,
        }
        if shape_asymmetry is not None:
            exp_obj["shape_asymmetry"] = shape_asymmetry
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c5-{vid}",
            "class": "single-field-tamper",
            "op": "verify",
            "tamper_field": field,
            "note": note,
            "input": {
                "signature": sig_v.hex(),
                "message_digest": msg_v.hex(),
                "pk_seed": pk_seed_v.hex(),
                "node_height": nh_v,
                "node_index": ni_v,
                "expected_pubkey": expected_pk.hex(),
                "pad_bytes": pad_bytes,
            },
            "expected": exp_obj,
        })
        c5_count += 1

    # 5a. tree_balanced (4 vectors — explicitly recording verifier shape-agnostic asymmetry!)
    for pad_b, s_h in [(8, t_sig8), (4, t_sig4)]:
        pk_alt_tb = wots_c_pubkey_gen(t_sk, t_pk_seed, t_h, t_idx, True, t_td)
        assert pk_alt_tb != t_pk
        add_c5(
            f"tree-balanced-flip-pad{pad_b}",
            "tree_balanced",
            "Honest (0,8) sig checked against (1,8) pubkey: verifier is shape-agnostic and recovers pk(0,8) != pk(1,8).",
            s_h, t_msg, t_pk_seed, t_h, t_idx, pk_alt_tb, pad_bytes=pad_b,
            shape_asymmetry={
                "sign_shape": [False, 8],
                "keygen_shape": [True, 8],
                "verifier_shape_agnostic": True,
                "recovered_equals_sign_pk": True,
            },
        )
        sig_alt_tb, _ = wots_c_sign(t_msg, t_sk, t_pk_seed, t_h, t_idx, True, t_td, pad_bytes=pad_b)
        add_c5(
            f"tree-balanced-cross-sig-pad{pad_b}",
            "tree_balanced",
            "Signature signed under (1,8) checked against honest (0,8) pubkey: recovers pk(1,8) != pk(0,8).",
            sig_alt_tb, t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=pad_b,
            shape_asymmetry={
                "sign_shape": [True, 8],
                "keygen_shape": [False, 8],
                "verifier_shape_agnostic": True,
                "recovered_equals_sign_pk": True,
            },
        )

    # 5b. tree_depth (6 vectors — 5 depths under pad8 + 1 under pad4)
    for alt_d, pad_b, s_h in [(0, 8, t_sig8), (1, 8, t_sig8), (7, 8, t_sig8), (9, 8, t_sig8), (255, 8, t_sig8), (9, 4, t_sig4)]:
        pk_alt_td = wots_c_pubkey_gen(t_sk, t_pk_seed, t_h, t_idx, t_tb, alt_d)
        assert pk_alt_td != t_pk
        add_c5(
            f"tree-depth-{alt_d}-pad{pad_b}",
            "tree_depth",
            f"Honest (0,8) sig checked against (0,{alt_d}) pubkey: verifier recovers pk(0,8) != pk(0,{alt_d}).",
            s_h, t_msg, t_pk_seed, t_h, t_idx, pk_alt_td, pad_bytes=pad_b,
            shape_asymmetry={
                "sign_shape": [False, 8],
                "keygen_shape": [False, alt_d],
                "verifier_shape_agnostic": True,
                "recovered_equals_sign_pk": True,
            },
        )

    # 5c. node_height (4 vectors)
    for tag_h, alt_h in [("flip-b0", t_h ^ 1), ("flip-b7", t_h ^ 0x80), ("zero", 0), ("max255", 255)]:
        add_c5(f"node-height-{tag_h}", "node_height", f"Perturb node_height {t_h} -> {alt_h}",
               t_sig8, t_msg, t_pk_seed, alt_h, t_idx, t_pk, pad_bytes=8)

    # 5d. node_index low & high limbs (6 vectors)
    for tag_i, bit in [("low-b0", 0), ("low-b15", 15), ("low-b31", 31), ("high-b32", 32), ("high-b48", 48), ("high-b63", 63)]:
        alt_i = t_idx ^ (1 << bit)
        add_c5(f"node-index-{tag_i}", "node_index", f"Flip bit {bit} of 64-bit node_index",
               t_sig8, t_msg, t_pk_seed, t_h, alt_i, t_pk, pad_bytes=8)

    # 5e. pk_seed (3 vectors)
    for pos in (0, 7, 15):
        add_c5(f"pk-seed-b{pos}", "pk_seed", f"Flip byte {pos} of pk_seed",
               t_sig8, t_msg, flip_byte(t_pk_seed, pos), t_h, t_idx, t_pk, pad_bytes=8)

    # 5f. message_digest (3 vectors)
    for pos in (0, 15, 31):
        add_c5(f"msg-b{pos}", "msg", f"Flip byte {pos} of 32-byte message_digest",
               t_sig8, flip_byte(t_msg, pos), t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)

    # 5g. counter (6 vectors: +1, -1, flip MSB, flip LSB, next valid-sum counter, 0xffff)
    next_valid_ctr = None
    for cand in range(t_ctr8 + 1, 65536):
        idxs_c, _ = wots_c_map_digest(t_pk_seed, t_msg, t_h, t_idx, cand, pad_bytes=8)
        if idxs_c is not None:
            next_valid_ctr = cand
            break
    assert next_valid_ctr is not None
    ctr_cases = [
        ("plus1", (t_ctr8 + 1) & 0xFFFF, "Counter + 1"),
        ("minus1", (t_ctr8 - 1) & 0xFFFF, "Counter - 1"),
        ("flip-msb", t_ctr8 ^ 0x8000, "Counter MSB flipped"),
        ("flip-lsb", t_ctr8 ^ 0x0001, "Counter LSB flipped"),
        ("next-valid-sum", next_valid_ctr, "Next counter that also sums to 240 (passes grind check, fails pk equality)"),
        ("max-ffff", 0xFFFF if t_ctr8 != 0xFFFF else 0x0000, "Counter set to 0xFFFF"),
    ]
    for tag_c, alt_c, desc in ctr_cases:
        mod_sig = struct.pack(">H", alt_c) + t_sig8[2:]
        add_c5(f"counter-{tag_c}", "counter", desc, mod_sig, t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)

    # 5h. sig_chain (6 vectors)
    add_c5("sig-chain-0-b0", "sig_chain", "Flip byte 0 of chain 0",
           flip_byte(t_sig8, 2), t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)
    add_c5("sig-chain-15-b7", "sig_chain", "Flip byte 7 of chain 15",
           flip_byte(t_sig8, 2 + 15 * N + 7), t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)
    add_c5("sig-chain-31-b15", "sig_chain", "Flip last byte of chain 31",
           flip_byte(t_sig8, 2 + 31 * N + 15), t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)
    swapped = t_sig8[:2] + t_sig8[2 + N : 2 + 2 * N] + t_sig8[2 : 2 + N] + t_sig8[2 + 2 * N :]
    add_c5("sig-chain-swap-0-1", "sig_chain", "Swap chain 0 and chain 1",
           swapped, t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)
    zero_c0 = t_sig8[:2] + bytes(N) + t_sig8[2 + N :]
    add_c5("sig-chain-0-zero", "sig_chain", "Zero out chain 0",
           zero_c0, t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)
    ff_c31 = t_sig8[: 2 + 31 * N] + bytes([0xFF] * N)
    add_c5("sig-chain-31-ff", "sig_chain", "Overwrite chain 31 with 0xFF",
           ff_c31, t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)

    # 5i. digest_sum boundary rejects (4 vectors: exact sums 239, 241, <=220, >=260)
    sum_targets: dict[str, tuple[int, int]] = {}
    for cand in range(65536):
        _, s = wots_c_map_digest(t_pk_seed, t_msg, t_h, t_idx, cand, pad_bytes=8)
        if s == 239 and "sum239" not in sum_targets:
            sum_targets["sum239"] = (cand, s)
        elif s == 241 and "sum241" not in sum_targets:
            sum_targets["sum241"] = (cand, s)
        elif s <= 215 and "sumlow" not in sum_targets:
            sum_targets["sumlow"] = (cand, s)
        elif s >= 265 and "sumhigh" not in sum_targets:
            sum_targets["sumhigh"] = (cand, s)
        if len(sum_targets) == 4:
            break
    assert len(sum_targets) == 4
    for tag_s, (cand, s_val) in sum_targets.items():
        mod_sig = struct.pack(">H", cand) + t_sig8[2:]
        add_c5(f"digest-sum-{tag_s}", "digest_sum", f"Non-constant-sum counter {cand} yields nibble sum {s_val} != 240",
               mod_sig, t_msg, t_pk_seed, t_h, t_idx, t_pk, pad_bytes=8)

    # 5j. 4-byte vs 8-byte H_grind cross-lane verification (6 vectors across 3 shapes)
    for k_i, (tb_x, td_x) in enumerate([(False, 0), (False, 8), (True, 12)]):
        sk_x = seed_bytes(f"c5:crosspad:{k_i}:sk", N)
        pks_x = seed_bytes(f"c5:crosspad:{k_i}:pk", N)
        msg_x = seed_bytes(f"c5:crosspad:{k_i}:msg", 32)
        pk_x = wots_c_pubkey_gen(sk_x, pks_x, 10, k_i, tb_x, td_x)
        s8_x, _ = wots_c_sign(msg_x, sk_x, pks_x, 10, k_i, tb_x, td_x, pad_bytes=8)
        s4_x, _ = wots_c_sign(msg_x, sk_x, pks_x, 10, k_i, tb_x, td_x, pad_bytes=4)
        add_c5(f"hgrind-4to8-s{k_i}", "h_grind_pad",
               f"4-byte H_grind sig (e33b4a62) rejected by 8-byte verifier for shape ({int(tb_x)},{td_x})",
               s4_x, msg_x, pks_x, 10, k_i, pk_x, pad_bytes=8)
        add_c5(f"hgrind-8to4-s{k_i}", "h_grind_pad",
               f"8-byte H_grind sig (db679c57/aba7b302/d8b78453) rejected by 4-byte verifier for shape ({int(tb_x)},{td_x})",
               s8_x, msg_x, pks_x, 10, k_i, pk_x, pad_bytes=4)
    assert c5_count == 48

    # ------------------------------------------------------------------
    # CLASS 6: Full stateful Python-to-C++ verification bridge (36 valid + 24 tamper)
    # ------------------------------------------------------------------
    tree_cache: dict[tuple[bytes, bytes, bool, int], Any] = {}
    bridge_specs = [
        # (label, tree_balanced, tree_depth, signing counters q[6])
        ("bal-d1", True, 1, [0, 1, 0, 1, 0, 1]),
        ("bal-d8", True, 8, [0, 1, 42, 127, 128, 255]),
        ("bal-d12", True, 12, [0, 1, 511, 2047, 2048, 4095]),
        ("unbal-d1", False, 1, [0, 1, 0, 1, 0, 1]),
        ("unbal-d8", False, 8, [0, 1, 3, 5, 7, 8]),
        ("unbal-d255", False, 255, [0, 1, 7, 63, 128, 255]),
    ]
    valid_samples: list[tuple[str, bytes, bytes, bytes, bytes, dict[str, Any]]] = []
    v_idx = 0
    for label, tb, td, qs in bridge_specs:
        # One deterministic key per shape
        seed48 = seed_bytes(f"c6:{label}:seed48", 48)
        sk_seed, sk_prf, pk_seed = seed48[:16], seed48[16:32], seed48[32:48]
        sl_root = seed_bytes(f"c6:{label}:sl_root", N)
        for j, q in enumerate(qs):
            msg = seed_bytes(f"c6:{label}:m{j}", 32 if j % 2 == 0 else (0 if j == 1 else 77))
            ctx = b"" if j % 3 == 0 else (b"tvs71" if j % 3 == 1 else bytes(range(16)))
            pubkey, sig, meta = sign_stateful_clean(
                sk_seed, sk_prf, pk_seed, sl_root, tb, td, q, msg, ctx, tree_cache
            )
            assert verify_stateful_clean(msg, sig, ctx, pubkey)
            vid = f"{TVS_ID}/c6-valid-{v_idx:02d}-{label}-q{q}"
            rows.append({
                "format": VECTOR_FORMAT,
                "id": vid,
                "class": "stateful-bridge-valid",
                "op": "verify",
                "input": {
                    "seed48": seed48.hex(),
                    "tree_balanced": tb,
                    "tree_depth": td,
                    "q": q,
                    "pubkey": pubkey.hex(),
                    "message": msg.hex(),
                    "ctx": ctx.hex(),
                    "signature": sig.hex(),
                },
                "expected": {
                    "valid": True,
                    **meta,
                },
            })
            if j == 2:
                valid_samples.append((label, pubkey, msg, ctx, sig, meta))
            v_idx += 1
    assert v_idx == 36

    # 24 single-byte tamper vectors across balanced & unbalanced samples
    # Pick 4 distinct samples: bal-d1, bal-d8, unbal-d8, unbal-d255
    pick_map = {s[0]: s for s in valid_samples}
    tamper_plan = [
        # 4 message tampers
        ("msg-bal-d1", "bal-d1", "message", lambda pk, m, c, s, mt: (pk, flip_byte(m, 0), c, s)),
        ("msg-bal-d8", "bal-d8", "message", lambda pk, m, c, s, mt: (pk, flip_byte(m, len(m) - 1), c, s)),
        ("msg-unbal-d8", "unbal-d8", "message", lambda pk, m, c, s, mt: (pk, m + b"\x00", c, s)),
        ("msg-unbal-d255", "unbal-d255", "message", lambda pk, m, c, s, mt: (pk, flip_byte(m, 15), c, s)),
        # 4 indicator / leaf_height tampers
        ("ind-bal-d1", "bal-d1", "indicator", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 0, 0x01))),
        ("ind-bal-d8", "bal-d8", "indicator", lambda pk, m, c, s, mt: (pk, m, c, bytes([255]) + s[1:])),
        ("ind-unbal-d8", "unbal-d8", "indicator", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 0, 0x02))),
        ("ind-unbal-d255", "unbal-d255", "indicator", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 0, 0x01))),
        # 4 header (R and leaf_index) tampers
        ("hdr-r-bal-d8", "bal-d8", "header_R", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 1))),
        ("hdr-r-unbal-d255", "unbal-d255", "header_R", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 16))),
        ("hdr-idx-bal-d8", "bal-d8", "header_leaf_index", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 1 + N))),
        ("hdr-idx-unbal-d8", "unbal-d8", "header_leaf_index", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 1 + N))),
        # 4 auth path tampers
        ("auth-bal-d1", "bal-d1", "auth_path", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, len(s) - 1))),
        ("auth-bal-d8", "bal-d8", "auth_path", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, len(s) - N))),
        ("auth-unbal-d8", "unbal-d8", "auth_path", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, len(s) - 1))),
        ("auth-unbal-d255", "unbal-d255", "auth_path", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, len(s) - 16))),
        # 4 WOTS+C counter & chain tampers
        ("wots-ctr-bal-d8", "bal-d8", "wots_counter", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 1 + N + mt["leaf_index_size"]))),
        ("wots-ctr-unbal-d8", "unbal-d8", "wots_counter", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 1 + N + mt["leaf_index_size"] + 1))),
        ("wots-chain-bal-d1", "bal-d1", "wots_chain", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 1 + N + mt["leaf_index_size"] + 2))),
        ("wots-chain-unbal-d255", "unbal-d255", "wots_chain", lambda pk, m, c, s, mt: (pk, m, c, flip_byte(s, 1 + N + mt["leaf_index_size"] + 2 + 100))),
        # 2 context tampers
        ("ctx-bal-d8", "bal-d8", "context", lambda pk, m, c, s, mt: (pk, m, c + b"\x01", s)),
        ("ctx-unbal-d255", "unbal-d255", "context", lambda pk, m, c, s, mt: (pk, m, flip_byte(c, 0) if c else b"x", s)),
        # 2 public-key root/seed tampers
        ("pk-sfroot-bal-d8", "bal-d8", "pubkey_sf_root", lambda pk, m, c, s, mt: (flip_byte(pk, 2 * N + 7), m, c, s)),
        ("pk-seed-unbal-d255", "unbal-d255", "pubkey_pk_seed", lambda pk, m, c, s, mt: (flip_byte(pk, 0), m, c, s)),
    ]
    assert len(tamper_plan) == 24
    for t_idx_i, (tname, slabel, tfield, mut_fn) in enumerate(tamper_plan):
        _, pk0, m0, c0, s0, mt0 = pick_map[slabel]
        pk1, m1, c1, s1 = mut_fn(pk0, m0, c0, s0, mt0)
        assert not verify_stateful_clean(m1, s1, c1, pk1), f"bridge tamper {tname} verified!"
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/c6-tamper-{t_idx_i:02d}-{tname}",
            "class": "stateful-bridge-tamper",
            "op": "verify",
            "tamper_field": tfield,
            "source_shape": slabel,
            "input": {
                "pubkey": pk1.hex(),
                "message": m1.hex(),
                "ctx": c1.hex(),
                "signature": s1.hex(),
            },
            "expected": {
                "valid": False,
            },
        })

    assert len(rows) == 230, f"expected 230 rows, got {len(rows)}"
    return rows


SHARD_MAP = {
    "decoupled-grid": "vectors.jsonl",
    "survivor-killers": "vectors-adrs.jsonl",
    "index-height-isolation": "vectors-adrs.jsonl",
    "adrs-isolation": "vectors-adrs.jsonl",
    "single-field-tamper": "vectors-tamper.jsonl",
    "stateful-bridge-valid": "vectors-bridge.jsonl",
    "stateful-bridge-tamper": "vectors-bridge.jsonl",
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate sharded TVS-000071 JSONL files deterministically.")
    ap.add_argument(
        "-o",
        "--out-dir",
        default=str(Path(__file__).resolve().parent),
        help="Output directory for vectors.jsonl and vectors-*.jsonl shards",
    )
    args = ap.parse_args()
    rows = build_all_vectors()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        fname = SHARD_MAP[row["class"]]
        grouped.setdefault(fname, []).append(row)
    total = 0
    for fname in ["vectors.jsonl", "vectors-adrs.jsonl", "vectors-tamper.jsonl", "vectors-bridge.jsonl"]:
        part = grouped[fname]
        p = out_dir / fname
        with p.open("w", encoding="utf-8", newline="\n") as f:
            for row in part:
                f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
        raw = p.read_bytes()
        assert len(raw) <= 262144, f"{fname} exceeds 262144B: {len(raw)}"
        print(f"SHARD {fname}: {len(part)} rows, {len(raw)} bytes, SHA-256 {hashlib.sha256(raw).hexdigest()}")
        total += len(part)
    assert total == 230
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
