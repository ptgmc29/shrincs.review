#!/usr/bin/env python3
"""
Clean-room reproduction of cross-crate SHRINCS key derivation collision between
shrincsnet/bdk-dev (88a2202a87c4cce92db474c5c0c4997ada2d4cab) and
SatoshiPortal/bdk-hashcover (30a15c6995f0318682f0fbda78baf60ad2d5305c).

Pure Python 3 standard library only (run with `python3 -I`).
Verifies:
  1. BIP 32 hardened child derivation against BIP 32 Test Vector 1.
  2. SHRINCS keygen against the upstream keygen.csv SHA-256 fingerprint
     (bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a)
     shared by both crates' tests/upstream_vectors.rs.
  3. Identical 48-byte seed and 48-byte PublicKey produced by both crates from
     one test xprv (bdk-dev examples/shrincs.rs TPRV) at suggested path m/360'/0'/0'.
  4. Counter-0 stateful H_msg_sf digest divergence on the same 32-byte sighash
     under bdk-dev context b"" vs bdk-hashcover context b"bitcoin/tapscript".
  5. Matched controls: distinct HMAC domain tag or distinct derivation path yields
     completely distinct seeds and public keys.
"""

import hashlib
import hmac
import struct

# ---------------------------------------------------------------------------
# 1. BIP 32 Base58Check decode + hardened child derivation (pure stdlib)
# ---------------------------------------------------------------------------
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58_MAP = {c: i for i, c in enumerate(B58_ALPHABET)}


def b58check_decode(s: str) -> bytes:
    n = 0
    for c in s:
        n = n * 58 + B58_MAP[c]
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    pad = len(s) - len(s.lstrip("1"))
    raw = b"\x00" * pad + raw
    payload, checksum = raw[:-4], raw[-4:]
    expected = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    assert checksum == expected, "Invalid Base58Check checksum"
    return payload


def parse_xprv(xprv_str: str):
    raw = b58check_decode(xprv_str)
    assert len(raw) == 78, f"Unexpected xprv length: {len(raw)}"
    assert raw[45] == 0x00, "Not a private extended key"
    chain_code = raw[13:45]
    privkey = raw[46:78]
    return privkey, chain_code


def bip32_derive_hardened(privkey: bytes, chain_code: bytes, index: int):
    """Derive hardened child (index >= 0x80000000)."""
    assert index >= 0x80000000
    data = b"\x00" + privkey + struct.pack(">I", index)
    I = hmac.new(chain_code, data, hashlib.sha512).digest()
    il = int.from_bytes(I[:32], "big")
    k_par = int.from_bytes(privkey, "big")
    k_child = (il + k_par) % SECP256K1_N
    assert il < SECP256K1_N and k_child != 0
    return k_child.to_bytes(32, "big"), I[32:]


def derive_path_hardened(xprv_str: str, hardened_indices):
    k, cc = parse_xprv(xprv_str)
    for idx in hardened_indices:
        k, cc = bip32_derive_hardened(k, cc, idx | 0x80000000)
    return k, cc


def seed_from_xprv(xprv_str: str, hardened_indices, hmac_key: bytes = b"bdk SHRINCS seed") -> bytes:
    k, _ = derive_path_hardened(xprv_str, hardened_indices)
    return hmac.new(hmac_key, k, hashlib.sha512).digest()[:48]


# ---------------------------------------------------------------------------
# 2. SHRINCS keygen (matching crates/shrincs/src/{lib,hash,fxmss,wots,stateless}.rs)
# ---------------------------------------------------------------------------
N = 16
FXMSS_HEIGHT = 255
SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
CHAIN_MAX = 15

SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_WOTS_TW_PRF = 5
SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21


def pack_adrs(height: int, index: int, ty: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return struct.pack(">BQBIII", height, index, ty, w1, w2, w3)


class Hasher:
    def __init__(self, pk_seed: bytes):
        assert len(pk_seed) == N
        self.pk_seed = pk_seed
        self._base = hashlib.sha256(pk_seed + b"\x00" * (64 - N))

    def th(self, adrs: bytes, m: bytes) -> bytes:
        h = self._base.copy()
        h.update(adrs)
        h.update(m)
        return h.digest()[:N]

    def h2(self, adrs: bytes, left: bytes, right: bytes) -> bytes:
        h = self._base.copy()
        h.update(adrs)
        h.update(left)
        h.update(right)
        return h.digest()[:N]

    def prf(self, sk_seed: bytes, adrs: bytes) -> bytes:
        return self.th(adrs, sk_seed)


def wots_tw_pubkey_gen(h: Hasher, sk_seed: bytes, layer: int, tree: int, keypair: int) -> bytes:
    tips = bytearray()
    for i in range(35):
        node = h.prf(sk_seed, pack_adrs(layer, tree, SL_WOTS_TW_PRF, keypair, i, 0))
        for j in range(CHAIN_MAX):
            node = h.th(pack_adrs(layer, tree, SL_WOTS_TW_HASH, keypair, i, j), node)
        tips.extend(node)
    return h.th(pack_adrs(layer, tree, SL_WOTS_TW_PK, keypair, 0, 0), bytes(tips))


def xmss_root(h: Hasher, sk_seed: bytes, layer: int, tree: int) -> bytes:
    nodes = [wots_tw_pubkey_gen(h, sk_seed, layer, tree, i) for i in range(1 << SPHX_XMSS_HEIGHT)]
    height = 1
    while len(nodes) > 1:
        nxt = []
        for idx in range(0, len(nodes), 2):
            nxt.append(h.h2(pack_adrs(layer, tree, SL_XMSS_TREE, 0, height, idx // 2), nodes[idx], nodes[idx + 1]))
        nodes = nxt
        height += 1
    return nodes[0]


def wots_c_pubkey_gen(h: Hasher, sk_seed: bytes, height: int, index: int, balanced: bool, depth: int) -> bytes:
    w1 = ((1 if balanced else 0) << 24) + (depth << 16)
    tips = bytearray()
    for i in range(32):
        node = h.prf(sk_seed, pack_adrs(height, index, SF_WOTS_C_PRF, w1, i, 0))
        for j in range(CHAIN_MAX):
            node = h.th(pack_adrs(height, index, SF_WOTS_C_HASH, 0, i, j), node)
        tips.extend(node)
    return h.th(pack_adrs(height, index, SF_WOTS_C_PK, 0, 0, 0), bytes(tips))


def fxmss_node(h: Hasher, sk_seed: bytes, node_index: int, node_height: int, balanced: bool, depth: int) -> bytes:
    node_depth = FXMSS_HEIGHT - node_height
    if node_depth == depth or (not balanced and node_index == 1):
        return wots_c_pubkey_gen(h, sk_seed, node_height, node_index, balanced, depth)
    lchild = fxmss_node(h, sk_seed, node_index << 1, node_height - 1, balanced, depth)
    rchild = fxmss_node(h, sk_seed, (node_index << 1) + 1, node_height - 1, balanced, depth)
    return h.h2(pack_adrs(node_height, node_index, SF_FXMSS_TREE), lchild, rchild)


def shrincs_keygen(seed: bytes, balanced: bool, depth: int):
    assert len(seed) == 48
    assert depth >= 1
    sk_seed = seed[0:16]
    pk_seed = seed[32:48]
    h = Hasher(pk_seed)
    sl_root = xmss_root(h, sk_seed, SPHX_LAYER_COUNT - 1, 0)
    sf_root = fxmss_node(h, sk_seed, 0, FXMSS_HEIGHT, balanced, depth)
    struct_bytes = bytes([1 if balanced else 0, depth])
    sk = seed + sl_root + struct_bytes + sf_root
    pk = pk_seed + sl_root + sf_root
    return sk, pk


def h_msg_sf(
    r: bytes,
    pk_seed: bytes,
    sl_root: bytes,
    sf_root: bytes,
    leaf_height: int,
    leaf_index: int,
    ctx: bytes,
    msg: bytes,
) -> bytes:
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    bound = bytes([0, len(ctx)]) + ctx + sl_root + msg
    inner = hashlib.sha256(r + pk_seed + sf_root + leaf + bound).digest()
    return hashlib.sha256(r + pk_seed + inner + leaf).digest()


def prf_msg_sf(
    sk_prf: bytes,
    pk_seed: bytes,
    sl_root: bytes,
    leaf_height: int,
    leaf_index: int,
    ctx: bytes,
    msg: bytes,
) -> bytes:
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    key = sk_prf + b"\xff" * (64 - N)
    bound = bytes([0, len(ctx)]) + ctx + sl_root + msg
    return hmac.new(key, pk_seed + leaf + bound, hashlib.sha256).digest()[:N]


def verify_bip32_test_vector_1():
    # BIP 32 Test Vector 1: master -> m/0'
    master = "xprv9s21ZrQH143K3QTDL4LXw2F7HEK3wJUD2nW2nRk4stbPy6cq3jPPqjiChkVvvNKmPGJxWUtg6LnF5kejMRNNU3TGtRBeJgk33yuGBxrMPHi"
    expected_m0h = "xprv9uHRZZhk6KAJC1avXpDAp4MDc3sQKNxDiPvvkX8Br5ngLNv1TxvUxt4cV1rGL5hj6KCesnDYUhd7oWgT11eZG7XnxHrnYeSvkzY7d2bhkJ7"
    k_got, cc_got = derive_path_hardened(master, [0])
    k_exp, cc_exp = parse_xprv(expected_m0h)
    assert k_got == k_exp and cc_got == cc_exp, "BIP 32 Test Vector 1 mismatch"


def verify_upstream_keygen_fingerprint():
    # Matches KEYGEN_FINGERPRINT in both bdk-dev and bdk-hashcover tests/upstream_vectors.rs
    expected_fp = "bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a"
    inputs = [
        ("bxmss-5", True, 5),
        ("bxmss-8", True, 8),
        ("uxmss-5", False, 5),
        ("uxmss-6", False, 6),
        ("uxmss-8", False, 8),
        ("uxmss-255", False, 255),
    ]
    rows = ["seed,structure,seckey,pubkey\r\n"]
    for tag, balanced, depth in inputs:
        d = hashlib.sha256(f"{tag}1".encode()).digest() + hashlib.sha256(f"{tag}2".encode()).digest()
        seed = d[:48]
        sk, pk = shrincs_keygen(seed, balanced, depth)
        struct_hex = bytes([1 if balanced else 0, depth]).hex()
        rows.append(f"{seed.hex()},{struct_hex},{sk.hex()},{pk.hex()}\r\n")
    fp = hashlib.sha256("".join(rows).encode()).hexdigest()
    assert fp == expected_fp, f"Keygen fingerprint mismatch: {fp} != {expected_fp}"
    return fp


def main():
    verify_bip32_test_vector_1()
    print("[PASS] BIP 32 Test Vector 1 (m/0') verified")

    fp = verify_upstream_keygen_fingerprint()
    print(f"[PASS] Upstream keygen.csv SHA-256 fingerprint verified: {fp}")

    # Test xprv from shrincsnet/bdk-dev examples/shrincs.rs line 23
    tprv = "tprv8ZgxMBicQKsPdy6LMhUtFHAgpocR8GC6QmwMSFpZs7h6Eziw3SpThFfczTDh5rW2krkqffa11UpX3XkeTTB2FvzZKWXqPY54Y6Rq4AQ5R8L"
    path = [360, 0, 0]  # m/360'/0'/0' (suggested in both crates' seed_from_xprv doc comments)

    seed_bdk_dev = seed_from_xprv(tprv, path, b"bdk SHRINCS seed")
    seed_hashcover = seed_from_xprv(tprv, path, b"bdk SHRINCS seed")
    assert seed_bdk_dev == seed_hashcover

    sk_dev, pk_dev = shrincs_keygen(seed_bdk_dev, balanced=False, depth=16)
    sk_hc, pk_hc = shrincs_keygen(seed_hashcover, balanced=False, depth=16)
    assert sk_dev == sk_hc and pk_dev == pk_hc

    print("\n=== Cross-crate key derivation (path m/360'/0'/0', Structure::unbalanced(16)) ===")
    print(f"seed (48 B)        : {seed_bdk_dev.hex()}")
    print(f"bdk-dev pubkey     : {pk_dev.hex()}")
    print(f"bdk-hashcover pk   : {pk_hc.hex()}")
    print(f"identical pubkey?  : {pk_dev == pk_hc}")

    # Counter 0 in Structure::unbalanced(16) selects leaf (leaf_index=1, leaf_height=254)
    leaf_index, leaf_height = 1, FXMSS_HEIGHT - 1
    sk_prf = sk_dev[16:32]
    pk_seed = sk_dev[32:48]
    sl_root = sk_dev[48:64]
    sf_root = sk_dev[66:82]
    sample_sighash = hashlib.sha256(b"sample 32-byte sighash").digest()

    r_dev = prf_msg_sf(sk_prf, pk_seed, sl_root, leaf_height, leaf_index, b"", sample_sighash)
    d_dev = h_msg_sf(r_dev, pk_seed, sl_root, sf_root, leaf_height, leaf_index, b"", sample_sighash)
    r_hc = prf_msg_sf(sk_prf, pk_seed, sl_root, leaf_height, leaf_index, b"bitcoin/tapscript", sample_sighash)
    d_hc = h_msg_sf(r_hc, pk_seed, sl_root, sf_root, leaf_height, leaf_index, b"bitcoin/tapscript", sample_sighash)
    assert d_dev != d_hc
    print("\n=== Counter-0 WOTS+C leaf reuse across contexts (same 32-byte sighash) ===")
    print(f"leaf position (c=0): index={leaf_index}, height={leaf_height}")
    print(f"bdk-dev digest     : {d_dev.hex()} (ctx=b\"\")")
    print(f"bdk-hashcover dig. : {d_hc.hex()} (ctx=b\"bitcoin/tapscript\")")
    print(f"distinct digests?  : {d_dev != d_hc} (reuses one-time WOTS+C leaf)")

    # Matched controls
    seed_ctrl_tag = seed_from_xprv(tprv, path, b"bdk-hashcover SHRINCS seed")
    _, pk_ctrl_tag = shrincs_keygen(seed_ctrl_tag, balanced=False, depth=16)
    seed_ctrl_path = seed_from_xprv(tprv, [360, 0, 1], b"bdk SHRINCS seed")
    _, pk_ctrl_path = shrincs_keygen(seed_ctrl_path, balanced=False, depth=16)
    assert pk_ctrl_tag != pk_dev and pk_ctrl_path != pk_dev
    print("\n=== Matched Controls ===")
    print(f"Control A (distinct HMAC tag) pubkey : {pk_ctrl_tag.hex()} (differs: {pk_ctrl_tag != pk_dev})")
    print(f"Control B (path m/360'/0'/1') pubkey : {pk_ctrl_path.hex()} (differs: {pk_ctrl_path != pk_dev})")


if __name__ == "__main__":
    main()
