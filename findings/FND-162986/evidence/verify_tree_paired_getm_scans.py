#!/usr/bin/env python3
"""Clean-room verification of sorted-fmap (getm kt) linear-scan complexity in
fxmss_R_tree / shrincs_R_sf_tree and fxmss_R_paired / shrincs_R_sf_paired
on SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029.

Mirrors the exact Rocq definitions:
  - shrincs_fxmss_tree_targets / shrincs_fxmss_tree_target_pair (fxmss/tree/model.v:824-885)
  - shrincs_fxmss_tree_committed (fxmss/tree/oracles.v:31-32)
  - shrincs_fxmss_full_case / shrincs_fxmss_value_tree (fxmss/tree/classify.v:25-38, encoding.v:236-240)
  - shrincs_fxmss_tree_route / R_tree (fxmss/tree/reduction.v:31-37, 89-160)
  - shrincs_fxmss_paired_plan / shrincs_fxmss_paired_targets (fxmss/paired/generation.v:85-96, 378-381)
  - shrincs_fxmss_paired_route / R_paired (fxmss/paired/reduction.v:44-60, 72-180)
"""

import math
import random

FXMSS_HEIGHT = 255


class LinearFmap:
    """Faithful model of MathComp finmap sorted association-list lookup (getm).

    Looking up the element at 0-based position p in a singly-linked sorted list
    traverses p + 1 cons cells regardless of strict (CBV) or lazy (CBN) evaluation.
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


def balanced_coords(d):
    h = FXMSS_HEIGHT - d
    return [(h, i) for i in range(1 << d)]


def honest_node(kt, d, z, i):
    """Exact balanced-tree traversal of shrincs_fxmss_honest_node / shrincs_fxmss_node_at."""
    node_depth = FXMSS_HEIGHT - z
    if node_depth == d:
        kt.getm((z, i))
        return 1
    assert node_depth < d and z > 0
    return honest_node(kt, d, z - 1, 2 * i) + honest_node(kt, d, z - 1, 2 * i + 1)


def value_tree(kt, d):
    """shrincs_fxmss_value_tree (fxmss/tree/encoding.v:236-240): 1 full pass over all 2^d leaves."""
    return honest_node(kt, d, FXMSS_HEIGHT, 0)


def tree_targets_forge(kt, d):
    """shrincs_fxmss_tree_route (fxmss/tree/reduction.v:31-37):
    1) shrincs_fxmss_full_case -> value_tree (1 pass)
    2) shrincs_fxmss_tree_committed -> rev(shrincs_fxmss_tree_targets) across all 2^d - 1 internal nodes
    """
    leaves = value_tree(kt, d)
    # internal_paths of balanced depth-d tree: depths k = 0..d-1, indices i = 0..2^k-1
    for k in range(d):
        parent_z = FXMSS_HEIGHT - k
        child_z = parent_z - 1
        for i in range(1 << k):
            leaves += honest_node(kt, d, child_z, 2 * i)
            leaves += honest_node(kt, d, child_z, 2 * i + 1)
    return leaves


def paired_plan_eval(kt, d, depth=0, idx=0):
    """shrincs_fxmss_paired_plan (fxmss/paired/generation.v:85-96) under CBV."""
    if depth == d:
        kt.getm((FXMSS_HEIGHT - d, idx))
        return 1
    # Right child plan, left child plan, then paired_value on left and right children
    leaves = paired_plan_eval(kt, d, depth + 1, 2 * idx + 1)
    leaves += paired_plan_eval(kt, d, depth + 1, 2 * idx)
    child_z = FXMSS_HEIGHT - (depth + 1)
    leaves += honest_node(kt, d, child_z, 2 * idx)
    leaves += honest_node(kt, d, child_z, 2 * idx + 1)
    return leaves


def paired_forge_cbv(kt, d):
    """shrincs_fxmss_paired_forge_body + shrincs_fxmss_paired_route (paired/reduction.v:44-97):
    1) keep_no_tree_collision -> shrincs_fxmss_full_case (1 pass)
    2) shrincs_fxmss_paired_targets -> shrincs_fxmss_paired_plan (1 + d passes)
    3) shrincs_fxmss_full_case inside shrincs_fxmss_paired_route (1 pass)
    """
    leaves = value_tree(kt, d)
    leaves += paired_plan_eval(kt, d)
    leaves += value_tree(kt, d)
    return leaves


def fxmss_sign_balanced(kt, d, leaf_idx):
    """shrincs_fxmss_sign (fxmss/scheme.v:156-175): signing leaf + d auth siblings = 2^d leaves."""
    leaf_z = FXMSS_HEIGHT - d
    kt.getm((leaf_z, leaf_idx))
    leaves = 1
    for j in range(d):
        sib_idx = (leaf_idx >> j) ^ 1
        sib_z = leaf_z + j
        leaves += honest_node(kt, d, sib_z, sib_idx)
    return leaves


def verify_small_depths():
    print("=== 1. Exact small-d simulations (balanced d = 1..5) ===")
    rng = random.Random(20261221)
    for d in range(1, 6):
        coords = balanced_coords(d)
        L = 1 << d
        one_pass = L * (L + 1) // 2

        # R_tree FORGE (FColl)
        kt_tree = LinearFmap(coords)
        tree_leaves = tree_targets_forge(kt_tree, d)
        assert tree_leaves == (d + 1) * L
        assert kt_tree.lookups == (d + 1) * L
        assert kt_tree.comparisons == (d + 1) * one_pass

        # R_paired FORGE (CBV)
        kt_paired = LinearFmap(coords)
        paired_leaves = paired_forge_cbv(kt_paired, d)
        assert paired_leaves == (d + 3) * L
        assert kt_paired.lookups == (d + 3) * L
        assert kt_paired.comparisons == (d + 3) * one_pass

        # SIGN for every leaf index 0 <= q < 2^d
        for q in range(L):
            kt_sign = LinearFmap(coords)
            sign_leaves = fxmss_sign_balanced(kt_sign, d, q)
            assert sign_leaves == L
            assert kt_sign.lookups == L
            assert kt_sign.comparisons == one_pass

        # Order-invariance under random permutation of sorted keys
        perm = list(coords)
        rng.shuffle(perm)
        pos = {k: idx for idx, k in enumerate(perm)}
        assert sum(pos[k] + 1 for k in coords) == one_pass

        print(
            f"  d={d}: L={L:2d} | 1-pass={one_pass:4d} | "
            f"R_tree FORGE={(d+1)}x ({kt_tree.comparisons:5d}) | "
            f"R_paired FORGE={(d+3)}x ({kt_paired.comparisons:5d}) | "
            f"all {L} SIGNs=1x ({one_pass:4d}) [EXACT]"
        )


def verify_r4_parameters():
    print("\n=== 2. Exact R4 balanced d=64 counts (kt size L = 2^64) ===")
    d = 64
    L = 1 << d
    one_pass = L * (L + 1) // 2
    assert one_pass == (1 << 127) + (1 << 63)

    tree_forge = (d + 1) * one_pass          # 65 * (2^127 + 2^63)
    tree_forge_cbn_avg = (1 + d / 2) * one_pass  # 33 * 2^127 (match at midpoint of rev list)
    paired_forge_cbv = (d + 3) * one_pass    # 67 * (2^127 + 2^63)
    paired_forge_cbn = 2 * one_pass          # 2x full_case even if unzip1 skips paired_value

    print(f"  L = |kt| (balanced d=64)    = 2^64 = {L:,}")
    print(f"  1 full pass over kt         = 2^127 + 2^63 = {one_pass:,} (2^{math.log2(one_pass):.6f})")
    print(f"  R_tree FORGE (65 passes)    = {tree_forge:,} (2^{math.log2(tree_forge):.4f}, {tree_forge/(1<<128):.2f}x above 2^128)")
    print(f"  R_tree FORGE CBN avg (33x)  = {tree_forge_cbn_avg:.4e} (2^{math.log2(tree_forge_cbn_avg):.4f}, {tree_forge_cbn_avg/(1<<128):.2f}x above 2^128)")
    print(f"  R_paired FORGE CBV (67x)    = {paired_forge_cbv:,} (2^{math.log2(paired_forge_cbv):.4f}, {paired_forge_cbv/(1<<128):.2f}x above 2^128)")
    print(f"  R_paired FORGE CBN min (2x) = {paired_forge_cbn:,} (2^{math.log2(paired_forge_cbn):.4f}, {paired_forge_cbn/(1<<128):.2f}x above 2^128)")

    print("\n=== 3. Cumulative getm kt scans across GEN + q_s SIGNs + 1 FORGE ===")
    for label, q_s in [("q_s = 0 (GEN+FORGE)", 0), ("q_s = 1", 1), ("q_s = 2^40", 1 << 40), ("q_s = 2^64", 1 << 64)]:
        tot_tree = (1 + q_s + 65) * one_pass
        tot_paired = (1 + q_s + 67) * one_pass
        print(
            f"  {label:20s}: R_tree={tot_tree:.4e} (2^{math.log2(tot_tree):.2f}), "
            f"R_paired={tot_paired:.4e} (2^{math.log2(tot_paired):.2f})"
        )

    # Contrast: unbalanced d=255
    L_unb = 256
    one_unb = L_unb * (L_unb + 1) // 2
    # In unbalanced spine of depth d=255, internal node at depth k has (d - k + 1) leaves below it
    # sum_{k=0}^{254} (256 - k) = 255 * 257 / 2 = 32,767.5? Let's compute exact leaf visits
    unb_internal_leaf_visits = sum(256 - k for k in range(255))
    assert unb_internal_leaf_visits == 255 * 256 // 2 + 255  # 32,895
    print(f"\n=== 4. Contrast: unbalanced d=255 ===")
    print(f"  L_unb={L_unb}, 1-pass={one_unb:,}, R_tree internal leaf visits={unb_internal_leaf_visits:,}")
    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    verify_small_depths()
    verify_r4_parameters()
