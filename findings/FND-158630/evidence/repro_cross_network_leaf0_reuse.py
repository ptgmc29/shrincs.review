#!/usr/bin/env python3
"""Clean-room reproduction of cross-network SHRINCS key and WOTS+C leaf-0 reuse
in shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab.

Implements from the pinned Rust sources (pure Python stdlib, no external deps):
  1. BIP 32 master key + hardened derivation (xprv mainnet vs tprv signet).
  2. bdk_wallet::shrincs::seed_from_xprv (src/shrincs/mod.rs L148-160).
  3. bdk_shrincs keygen, stateful sign, and verify (crates/shrincs/src/).
  4. FileStateStore open/register/reserve/state (src/shrincs/state.rs L251-346).
  5. Two matched controls: (A) BIP 44 coin-type separation m/360'/1'/0' vs
     m/360'/0'/0', and (B) shared single FileStateStore directory.
"""

import hashlib
import hmac
import os
import struct
import tempfile
from pathlib import Path

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

# BIP 32 version prefixes
XPRV_MAIN = bytes.fromhex("0488ADE4")
TPRV_TEST = bytes.fromhex("04358394")

# bdk_shrincs constants (crates/shrincs/src/lib.rs, hash.rs, wots.rs, stateless.rs)
N = 16
FXMSS_HEIGHT = 255
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CONSTANT_SUM = 240
WOTS_TW_CHAIN_COUNT1 = 32
WOTS_TW_CHAIN_COUNT2 = 3
WOTS_TW_CHAIN_COUNT = 35
WOTS_TW_CHECKSUM_MAX = 32 * 15
CHAIN_MAX = 15
SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9

# ADRS types (crates/shrincs/src/hash.rs L13-24)
SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_WOTS_TW_PRF = 5
SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22


def b58check(payload: bytes) -> str:
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    data = payload + chk
    num = int.from_bytes(data, "big")
    out = []
    while num > 0:
        num, rem = divmod(num, 58)
        out.append(B58_ALPHABET[rem])
    pad = 0
    for b in data:
        if b == 0:
            pad += 1
        else:
            break
    return ("1" * pad) + "".join(reversed(out))


class Xpriv:
    """Minimal BIP 32 extended private key mirroring bitcoin::bip32::Xpriv."""

    def __init__(self, network: str, key: bytes, chain_code: bytes, depth: int = 0):
        assert network in ("mainnet", "signet")
        assert len(key) == 32 and len(chain_code) == 32
        self.network = network
        self.key = key
        self.chain_code = chain_code
        self.depth = depth

    @classmethod
    def new_master(cls, network: str, master_seed: bytes) -> "Xpriv":
        i = hmac.new(b"Bitcoin seed", master_seed, hashlib.sha512).digest()
        return cls(network, i[:32], i[32:], depth=0)

    def encode_master(self) -> str:
        ver = XPRV_MAIN if self.network == "mainnet" else TPRV_TEST
        # version(4) || depth(1) || parent_fp(4) || child_num(4) || chain(32) || 0x00 || key(32)
        payload = ver + bytes([self.depth]) + b"\x00" * 8 + self.chain_code + b"\x00" + self.key
        return b58check(payload)

    def derive_hardened_path(self, indices: list[int]) -> "Xpriv":
        k = int.from_bytes(self.key, "big")
        c = self.chain_code
        d = self.depth
        for idx in indices:
            assert idx >= 0x80000000, "hardened step required"
            data = b"\x00" + k.to_bytes(32, "big") + struct.pack(">I", idx)
            i = hmac.new(c, data, hashlib.sha512).digest()
            il = int.from_bytes(i[:32], "big")
            k = (il + k) % SECP256K1_N
            c = i[32:]
            d += 1
        return Xpriv(self.network, k.to_bytes(32, "big"), c, depth=d)


def parse_hardened_path(path_str: str) -> list[int]:
    parts = path_str.strip().split("/")
    assert parts[0] == "m"
    out = []
    for p in parts[1:]:
        assert p.endswith("'")
        out.append(int(p[:-1]) + 0x80000000)
    return out


def seed_from_xprv(xprv: Xpriv, path_str: str) -> bytes:
    """Exact mirror of bdk_wallet::shrincs::seed_from_xprv (src/shrincs/mod.rs L148-160)."""
    child = xprv.derive_hardened_path(parse_hardened_path(path_str))
    mac = hmac.new(b"bdk SHRINCS seed", child.key, hashlib.sha512).digest()
    return mac[:48]


# --- bdk_shrincs minimal exact implementation ---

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

    def h_grind(self, adrs: bytes, digest: bytes, counter: int) -> bytes:
        h = self._base.copy()
        h.update(adrs[:10])
        h.update(digest)
        h.update(b"\x00" * 8)
        h.update(struct.pack(">H", counter))
        return h.digest()[:N]

    def prf(self, sk_seed: bytes, adrs: bytes) -> bytes:
        return self.th(adrs, sk_seed)


def chain_iter(h: Hasher, node: bytes, start: int, stop: int, height: int, index: int, ty: int, w1: int, chain: int) -> bytes:
    for j in range(start, stop):
        node = h.th(pack_adrs(height, index, ty, w1, chain, j), node)
    return node


def wots_tw_pubkey_gen(h: Hasher, sk_seed: bytes, layer: int, tree: int, keypair: int) -> bytes:
    tips = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        sk = h.prf(sk_seed, pack_adrs(layer, tree, SL_WOTS_TW_PRF, keypair, i, 0))
        tip = chain_iter(h, sk, 0, CHAIN_MAX, layer, tree, SL_WOTS_TW_HASH, keypair, i)
        tips.extend(tip)
    return h.th(pack_adrs(layer, tree, SL_WOTS_TW_PK, keypair, 0, 0), bytes(tips))


def xmss_root(h: Hasher, sk_seed: bytes, layer: int, tree: int) -> bytes:
    layer_nodes = [wots_tw_pubkey_gen(h, sk_seed, layer, tree, i) for i in range(1 << SPHX_XMSS_HEIGHT)]
    height = 0
    while len(layer_nodes) > 1:
        height += 1
        layer_nodes = [
            h.h2(pack_adrs(layer, tree, SL_XMSS_TREE, 0, height, i), layer_nodes[2 * i], layer_nodes[2 * i + 1])
            for i in range(len(layer_nodes) // 2)
        ]
    return layer_nodes[0]


def base_16_nibbles(data: bytes) -> list[int]:
    out = []
    for b in data:
        out.append(b >> 4)
        out.append(b & 0x0F)
    return out


def wots_c_map_digest(h: Hasher, digest: bytes, node_height: int, node_index: int, counter: int):
    hashed = h.h_grind(pack_adrs(node_height, node_index, SF_WOTS_C_GRIND), digest, counter)
    indexes = base_16_nibbles(hashed)
    if sum(indexes) == WOTS_C_CONSTANT_SUM:
        return indexes
    return None


def wots_c_pubkey_gen(h: Hasher, sk_seed: bytes, node_height: int, node_index: int, balanced: bool, depth: int) -> bytes:
    w1 = ((1 if balanced else 0) << 24) + (depth << 16)
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = h.prf(sk_seed, pack_adrs(node_height, node_index, SF_WOTS_C_PRF, w1, i, 0))
        tip = chain_iter(h, sk, 0, CHAIN_MAX, node_height, node_index, SF_WOTS_C_HASH, 0, i)
        tips.extend(tip)
    return h.th(pack_adrs(node_height, node_index, SF_WOTS_C_PK), bytes(tips))


def fxmss_node(h: Hasher, sk_seed: bytes, node_index: int, node_height: int, balanced: bool, depth: int) -> bytes:
    node_depth = FXMSS_HEIGHT - node_height
    if node_depth == depth or (not balanced and node_index == 1):
        return wots_c_pubkey_gen(h, sk_seed, node_height, node_index, balanced, depth)
    lchild = fxmss_node(h, sk_seed, node_index << 1, node_height - 1, balanced, depth)
    rchild = fxmss_node(h, sk_seed, (node_index << 1) + 1, node_height - 1, balanced, depth)
    return h.h2(pack_adrs(node_height, node_index, SF_FXMSS_TREE), lchild, rchild)


def keygen_unbalanced(seed: bytes, depth: int) -> tuple[dict, bytes]:
    assert len(seed) == 48
    sk_seed, sk_prf, pk_seed = seed[0:16], seed[16:32], seed[32:48]
    h = Hasher(pk_seed)
    sl_root = xmss_root(h, sk_seed, SPHX_LAYER_COUNT - 1, 0)
    sf_root = fxmss_node(h, sk_seed, 0, FXMSS_HEIGHT, False, depth)
    pk = pk_seed + sl_root + sf_root
    sk = {
        "sk_seed": sk_seed,
        "sk_prf": sk_prf,
        "pk_seed": pk_seed,
        "sl_root": sl_root,
        "sf_root": sf_root,
        "balanced": False,
        "depth": depth,
        "pk": pk,
    }
    return sk, pk


def leaf_position_unbalanced(depth: int, state_ctr: int) -> tuple[int, int]:
    if state_ctr == depth:
        return (0, FXMSS_HEIGHT - depth)
    if state_ctr < depth:
        return (1, FXMSS_HEIGHT - 1 - state_ctr)
    raise ValueError("counter out of range")


def prf_msg_sf(sk_prf: bytes, pk_seed: bytes, leaf_height: int, leaf_index: int, parts: list[bytes]) -> bytes:
    key = sk_prf + b"\xff" * (64 - N)
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    msg = pk_seed + leaf + b"".join(parts)
    return hmac.new(key, msg, hashlib.sha256).digest()[:N]


def h_msg_sf(r: bytes, pk_seed: bytes, sf_root: bytes, leaf_height: int, leaf_index: int, parts: list[bytes]) -> bytes:
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    inner = hashlib.sha256(r + pk_seed + sf_root + leaf + b"".join(parts)).digest()
    return hashlib.sha256(r + pk_seed + inner + leaf).digest()


def sign_stateful(sk: dict, message: bytes, state_ctr: int, ctx: bytes = b"") -> dict:
    leaf_index, leaf_height = leaf_position_unbalanced(sk["depth"], state_ctr)
    leaf_depth = FXMSS_HEIGHT - leaf_height
    index_size = (leaf_depth + 7) // 8
    prefix = bytes([0, len(ctx)])
    parts = [prefix, ctx, sk["sl_root"], message]
    r = prf_msg_sf(sk["sk_prf"], sk["pk_seed"], leaf_height, leaf_index, parts)
    digest = h_msg_sf(r, sk["pk_seed"], sk["sf_root"], leaf_height, leaf_index, parts)

    h = Hasher(sk["pk_seed"])
    grind_ctr = None
    indexes = None
    for c in range(65536):
        idx = wots_c_map_digest(h, digest, leaf_height, leaf_index, c)
        if idx is not None:
            grind_ctr, indexes = c, idx
            break
    assert grind_ctr is not None

    sig = bytearray()
    sig.append(leaf_height)
    sig.extend(r)
    sig.extend(leaf_index.to_bytes(8, "big")[8 - index_size:])
    sig.extend(struct.pack(">H", grind_ctr))

    w1 = (0 << 24) + (sk["depth"] << 16)
    for i, target in enumerate(indexes):
        chain_sk = h.prf(sk["sk_seed"], pack_adrs(leaf_height, leaf_index, SF_WOTS_C_PRF, w1, i, 0))
        node = chain_iter(h, chain_sk, 0, target, leaf_height, leaf_index, SF_WOTS_C_HASH, 0, i)
        sig.extend(node)

    for level in range(leaf_depth):
        sib_idx = (leaf_index >> level) ^ 1
        sib_h = leaf_height + level
        sig.extend(fxmss_node(h, sk["sk_seed"], sib_idx, sib_h, False, sk["depth"]))

    return {
        "signature": bytes(sig),
        "leaf_height": leaf_height,
        "leaf_index": leaf_index,
        "r": r,
        "digest": digest,
        "grind_counter": grind_ctr,
        "wots_indexes": indexes,
    }


def verify_stateful(pk: bytes, message: bytes, signature: bytes, ctx: bytes = b"") -> bool:
    pk_seed, sl_root, sf_root = pk[0:16], pk[16:32], pk[32:48]
    leaf_height = signature[0]
    leaf_depth = FXMSS_HEIGHT - leaf_height
    index_size = (leaf_depth + 7) // 8
    r = signature[1:17]
    leaf_index = int.from_bytes(signature[17:17 + index_size], "big")
    fxmss_sig = signature[17 + index_size:]
    grind_ctr = struct.unpack(">H", fxmss_sig[:2])[0]
    wots_nodes = fxmss_sig[2:2 + WOTS_C_CHAIN_COUNT * N]
    auth = fxmss_sig[2 + WOTS_C_CHAIN_COUNT * N:]

    h = Hasher(pk_seed)
    prefix = bytes([0, len(ctx)])
    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, [prefix, ctx, sl_root, message])
    indexes = wots_c_map_digest(h, digest, leaf_height, leaf_index, grind_ctr)
    if indexes is None:
        return False

    tips = bytearray()
    for i, idx in enumerate(indexes):
        node = wots_nodes[i * N:(i + 1) * N]
        tip = chain_iter(h, node, idx, CHAIN_MAX, leaf_height, leaf_index, SF_WOTS_C_HASH, 0, i)
        tips.extend(tip)
    node = h.th(pack_adrs(leaf_height, leaf_index, SF_WOTS_C_PK), bytes(tips))

    for level in range(leaf_depth):
        anc_idx = leaf_index >> level
        parent = pack_adrs(leaf_height + level + 1, anc_idx >> 1, SF_FXMSS_TREE)
        sib = auth[level * N:(level + 1) * N]
        if anc_idx % 2 == 0:
            node = h.h2(parent, node, sib)
        else:
            node = h.h2(parent, sib, node)
    return node == sf_root


class FileStateStore:
    """Exact mirror of bdk_wallet::shrincs::FileStateStore (src/shrincs/state.rs L251-346)."""

    def __init__(self, directory: Path):
        directory.mkdir(parents=True, exist_ok=True)
        self.dir = directory

    def state_path(self, pk: bytes) -> Path:
        return self.dir / f"{pk.hex()}.state"

    def read(self, pk: bytes):
        p = self.state_path(pk)
        if not p.exists():
            return None
        txt = p.read_text().strip()
        if txt == "exhausted":
            return "exhausted"
        assert txt.startswith("next=")
        return int(txt[5:])

    def write(self, pk: bytes, val):
        p = self.state_path(pk)
        tmp = self.dir / f"{pk.hex()}.tmp"
        tmp.write_text("exhausted\n" if val == "exhausted" else f"next={val}\n")
        os.replace(tmp, p)

    def register(self, pk: bytes):
        if self.read(pk) is not None:
            raise RuntimeError("FileStateStoreError::AlreadyRegistered")
        self.write(pk, 0)

    def reserve(self, pk: bytes, capacity: int):
        cur = self.read(pk)
        if cur is None or cur == "exhausted":
            return None
        if cur >= capacity:
            self.write(pk, "exhausted")
            return None
        self.write(pk, cur + 1 if cur + 1 < capacity else "exhausted")
        return cur


def main():
    # Standard BIP 32 test vector 1 synthetic master seed (not a real key)
    master_seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    path_doc = "m/360'/0'/0'"
    path_signet_bip44 = "m/360'/1'/0'"
    depth = 16  # Structure::unbalanced(16), capacity = 17 (examples/shrincs.rs L39)

    signet_tprv = Xpriv.new_master("signet", master_seed)
    mainnet_xprv = Xpriv.new_master("mainnet", master_seed)

    print("=== 1. Master extended keys from one BIP 32 test seed ===")
    print(f"master_seed : {master_seed.hex()}")
    print(f"signet tprv : {signet_tprv.encode_master()}")
    print(f"mainnet xprv: {mainnet_xprv.encode_master()}")
    print(f"same (k, c) : {signet_tprv.key == mainnet_xprv.key and signet_tprv.chain_code == mainnet_xprv.chain_code}")

    print("\n=== 2. seed_from_xprv at documented path m/360'/0'/0' ===")
    signet_seed = seed_from_xprv(signet_tprv, path_doc)
    mainnet_seed = seed_from_xprv(mainnet_xprv, path_doc)
    print(f"signet  48B seed: {signet_seed.hex()}")
    print(f"mainnet 48B seed: {mainnet_seed.hex()}")
    print(f"seeds identical : {signet_seed == mainnet_seed}")

    signet_sk, signet_pk = keygen_unbalanced(signet_seed, depth)
    mainnet_sk, mainnet_pk = keygen_unbalanced(mainnet_seed, depth)
    print(f"signet  48B pk  : {signet_pk.hex()}")
    print(f"mainnet 48B pk  : {mainnet_pk.hex()}")
    print(f"pubkeys match   : {signet_pk == mainnet_pk}")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        signet_store = FileStateStore(root / "signet_state")
        mainnet_store = FileStateStore(root / "mainnet_state")

        # ShrincsSigner::generate in each wallet's own state directory
        signet_store.register(signet_pk)
        mainnet_store.register(mainnet_pk)

        print("\n=== 3. Per-network FileStateStore files after ShrincsSigner::generate ===")
        print(f"signet  file: signet_state/{signet_store.state_path(signet_pk).name} -> {signet_store.state_path(signet_pk).read_text().strip()!r}")
        print(f"mainnet file: mainnet_state/{mainnet_store.state_path(mainnet_pk).name} -> {mainnet_store.state_path(mainnet_pk).read_text().strip()!r}")

        # Each wallet signs one distinct transaction sighash
        msg_signet = hashlib.sha256(b"synthetic-signet-tx-sighash-0").digest()
        msg_mainnet = hashlib.sha256(b"synthetic-mainnet-tx-sighash-0").digest()

        ctr_s = signet_store.reserve(signet_pk, depth + 1)
        ctr_m = mainnet_store.reserve(mainnet_pk, depth + 1)
        sig_s = sign_stateful(signet_sk, msg_signet, ctr_s)
        sig_m = sign_stateful(mainnet_sk, msg_mainnet, ctr_m)

        ok_s = verify_stateful(signet_pk, msg_signet, sig_s["signature"])
        ok_m = verify_stateful(mainnet_pk, msg_mainnet, sig_m["signature"])

        print("\n=== 4. Stateful signatures from both wallets ===")
        print(f"signet  ctr={ctr_s} leaf=(height={sig_s['leaf_height']}, index={sig_s['leaf_index']}) len={len(sig_s['signature'])} verify={ok_s}")
        print(f"  tx_msg : {msg_signet.hex()}")
        print(f"  digest : {sig_s['digest'].hex()}")
        print(f"  grind  : {sig_s['grind_counter']}  indexes={sig_s['wots_indexes']}")
        print(f"mainnet ctr={ctr_m} leaf=(height={sig_m['leaf_height']}, index={sig_m['leaf_index']}) len={len(sig_m['signature'])} verify={ok_m}")
        print(f"  tx_msg : {msg_mainnet.hex()}")
        print(f"  digest : {sig_m['digest'].hex()}")
        print(f"  grind  : {sig_m['grind_counter']}  indexes={sig_m['wots_indexes']}")
        print(f"signet  state after sign: {signet_store.state_path(signet_pk).read_text().strip()!r}")
        print(f"mainnet state after sign: {mainnet_store.state_path(mainnet_pk).read_text().strip()!r}")

        diff_chains = sum(1 for a, b in zip(sig_s["wots_indexes"], sig_m["wots_indexes"]) if a != b)
        print(f"WOTS+C leaf reused      : {ctr_s == ctr_m == 0 and sig_s['leaf_height'] == sig_m['leaf_height'] and sig_s['leaf_index'] == sig_m['leaf_index']}")
        print(f"Distinct digests        : {sig_s['digest'] != sig_m['digest']}")
        print(f"Chains differing        : {diff_chains}/32")

        # Control A: BIP 44 coin-type separation (m/360'/1'/0' vs m/360'/0'/0')
        print("\n=== 5. Control A: distinct coin-type paths (m/360'/1'/0' vs m/360'/0'/0') ===")
        signet_seed_ctrl = seed_from_xprv(signet_tprv, path_signet_bip44)
        _, signet_pk_ctrl = keygen_unbalanced(signet_seed_ctrl, depth)
        print(f"signet m/360'/1'/0' seed: {signet_seed_ctrl.hex()}")
        print(f"signet m/360'/1'/0' pk  : {signet_pk_ctrl.hex()}")
        print(f"differs from mainnet pk : {signet_pk_ctrl != mainnet_pk}")

        # Control B: shared FileStateStore directory at m/360'/0'/0'
        print("\n=== 6. Control B: shared FileStateStore directory at m/360'/0'/0' ===")
        shared_store = FileStateStore(root / "shared_state")
        shared_store.register(signet_pk)
        try:
            shared_store.register(mainnet_pk)
            print("second register         : UNEXPECTEDLY SUCCEEDED")
        except RuntimeError as e:
            print(f"second register         : rejected ({e})")

    assert signet_seed == mainnet_seed
    assert signet_pk == mainnet_pk
    assert ctr_s == 0 and ctr_m == 0
    assert ok_s and ok_m
    assert sig_s["digest"] != sig_m["digest"]
    assert signet_pk_ctrl != mainnet_pk
    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
