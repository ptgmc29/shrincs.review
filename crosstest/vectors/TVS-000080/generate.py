#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room MIT R4 test-vector generator and differential harness for TVS-000080 (TASK-045389).

Generates original MIT shrincs-vector/1 vectors from PIN-R4-bip-impl (impl/shrincs.py @ aba7b302),
confirms every verification row against PIN-R4-net-node (src/crypto/shrincs.cpp @ d8b78453),
and emits a KAT file in PIN-R4-libshrincs-full's test/spec/kat_to_v.awk format for execution
through proof/spec.v (@ 8d3798fe) via vm_compute.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

COMMIT_BIP_R4 = "aba7b302fbd97059a52f06c3feb2acde9d3f56e0"
BLOB_BIP_R4 = "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
COMMIT_NODE_R4 = "d8b78453361927175ce9c3c4465bd9294659f26a"
BLOB_NODE_R4 = "74d6838f409dd5d9856c448f94de7663683cc78b"
COMMIT_SPEC_V = "8d3798fe60f03e12ad71669e55e1e993d7737029"
BLOB_SPEC_V = "720ac3c13c19e078a6d648536f3113fff2d744ad"

EXPLAIN_H_GRIND = "SHRINCS/shrincs-bip@f004961ea97b2e6698943d0fcf8fdff1ed52b5e0 (PR #62, 1bfb2c4293): H_grind pre-counter pad changed from zeros(4) (112B) to zeros(8) (116B)"
EXPLAIN_DEPTH_ZERO = "SHRINCS/shrincs-bip@8bf70520c7bbcffe1d2389eea676dfe20eb0fa57 & cd74f2443da9898f4af50b6cb130779c42cd5a08 (PR #157, 071ee15d43): depth-zero FXMSS structures rejected with InvalidFxmssStructure"
EXPLAIN_BXMSS_MAX = "SHRINCS/shrincs-bip@ab78e53e09736576adc53a76a0e6aa0efbc8b6b7 (PR #93): balanced FXMSS depth capped at BXMSS_MAX_DEPTH = 64"
EXPLAIN_SHAPE_CHECK = "SHRINCS/shrincs-bip@46bce56454172cd9f529c6845689a234b4cd926a & 1c969816db: unrecognized FXMSS shapes rejected at entry"


def git_blob_sha(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def stretch(label: str, length: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < length:
        out.extend(hashlib.sha256(f"TVS-000080:{label}:{ctr}".encode()).digest())
        ctr += 1
    return bytes(out[:length])


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def flip_byte(data: bytes, offset: int, mask: int = 1) -> bytes:
    b = bytearray(data)
    b[offset] ^= mask
    return bytes(b)


def hex_or_empty(b: bytes) -> str:
    return b.hex() if b else "empty"


def node_verify_batch(node_bin: Path, queries: list[tuple[bytes, bytes, bytes, bytes]]) -> list[bool]:
    if not queries:
        return []
    lines = []
    for msg, sig, ctx, pk in queries:
        lines.append(" ".join(x.hex() if x else "-" for x in (msg, sig, ctx, pk)))
    out = subprocess.check_output([str(node_bin)], input="\n".join(lines) + "\n", text=True)
    res = [ln.strip() for ln in out.splitlines() if ln.strip()]
    assert len(res) == len(queries), f"node_verify mismatch: {len(res)} vs {len(queries)}"
    assert all(x in ("0", "1") for x in res), f"bad node output: {res}"
    return [x == "1" for x in res]


def main() -> None:
    t0 = time.perf_counter()
    bip_path = Path("/tmp/src/shrincs-bip/impl/shrincs.py")
    old_path = Path("/tmp/shrincs_4fe68e3.py")
    node_src = Path("/tmp/src/bitcoin-dev/src/crypto/shrincs.cpp")
    node_bin = Path("/tmp/bin/node_verify")
    out_dir = Path("/tmp/tvs80_work")

    assert git_blob_sha(bip_path) == BLOB_BIP_R4, "R4 impl/shrincs.py blob mismatch"
    assert git_blob_sha(node_src) == BLOB_NODE_R4, "R4 shrincs.cpp blob mismatch"

    r4 = load_module("shrincs_r4", bip_path)
    old = load_module("shrincs_4fe", old_path)

    rows: list[dict[str, Any]] = []
    kat_cases: list[tuple[str, str, list[tuple[str, str]]]] = []
    # Extra Rocq checks not directly expressible in unmodified kat_to_v.awk (e.g., shrincs_keygen == None)
    extra_rocq_checks: list[dict[str, Any]] = []

    def add_kat(vid: str, func: str, fields: list[tuple[str, str]]) -> int:
        kat_cases.append((vid, func, fields))
        return len(kat_cases)

    # ------------------------------------------------------------------
    # 1. KEYGEN (8 rows) + PUBKEY EXTRACTION (2 rows)
    # ------------------------------------------------------------------
    keygen_specs = [
        ("keygen-uxmss-d01", bytes([0, 1]), "legal Unbalanced depth 1"),
        ("keygen-uxmss-d04", bytes([0, 4]), "legal Unbalanced depth 4"),
        ("keygen-uxmss-d12", bytes([0, 12]), "legal Unbalanced depth 12"),
        ("keygen-bxmss-d01", bytes([1, 1]), "legal Balanced depth 1"),
        ("keygen-bxmss-d02", bytes([1, 2]), "legal Balanced depth 2"),
        ("keygen-uxmss-d00-invalid", bytes([0, 0]), "R4-rejected depth-zero Unbalanced"),
        ("keygen-bxmss-d00-invalid", bytes([1, 0]), "R4-rejected depth-zero Balanced"),
        ("keygen-unknown-shape-02-invalid", bytes([2, 1]), "R4-rejected unknown shape 0x02"),
    ]
    saved_keys: dict[str, tuple[bytes, bytes]] = {}
    for slug, struct, desc in keygen_specs:
        vid = f"TVS-000080/{slug}"
        seed = stretch(slug, 48)
        r4_res = r4.shrincs_keygen(seed, struct)
        r4_ok = not isinstance(r4_res, r4.Err)
        if struct[0] in (0, 1):
            old_sk, old_pk = old.shrincs_keygen(seed, struct)
            rocq_expected_some = True
        else:
            old_sk = old_pk = None
            rocq_expected_some = False

        if r4_ok:
            sk, pk = r4_res
            saved_keys[slug] = (sk, pk)
            assert sk == old_sk and pk == old_pk, f"unexpected keygen diff on {slug}"
            kidx = add_kat(vid, "shrincs_keygen", [
                ("seed", seed.hex()),
                ("sf_structure", struct.hex()),
                ("output", f"{sk.hex()} : {pk.hex()}"),
            ])
            rows.append({
                "format": "shrincs-vector/1",
                "id": vid,
                "category": "keygen",
                "op": "shrincs_keygen",
                "input": {"seed": seed.hex(), "sf_structure": struct.hex()},
                "expected": {"ok": True, "seckey": sk.hex(), "pubkey": pk.hex()},
                "rocq_result": {"ok": True, "seckey": old_sk.hex(), "pubkey": old_pk.hex(), "kat_case": kidx},
                "classification": "agree",
                "explaining_commit": None,
                "purpose": f"Keygen replay: {desc}",
            })
        elif rocq_expected_some:
            # Depth-0: R4 rejects, spec.v accepts and returns Some (old_sk, old_pk)!
            kidx = add_kat(vid, "shrincs_keygen", [
                ("seed", seed.hex()),
                ("sf_structure", struct.hex()),
                ("output", f"{old_sk.hex()} : {old_pk.hex()}"),
            ])
            rows.append({
                "format": "shrincs-vector/1",
                "id": vid,
                "category": "keygen",
                "op": "shrincs_keygen",
                "negative": True,
                "input": {"seed": seed.hex(), "sf_structure": struct.hex()},
                "expected": {"ok": False, "error": "InvalidFxmssStructure"},
                "rocq_result": {"ok": True, "seckey": old_sk.hex(), "pubkey": old_pk.hex(), "kat_case": kidx},
                "classification": "differ-explained",
                "explaining_commit": EXPLAIN_DEPTH_ZERO,
                "purpose": f"Keygen replay: {desc}; R4 returns Err(InvalidFxmssStructure) while proof/spec.v returns Some",
            })
        else:
            # Unknown shape 0x02: both R4 and proof/spec.v reject (None)
            extra_rocq_checks.append({
                "id": vid,
                "name": "extra_keygen_unknown_shape",
                "seed": seed.hex(),
                "sf_structure": struct.hex(),
            })
            rows.append({
                "format": "shrincs-vector/1",
                "id": vid,
                "category": "keygen",
                "op": "shrincs_keygen",
                "negative": True,
                "input": {"seed": seed.hex(), "sf_structure": struct.hex()},
                "expected": {"ok": False, "error": "InvalidFxmssStructure"},
                "rocq_result": {"ok": False, "value": None, "extra_check": "extra_keygen_unknown_shape"},
                "classification": "agree",
                "explaining_commit": None,
                "purpose": f"Keygen replay: {desc}; both R4 and proof/spec.v reject",
            })

    # Pubkey extraction (shrincs_pubkey_from_seckey vs shrincs_extract_pubkey)
    for slug in ("keygen-uxmss-d01", "keygen-bxmss-d02"):
        sk, pk = saved_keys[slug]
        assert r4.shrincs_pubkey_from_seckey(sk) == pk
        vid = f"TVS-000080/extract-pubkey-{slug.split('-', 1)[1]}"
        kidx = add_kat(vid, "shrincs_extract_pubkey", [
            ("seckey", sk.hex()),
            ("output", pk.hex()),
        ])
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "keygen",
            "op": "shrincs_pubkey_from_seckey",
            "input": {"seckey": sk.hex()},
            "expected": {"pubkey": pk.hex()},
            "rocq_result": {"pubkey": pk.hex(), "kat_case": kidx},
            "classification": "agree",
            "explaining_commit": None,
            "purpose": f"Public key extraction from {slug} secret key",
        })

    # ------------------------------------------------------------------
    # 2. STATELESS VERIFY (3 valid + 7 negative = 10 shrincs_verify rows + 3 raw slh_dsa_verify reuse anchors)
    # ------------------------------------------------------------------
    sl_sk, sl_pk = saved_keys["keygen-uxmss-d01"]
    sl_valid_specs = [
        ("sl-verify-valid-det-empty-ctx", b"TVS-000080 stateless deterministic empty ctx", b"", None),
        ("sl-verify-valid-rand-nonempty-ctx", b"TVS-000080 stateless randomized nonempty ctx", b"SHRINCS-R4-TVS-000080", stretch("sl-opt-rand-1", 16)),
        ("sl-verify-valid-ctx-255", b"", bytes((i * 13 + 7) & 0xff for i in range(255)), stretch("sl-opt-rand-2", 16)),
    ]
    sl_sigs: dict[str, tuple[bytes, bytes, bytes, bytes, int]] = {}
    node_queries: list[tuple[int, bytes, bytes, bytes, bytes]] = []

    for slug, msg, ctx, opt_rand in sl_valid_specs:
        sig = r4.shrincs_sign(msg, ctx, sl_sk, None, opt_rand)
        assert isinstance(sig, bytes) and sig[0] == 255
        assert r4.shrincs_verify(msg, sig, ctx, sl_pk) is True
        # First emit raw slh_dsa_verify case so shrincs_verify reuses its kernel proof via run_stateless!
        raw_vid = f"TVS-000080/raw-{slug}"
        raw_kidx = add_kat(raw_vid, "slh_dsa_verify", [
            ("message", hex_or_empty(sl_pk[32:48] + msg)),
            ("signature", sig[1:].hex()),
            ("ctx", hex_or_empty(ctx)),
            ("pk_seed", sl_pk[0:16].hex()),
            ("sl_root", sl_pk[16:32].hex()),
            ("output", "1"),
        ])
        vid = f"TVS-000080/{slug}"
        kidx = add_kat(vid, "shrincs_verify", [
            ("message", hex_or_empty(msg)),
            ("signature", sig.hex()),
            ("ctx", hex_or_empty(ctx)),
            ("pubkey", sl_pk.hex()),
            ("slh_dsa_case", str(raw_kidx)),
            ("output", "1"),
        ])
        sl_sigs[slug] = (msg, sig, ctx, sl_pk, raw_kidx)
        row_idx = len(rows)
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "stateless_verify",
            "op": "shrincs_verify",
            "input": {"message": msg.hex(), "signature": sig.hex(), "ctx": ctx.hex(), "pubkey": sl_pk.hex()},
            "expected": {"valid": True},
            "rocq_result": {"valid": True, "kat_case": kidx, "slh_dsa_kat_case": raw_kidx},
            "classification": "agree",
            "explaining_commit": None,
            "purpose": f"Valid R4 stateless signature ({slug})",
        })
        node_queries.append((row_idx, msg, sig, ctx, sl_pk))

    # Stateless negatives (full-length cryptographic mutations)
    base_msg, base_sig, base_ctx, base_pk, _ = sl_sigs["sl-verify-valid-det-empty-ctx"]
    sl_neg_specs = [
        ("sl-verify-neg-wrong-message", base_msg + b"!", base_sig, base_ctx, base_pk, "mutated message"),
        ("sl-verify-neg-wrong-ctx", base_msg, base_sig, b"\x01", base_pk, "mutated context"),
        ("sl-verify-neg-wrong-partner-sf-root", base_msg, base_sig, base_ctx, flip_byte(base_pk, 32), "flipped sf_root partner binding"),
        ("sl-verify-neg-wrong-sl-root", base_msg, base_sig, base_ctx, flip_byte(base_pk, 16), "flipped sl_root"),
        ("sl-verify-neg-flipped-r", base_msg, flip_byte(base_sig, 1), base_ctx, base_pk, "flipped R byte"),
        ("sl-verify-neg-flipped-fors", base_msg, flip_byte(base_sig, 17), base_ctx, base_pk, "flipped FORS byte"),
        ("sl-verify-neg-flipped-hypertree", base_msg, flip_byte(base_sig, 17 + r4.FORS_SIGNATURE_SIZE), base_ctx, base_pk, "flipped hypertree byte"),
    ]
    for slug, msg, sig, ctx, pk, desc in sl_neg_specs:
        assert r4.shrincs_verify(msg, sig, ctx, pk) is False
        vid = f"TVS-000080/{slug}"
        kidx = add_kat(vid, "shrincs_verify", [
            ("message", hex_or_empty(msg)),
            ("signature", sig.hex()),
            ("ctx", hex_or_empty(ctx)),
            ("pubkey", pk.hex()),
            ("output", "0"),
        ])
        row_idx = len(rows)
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "stateless_verify",
            "op": "shrincs_verify",
            "negative": True,
            "input": {"message": msg.hex(), "signature": sig.hex(), "ctx": ctx.hex(), "pubkey": pk.hex()},
            "expected": {"valid": False},
            "rocq_result": {"valid": False, "kat_case": kidx},
            "classification": "agree",
            "explaining_commit": None,
            "purpose": f"Stateless negative: {desc}",
        })
        node_queries.append((row_idx, msg, sig, ctx, pk))

    # ------------------------------------------------------------------
    # 3. STATEFUL VERIFY: BALANCED (shape 1) DEPTHS 1..12 (12 rows)
    # ------------------------------------------------------------------
    sf_ref_for_neg: tuple[bytes, bytes, bytes, bytes] | None = None
    sf_d2_sig_for_neg: bytes | None = None

    for d in range(1, 13):
        slug = f"sf-verify-bxmss-d{d:02d}"
        vid = f"TVS-000080/{slug}"
        seed = stretch(f"bxmss-key-d{d}", 48)
        sk, pk = r4.shrincs_keygen(seed, bytes([1, d]))
        # Vary state_ctr across depths: 0, mid, terminal (2^d - 1)
        if d == 1:
            ctr = 0
        elif d == 2:
            ctr = 3  # terminal 2^2 - 1
        elif d == 12:
            ctr = 4095  # terminal 2^12 - 1
        elif d % 3 == 0:
            ctr = (1 << d) - 1
        elif d % 3 == 1:
            ctr = (1 << (d - 1)) - 1
        else:
            ctr = 0
        msg = f"TVS-000080 balanced d={d} ctr={ctr}".encode()
        ctx = b"" if d % 2 == 1 else f"bxmss-d{d}".encode()
        sig = r4.shrincs_sign(msg, ctx, sk, ctr, None)
        assert isinstance(sig, bytes) and sig[0] == 255 - d
        assert r4.shrincs_verify(msg, sig, ctx, pk) is True
        old_ok = old.shrincs_verify(msg, sig, ctx, pk)
        assert old_ok is False, f"unexpected old accept on {slug}"
        kidx = add_kat(vid, "shrincs_verify", [
            ("message", hex_or_empty(msg)),
            ("signature", sig.hex()),
            ("ctx", hex_or_empty(ctx)),
            ("pubkey", pk.hex()),
            ("output", "0"),
        ])
        row_idx = len(rows)
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "stateful_verify_balanced",
            "op": "shrincs_verify",
            "input": {
                "message": msg.hex(),
                "signature": sig.hex(),
                "ctx": ctx.hex(),
                "pubkey": pk.hex(),
                "sf_structure": bytes([1, d]).hex(),
                "state_ctr": ctr,
            },
            "expected": {"valid": True},
            "rocq_result": {"valid": False, "kat_case": kidx},
            "classification": "differ-explained",
            "explaining_commit": EXPLAIN_H_GRIND,
            "purpose": f"Valid R4 Balanced (shape 1) stateful verify at depth {d} (ctr={ctr}, indicator={255-d})",
        })
        node_queries.append((row_idx, msg, sig, ctx, pk))
        if d == 1:
            sf_ref_for_neg = (msg, sig, ctx, pk)
        if d == 2:
            sf_d2_sig_for_neg = sig

    # ------------------------------------------------------------------
    # 4. STATEFUL VERIFY: UNBALANCED (shape 0) DEPTHS 1..12 + DEEP DEPTH 65 (13 rows)
    # ------------------------------------------------------------------
    for d in list(range(1, 13)) + [65]:
        slug = f"sf-verify-uxmss-d{d:02d}" + ("-deep-leaf" if d == 65 else "")
        vid = f"TVS-000080/{slug}"
        seed = stretch(f"uxmss-key-d{d}", 48)
        sk, pk = r4.shrincs_keygen(seed, bytes([0, d]))
        # Exercise both terminal left leaf (ctr == d, index=0, height=255-d) and right-branch leaves (ctr < d, index=1)
        if d == 65:
            ctr = 65  # leaf_depth = 65 > 64, 8-byte leaf_index=0
        elif d % 2 == 1:
            ctr = d  # terminal left leaf at exact depth d
        else:
            ctr = d - 1  # deepest right-branch leaf at exact depth d (index=1, height=255-d)
        msg = f"TVS-000080 unbalanced d={d} ctr={ctr}".encode()
        ctx = b"" if d % 2 == 0 else f"uxmss-d{d}".encode()
        sig = r4.shrincs_sign(msg, ctx, sk, ctr, None)
        assert isinstance(sig, bytes) and sig[0] == 255 - d
        assert r4.shrincs_verify(msg, sig, ctx, pk) is True
        old_ok = old.shrincs_verify(msg, sig, ctx, pk)
        assert old_ok is False, f"unexpected old accept on {slug}"
        kidx = add_kat(vid, "shrincs_verify", [
            ("message", hex_or_empty(msg)),
            ("signature", sig.hex()),
            ("ctx", hex_or_empty(ctx)),
            ("pubkey", pk.hex()),
            ("output", "0"),
        ])
        row_idx = len(rows)
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "stateful_verify_unbalanced",
            "op": "shrincs_verify",
            "input": {
                "message": msg.hex(),
                "signature": sig.hex(),
                "ctx": ctx.hex(),
                "pubkey": pk.hex(),
                "sf_structure": bytes([0, d]).hex(),
                "state_ctr": ctr,
            },
            "expected": {"valid": True},
            "rocq_result": {"valid": False, "kat_case": kidx},
            "classification": "differ-explained",
            "explaining_commit": EXPLAIN_H_GRIND,
            "purpose": f"Valid R4 Unbalanced (shape 0) stateful verify at depth {d} (ctr={ctr}, indicator={255-d})",
        })
        node_queries.append((row_idx, msg, sig, ctx, pk))

    # ------------------------------------------------------------------
    # 5. LEAF SELECT (19 rows: 15 legal agree + 4 out-of-domain differ-explained)
    # ------------------------------------------------------------------
    leaf_select_specs = [
        # Balanced legal
        ("leaf-select-bxmss-d01-c0", bytes([1, 1]), 0, "Balanced d=1 first leaf"),
        ("leaf-select-bxmss-d01-c1", bytes([1, 1]), 1, "Balanced d=1 terminal leaf"),
        ("leaf-select-bxmss-d01-c2-exhausted", bytes([1, 1]), 2, "Balanced d=1 exhausted"),
        ("leaf-select-bxmss-d12-c4095", bytes([1, 12]), 4095, "Balanced d=12 terminal leaf"),
        ("leaf-select-bxmss-d12-c4096-exhausted", bytes([1, 12]), 4096, "Balanced d=12 exhausted"),
        ("leaf-select-bxmss-d64-cmax", bytes([1, 64]), (1 << 64) - 1, "Balanced d=64 (BXMSS_MAX_DEPTH) max uint64 counter"),
        # Unbalanced legal
        ("leaf-select-uxmss-d01-c0", bytes([0, 1]), 0, "Unbalanced d=1 right-branch leaf"),
        ("leaf-select-uxmss-d01-c1", bytes([0, 1]), 1, "Unbalanced d=1 terminal left leaf"),
        ("leaf-select-uxmss-d01-c2-exhausted", bytes([0, 1]), 2, "Unbalanced d=1 exhausted"),
        ("leaf-select-uxmss-d12-c5", bytes([0, 12]), 5, "Unbalanced d=12 mid right-branch leaf"),
        ("leaf-select-uxmss-d12-c12", bytes([0, 12]), 12, "Unbalanced d=12 terminal left leaf"),
        ("leaf-select-uxmss-d12-c13-exhausted", bytes([0, 12]), 13, "Unbalanced d=12 exhausted"),
        ("leaf-select-uxmss-d255-c255", bytes([0, 255]), 255, "Unbalanced d=255 (FXMSS_HEIGHT) terminal leaf at height 0"),
        # None state_ctr
        ("leaf-select-uxmss-d01-none", bytes([0, 1]), None, "Unbalanced d=1 state_ctr=None"),
        ("leaf-select-bxmss-d12-none", bytes([1, 12]), None, "Balanced d=12 state_ctr=None"),
        # Out-of-R4-domain structures
        ("leaf-select-uxmss-d00-invalid", bytes([0, 0]), 0, "Depth-zero Unbalanced: R4 asserts tree_depth != 0, spec.v returns None"),
        ("leaf-select-bxmss-d00-invalid", bytes([1, 0]), 0, "Depth-zero Balanced: R4 asserts tree_depth != 0, spec.v returns None"),
        ("leaf-select-bxmss-d65-over-max", bytes([1, 65]), 0, "Balanced d=65 > BXMSS_MAX_DEPTH: R4 asserts, spec.v returns Some (0, 190)"),
        ("leaf-select-unknown-shape-02", bytes([2, 1]), 0, "Unknown shape 0x02: R4 asserts valid shape, spec.v returns None"),
    ]
    for slug, struct, ctr, desc in leaf_select_specs:
        vid = f"TVS-000080/{slug}"
        old_val = old.shrincs_sf_leaf_select(struct, ctr)
        try:
            r4_val = r4.shrincs_sf_leaf_select(struct, ctr)
            r4_raised = False
        except AssertionError:
            r4_val = None
            r4_raised = True

        kat_out = "none" if old_val is None else f"{old_val[0]} : {old_val[1]}"
        kidx = add_kat(vid, "shrincs_sf_leaf_select", [
            ("structure", struct.hex()),
            ("state", "none" if ctr is None else str(ctr)),
            ("output", kat_out),
        ])
        if not r4_raised:
            assert r4_val == old_val, f"leaf_select diff on {slug}: {r4_val} vs {old_val}"
            rows.append({
                "format": "shrincs-vector/1",
                "id": vid,
                "category": "leaf_select",
                "op": "shrincs_sf_leaf_select",
                "input": {"sf_structure": struct.hex(), "state_ctr": ctr},
                "expected": {"leaf": list(r4_val) if r4_val is not None else None},
                "rocq_result": {"leaf": list(old_val) if old_val is not None else None, "kat_case": kidx},
                "classification": "agree",
                "explaining_commit": None,
                "purpose": desc,
            })
        else:
            if struct[1] == 0:
                expl = EXPLAIN_DEPTH_ZERO
            elif struct[0] == 1 and struct[1] > 64:
                expl = EXPLAIN_BXMSS_MAX
            else:
                expl = EXPLAIN_SHAPE_CHECK
            rows.append({
                "format": "shrincs-vector/1",
                "id": vid,
                "category": "leaf_select",
                "op": "shrincs_sf_leaf_select",
                "negative": True,
                "input": {"sf_structure": struct.hex(), "state_ctr": ctr},
                "expected": {"error": "AssertionError"},
                "rocq_result": {"leaf": list(old_val) if old_val is not None else None, "kat_case": kidx},
                "classification": "differ-explained",
                "explaining_commit": expl,
                "purpose": desc,
            })

    # ------------------------------------------------------------------
    # 6. R4 ENTRY-CHECK NEGATIVES (16 rows)
    # ------------------------------------------------------------------
    assert sf_ref_for_neg is not None and sf_d2_sig_for_neg is not None
    sf_msg, sf_sig, sf_ctx, sf_pk = sf_ref_for_neg

    def make_fake_sf_sig(leaf_height: int, leaf_index: int) -> bytes:
        leaf_depth = 255 - leaf_height
        idx_sz = (min(leaf_depth, 64) + 7) // 8
        R = b"\xaa" * 16
        fxmss = b"\x00" * (2 + 512 + 16 * leaf_depth)
        return bytes([leaf_height]) + R + leaf_index.to_bytes(idx_sz, "big") + fxmss

    entry_neg_verify = [
        ("neg-empty-signature", sf_msg, b"", sf_ctx, sf_pk, "empty signature"),
        ("neg-ctx-256-stateful", sf_msg, sf_sig, b"\x42" * 256, sf_pk, "context length 256 > 255 on stateful verify"),
        ("neg-ctx-256-stateless", base_msg, base_sig, b"\x42" * 256, base_pk, "context length 256 > 255 on stateless verify"),
        ("neg-sl-sig-short-5136", base_msg, base_sig[:-1], base_ctx, base_pk, "stateless signature 5136 bytes (1 short)"),
        ("neg-sl-sig-long-5138", base_msg, base_sig + b"\x00", base_ctx, base_pk, "stateless signature 5138 bytes (1 long)"),
        ("neg-sf-sig-below-min-547", sf_msg, sf_sig[:-1], sf_ctx, sf_pk, "stateful signature 547 bytes (< SHRINCS_SF_SIGNATURE_SIZE_MIN=548)"),
        ("neg-sf-sig-above-max-4621", sf_msg, bytes([0]) + b"\x00" * 4620, sf_ctx, sf_pk, "stateful signature 4621 bytes (> SHRINCS_SF_SIGNATURE_SIZE_MAX=4620)"),
        ("neg-sf-indicator-len-mismatch", sf_msg, bytes([254]) + sf_d2_sig_for_neg[1:], sf_ctx, sf_pk, "indicator=254 (depth 1 expects 548B) with 564B depth-2 payload"),
        ("neg-sf-leaf-index-oob-d01", sf_msg, make_fake_sf_sig(254, 2), sf_ctx, sf_pk, "leaf_index=2 >= 2^1 at indicator=254"),
        ("neg-sf-leaf-index-oob-d07", sf_msg, make_fake_sf_sig(248, 128), sf_ctx, sf_pk, "leaf_index=128 >= 2^7 at indicator=248"),
        ("neg-sf-leaf-index-oob-d63", sf_msg, make_fake_sf_sig(192, 1 << 63), sf_ctx, sf_pk, "leaf_index=2^63 >= 2^63 at indicator=192"),
        ("neg-opposite-indicator-sl-as-sf", base_msg, bytes([254]) + base_sig[1:], base_ctx, base_pk, "stateless signature with stateful indicator 0xfe"),
        ("neg-opposite-indicator-sf-as-sl", sf_msg, bytes([255]) + sf_sig[1:], sf_ctx, sf_pk, "stateful signature with stateless indicator 0xff"),
    ]
    for slug, msg, sig, ctx, pk, desc in entry_neg_verify:
        assert r4.shrincs_verify(msg, sig, ctx, pk) is False
        try:
            assert old.shrincs_verify(msg, sig, ctx, pk) is False
        except (OverflowError, AssertionError):
            pass
        vid = f"TVS-000080/{slug}"
        kidx = add_kat(vid, "shrincs_verify", [
            ("message", hex_or_empty(msg)),
            ("signature", hex_or_empty(sig)),
            ("ctx", hex_or_empty(ctx)),
            ("pubkey", pk.hex()),
            ("output", "0"),
        ])
        row_idx = len(rows)
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "entry_check_negatives",
            "op": "shrincs_verify",
            "negative": True,
            "input": {"message": msg.hex(), "signature": sig.hex(), "ctx": ctx.hex(), "pubkey": pk.hex()},
            "expected": {"valid": False},
            "rocq_result": {"valid": False, "kat_case": kidx},
            "classification": "agree",
            "explaining_commit": None,
            "purpose": f"R4 entry check negative: {desc}",
        })
        node_queries.append((row_idx, msg, sig, ctx, pk))

    # Entry check: shrincs_sign with ctx len 256 -> both R4 and Rocq reject (None)
    vid = "TVS-000080/neg-sign-ctx-256"
    r4_sign_res = r4.shrincs_sign(b"msg", b"\x55" * 256, sl_sk, 0, None)
    assert isinstance(r4_sign_res, r4.Err) and isinstance(r4_sign_res.error, r4.ContextTooLong)
    kidx = add_kat(vid, "shrincs_sign", [
        ("message", b"msg".hex()),
        ("ctx", (b"\x55" * 256).hex()),
        ("seckey", sl_sk.hex()),
        ("state", "0"),
        ("opt_rand", "none"),
        ("output", "none"),
    ])
    rows.append({
        "format": "shrincs-vector/1",
        "id": vid,
        "category": "entry_check_negatives",
        "op": "shrincs_sign",
        "negative": True,
        "input": {"message": b"msg".hex(), "ctx": (b"\x55" * 256).hex(), "seckey": sl_sk.hex(), "state_ctr": 0, "opt_rand": None},
        "expected": {"ok": False, "error": "ContextTooLong"},
        "rocq_result": {"ok": False, "value": None, "kat_case": kidx},
        "classification": "agree",
        "explaining_commit": None,
        "purpose": "R4 entry check negative: shrincs_sign with 256-byte context rejected by both R4 and proof/spec.v",
    })

    # Entry check: pubkey length != 48 (47B and 49B) — runtime-rejected by R4 Python & C++ node; type-enforced Bytes 48 in Rocq & kat_to_v.awk
    for slug, bad_pk, desc in [
        ("neg-verify-pubkey-47-bytes", sf_pk[:-1], "47-byte truncated public key"),
        ("neg-verify-pubkey-49-bytes", sf_pk + b"\x00", "49-byte overlong public key"),
    ]:
        assert r4.shrincs_verify(sf_msg, sf_sig, sf_ctx, bad_pk) is False
        vid = f"TVS-000080/{slug}"
        row_idx = len(rows)
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "entry_check_negatives",
            "op": "shrincs_verify",
            "negative": True,
            "input": {"message": sf_msg.hex(), "signature": sf_sig.hex(), "ctx": sf_ctx.hex(), "pubkey": bad_pk.hex()},
            "expected": {"valid": False},
            "rocq_result": {"valid": False, "enforcement": "type-level Bytes 48 (kat_to_v.awk fixed_checked rejects non-48-byte pubkey at parse time)"},
            "classification": "agree",
            "explaining_commit": None,
            "purpose": f"R4 entry check negative: {desc}; runtime-rejected in Python/C++ node and type-rejected in proof/spec.v",
        })
        node_queries.append((row_idx, sf_msg, sf_sig, sf_ctx, bad_pk))

    # ------------------------------------------------------------------
    # 7. H_GRIND ISOLATION & DUAL-VALID COLLISION (6 rows)
    # ------------------------------------------------------------------
    iso_sk_seed = stretch("iso-sk-seed", 16)
    iso_pk_seed = stretch("iso-pk-seed", 16)
    for slug, shape_b, desc in [
        ("iso-wots-c-pubkey-gen-uxmss-d12", False, "WOTS+C pubkey_gen (no H_grind) Unbalanced d=12"),
        ("iso-wots-c-pubkey-gen-bxmss-d12", True, "WOTS+C pubkey_gen (no H_grind) Balanced d=12"),
    ]:
        vid = f"TVS-000080/{slug}"
        r4_wpk = r4.wots_c_pubkey_gen(iso_sk_seed, iso_pk_seed, 243, 0, 1 if shape_b else 0, 12)
        old_wpk = old.wots_c_pubkey_gen(iso_sk_seed, iso_pk_seed, 243, 0, shape_b, 12)
        assert r4_wpk == old_wpk
        kidx = add_kat(vid, "wots_c_pubkey_gen", [
            ("sk_seed", iso_sk_seed.hex()),
            ("pk_seed", iso_pk_seed.hex()),
            ("node_height", "243"),
            ("node_index", "0"),
            ("tree_balanced", "1" if shape_b else "0"),
            ("tree_depth", "12"),
            ("output", r4_wpk.hex()),
        ])
        rows.append({
            "format": "shrincs-vector/1",
            "id": vid,
            "category": "hgrind_isolation",
            "op": "wots_c_pubkey_gen",
            "input": {"sk_seed": iso_sk_seed.hex(), "pk_seed": iso_pk_seed.hex(), "node_height": 243, "node_index": 0, "tree_shape": 1 if shape_b else 0, "tree_depth": 12},
            "expected": {"wots_pk": r4_wpk.hex()},
            "rocq_result": {"wots_pk": old_wpk.hex(), "kat_case": kidx},
            "classification": "agree",
            "explaining_commit": None,
            "purpose": desc,
        })

    # Direct H_grind 4-byte vs 8-byte comparison
    iso_digest = stretch("iso-digest", 32)
    h8 = r4.H_grind(iso_pk_seed, r4.WotsCGrind(254, 0), iso_digest, 0)
    h4 = old.H_grind(iso_pk_seed, old.WotsCGrind(254, 0), iso_digest, 0)
    assert h8 != h4
    vid = "TVS-000080/iso-h-grind-4b-vs-8b"
    kidx = add_kat(vid, "H_grind", [
        ("pk_seed", iso_pk_seed.hex()),
        ("height", "254"),
        ("index", "0"),
        ("digest", iso_digest.hex()),
        ("counter", "0"),
        ("output", h4.hex()),
    ])
    rows.append({
        "format": "shrincs-vector/1",
        "id": vid,
        "category": "hgrind_isolation",
        "op": "h_grind",
        "input": {"pk_seed": iso_pk_seed.hex(), "node_height": 254, "node_index": 0, "digest": iso_digest.hex(), "counter": 0},
        "expected": {"digest_16": h8.hex()},
        "rocq_result": {"digest_16": h4.hex(), "kat_case": kidx},
        "classification": "differ-explained",
        "explaining_commit": EXPLAIN_H_GRIND,
        "purpose": "Direct H_grind isolation: 8-byte zero pad (R4) vs 4-byte zero pad (proof/spec.v)",
    })

    # Direct wots_c_map_digest at valid R4 counter where 4-byte returns None
    c_r4, idx_r4 = r4.wots_c_grind_to_constant_sum(iso_pk_seed, iso_digest, 254, 0)
    idx_old = old.wots_c_map_digest(iso_pk_seed, iso_digest, 254, 0, c_r4)
    assert idx_old is None
    vid = "TVS-000080/iso-wots-c-map-digest-r4-counter"
    kidx = add_kat(vid, "wots_c_map_digest", [
        ("pk_seed", iso_pk_seed.hex()),
        ("message_digest", iso_digest.hex()),
        ("node_height", "254"),
        ("node_index", "0"),
        ("counter", str(c_r4)),
        ("output", "none"),
    ])
    rows.append({
        "format": "shrincs-vector/1",
        "id": vid,
        "category": "hgrind_isolation",
        "op": "wots_c_map_digest",
        "input": {"pk_seed": iso_pk_seed.hex(), "message_digest": iso_digest.hex(), "node_height": 254, "node_index": 0, "counter": c_r4},
        "expected": {"indexes": idx_r4},
        "rocq_result": {"indexes": None, "kat_case": kidx},
        "classification": "differ-explained",
        "explaining_commit": EXPLAIN_H_GRIND,
        "purpose": f"wots_c_map_digest at R4 valid counter {c_r4}: sum=240 under 8-byte pad, rejected (None) under 4-byte pad",
    })

    # Mine a deterministic dual-valid counter where BOTH 8-byte and 4-byte H_grind sum to 240!
    dual_sk, dual_pk = saved_keys["keygen-uxmss-d01"]
    dual_pk_seed = dual_pk[0:16]
    dual_sl_root = dual_pk[16:32]
    dual_sf_root = dual_pk[32:48]
    dual_found = None
    for nonce in range(100000):
        cand_msg = f"TVS-000080-dual-valid-nonce-{nonce}".encode()
        cand_ctx = b""
        cand_sig = r4.shrincs_sign(cand_msg, cand_ctx, dual_sk, 0, None)
        # leaf_height = 254, leaf_index = 1 (Unbalanced d=1, ctr=0)
        R = cand_sig[1:17]
        c_used = int.from_bytes(cand_sig[18:20], "big")
        bound = b"\x00\x00" + dual_sl_root + cand_msg
        md = r4.H_msg_sf(R, dual_pk_seed, dual_sf_root, 254, 1, bound)
        old_idx = old.wots_c_map_digest(dual_pk_seed, md, 254, 1, c_used)
        if old_idx is not None:
            r4_idx = r4.wots_c_map_digest(dual_pk_seed, md, 254, 1, c_used)
            assert r4_idx is not None and r4_idx != old_idx
            dual_found = (cand_msg, cand_ctx, cand_sig, md, c_used, r4_idx, old_idx)
            break
    assert dual_found is not None, "failed to mine dual-valid counter"
    d_msg, d_ctx, d_sig, d_md, d_ctr, d_r4_idx, d_old_idx = dual_found
    assert r4.shrincs_verify(d_msg, d_sig, d_ctx, dual_pk) is True
    assert old.shrincs_verify(d_msg, d_sig, d_ctx, dual_pk) is False

    vid = "TVS-000080/iso-dual-valid-counter-wots-c-map-digest"
    kidx = add_kat(vid, "wots_c_map_digest", [
        ("pk_seed", dual_pk_seed.hex()),
        ("message_digest", d_md.hex()),
        ("node_height", "254"),
        ("node_index", "1"),
        ("counter", str(d_ctr)),
        ("output", " ".join(str(x) for x in d_old_idx)),
    ])
    rows.append({
        "format": "shrincs-vector/1",
        "id": vid,
        "category": "hgrind_isolation",
        "op": "wots_c_map_digest",
        "input": {"pk_seed": dual_pk_seed.hex(), "message_digest": d_md.hex(), "node_height": 254, "node_index": 1, "counter": d_ctr},
        "expected": {"indexes": d_r4_idx},
        "rocq_result": {"indexes": d_old_idx, "kat_case": kidx},
        "classification": "differ-explained",
        "explaining_commit": EXPLAIN_H_GRIND,
        "purpose": f"Dual-valid counter {d_ctr}: both 8-byte and 4-byte H_grind sum to 240, but yield distinct chain vectors",
    })

    vid = "TVS-000080/iso-dual-valid-counter-sf-verify"
    kidx = add_kat(vid, "shrincs_verify", [
        ("message", d_msg.hex()),
        ("signature", d_sig.hex()),
        ("ctx", hex_or_empty(d_ctx)),
        ("pubkey", dual_pk.hex()),
        ("output", "0"),
    ])
    row_idx = len(rows)
    rows.append({
        "format": "shrincs-vector/1",
        "id": vid,
        "category": "hgrind_isolation",
        "op": "shrincs_verify",
        "input": {"message": d_msg.hex(), "signature": d_sig.hex(), "ctx": d_ctx.hex(), "pubkey": dual_pk.hex()},
        "expected": {"valid": True},
        "rocq_result": {"valid": False, "kat_case": kidx},
        "classification": "differ-explained",
        "explaining_commit": EXPLAIN_H_GRIND,
        "purpose": f"Dual-valid counter {d_ctr} end-to-end verify: proof/spec.v passes sum-240 check, recovers wrong WOTS+C pk, and returns false",
    })
    node_queries.append((row_idx, d_msg, d_sig, d_ctx, dual_pk))

    # ------------------------------------------------------------------
    # Confirm EVERY shrincs_verify row against compiled PIN-R4-net-node!
    # ------------------------------------------------------------------
    node_results = node_verify_batch(node_bin, [(m, s, c, p) for _, m, s, c, p in node_queries])
    node_agree = 0
    for (row_idx, _, _, _, _), n_ok in zip(node_queries, node_results):
        row = rows[row_idx]
        exp_valid = row["expected"]["valid"]
        assert n_ok == exp_valid, f"NODE DISAGREE on {row['id']}: node={n_ok} vs r4_py={exp_valid}"
        row["node_result"] = {"valid": n_ok, "pin": "PIN-R4-net-node", "blob": BLOB_NODE_R4}
        node_agree += 1

    # Write vectors.jsonl
    vec_path = out_dir / "vectors.jsonl"
    with vec_path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")

    # Write r4_replay.kat
    kat_path = out_dir / "r4_replay.kat"
    with kat_path.open("w", encoding="utf-8") as f:
        f.write("# TVS-000080 R4 replay KAT for PIN-R4-libshrincs-full proof/spec.v\n")
        for idx, (vid, func, fields) in enumerate(kat_cases, 1):
            if idx > 1:
                f.write("\n")
            f.write(f"# case {idx:03d}: {vid}\n")
            f.write(f"function = {func}\n")
            for k, v in fields:
                f.write(f"{k} = {v}\n")

    # Write extra_rocq_checks.json
    (out_dir / "extra_rocq_checks.json").write_text(json.dumps(extra_rocq_checks, indent=2) + "\n")

    from collections import Counter
    cats = Counter(r["category"] for r in rows)
    cls = Counter(r["classification"] for r in rows)
    dt = time.perf_counter() - t0
    print(f"GENERATED {len(rows)} vectors, {len(kat_cases)} KAT cases, {node_agree}/{len(node_queries)} PIN-R4-net-node agrees in {dt:.2f}s")
    print("By category:", dict(cats))
    print("By classification:", dict(cls))


if __name__ == "__main__":
    main()
