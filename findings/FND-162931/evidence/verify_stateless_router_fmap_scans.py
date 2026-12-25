#!/usr/bin/env python3
"""Clean-room verification of sorted-fmap (getm) linear-scan complexity in
shrincs_R_stateless, shrincs_prf_stateful_signature, and shrincs_prf_stateful_keys
on SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029.

Mirrors the exact Rocq definitions:
  - shrincs_fxmss_node_at / shrincs_fxmss_node / shrincs_fxmss_sign (fxmss/scheme.v:120-175)
  - shrincs_fxmss_prf_queries (fxmss/prf/schedule.v:90-91)
  - shrincs_prf_stateful_keys / shrincs_prf_lookup (shrincs/prf/substitution.v:103-108)
  - shrincs_stateless_gen_body / shrincs_stateless_sign_body (shrincs/router/stateless.v:32-68)
  - shrincs_prf_sign_body / shrincs_prf_stateful_signature (shrincs/prf/experiment.v:85-116, model.v:115-120)
"""

import math
import random

WOTS_C_CHAIN_COUNT = 32
FXMSS_HEIGHT = 255


class LinearFmap:
    """Faithful model of MathComp finmap sorted association-list lookup (getm).

    Keys are stored in a singly-linked list sorted by total order. Looking up a
    key at 0-based position p traverses p + 1 cons cells (comparisons) before
    matching, regardless of strict (CBV) or lazy (CBN) evaluation.
    """

    def __init__(self, keys):
        self._sorted_keys = sorted(keys)
        self._pos = {k: idx for idx, k in enumerate(self._sorted_keys)}
        self.lookups = 0
        self.comparisons = 0

    def getm(self, key):
        self.lookups += 1
        idx = self._pos.get(key)
        if idx is None:
            self.comparisons += len(self._sorted_keys)
            return None
        self.comparisons += idx + 1
        return key


def fxmss_schedule_balanced(d):
    """shrincs_fxmss_schedule (true, d) for 1 <= d <= 64."""
    h = FXMSS_HEIGHT - d
    return [(h, i) for i in range(1 << d)]


def fxmss_prf_queries(coords):
    """shrincs_fxmss_prf_queries: allpairs (coord, chain_index)."""
    return [(a, j) for a in coords for j in range(WOTS_C_CHAIN_COUNT)]


def shrincs_prf_stateful_keys(tab, a):
    """shrincs/prf/substitution.v:106-108."""
    return [tab.getm((a, j)) for j in range(WOTS_C_CHAIN_COUNT)]


def shrincs_fxmss_node(tab, node_index, node_height, d):
    """Exact balanced-tree traversal of shrincs_fxmss_node_at (fxmss/scheme.v:120-154)."""
    leaves_visited = 0

    def go(fuel, idx, h):
        nonlocal leaves_visited
        assert fuel > 0
        node_depth = FXMSS_HEIGHT - h
        if node_depth == d:
            leaves_visited += 1
            shrincs_prf_stateful_keys(tab, (h, idx))
            return
        assert node_depth < d and h > 0
        go(fuel - 1, 2 * idx, h - 1)
        go(fuel - 1, 2 * idx + 1, h - 1)

    go(node_height + 1, node_index, node_height)
    return leaves_visited


def shrincs_fxmss_sign_balanced(tab, leaf_index, d):
    """Exact balanced-tree traversal of shrincs_fxmss_sign (fxmss/scheme.v:156-175)
    when grinding succeeds (returns Some sig).
    """
    leaf_height = FXMSS_HEIGHT - d
    # 1. Signing leaf: shrincs_fxmss_leaf_sign ... (keys (leaf_height, leaf_index))
    leaves_visited = 1
    shrincs_prf_stateful_keys(tab, (leaf_height, leaf_index))
    # 2. Authentication path siblings for j in range(0, d)
    for j in range(d):
        sibling_index = (leaf_index >> j) ^ 1
        sibling_height = leaf_height + j
        leaves_visited += shrincs_fxmss_node(tab, sibling_index, sibling_height, d)
    return leaves_visited


def verify_small_depths():
    print("=== 1. Exact small-d simulations (balanced d = 1..5) ===")
    rng = random.Random(20261221)
    for d in range(1, 6):
        coords = fxmss_schedule_balanced(d)
        queries = fxmss_prf_queries(coords)
        L = 1 << d
        N = WOTS_C_CHAIN_COUNT * L
        expected_cmps = N * (N + 1) // 2

        # GEN: shrincs_stateless_gen_body calls shrincs_fxmss_node at (0, 255)
        tab_gen = LinearFmap(queries)
        gen_leaves = shrincs_fxmss_node(tab_gen, 0, FXMSS_HEIGHT, d)
        assert gen_leaves == L, (gen_leaves, L)
        assert tab_gen.lookups == N, (tab_gen.lookups, N)
        assert tab_gen.comparisons == expected_cmps, (tab_gen.comparisons, expected_cmps)

        # SIGN: verify EVERY leaf index 0 <= q < 2^d
        for q in range(L):
            tab_sign = LinearFmap(queries)
            sign_leaves = shrincs_fxmss_sign_balanced(tab_sign, q, d)
            assert sign_leaves == L, (d, q, sign_leaves, L)
            assert tab_sign.lookups == N, (d, q, tab_sign.lookups, N)
            assert tab_sign.comparisons == expected_cmps, (
                d, q, tab_sign.comparisons, expected_cmps
            )

        # Verify order-independence under arbitrary key sort permutation
        perm = list(queries)
        rng.shuffle(perm)
        pos_map = {k: idx for idx, k in enumerate(perm)}
        perm_cmps = sum(pos_map[k] + 1 for k in queries)
        assert perm_cmps == expected_cmps

        print(
            f"  d={d}: L={L:2d} leaves, N={N:4d} keys | "
            f"GEN cmps={tab_gen.comparisons:7d}, "
            f"all {L} SIGN leaf indices cmps={expected_cmps:7d} (exact match, order-invariant)"
        )


def verify_r4_parameters():
    print("\n=== 2. Exact R4 balanced d=64 and combined-PRF counts ===")
    d = 64
    L_sf = 1 << d
    N_sf = WOTS_C_CHAIN_COUNT * L_sf  # 2^69
    assert N_sf == (1 << 69)

    # Exact stateless schedule counts (shrincs/prf/model.v:87-89, theorem.v:207-209)
    slh_wots_count = sum(1 << ((4 - l) * 9 + 9) for l in range(5))
    assert slh_wots_count == (1 << 45) + (1 << 36) + (1 << 27) + (1 << 18) + (1 << 9)
    slh_fors_secret_count = (1 << 45) * 10 * (1 << 13)
    N_sl = slh_wots_count * 35 + slh_fors_secret_count
    N_full = N_sf + N_sl

    cmps_per_pass_sf = N_sf * (N_sf + 1) // 2
    assert cmps_per_pass_sf == (1 << 137) + (1 << 68)

    # Full-SHRINCS reduction summand inventory (proof/theorem.v:206-258)
    n_prf = 2            # shrincs_R_prf, shrincs_R_prf_msg
    n_sf_routed = 20     # 1 grind + 14 ud + 1 chain_tcr + 1 chain_pre + 1 compress + 1 tree + 1 paired
    n_sl_direct = 23     # 1 itsr + 15 sl_ud + 1 ud_final + 1 chain_tcr + 1 chain_pre + 4 R_slh_tcr
    n_sl_openpre = 2     # shrincs_R_fors_open_tcr, shrincs_R_fors_dspr (via slh_routed_router)
    n_sl_total = n_sl_direct + n_sl_openpre
    n_total = n_prf + n_sf_routed + n_sl_total
    assert n_sl_total == 25
    assert n_total == 47
    n_affected = n_sl_total + n_prf
    assert n_affected == 27

    print(f"  L_sf (balanced d=64)    = 2^64 = {L_sf:,}")
    print(f"  N_sf (stateful keys)    = 2^69 = {N_sf:,}")
    print(f"  slh_wots_count          = {slh_wots_count:,}")
    print(f"  slh_fors_secret_count   = {slh_fors_secret_count:,}")
    print(f"  N_sl (stateless keys)   = {N_sl:,} (~2^{math.log2(N_sl):.4f})")
    print(f"  N_full (N_sf + N_sl)    = {N_full:,} (~2^{math.log2(N_full):.4f})")
    print(f"  Per-pass getm cmps (sf) = 2^137 + 2^68 = {cmps_per_pass_sf:,} (2^{math.log2(cmps_per_pass_sf):.6f})")
    print(f"  Ratio vs 2^128 key rec. = {cmps_per_pass_sf / (1 << 128):.2f}x")
    print(f"  Headline reduction sum  = {n_total} total ({n_sl_total} via shrincs_R_stateless + {n_prf} PRF = {n_affected} affected)")

    print("\n=== 3. Cumulative getm scans in shrincs_R_stateless (GEN + q_sf stateful SIGNs) ===")
    for label, q_sf in [("q_sf = 0 (GEN only)", 0), ("q_sf = 1", 1), ("q_sf = 2^40", 1 << 40), ("q_sf = 2^64", 1 << 64)]:
        total = (1 + q_sf) * cmps_per_pass_sf
        bits = math.log2(total)
        ratio = total / (1 << 128)
        print(f"  {label:22s}: total = {total:.4e} (2^{bits:.2f}), ratio vs 2^128 = {ratio:.2e}x")

    # Contrast: unbalanced d=255
    L_unb = 256
    N_unb = WOTS_C_CHAIN_COUNT * L_unb
    cmps_unb = N_unb * (N_unb + 1) // 2
    print(f"\n=== 4. Contrast: unbalanced d=255 ===")
    print(f"  L_unb={L_unb}, N_unb={N_unb:,}, per-pass getm cmps={cmps_unb:,} (2^{math.log2(cmps_unb):.2f})")

    # Exact WOTS+C grinding success probability (DP over 32 nibbles summing to 240)
    dp = [1] + [0] * 480
    for _ in range(32):
        ndp = [0] * 481
        for s, cnt in enumerate(dp):
            if cnt:
                for dig in range(16):
                    ndp[s + dig] += cnt
        dp = ndp
    p_hit = dp[240] / (16 ** 32)
    log2_p_fail = (1 << 16) * math.log2(1.0 - p_hit)
    print(f"\n=== 5. WOTS+C grinding success probability (per stateful SIGN) ===")
    print(f"  P(sum=240 in 1 try)     = {p_hit:.8f} (1 in {1.0/p_hit:.2f})")
    print(f"  log2 P(fail in 2^16)    = {log2_p_fail:.2f} bits (i.e. ~2^{log2_p_fail:.2f})")
    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    verify_small_depths()
    verify_r4_parameters()
