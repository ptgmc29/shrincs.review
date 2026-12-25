#!/usr/bin/env python3
"""Deterministic source & arithmetic verification script for TASK-965154:
hashsig.cpp fors_choice() stack buffer overflow past u32 y[33] under runtime
parameters passing main()'s assertion (PIN-R4-anthropic-000011).

Usage:
  python3 repro.py /path/to/notes/000011-bitcoin-upgrade/scripts/frontier
  # or set CRYPTO_NOTES_FRONTIER=/path/to/.../scripts/frontier
"""

import hashlib
import os
import re
import sys
from pathlib import Path

FRONTIER_DIR = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CRYPTO_NOTES_FRONTIER", "")
if not FRONTIER_DIR or not os.path.isdir(FRONTIER_DIR):
    sys.exit(
        "Usage: python3 repro.py <path-to-notes/000011-bitcoin-upgrade/scripts/frontier> "
        "(or set CRYPTO_NOTES_FRONTIER)"
    )

HASHSIG = Path(FRONTIER_DIR) / "hashsig.cpp"
EXPECTED_BLOB = "ab01b4d504fa7a168cae33f930f63a37d69699f4"
EXPECTED_TEST_BLOB = "cf3c25ef643e269dbc208f3ae991c975d3a97fce"


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


def verify_source(src: str) -> None:
    lines = src.splitlines()
    assert lines[108].strip() == "const int MAXL = 72, MAXK = 40;", lines[108]
    assert "u32 x[20], y[33] = {};" in lines[252], lines[252]
    assert (
        "for (int i = 0; 32 * i < at + tree_bytes + key_bytes; i++) x[16] = i, sha256(y + 8 * i, x, 17);"
        in lines[260]
    ), lines[260]
    assert "assert(L <= MAXL && K <= MAXK && H - layer_height(0) <= 64);" in lines[451], lines[451]
    assert "for (int i = 0; i < 8; i++) out[i] = T{} + state[i];" in lines[100], lines[100]
    assert "x[at / 32 + 1]" in lines[145], lines[145]
    assert "c = fors_choice(r, msg);" in lines[343], lines[343]
    assert "static vector<Node> x(base + T_LEAVES + LANES);" in lines[358], lines[358]
    assert "c = fors_choice(s, msg)" in lines[399], lines[399]


def lg(x: int) -> int:
    assert x > 0
    return x.bit_length() - 1


def layer_height(H: int, D: int, layer: int) -> int:
    return (H + D - 1 - layer) // D


def check_params(name: str, H: int, D: int, W: int, L: int, SUM: int, K: int, T_LEAVES: int, M: int) -> dict:
    MAXL, MAXK, Y_WORDS = 72, 40, 33
    assert 0 < T_LEAVES < 2**31, "must fit cleanly in signed 32-bit atoi()"
    h0 = layer_height(H, D, 0)
    top_h = layer_height(H, D, D - 1)
    assert L <= MAXL and K <= MAXK and H - h0 <= 64, "failed main() assertion"
    assert M == 0, "FORS mode"
    a = lg(T_LEAVES // K)
    assert T_LEAVES == K * (1 << a), "exact power-of-2 FORS trees"
    assert ((K - 1) << a) < 2**31, "no signed shift UB on i << a"

    at = (K * a + 7) // 8
    tree_bytes = (H - h0 + 7) // 8
    key_bytes = (h0 + 7) // 8
    total_bytes = at + tree_bytes + key_bytes

    iters = []
    max_written_idx = -1
    for i in range(100):
        if 32 * i < total_bytes:
            lo, hi = 8 * i, 8 * i + 7
            iters.append((i, lo, hi))
            max_written_idx = max(max_written_idx, hi)
        else:
            break

    oob_write_words = max(0, max_written_idx + 1 - Y_WORDS)
    oob_write_bytes = oob_write_words * 4

    at_after_tree = at + tree_bytes
    max_read_bit_start = 8 * at_after_tree
    max_read_idx = (max_read_bit_start // 32) + 1 if key_bytes > 0 else ((8 * (at_after_tree - 1)) // 32) + 1
    oob_read_words = max(0, max_read_idx + 1 - Y_WORDS)

    sig_words = 4 + 4 * K * a + 4 * (K + H + D * L)
    return {
        "name": name,
        "cli": f"./hashsig vector {H} {D} {W} {L} {SUM} {K} {T_LEAVES} {M}",
        "H": H,
        "D": D,
        "K": K,
        "a": a,
        "h0": h0,
        "top_h": top_h,
        "top_leaves": 1 << top_h,
        "at": at,
        "tree_bytes": tree_bytes,
        "key_bytes": key_bytes,
        "total_bytes": total_bytes,
        "iters": iters,
        "max_written_idx": max_written_idx,
        "oob_write_words": oob_write_words,
        "oob_write_bytes": oob_write_bytes,
        "max_read_idx": max_read_idx,
        "oob_read_words": oob_read_words,
        "verify_sig_bytes": sig_words * 4,
    }


def main() -> None:
    raw = HASHSIG.read_bytes()
    blob = git_blob_sha(raw)
    assert blob == EXPECTED_BLOB, f"blob mismatch: {blob} != {EXPECTED_BLOB}"
    verify_source(raw.decode())
    print(f"Verified pinned file blob SHA: {blob}")

    test_raw = HASHSIG.with_name("hashsig_test.py").read_bytes()
    test_blob = git_blob_sha(test_raw)
    assert test_blob == EXPECTED_TEST_BLOB, f"test blob mismatch: {test_blob} != {EXPECTED_TEST_BLOB}"

    cases = [
        ("Minimal fast CLI trigger (K=40, a=25, H=25, D=4)", 25, 4, 16, 35, 0, 40, 40 * (1 << 25), 0),
        ("Smaller-a trigger (K=40, a=24, H=65, D=8)", 65, 8, 16, 35, 0, 40, 40 * (1 << 24), 0),
        ("Smaller-K trigger (K=38, a=25, H=72, D=8)", 72, 8, 16, 35, 0, 38, 38 * (1 << 25), 0),
        ("Larger-H trigger (K=40, a=25, H=72, D=8)", 72, 8, 16, 35, 0, 40, 40 * (1 << 25), 0),
    ]
    for c in cases:
        r = check_params(*c)
        assert r["oob_write_words"] == 7 and r["oob_write_bytes"] == 28
        if r["at"] + r["tree_bytes"] >= 128:
            assert r["oob_read_words"] >= 1
        print(
            f"CASE PASS ({r['name']}): total={r['total_bytes']} B (> 128), "
            f"writes y[33..{r['max_written_idx']}] ({r['oob_write_bytes']} B OOB), "
            f"bits() max read y[{r['max_read_idx']}], verify() sig={r['verify_sig_bytes']:,} B"
        )

    nums = [list(map(int, m)) for m in re.findall(r"\b(\d+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+)\b", test_raw.decode())]
    fors_sets = [p for p in nums if p[7] == 0]
    max_shipped = max(
        (K * lg(T // K) + 7) // 8 + (H - layer_height(H, D, 0) + 7) // 8 + (layer_height(H, D, 0) + 7) // 8
        for H, D, W, L, SUM, K, T, M in fors_sets
    )
    print(f"Shipped FORS sets in hashsig_test.py ({len(fors_sets)} sets): max H_msg bytes = {max_shipped} (<= 128 B)")


if __name__ == "__main__":
    main()
