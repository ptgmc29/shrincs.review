#!/usr/bin/env python3
"""
Clean-room verification for FND-162990 on SHRINCS/libshrincs@8d3798fe60f0
(PIN-R4-libshrincs-full).

Demonstrates with real SHA-256 (matching proof/spec.v L424-505, L589-622 and
slh/bridge/{nodes,xmss,hypertree,fors}.v):
  1. hypertree_sign(tree=0, leaf=512) returns Some (3520 B) signing under
     phantom layer-0 XMSS tree node_index=1 (WOTS-TW keys 512..1023), and
     hypertree_verify(tree=0, leaf=512, sl_root) returns True against the
     GENUINE sl_root (matching shrincs_slh_spec_hypertree_correct,
     slh/bridge/hypertree.v:65-69, which omits leaf < 512), whereas BIP v0.2.0
     (impl/shrincs.py:1071,1110,1154,1193) rejects leaf_index >= 512.
  2. hypertree_sign(tree=2^36, leaf=0) returns Some (3520 B) verifying True
     against phantom top-layer root (layer=4, tree=1) and False against
     real sl_root, whereas BIP v0.2.0 (impl/shrincs.py:1153,1192) rejects
     tree_index >= 2^36.
  3. xmss_node accepts out-of-tree height=10 (> SPHX_XMSS_HEIGHT=9) and
     out-of-tree index=512 (>= 2^9), as proved total by
     shrincs_slh_spec_xmss_node_total (slh/bridge/nodes.v:22-24,139-148),
     diverging from BIP v0.2.0 (impl/shrincs.py:1028-1029).
  4. fors_node accepts out-of-tree height=14 (> SPHX_FORS_HEIGHT=13) and
     out-of-tree index=81920 (>= 10*2^13), as proved total by
     shrincs_slh_spec_fors_node_total (slh/bridge/nodes.v:150-159),
     diverging from BIP v0.2.0 (impl/shrincs.py:1440-1441).
"""

import hashlib

SPHX_XMSS_HEIGHT = 9
SPHX_LAYER_COUNT = 5
SPHX_TREE_INDEX_BITS = 36
SPHX_FORS_HEIGHT = 13
SPHX_FORS_COUNT = 10

WOTS_TW_CHAIN_COUNT = 35
WOTS_TW_CHAINS_SIZE = 35 * 16  # 560
SPHX_XMSS_SIGNATURE_SIZE = WOTS_TW_CHAINS_SIZE + SPHX_XMSS_HEIGHT * 16  # 704
HYPERTREE_SIGNATURE_SIZE = SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE  # 3520

# SLH-DSA address tags from proof/spec.v
SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_FORS_TREE = 3
SL_WOTS_TW_PRF = 5
SL_FORS_PRF = 6


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def adrs(layer: int, tree: int, tag: int, kp: int, a: int, b: int) -> bytes:
    return (
        bytes([layer])
        + tree.to_bytes(8, "big")
        + bytes([tag])
        + kp.to_bytes(4, "big")
        + a.to_bytes(4, "big")
        + b.to_bytes(4, "big")
    )


def th(pk_seed: bytes, adrs_b: bytes, msg: bytes) -> bytes:
    return sha256(pk_seed + b"\x00" * 48 + adrs_b + msg)[:16]


def wots_tw_digits(msg16: bytes) -> list[int]:
    # 32 nibbles + 3-nibble checksum (max 32*15=480)
    ds = []
    for b in msg16:
        ds.append((b >> 4) & 0xF)
        ds.append(b & 0xF)
    csum = sum(15 - d for d in ds)
    ds.append((csum >> 8) & 0xF)
    ds.append((csum >> 4) & 0xF)
    ds.append(csum & 0xF)
    return ds


def wots_tw_chain(node: bytes, start: int, stop: int, pk_seed: bytes, layer: int, tree: int, kp: int, ch: int) -> bytes:
    for pos in range(start, stop):
        node = th(pk_seed, adrs(layer, tree, SL_WOTS_TW_HASH, kp, ch, pos), node)
    return node


def wots_tw_pk_gen(sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    tips = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        sk_i = th(pk_seed, adrs(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        tips += wots_tw_chain(sk_i, 0, 15, pk_seed, layer, tree, kp, i)
    return th(pk_seed, adrs(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), bytes(tips))


def wots_tw_sign(msg16: bytes, sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    ds = wots_tw_digits(msg16)
    out = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        sk_i = th(pk_seed, adrs(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        out += wots_tw_chain(sk_i, 0, ds[i], pk_seed, layer, tree, kp, i)
    return bytes(out)


def wots_tw_pk_from_sig(sig: bytes, msg16: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    ds = wots_tw_digits(msg16)
    tips = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        part = sig[i * 16 : (i + 1) * 16]
        tips += wots_tw_chain(part, ds[i], 15, pk_seed, layer, tree, kp, i)
    return th(pk_seed, adrs(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), bytes(tips))


# Memoized exact mirror of proof/spec.v xmss_node (L424-448): no height<=9 or index<2^(9-h) check
_xmss_cache = {}
def xmss_node_libshrincs(sk_seed: bytes, idx: int, h: int, pk_seed: bytes, layer: int, tree: int):
    key = (layer, tree, h, idx)
    if key in _xmss_cache:
        return _xmss_cache[key]
    if h == 0:
        res = wots_tw_pk_gen(sk_seed, pk_seed, layer, tree, idx)
    else:
        lchild = 2 * idx
        if not (lchild + 1 < 2**32):
            return None
        lc = xmss_node_libshrincs(sk_seed, lchild, h - 1, pk_seed, layer, tree)
        rc = xmss_node_libshrincs(sk_seed, lchild + 1, h - 1, pk_seed, layer, tree)
        if lc is None or rc is None:
            return None
        res = th(pk_seed, adrs(layer, tree, SL_XMSS_TREE, 0, h, idx), lc + rc)
    _xmss_cache[key] = res
    return res


def xmss_sign_libshrincs(msg16: bytes, sk_seed: bytes, kp: int, pk_seed: bytes, layer: int, tree: int) -> bytes:
    sig = bytearray(wots_tw_sign(msg16, sk_seed, pk_seed, layer, tree, kp))
    for j in range(SPHX_XMSS_HEIGHT):
        sib_idx = (kp // (2**j)) ^ 1
        sib = xmss_node_libshrincs(sk_seed, sib_idx, j, pk_seed, layer, tree)
        assert sib is not None
        sig += sib
    return bytes(sig)


def xmss_pk_from_sig_libshrincs(kp: int, sig: bytes, msg16: bytes, pk_seed: bytes, layer: int, tree: int) -> bytes:
    node = wots_tw_pk_from_sig(sig[:WOTS_TW_CHAINS_SIZE], msg16, pk_seed, layer, tree, kp)
    auth = sig[WOTS_TW_CHAINS_SIZE:]
    for k in range(SPHX_XMSS_HEIGHT):
        parent_idx = kp // (2 ** (k + 1))
        sib = auth[k * 16 : (k + 1) * 16]
        if (kp // (2**k)) % 2 == 1:
            node = th(pk_seed, adrs(layer, tree, SL_XMSS_TREE, 0, k + 1, parent_idx), sib + node)
        else:
            node = th(pk_seed, adrs(layer, tree, SL_XMSS_TREE, 0, k + 1, parent_idx), node + sib)
    return node


def hypertree_sign_libshrincs(msg16: bytes, sk_seed: bytes, pk_seed: bytes, tree: int, leaf: int) -> bytes:
    out = bytearray()
    m, t, l = msg16, tree, leaf
    for j in range(SPHX_LAYER_COUNT):
        lsig = xmss_sign_libshrincs(m, sk_seed, l, pk_seed, j, t)
        m = xmss_pk_from_sig_libshrincs(l, lsig, m, pk_seed, j, t)
        l = t % (2**SPHX_XMSS_HEIGHT)
        t = t // (2**SPHX_XMSS_HEIGHT)
        out += lsig
    return bytes(out)


def hypertree_verify_libshrincs(msg16: bytes, sig: bytes, pk_seed: bytes, tree: int, leaf: int, sl_root: bytes) -> bool:
    m, t, l = msg16, tree, leaf
    for j in range(SPHX_LAYER_COUNT):
        lsig = sig[j * SPHX_XMSS_SIGNATURE_SIZE : (j + 1) * SPHX_XMSS_SIGNATURE_SIZE]
        m = xmss_pk_from_sig_libshrincs(l, lsig, m, pk_seed, j, t)
        l = t % (2**SPHX_XMSS_HEIGHT)
        t = t // (2**SPHX_XMSS_HEIGHT)
    return m == sl_root


# Exact mirror of proof/spec.v fors_node (L594-622): no height<=13 or index<10*2^(13-h) check
def fors_node_libshrincs(sk_seed: bytes, idx: int, h: int, pk_seed: bytes, layer: int, tree: int, kp: int):
    if h == 0:
        sk = th(pk_seed, adrs(layer, tree, SL_FORS_PRF, kp, 0, idx), sk_seed)
        return th(pk_seed, adrs(layer, tree, SL_FORS_TREE, kp, 0, idx), sk)
    lchild = 2 * idx
    if not (lchild + 1 < 2**32):
        return None
    lc = fors_node_libshrincs(sk_seed, lchild, h - 1, pk_seed, layer, tree, kp)
    rc = fors_node_libshrincs(sk_seed, lchild + 1, h - 1, pk_seed, layer, tree, kp)
    if lc is None or rc is None:
        return None
    return th(pk_seed, adrs(layer, tree, SL_FORS_TREE, kp, h, idx), lc + rc)


def main():
    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    msg16 = sha256(b"FND-162990-slh-bounds")[:16]

    # Genuine sl_root = xmss_node(layer=4, tree=0, height=9, index=0)
    sl_root = xmss_node_libshrincs(sk_seed, 0, 9, pk_seed, 4, 0)
    phantom_top_root = xmss_node_libshrincs(sk_seed, 0, 9, pk_seed, 4, 1)
    assert sl_root != phantom_top_root

    # Case 1: Out-of-range leaf_index = 512 (>= 2^9) STILL verifies against GENUINE sl_root!
    sig1 = hypertree_sign_libshrincs(msg16, sk_seed, pk_seed, tree=0, leaf=512)
    assert len(sig1) == HYPERTREE_SIGNATURE_SIZE
    assert hypertree_verify_libshrincs(msg16, sig1, pk_seed, tree=0, leaf=512, sl_root=sl_root) is True
    # Confirm BIP v0.2.0 rejects leaf=512
    assert not (512 < 2**SPHX_XMSS_HEIGHT)
    print(f"[PASS Case 1] hypertree_sign/verify(tree=0, leaf=512): "
          f"sig={len(sig1)}B (sha256={sha256(sig1).hex()[:16]}...), "
          f"verifies True against GENUINE sl_root={sl_root.hex()}, BIP v0.2.0 asserts leaf<512")

    # Case 2: Out-of-range tree_index = 2^36 verifies against PHANTOM top-layer root (layer=4, tree=1)!
    sig2 = hypertree_sign_libshrincs(msg16, sk_seed, pk_seed, tree=2**36, leaf=0)
    assert len(sig2) == HYPERTREE_SIGNATURE_SIZE
    assert hypertree_verify_libshrincs(msg16, sig2, pk_seed, tree=2**36, leaf=0, sl_root=phantom_top_root) is True
    assert hypertree_verify_libshrincs(msg16, sig2, pk_seed, tree=2**36, leaf=0, sl_root=sl_root) is False
    assert not (2**36 < 2**SPHX_TREE_INDEX_BITS)
    print(f"[PASS Case 2] hypertree_sign/verify(tree=2^36, leaf=0): "
          f"verifies True against PHANTOM root(layer=4,tree=1)={phantom_top_root.hex()}, "
          f"False against sl_root, BIP v0.2.0 asserts tree<2^36")

    # Case 3: Out-of-tree xmss_node height=10 (> 9) and index=512 (>= 2^9)
    n_xmss_idx = xmss_node_libshrincs(sk_seed, 512, 0, pk_seed, 0, 0)
    n_xmss_h10 = xmss_node_libshrincs(sk_seed, 0, 10, pk_seed, 0, 0)
    assert n_xmss_idx is not None and n_xmss_h10 is not None
    print(f"[PASS Case 3] xmss_node(h=0,idx=512)=Some({n_xmss_idx.hex()}), "
          f"xmss_node(h=10,idx=0)=Some({n_xmss_h10.hex()}), BIP v0.2.0 asserts h<=9 and idx<2^(9-h)")

    # Case 4: Out-of-tree fors_node height=14 (> 13) and index=81920 (>= 10*2^13)
    n_fors_idx = fors_node_libshrincs(sk_seed, 81920, 0, pk_seed, 0, 0, 0)
    n_fors_h14 = fors_node_libshrincs(sk_seed, 0, 14, pk_seed, 0, 0, 0)
    assert n_fors_idx is not None and n_fors_h14 is not None
    print(f"[PASS Case 4] fors_node(h=0,idx=81920)=Some({n_fors_idx.hex()}), "
          f"fors_node(h=14,idx=0)=Some({n_fors_h14.hex()}), BIP v0.2.0 asserts h<=13 and idx<10*2^(13-h)")


if __name__ == "__main__":
    main()
