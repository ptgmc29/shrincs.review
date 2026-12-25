#!/usr/bin/env python3
"""Clean-room verification of O(2^100..2^105) ud_fidx/nth/TQUERY scans in puniv at GEN.

Verifies pinned commit 8d3798fe60f03e12ad71669e55e1e993d7737029, exact git blob SHAs,
Rocq definitions of ud_fidx, pxval, pends_prog, puniv, ptcr_hop, and slh_ptcr_gen,
and computes exact deterministic and expected operation counts via exact WOTS+TW DP.
"""

from __future__ import annotations

import argparse
import math
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"

EXPECTED_BLOBS = {
    "proof/internal/ssprove/slh/ud/puniverse.v": "65e630f4316933fbd72ae7ae0de8a4d8c2771fb6",
    "proof/internal/ssprove/slh/ud/wots_branch.v": "bfa3f51b378c61906c2608b2a2076c39e156f639",
    "proof/internal/ssprove/slh/wots/schedule.v": "a1b1a231d7b0aa6d9551ead87cf7eba04c22c611",
    "proof/internal/ssprove/slh/ud/pfresh.v": "0d0bd68a9474d44a18e972ae946f9be418d30a8c",
    "proof/internal/ssprove/slh/ud/ptcr.v": "4ed5b1cdbd321b7aaa2df5189102050f476aa581",
    "proof/internal/ssprove/slh/ud/pwit.v": "53654c8eed5227c728a072c9c9bb2a5aada01825",
}


def git_out(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def wots_tw_exact_dp() -> tuple[int, float, int, int, float]:
    """Exact DP over all 16^32 16-byte messages for WOTS+TW (32 msg + 3 checksum nibbles)."""
    dp: dict[tuple[int, int], int] = {(0, 0): 1}
    for _ in range(32):
        ndp: dict[tuple[int, int], int] = defaultdict(int)
        for (s, nz), cnt in dp.items():
            ndp[(s, nz)] += cnt
            for d in range(1, 16):
                ndp[(s + d, nz + 1)] += cnt
        dp = ndp

    total = 16 ** 32
    assert sum(dp.values()) == total

    min_pred = 10 ** 9
    min_tq = 10 ** 9
    max_tq = 0
    sum_pred = 0
    sum_tq = 0

    for (s, nz), cnt in dp.items():
        cs = 480 - s
        c0 = cs % 16
        c1 = (cs // 16) % 16
        c2 = (cs // 256) % 16
        tot_d = s + c0 + c1 + c2
        tot_nz = nz + (c0 > 0) + (c1 > 0) + (c2 > 0)
        pred_sum = tot_d - tot_nz
        tq_sum = 35 * 15 - tot_d + tot_nz
        if pred_sum < min_pred:
            min_pred = pred_sum
        if tq_sum < min_tq:
            min_tq = tq_sum
        if tq_sum > max_tq:
            max_tq = tq_sum
        sum_pred += pred_sum * cnt
        sum_tq += tq_sum * cnt

    return min_pred, sum_pred / total, min_tq, max_tq, sum_tq / total


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        default=os.environ.get("LIBSHRINCS_REPO", "/tmp/hunt/libshrincs-full"),
        help="Path to local SHRINCS/libshrincs checkout at pinned commit.",
    )
    args = parser.parse_args()
    repo = Path(args.repo)

    if not (repo / ".git").exists():
        print(f"ERROR: git repository not found at {repo}", file=sys.stderr)
        return 1

    head = git_out(repo, "rev-parse", "HEAD")
    assert head == EXPECTED_COMMIT, f"HEAD mismatch: {head} != {EXPECTED_COMMIT}"

    texts: dict[str, str] = {}
    for rel, expected_sha in EXPECTED_BLOBS.items():
        actual_sha = git_out(repo, "hash-object", rel)
        assert actual_sha == expected_sha, f"Blob mismatch for {rel}: {actual_sha} != {expected_sha}"
        texts[rel] = (repo / rel).read_text(encoding="utf-8")

    # 1. Verify ud_fidx, pxval, pends_prog, puniv in puniverse.v
    puniv = texts["proof/internal/ssprove/slh/ud/puniverse.v"]
    assert "Definition ud_fidx (ai : shrincs_slh_coord * nat) (n : nat) : nat :=\n  n * size ud_chains + index ai ud_chains." in puniv
    assert "Definition pxval (xs : seq (bytes 16)) a i d : bytes 16 :=\n  nth (zeros 16) xs (ud_fidx (a, i) d.-1)." in puniv
    assert "mapM (fun i => pchain_prog a i (ud_digit m i) (ud_secret keys0 a i)\n    (pxval xs a i (ud_digit m i))) (iota 0 slh_chain_count)." in puniv
    assert "Definition puniv (xs : seq (bytes 16)) (keys0 : shrincs_slh_secret_table) :=\n" in puniv or "_ ← pmsg_prog slh_wots_chain_class xs keys0 (pmsg0p keys0) slh_layer_count 0 ;;" in puniv

    # 2. Verify ptcr_hop wires puniv as ph_univ in wots_branch.v
    wb = texts["proof/internal/ssprove/slh/ud/wots_branch.v"]
    assert "ph_univ := fun xs keys0 => puniv xs keys0;" in wb

    # 3. Verify slh_ptcr_gen calls ph_univ hop xs keys0 after sampling pp (via tcr_eval_op), xs, keys0
    ptcr = texts["proof/internal/ssprove/slh/ud/ptcr.v"]
    pos_eval = ptcr.index("_ ← opr tcr_eval_op (ph_pin hop, [::]) (fun y => ret y) ;;")
    pos_xs = ptcr.index("xs ← sample_seq (dBytes 16) ud_fcap ;;", pos_eval)
    pos_keys = ptcr.index("keys0 ← slh_sample_keys slh_secret_schedule ;;", pos_xs)
    pos_univ = ptcr.index("_ ← ph_univ hop xs keys0 ;;", pos_keys)
    assert pos_eval < pos_xs < pos_keys < pos_univ

    # 4. Verify pcand in pwit.v also invokes ud_fidx on CHECK
    pwit = texts["proof/internal/ssprove/slh/ud/pwit.v"]
    assert "Some (ud_fidx (a, i) d.-1," in pwit

    # 5. Exact WOTS+TW hypertree counts
    W = sum(2 ** (9 * (5 - l)) for l in range(5))
    C = 35 * W
    assert W == 35_253_226_045_952
    assert C == 1_233_862_911_608_320

    min_pred, exp_pred, min_tq, max_tq, exp_tq = wots_tw_exact_dp()
    assert min_pred == 11
    assert min_tq == 77
    assert max_tq == 514

    size_steps = C * C
    index_comps = C * (C + 1) // 2
    nth_min = W * min_pred * C + C * (C - 1) // 2
    nth_exp = W * exp_pred * C + C * (C - 1) // 2
    tq_min = W * min_tq
    tq_exp = W * exp_tq
    tq_quad_min = tq_min * (tq_min - 1) // 2
    tq_quad_exp = tq_exp * (tq_exp - 1) / 2

    print(f"Verified pinned commit: {head}")
    print(f"Verified all {len(EXPECTED_BLOBS)} file blob SHAs.\n")
    print(f"slh_wots_count W = {W:,} (2^{math.log2(W):.4f})")
    print(f"size ud_chains C = {C:,} (2^{math.log2(C):.4f})")
    print(f"ud_fcap = 15 * C = {15 * C:,} (2^{math.log2(15 * C):.4f})\n")
    print("Per-GEN puniv scan counts (q_s = 0):")
    print(f"  - size ud_chains steps (C^2):         {size_steps:,} (2^{math.log2(size_steps):.4f})")
    print(f"  - index comparisons (C*(C+1)/2):      {index_comps:,} (2^{math.log2(index_comps):.4f})")
    print(f"  - WOTS+TW sum(d.-1):                  min = {min_pred}, expected = {exp_pred:.6f}")
    print(f"  - nth steps on xs (deterministic):    >= {nth_min:,} (2^{math.log2(nth_min):.4f})")
    print(f"  - nth steps on xs (expected):         ~ {nth_exp:.3e} (2^{math.log2(nth_exp):.4f})")
    print(f"  - WOTS+TW TQUERY calls/key:           min = {min_tq}, max = {max_tq}, expected = {exp_tq:.6f}")
    print(f"  - TQUERY total (deterministic min):   >= {tq_min:,} (2^{math.log2(tq_min):.4f}) -> T*(T-1)/2 = 2^{math.log2(tq_quad_min):.4f}")
    print(f"  - TQUERY total (expected):            ~ {tq_exp:.3e} (2^{math.log2(tq_exp):.4f}) -> T*(T-1)/2 = 2^{math.log2(tq_quad_exp):.4f}")
    print(f"  - pcand CHECK ud_fidx scan:           size = {C:,} (2^{math.log2(C):.4f}) + index <= {C:,}")
    print("\nALL ASSERTIONS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
