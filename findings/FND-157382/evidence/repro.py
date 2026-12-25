#!/usr/bin/env python3
"""Reproduce GEN-time query and state-operation counts for the four FXMSS leaf reductions.

Verifies the pinned Rocq definitions in libshrincs-full @ 8d3798fe and computes
exact query and quadratic game-state operation counts for a legal balanced
structure (tree_depth = 64, L = 2^64 leaves) at q_s = 0.
"""
import math
import os
import re
import subprocess
import sys

W = 16
L_CHAINS = 32
CONST_SUM = 240
GRIND_CAP = 2**16  # wots_c_counter_max = 65536
TREE_DEPTH = 64
LEAVES = 2**TREE_DEPTH  # 2^64


def chain_query_count(d: int) -> int:
    """Exact mirror of lib/chain/core.v:699 chain_query_count."""
    return (1 if d > 0 else 0) + ((W - 1) - d)


def total_query_count(ds: list[int]) -> int:
    """Exact mirror of lib/chain/core.v:700 total_query_count."""
    return sum(chain_query_count(d) for d in ds)


def preimage_query_count(ds: list[int]) -> int:
    """Exact mirror of lib/chain/core.v:895 preimage_query_count."""
    return sum(1 for d in ds if d > 0)


def tri(n: int) -> int:
    """Pairwise comparison/scan count sum_{k=0}^{n-1} k = n*(n-1)//2."""
    return n * (n - 1) // 2


def fmt_log2(x: int) -> str:
    return f"2^{math.log2(x):.2f}"


def check_pinned_source(repo_dir: str, rev: str = "8d3798fe") -> None:
    checks = [
        ("proof/internal/ssprove/fxmss/leaf/chain_tcr/reduction.v",
         r"Definition r_chain_tcr_budget := \(2 \^ 64 \* \(32 \* 16\)\)%N\."),
        ("proof/internal/ssprove/fxmss/leaf/chain_tcr/reduction.v",
         r"leaf ← leaf_grind_one sp a md ;;"),
        ("proof/internal/ssprove/fxmss/leaf/chain_tcr/reduction.v",
         r"'\(sg, ends\) ← r_chain_tcr_chains sp a \(fixed_digits leaf\) ;;"),
        ("proof/internal/ssprove/fxmss/leaf/chain_pre/reduction.v",
         r"Definition r_chain_pre_budget := \(2 \^ 64 \* 32\)%N\."),
        ("proof/internal/ssprove/fxmss/leaf/chain_pre/reduction.v",
         r"sg ← r_chain_pre_chains sp a \(fixed_digits leaf\) ;;"),
        ("proof/internal/ssprove/fxmss/leaf/grind/reduction.v",
         r"answer ← call \[ SQUERY \]"),
        ("proof/internal/ssprove/fxmss/leaf/grind/reduction.v",
         r"'\(sg, ends\) ← cp_chains W 0 \(r_grind_digits sp a answer\) ;;"),
        ("proof/internal/ssprove/fxmss/leaf/compress/reduction.v",
         r"root ← call \[ TQUERY \]"),
        ("proof/internal/ssprove/fxmss/leaf/prepare.v",
         r"hs ← grind_loop W md \(iota 0 \(wcp_c_max W\)\) ;;"),
        ("proof/internal/ssprove/fxmss/leaf/context.v",
         r"sd ← shrincs_fxmss_sample_digests shrincs_fxmss_sha256 \(shrincs_fxmss_schedule"),
        ("proof/internal/ssprove/lib/chain/core.v",
         r"Definition chain_query_count \(d : nat\) : nat := \(0 < d\) \+ \(w\.-1 - d\)\."),
        ("proof/games.v",
         r"#assert \(t \\notin tws\) ;;"),
        ("proof/games.v",
         r"#assert \(anchor t \\notin tws\) ;;"),
    ]
    for path, pattern in checks:
        text = subprocess.check_output(
            ["git", "-C", repo_dir, "show", f"{rev}:{path}"], text=True
        )
        assert re.search(pattern, text), f"Missing pattern {pattern!r} in {path}"
    print(f"Verified {len(checks)} pinned source invariants in {rev}.")


def main() -> None:
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        check_pinned_source(sys.argv[1])

    # 1. Partial-max boundary check (TASK-934711 / LEAD-auto-GRV-084233-2)
    partial_max_1 = [15] * 31 + [14]
    all_max_fallback = [15] * 32
    valid_min_pos = [15] * 16 + [0] * 16      # sum = 240, 16 positive digits
    valid_max_pos = [8] * 16 + [7] * 16       # sum = 240, 32 positive digits

    assert sum(valid_min_pos) == CONST_SUM and sum(valid_max_pos) == CONST_SUM
    assert total_query_count(partial_max_1) == 33 <= L_CHAINS * W
    assert preimage_query_count(partial_max_1) == 32 <= L_CHAINS
    assert total_query_count(all_max_fallback) == 32
    assert preimage_query_count(all_max_fallback) == 32
    assert total_query_count(valid_min_pos) == 256
    assert total_query_count(valid_max_pos) == 272
    assert preimage_query_count(valid_min_pos) == 16
    assert preimage_query_count(valid_max_pos) == 32

    print("Per-leaf query counts:")
    print(f"  partial-max (31x15, 1x14): TQUERY={total_query_count(partial_max_1)}, PQUERY={preimage_query_count(partial_max_1)}")
    print(f"  grind-fail  (32x15):       TQUERY={total_query_count(all_max_fallback)}, PQUERY={preimage_query_count(all_max_fallback)}")
    print(f"  valid const-sum (min pos): TQUERY={total_query_count(valid_min_pos)}, PQUERY={preimage_query_count(valid_min_pos)}")
    print(f"  valid const-sum (max pos): TQUERY={total_query_count(valid_max_pos)}, PQUERY={preimage_query_count(valid_max_pos)}")

    # 2. Exact GEN-time counts for balanced tree_depth = 64 (L = 2^64, q_s = 0)
    grind_evals = LEAVES * GRIND_CAP  # 2^80
    sd_fmap_cmps = tri(LEAVES)        # 2^127.00

    # fxmss_R_chain_tcr
    tcr_q_valid_min = LEAVES * 256    # 2^72
    tcr_q_valid_max = LEAVES * 272    # 272 * 2^64
    tcr_q_fail_all = LEAVES * 32      # 2^69
    tcr_ops_valid_min = tri(tcr_q_valid_min)
    tcr_ops_valid_max = tri(tcr_q_valid_max)
    tcr_ops_fail_all = tri(tcr_q_fail_all)
    tcr_evals = grind_evals + LEAVES + 1  # grind_loop + pk_tweak + known_message_pin

    # fxmss_R_chain_pre
    pre_q_min = LEAVES * 16           # 2^68
    pre_q_max = LEAVES * 32           # 2^69
    pre_ops_min = tri(pre_q_min)
    pre_ops_max = tri(pre_q_max)
    pre_evals = grind_evals + 1       # grind_loop + known_message_pin

    # fxmss_R_grind
    grind_squery = LEAVES             # 2^64
    grind_ops = tri(grind_squery)     # 2^127.00
    grind_cp_evals_min = LEAVES * 257 + 1  # 256 chain + 1 pk + 1 pin (valid leaf)
    grind_cp_evals_max = LEAVES * 273 + 1  # 272 chain + 1 pk + 1 pin (valid leaf)

    # fxmss_R_compress
    comp_tquery = LEAVES              # 2^64
    comp_ops = tri(comp_tquery)       # 2^127.00
    comp_evals_min = grind_evals + LEAVES * 256 + 1
    comp_evals_max = grind_evals + LEAVES * 272 + 1

    print(f"\nGEN-time costs at tree_depth={TREE_DEPTH} (L=2^{TREE_DEPTH}, q_s=0):")
    print(f"  shared R_known_message sd fmap insertions:  {sd_fmap_cmps} ({fmt_log2(sd_fmap_cmps)})")
    print(f"  fxmss_R_chain_tcr:")
    print(f"    EVAL calls (grind+pk+pin):                {tcr_evals} ({fmt_log2(tcr_evals)})")
    print(f"    TQUERY calls (all-valid min..max):        {tcr_q_valid_min} ({fmt_log2(tcr_q_valid_min)}) .. {tcr_q_valid_max} ({fmt_log2(tcr_q_valid_max)})")
    print(f"    SMTCR_game tws-scan ops (all-valid):      {tcr_ops_valid_min} ({fmt_log2(tcr_ops_valid_min)}) .. {tcr_ops_valid_max} ({fmt_log2(tcr_ops_valid_max)})")
    print(f"    SMTCR_game tws-scan ops (all-fail floor): {tcr_ops_fail_all} ({fmt_log2(tcr_ops_fail_all)})")
    print(f"  fxmss_R_chain_pre:")
    print(f"    EVAL calls (grind+pin):                   {pre_evals} ({fmt_log2(pre_evals)})")
    print(f"    PQUERY calls (min..max):                  {pre_q_min} ({fmt_log2(pre_q_min)}) .. {pre_q_max} ({fmt_log2(pre_q_max)})")
    print(f"    SMPRE_game tws-scan ops (min..max):       {pre_ops_min} ({fmt_log2(pre_ops_min)}) .. {pre_ops_max} ({fmt_log2(pre_ops_max)})")
    print(f"  fxmss_R_grind:")
    print(f"    SQUERY calls / internal Th evals:         {grind_squery} ({fmt_log2(grind_squery)}) / {grind_evals} ({fmt_log2(grind_evals)})")
    print(f"    STCRP_option_game tws-scan ops:           {grind_ops} ({fmt_log2(grind_ops)})")
    print(f"    EVAL calls (cp_chains+pk+pin, valid):     {grind_cp_evals_min} ({fmt_log2(grind_cp_evals_min)}) .. {grind_cp_evals_max} ({fmt_log2(grind_cp_evals_max)})")
    print(f"  fxmss_R_compress:")
    print(f"    TQUERY calls:                             {comp_tquery} ({fmt_log2(comp_tquery)})")
    print(f"    SMTCR_game tws-scan ops:                  {comp_ops} ({fmt_log2(comp_ops)})")
    print(f"    EVAL calls (grind+cp_chains+pin, valid):  {comp_evals_min} ({fmt_log2(comp_evals_min)}) .. {comp_evals_max} ({fmt_log2(comp_evals_max)})")


if __name__ == "__main__":
    main()
