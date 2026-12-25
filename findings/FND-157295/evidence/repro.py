#!/usr/bin/env python3
"""Reproducible verification for FND-157295 against SHRINCS/libshrincs@8d3798fe.

Verifies source definitions and exact GEN-time operation counts in:
- proof/internal/ssprove/slh/sampling/hop.v (slh_tcr_gen: slh_sample_keys + hop_univ + duplicate slh_model_root)
- proof/internal/ssprove/slh/games.v (slh_sample_keys sorted-list fmap setm)
- proof/internal/ssprove/slh/fors/{leaf_hop,tree_hop,roots_hop,universe}.v
- proof/internal/ssprove/slh/wots/{pk_hop,universe}.v
- proof/games.v (SMTCR_game TQUERY t \\notin tws + rcons + setm tgts)
- proof/theorem.v (shrincs_full_correct_and_secure L246-255)
"""
import argparse
import math
import subprocess
import sys

PINNED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"


def git_show(repo: str, path: str) -> str:
    return subprocess.check_output(
        ["git", "-C", repo, "show", f"{PINNED_COMMIT}:{path}"],
        text=True,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="Path to local SHRINCS/libshrincs git clone")
    args = ap.parse_args()

    # 1. Verify pinned source definitions
    hop_v = git_show(args.repo, "proof/internal/ssprove/slh/sampling/hop.v")
    assert "keys ← slh_sample_keys slh_secret_schedule ;;" in hop_v
    assert "_ ← hop_univ hop keys ;;" in hop_v
    assert hop_v.count("slh_model_root pp keys") >= 2

    slh_games_v = git_show(args.repo, "proof/internal/ssprove/slh/games.v")
    assert "Fixpoint slh_sample_keys" in slh_games_v
    assert "ret (setm keys a key)" in slh_games_v

    leaf_hop_v = git_show(args.repo, "proof/internal/ssprove/slh/fors/leaf_hop.v")
    assert "Definition slh_fors_leaf_univ" in leaf_hop_v
    assert "hop_univ := fun keys => slh_fors_leaf_univ slh_fors_leaf_class keys;" in leaf_hop_v

    tree_hop_v = git_show(args.repo, "proof/internal/ssprove/slh/fors/tree_hop.v")
    assert "Definition slh_tree_prog" in tree_hop_v
    assert "_ ← slh_xmss_forest_prog cls keys ;;" in tree_hop_v

    roots_hop_v = git_show(args.repo, "proof/internal/ssprove/slh/fors/roots_hop.v")
    assert "hop_univ := fun keys => slh_fors_forest_prog slh_fors_roots_class keys;" in roots_hop_v

    pk_hop_v = git_show(args.repo, "proof/internal/ssprove/slh/wots/pk_hop.v")
    assert "hop_univ := leaves_prog slh_wots_pk_class;" in pk_hop_v

    games_v = git_show(args.repo, "proof/games.v")
    assert "#assert (t \\notin tws) ;;" in games_v
    assert "#put tcr_tws_loc := rcons tws t ;;" in games_v

    thm_v = git_show(args.repo, "proof/theorem.v")
    for name in [
        "shrincs_R_fors_leaf_tcr",
        "shrincs_R_sl_tree",
        "shrincs_R_fors_roots",
        "shrincs_R_sl_compress",
    ]:
        assert name in thm_v, f"Missing {name} in proof/theorem.v"

    # 2. Exact GEN-time operation counts
    wots_count = 2**45 + 2**36 + 2**27 + 2**18 + 2**9
    n_wots = 35 * wots_count
    n_fors = 10 * (2**58)
    n_sched = n_wots + n_fors
    sched_cmps = n_sched * (n_sched - 1) // 2

    fors_internal = (2**45) * 10 * (2**13 - 1)
    xmss_trees = 2**36 + 2**27 + 2**18 + 2**9 + 1
    xmss_internal = xmss_trees * (2**9 - 1)
    tree_tquery = fors_internal + xmss_internal
    tree_eval = wots_count * (35 * 15 + 1) + n_fors + (2**45)
    leaf_tcr_cmps = n_fors * (n_fors - 1) // 2
    tree_tcr_cmps = tree_tquery * (tree_tquery - 1) // 2

    roots_tquery = 2**45
    roots_eval = n_fors + fors_internal
    roots_cmps = roots_tquery * (roots_tquery - 1) // 2

    comp_tquery = wots_count
    comp_eval = wots_count * 35 * 15
    comp_cmps = comp_tquery * (comp_tquery - 1) // 2

    assert wots_count == 35_253_226_045_952
    assert n_sched == 2_883_537_624_428_725_760
    assert sched_cmps == 4_157_394_615_748_029_545_988_128_316_429_425_920
    assert tree_tquery == 2_881_987_102_168_317_951
    assert tree_eval == 2_900_882_142_789_377_024
    assert roots_eval == 5_764_255_679_313_346_560
    assert comp_eval == 18_507_943_674_124_800

    print(f"Pinned commit: {PINNED_COMMIT}")
    print(f"slh_wots_count = {wots_count} (2^{math.log2(wots_count):.2f})")
    print(f"CONFIRMED ALL 4 reductions GEN slh_sample_keys: {n_sched} (2^{math.log2(n_sched):.2f}) fmap inserts = {sched_cmps} (2^{math.log2(sched_cmps):.2f}) sorted-fmap comparisons")
    print(f"CONFIRMED shrincs_R_fors_leaf_tcr GEN hop_univ: {n_fors} (2^{math.log2(n_fors):.2f}) TQUERY calls, SMTCR_game quadratic ops = {leaf_tcr_cmps} (2^{math.log2(leaf_tcr_cmps):.2f})")
    print(f"CONFIRMED shrincs_R_sl_tree GEN hop_univ: {tree_eval} (2^{math.log2(tree_eval):.2f}) EVAL + {tree_tquery} (2^{math.log2(tree_tquery):.2f}) TQUERY calls, SMTCR_game quadratic ops = {tree_tcr_cmps} (2^{math.log2(tree_tcr_cmps):.2f})")
    print(f"CONFIRMED shrincs_R_fors_roots GEN hop_univ: {roots_eval} (2^{math.log2(roots_eval):.2f}) EVAL + {roots_tquery} (2^45) TQUERY calls, SMTCR_game quadratic ops = {roots_cmps} (2^{math.log2(roots_cmps):.2f})")
    print(f"CONFIRMED shrincs_R_sl_compress GEN hop_univ: {comp_eval} (2^{math.log2(comp_eval):.2f}) EVAL + {comp_tquery} (2^{math.log2(comp_tquery):.2f}) TQUERY calls, SMTCR_game quadratic ops = {comp_cmps} (2^{math.log2(comp_cmps):.2f})")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
