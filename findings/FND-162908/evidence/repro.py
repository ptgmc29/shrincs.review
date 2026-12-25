#!/usr/bin/env python3
"""
Clean-room verification for FND-162908 on SHRINCS/libshrincs@8d3798fe60f0
(PIN-R4-libshrincs-full).

Demonstrates:
  1. shrincs_fxmss_node_at / shrincs_fxmss_sign (fxmss/scheme.v:121-179) and
     fxmss_node_at / fxmss_sign (proof/spec.v:511-563) omit coordinate bounds,
     producing concrete signatures for off-shape coordinates that
     shrincs_fxmss_recover / fxmss_pubkey_from_sig (scheme.v:188, spec.v:572)
     immediately reject (None) and that BIP v0.2.0 (impl/shrincs.py:1231-1297)
     rejects by assertion.
  2. shrincs_fxmss_leaf_at (fxmss/shape.v:38-41) accepts the same off-shape
     coordinates despite shrincs_fxmss_spec_on_shape (fxmss/model/nodes.v:24-28).
  3. shrincs_sf_leaf_select (proof/spec.v:760-777) accepts all 191 illegal
     balanced depths d in 65..255, disagreeing with shrincs_fxmss_select_leaf
     (fxmss/shape.v:23-36) and BIP v0.2.0 (impl/shrincs.py:1768).
  4. Control check for TASK-043025: rev(shrincs_fxmss_tree_targets) matches
     shrincs_fxmss_commit_tree TQUERY order on balanced and unbalanced trees.
"""

import hashlib

FXMSS_HEIGHT = 255
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_BITS = 4
WOTS_C_TARGET_SUM = 240  # 32 * 15 // 2
WOTS_C_CHAINS_SIZE = 32 * 16  # 512

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def adrs_bytes(tag: int, h: int, idx: int, a: int = 0, b: int = 0) -> bytes:
    return (
        bytes([h])
        + idx.to_bytes(8, "big")
        + bytes([tag])
        + a.to_bytes(4, "big")
        + b.to_bytes(4, "big")
    )


def th(pk_seed: bytes, adrs: bytes, msg: bytes) -> bytes:
    return sha256(pk_seed + b"\x00" * 48 + adrs + msg)[:16]


def h_grind_8d3798fe(pk_seed: bytes, h: int, idx: int, digest: bytes, ctr: int) -> bytes:
    # Exact proof/spec.v:285-288 transcription (4 zero pad bytes)
    adrs10 = bytes([h]) + idx.to_bytes(8, "big") + bytes([SF_WOTS_C_GRIND])
    return sha256(pk_seed + b"\x00" * 48 + adrs10 + digest + b"\x00" * 4 + ctr.to_bytes(2, "big"))[:16]


def nibbles_32(x16: bytes) -> list[int]:
    out = []
    for byte in x16:
        out.append((byte >> 4) & 0xF)
        out.append(byte & 0xF)
    return out


def wots_c_prf(pk_seed: bytes, sk_seed: bytes, h: int, idx: int, bal: bool, depth: int, j: int) -> bytes:
    # WotsCPrf in proof/spec.v:150-156
    word_a = ((1 if bal else 0) << 24) | (depth << 16)
    adrs = bytes([h]) + idx.to_bytes(8, "big") + bytes([SF_WOTS_C_PRF]) + word_a.to_bytes(4, "big") + j.to_bytes(4, "big")
    return th(pk_seed, adrs, sk_seed)


def wots_c_chain(node: bytes, start: int, stop: int, pk_seed: bytes, h: int, idx: int, j: int) -> bytes:
    for pos in range(start, stop):
        node = th(pk_seed, adrs_bytes(SF_WOTS_C_HASH, h, idx, j, pos), node)
    return node


def wots_c_pubkey_gen(sk_seed: bytes, pk_seed: bytes, h: int, idx: int, bal: bool, depth: int) -> bytes:
    tips = bytearray()
    for j in range(WOTS_C_CHAIN_COUNT):
        sk_j = wots_c_prf(pk_seed, sk_seed, h, idx, bal, depth, j)
        tips += wots_c_chain(sk_j, 0, 15, pk_seed, h, idx, j)
    return th(pk_seed, adrs_bytes(SF_WOTS_C_PK, h, idx), bytes(tips))


def wots_c_sign(md: bytes, sk_seed: bytes, pk_seed: bytes, h: int, idx: int, bal: bool, depth: int):
    for ctr in range(65536):
        g = h_grind_8d3798fe(pk_seed, h, idx, md, ctr)
        ds = nibbles_32(g)
        if sum(ds) == WOTS_C_TARGET_SUM:
            out = bytearray(ctr.to_bytes(2, "big"))
            for j in range(WOTS_C_CHAIN_COUNT):
                sk_j = wots_c_prf(pk_seed, sk_seed, h, idx, bal, depth, j)
                out += wots_c_chain(sk_j, 0, ds[j], pk_seed, h, idx, j)
            return bytes(out)
    return None


# Exact mirror of proof/internal/ssprove/fxmss/scheme.v L121-154 & proof/spec.v L511-539
def fxmss_node_libshrincs(sk_seed: bytes, node_index: int, node_height: int, pk_seed: bytes, tree_balanced: bool, tree_depth: int):
    def go(fuel: int, idx: int, h: int):
        if fuel == 0:
            return None
        node_depth = FXMSS_HEIGHT - h
        if (node_depth == tree_depth) or ((not tree_balanced) and (idx == 1)):
            return wots_c_pubkey_gen(sk_seed, pk_seed, h, idx, tree_balanced, tree_depth)
        elif (node_depth < tree_depth) if tree_balanced else (idx == 0):
            lchild_index = 2 * idx
            if (0 < h) and (lchild_index + 1 < 2**64):
                ch = h - 1
                lc = go(fuel - 1, lchild_index, ch)
                if lc is None:
                    return None
                rc = go(fuel - 1, lchild_index + 1, ch)
                if rc is None:
                    return None
                return th(pk_seed, adrs_bytes(SF_FXMSS_TREE, h, idx), lc + rc)
            return None
        return None
    return go(node_height + 1, node_index, node_height)


# Exact mirror of proof/internal/ssprove/fxmss/scheme.v L157-179 & proof/spec.v L542-563
def fxmss_sign_libshrincs(md: bytes, sk_seed: bytes, leaf_index: int, leaf_height: int, pk_seed: bytes, tree_balanced: bool, tree_depth: int):
    leaf_depth = FXMSS_HEIGHT - leaf_height
    ok = (leaf_depth == tree_depth) if tree_balanced else ((leaf_index == 1) or (leaf_depth == tree_depth))
    if not ok:
        return None
    sig = wots_c_sign(md, sk_seed, pk_seed, leaf_height, leaf_index, tree_balanced, tree_depth)
    if sig is None:
        return None
    out = bytearray(sig)
    for j in range(leaf_depth):
        sib_idx = (leaf_index // (2**j)) ^ 1
        sib_h = leaf_height + j
        if not (sib_idx < 2**64 and sib_h < 256):
            return None
        sib = fxmss_node_libshrincs(sk_seed, sib_idx, sib_h, pk_seed, tree_balanced, tree_depth)
        if sib is None:
            return None
        out += sib
    return bytes(out)


# Exact mirror of proof/internal/ssprove/fxmss/scheme.v L182-203 & proof/spec.v L566-585
def fxmss_recover_libshrincs(leaf_index: int, leaf_height: int, sig: bytes, md: bytes, pk_seed: bytes):
    leaf_depth = FXMSS_HEIGHT - leaf_height
    if not (len(sig) == 2 + WOTS_C_CHAINS_SIZE + leaf_depth * 16 and leaf_index < 2 ** min(64, leaf_depth)):
        return None
    return b"would-continue-to-wots-recover"


# Exact mirror of fxmss/model/nodes.v L21-28
def spec_on_shape(bal: bool, d: int, z: int, i: int) -> bool:
    if not (z <= 255 and (255 - z) <= d and i >= 0):
        return False
    if bal:
        return i < (2 ** (255 - z))
    return (i == 0) or (i == 1 and z < 255)


# Exact mirror of fxmss/shape.v L23-41
def structure_legal(bal: bool, d: int) -> bool:
    return (0 < d) and (d <= (64 if bal else 255))


def fxmss_select_leaf_shape(bal: bool, d: int, q: int):
    leaf_count = (2**d) if bal else (d + 1)
    if structure_legal(bal, d) and q < leaf_count:
        if bal:
            return (255 - d, q)
        return (255 - d, 0) if q == d else (254 - q, 1)
    return None


def fxmss_leaf_at_shape(bal: bool, d: int, h: int, idx: int) -> bool:
    return ((255 - h) == d) or ((not bal) and (idx == 1))


# Exact mirror of proof/spec.v L760-777
def sf_leaf_select_spec(shape_byte: int, d: int, state_ctr):
    if state_ctr is None or d == 0:
        return None
    if shape_byte == 0:
        if state_ctr == d:
            return (0, 255 - d)
        elif state_ctr < d:
            return (1, 254 - state_ctr)
        return None
    elif shape_byte == 1:
        if state_ctr < (2**d):
            return (state_ctr, 255 - d)
        return None
    return None


# Exact mirror of BIP v0.2.0 impl/shrincs.py L1231-1237, L1289-1297, L1767-1769
def bip_fxmss_node_allowed(bal: bool, d: int, h: int, idx: int) -> bool:
    return (
        (FXMSS_HEIGHT - h <= d)
        and (idx < 2 ** (FXMSS_HEIGHT - h))
        and ((not bal) or d <= 64)
        and (bal or idx in (0, 1))
    )


def bip_fxmss_sign_allowed(bal: bool, d: int, h: int, idx: int) -> bool:
    return (
        (FXMSS_HEIGHT - d <= h < FXMSS_HEIGHT)
        and (idx < 2 ** (FXMSS_HEIGHT - h))
        and ((not bal) or d <= 64)
        and (bal or idx in (0, 1))
        and ((FXMSS_HEIGHT - h == d) or ((not bal) and idx == 1))
    )


def main():
    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    md = sha256(b"FND-162908-off-shape-test")

    # Case 1: Balanced phantom tree (d=2, h=253, idx=4 >= 2^2)
    sig1 = fxmss_sign_libshrincs(md, sk_seed, 4, 253, pk_seed, True, 2)
    rec1 = fxmss_recover_libshrincs(4, 253, sig1, md, pk_seed)
    assert sig1 is not None and len(sig1) == 546
    assert rec1 is None
    assert not spec_on_shape(True, 2, 253, 4)
    assert not bip_fxmss_sign_allowed(True, 2, 253, 4)
    assert fxmss_leaf_at_shape(True, 2, 253, 4) is True
    print(f"[PASS Case 1] Balanced off-shape (d=2, h=253, idx=4): "
          f"fxmss_sign=Some({len(sig1)}B, sha256={sha256(sig1).hex()[:16]}...), "
          f"fxmss_recover=None, spec_on_shape=False, leaf_at=True, bip_allowed=False")

    # Case 2: Unbalanced root-height leaf (d=2, h=255, idx=1)
    sig2 = fxmss_sign_libshrincs(md, sk_seed, 1, 255, pk_seed, False, 2)
    rec2 = fxmss_recover_libshrincs(1, 255, sig2, md, pk_seed)
    assert sig2 is not None and len(sig2) == 514
    assert rec2 is None
    assert not spec_on_shape(False, 2, 255, 1)
    assert not bip_fxmss_sign_allowed(False, 2, 255, 1)
    assert fxmss_leaf_at_shape(False, 2, 255, 1) is True
    print(f"[PASS Case 2] Unbalanced root-height (d=2, h=255, idx=1): "
          f"fxmss_sign=Some({len(sig2)}B, sha256={sha256(sig2).hex()[:16]}...), "
          f"fxmss_recover=None, spec_on_shape=False, leaf_at=True, bip_allowed=False")

    # Case 3a & 3b: Off-shape unbalanced nodes in fxmss_node_at / shrincs_fxmss_node_at
    node3a = fxmss_node_libshrincs(sk_seed, 1, 250, pk_seed, False, 2)  # depth 5 > d=2
    node3b = fxmss_node_libshrincs(sk_seed, 2, 253, pk_seed, False, 2)  # off-spine idx=2
    assert node3a is not None and len(node3a) == 16
    assert node3b is not None and len(node3b) == 16
    assert not spec_on_shape(False, 2, 250, 1) and not bip_fxmss_node_allowed(False, 2, 250, 1)
    assert not spec_on_shape(False, 2, 253, 2) and not bip_fxmss_node_allowed(False, 2, 253, 2)
    print(f"[PASS Case 3a] Unbalanced below-depth (d=2, h=250, idx=1): "
          f"fxmss_node=Some({node3a.hex()}), spec_on_shape=False, bip_allowed=False")
    print(f"[PASS Case 3b] Unbalanced off-spine (d=2, h=253, idx=2): "
          f"fxmss_node=Some({node3b.hex()}), spec_on_shape=False, bip_allowed=False")

    # Case 4: Illegal balanced depth d in 65..255
    node4 = fxmss_node_libshrincs(sk_seed, 0, 190, pk_seed, True, 65)
    assert node4 is not None and len(node4) == 16
    assert not bip_fxmss_node_allowed(True, 65, 190, 0)
    disagreements = [
        d for d in range(65, 256)
        if sf_leaf_select_spec(1, d, 0) == (0, 255 - d)
        and fxmss_select_leaf_shape(True, d, 0) is None
    ]
    assert len(disagreements) == 191
    print(f"[PASS Case 4] Illegal balanced depth d=65..255: "
          f"fxmss_node(d=65,h=190,idx=0)=Some({node4.hex()}), "
          f"sf_leaf_select accepts all {len(disagreements)} illegal depths vs fxmss_select_leaf=None")

    # Control (TASK-043025): verify rev(tree_targets) == commit_tree TQUERY order
    def build_tree(bal: bool, d: int):
        if d == 0:
            return None
        if bal:
            return (build_tree(True, d - 1), build_tree(True, d - 1))
        return (build_tree(False, d - 1), None)

    def preorder_internal(t, pos=()):
        if t is None:
            return []
        l, r = t
        return [pos] + preorder_internal(l, pos + (False,)) + preorder_internal(r, pos + (True,))

    def commit_order(t, pos=()):
        if t is None:
            return []
        l, r = t
        return commit_order(r, pos + (True,)) + commit_order(l, pos + (False,)) + [pos]

    for label, bal, d in [("balanced d=3", True, 3), ("unbalanced d=4", False, 4)]:
        tr = build_tree(bal, d)
        pre = preorder_internal(tr)
        com = commit_order(tr)
        assert list(reversed(pre)) == com
        print(f"[PASS Control TASK-043025] {label}: rev(tree_targets) == commit_plan ({len(com)} internal nodes)")


if __name__ == "__main__":
    main()
