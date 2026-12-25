#!/usr/bin/env python3
"""Clean-room stdlib-only verifier for FND-132858 (TASK-935018 / ASK-012640).

Models shrincsnet/rust-miniscript-dev@5365f5e14b8cd98ed564e226441faf93ed03565c
src/psbt/mod.rs:update_item_with_descriptor_helper (L1094-1206) and verifies that
item.tap_key_origins().insert(ik_derived, (vec![], ...)) at L1122-1133
unconditionally erases pre-existing TapLeafHash entries for the Taproot internal
key, contradicting L1200-1202 and L1167-1196.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Dict, List, Tuple


KeySource = Tuple[str, str]  # (master_fingerprint_hex, derivation_path)
TapKeyOrigins = Dict[bytes, Tuple[List[bytes], KeySource]]


def tagged_hash(tag: str, data: bytes) -> bytes:
    tag_hash = hashlib.sha256(tag.encode("ascii")).digest()
    return hashlib.sha256(tag_hash + tag_hash + data).digest()


def compact_size(n: int) -> bytes:
    assert 0 <= n < 0xFD
    return bytes([n])


def hash160(data: bytes) -> bytes:
    return hashlib.new("ripemd160", hashlib.sha256(data).digest()).digest()


def tapleaf_hash(leaf_version: int, script: bytes) -> bytes:
    return tagged_hash("TapLeaf", bytes([leaf_version]) + compact_size(len(script)) + script)


def encode_pk_tap(xonly32: bytes) -> bytes:
    """c:pk_k(K) in Tap context: <32-byte xonly> OP_CHECKSIG."""
    assert len(xonly32) == 32
    return bytes([0x20]) + xonly32 + bytes([0xAC])


def encode_raw_pkh_tap(pkh20: bytes) -> bytes:
    """c:expr_raw_pkh(H) in Tap context: OP_DUP OP_HASH160 <20> OP_EQUALVERIFY OP_CHECKSIG."""
    assert len(pkh20) == 20
    return bytes([0x76, 0xA9, 0x14]) + pkh20 + bytes([0x88, 0xAC])


def encode_pk_mux_bip340(xonly32: bytes) -> bytes:
    """pk_mux(K) leaf version 0xc2: <0x02 || 32-byte xonly> OP_CHECKSIG."""
    assert len(xonly32) == 32
    return bytes([0x21, 0x02]) + xonly32 + bytes([0xAC])


@dataclass(frozen=True)
class LeafSpec:
    kind: str  # "miniscript" (0xc0) or "mux" (0xc2)
    leaf_version: int
    script: bytes
    iter_pk: Tuple[Tuple[bytes, KeySource], ...]  # keys yielded by ms.iter_pk() / mux.iter_pk()


def update_item_tr_pinned(
    tap_key_origins: TapKeyOrigins,
    ik_derived: bytes,
    ik_origin: KeySource,
    leaves: List[LeafSpec],
) -> TapKeyOrigins:
    """Exact model of src/psbt/mod.rs L1122-1206 at commit 5365f5e1."""
    origins: TapKeyOrigins = {k: (list(v[0]), v[1]) for k, v in tap_key_origins.items()}

    # L1122-1133: UNCONDITIONAL BTreeMap::insert with vec![]
    origins[ik_derived] = ([], ik_origin)

    # L1137-1198: leaf walk
    for leaf in leaves:
        lh = tapleaf_hash(leaf.leaf_version, leaf.script)
        if leaf.kind == "mux":
            # L1167-1171: entry().or_insert_with(|| (vec![], origin))
            for pk, orig in leaf.iter_pk:
                if pk not in origins:
                    origins[pk] = ([], orig)
        elif leaf.kind == "miniscript":
            # L1184-1196: entry().and_modify(...).or_insert_with(...)
            for pk, orig in leaf.iter_pk:
                if pk in origins:
                    hashes, _ = origins[pk]
                    if not hashes or hashes[-1] != lh:
                        hashes.append(lh)
                else:
                    origins[pk] = ([lh], orig)
        else:
            raise ValueError(leaf.kind)

    # L1200-1206: sort & dedup every entry's leaf hash list
    for pk, (hashes, orig) in list(origins.items()):
        origins[pk] = (sorted(set(hashes)), orig)

    return origins


def update_item_tr_fixed(
    tap_key_origins: TapKeyOrigins,
    ik_derived: bytes,
    ik_origin: KeySource,
    leaves: List[LeafSpec],
) -> TapKeyOrigins:
    """Proposed fix: entry(ik_derived).or_insert_with(|| (vec![], ik_origin))."""
    origins: TapKeyOrigins = {k: (list(v[0]), v[1]) for k, v in tap_key_origins.items()}

    # Fixed L1122-1133: append-only, consistent with L1167-1196 and L1200-1202
    if ik_derived not in origins:
        origins[ik_derived] = ([], ik_origin)

    for leaf in leaves:
        lh = tapleaf_hash(leaf.leaf_version, leaf.script)
        if leaf.kind == "mux":
            for pk, orig in leaf.iter_pk:
                if pk not in origins:
                    origins[pk] = ([], orig)
        elif leaf.kind == "miniscript":
            for pk, orig in leaf.iter_pk:
                if pk in origins:
                    hashes, _ = origins[pk]
                    if not hashes or hashes[-1] != lh:
                        hashes.append(lh)
                else:
                    origins[pk] = ([lh], orig)

    for pk, (hashes, orig) in list(origins.items()):
        origins[pk] = (sorted(set(hashes)), orig)

    return origins


def main() -> None:
    # BIP 86 test key K from src/psbt/mod.rs L1492-1494 and control key I from L1542-1544
    key_k = bytes.fromhex("cc8a4bc64d897bddc5fbc2f670f7a8ba0b386779106cf1223c6fc5d7cd6fc115")
    key_i = bytes.fromhex("83dfe85a3151d2517290da461fe2815591ef69f2b18a2ce63f01697a8b313145")

    orig_k: KeySource = ("73c5da0a", "m/86'/0'/0'/0/0")
    orig_k_cosigner: KeySource = ("aabbccdd", "m/86'/0'/1'/0/0")
    orig_i: KeySource = ("73c5da0a", "m/86'/0'/0'/0/1")

    # 0xc0 RawPkH leaf hashing key_k (ms.iter_pk() yields () per src/miniscript/iter.rs L95-102)
    raw_pkh_script = encode_raw_pkh_tap(hash160(key_k))
    lh_raw_pkh = tapleaf_hash(0xC0, raw_pkh_script)
    leaf_raw_pkh = LeafSpec(kind="miniscript", leaf_version=0xC0, script=raw_pkh_script, iter_pk=())

    # 0xc0 pk(key_k) leaf (ms.iter_pk() yields key_k)
    pk_script = encode_pk_tap(key_k)
    lh_pk = tapleaf_hash(0xC0, pk_script)
    leaf_pk = LeafSpec(
        kind="miniscript",
        leaf_version=0xC0,
        script=pk_script,
        iter_pk=((key_k, orig_k),),
    )

    # 0xc2 pk_mux(key_k) leaf
    mux_script = encode_pk_mux_bip340(key_k)
    leaf_mux = LeafSpec(
        kind="mux",
        leaf_version=0xC2,
        script=mux_script,
        iter_pk=((key_k, orig_k),),
    )

    print(f"key_k (x-only)                    = {key_k.hex()}")
    print(f"hash160(key_k)                    = {hash160(key_k).hex()}")
    print(f"lh_raw_pkh (0xc0 RawPkH(H160(K))) = {lh_raw_pkh.hex()}")
    print(f"lh_pk      (0xc0 pk(K))           = {lh_pk.hex()}")

    # Case 1: Checked update on Tr(K, RawPkH(H160(K))) with pre-existing [lh_raw_pkh]
    pre_state: TapKeyOrigins = {key_k: ([lh_raw_pkh], orig_k_cosigner)}
    res_case1 = update_item_tr_pinned(pre_state, key_k, orig_k, [leaf_raw_pkh])
    assert res_case1[key_k] == ([], orig_k), f"Expected wiped list, got {res_case1[key_k]}"
    print("Case 1 (BUG - checked Tr(K, RawPkH(H160(K)))): pre-existing [lh_raw_pkh] WIPED -> []")

    # Control 1: Same RawPkH leaf but K is NOT the internal key (I is internal key)
    res_ctrl1 = update_item_tr_pinned(pre_state, key_i, orig_i, [leaf_raw_pkh])
    assert res_ctrl1[key_k] == ([lh_raw_pkh], orig_k_cosigner)
    assert res_ctrl1[key_i] == ([], orig_i)
    print("Control 1 (non-internal K in Tr(I, RawPkH(H160(K)))): [lh_raw_pkh] PRESERVED")

    # Case 2: Checked update on Tr(K, {pk(K), RawPkH(H160(K))})
    res_case2 = update_item_tr_pinned(pre_state, key_k, orig_k, [leaf_pk, leaf_raw_pkh])
    assert res_case2[key_k] == ([lh_pk], orig_k)
    assert lh_raw_pkh not in res_case2[key_k][0]
    print("Case 2 (BUG - checked Tr(K, {pk(K), RawPkH(H160(K))})): lh_raw_pkh DROPPED, only [lh_pk] remains")

    # Control 2: Same two leaves with non-internal K
    res_ctrl2 = update_item_tr_pinned(pre_state, key_i, orig_i, [leaf_pk, leaf_raw_pkh])
    assert res_ctrl2[key_k] == (sorted([lh_pk, lh_raw_pkh]), orig_k_cosigner)
    print("Control 2 (non-internal K in Tr(I, {pk(K), RawPkH(H160(K))})): BOTH [lh_pk, lh_raw_pkh] PRESERVED")

    # Case 3: Unchecked key-only or mux-only update on pre-populated tap_key_origins[K]
    res_case3 = update_item_tr_pinned(pre_state, key_k, orig_k, [leaf_mux])
    assert res_case3[key_k] == ([], orig_k)
    res_ctrl3 = update_item_tr_pinned(pre_state, key_i, orig_i, [leaf_mux])
    assert res_ctrl3[key_k] == ([lh_raw_pkh], orig_k_cosigner)
    print("Case 3 (BUG - Tr(K, pk_mux(K)) vs Tr(I, pk_mux(K))): internal K wiped -> [], mux-only K preserved -> [lh_raw_pkh]")

    # Case 4: Verify proposed fix preserves pre-existing hashes in all cases AND matches fresh PSBT
    fix_case1 = update_item_tr_fixed(pre_state, key_k, orig_k, [leaf_raw_pkh])
    assert fix_case1[key_k] == ([lh_raw_pkh], orig_k_cosigner)
    fix_case2 = update_item_tr_fixed(pre_state, key_k, orig_k, [leaf_pk, leaf_raw_pkh])
    assert fix_case2[key_k] == (sorted([lh_pk, lh_raw_pkh]), orig_k_cosigner)
    fix_fresh = update_item_tr_fixed({}, key_k, orig_k, [leaf_pk])
    pin_fresh = update_item_tr_pinned({}, key_k, orig_k, [leaf_pk])
    assert fix_fresh == pin_fresh == {key_k: ([lh_pk], orig_k)}
    print("Case 4 (FIX): entry().or_insert_with preserves pre-existing hashes and matches fresh PSBT identically.")
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
