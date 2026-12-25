#!/usr/bin/env python3
"""Clean-room verification of quadratic list-indexing costs in libshrincs-full
fxmss_R_ud and shrincs_R_sf_ud at GEN (q_s = q_h = 0) on balanced depth-64 keys.

Verifies against pinned commit 8d3798fe60f03e12ad71669e55e1e993d7737029:
  - Component 1: C_leaf_batch_ud (leaf_batch_gen) -> fixed_complete -> rud_sig /
    ends_from_sig -> fixed_F -> nth over fixed_rows leaves (length R = 32 * L).
  - Component 2: leaf_ctx_ud_gen -> query_list -> C_leaf_batch_ud (leaf_batch_sign)
    -> nth None cache i (length L = 2^64).
  - Exact integer DP over WOTS+C constant-sum-240 digit vectors, the {7,8}
    zero-UQUERY witness separating reduction-internal cost from proof/games.v
    (FND-157581), unhoisted CBV fixed_rows cons-cell counts, and small-L
    executable simulations comparing monolithic vs per-leaf completion.
"""

from __future__ import annotations

import math

W = 16
LEGS = W - 2  # 14 legs: s in 0..13
CHAINS = 32
CONST_SUM = 240
L_D64 = 1 << 64
R_D64 = CHAINS * L_D64  # 2^69


def rud_sig_steps(s: int, d: int) -> int:
    """Exact chainc step count in lib/chain/ud.v rud_sig for leg s, digit d."""
    if s + 2 <= d:
        return d - (s + 1)
    start = min(s, max(0, d - 1))
    return d - start


def ends_from_sig_steps(d: int) -> int:
    """Exact chainc step count in lib/chain/core.v ends_from_sig for digit d."""
    return (W - 1) - d


def fixed_f_calls(s: int, d: int) -> int:
    """Total fixed_F evaluations per row (rud_sig + ends_from_sig)."""
    return rud_sig_steps(s, d) + ends_from_sig_steps(d)


def log2_exact(n: int) -> float:
    return math.log2(n) if n > 0 else float("-inf")


def simulate_monolithic_and_per_leaf(leaves_digits: list[list[int] | None], s: int) -> dict[str, int]:
    """Executable clean-room simulation of fixed_complete and leaf_batch_sign."""
    L = len(leaves_digits)
    # Monolithic fixed_rows construction cost (CBV cons allocations)
    def eval_fixed_rows_cons() -> tuple[list[tuple[int, int, int]], int]:
        rows = []
        cons = L  # outer map
        for li, ds in enumerate(leaves_digits):
            if ds is None:
                # fixed_digits called twice (for size and for zip): 2 * 32 nseq cons
                digits = [15] * CHAINS
                cons += 2 * CHAINS
            else:
                digits = ds
            # iota(32) + zip(32) + inner map(32) + flatten/cat(32)
            cons += 4 * CHAINS
            for j, d in enumerate(digits):
                rows.append((li, j, d))
        return rows, cons

    # Flatten digits
    flat_digits = []
    for ds in leaves_digits:
        flat_digits.extend([15] * CHAINS if ds is None else ds)

    nth_tail_steps = 0
    nth_match_evals = 0
    fixed_rows_cons_total = 0
    uquery_count = 0

    for i, d in enumerate(flat_digits):
        if s + 2 <= d:
            uquery_count += 1
        steps = fixed_f_calls(s, d)
        for _ in range(steps):
            rows, cons = eval_fixed_rows_cons()
            assert len(rows) == CHAINS * L
            fixed_rows_cons_total += cons
            nth_tail_steps += i
            nth_match_evals += i + 1

    # Component 2: query_list over L slots calling leaf_batch_sign -> nth None cache i
    cache_nth_tail = sum(range(L))
    cache_nth_match = sum(i + 1 for i in range(L))

    # Per-leaf decomposition (fixed_completion_batch: fixed_complete ud s [:: leaf])
    per_leaf_nth_tail = 0
    per_leaf_cons = 0
    for ds in leaves_digits:
        digits = [15] * CHAINS if ds is None else ds
        cons_one = 1 + 4 * CHAINS + (2 * CHAINS if ds is None else 0)
        for j, d in enumerate(digits):
            steps = fixed_f_calls(s, d)
            per_leaf_nth_tail += steps * j
            per_leaf_cons += steps * cons_one

    return {
        "L": L,
        "R": CHAINS * L,
        "uquery_count": uquery_count,
        "nth_tail_steps": nth_tail_steps,
        "nth_match_evals": nth_match_evals,
        "fixed_rows_cons_total": fixed_rows_cons_total,
        "cache_nth_tail": cache_nth_tail,
        "cache_nth_match": cache_nth_match,
        "per_leaf_nth_tail": per_leaf_nth_tail,
        "per_leaf_cons": per_leaf_cons,
    }


def dp_valid_const_sum_bounds(s_list: list[int]) -> tuple[int, int]:
    """Exact DP min/max total fixed_F calls per leaf over sum_{j=0}^{31} d_j = 240, d_j in 0..15."""
    weights = [sum(fixed_f_calls(s, d) for s in s_list) for d in range(W)]
    INF = 10**18
    dp_min = [INF] * (CONST_SUM + 1)
    dp_max = [-1] * (CONST_SUM + 1)
    dp_min[0] = 0
    dp_max[0] = 0
    for _ in range(CHAINS):
        nxt_min = [INF] * (CONST_SUM + 1)
        nxt_max = [-1] * (CONST_SUM + 1)
        for tot in range(CONST_SUM + 1):
            if dp_min[tot] < INF:
                for d in range(W):
                    nt = tot + d
                    if nt <= CONST_SUM:
                        v = dp_min[tot] + weights[d]
                        if v < nxt_min[nt]:
                            nxt_min[nt] = v
            if dp_max[tot] >= 0:
                for d in range(W):
                    nt = tot + d
                    if nt <= CONST_SUM:
                        v = dp_max[tot] + weights[d]
                        if v > nxt_max[nt]:
                            nxt_max[nt] = v
        dp_min, dp_max = nxt_min, nxt_max
    return dp_min[CONST_SUM], dp_max[CONST_SUM]


def main() -> None:
    print("=== 1. Per-row fixed_F call count table c(s, d) ===")
    for s in range(LEGS):
        vals = [fixed_f_calls(s, d) for d in range(W)]
        assert min(vals) == 14 - s, (s, vals)
        assert vals[15] == 14 - s
    print(f"Verified pointwise min_d c(s, d) = 14 - s for all 14 legs (sum = {sum(14 - s for s in range(LEGS))}/row = {CHAINS * sum(14 - s for s in range(LEGS))}/leaf).")

    sum_i_R = R_D64 * (R_D64 - 1) // 2       # 2^68 * (2^69 - 1) = 2^137 - 2^68
    sum_ip1_R = R_D64 * (R_D64 + 1) // 2     # 2^68 * (2^69 + 1) = 2^137 + 2^68
    assert sum_i_R == (1 << 137) - (1 << 68)
    assert sum_ip1_R == (1 << 137) + (1 << 68)

    print("\n=== 2. Universal lower bounds at d = 64 (L = 2^64, R = 2^69, q_s = q_h = 0) ===")
    total_tail_14 = 0
    total_match_14 = 0
    for s in range(LEGS):
        c_min = 14 - s
        tail = c_min * sum_i_R
        match = c_min * sum_ip1_R
        total_tail_14 += tail
        total_match_14 += match
        if s in (0, 6, 7, 13):
            print(
                f"  leg s={s:2d}: c_min={c_min:2d}/row | "
                f"nth tail-steps = {tail} (2^{log2_exact(tail):.6f}, {tail / (1 << 128):.1f}x 2^128) | "
                f"nth match-evals = {match} (2^{log2_exact(match):.6f})"
            )
    assert total_tail_14 == 105 * sum_i_R
    assert total_tail_14 == 18_293_580_045_669_651_795_760_028_365_488_027_001_159_680
    print(
        f"  14-leg universal total: tail-steps = {total_tail_14} "
        f"(2^{log2_exact(total_tail_14):.6f}, {total_tail_14 / (1 << 128):.1f}x 2^128)"
    )

    print("\n=== 3. Exact DP bounds on valid constant-sum-240 leaves (all leaves pass grinding) ===")
    for s in (0, 6, 7, 13):
        mn, mx = dp_valid_const_sum_bounds([s])
        # Uniform-leaf lower bound across all L=2^64 leaves: each leaf l has row-index sum 32*(32*l) + O(1) ->
        # exact lower bound is (mn / 32) * (R*(R-1)/2) up to O(L) intra-leaf ordering (checked exactly below)
        # More conservatively: min over all intra-leaf digit permutations assigns largest c(s,d) to smallest j in 0..31:
        tail_approx = (mn * sum_i_R) // CHAINS
        print(f"  leg s={s:2d}: valid sum-240 calls/leaf in [{mn}, {mx}] ({mn/CHAINS:.3f}..{mx/CHAINS:.3f}/row) -> ~2^{log2_exact(tail_approx):.6f} nth steps")

    mn14, mx14 = dp_valid_const_sum_bounds(list(range(LEGS)))
    indep_mn14 = sum(dp_valid_const_sum_bounds([s])[0] for s in range(LEGS))
    assert (mn14, mx14) == (4384, 5148), (mn14, mx14)
    assert indep_mn14 == 4304, indep_mn14
    # Exact intra-leaf minimum for a leaf with total calls C_leaf >= 4384:
    # row index is 32*l + j >= 32*l, so sum_{l=0}^{L-1} C_leaf * 32 * l = C_leaf * 32 * L*(L-1)/2
    exact_valid_min_14 = mn14 * CHAINS * (L_D64 * (L_D64 - 1) // 2)
    exact_valid_indep_min_14 = indep_mn14 * CHAINS * (L_D64 * (L_D64 - 1) // 2)
    exact_valid_max_14 = mx14 * CHAINS * (L_D64 * (L_D64 - 1) // 2) + mx14 * 31 * L_D64
    print(
        f"  14-leg valid sum-240 calls/leaf (same leaf across 14 legs): [{mn14}, {mx14}] ({mn14/CHAINS:.3f}..{mx14/CHAINS:.3f}/row); "
        f"indep-per-leg sum of minima = {indep_mn14} ({indep_mn14/CHAINS:.3f}/row)"
    )
    print(
        f"  14-leg valid sum-240 nth tail-steps: same-leaf in [2^{log2_exact(exact_valid_min_14):.6f}, 2^{log2_exact(exact_valid_max_14):.6f}] "
        f"(indep-per-leg floor 2^{log2_exact(exact_valid_indep_min_14):.6f})"
    )

    print("\n=== 4. Zero-UQUERY {7, 8} valid-leaf witness (separating from proof/games.v FND-157581) ===")
    d78 = [7] * 16 + [8] * 16
    assert len(d78) == CHAINS and sum(d78) == CONST_SUM
    uqueries_7_13 = sum(1 for s in range(7, LEGS) for d in d78 if s + 2 <= d)
    assert uqueries_7_13 == 0
    calls_7_13_per_leaf = [sum(fixed_f_calls(s, d) for d in d78) for s in range(7, LEGS)]
    assert all(c == 272 for c in calls_7_13_per_leaf), calls_7_13_per_leaf
    # Exact nth tail-step count on one leg s in 7..13 when all L leaves have digits [7]*16 + [8]*16:
    # For leaf l: sum_{j=0}^{15} 9*(32*l + j) + sum_{j=16}^{31} 8*(32*l + j)
    #           = 272*32*l + 9*120 + 8*376 = 8704*l + 4088
    per_leg_78 = 8704 * (L_D64 * (L_D64 - 1) // 2) + 4088 * L_D64
    seven_legs_78 = 7 * per_leg_78
    print(
        f"  Digits [7]*16 + [8]*16 (sum=240): SMUD_game.UQUERY count on legs s=7..13 = {uqueries_7_13} (ZERO game-side steps!), "
        f"yet fixed_F calls/leaf = 272 (8.5/row) -> {per_leg_78} (2^{log2_exact(per_leg_78):.6f})/leg, "
        f"{seven_legs_78} (2^{log2_exact(seven_legs_78):.6f}) across s=7..13."
    )

    print("\n=== 5. Unhoisted CBV fixed_rows leaves cons-cell allocations (14 legs, d = 64) ===")
    cons_per_call_valid = 129 * L_D64   # L + 4*32*L
    cons_per_call_failed = 193 * L_D64  # L + 4*32*L + 2*32*L (two nseq 32 15 calls in fixed_digits)
    calls_14_univ = 105 * R_D64
    calls_14_valid_min = mn14 * L_D64
    calls_14_valid_max = mx14 * L_D64
    cons_univ_lb = calls_14_univ * cons_per_call_valid
    cons_valid_min = calls_14_valid_min * cons_per_call_valid
    cons_valid_max = calls_14_valid_max * cons_per_call_valid
    cons_all_failed = calls_14_univ * cons_per_call_failed
    assert cons_univ_lb == 433_440 * (1 << 128)
    assert cons_valid_min == 565_536 * (1 << 128)
    assert cons_valid_max == 664_092 * (1 << 128)
    assert cons_all_failed == 648_480 * (1 << 128)
    print(f"  Universal lower bound : {cons_univ_lb} = 433,440 * 2^128 (2^{log2_exact(cons_univ_lb):.6f})")
    print(f"  All-valid regime      : [565,536, 664,092] * 2^128 (2^{log2_exact(cons_valid_min):.6f} .. 2^{log2_exact(cons_valid_max):.6f})")
    print(f"  All-failed regime     : {cons_all_failed} = 648,480 * 2^128 (2^{log2_exact(cons_all_failed):.6f})")

    print("\n=== 6. Component 2: leaf_ctx_ud_gen -> query_list -> leaf_batch_sign (nth None cache i) ===")
    comp2_per_leg = L_D64 * (L_D64 - 1) // 2
    comp2_14_legs = LEGS * comp2_per_leg
    assert comp2_per_leg == (1 << 127) - (1 << 63)
    assert comp2_14_legs == 7 * ((1 << 128) - (1 << 64))
    print(f"  Per leg   : {comp2_per_leg} = 2^127 - 2^63 (2^{log2_exact(comp2_per_leg):.6f})")
    print(f"  14 legs   : {comp2_14_legs} = 7*(2^128 - 2^64) (2^{log2_exact(comp2_14_legs):.6f}, {comp2_14_legs / (1 << 128):.6f}x 2^128)")

    print("\n=== 7. Small-L executable clean-room simulations (monolithic vs per-leaf) ===")
    for L in (1, 2, 4, 8):
        # All-failed witness (None) at s=0 and s=13
        sim0 = simulate_monolithic_and_per_leaf([None] * L, 0)
        R = CHAINS * L
        assert sim0["nth_tail_steps"] == 14 * R * (R - 1) // 2
        assert sim0["nth_match_evals"] == 14 * R * (R + 1) // 2
        assert sim0["fixed_rows_cons_total"] == (14 * R) * (193 * L)
        assert sim0["cache_nth_tail"] == L * (L - 1) // 2
        assert sim0["per_leaf_nth_tail"] == L * 14 * CHAINS * (CHAINS - 1) // 2

        # Zero-UQUERY {7,8} witness at s=13
        sim78 = simulate_monolithic_and_per_leaf([d78] * L, 13)
        assert sim78["uquery_count"] == 0
        assert sim78["nth_tail_steps"] == 8704 * (L * (L - 1) // 2) + 4088 * L
        assert sim78["fixed_rows_cons_total"] == (272 * L) * (129 * L)
        print(
            f"  L={L}: s=0 fail mono_nth={sim0['nth_tail_steps']} vs per_leaf_nth={sim0['per_leaf_nth_tail']} "
            f"(ratio={sim0['nth_tail_steps']/sim0['per_leaf_nth_tail']:.2f}x) | "
            f"s=13 {{7,8}} uquery={sim78['uquery_count']} mono_nth={sim78['nth_tail_steps']} "
            f"cache_nth={sim78['cache_nth_tail']}"
        )

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
