#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room MIT differential & mutation-killing vector generator for TVS-000067.

Generates `shrincs-vector/1` JSONL rows targeting:
  - PIN-R4-net-node (shrincsnet/bitcoin-dev @ d8b784533619, src/crypto/shrincs.cpp)
  - PIN-R4-bip / PIN-R4-bip-impl (SHRINCS/shrincs-bip @ 4a01ad55578d & aba7b302fbd9)
using only Python's standard library (`hashlib`, `json`, `struct`).
"""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

N = 16
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CONSTANT_SUM = 240
WOTS_CHAIN_MAX = 15
WOTS_C_CHAINS_SIZE = WOTS_C_CHAIN_COUNT * N
STATELESS_SIG_SIZE = 5777

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_GRIND = 22


def _seed_bytes(label: str, length: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < length:
        out.extend(hashlib.sha256(f"TVS-000067|{label}|{ctr}".encode()).digest())
        ctr += 1
    return bytes(out[:length])


def pack_adrs(height: int, index: int, adrs_type: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return struct.pack(">BQBIII", height & 0xFF, index & 0xFFFFFFFFFFFFFFFF, adrs_type & 0xFF, w1, w2, w3)


def tweaked_hash(pk_seed: bytes, adrs: bytes, data: bytes) -> bytes:
    return hashlib.sha256(pk_seed + bytes(64 - N) + adrs + data).digest()[:N]


def h_grind_8b(pk_seed: bytes, height: int, index: int, digest: bytes, counter: int) -> bytes:
    adrs10 = pack_adrs(height, index, SF_WOTS_C_GRIND)[:10]
    tail = bytes(8) + struct.pack(">H", counter & 0xFFFF)
    return hashlib.sha256(pk_seed + bytes(64 - N) + adrs10 + digest + tail).digest()[:N]


def nibbles_32(x: bytes) -> list[int]:
    out = []
    for b in x[:16]:
        out.append((b >> 4) & 0x0F)
        out.append(b & 0x0F)
    return out


def h_msg_sf(r: bytes, pk_seed: bytes, sf_root: bytes, leaf_height: int, leaf_index: int, ctx: bytes, sl_root: bytes, msg: bytes) -> bytes:
    leaf = struct.pack(">BQ", leaf_height & 0xFF, leaf_index & 0xFFFFFFFFFFFFFFFF)
    ctx_hdr = bytes([0, len(ctx) & 0xFF])
    inner = hashlib.sha256(r + pk_seed + sf_root + leaf + ctx_hdr + ctx + sl_root + msg).digest()
    return hashlib.sha256(r + pk_seed + inner + leaf).digest()


def leaf_index_size(leaf_depth: int) -> int:
    return (min(leaf_depth, FXMSS_INDEX_BITS) + 7) // 8


def expected_stateful_len(leaf_depth: int) -> int:
    return 1 + N + leaf_index_size(leaf_depth) + 2 + WOTS_C_CHAINS_SIZE + leaf_depth * N


def validate_outer_header(sig: bytes) -> dict:
    """Reference ValidateOuterHeader(sig) per TASK-038007 (zero SHA-256 calls)."""
    if not sig:
        return {"ok": False, "reason": "empty-sig"}
    ind = sig[0]
    if ind == FXMSS_HEIGHT:
        if len(sig) != STATELESS_SIG_SIZE:
            return {"ok": False, "reason": "stateless-len-mismatch"}
        return {"ok": True, "kind": "stateless", "indicator": ind}
    depth = FXMSS_HEIGHT - ind
    idx_sz = leaf_index_size(depth)
    exp_len = 1 + N + idx_sz + 2 + WOTS_C_CHAINS_SIZE + depth * N
    if len(sig) != exp_len:
        return {"ok": False, "reason": "stateful-len-mismatch", "expected_len": exp_len}
    idx = int.from_bytes(sig[1 + N : 1 + N + idx_sz], "big")
    if depth < FXMSS_INDEX_BITS and idx >= (1 << depth):
        return {"ok": False, "reason": "leaf-index-out-of-range", "leaf_depth": depth, "leaf_index": idx}
    return {"ok": True, "kind": "stateful", "indicator": ind, "leaf_depth": depth, "leaf_index": idx}


def build_synthetic_stateful_case(
    label: str,
    leaf_depth: int,
    leaf_index: int,
    ctx: bytes,
    msg: bytes,
    target_sum: int = WOTS_C_CONSTANT_SUM,
) -> tuple[bytes, bytes, dict]:
    """Construct a deterministic (pubkey, sig) pair whose WOTS+C + FXMSS auth path
    reconstructs sf_root for the given (leaf_depth, leaf_index, target_sum).
    Works in O(leaf_depth) time even for leaf_depth = 255 and leaf_index >= 2^63,
    and supports target_sum != 240 or out-of-range leaf_index to create true mutation-killing vectors.
    """
    leaf_height = FXMSS_HEIGHT - leaf_depth
    pk_seed = _seed_bytes(f"{label}|pk_seed", N)
    sl_root = _seed_bytes(f"{label}|sl_root", N)
    r = _seed_bytes(f"{label}|R", N)

    # First pick deterministic WOTS+C signature chains and auth siblings, then find a counter
    # with nibbles sum == target_sum for a fixed dummy sf_root? Wait: h_msg_sf depends on sf_root!
    # So instead: pick WOTS secret chains (j=0) and auth siblings, compute the exact WOTS PK -> sf_root
    # FIRST (since WOTS PK and sf_root do NOT depend on message/counter!), THEN compute h_msg_sf
    # using that exact sf_root, grind counter to target_sum, and emit the exact WOTS chains at indexes[i]!
    sk_chains = [_seed_bytes(f"{label}|wots|{i}", N) for i in range(WOTS_C_CHAIN_COUNT)]
    pk_chains = bytearray()
    chain_states: list[list[bytes]] = []
    for i in range(WOTS_C_CHAIN_COUNT):
        states = [sk_chains[i]]
        cur = sk_chains[i]
        for j in range(WOTS_CHAIN_MAX):
            cur = tweaked_hash(pk_seed, pack_adrs(leaf_height, leaf_index, SF_WOTS_C_HASH, 0, i, j), cur)
            states.append(cur)
        chain_states.append(states)
        pk_chains.extend(cur)

    wots_pk = tweaked_hash(pk_seed, pack_adrs(leaf_height, leaf_index, SF_WOTS_C_PK), bytes(pk_chains))

    auth_siblings = [_seed_bytes(f"{label}|auth|{lvl}", N) for lvl in range(leaf_depth)]
    node = wots_pk
    for lvl in range(leaf_depth):
        anc = 0 if lvl >= 64 else (leaf_index >> lvl)
        parent_adrs = pack_adrs(leaf_height + lvl + 1, anc >> 1, SF_FXMSS_TREE)
        sib = auth_siblings[lvl]
        both = (sib + node) if (anc & 1) else (node + sib)
        node = tweaked_hash(pk_seed, parent_adrs, both)
    sf_root = node
    pubkey = pk_seed + sl_root + sf_root

    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, msg)
    found_ctr = None
    found_idx = None
    for ctr in range(65536):
        h = h_grind_8b(pk_seed, leaf_height, leaf_index, digest, ctr)
        idxs = nibbles_32(h)
        if sum(idxs) == target_sum:
            found_ctr = ctr
            found_idx = idxs
            break
    assert found_ctr is not None, f"Failed to grind target_sum={target_sum} for {label}"

    idx_sz = leaf_index_size(leaf_depth)
    sig = bytearray()
    sig.append(leaf_height)
    sig.extend(r)
    sig.extend(leaf_index.to_bytes(idx_sz, "big"))
    sig.extend(struct.pack(">H", found_ctr))
    for i in range(WOTS_C_CHAIN_COUNT):
        sig.extend(chain_states[i][found_idx[i]])
    for sib in auth_siblings:
        sig.extend(sib)

    meta = {
        "leaf_height": leaf_height,
        "leaf_depth": leaf_depth,
        "leaf_index": leaf_index,
        "leaf_index_size": idx_sz,
        "counter": found_ctr,
        "nibble_sum": sum(found_idx),
        "sig_len": len(sig),
    }
    return pubkey, bytes(sig), meta


def make_row(vid: str, category: str, purpose: str, mutation_killed: str, msg: bytes, sig: bytes, ctx: bytes, pk: bytes, expected_verify: bool, extra: dict | None = None) -> dict:
    hdr = validate_outer_header(sig)
    row = {
        "format": "shrincs-vector/1",
        "id": vid,
        "op": "verify",
        "category": category,
        "purpose": purpose,
        "mutation_killed": mutation_killed,
        "input": {
            "message": msg.hex(),
            "signature": sig.hex(),
            "context": ctx.hex(),
            "pubkey": pk.hex(),
        },
        "expected": {
            "verify": expected_verify,
            "validate_outer_header": hdr["ok"],
        },
    }
    if extra:
        row["meta"] = extra
    return row


def generate_all() -> list[dict]:
    rows: list[dict] = []
    base_msg = b"TVS-000067 differential conformance message"

    # 1. Positive stateful vectors across ALL 8 leaf_index_size widths (1..8B), depths 1..255,
    #    including leaf_depth >= 64 with leaf_index >= 2^63 and 2^64-1 (ShiftRight shift==63 & >=64).
    pos_specs = [
        ("pos-d1-idx0", 1, 0, b""),
        ("pos-d1-idx1", 1, 1, b"ctx21-shrincs-p2mr-01"),
        ("pos-d8-idx255", 8, 255, b""),
        ("pos-d9-idx256", 9, 256, b"ctx"),
        ("pos-d16-idx65535", 16, 65535, b""),
        ("pos-d17-idx65536", 17, 65536, b""),
        ("pos-d24-idx16777215", 24, (1 << 24) - 1, b""),
        ("pos-d32-idxmax", 32, (1 << 32) - 1, b""),
        ("pos-d33-idx2p32", 33, 1 << 32, b""),
        ("pos-d48-idxmax", 48, (1 << 48) - 1, b""),
        ("pos-d56-idxmax", 56, (1 << 56) - 1, b""),
        ("pos-d63-idxmax", 63, (1 << 63) - 1, b""),
        ("pos-d64-idx2p63", 64, 1 << 63, b""),
        ("pos-d64-idxu64max", 64, (1 << 64) - 1, b""),
        ("pos-d65-idxu64max", 65, (1 << 64) - 1, b""),
        ("pos-d128-idx2p63", 128, 1 << 63, b""),
        ("pos-d255-idxu64max", 255, (1 << 64) - 1, b""),
        ("pos-ctx255", 2, 3, bytes(range(255))),
    ]
    for name, depth, idx, ctx in pos_specs:
        pk, sig, meta = build_synthetic_stateful_case(name, depth, idx, ctx, base_msg)
        rows.append(make_row(
            f"TVS-000067/{name}",
            "stateful-conformance",
            f"Valid stateful verify at leaf_depth={depth} (indicator={255-depth}), leaf_index={idx}, idx_bytes={meta['leaf_index_size']}, ctx_len={len(ctx)}",
            "M7:ShiftRight(shift>=64)" if depth >= 64 else "baseline-positive",
            base_msg, sig, ctx, pk, True, meta,
        ))

    # 2. M1: Pubkey length check (shrincs.cpp:337) — 47B and 49B pubkeys
    pk1, sig1, _ = build_synthetic_stateful_case("m1-ref", 1, 0, b"", base_msg)
    rows.append(make_row("TVS-000067/neg-pk-47b", "v-neg-entry", "47-byte pubkey rejected", "M1:pubkey.size()!=48", base_msg, sig1, b"", pk1[:47], False))
    rows.append(make_row("TVS-000067/neg-pk-49b", "v-neg-entry", "49-byte pubkey rejected", "M1:pubkey.size()!=48", base_msg, sig1, b"", pk1 + b"\x00", False))

    # 3. M2: Context > 255 bytes paired with an otherwise valid signature (shrincs.cpp:338, FND-000452)
    ctx256 = bytes([0xA5] * 256)
    pk_c, sig_c, meta_c = build_synthetic_stateful_case("m2-ctx256", 2, 1, ctx256, base_msg)
    rows.append(make_row(
        "TVS-000067/neg-ctx-256b-valid-sig",
        "v-neg-mutation-killer",
        "256-byte context paired with cryptographically matching signature kills ctx.size()>255 deletion",
        "M2:ctx.size()>255",
        base_msg, sig_c, ctx256, pk_c, False, meta_c,
    ))

    # 4. M3: Empty signature (shrincs.cpp:342)
    rows.append(make_row("TVS-000067/neg-sig-empty", "v-neg-entry", "0-byte empty signature rejected", "M3:sig.empty()", base_msg, b"", b"", pk1, False))

    # 5. M4: Stateless indicator 0xFF wrong lengths (1B, 5776B, 5778B)
    rows.append(make_row("TVS-000067/neg-stateless-1b", "v-neg-header", "1-byte stateless 0xFF signature rejected", "M4:stateless-len", base_msg, b"\xff", b"", pk1, False))
    rows.append(make_row("TVS-000067/neg-stateless-5776b", "v-neg-header", "5776-byte (expected-1) stateless signature rejected", "M4:stateless-len", base_msg, b"\xff" + bytes(5775), b"", pk1, False))
    rows.append(make_row("TVS-000067/neg-stateless-5778b", "v-neg-header", "5778-byte (expected+1) stateless signature rejected", "M4:stateless-len", base_msg, b"\xff" + bytes(5777), b"", pk1, False))

    # 6. M5: Stateful length mismatches (-1/+1) & indicator-vs-leaf_depth inversion canary
    rows.append(make_row("TVS-000067/neg-stateful-d1-minus1", "v-neg-header", "547-byte (d=1 expected-1) stateful signature rejected", "M5:stateful-len", base_msg, sig1[:-1], b"", pk1, False))
    rows.append(make_row("TVS-000067/neg-stateful-d1-plus1", "v-neg-header", "549-byte (d=1 expected+1) stateful signature rejected", "M5:stateful-len", base_msg, sig1 + b"\x00", b"", pk1, False))
    # Indicator=0x01 has leaf_depth=254 (expected 4603B), NOT leaf_depth=1 (548B)
    sig_inv = bytes([0x01]) + sig1[1:]
    rows.append(make_row("TVS-000067/neg-indicator-depth-inversion", "v-neg-header", "548-byte sig with indicator=0x01 (leaf_depth=254, needs 4603B) kills indicator/depth inversion", "M5:indicator-vs-leaf_depth", base_msg, sig_inv, b"", pk1, False))

    # 7. M6: Out-of-range leaf_index >= (1 << leaf_depth) with cryptographically valid WOTS+C & FXMSS auth path (FND-012122)
    for depth in (1, 8, 32, 63):
        bad_idx = 1 << depth
        # Note: for depth=8, bad_idx=256 doesn't fit in 1 byte! Wait: leaf_index_size(8)=1, so max 1-byte value is 255 < 256.
        # For depth in {1, 7, 31, 63}, (1 << depth) DOES fit in leaf_index_size(depth) bytes!
        # Let's check exact byte capacity: for depth=1 (1B: 0..255), bad_idx=2 fits; depth=7 (1B: 0..255), bad_idx=128 fits;
        # depth=31 (4B), bad_idx=2^31 fits; depth=63 (8B), bad_idx=2^63 fits!
        if bad_idx >= (1 << (8 * leaf_index_size(depth))):
            continue
        pk_oob, sig_oob, meta_oob = build_synthetic_stateful_case(f"m6-oob-d{depth}", depth, bad_idx, b"", base_msg)
        rows.append(make_row(
            f"TVS-000067/neg-oob-idx-d{depth}",
            "v-neg-mutation-killer",
            f"Out-of-range leaf_index=2^{depth} at leaf_depth={depth} with valid WOTS+C/auth kills L364 deletion",
            "M6:leaf_index>=(1ULL<<leaf_depth)",
            base_msg, sig_oob, b"", pk_oob, False, meta_oob,
        ))
    # Also include depth=7 (1-byte boundary) and depth=31 (4-byte boundary)
    for depth in (7, 31):
        bad_idx = 1 << depth
        pk_oob, sig_oob, meta_oob = build_synthetic_stateful_case(f"m6-oob-d{depth}", depth, bad_idx, b"", base_msg)
        rows.append(make_row(
            f"TVS-000067/neg-oob-idx-d{depth}",
            "v-neg-mutation-killer",
            f"Out-of-range leaf_index=2^{depth} at leaf_depth={depth} with valid WOTS+C/auth kills L364 deletion",
            "M6:leaf_index>=(1ULL<<leaf_depth)",
            base_msg, sig_oob, b"", pk_oob, False, meta_oob,
        ))

    # 8. M8: WOTS+C bad constant sum (sum=239 and sum=241) with matching WOTS+C/auth root (FND-000412)
    for bad_sum in (239, 241):
        pk_s, sig_s, meta_s = build_synthetic_stateful_case(f"m8-sum{bad_sum}", 2, 1, b"", base_msg, target_sum=bad_sum)
        rows.append(make_row(
            f"TVS-000067/neg-wots-sum-{bad_sum}",
            "v-neg-mutation-killer",
            f"WOTS+C counter yielding sum={bad_sum} (!=240) with matching sf_root kills L304 deletion",
            "M8:sum!=WOTS_C_CONSTANT_SUM",
            base_msg, sig_s, b"", pk_s, False, meta_s,
        ))

    # 9. M9: Cryptographic binding & 1-bit mutation vectors (chain flip, auth flip, R flip, sl_root flip)
    pk_b, sig_b, meta_b = build_synthetic_stateful_case("m9-binding", 4, 5, b"bind", base_msg)
    def flip_byte(b: bytes, pos: int) -> bytes:
        ba = bytearray(b); ba[pos] ^= 0x01; return bytes(ba)

    rows.append(make_row("TVS-000067/neg-flip-r", "v-neg-crypto", "1-bit flip in randomizer R rejected", "M9:root-mismatch", base_msg, flip_byte(sig_b, 1), b"bind", pk_b, False))
    rows.append(make_row("TVS-000067/neg-flip-wots-chain", "v-neg-crypto", "1-bit flip in WOTS+C chain 0 rejected", "M9:root-mismatch", base_msg, flip_byte(sig_b, 1 + N + 1 + 2), b"bind", pk_b, False))
    rows.append(make_row("TVS-000067/neg-flip-auth-node", "v-neg-crypto", "1-bit flip in FXMSS auth sibling rejected", "M9:root-mismatch", base_msg, flip_byte(sig_b, len(sig_b) - 1), b"bind", pk_b, False))
    rows.append(make_row("TVS-000067/neg-flip-sl-root", "v-neg-crypto", "1-bit flip in pk sl_root breaks stateful H_msg_sf domain binding", "M9:sl_root-binding", base_msg, sig_b, b"bind", flip_byte(pk_b, N), False))
    rows.append(make_row("TVS-000067/neg-flip-msg", "v-neg-crypto", "1-bit flip in message rejected", "M9:msg-binding", flip_byte(base_msg, 0), sig_b, b"bind", pk_b, False))

    return rows


def main() -> None:
    rows = generate_all()
    out_path = Path(__file__).parent / "vectors.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print(f"Wrote {len(rows)} vectors to {out_path}")


if __name__ == "__main__":
    main()
