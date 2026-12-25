#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room deterministic generator for TVS-000074 (TASK-116134, slot 2).

Generates MIT-licensed `shrincs-vector/1` JSONL vectors covering six classes:
  1. cross_shape_grid (72 rows): 12 decoupled (tree_balanced, tree_depth) shapes
     x node_height in {0, 255} x node_index in {0, 2^32, 2^64-1}.
  2. killer_pairs_m2_m4 (12 rows, 6 pairs): explicit M2 (balanced bit at depth 0)
     and M4 (unbalanced depth collapse) killer pairs.
  3. index_height_isolation (19 rows): 64-bit node_index high-limb and
     node_height boundary sweeps (kills M5, M6).
  4. adrs_type_word_separation (20 rows): ADRS type flags (16, 17, 21, 22),
     chain_index, and hash_index isolation (kills M7, M8, M9).
  5. single_field_tamper (48 rows): single-field cross-lane tamper sweep
     including wots_c_pubkey_from_sig tree-shape asymmetry, bad-sum 239/241,
     non-minimal counter, and 4B-vs-8B H_grind cross-lane verification.
  6. stateful_py_to_cpp_bridge (64 rows: 36 valid + 28 tamper): full stateful
     FXMSS signatures across balanced d in {1, 8, 12} and unbalanced
     d in {1, 8, 255} for Python-to-C++ verification bridging.

Total: 235 vector rows. Python 3 standard library only; zero upstream code or
KAT rows are imported or embedded.

Usage:
  python3 generate.py [--out vectors.jsonl]
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

VECTOR_FORMAT = "shrincs-vector/1"
TVS_ID = "TVS-000074"
DOMAIN_TAG = "shrincs:TVS-000074:TASK-116134:slot2:v1"

# Protocol parameters (SHRINCS stateful WOTS+C / FXMSS)
N = 16
WOTS_C_CHAIN_BITS = 4
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_MAX = 15
WOTS_C_CONSTANT_SUM = 240
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22

DECOUPLED_SHAPES = [
    (0, 0),
    (0, 1),
    (0, 8),
    (0, 32),
    (0, 64),
    (0, 128),
    (0, 255),
    (1, 0),
    (1, 1),
    (1, 8),
    (1, 32),
    (1, 64),
]


def _sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def _det_bytes(label: str, length: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < length:
        out.extend(_sha256(f"{DOMAIN_TAG}/{label}/{counter}".encode("ascii")))
        counter += 1
    return bytes(out[:length])


def _pack_adrs(
    height: int,
    index: int,
    addr_type: int,
    word1: int = 0,
    word2: int = 0,
    word3: int = 0,
) -> bytes:
    return (
        height.to_bytes(1, "big")
        + index.to_bytes(8, "big")
        + addr_type.to_bytes(1, "big")
        + word1.to_bytes(4, "big")
        + word2.to_bytes(4, "big")
        + word3.to_bytes(4, "big")
    )


def _thash(pk_seed: bytes, adrs: bytes, msg: bytes) -> bytes:
    return _sha256(pk_seed + b"\x00" * (64 - N) + adrs + msg)[:N]


def _h_grind(
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    digest: bytes,
    counter: int,
    pad_bytes: int,
) -> bytes:
    adrs10 = _pack_adrs(node_height, node_index, SF_WOTS_C_GRIND)[:10]
    preimage = (
        pk_seed
        + b"\x00" * (64 - N)
        + adrs10
        + digest
        + b"\x00" * pad_bytes
        + counter.to_bytes(2, "big")
    )
    return _sha256(preimage)[:N]


def _prf_wots(
    pk_seed: bytes,
    sk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_balanced: int,
    tree_depth: int,
    chain_index: int,
) -> bytes:
    word1 = ((tree_balanced & 1) << 24) + ((tree_depth & 0xFF) << 16)
    adrs = _pack_adrs(node_height, node_index, SF_WOTS_C_PRF, word1, chain_index, 0)
    return _thash(pk_seed, adrs, sk_seed)


def _f_step(
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    chain_index: int,
    hash_index: int,
    val: bytes,
) -> bytes:
    adrs = _pack_adrs(node_height, node_index, SF_WOTS_C_HASH, 0, chain_index, hash_index)
    return _thash(pk_seed, adrs, val)


def _t_sf(pk_seed: bytes, node_height: int, node_index: int, tips: bytes) -> bytes:
    adrs = _pack_adrs(node_height, node_index, SF_WOTS_C_PK)
    return _thash(pk_seed, adrs, tips)


def _h_fxmss(pk_seed: bytes, parent_height: int, parent_index: int, left: bytes, right: bytes) -> bytes:
    adrs = _pack_adrs(parent_height, parent_index, SF_FXMSS_TREE)
    return _thash(pk_seed, adrs, left + right)


def _nibbles(x: bytes) -> list[int]:
    digits: list[int] = []
    for b in x[:N]:
        digits.append(b >> 4)
        digits.append(b & 0x0F)
    return digits


def _map_digest(
    pk_seed: bytes,
    digest: bytes,
    node_height: int,
    node_index: int,
    counter: int,
    pad_bytes: int,
) -> tuple[list[int], int]:
    hashed = _h_grind(pk_seed, node_height, node_index, digest, counter, pad_bytes)
    digits = _nibbles(hashed)
    return digits, sum(digits)


def _grind(
    pk_seed: bytes,
    digest: bytes,
    node_height: int,
    node_index: int,
    pad_bytes: int,
    start: int = 0,
) -> tuple[int, list[int]]:
    for c in range(start, 65536):
        digits, s = _map_digest(pk_seed, digest, node_height, node_index, c, pad_bytes)
        if s == WOTS_C_CONSTANT_SUM:
            return c, digits
    raise RuntimeError("grind exhausted")


def _chain_iter(
    val: bytes,
    start: int,
    stop: int,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    chain_index: int,
) -> bytes:
    cur = val
    for j in range(start, stop):
        cur = _f_step(pk_seed, node_height, node_index, chain_index, j, cur)
    return cur


def _wots_c_pk(
    sk_seed: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_balanced: int,
    tree_depth: int,
) -> bytes:
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        sk_i = _prf_wots(pk_seed, sk_seed, node_height, node_index, tree_balanced, tree_depth, i)
        tips.extend(_chain_iter(sk_i, 0, WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i))
    return _t_sf(pk_seed, node_height, node_index, bytes(tips))


def _wots_c_sign(
    digest: bytes,
    sk_seed: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_balanced: int,
    tree_depth: int,
    pad_bytes: int,
) -> tuple[int, list[int], bytes]:
    counter, digits = _grind(pk_seed, digest, node_height, node_index, pad_bytes)
    out = bytearray(counter.to_bytes(2, "big"))
    for i in range(WOTS_C_CHAIN_COUNT):
        sk_i = _prf_wots(pk_seed, sk_seed, node_height, node_index, tree_balanced, tree_depth, i)
        out.extend(_chain_iter(sk_i, 0, digits[i], pk_seed, node_height, node_index, i))
    return counter, digits, bytes(out)


def _wots_c_recover(
    sig: bytes,
    digest: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    pad_bytes: int,
) -> tuple[bytes | None, int]:
    counter = int.from_bytes(sig[:2], "big")
    digits, s = _map_digest(pk_seed, digest, node_height, node_index, counter, pad_bytes)
    if s != WOTS_C_CONSTANT_SUM:
        return None, s
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        c_i = sig[2 + i * N : 2 + (i + 1) * N]
        tips.extend(_chain_iter(c_i, digits[i], WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i))
    return _t_sf(pk_seed, node_height, node_index, bytes(tips)), s


def _make_wots_triple_expected(
    sk_seed: bytes,
    pk_seed: bytes,
    digest: bytes,
    node_height: int,
    node_index: int,
    tree_balanced: int,
    tree_depth: int,
) -> dict:
    pk = _wots_c_pk(sk_seed, pk_seed, node_height, node_index, tree_balanced, tree_depth)
    ctr8, _, sig8 = _wots_c_sign(digest, sk_seed, pk_seed, node_height, node_index, tree_balanced, tree_depth, 8)
    ctr4, _, sig4 = _wots_c_sign(digest, sk_seed, pk_seed, node_height, node_index, tree_balanced, tree_depth, 4)
    rec8_self, s8_self = _wots_c_recover(sig8, digest, pk_seed, node_height, node_index, 8)
    rec4_self, s4_self = _wots_c_recover(sig4, digest, pk_seed, node_height, node_index, 4)
    rec4_on_8, s4_on_8 = _wots_c_recover(sig4, digest, pk_seed, node_height, node_index, 8)
    rec8_on_4, s8_on_4 = _wots_c_recover(sig8, digest, pk_seed, node_height, node_index, 4)
    assert rec8_self == pk and s8_self == WOTS_C_CONSTANT_SUM
    assert rec4_self == pk and s4_self == WOTS_C_CONSTANT_SUM
    return {
        "pk": pk.hex(),
        "counter_8b": ctr8,
        "sig_8b": sig8.hex(),
        "counter_4b": ctr4,
        "sig_4b": sig4.hex(),
        "sig_4b_matches_8b": sig4 == sig8,
        "sig_4b_under_8b_sum": s4_on_8,
        "sig_4b_under_8b_ok": rec4_on_8 is not None and rec4_on_8 == pk,
        "sig_8b_under_4b_sum": s8_on_4,
        "sig_8b_under_4b_ok": rec8_on_4 is not None and rec8_on_4 == pk,
    }


def _build_class1_cross_shape_grid() -> list[dict]:
    rows: list[dict] = []
    heights = [0, 255]
    indices = [0, 1 << 32, (1 << 64) - 1]
    for s_idx, (bal, depth) in enumerate(DECOUPLED_SHAPES):
        for h in heights:
            for idx in indices:
                tag = f"grid/s{bal}_d{depth}/h{h}/i{idx}"
                sk_seed = _det_bytes(f"{tag}/sk", N)
                pk_seed = _det_bytes(f"{tag}/pk", N)
                digest = _det_bytes(f"{tag}/msg", 32)
                exp = _make_wots_triple_expected(sk_seed, pk_seed, digest, h, idx, bal, depth)
                rows.append({
                    "format": VECTOR_FORMAT,
                    "id": f"{TVS_ID}/grid-b{bal}-d{depth:03d}-h{h:03d}-i{idx:016x}",
                    "category": "cross_shape_grid",
                    "op": "wots_c_cross_shape",
                    "purpose": f"Decoupled shape ({bal},{depth}) at height={h}, index=0x{idx:x}",
                    "input": {
                        "sk_seed": sk_seed.hex(),
                        "pk_seed": pk_seed.hex(),
                        "message_digest": digest.hex(),
                        "node_height": h,
                        "node_index": idx,
                        "tree_balanced": bal,
                        "tree_depth": depth,
                    },
                    "expected": exp,
                })
    assert len(rows) == 72
    return rows


def _build_class2_killer_pairs() -> list[dict]:
    rows: list[dict] = []
    pairs = [
        ("m2_h0_i0", (0, 0), (1, 0), 0, 0),
        ("m2_h255_imax", (0, 0), (1, 0), 255, (1 << 64) - 1),
        ("m4_d8_d9", (0, 8), (0, 9), 128, 1 << 32),
        ("m4_d1_d255", (0, 1), (0, 255), 0, 1),
        ("m4_d0_d1", (0, 0), (0, 1), 247, 0),
        ("m4_d64_d128", (0, 64), (0, 128), 63, (1 << 40) | 7),
    ]
    for pname, (b1, d1), (b2, d2), h, idx in pairs:
        sk_seed = _det_bytes(f"pair/{pname}/sk", N)
        pk_seed = _det_bytes(f"pair/{pname}/pk", N)
        digest = _det_bytes(f"pair/{pname}/msg", 32)
        exp1 = _make_wots_triple_expected(sk_seed, pk_seed, digest, h, idx, b1, d1)
        exp2 = _make_wots_triple_expected(sk_seed, pk_seed, digest, h, idx, b2, d2)
        assert exp1["pk"] != exp2["pk"], f"pair {pname} collided!"
        id1 = f"{TVS_ID}/pair-{pname}-a-b{b1}-d{d1}"
        id2 = f"{TVS_ID}/pair-{pname}-b-b{b2}-d{d2}"
        mutant_target = "M2" if pname.startswith("m2_") else "M4"
        for vid, pid, bal, dep, exp, partner_pk in (
            (id1, id2, b1, d1, exp1, exp2["pk"]),
            (id2, id1, b2, d2, exp2, exp1["pk"]),
        ):
            rows.append({
                "format": VECTOR_FORMAT,
                "id": vid,
                "category": "killer_pairs_m2_m4",
                "op": "wots_c_shape_pair",
                "purpose": f"{mutant_target} killer pair {pname}: shape ({bal},{dep}) vs partner",
                "input": {
                    "sk_seed": sk_seed.hex(),
                    "pk_seed": pk_seed.hex(),
                    "message_digest": digest.hex(),
                    "node_height": h,
                    "node_index": idx,
                    "tree_balanced": bal,
                    "tree_depth": dep,
                    "partner_id": pid,
                },
                "expected": {
                    **exp,
                    "partner_pk": partner_pk,
                    "pk_differs_from_partner": True,
                    "kills": [mutant_target],
                },
            })
    assert len(rows) == 12
    return rows


def _build_class3_index_height_isolation() -> list[dict]:
    rows: list[dict] = []
    sk_seed = _det_bytes("iso/sk", N)
    pk_seed = _det_bytes("iso/pk", N)
    digest = _det_bytes("iso/msg", 32)
    idx_sweep = [
        0,
        1,
        (1 << 32) - 1,
        1 << 32,
        (1 << 32) + 1,
        1 << 40,
        1 << 48,
        1 << 56,
        1 << 63,
        0x0102030405060708,
        (1 << 64) - 1,
    ]
    for idx in idx_sweep:
        exp = _make_wots_triple_expected(sk_seed, pk_seed, digest, 127, idx, 0, 8)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/iso-idx-0x{idx:016x}",
            "category": "index_height_isolation",
            "op": "wots_c_index_iso",
            "purpose": f"64-bit node_index isolation at 0x{idx:016x} (height=127, shape=(0,8))",
            "input": {
                "sk_seed": sk_seed.hex(),
                "pk_seed": pk_seed.hex(),
                "message_digest": digest.hex(),
                "node_height": 127,
                "node_index": idx,
                "tree_balanced": 0,
                "tree_depth": 8,
            },
            "expected": exp,
        })
    height_sweep = [0, 1, 2, 63, 127, 128, 254, 255]
    fixed_idx = 0x0102030405060708
    for h in height_sweep:
        exp = _make_wots_triple_expected(sk_seed, pk_seed, digest, h, fixed_idx, 1, 8)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/iso-height-{h:03d}",
            "category": "index_height_isolation",
            "op": "wots_c_height_iso",
            "purpose": f"node_height isolation at height={h} (index=0x{fixed_idx:016x}, shape=(1,8))",
            "input": {
                "sk_seed": sk_seed.hex(),
                "pk_seed": pk_seed.hex(),
                "message_digest": digest.hex(),
                "node_height": h,
                "node_index": fixed_idx,
                "tree_balanced": 1,
                "tree_depth": 8,
            },
            "expected": exp,
        })
    assert len(rows) == 19
    return rows


def _build_class4_adrs_type_word_separation() -> list[dict]:
    rows: list[dict] = []
    pk_seed = _det_bytes("adrs/pk_seed", N)
    sk_seed = _det_bytes("adrs/sk_seed", N)
    m1 = _det_bytes("adrs/m1", N)
    digest = _det_bytes("adrs/digest", 32)
    h = 42
    idx = 0x0000000100000002
    bal = 0
    depth = 13

    # 4 type-byte isolation rows with identical payload m1 (except H_grind takes 32B digest)
    type_specs = [
        ("hash", SF_WOTS_C_HASH, 0, 5, 7, "thash", m1),
        ("pk", SF_WOTS_C_PK, 0, 0, 0, "thash", m1),
        ("prf", SF_WOTS_C_PRF, (bal << 24) | (depth << 16), 5, 0, "thash", m1),
        ("grind", SF_WOTS_C_GRIND, 0, 0, 0, "h_grind", digest),
    ]
    for name, atype, w1, w2, w3, prim, payload in type_specs:
        adrs = _pack_adrs(h, idx, atype, w1, w2, w3)
        if prim == "thash":
            out = _thash(pk_seed, adrs, payload)
            exp = {"adrs": adrs.hex(), "type_byte": atype, "out": out.hex()}
            inp = {
                "pk_seed": pk_seed.hex(),
                "node_height": h,
                "node_index": idx,
                "addr_type": atype,
                "word1": w1,
                "word2": w2,
                "word3": w3,
                "msg": payload.hex(),
            }
        else:
            out8 = _h_grind(pk_seed, h, idx, payload, 0x1234, 8)
            out4 = _h_grind(pk_seed, h, idx, payload, 0x1234, 4)
            exp = {
                "adrs_prefix10": adrs[:10].hex(),
                "type_byte": atype,
                "out_8b": out8.hex(),
                "out_4b": out4.hex(),
            }
            inp = {
                "pk_seed": pk_seed.hex(),
                "node_height": h,
                "node_index": idx,
                "addr_type": atype,
                "digest": payload.hex(),
                "counter": 0x1234,
            }
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/adrs-type-{name}-{atype}",
            "category": "adrs_type_word_separation",
            "op": "adrs_primitive",
            "purpose": f"ADRS type-byte isolation for {name} (type={atype})",
            "input": inp,
            "expected": exp,
        })

    # 6 PRF chain_index sweep rows (kills M9 on PRF)
    for ci in (0, 1, 15, 16, 30, 31):
        out = _prf_wots(pk_seed, sk_seed, h, idx, bal, depth, ci)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/adrs-prf-chain-{ci:02d}",
            "category": "adrs_type_word_separation",
            "op": "wots_c_prf",
            "purpose": f"WotsCPrf chain_index={ci} isolation (shape=({bal},{depth}))",
            "input": {
                "pk_seed": pk_seed.hex(),
                "sk_seed": sk_seed.hex(),
                "node_height": h,
                "node_index": idx,
                "tree_balanced": bal,
                "tree_depth": depth,
                "chain_index": ci,
            },
            "expected": {"out": out.hex()},
        })

    # 6 F (chain_index, hash_index) sweep rows (kills M8 and M9 on F)
    for ci, hi in ((0, 0), (0, 1), (0, 14), (15, 7), (31, 0), (31, 14)):
        out = _f_step(pk_seed, h, idx, ci, hi, m1)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/adrs-f-c{ci:02d}-j{hi:02d}",
            "category": "adrs_type_word_separation",
            "op": "wots_c_f",
            "purpose": f"WotsCHash (chain_index={ci}, hash_index={hi}) isolation",
            "input": {
                "pk_seed": pk_seed.hex(),
                "node_height": h,
                "node_index": idx,
                "chain_index": ci,
                "hash_index": hi,
                "msg": m1.hex(),
            },
            "expected": {"out": out.hex()},
        })

    # 4 cross-type T_sf / H_grind separation rows (hits verifier M5/M6/M7)
    tips_512 = _det_bytes("adrs/tips512", WOTS_C_CHAIN_COUNT * N)
    for label, hh, ii in (
        ("tsf_anchor", h, idx),
        ("tsf_high_idx", h, idx ^ (1 << 48)),
        ("tsf_alt_height", h ^ 1, idx),
    ):
        out = _t_sf(pk_seed, hh, ii, tips_512)
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/adrs-{label}",
            "category": "adrs_type_word_separation",
            "op": "wots_c_t_sf",
            "purpose": f"T_sf ADRS isolation: {label}",
            "input": {
                "pk_seed": pk_seed.hex(),
                "node_height": hh,
                "node_index": ii,
                "tips": tips_512.hex(),
            },
            "expected": {"out": out.hex()},
        })
    # 4th row: PRF vs HASH same-word cross-check (addr_type byte 9 only difference)
    prf_same_w = _thash(pk_seed, _pack_adrs(h, idx, SF_WOTS_C_PRF, 0, 5, 0), m1)
    hash_same_w = _thash(pk_seed, _pack_adrs(h, idx, SF_WOTS_C_HASH, 0, 5, 0), m1)
    assert prf_same_w != hash_same_w
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/adrs-prf-vs-hash-type-byte9",
        "category": "adrs_type_word_separation",
        "op": "adrs_type_collision_check",
        "purpose": "Confirm SF_WOTS_C_PRF(21) and SF_WOTS_C_HASH(16) diverge solely on byte 9",
        "input": {
            "pk_seed": pk_seed.hex(),
            "node_height": h,
            "node_index": idx,
            "word1": 0,
            "word2": 5,
            "word3": 0,
            "msg": m1.hex(),
        },
        "expected": {
            "out_prf": prf_same_w.hex(),
            "out_hash": hash_same_w.hex(),
            "distinct": True,
        },
    })
    assert len(rows) == 20
    return rows


def _find_bad_sum_counter(pk_seed: bytes, digest: bytes, h: int, idx: int, target_sum: int, pad: int) -> int:
    for c in range(65536):
        _, s = _map_digest(pk_seed, digest, h, idx, c, pad)
        if s == target_sum:
            return c
    raise RuntimeError(f"no counter with sum {target_sum}")


def _build_class5_single_field_tamper() -> list[dict]:
    rows: list[dict] = []
    sk_seed = _det_bytes("tamper/sk", N)
    pk_seed = _det_bytes("tamper/pk", N)
    digest = _det_bytes("tamper/msg", 32)
    base_h = 247
    base_idx = 0x0100000000000005
    base_bal = 1
    base_depth = 8

    base_pk = _wots_c_pk(sk_seed, pk_seed, base_h, base_idx, base_bal, base_depth)
    base_ctr8, _, base_sig8 = _wots_c_sign(digest, sk_seed, pk_seed, base_h, base_idx, base_bal, base_depth, 8)

    def _add_verify_tamper(
        vid: str,
        field: str,
        purpose: str,
        v_sig: bytes,
        v_dig: bytes,
        v_pk_seed: bytes,
        v_h: int,
        v_idx: int,
        sign_bal: int = base_bal,
        sign_depth: int = base_depth,
        kg_bal: int = base_bal,
        kg_depth: int = base_depth,
        note: str = "",
    ) -> None:
        honest_pk = _wots_c_pk(sk_seed, pk_seed, base_h, base_idx, kg_bal, kg_depth)
        rec, s = _wots_c_recover(v_sig, v_dig, v_pk_seed, v_h, v_idx, 8)
        matches = rec is not None and rec == honest_pk
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/tamper-{vid}",
            "category": "single_field_tamper",
            "op": "wots_c_tamper",
            "purpose": purpose,
            "negative": not matches,
            "input": {
                "field": field,
                "expected_pk": honest_pk.hex(),
                "signature": v_sig.hex(),
                "message_digest": v_dig.hex(),
                "pk_seed": v_pk_seed.hex(),
                "node_height": v_h,
                "node_index": v_idx,
                "sign_tree_balanced": sign_bal,
                "sign_tree_depth": sign_depth,
                "keygen_tree_balanced": kg_bal,
                "keygen_tree_depth": kg_depth,
            },
            "expected": {
                "valid": matches,
                "digest_sum": s,
                "recovered_pk": rec.hex() if rec is not None else None,
                "reject_reason": None if matches else ("bad_sum" if rec is None else "pk_mismatch"),
                **({"note": note} if note else {}),
            },
        })

    # 1. tree_balanced flip (4): keygen vs sign mismatch + explicit shape-agnostic recovery note
    for dep in (0, 1, 8, 64):
        _, _, s_unbal = _wots_c_sign(digest, sk_seed, pk_seed, base_h, base_idx, 0, dep, 8)
        _add_verify_tamper(
            f"balanced-flip-d{dep}",
            "tree_balanced",
            f"Cross-shape keygen(1,{dep}) vs sign(0,{dep}); recovery is shape-agnostic",
            s_unbal,
            digest,
            pk_seed,
            base_h,
            base_idx,
            sign_bal=0,
            sign_depth=dep,
            kg_bal=1,
            kg_depth=dep,
            note="wots_c_pubkey_from_sig takes no tree_balanced/tree_depth; mismatch occurs against keygen pk",
        )

    # 2. tree_depth flip (6)
    for b, d_kg, d_sg in ((0, 0, 1), (0, 1, 0), (0, 8, 9), (0, 1, 255), (1, 0, 1), (1, 8, 9)):
        _, _, s_alt = _wots_c_sign(digest, sk_seed, pk_seed, base_h, base_idx, b, d_sg, 8)
        _add_verify_tamper(
            f"depth-flip-b{b}-d{d_kg}vs{d_sg}",
            "tree_depth",
            f"Cross-shape keygen({b},{d_kg}) vs sign({b},{d_sg})",
            s_alt,
            digest,
            pk_seed,
            base_h,
            base_idx,
            sign_bal=b,
            sign_depth=d_sg,
            kg_bal=b,
            kg_depth=d_kg,
        )

    # 3. node_height perturbation (4 strictly distinct heights)
    for label, hh in (("plus1", base_h + 1), ("minus1", base_h - 1), ("xor80", base_h ^ 0x80), ("xor02", base_h ^ 0x02)):
        _add_verify_tamper(f"height-{label}", "node_height", f"Perturb node_height ({label})", base_sig8, digest, pk_seed, hh, base_idx)

    # 4. node_index single-bit flips (8)
    for bit in (0, 7, 8, 31, 32, 40, 48, 63):
        _add_verify_tamper(
            f"index-bit{bit}",
            "node_index",
            f"Flip bit {bit} of 64-bit node_index",
            base_sig8,
            digest,
            pk_seed,
            base_h,
            base_idx ^ (1 << bit),
        )

    # 5. pk_seed byte flips (4)
    for bpos in (0, 5, 11, 15):
        mut = bytearray(pk_seed)
        mut[bpos] ^= 0x01
        _add_verify_tamper(f"pkseed-byte{bpos}", "pk_seed", f"Flip byte {bpos} of pk_seed", base_sig8, digest, bytes(mut), base_h, base_idx)

    # 6. message_digest byte flips (4)
    for bpos in (0, 1, 16, 31):
        mut = bytearray(digest)
        mut[bpos] ^= 0x01
        _add_verify_tamper(f"msg-byte{bpos}", "message_digest", f"Flip byte {bpos} of message_digest", base_sig8, bytes(mut), pk_seed, base_h, base_idx)

    # 7. counter perturbations (6 strictly distinct counters, including 1 non-minimal valid-sum counter)
    ctr2, _ = _grind(pk_seed, digest, base_h, base_idx, 8, start=base_ctr8 + 1)
    ctr_candidates = [
        ("plus1", (base_ctr8 + 1) & 0xFFFF),
        ("minus1", (base_ctr8 - 1) & 0xFFFF),
        ("xor0002", base_ctr8 ^ 0x0002),
        ("xor0100", base_ctr8 ^ 0x0100),
        ("xor8000", base_ctr8 ^ 0x8000),
        ("nonminimal_valid_sum", ctr2),
    ]
    assert len({c for _, c in ctr_candidates}) == 6, f"counter collision: {ctr_candidates}"
    for label, cval in ctr_candidates:
        mut = cval.to_bytes(2, "big") + base_sig8[2:]
        _add_verify_tamper(f"counter-{label}", "counter", f"Counter tamper: {label} (c={cval})", mut, digest, pk_seed, base_h, base_idx)

    # 8. sig_chain single-byte flips (6)
    for ci in (0, 1, 15, 16, 30, 31):
        mut = bytearray(base_sig8)
        mut[2 + ci * N + (ci % N)] ^= 0x40
        _add_verify_tamper(f"chain-{ci:02d}", "sig_chain", f"Flip 1 bit in WOTS+C chain {ci}", bytes(mut), digest, pk_seed, base_h, base_idx)

    # 9. explicit digest_sum == 239 and 241 rejections (2)
    for tsum in (239, 241):
        bad_c = _find_bad_sum_counter(pk_seed, digest, base_h, base_idx, tsum, 8)
        mut = bad_c.to_bytes(2, "big") + base_sig8[2:]
        _add_verify_tamper(f"badsum-{tsum}", "digest_sum", f"Explicit bad digest sum={tsum} (c={bad_c})", mut, digest, pk_seed, base_h, base_idx)

    # 10. 4-byte vs 8-byte H_grind cross-lane verification (4)
    for anchor_name, h_a, idx_a in (("anchor1", base_h, base_idx), ("anchor2", 0, 0)):
        sk_a = _det_bytes(f"xpad/{anchor_name}/sk", N)
        pk_a = _det_bytes(f"xpad/{anchor_name}/pk", N)
        dig_a = _det_bytes(f"xpad/{anchor_name}/msg", 32)
        true_pk = _wots_c_pk(sk_a, pk_a, h_a, idx_a, base_bal, base_depth)
        _, _, sig4 = _wots_c_sign(dig_a, sk_a, pk_a, h_a, idx_a, base_bal, base_depth, 4)
        _, _, sig8 = _wots_c_sign(dig_a, sk_a, pk_a, h_a, idx_a, base_bal, base_depth, 8)
        for dir_name, sig_src, src_pad, ver_pad in (
            ("sig4_on_ver8", sig4, 4, 8),
            ("sig8_on_ver4", sig8, 8, 4),
        ):
            rec, s = _wots_c_recover(sig_src, dig_a, pk_a, h_a, idx_a, ver_pad)
            ok = rec is not None and rec == true_pk
            rows.append({
                "format": VECTOR_FORMAT,
                "id": f"{TVS_ID}/tamper-xpad-{anchor_name}-{dir_name}",
                "category": "single_field_tamper",
                "op": "wots_c_hgrind_cross_pad",
                "purpose": f"Cross-padding H_grind ({src_pad}B sig under {ver_pad}B verifier) on {anchor_name}",
                "negative": not ok,
                "input": {
                    "field": "h_grind_pad",
                    "src_pad_bytes": src_pad,
                    "verifier_pad_bytes": ver_pad,
                    "expected_pk": true_pk.hex(),
                    "signature": sig_src.hex(),
                    "message_digest": dig_a.hex(),
                    "pk_seed": pk_a.hex(),
                    "node_height": h_a,
                    "node_index": idx_a,
                },
                "expected": {
                    "valid": ok,
                    "digest_sum": s,
                    "recovered_pk": rec.hex() if rec is not None else None,
                    "reject_reason": None if ok else ("bad_sum" if rec is None else "pk_mismatch"),
                },
            })

    seen_tamper_keys = set()
    for r in rows:
        if r["op"] in ("wots_c_tamper", "wots_c_hgrind_cross_pad"):
            inp = r["input"]
            tkey = (
                inp["expected_pk"],
                inp["signature"],
                inp["message_digest"],
                inp["pk_seed"],
                inp["node_height"],
                inp["node_index"],
            )
            assert tkey not in seen_tamper_keys, f"duplicate tamper operational input on {r['id']}"
            seen_tamper_keys.add(tkey)
    assert len(rows) == 48
    return rows


# ---------------------------------------------------------------------------
# Class 6: Full stateful FXMSS Python-to-C++ verification bridge
# ---------------------------------------------------------------------------

def _hmac_sha256(key: bytes, msg: bytes) -> bytes:
    padded = key + b"\x00" * (64 - len(key))
    inner = _sha256(bytes(b ^ 0x36 for b in padded) + msg)
    return _sha256(bytes(b ^ 0x5C for b in padded) + inner)


def _prf_msg_sf(sk_prf: bytes, pk_seed: bytes, leaf_height: int, leaf_index: int, bound_msg: bytes) -> bytes:
    leaf = leaf_height.to_bytes(1, "big") + leaf_index.to_bytes(8, "big")
    return _hmac_sha256(sk_prf + b"\xff" * 48, pk_seed + leaf + bound_msg)[:N]


def _h_msg_sf(r_bytes: bytes, pk_seed: bytes, sf_root: bytes, leaf_height: int, leaf_index: int, bound_msg: bytes) -> bytes:
    leaf = leaf_height.to_bytes(1, "big") + leaf_index.to_bytes(8, "big")
    inner = _sha256(r_bytes + pk_seed + sf_root + leaf + bound_msg)
    return _sha256(r_bytes + pk_seed + inner + leaf)


class _FxmssTreeCache:
    """Memoized clean-room FXMSS tree builder (capped at balanced d <= 12)."""

    def __init__(self, sk_seed: bytes, pk_seed: bytes, shape: int, depth: int) -> None:
        self.sk_seed = sk_seed
        self.pk_seed = pk_seed
        self.shape = shape
        self.depth = depth
        self._cache: dict[tuple[int, int], bytes] = {}
        assert shape in (0, 1) and 1 <= depth <= 255
        if shape == 1:
            assert depth <= 12

    def node(self, node_height: int, node_index: int) -> bytes:
        key = (node_height, node_index)
        if key in self._cache:
            return self._cache[key]
        node_depth = FXMSS_HEIGHT - node_height
        if node_depth == self.depth or (self.shape == 0 and node_index == 1):
            val = _wots_c_pk(self.sk_seed, self.pk_seed, node_height, node_index, self.shape, self.depth)
        else:
            lch = self.node(node_height - 1, node_index << 1)
            rch = self.node(node_height - 1, (node_index << 1) + 1)
            val = _h_fxmss(self.pk_seed, node_height, node_index, lch, rch)
        self._cache[key] = val
        return val

    def root(self) -> bytes:
        return self.node(FXMSS_HEIGHT, 0)

    def leaf_pos(self, state_ctr: int) -> tuple[int, int]:
        if self.shape == 0:
            if state_ctr == self.depth:
                return (0, FXMSS_HEIGHT - self.depth)
            assert 0 <= state_ctr < self.depth
            return (1, FXMSS_HEIGHT - 1 - state_ctr)
        assert 0 <= state_ctr < (1 << self.depth)
        return (state_ctr, FXMSS_HEIGHT - self.depth)

    def sign(self, sk_prf: bytes, sl_root: bytes, state_ctr: int, msg: bytes, ctx: bytes) -> tuple[bytes, int, int]:
        leaf_index, leaf_height = self.leaf_pos(state_ctr)
        leaf_depth = FXMSS_HEIGHT - leaf_height
        sf_root = self.root()
        bound_msg = b"\x00" + bytes([len(ctx)]) + ctx + sl_root + msg
        r_bytes = _prf_msg_sf(sk_prf, self.pk_seed, leaf_height, leaf_index, bound_msg)
        digest = _h_msg_sf(r_bytes, self.pk_seed, sf_root, leaf_height, leaf_index, bound_msg)
        _, _, wots_sig = _wots_c_sign(digest, self.sk_seed, self.pk_seed, leaf_height, leaf_index, self.shape, self.depth, 8)
        auth = bytearray()
        for level in range(leaf_depth):
            sib_idx = (leaf_index >> level) ^ 1
            sib_h = leaf_height + level
            auth.extend(self.node(sib_h, sib_idx))
        idx_width = (min(leaf_depth, FXMSS_INDEX_BITS) + 7) // 8
        sig = bytes([leaf_height]) + r_bytes + leaf_index.to_bytes(idx_width, "big") + wots_sig + bytes(auth)
        return sig, leaf_height, leaf_index


def _build_class6_stateful_bridge() -> list[dict]:
    rows: list[dict] = []
    # Build 6 tree keypairs: balanced d in {1, 8, 12} and unbalanced d in {1, 8, 255}
    configs = [
        (1, 1, [0, 1, 0, 1, 0, 1]),
        (1, 8, [0, 1, 42, 127, 254, 255]),
        (1, 12, [0, 1, 1024, 2048, 4094, 4095]),
        (0, 1, [0, 1, 0, 1, 0, 1]),
        (0, 8, [0, 1, 3, 6, 7, 8]),
        (0, 255, [0, 1, 63, 127, 254, 255]),
    ]
    sample_records: dict[tuple[int, int, int], dict] = {}
    seen_ots_keys: set[tuple[str, int, int]] = set()
    for shape, depth, ctrs in configs:
        used_ctrs_in_tree: set[int] = set()
        for i, ctr in enumerate(ctrs):
            # WOTS+C is a one-time signature scheme: never reuse (seckey, leaf_height, leaf_index)
            # across distinct messages. For depth-1 trees (only 2 usable leaves), derive a fresh
            # keypair whenever a leaf index repeats.
            if ctr in used_ctrs_in_tree:
                ktag = f"bridge/s{shape}_d{depth}_rekey{i}"
            else:
                ktag = f"bridge/s{shape}_d{depth}"
                used_ctrs_in_tree.add(ctr)
            sk_seed = _det_bytes(f"{ktag}/sk_seed", N)
            sk_prf = _det_bytes(f"{ktag}/sk_prf", N)
            pk_seed = _det_bytes(f"{ktag}/pk_seed", N)
            sl_root = _det_bytes(f"{ktag}/sl_root", N)
            tree = _FxmssTreeCache(sk_seed, pk_seed, shape, depth)
            sf_root = tree.root()
            pubkey = pk_seed + sl_root + sf_root
            seckey = sk_seed + sk_prf + pk_seed + sl_root + bytes([shape, depth]) + sf_root

            msg = b"" if i == 0 else _det_bytes(f"bridge/s{shape}_d{depth}/msg/{i}", (1 + 17 * i) % 129)
            ctx = b"" if i % 2 == 0 else _det_bytes(f"bridge/s{shape}_d{depth}/ctx/{i}", (7 * i) % 33)
            sig, lh, li = tree.sign(sk_prf, sl_root, ctr, msg, ctx)
            ots_key = (pubkey.hex(), lh, li)
            assert ots_key not in seen_ots_keys, f"WOTS+C OTS reuse detected for {ots_key}"
            seen_ots_keys.add(ots_key)
            vid = f"{TVS_ID}/bridge-valid-s{shape}-d{depth:03d}-k{i}-ctr{ctr}"
            rec = {
                "format": VECTOR_FORMAT,
                "id": vid,
                "category": "stateful_py_to_cpp_bridge",
                "op": "shrincs_stateful_verify",
                "purpose": f"Valid stateful FXMSS sign/verify shape={shape} depth={depth} ctr={ctr}",
                "input": {
                    "tree_balanced": shape,
                    "tree_depth": depth,
                    "state_ctr": ctr,
                    "leaf_height": lh,
                    "leaf_index": li,
                    "seckey": seckey.hex(),
                    "pubkey": pubkey.hex(),
                    "message": msg.hex(),
                    "ctx": ctx.hex(),
                    "signature": sig.hex(),
                },
                "expected": {
                    "valid": True,
                },
            }
            rows.append(rec)
            sample_records[(shape, depth, i)] = rec

    assert len(rows) == 36

    # 28 tamper vectors (4 per tamper class across balanced & unbalanced depths)
    anchors = [
        sample_records[(1, 1, 1)],
        sample_records[(1, 8, 2)],
        sample_records[(1, 12, 3)],
        sample_records[(0, 8, 2)],
        sample_records[(0, 255, 5)],
        sample_records[(0, 255, 1)],
    ]

    def _add_bridge_tamper(tid: str, tkind: str, purpose: str, pubkey: bytes, msg: bytes, ctx: bytes, sig: bytes) -> None:
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/bridge-tamper-{tid}",
            "category": "stateful_py_to_cpp_bridge",
            "op": "shrincs_stateful_verify",
            "purpose": purpose,
            "negative": True,
            "input": {
                "tamper_kind": tkind,
                "pubkey": pubkey.hex(),
                "message": msg.hex(),
                "ctx": ctx.hex(),
                "signature": sig.hex(),
            },
            "expected": {
                "valid": False,
            },
        })

    # message (4)
    for k, a in enumerate(anchors[:4]):
        pk = bytes.fromhex(a["input"]["pubkey"])
        msg = bytearray(bytes.fromhex(a["input"]["message"]))
        ctx = bytes.fromhex(a["input"]["ctx"])
        sig = bytes.fromhex(a["input"]["signature"])
        msg[0] ^= 0x01
        _add_bridge_tamper(f"msg-{k}", "message", f"Flip message byte 0 on {a['id']}", pk, bytes(msg), ctx, sig)

    # indicator (4)
    for k, (a, new_ind) in enumerate([(anchors[0], 0xFF), (anchors[1], 246), (anchors[3], 248), (anchors[4], 1)]):
        pk = bytes.fromhex(a["input"]["pubkey"])
        msg = bytes.fromhex(a["input"]["message"])
        ctx = bytes.fromhex(a["input"]["ctx"])
        sig = bytearray(bytes.fromhex(a["input"]["signature"]))
        sig[0] = new_ind
        _add_bridge_tamper(f"indicator-{k}", "indicator", f"Set indicator byte to {new_ind} on {a['id']}", pk, msg, ctx, bytes(sig))

    # header (R and leaf_index) (4)
    for k, (a, hmode) in enumerate([(anchors[0], "r0"), (anchors[1], "r15"), (anchors[2], "idx_lo"), (anchors[4], "idx_hi")]):
        pk = bytes.fromhex(a["input"]["pubkey"])
        msg = bytes.fromhex(a["input"]["message"])
        ctx = bytes.fromhex(a["input"]["ctx"])
        sig = bytearray(bytes.fromhex(a["input"]["signature"]))
        ld = FXMSS_HEIGHT - a["input"]["leaf_height"]
        idx_w = (min(ld, FXMSS_INDEX_BITS) + 7) // 8
        if hmode == "r0":
            sig[1] ^= 0x80
        elif hmode == "r15":
            sig[16] ^= 0x01
        elif hmode == "idx_lo":
            sig[1 + N + idx_w - 1] ^= 0x01
        else:
            sig[1 + N] ^= 0x01
        _add_bridge_tamper(f"header-{k}-{hmode}", "header", f"Tamper header ({hmode}) on {a['id']}", pk, msg, ctx, bytes(sig))

    # auth_path (4)
    for k, (a, lvl_mode) in enumerate([(anchors[1], "bottom"), (anchors[2], "mid"), (anchors[3], "bottom"), (anchors[4], "top")]):
        pk = bytes.fromhex(a["input"]["pubkey"])
        msg = bytes.fromhex(a["input"]["message"])
        ctx = bytes.fromhex(a["input"]["ctx"])
        sig = bytearray(bytes.fromhex(a["input"]["signature"]))
        ld = FXMSS_HEIGHT - a["input"]["leaf_height"]
        idx_w = (min(ld, FXMSS_INDEX_BITS) + 7) // 8
        auth_off = 1 + N + idx_w + 2 + WOTS_C_CHAIN_COUNT * N
        if lvl_mode == "bottom":
            pos = auth_off
        elif lvl_mode == "mid":
            pos = auth_off + (ld // 2) * N
        else:
            pos = auth_off + (ld - 1) * N
        sig[pos] ^= 0x10
        _add_bridge_tamper(f"auth-{k}-{lvl_mode}", "auth_path", f"Flip auth path ({lvl_mode}) on {a['id']}", pk, msg, ctx, bytes(sig))

    # wots_c_counter (4)
    for k, a in enumerate([anchors[0], anchors[1], anchors[3], anchors[4]]):
        pk = bytes.fromhex(a["input"]["pubkey"])
        msg = bytes.fromhex(a["input"]["message"])
        ctx = bytes.fromhex(a["input"]["ctx"])
        sig = bytearray(bytes.fromhex(a["input"]["signature"]))
        ld = FXMSS_HEIGHT - a["input"]["leaf_height"]
        idx_w = (min(ld, FXMSS_INDEX_BITS) + 7) // 8
        ctr_off = 1 + N + idx_w
        ctr_val = (int.from_bytes(sig[ctr_off : ctr_off + 2], "big") + 1) & 0xFFFF
        sig[ctr_off : ctr_off + 2] = ctr_val.to_bytes(2, "big")
        _add_bridge_tamper(f"wotsctr-{k}", "wots_c_counter", f"Increment WOTS+C counter on {a['id']}", pk, msg, ctx, bytes(sig))

    # context (4)
    for k, (a, cmode) in enumerate([(anchors[0], "append"), (anchors[0], "flip"), (anchors[2], "flip"), (anchors[4], "over255")]):
        pk = bytes.fromhex(a["input"]["pubkey"])
        msg = bytes.fromhex(a["input"]["message"])
        ctx = bytearray(bytes.fromhex(a["input"]["ctx"]))
        sig = bytes.fromhex(a["input"]["signature"])
        if cmode == "append":
            ctx.append(0x42)
        elif cmode == "flip":
            assert len(ctx) > 0, f"expected non-empty ctx on {a['id']}"
            ctx[0] ^= 0x01
        else:
            ctx = bytearray([0xAA] * 256)
        _add_bridge_tamper(f"ctx-{k}-{cmode}", "context", f"Tamper ctx ({cmode}) on {a['id']}", pk, msg, bytes(ctx), sig)

    # pubkey (pk_seed, sl_root, sf_root) (4)
    for k, (a, poff, pname) in enumerate([(anchors[0], 0, "pk_seed"), (anchors[1], N, "sl_root"), (anchors[3], 2 * N, "sf_root"), (anchors[4], 2 * N + 15, "sf_root_end")]):
        pk = bytearray(bytes.fromhex(a["input"]["pubkey"]))
        msg = bytes.fromhex(a["input"]["message"])
        ctx = bytes.fromhex(a["input"]["ctx"])
        sig = bytes.fromhex(a["input"]["signature"])
        pk[poff] ^= 0x01
        _add_bridge_tamper(f"pk-{k}-{pname}", "pubkey", f"Flip pubkey {pname} on {a['id']}", bytes(pk), msg, ctx, sig)

    assert len(rows) == 64
    return rows


def generate_all() -> list[dict]:
    rows: list[dict] = []
    rows.extend(_build_class1_cross_shape_grid())
    rows.extend(_build_class2_killer_pairs())
    rows.extend(_build_class3_index_height_isolation())
    rows.extend(_build_class4_adrs_type_word_separation())
    rows.extend(_build_class5_single_field_tamper())
    rows.extend(_build_class6_stateful_bridge())
    assert len(rows) == 235
    return rows


SHARD_MAP = {
    "cross_shape_grid": "vectors.jsonl",
    "killer_pairs_m2_m4": "vectors-adrs.jsonl",
    "index_height_isolation": "vectors-adrs.jsonl",
    "adrs_type_word_separation": "vectors-adrs.jsonl",
    "single_field_tamper": "vectors-tamper.jsonl",
    "stateful_py_to_cpp_bridge": "vectors-bridge.jsonl",
}
SHARD_ORDER = [
    "vectors.jsonl",
    "vectors-adrs.jsonl",
    "vectors-tamper.jsonl",
    "vectors-bridge.jsonl",
]
MAX_FILE_BYTES = 262_144


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate sharded TVS-000074 shrincs-vector/1 JSONL vectors.")
    ap.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parent),
        help="Output directory for vectors.jsonl and vectors-*.jsonl shards (each <= 262,144 bytes)",
    )
    args = ap.parse_args()
    rows = generate_all()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    buckets: dict[str, list[dict]] = {name: [] for name in SHARD_ORDER}
    for r in rows:
        buckets[SHARD_MAP[r["category"]]].append(r)

    shards = []
    for name in SHARD_ORDER:
        shard_path = out_dir / name
        payload = "".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in buckets[name]).encode("utf-8")
        if len(payload) > MAX_FILE_BYTES:
            raise RuntimeError(f"shard {name} exceeds {MAX_FILE_BYTES} bytes: {len(payload)}")
        shard_path.write_bytes(payload)
        shards.append({
            "file": name,
            "rows": len(buckets[name]),
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
        })
    print(json.dumps({"rows": len(rows), "total_bytes": sum(s["bytes"] for s in shards), "shards": shards, "out_dir": str(out_dir)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
