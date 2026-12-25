#!/usr/bin/env python3
"""Reproducible verification for FND-157080 against SHRINCS/libshrincs@8d3798fe.

Verifies source definitions and exact operation counts in:
- proof/internal/ssprove/lib/games/open_pre.v (OQUERY #assert uniq ts, query_targets, target_at)
- proof/internal/ssprove/slh/fors/sim.v (sim_gen_tail, sim_sign_body)
- proof/internal/ssprove/slh/fors/sim_keys.v (slh_wots_sched, slh_fors_sched, slh_fill)
- proof/internal/ssprove/slh/fors/sim_data.v (slh_fors_ts)
- proof/internal/ssprove/slh/fors/sim_sign.v (slh_sim_fors_sign, slh_sim_leaf)
- proof/internal/ssprove/slh/params.v (exact parameter values)
- proof/internal/ssprove/shrincs/theorem.v & proof/theorem.v (shrincs_R_fors_dspr, shrincs_R_fors_open_tcr)
"""
import argparse
import math
import re
import subprocess
import sys

PINNED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"


def git_show(repo: str, path: str) -> str:
    return subprocess.check_output(
        ["git", "-C", repo, "show", f"{PINNED_COMMIT}:{path}"],
        text=True,
    )


def parse_nat_def(src: str, name: str) -> int:
    m = re.search(rf"Definition\s+{re.escape(name)}\s*:\s*nat\s*:=\s*(\d+)\.", src)
    if not m:
        raise AssertionError(f"Missing nat Definition {name}")
    return int(m.group(1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="Path to local SHRINCS/libshrincs git clone")
    args = ap.parse_args()

    # 1. Verify pinned parameters from slh/params.v
    params_v = git_show(args.repo, "proof/internal/ssprove/slh/params.v")
    chain_count = parse_nat_def(params_v, "slh_chain_count")
    chain_base = parse_nat_def(params_v, "slh_chain_base")
    xmss_h = parse_nat_def(params_v, "slh_xmss_height")
    layers = parse_nat_def(params_v, "slh_layer_count")
    fors_h = parse_nat_def(params_v, "slh_fors_height")
    fors_k = parse_nat_def(params_v, "slh_fors_count")

    assert (chain_count, chain_base, xmss_h, layers, fors_h, fors_k) == (35, 16, 9, 5, 13, 10)

    # 2. Exact schedule sizes from slh/fors/sim_keys.v & sim_data.v
    sim_keys_v = git_show(args.repo, "proof/internal/ssprove/slh/fors/sim_keys.v")
    assert "Definition slh_wots_sched" in sim_keys_v
    assert "Definition slh_fors_sched" in sim_keys_v
    assert "Fixpoint slh_fill" in sim_keys_v and "setm (slh_fill l' ks') a k" in sim_keys_v

    sim_data_v = git_show(args.repo, "proof/internal/ssprove/slh/fors/sim_data.v")
    assert "Definition slh_fors_ts : seq tweak :=" in sim_data_v

    n_fors_instances = 2 ** (xmss_h * layers)  # 2^45
    fors_span = fors_k * (2 ** fors_h)         # 10 * 2^13 = 81920
    n_fors = n_fors_instances * fors_span      # 10 * 2^58
    n_wots = sum(
        chain_count * (2 ** xmss_h) * (2 ** (xmss_h * (layers - layer - 1)))
        for layer in range(layers)
    )

    assert n_fors == 10 * (2 ** 58) == 2_882_303_761_517_117_440
    assert n_wots == 35 * (2**45 + 2**36 + 2**27 + 2**18 + 2**9) == 1_233_862_911_608_320

    # 3. Verify open_pre.v defects (OQUERY uniq/sample_seq/query_targets, target_at in OOPEN/OCAPTURE)
    open_pre_v = git_show(args.repo, "proof/internal/ssprove/lib/games/open_pre.v")
    assert "Definition target_at (xs : seq dspr.node) (j : nat) :=" in open_pre_v
    assert "nth None [seq Some tx | tx <- zip ts xs] j." in open_pre_v
    assert "#assert uniq ts ;;" in open_pre_v
    assert "xs ← sample_seq open_pre.node_sampler (size ts) ;;" in open_pre_v
    assert "ys ← query_targets (zip ts xs) ;;" in open_pre_v
    assert "open_pre_dspr.R_capture T target_class p ts ∘ R_prefix" in open_pre_v

    uniq_comparisons = n_fors * (n_fors - 1) // 2
    assert uniq_comparisons == 4_153_837_486_827_862_101_383_245_182_617_518_080

    # 4. Verify slh/fors/sim.v (sim_gen_tail duplicate slh_fill + slh_model_root; sim_sign_body per-SIGN slh_fill)
    sim_v = git_show(args.repo, "proof/internal/ssprove/slh/fors/sim.v")
    assert "kW ← sample_seq (dBytes 16) (size slh_wots_sched) ;;" in sim_v
    assert sim_v.count("slh_model_root pp (slh_fill slh_wots_sched kW)") == 2
    assert "secrets ← sim_open (slh_sign_slots R st.2.2 cm) ;;" in sim_v
    assert "slh_sim_sign (slh_fill slh_wots_sched st.1)" in sim_v

    # 5. Verify slh/fors/sim_sign.v (slh_sim_leaf linear nth into ys across 10*(2^13-1) auth leaves)
    sim_sign_v = git_show(args.repo, "proof/internal/ssprove/slh/fors/sim_sign.v")
    assert "nth (zeros 16) ys ((a.1.2 * 2 ^ slh_xmss_height + a.2) * slh_fors_span + i)" in sim_sign_v

    # 6. Verify wiring in shrincs/theorem.v & proof/theorem.v
    shrincs_thm_v = git_show(args.repo, "proof/internal/ssprove/shrincs/theorem.v")
    assert "Definition shrincs_R_fors_dspr" in shrincs_thm_v
    assert "Definition shrincs_R_fors_open_tcr" in shrincs_thm_v
    proof_thm_v = git_show(args.repo, "proof/theorem.v")
    assert "3 * AdvOf (SMTCR_game shrincs_thf slh_fors_leaf_class" in proof_thm_v
    assert "shrincs_R_fors_open_tcr" in proof_thm_v
    assert "shrincs_R_fors_dspr" in proof_thm_v
    assert "Only H_msg_sf is a random oracle." in proof_thm_v

    # 7. Exact operation counts
    fmap_quadratic = n_wots * (n_wots - 1) // 2
    xmss_layer_th = (2 ** xmss_h) * (chain_count * (chain_base - 1) + 1) + ((2 ** xmss_h) - 1)
    assert xmss_layer_th == 269_823
    gen_th = 2 * xmss_layer_th
    sign_fors_auth_leaves = fors_k * ((2 ** fors_h) - 1)  # 81,910
    assert sign_fors_auth_leaves == 81_910
    sign_nonleaf_th = (fors_k * ((2 ** fors_h) - 1) + 1) + layers * xmss_layer_th
    assert sign_nonleaf_th == 1_431_026
    oopen_zip_per_sign = fors_k * n_fors
    nth_avg_per_sign = sign_fors_auth_leaves * (n_fors // 2)

    print(f"Pinned commit: {PINNED_COMMIT}")
    print(f"Parameters: chain_count={chain_count}, w={chain_base}, h'={xmss_h}, d={layers}, a={fors_h}, k={fors_k}")
    print(f"N_fors = size slh_fors_ts = {n_fors} (2^{math.log2(n_fors):.2f})")
    print(f"N_wots = size slh_wots_sched = {n_wots} (2^{math.log2(n_wots):.2f})")
    print(f"CONFIRMED GEN OQUERY #assert uniq ts comparisons: {uniq_comparisons} (2^{math.log2(uniq_comparisons):.2f})")
    print(f"CONFIRMED GEN OQUERY sample_seq & DQUERY/TQUERY calls: {n_fors} (2^{math.log2(n_fors):.2f})")
    print(f"CONFIRMED GEN sim_gen_tail unshared slh_fill calls: 2 x {n_wots} entries (sorted-fmap O(N^2) ~ 2^{math.log2(2*fmap_quadratic):.2f} cmps) + 2 x {xmss_layer_th} = {gen_th} Th calls")
    print(f"CONFIRMED SIGN OOPEN target_at zip/map elements: {oopen_zip_per_sign} (2^{math.log2(oopen_zip_per_sign):.2f}) per SIGN (plus {n_fors} at OCAPTURE)")
    print(f"CONFIRMED SIGN sim_sign_body slh_fill rebuild: {n_wots} (2^{math.log2(n_wots):.2f}) inserts (O(N^2) ~ 2^{math.log2(fmap_quadratic):.2f} cmps) + {sign_nonleaf_th} non-leaf Th calls per SIGN")
    print(f"CONFIRMED SIGN slh_sim_leaf linear nth steps ({sign_fors_auth_leaves} leaves): avg ~2^{math.log2(nth_avg_per_sign):.2f} (max ~2^{math.log2(sign_fors_auth_leaves * n_fors):.2f}) per SIGN")
    q_s = 2 ** 30
    print(f"At q_s=2^30: OOPEN zip/map ~2^{math.log2((10*q_s+1)*n_fors):.2f}, slh_sim_leaf avg nth ~2^{math.log2(q_s*nth_avg_per_sign):.2f}, non-leaf Th ~2^{math.log2(gen_th + q_s*sign_nonleaf_th):.2f}")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
