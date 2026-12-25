#!/usr/bin/env python3
"""Reproducible verification for FND-157620 against SHRINCS/libshrincs@8d3798fe.

Verifies pinned Rocq definitions for wots_c_counter_max (TASK-037785) and computes
exact GEN/SIGN operation counts for shrincs_R_fors_dspr and shrincs_R_fors_open_tcr
(slh_sim + open_pre R_capture).
"""
import argparse
import math
import os
import sys


def read_file(root: str, rel: str) -> str:
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="Path to SHRINCS/libshrincs@8d3798fe checkout")
    args = ap.parse_args()

    # 1. Verify wots_c_counter_max role in grinding games (TASK-037785)
    sch = read_file(args.root, "proof/schemes.v")
    assert "Definition wots_c_counter_max : nat := 2 ^ 16." in sch

    st = read_file(args.root, "proof/internal/ssprove/fxmss/leaf/grind/state.v")
    assert "let found := [seq i <- iota 0 wots_c_counter_max |" in st

    # 2. Verify slh_sim + slh_fill + open_pre R_capture + target_at
    sim = read_file(args.root, "proof/internal/ssprove/slh/fors/sim.v")
    assert "kW ← sample_seq (dBytes 16) (size slh_wots_sched) ;;" in sim
    assert sim.count("slh_fill slh_wots_sched kW") == 2
    assert sim.count("slh_model_root pp (slh_fill slh_wots_sched kW)") == 2
    assert "secrets ← sim_open (slh_sign_slots R st.2.2 cm) ;;" in sim
    assert "slh_fill slh_wots_sched st.1" in sim

    sk = read_file(args.root, "proof/internal/ssprove/slh/fors/sim_keys.v")
    assert "Fixpoint slh_fill" in sk
    assert "setm (slh_fill l' ks') a k" in sk

    ss = read_file(args.root, "proof/internal/ssprove/slh/fors/sim_sign.v")
    assert "Definition slh_sim_leaf" in ss
    assert "nth (zeros 16) ys ((a.1.2 * 2 ^ slh_xmss_height + a.2) * slh_fors_span + i)" in ss

    op = read_file(args.root, "proof/internal/ssprove/lib/games/open_pre.v")
    assert "Definition target_at" in op
    assert "nth None [seq Some tx | tx <- zip ts xs] j." in op
    assert "#assert uniq ts ;;" in op
    assert "ys ← query_targets (zip ts xs) ;;" in op

    games = read_file(args.root, "proof/games.v")
    assert "Definition STCRP_game" in games
    assert "Definition STCRP_option_game" in games
    assert "#assert t \\notin tweaks" in games
    assert "#put (dspr.tweaks_loc T) := rcons tweaks t" in games
    assert "#assert (t \\notin tws)" in games
    assert "#put (tcr_tws_loc T) := rcons tws t" in games

    thm = read_file(args.root, "proof/theorem.v")
    assert "shrincs_R_fors_open_tcr hedged q_s q_h LA c vc" in thm
    assert "shrincs_R_fors_dspr hedged q_s q_h LA c vc" in thm

    # 3. Exact counts for SHRINCS stateless parameters (h=45, d=5, h'=9, k=10, a=13, wots_len=35)
    h_prime = 9
    d_layers = 5
    wots_len = 35
    k_fors = 10
    a_fors = 13

    wots_keys = sum(2 ** (h_prime * (d_layers - layer - 1)) * (2 ** h_prime) for layer in range(d_layers))
    W = wots_keys * wots_len
    fors_instances = 2 ** (h_prime * d_layers)
    fors_span = k_fors * (2 ** a_fors)
    M = fors_instances * fors_span

    assert fors_instances == 2**45
    assert fors_span == 81920
    assert M == 10 * 2**58

    uniq_cmps = M * (M - 1) // 2
    dquery_seq_cmps = M * (M - 1) // 2
    slh_fill_setm_once = W * (W - 1) // 2
    slh_fill_gen_twice = 2 * slh_fill_setm_once
    target_at_zip_per_sign = k_fors * M
    fors_sibling_leaves = k_fors * (2**a_fors - 1)
    avg_nth_per_sign = fors_sibling_leaves * (M // 2)

    print(f"wots_c_counter_max              : {2**16} (2^16)")
    print(f"W = size slh_wots_sched         : {W} (2^{math.log2(W):.4f})")
    print(f"M = slh_fors_secret_count       : {M} (2^{math.log2(M):.4f})")
    print(f"GEN OQUERY uniq(ts) comparisons : {uniq_cmps} (2^{math.log2(uniq_cmps):.4f})")
    print(f"GEN DQUERY/TQUERY seq scans     : {dquery_seq_cmps} (2^{math.log2(dquery_seq_cmps):.4f})")
    print(f"GEN 2x slh_fill setm steps      : {slh_fill_gen_twice} (2^{math.log2(slh_fill_gen_twice):.4f})")
    print(f"SIGN 1x slh_fill setm steps     : {slh_fill_setm_once} (2^{math.log2(slh_fill_setm_once):.4f})")
    print(f"SIGN 10x target_at zip/map cells: {target_at_zip_per_sign} (2^{math.log2(target_at_zip_per_sign):.4f})")
    print(f"SIGN avg nth hops over ys       : {avg_nth_per_sign} (2^{math.log2(avg_nth_per_sign):.4f})")
    for q_s in (1, 2**20, 2**40):
        tot_fill = slh_fill_gen_twice + q_s * slh_fill_setm_once
        print(f"q_s={q_s:>14d} -> total slh_fill setm steps = {tot_fill} (2^{math.log2(tot_fill):.4f})")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
